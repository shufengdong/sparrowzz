"""校验联合结果身份，以独立 PYPOWER 和原输入物理方程审计全天结果。"""
import argparse
import copy
import csv
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import sys
import time

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from pypower.api import ppoption, runpf

ROOT = Path(os.environ["EIG_RS_ROOT"]).resolve()
sys.path.insert(0, str(ROOT / "psa/tests/tsa/tools"))
from compare_results import physical_audit
from run_pypower import runopf_empty_vector_compat
sys.path.insert(0, str(ROOT / "psa-helics/examples/td_pypower"))
from compare_official import curve_metrics
from prepare_official import verify_files


def read_artifact(root, artifact):
    """拒绝越根及符号链接，并核对实际字节身份。"""
    root = Path(root).resolve()
    relative = Path(artifact["path"])
    if relative.is_absolute() or any(part in (".", "..") for part in relative.parts):
        raise ValueError("结果文件路径非法")
    current = root
    for part in relative.parts:
        current /= part
        if current.is_symlink():
            raise ValueError("结果路径含符号链接")
    if not current.resolve().is_relative_to(root):
        raise ValueError("结果路径越根")
    raw = current.read_bytes()
    if len(raw) != artifact["bytes"] or hashlib.sha256(raw).hexdigest() != artifact["sha256"]:
        raise ValueError("结果文件身份不一致")
    return raw


def load_run(root):
    root = Path(root)
    meta = json.loads((root / "metadata.json").read_bytes())
    index = (root / "steps.jsonl").read_bytes()
    if not meta["complete"] or meta["failure"] is not None or hashlib.sha256(index).hexdigest() != meta["steps_index_sha256"]:
        raise ValueError("结果未完整交付或索引被改写")
    masters, records = [], []
    for tick, line in enumerate(index.splitlines()):
        record = json.loads(read_artifact(root, json.loads(line)))
        if record["run_id"] != meta["run_id"] or record["case_digest"] != meta["case_digest"] or record["tick"] != tick:
            raise ValueError("逐步记录身份不一致")
        step_root = root / Path(json.loads(line)["path"]).parent
        master = json.loads(read_artifact(step_root, record["master"]))
        if master["tick"] != tick or master["time_ns"] != record["time_ns"]:
            raise ValueError("主网侧车时间不一致")
        for artifact in record["tables"]:
            read_artifact(step_root, artifact)
        for feeder in record["feeders"]:
            for artifact in feeder["frames"]:
                read_artifact(step_root, artifact)
        masters.append(master)
        records.append(record)
    if len(masters) != meta["accepted_steps"] or len(masters) != meta["written_steps"]:
        raise ValueError("接受或写出计数错误")
    grid = meta["configuration"]["request"]["scenario"]["transmission"]["grid"]
    if len(masters) != grid["ticks"] or any(row["time_ns"] != grid["start_ns"] + tick * grid["step_ns"] for tick, row in enumerate(masters)):
        raise ValueError("时间网格不完整")
    scenario = meta["configuration"]["request"]["scenario"]
    previous = None
    for master, record in zip(masters, records, strict=True):
        validate_master(master, scenario, previous, record)
        previous = master["boundary_output"]
    verify_final_tables(root, records, meta)
    return meta, masters, records


