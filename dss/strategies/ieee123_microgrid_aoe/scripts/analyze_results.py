"""从原始分钟轨迹独立核验约束，并生成逐场景比较表。"""

import argparse
import csv
import json
import math
import gzip
import hashlib
from pathlib import Path


def audit_run(directory):
    summary = json.loads((directory / "summary.json").read_text())
    with (directory / "measurements.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    issues, export_count, capacity_count = [], 0, 0
    # 验收跟随本轮冻结的事件输入，不把离网时段重新硬编码成控制规则。
    scenario_path = directory.parents[1] / "_inputs/case/scenarios" / f"{summary['scenario']}.json"
    scenario = json.loads(scenario_path.read_text())
    events = [v.get("grid_available", not 600 <= v["minute"] < 960) for v in scenario["actual"]]
    if len(rows) != 1440 or [int(r["minute"]) for r in rows] != list(range(1440)):
        issues.append("分钟轨迹不完整或时钟重复")
    previous_soc = 0.6
    residual = 0.0
    for r in rows:
        minute = int(r["minute"])
        grid = r["grid_connected"] == "true"
        if grid != events[minute] or r["model"] != ("grid" if grid else "island"):
            issues.append(f"分钟{minute}模式互斥失败")
        power = [float(r[f"pcc_{p}_kw"]) for p in "abc"]
        if grid:
            export_count += sum(p < -1e-6 for p in power)
        elif any(abs(p) > 1e-6 for p in power):
            issues.append(f"分钟{minute}离网PCC有非零交换")
        start, end = float(r["soc_start"]), float(r["soc_end"])
        net = float(r["actual_battery_kw"]) + 8
        expected = start - (net / 0.9 if net >= 0 else net * 0.9) / 60 / 6000
        residual = max(residual, abs(end - expected), abs(start - previous_soc))
        if not 0.2 - 1e-7 <= end <= 1 + 1e-7:
            issues.append(f"分钟{minute}SOC越界")
        previous_soc = end
        if r["normal_on"] == "true" and r["important_on"] == "false":
            issues.append(f"分钟{minute}负荷优先级反转")
        if float(r["critical_requested_kw"]) > 1e-6 and float(r["critical_served_kw"]) <= 1e-6:
            issues.append(f"分钟{minute}关键负荷失电")
        if float(r["loss_kw"]) < -1e-4:
            issues.append(f"分钟{minute}微网有功损耗为负")
    with (directory / "devices.csv").open() as stream:
        for r in csv.DictReader(stream):
            for phase in "abc":
                s = math.hypot(float(r[f"battery_{phase}_kw"]), float(r[f"battery_{phase}_kvar"]))
                capacity_count += s > 800 / 3 + 1e-3
    if export_count:
        issues.append(f"逐相反送样本{export_count}个")
    if capacity_count:
        issues.append(f"逐相储能容量越限样本{capacity_count}个")
    if residual > 2e-9:
        issues.append(f"SOC连续性或能量账本残差过大：{residual}")
    if summary["terminal_soc"] < 0.6 - 1e-5:
        issues.append("期末SOC低于60%")
    optimization_path = directory / "optimization-audit.json"
    if optimization_path.exists():
        optimization = json.loads(optimization_path.read_text())
        solvers = optimization["solvers"]
        if summary["policy"] == "optimized":
            if len(solvers) != 1 or solvers[0]["status"] != "optimal" or not optimization["published"]:
                issues.append("日前MILP未在AOE内完成唯一最优求解与计划发布")
            if len(solvers) == 1 and (solvers[0]["variables"] != 1152 or solvers[0]["constraints"] != 961):
                issues.append("日前MILP模型规模不符")
            actions = optimization.get("actions", [])
            solutions = [a[2]["num_result"] for a in actions if a[0:2] == [10, 11]]
            if len(solutions) != 1 or len(solutions[0]) != 1152:
                issues.append("缺少完整MILP动作输出")
            plan = json.loads((directory / "plan.json").read_text())
            if not math.isclose(plan["objective"], optimization.get("validated_objective", math.nan), abs_tol=1e-6):
                issues.append("计划目标与独立校验目标不一致")
        elif solvers or optimization["published"] or (directory / "plan.json").exists():
            issues.append("规则基线意外执行优化或发布优化计划")
    critical = [set() for _ in range(1440)]
    minimum_critical_v = math.inf
    voltage_path=directory/"voltages.csv.gz"
    if voltage_path.exists():
        with gzip.open(voltage_path,"rt") as stream:
            for r in csv.DictReader(stream):
                if r["bus"] in ["102","103","104"] and r["phase"]=="3":
                    minimum_critical_v=min(minimum_critical_v,float(r["v_pu"]))
                    if float(r["v_v"])>1:
                        critical[int(r["minute"])].add(r["bus"])
        if any(len(buses)!=3 for buses in critical):issues.append("全量电压轨迹存在关键母线失电或缺失")
    else:issues.append("缺少全量母线相电压压缩轨迹")
    return {"scenario": summary["scenario"], "policy": summary["policy"], "passed": not issues,
            "issues": issues, "export_phase_samples": export_count, "capacity_phase_samples": capacity_count,
            "max_soc_residual": residual,"minimum_critical_v_pu":minimum_critical_v,
            "undervoltage_minutes":sum(float(r["min_v_pu"])<0.95 for r in rows),"summary": summary}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    records = []
    for path in sorted(args.results.glob("*/*/summary.json")):
        records.append(audit_run(path.parent))
    failures = [str(p.relative_to(args.results)) for p in args.results.glob("*/*/failure.json")]
    frozen=args.results/"_inputs"
    identity=json.loads((frozen/"identity.json").read_text())
    identity_errors=[name for name,sha in identity.items()
                     if hashlib.sha256((frozen/name).read_bytes()).hexdigest()!=sha]
    index=json.loads((frozen/"case/scenarios.json").read_text())
    expected={(s["name"],p) for s in index["scenarios"] for p in ["optimized","rule"]}
    missing_runs=sorted(expected-{(r["scenario"],r["policy"]) for r in records})
    comparisons = []
    for name in sorted({r["scenario"] for r in records}):
        by_policy = {r["policy"]: r for r in records if r["scenario"] == name}
        if set(by_policy) != {"optimized", "rule"}:
            continue
        opt, rule = by_policy["optimized"]["summary"], by_policy["rule"]["summary"]
        difference = rule["purchase_cost_yuan"] - opt["purchase_cost_yuan"]
        net_opt=opt.get("inventory_adjusted_cost_yuan",opt["purchase_cost_yuan"])
        net_rule=rule.get("inventory_adjusted_cost_yuan",rule["purchase_cost_yuan"])
        comparisons.append({"scenario": name, "role": opt["role"], "optimized_cost_yuan": opt["purchase_cost_yuan"],
            "rule_cost_yuan": rule["purchase_cost_yuan"], "saving_yuan": difference,
            "saving_pct": difference / rule["purchase_cost_yuan"] * 100,
            "optimized_inventory_adjusted_cost_yuan": net_opt,"rule_inventory_adjusted_cost_yuan":net_rule,
            "inventory_adjusted_saving_pct":(net_rule-net_opt)/net_rule*100,
            "terminal_soc_difference": opt["terminal_soc"] - rule["terminal_soc"],
            "optimized_ens_kwh": opt["unserved_normal_kwh"] + opt["unserved_important_kwh"],
            "optimized_critical_ens_kwh": opt["unserved_critical_kwh"],
            "both_physics_passed": by_policy["optimized"]["passed"] and by_policy["rule"]["passed"]})
    result = {"records": records, "failures": failures, "comparisons": comparisons,
              "missing_runs":missing_runs,"input_identity_errors":identity_errors,
              "passed": bool(records) and not failures and not missing_runs and not identity_errors and all(r["passed"] for r in records)}
    (args.results / "validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    if comparisons:
        with (args.results / "comparison.csv").open("w") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(comparisons[0]))
            writer.writeheader()
            writer.writerows(comparisons)
    for r in records:
        print(r["scenario"], r["policy"], "通过" if r["passed"] else r["issues"])
    for r in comparisons:
        print(r["scenario"], f"费用变化 {r['saving_pct']:.2f}%，末SOC差 {r['terminal_soc_difference']:.8f}")
    if not result["passed"]:
        raise SystemExit("本轮存在约束或执行失败，详见validation.json。")


if __name__ == "__main__":
    main()
