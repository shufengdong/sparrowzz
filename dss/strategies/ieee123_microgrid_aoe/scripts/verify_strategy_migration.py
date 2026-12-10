"""独立验收通用驱动迁移：同输入物理等价、四阶段审计和单次能量提交。"""

import argparse
import collections
import csv
import gzip
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(path.read_text())


def compare_table(old, new):
    """离散列精确比较，数值容差按输出列的物理量选择。"""
    errors, maxima = [], collections.defaultdict(float)
    with old.open() as a, new.open() as b:
        left, right = list(csv.DictReader(a)), list(csv.DictReader(b))
    if len(left) != 1440 or len(right) != 1440:
        return ["完整日轨迹行数不符"], {}
    if left[0].keys() != right[0].keys():
        return ["轨迹列定义变化"], {}
    for index, (a, b) in enumerate(zip(left, right)):
        for key in a:
            try:
                x, y = float(a[key]), float(b[key])
            except ValueError:
                if a[key] != b[key]:
                    errors.append(f"分钟{index}离散列{key}不一致")
                continue
            delta = abs(x-y)
            maxima[key] = max(maxima[key], delta)
            tolerance = 2e-8 if key.startswith("soc_") else 1e-8 if key.endswith("_pu") else 1e-4
            if key in ["minute", "control_iterations"]:
                tolerance = 0
            if not math.isfinite(y) or delta > tolerance:
                errors.append(f"分钟{index}数值列{key}差{delta:.6g}超{tolerance}")
    return errors[:20], dict(maxima)


def audit_phases(directory, rows, events, points):
    errors, counts = [], collections.Counter()
    passes = collections.defaultdict(collections.Counter)
    path = directory / "control-passes.ndjson.gz"
    local_stages = {"stored_restore": {"commit"}, "prev_island": {"commit"},
                    "candidate_restore": {"proposal", "commit"}, "island_started_s": {"proposal", "commit"}}
    with gzip.open(path, "rt") as stream:
        for line in stream:
            record = json.loads(line)
            minute, attempt, phase, model = (record[k] for k in ["minute", "attempt", "phase", "model_id"])
            counts[phase] += 1
            if minute not in range(1440) or attempt not in range(20) or phase not in ["proposal", "feedback", "commit"] or model not in [70001, 70002]:
                errors.append("阶段、时钟、尝试或模型越界")
                continue
            passes[(minute, attempt, phase)][model] += 1
            if record["solvers"]:
                errors.append(f"分钟{minute}在初始化以外重复求解")
            for action in record["actions"]:
                if any(action[2][key] != minute * 60000 for key in ["start_time", "end_time"]):
                    errors.append(f"分钟{minute}动作仿真时钟不一致")
                for key in action[2]["num_result"]:
                    if key in local_stages:
                        if phase not in local_stages[key] or (phase == "proposal" and attempt != 0):
                            errors.append(f"分钟{minute}恢复状态{key}在错误阶段写入")
    for minute, row in enumerate(rows):
        trials = int(row["control_iterations"])
        for attempt in range(trials):
            for phase in ["proposal", "feedback"]:
                if passes.pop((minute, attempt, phase), None) != {70001: 1, 70002: 1}:
                    errors.append(f"分钟{minute}第{attempt}轮{phase}扫描不完整")
        if passes.pop((minute, trials-1, "commit"), None) != {70001: 1, 70002: 1}:
            errors.append(f"分钟{minute}提交不是唯一一轮双模型扫描")
    if passes:
        errors.append("存在接受工作点以外的阶段记录")
    commands = collections.defaultdict(list)
    with (directory / "aoe-audit.ndjson").open() as stream:
        for line in stream:
            record = json.loads(line)
            if record["now_ms"] != record["minute"] * 60000:
                errors.append(f"分钟{record['minute']}命令仿真时钟不一致")
            commands[(record["minute"], record["iteration"], record["phase"])].append(record)
    physical = {"cmd_battery_kw", "cmd_pv_kw", "cmd_normal_on", "cmd_important_on", "cmd_grid_connected", "cmd_storage_gfm"}
    for minute, row in enumerate(rows):
        active = 70001 if events[minute] else 70002
        for attempt in range(int(row["control_iterations"])):
            proposal = commands.pop((minute, attempt, "proposal"), [])
            targets = [r["alias"] for r in proposal]
            if collections.Counter(targets) != collections.Counter(physical | {"trace_plan_battery_kw"}):
                errors.append(f"分钟{minute}提案命令不唯一或不完整")
            for r in proposal:
                if r["alias"] not in points or r["model_id"] != (70001 if r["alias"] == "trace_plan_battery_kw" else active):
                    errors.append(f"分钟{minute}物理控制来源或审计来源错误")
            feedback = commands.pop((minute, attempt, "feedback"), [])
            expected = 1 if attempt == int(row["control_iterations"])-1 else 0
            if len(feedback) != 1 or feedback[0]["alias"] != "step_decision" or feedback[0]["model_id"] != active or feedback[0]["value"] != expected:
                errors.append(f"分钟{minute}接受/重试反馈不唯一或不符")
    if commands:
        errors.append("存在接受工作点以外的外部命令")
    return errors[:20], dict(counts)