def validate_master(master, scenario, previous, record=None):
    """独立核对完整 PCC 集合、日程、实际求解负荷和电压/功率平面。"""
    links = {link["pcc_id"]: link for link in scenario["links"]}
    if not links or len(links) != len(scenario["links"]):
        raise ValueError("连接集合为空或重复")
    def indexed(rows, field, expected):
        values = {row[field]: row for row in rows}
        if len(values) != len(rows) or values.keys() != expected:
            raise ValueError("PCC、馈线或母线集合不完整")
        return values
    def complex_values(values):
        array = np.asarray(values, dtype=float)
        if array.shape != (3, 2) or not np.isfinite(array).all():
            raise ValueError("三相边界必须为有限复数")
        return array[:, 0] + 1j * array[:, 1]
    def near(actual, expected, absolute, relative=0.):
        if not np.all(np.isfinite(actual)) or not np.all(np.isfinite(expected)) or not np.all(np.abs(np.asarray(actual) - expected) <= absolute + relative * np.abs(expected)):
            raise ValueError("PCC 物理映射不一致")
    powers = indexed(master["powers"], "pcc_id", links.keys())
    incoming = indexed(master["boundary_input"], "pcc_id", links.keys())
    outgoing = indexed(master["boundary_output"], "pcc_id", links.keys())
    if previous is not None and master["boundary_input"] != previous:
        raise ValueError("显式耦合的跨 tick 边界不连续")
    tick = master["tick"]
    transmission = master["transmission"]
    grid = scenario["transmission"]["grid"]
    if tick < 0 or tick >= grid["ticks"] or master["time_ns"] != grid["start_ns"] + tick * grid["step_ns"] or transmission["tick"] != tick or transmission["time_ns"] != master["time_ns"]:
        raise ValueError("主网、联合步骤与物理网格不一致")
    mode = scenario["transmission"]["mode"]
    due = mode != "PfOnly" and tick % mode["PeriodicOpf"]["stride_ticks"] == 0
    if (transmission["opf"] is not None) != due or (transmission["opf_input"] is not None) != due:
        raise ValueError("OPF 次数或执行日程不符")
    mapped = {}
    solved_bus = {int(row[0]): row for row in transmission["pf"]["bus"]}
    feeder_pccs = None
    if record is not None:
        feeders = indexed(record["feeders"], "network_id", {link["network_id"] for link in links.values()})
        feeder_pccs = {}
        for pcc, link in links.items():
            own = indexed(feeders[link["network_id"]]["pccs"], "pcc_id", {pcc})
            feeder_pccs[pcc] = own[pcc]
    for pcc, link in links.items():
        power = complex_values(powers[pcc]["power_va"])
        e_in = complex_values(incoming[pcc]["voltage_v"])
        e_out = complex_values(outgoing[pcc]["voltage_v"])
        bus = solved_bus[link["transmission_bus"]]
        phases = np.exp(1j * np.deg2rad(np.asarray([0., -120., 120.]) + bus[8]))
        near(e_out, bus[7] * bus[9] * 1000 / math.sqrt(3) * phases, 1e-7, 1e-12)
        if previous is None:
            initial_input = (transmission["opf_input"] or transmission["input"])["data"]
            initial_bus = next(row for row in initial_input["bus"] if row[0] == link["transmission_bus"])
            initial = initial_bus[7] * link["distribution_base_kv"] * 1000 / math.sqrt(3) * link["initial_vm_scale"] * np.exp(1j * np.deg2rad(np.asarray([0., -120., 120.]) + link["initial_va_deg"]))
            near(e_in, initial, 1e-7, 1e-12)
        value = power.sum() / 1e6 * link["load_scale"]
        mapped[link["transmission_bus"]] = mapped.get(link["transmission_bus"], 0j) + value
        if feeder_pccs is not None:
            p = feeder_pccs[pcc]
            if p["phase_order"] != [1, 2, 3] or p["bus"].lower() != link["distribution_bus"].lower():
                raise ValueError("原生馈线边界或相序不符")
            v = complex_values(p["bus_voltage"])
            current = complex_values(p["current"])
            source_current = complex_values(p["source_current"])
            near(complex_values(p["voltage"]), e_in, 1e-7)
            near(complex_values(p["power"]), power, 1e-5, 1e-10)
            near(power, e_in * current.conjugate(), 1e-5, 1e-10)
            near(e_in - v, complex(link["zb_r_ohm"], link["zb_x_ohm"]) * current, 1e-5, 1e-9)
            near(source_current, current, 1e-6, 1e-9)
            near(complex_values(p["source_power"]), v * source_current.conjugate(), 1e-5, 1e-10)
    loads = indexed(master["pcc_loads"], "bus_id", mapped.keys())
    inputs = [transmission["input"]["data"]] + ([transmission["opf_input"]["data"]] if due else [])
    for bus, expected in mapped.items():
        near(complex(loads[bus]["pd_mw"], loads[bus]["qd_mvar"]), expected, 1e-10, 1e-12)
        for original in inputs:
            rows = [row for row in original["bus"] if row[0] == bus]
            if len(rows) != 1:
                raise ValueError("实际输入母线缺失或重复")
            near(complex(rows[0][2], rows[0][3]), expected, 1e-10, 1e-12)


