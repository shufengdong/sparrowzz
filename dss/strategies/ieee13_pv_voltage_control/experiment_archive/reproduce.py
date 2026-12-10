"""重放冻结策略并核验逐时输出；本脚本不调用 Codex 或其他语言模型。"""

import argparse
import csv
import hashlib
import json
import math
import pathlib
import subprocess

from analyze import analyze

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parents[4]
SCENARIOS = ("development", "validation", "validation_final")
VERSIONS = ("baseline", "v1", "v2", "v3")


def require_empty_output(directory):
    if directory.exists() and any(directory.iterdir()):
        raise ValueError("输出目录必须不存在或为空；请为本轮重放选择新目录")
    directory.mkdir(parents=True, exist_ok=True)


def check_file_identity(base, snapshot):
    for name, expected in snapshot.items():
        actual = hashlib.sha256((base / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"冻结文件身份改变：{name}")


def compare_metrics(actual, expected):
    """指标与登记元数据逐键核对；原始输出哈希单独核验。"""
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError("指标或元数据键集合变化")
        for key, value in expected.items():
            if key != "sha256":
                compare_metrics(actual[key], value)
    elif isinstance(expected, float):
        if not math.isfinite(actual) or not math.isclose(actual, expected, abs_tol=1e-6, rel_tol=1e-10):
            raise ValueError("积分指标或浮点元数据变化")
    elif actual != expected:
        raise ValueError("离散指标或元数据变化")


def check_frozen_inputs():
    snapshot = json.loads((BASE / "evidence/input_identity.json").read_text())
    check_file_identity(BASE, snapshot["files"])
    for filename, version, scenario_key, scenario in (
            ("frozen_v2.json", "v2", "validation_sha256", "validation"),
            ("frozen_strategy.json", "v3", "validation_final_sha256", "validation_final")):
        frozen = json.loads((BASE / filename).read_text())
        if frozen["version"] != version:
            raise ValueError("冻结策略版本变化")
        check_file_identity(BASE, {f"strategies/{version}/manifest.json": frozen["manifest_sha256"],
                                   f"scenarios/{scenario}.json": frozen[scenario_key]})


def check_voltage_rows(directory):
    with (directory / "voltages.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    grouped = {}
    for row in rows:
        value = float(row["v_pu"])
        if not math.isfinite(value):
            raise ValueError("逐相电压不是有限值")
        key = (row["bus"], row["phase"])
        time = row["time_s"]
        if key in grouped.setdefault(time, {}):
            raise ValueError("母线相身份重复")
        grouped[time][key] = value
    expected = None
    with (directory / "samples.csv").open() as stream:
        for sample in csv.DictReader(stream):
            phases = grouped.pop(sample["time_s"])
            if expected is None:
                expected = set(phases)
            if set(phases) != expected or len(phases) < 30:
                raise ValueError("母线相身份不完整")
            if abs(max(phases.values()) - float(sample["v_max_pu"])) > 1e-10:
                raise ValueError("最高电压与逐相明细不一致")
            if abs(min(phases.values()) - float(sample["v_min_pu"])) > 1e-10:
                raise ValueError("最低电压与逐相明细不一致")
    if grouped:
        raise ValueError("存在多余时点")


def compare_rows(actual, expected, numeric_tolerance, key_columns):
    """跨构建允许末位浮点差异，布尔值和行列身份必须一致。"""
    with actual.open() as stream:
        actual_rows = list(csv.DictReader(stream))
    with expected.open() as stream:
        expected_rows = list(csv.DictReader(stream))
    if len(actual_rows) != len(expected_rows):
        raise ValueError("重放行数变化")
    def keyed(rows):
        result = {tuple(row[key] for key in key_columns): row for row in rows}
        if len(result) != len(rows):
            raise ValueError("重放身份重复")
        return result
    actual_rows, expected_rows = keyed(actual_rows), keyed(expected_rows)
    if actual_rows.keys() != expected_rows.keys():
        raise ValueError("重放行身份变化")
    for identity, left in actual_rows.items():
        right = expected_rows[identity]
        if left.keys() != right.keys():
            raise ValueError("重放列集合变化")
        for key, value in left.items():
            if key in key_columns:
                if value != right[key]:
                    raise ValueError(f"重放身份变化：{key}")
                continue
            try:
                a, b = float(value), float(right[key])
            except ValueError:
                if value != right[key]:
                    raise ValueError(f"重放身份变化：{key}")
            else:
                if not math.isfinite(a) or not math.isclose(a, b, abs_tol=numeric_tolerance, rel_tol=1e-10):
                    raise ValueError(f"重放数值变化：{key} {a} != {b}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    runner, output = args.runner.resolve(), args.output.resolve()
    if output == BASE or BASE in output.parents:
        raise ValueError("重放输出应放在案例目录外，避免覆盖原始证据")
    check_frozen_inputs()
    require_empty_output(output)
    roles = json.loads((BASE / "evidence/study_roles.json").read_text())
    archived_comparison = json.loads((BASE / "evidence/comparison.json").read_text())
    report = []
    for scenario in SCENARIOS:
        for version in VERSIONS:
            destination = output / scenario / version
            destination.mkdir(parents=True, exist_ok=True)
            strategy = "none" if version == "baseline" else str(BASE / "strategies" / version)
            command = [str(runner), str(BASE / "scenarios" / f"{scenario}.json"), strategy, str(destination)]
            result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
            (destination / "command.log").write_text(result.stdout + result.stderr)
            if result.returncode:
                raise RuntimeError(f"仿真失败：{scenario}/{version}\n{result.stderr}")
            metrics = analyze(destination)
            check_voltage_rows(destination)
            reference = BASE / "results" / scenario / version
            archived_metrics = json.loads((reference / "metrics.json").read_text())
            check_file_identity(reference, archived_metrics["sha256"])
            compare_metrics(metrics, archived_metrics)
            compare_metrics(archived_metrics, archived_comparison[scenario][version])
            actual_run = json.loads((destination / "run.json").read_text())
            expected_run = json.loads((reference / "run.json").read_text())
            # 策略目录可因重定位变化，包内容身份仍须一致。
            actual_run.pop("strategy")
            expected_run.pop("strategy")
            compare_metrics(actual_run, expected_run)
            for name, keys in (("samples.csv", ("time_s",)), ("voltages.csv", ("time_s", "bus", "phase"))):
                compare_rows(destination / name, reference / name, 1e-6, keys)
            if json.loads((destination / "audit.json").read_text()) != json.loads((reference / "audit.json").read_text()):
                raise ValueError("动作审计发生变化")
            report.append(dict(scenario=scenario, version=version, evaluation_role=roles[scenario][version], status="pass", metrics=metrics,
                               byte_identical=all((destination / name).read_bytes() == (reference / name).read_bytes()
                                                  for name in ("samples.csv", "voltages.csv", "audit.json"))))
    rejection = output / "binding_rejection"
    rejection.mkdir(exist_ok=True)
    result = subprocess.run([str(runner), str(BASE / "scenarios/development.json"),
                             str(BASE / "strategies/v1_binding_error"), str(rejection)],
                            cwd=ROOT, text=True, capture_output=True)
    if result.returncode == 0 or "phase max is not valid for kind bus_vmag" not in result.stderr:
        raise ValueError("错误测点未按预期拒绝")
    if (rejection / "run.json").exists():
        raise ValueError("失败案例不应产生成功标记")
    (rejection / "command.log").write_text(result.stdout + result.stderr)
    # 同一目标再次执行必须被拒绝，且已完成证据不能被截断。
    completed = output / "validation_final" / "v3"
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in completed.iterdir() if p.is_file()}
    repeated = subprocess.run([str(runner), str(BASE / "scenarios/validation_final.json"),
                               str(BASE / "strategies/v3"), str(completed)], cwd=ROOT, text=True, capture_output=True)
    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in completed.iterdir() if p.is_file()}
    if repeated.returncode == 0 or before != after:
        raise ValueError("非空运行目录未拒绝或旧证据被修改")
    final = dict(runner_sha256=hashlib.sha256(runner.read_bytes()).hexdigest(), studies=report,
                 binding_rejection="pass", nonempty_output_rejection="pass", frozen_identity="pass", status="pass")
    (output / "verification.json").write_text(json.dumps(final, ensure_ascii=False, indent=2) + "\n")
    print(f"12 组研究重放通过，测点拒绝验证通过；逐字节一致 {sum(r['byte_identical'] for r in report)}/12")


if __name__ == "__main__":
    main()