def check(results, reference):
    records = []
    catalog = read_json(results / "_inputs/case/scenarios.json")["scenarios"]
    points = {p["alias"] for p in read_json(results / "_inputs/case/points.json")["points"]}
    for scene in catalog:
        name = scene["name"]
        scenario = read_json(results / "_inputs/case" / scene["path"])
        old_scenario = read_json(reference / "_inputs/case" / scene["path"])
        cleaned = json.loads(json.dumps(scenario))
        cleaned["schema_version"] = old_scenario["schema_version"]
        events = [row.pop("grid_available") for row in cleaned["actual"]]
        for policy in ["optimized", "rule"]:
            directory, old = results / name / policy, reference / name / policy
            errors = [] if cleaned == old_scenario else ["除模式事件及schema外，场景曲线发生变化"]
            summary = read_json(directory / "summary.json")
            if summary.get("driver") != "psa.aoe_snapshot" or summary.get("strategy_location") != "aoe_csv":
                errors.append("未使用通用PSA驱动及CSV策略")
            if summary.get("energy_commits") != 1440 or summary.get("initialization_solver_calls") != int(policy == "optimized"):
                errors.append("能量提交或初始化求解次数错误")
            maximum = {}
            for table in ["measurements.csv", "devices.csv"]:
                issues, maximum[table] = compare_table(old / table, directory / table)
                errors.extend(issues)
            with (directory / "measurements.csv").open() as stream:
                rows = list(csv.DictReader(stream))
            issues, stages = audit_phases(directory, rows, events, points)
            errors.extend(issues)
            old_summary = read_json(old / "summary.json")
            costs = ["purchase_cost_yuan", "inventory_adjusted_cost_yuan"]
            cost_differences = {key: summary[key]-old_summary[key] for key in costs}
            if any(not math.isfinite(summary[key]) or not math.isfinite(old_summary[key])
                   or not math.isfinite(cost_differences[key]) or abs(cost_differences[key]) > 1e-4 for key in costs):
                errors.append("实际费用不等价")
            records.append({"scenario": name, "policy": policy, "passed": not errors, "errors": errors[:30],
                            "maximum_absolute_differences": maximum, "cost_differences_yuan": cost_differences,
                            "stage_model_scan_counts": stages, "energy_commits": summary.get("energy_commits"),
                            "initialization_solver_calls": summary.get("initialization_solver_calls")})
    return {"passed": len(records) == 24 and all(row["passed"] for row in records),
            "reference": str(reference), "tolerances": {"power_kw": 1e-4, "soc": 2e-8, "voltage_pu": 1e-8, "cost_yuan": 1e-4},
            "records": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--reference", type=Path, default=ROOT / "results/v2")
    args = parser.parse_args()
    result = check(args.results, args.reference)
    (args.results / "strategy-migration.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    for record in result["records"]:
        print(record["scenario"], record["policy"], "通过" if record["passed"] else record["errors"])
    if not result["passed"]:
        raise SystemExit("通用驱动迁移未全部通过。")