def verify_final_tables(root, records, metadata):
    """把最终七张数据表与所有已锁定逐步投影逐列核对，另校验最终元数据。"""
    names = ("ts_bus", "ts_gen", "ts_branch", "ds_bus_phase", "ds_branch_flow", "pcc_exchange", "step_summary")
    for name in names:
        actual = pq.read_table(root / (name + ".parquet"))
        pieces = []
        for record in records:
            artifact = next((f for f in record["tables"] if f["name"] == name), None)
            if artifact is None:
                raise ValueError("逐步投影表缺失")
            pieces.append(pq.read_table(pa.BufferReader(read_artifact(root / f'steps/{record["tick"]:06}', artifact))))
        if not pieces:
            raise ValueError("缺少已锁定步骤，不能验收最终表")
        expected = pa.concat_tables(pieces)
        if actual.schema != expected.schema or actual.num_rows != expected.num_rows:
            raise ValueError("最终表行数或 schema 不符合逐步投影")
        for field in actual.schema:
            a, b = actual[field.name], expected[field.name]
            if pa.types.is_floating(field.type):
                equal = a.is_null().equals(b.is_null()) and np.array_equal(a.to_numpy(), b.to_numpy(), equal_nan=True)
            else:
                equal = a.equals(b)
            if not equal:
                raise ValueError(f"最终表 {name}.{field.name} 与锁定投影不同")
    final = pq.read_table(root / "metadata.parquet").to_pylist()
    if len(final) != 1 or final[0]["run_id"] != metadata["run_id"] or final[0]["complete"] is not True:
        raise ValueError("最终元数据未完整交付或身份错误")
    for key in ("schema_version", "case_numeric_digest", "package_digest"):
        if final[0][key] != metadata[key]:
            raise ValueError("第八表的顶层身份不一致")
    embedded = json.loads(final[0]["metadata_json"])
    if embedded != metadata:
        raise ValueError("JSON 与 Parquet 的完整最终元数据不一致")


def compare_pf(actual, reference):
    """比较全部对象，REF 对齐后比较相角和复电压，同母线机组按总量对照。"""
    a = {k: np.asarray(actual[k], dtype=float) for k in ("bus", "gen", "branch")}
    b = {k: np.asarray(reference[k], dtype=float) for k in a}
    maxima, checks = {}, []
    def near(name, values, expected, absolute, relative=0.):
        delta = np.abs(values - expected)
        maxima[name] = float(np.max(delta, initial=0.))
        checks.append(bool(np.isfinite(delta).all() and np.all(delta <= absolute + relative * np.abs(expected))))
    if any(a[k].shape[0] != b[k].shape[0] for k in a) or not np.array_equal(a["bus"][:, 0], b["bus"][:, 0]):
        return dict(passed=False, maxima={"object_identity": 1})
    ref = np.flatnonzero(b["bus"][:, 1] == 3)[0]
    angle = a["bus"][:, 8] - a["bus"][ref, 8] + b["bus"][ref, 8]
    near("vm_pu", a["bus"][:, 7], b["bus"][:, 7], 1e-6)
    near("va_deg", angle, b["bus"][:, 8], 1e-4)
    near("complex_voltage_pu", a["bus"][:, 7] * np.exp(1j * np.deg2rad(angle)), b["bus"][:, 7] * np.exp(1j * np.deg2rad(b["bus"][:, 8])), 3e-6)
    near("branch_flow_mva", a["branch"][:, 13:17], b["branch"][:, 13:17], 1e-4, 1e-6)
    near("branch_loss_mva", a["branch"][:, 13:15] + a["branch"][:, 15:17], b["branch"][:, 13:15] + b["branch"][:, 15:17], 1e-4, 1e-6)
    buses = sorted(set(b["gen"][:, 0]))
    sums = [np.asarray([g[g[:, 0] == bus, 1:3].sum(axis=0) for bus in buses]) for g in (a["gen"], b["gen"])]
    near("gen_bus_total_mva", *sums, 1e-4, 1e-6)
    return dict(passed=all(checks), maxima=maxima)


def ppc(case):
    return dict(version="2", baseMVA=case["base_mva"], **{k: np.asarray(case[k], dtype=float) for k in ("bus", "gen", "branch", "gencost")})


