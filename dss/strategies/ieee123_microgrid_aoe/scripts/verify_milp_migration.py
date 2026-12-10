"""核对 AOE 求解证据与首版完整日前模型的目标等价性，不要求退化最优解逐变量相同。"""

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(results):
    records = []
    for directory in sorted(results.glob("*/optimized")):
        name = directory.parent.name
        plan = json.loads((directory / "plan.json").read_text())
        audit = json.loads((directory / "optimization-audit.json").read_text())
        scenario = json.loads((results / "_inputs/case/scenarios" / f"{name}.json").read_text())
        reference = json.loads((ROOT / "results/v1" / name / "optimized/plan.json").read_text())
        solver = audit["solvers"][0]
        values = next(result[2]["num_result"] for result in audit["actions"] if result[:2] == [10, 11])
        constant = sum(s["duration_h"] * s["pv_available_kw"] * 0.00001 for s in scenario["forecast"])
        errors = []
        if not audit["published"] or solver["status"] != "optimal" or len(audit["solvers"]) != 1:
            errors.append("AOE求解/发布状态错误")
        if len(values) != 1152 or not all(math.isfinite(v) for v in values.values()):
            errors.append("输出变量不完整或非有限")
        if not math.isclose(plan["objective"], solver["objective"] + constant, abs_tol=1e-5):
            errors.append("求解器目标加固定弃光常数后与完整目标不一致")
        difference = plan["objective"] - reference["objective"]
        if abs(difference) > 1e-4:
            errors.append("与首版同一完整预测的最优目标不等价")
        battery = scenario["battery"]
        previous = battery["soc_initial"]
        max_power_residual, max_soc_residual = 0.0, 0.0
        for t, (row, slot) in enumerate(zip(plan["rows"], scenario["forecast"])):
            charge = [values[f"c_{t}_{p}"] for p in range(3)]
            discharge = [values[f"d_{t}_{p}"] for p in range(3)]
            grid = [values[f"g_{t}_{p}"] for p in range(3)]
            pv, soc, mode = (values[f"{key}_{t}"] for key in ["pv", "soc", "mode"])
            max_power_residual = max(max_power_residual, *(abs(grid[p] + pv / 3 + discharge[p] - charge[p] - slot["load_kw"][p] - 0.5) for p in range(3)))
            expected = previous + slot["duration_h"] * (sum(charge) * battery["eta_charge"] - sum(discharge) / battery["eta_discharge"]) / battery["energy_kwh"]
            max_soc_residual = max(max_soc_residual, abs(soc - expected), abs(row["soc_end"] - soc))
            if abs(mode-round(mode)) > 1e-6 or min(sum(charge), sum(discharge)) > 1e-5:
                errors.append(f"第{t}段充放电互斥失败")
            if any(c < -1e-5 or c > battery["power_kw"]/3+1e-5 for c in charge+discharge):
                errors.append(f"第{t}段逐相功率越界")
            if not -1e-5 <= pv <= slot["pv_available_kw"] + 1e-5 or not battery["soc_min"]-1e-5 <= soc <= battery["soc_max"]+1e-5:
                errors.append(f"第{t}段光伏或SOC越界")
            if slot["grid_connected"]:
                if min(grid) < 1-1e-5 or max(charge)-min(charge)>1e-5 or max(discharge)-min(discharge)>1e-5:
                    errors.append(f"第{t}段并网逐相约束失败")
            elif max(map(abs, grid)) > 1e-5:
                errors.append(f"第{t}段离网边界非零")
            previous = soc
        if len(plan["rows"]) != 96 or max_power_residual > 1e-5 or max_soc_residual > 1e-8:
            errors.append("计划长度或约束残差超限")
        if previous < max(battery["soc_initial"], battery["soc_terminal"]) - 1e-7:
            errors.append("期末SOC不足")
        rule = json.loads((directory.parent / "rule/optimization-audit.json").read_text())
        if rule["solvers"] or rule["published"]:
            errors.append("规则基线执行了优化")
        records.append({"scenario": name, "passed": not errors, "errors": errors,
                        "solver_objective": solver["objective"], "curtailment_constant": constant,
                        "full_objective": plan["objective"], "v1_full_objective": reference["objective"],
                        "objective_difference": difference, "max_power_residual_kw": max_power_residual,
                        "max_soc_residual": max_soc_residual, "solver_wall_time_ms": solver["wall_time_ms"]})
    return {"passed": len(records) == 12 and all(r["passed"] for r in records), "records": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    result = check(args.results)
    (args.results / "milp-migration.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    for row in result["records"]:
        print(row["scenario"], "通过" if row["passed"] else row["errors"], row["objective_difference"])
    if not result["passed"]:
        raise SystemExit("AOE内MILP迁移验证未全部通过。")
