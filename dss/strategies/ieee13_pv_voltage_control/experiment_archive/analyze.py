"""从 PSA 实际输出计算案例指标，不生成或修改控制策略。"""

import csv
import hashlib
import json
import math
import pathlib
import sys


def evaluate(rows, metadata):
    """按固定外部步长作右端样本矩形积分，包括第一个区间。"""
    dt = metadata["step_s"]
    available = metadata["pv_available_w"]
    if len(rows) != metadata["rows"] or not rows:
        raise ValueError("输出不完整或为空")
    for index, row in enumerate(rows):
        if row["converged"] != "true":
            raise ValueError("包含未收敛时步")
        if any(not math.isfinite(float(value)) for key, value in row.items() if key != "converged"):
            raise ValueError("输出包含非有限值")
        if abs(float(row["time_s"]) - (index + 1) * dt) > 1e-6:
            raise ValueError("外部时间轴不连续")
        if float(row["p_output_w"]) < -1e-6 or float(row["p_output_w"]) > available + 1e-3:
            raise ValueError("光伏实际有功超出可用功率范围")
        if "inverter_va" in metadata and math.hypot(float(row["p_output_w"]), float(row["q_output_var"])) > metadata["inverter_va"] + 1e-2:
            raise ValueError("逆变器实际输出超出额定容量")
    def values(key):
        return [float(row[key]) for row in rows]
    p = values("p_output_w")
    q = values("q_output_var")
    high, low = values("v_max_pu"), values("v_min_pu")
    pairs = list(zip(values("p_command_w"), values("q_command_var")))
    transitions = sum(any(abs(a - b) > 1e-3 for a, b in zip(before, after)) for before, after in zip(pairs, pairs[1:]))
    return dict(samples=len(rows), duration_s=len(rows) * dt, min_voltage_pu=min(low), max_voltage_pu=max(high),
                overvoltage_sample_seconds=sum(v > 1.05 + 1e-9 for v in high) * dt,
                undervoltage_sample_seconds=sum(v < 0.95 - 1e-9 for v in low) * dt,
                overvoltage_pu_seconds=sum(max(0.0, v - 1.05) for v in high) * dt,
                curtailed_kwh=sum(max(0.0, available - value) for value in p) * dt / 3_600_000.0,
                delivered_pv_kwh=sum(p) * dt / 3_600_000.0,
                loss_kwh=sum(values("loss_w")) * dt / 3_600_000.0,
                reactive_absorption_kvarh=sum(max(0.0, -value) for value in q) * dt / 3_600_000.0,
                setpoint_transitions=transitions,
                control_actions=int(sum(values("control_actions"))))


def analyze(directory):
    directory = pathlib.Path(directory)
    metadata = json.loads((directory / "run.json").read_text())
    with (directory / "samples.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    metrics = evaluate(rows, metadata)
    audits = json.loads((directory / "audit.json").read_text())
    metrics["audit_state_counts"] = {state: sum(a["state"] == state for a in audits) for state in sorted({a["state"] for a in audits})}
    metrics["sha256"] = {name: hashlib.sha256((directory / name).read_bytes()).hexdigest()
                         for name in ["samples.csv", "voltages.csv", "audit.json"]}
    (directory / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n")
    return metrics


if __name__ == "__main__":
    for directory in sys.argv[1:]:
        print(directory, json.dumps(analyze(directory), ensure_ascii=False))