def audit_steps(masters, meta):
    results, failures, maxima = [], [], {}
    pf_options = ppoption(PF_ALG=1, PF_TOL=1e-8, PF_MAX_IT=100, ENFORCE_Q_LIMS=False, VERBOSE=0, OUT_ALL=0)
    opf_options = ppoption(OPF_ALG=560, OPF_VIOLATION=1e-9, PDIPM_FEASTOL=1e-9, PDIPM_GRADTOL=1e-9,
                          PDIPM_COMPTOL=1e-9, PDIPM_COSTTOL=1e-9, PDIPM_MAX_IT=300, VERBOSE=0, OUT_ALL=0)
    pf_seconds = opf_seconds = 0.
    scenario = meta["configuration"]["request"]["scenario"]
    if len(masters) != scenario["transmission"]["grid"]["ticks"]:
        raise ValueError("独立审计要求完整的研究时间轴")
    links = {link["pcc_id"]: link for link in scenario["links"]}
    previous = None
    for master in masters:
        validate_master(master, scenario, previous)
        tick = master["tick"]
        t = master["transmission"]
        source = t["input"]["data"]
        audit = physical_audit(source, t["pf"])
        began = time.perf_counter()
        reference, success = runpf(ppc(source), pf_options)
        pf_seconds += time.perf_counter() - began
        comparison = compare_pf(t["pf"], reference)
        checks = dict(physical_pf=audit["passed"], independent_pf=bool(success) and comparison["passed"])
        for name, value in comparison["maxima"].items():
            maxima[name] = max(maxima.get(name, 0.), value)
        maxima["pf_physical_residual_pu"] = max(maxima.get("pf_physical_residual_pu", 0.), audit["max_residual"])
        row = dict(tick=tick, checks=checks, pf=audit, independent_pf=comparison)
        mapped = {}
        for power in master["powers"]:
            link = links[power["pcc_id"]]
            value = np.asarray(power["power_va"]).sum(axis=0) * link["load_scale"] / 1e6
            bus = link["transmission_bus"]
            mapped[bus] = mapped.get(bus, np.zeros(2)) + value
        mapping_error = max((float(np.max(np.abs(np.asarray([load["pd_mw"], load["qd_mvar"]]) - mapped[load["bus_id"]]))) for load in master["pcc_loads"]), default=0.)
        checks["power_mapping"] = mapping_error < 1e-10
        checks["lagged_boundary"] = previous is None or master["boundary_input"] == previous
        maxima["power_mapping_mva"] = max(maxima.get("power_mapping_mva", 0.), mapping_error)
        previous = master["boundary_output"]
        if t["opf"] is not None:
            opf = {**t["opf"]["electrical"], "objective": t["opf"]["objective"]}
            original = t["opf_input"]["data"]
            audited = physical_audit(original, opf, True)
            began = time.perf_counter()
            independent = runopf_empty_vector_compat(ppc(original), opf_options)
            opf_seconds += time.perf_counter() - began
            error = abs(float(independent["f"]) - opf["objective"])
            checks["physical_opf"] = audited["passed"]
            checks["independent_opf"] = bool(independent["success"]) and error <= 1e-3 + 1e-6 * abs(float(independent["f"]))
            row["opf"] = dict(physical=audited, reference_objective=float(independent["f"]), objective_error=error)
            maxima["opf_objective_error"] = max(maxima.get("opf_objective_error", 0.), error)
            maxima["opf_physical_residual_pu"] = max(maxima.get("opf_physical_residual_pu", 0.), audited["max_residual"])
        if not all(checks.values()):
            failures.append(row)
        results.append(row)
        if tick % 24 == 0:
            print(f"审计 tick {tick}: {checks}", flush=True)
    return dict(passed=not failures, pf_count=len(results), opf_count=sum("opf" in row for row in results), maxima=maxima,
                failures=failures, steps=results, independent_seconds=dict(pf=pf_seconds, opf=opf_seconds))


def compare_runs(masters, records, other_masters, other_records):
    if masters != other_masters:
        raise ValueError("本地与 HELICS 的原生主网输入、输出或边界不相同")
    for a, b in zip(records, other_records, strict=True):
        for af, bf in zip(a["feeders"], b["feeders"], strict=True):
            if af["pccs"] != bf["pccs"] or af["summary"] != bf["summary"]:
                raise ValueError("本地与 HELICS 的原生馈线输出不相同")
            if [(f["name"], f["sha256"]) for f in af["frames"]] != [(f["name"], f["sha256"]) for f in bf["frames"]]:
                raise ValueError("本地与 HELICS 的原生馈线结果表不相同")
    return dict(passed=True, ticks=len(masters), max_numerical_difference=0., feeder_frame_byte_identity=True)


def official_trends(official, masters, output, plot):
    lock = verify_files(official)
    if len(masters) != 288:
        raise ValueError("官方全天趋势要求完整 288 tick")
    voltage = np.loadtxt(Path(official) / "output/1a_Transmission_Voltages.csv", delimiter=",", skiprows=1)
    demand = np.loadtxt(Path(official) / "output/1a_Transmission_MW_demand.csv", delimiter=",", skiprows=1)
    times = np.arange(288) / 12
    if any(data.shape != (288, 119) or not np.isfinite(data).all() or not np.allclose(data[:, 0], times, atol=1e-10, rtol=0) for data in (voltage, demand)):
        raise ValueError("官方 CSV 时间轴或维度非法")
    actual_v = [next(row[7] for row in m["transmission"]["pf"]["bus"] if row[0] == 118) for m in masters]
    actual_p = [next(row[2] for row in m["transmission"]["input"]["data"]["bus"] if row[0] == 118) for m in masters]
    vm, pm = curve_metrics(actual_v, voltage[:, 118]), curve_metrics(actual_p, demand[:, 118])
    checks = dict(voltage_correlation=vm["correlation"] is not None and vm["correlation"] >= .99,
                  voltage_range=vm["range_difference"] <= .01, load_relative_rmse=pm["relative_rmse"] is not None and pm["relative_rmse"] <= .05)
    with (output / "curves.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["time_h", "official_voltage_pu", "tsa_dsa_voltage_pu", "official_load_mw", "tsa_dsa_load_mw"])
        writer.writerows(zip(times, voltage[:, 118], actual_v, demand[:, 118], actual_p))
    if plot:
        os.environ.setdefault("MPLCONFIGDIR", str(output / "mpl-cache"))
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib import pyplot as plt
        from matplotlib.font_manager import FontProperties
        font_file = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
        font = FontProperties(fname=str(font_file)) if font_file.exists() else FontProperties()
        figure, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
        for ax, expected, actual, label in ((axes[0], voltage[:, 118], actual_v, "PCC 电压 / pu"), (axes[1], demand[:, 118], actual_p, "主网 PCC 负荷 / MW")):
            ax.plot(times, expected, label="官方归档", linewidth=1.5)
            ax.plot(times, actual, label="PSA TSA＋DSA", linewidth=1.2)
            ax.set_ylabel(label, fontproperties=font)
            ax.legend(prop=font)
            ax.grid(alpha=.25)
        axes[1].set_xlabel("仿真时间 / 小时", fontproperties=font)
        figure.tight_layout()
        figure.savefig(output / "comparison.png", dpi=160)
        figure.savefig(output / "comparison.svg")
        plt.close(figure)
    return dict(passed=all(checks.values()), checks=checks, voltage=vm, load=pm, official_commit=lock["commit"],
                limitations=["曲线逐点原样比较，不移动首行；官方负荷 CSV 首行存在原脚本视图覆盖现象。", "官方归档使用在线调节器及 ZIP 负荷；本例使用固定控制的 IEEE123、逐设备曲线和精确线路模型。", "OPF 求解器分别为 IPOPT 与 PYPOWER PIPS；独立优化比较目标和原约束可行性，不要求同一最优点。"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "official", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--compare-run", type=Path)
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    meta, masters, records = load_run(args.run)
    result = dict(schema="psa.td.audit/1", run_id=meta["run_id"], case_digest=meta["case_digest"], package_digest=meta["package_digest"],
                  source_lock=meta["source_lock"], build_identity=meta["build_identity"],
                  environment={name: importlib.metadata.version(name) for name in ("pypower", "numpy", "scipy", "matplotlib")},
                  python=platform.python_version(), pypower_compatibility="empty-inequality-vector-v1")
    result["independent"] = audit_steps(masters, meta)
    result["official"] = official_trends(args.official, masters, args.output, args.plot)
    if args.compare_run:
        other_meta, other_masters, other_records = load_run(args.compare_run)
        if other_meta["case_digest"] != meta["case_digest"]:
            raise ValueError("比较运行不是共同案例")
        result["local_vs_helics"] = compare_runs(masters, records, other_masters, other_records)
    result["run_summaries"] = {name: json.loads((root / "run-summary.json").read_text()) for name, root in (("run", args.run), ("compare", args.compare_run)) if root is not None}
    result["passed"] = result["independent"]["passed"] and result["official"]["passed"] and result.get("local_vs_helics", {"passed": True})["passed"]
    (args.output / "metrics.json").write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "independent"}, indent=2, ensure_ascii=False))
    if not result["passed"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
