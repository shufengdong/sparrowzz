"""独立复算原生 RSDss 全日轨迹、真实双 AOE 审计及日前数学约束。"""

import argparse
import collections
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
csv.field_size_limit(16 * 1024 * 1024)


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def sha256(path):
    """流式计算冻结文件身份，避免把可执行文件整体读入内存。"""
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024*1024), b""):
            result.update(block)
    return result.hexdigest()


def safe_member(root, name):
    candidate = root / name
    if Path(name).is_absolute() or not candidate.resolve().is_relative_to(root.resolve()) or not candidate.is_file():
        raise ValueError(f"身份清单文件缺失或越界：{name}")
    return candidate


def check_hash_map(root, values, expected=None):
    if not values or not isinstance(values, dict):
        raise ValueError("身份清单为空或格式错误")
    for name, expected_hash in values.items():
        if not isinstance(expected_hash, str) or len(expected_hash) != 64 or any(ch not in "0123456789abcdef" for ch in expected_hash):
            raise ValueError(f"非法SHA-256：{name}")
        if sha256(safe_member(root, name)) != expected_hash:
            raise ValueError(f"冻结身份不符：{name}")
    if expected is not None and {str(Path(name)) for name in values} != set(expected):
        raise ValueError("身份清单未完整覆盖被冻结文件或有多余文件")
    return values


def check_hash_manifest(path, root, expected):
    values = {}
    for line in path.read_text().splitlines():
        if len(line) < 67 or line[64:66] not in ["  ", " *"]:
            raise ValueError(f"SHA清单格式错误：{path}")
        name, value = line[66:], line[:64]
        if name in values:
            raise ValueError(f"SHA清单文件重复：{name}")
        values[name] = value
    return check_hash_map(root, values, expected)


def check_reference_identity(reference_root):
    frozen = reference_root / "_inputs"
    identity = json.loads((frozen / "identity.json").read_text())
    expected = {str(path.relative_to(frozen)) for path in frozen.rglob("*") if path.is_file() and path.name != "identity.json"}
    check_hash_map(frozen, identity, expected)
    execution = json.loads((reference_root / "execution.json").read_text())
    if execution["binary_sha256"] != identity["ieee123_microgrid_aoe"]:
        raise ValueError("基准execution与冻结可执行文件身份不符")
    records = execution["records"]
    actual = {(row["scenario"], row["policy"]) for row in records}
    catalog = json.loads((frozen / "case/scenarios.json").read_text())
    expected_jobs = {(row["name"], policy) for row in catalog["scenarios"] for policy in ["optimized", "rule"]}
    if len(records) != len(actual) or actual != expected_jobs:
        raise ValueError("基准execution必须完整覆盖12×2且不重复")
    hashes = {row["name"]: row["sha256"] for row in catalog["scenarios"]}
    for record in records:
        if record["returncode"] != 0 or record["input_sha256"] != hashes[record["scenario"]]:
            raise ValueError("基准执行失败或实际场景身份不符")
        scenario = frozen / "case/scenarios" / f"{record['scenario']}.json"
        if sha256(scenario) != record["input_sha256"]:
            raise ValueError("基准execution与实际场景输入不符")
        command = record["command"]
        expected_command = [str(frozen/"ieee123_microgrid_aoe"), str(frozen/"case"), str(scenario), record["policy"],
                            str(reference_root/record["scenario"]/record["policy"])]
        if len(command)!=5 or any((actual!=expected if index==3 else Path(actual).resolve()!=Path(expected).resolve())
                                  for index,(actual,expected) in enumerate(zip(command,expected_command))):
            raise ValueError("基准实际命令与冻结binary、案例、输入或输出身份不符")
        safe_member(reference_root, record["log"])
        summary = json.loads((reference_root / record["scenario"] / record["policy"] / "summary.json").read_text())
        if summary["scenario"] != record["scenario"] or summary["policy"] != record["policy"] or summary["steps"] != 1440 or not summary["complete_day"] or summary["energy_commits"]!=1440 or summary["initialization_solver_calls"]!=int(record["policy"]=="optimized") or not summary["terminal_soc_ok"]:
            raise ValueError("基准summary与执行身份不符或不是完整日")
    return identity, execution


def check_native_identity(directory, reference):
    scenario, policy = directory.parent.name, directory.name
    frozen = directory / "_inputs"
    case_root = frozen / "case"
    case_files = {str(path.relative_to(case_root)) for path in case_root.rglob("*") if path.is_file()}
    check_hash_manifest(frozen / "case-sha256.txt", case_root, case_files)
    check_hash_manifest(frozen / "binary-sha256.txt", frozen, {"tensoreval"})
    core = frozen / "core-source"
    core_files = {str(path.relative_to(core)) for path in core.rglob("*") if path.is_file()}
    check_hash_manifest(frozen / "core-source-sha256.txt", core, core_files)
    if (frozen / "scenario.txt").read_text().strip() != scenario or (frozen / "policy.txt").read_text().strip() != policy:
        raise ValueError("原生输出目录与冻结场景/策略身份不符")
    spec = list(rows(frozen / "spec.csv"))
    config = case_root / "native/cases" / scenario / f"{policy}.json"
    if len(spec) != 1 or set(spec[0]) != {"config_json"} or Path(spec[0]["config_json"]).resolve() != config.resolve():
        raise ValueError("实际RSDss spec与冻结配置不符")
    # 相同物理基准必须来自同一原模型、点表、模板、来源与场景字节。
    baseline_case = reference.parent.parent / "_inputs/case"
    for name in ["points.json", "scenarios.json", "source-lock.json", "IEEELineCodes.DSS", f"scenarios/{scenario}.json"]:
        if sha256(case_root / name) != sha256(baseline_case / name):
            raise ValueError(f"原生与新鲜基准输入不一致：{name}")
    for prefix in ["source", "templates", "aoes"]:
        left = {str(p.relative_to(case_root / prefix)) for p in (case_root / prefix).rglob("*") if p.is_file()}
        right = {str(p.relative_to(baseline_case / prefix)) for p in (baseline_case / prefix).rglob("*") if p.is_file()}
        if left != right or any(sha256(case_root / prefix / name) != sha256(baseline_case / prefix / name) for name in left):
            raise ValueError(f"原生与新鲜基准模型不一致：{prefix}")
    baseline_core = reference.parent.parent / "_inputs/core-source"
    for prefix in ["psa/src", "eig-aoe/src", "eig-expr/src"]:
        if not (core / prefix).is_dir() or not (baseline_core / prefix).is_dir():
            raise ValueError(f"缺少冻结求解内核：{prefix}")
        left = {str(p.relative_to(core / prefix)) for p in (core / prefix).rglob("*") if p.is_file()}
        right = {str(p.relative_to(baseline_core / prefix)) for p in (baseline_core / prefix).rglob("*") if p.is_file()}
        if left != right or any(sha256(core / prefix / name) != sha256(baseline_core / prefix / name) for name in left):
            raise ValueError(f"原生与新鲜基准使用了不同求解内核：{prefix}")
    return sha256(config), sha256(case_root / "points.json")


def check_actual_inputs(directory, scenario, accepted):
    name = directory.parent.name
    source = directory / "_inputs/case/native/cases" / name / "inputs.csv"
    actual = list(rows(source))
    if len(actual) != 1440 or len(accepted) != 1440 or len(scenario["actual"]) != 1440:
        raise ValueError("输入CSV、原场景与接受轨迹必须都为1440行")
    expected_keys = {"request_id", "now_ms", "dt_ms", "minute", "load_factor", "phase_factor_1", "phase_factor_2", "phase_factor_3", "pv_available_kw", "tariff", "grid_available"}
    for index, (csv_row, event, output) in enumerate(zip(actual, scenario["actual"], accepted)):
        if set(csv_row) != expected_keys:
            raise ValueError("输入CSV列合同变化")
        expected = dict(request_id=f"minute_{index:04}", now_ms=index*60000, dt_ms=60000, minute=event["minute"],
                        load_factor=event["load_factor"], pv_available_kw=event["pv_available_kw"], tariff=event["tariff"], grid_available=int(event["grid_available"]))
        expected.update({f"phase_factor_{i}": factor for i, factor in enumerate(event["phase_factor"], 1)})
        values = json.loads(output["values_json"])
        if output["request_id"] != csv_row["request_id"] or float(output["now_ms"]) != float(csv_row["now_ms"]):
            raise ValueError(f"分钟{index}接受轨迹请求与实际输入CSV不符")
        for key, value in expected.items():
            if key == "request_id":
                if csv_row[key] != value:
                    raise ValueError(f"分钟{index}输入request_id不符")
            elif not math.isfinite(float(csv_row[key])) or float(csv_row[key]) != value or values[key] != value:
                raise ValueError(f"分钟{index}原场景、实际CSV与接受值不符：{key}")


def check_config_inputs(config, scenario, policy):
    """独立连接原场景的96段预测、设备参数与实际注入常量。"""
    battery = scenario["battery"]
    expected = {"power_limit": battery["power_kw"], "energy_capacity": battery["energy_kwh"],
                "eta_charge": battery["eta_charge"], "eta_discharge": battery["eta_discharge"],
                "soc_min": battery["soc_min"], "soc_max": battery["soc_max"], "soc_initial": battery["soc_initial"],
                "terminal_target": max(battery["soc_initial"], battery["soc_terminal"]), "soc_terminal": battery["soc_terminal"],
                "battery_phase_rating_kva": 800/3, "idle_kw": 8, "policy_optimized": int(policy=="optimized"),
                "study_end_s": sum(slot["duration_h"]*3600 for slot in scenario["forecast"])}
    for t, slot in enumerate(scenario["forecast"]):
        for name,value in [("duration",slot["duration_h"]),("connected",int(slot["grid_connected"])),
                           ("load_a",slot["load_kw"][0]),("load_b",slot["load_kw"][1]),("load_c",slot["load_kw"][2]),
                           ("available",slot["pv_available_kw"]),("price",slot["tariff"])]:
            expected[f"{name}_{t}"]=value
    if config["constants"] != expected:
        raise ValueError("配置注入常量与原场景预测、设备参数或策略身份不符")
    if config["initial_state"] != dict(soc=battery["soc_initial"],normal_on=1,important_on=1,grid_connected=1,storage_gfm=0,accepted_steps=0):
        raise ValueError("配置初始物理状态与原场景不符")
    if config["expected_initialization_solvers"] != int(policy=="optimized") or config["para"]["line_model"]!="exact" or config["para"]["algorithm"]!="newton":
        raise ValueError("配置求解次数或原生物理模型不符")


def close(actual, expected, tolerance, label, errors, maxima):
    delta = abs(actual - expected)
    maxima[label] = max(maxima[label], delta)
    if not math.isfinite(actual) or delta > tolerance:
        errors.append(f"{label} 差 {delta:.8g} 超 {tolerance}")


def truth(value):
    return str(value).lower() in ["true", "1", "1.0"]


def expected_values(row, values, before, after, commands):
    return dict(minute=values["minute"], hour=values["minute"]/60, grid_connected=bool(values["candidate_grid_connected"]),
                model="grid" if values["candidate_grid_connected"] else "island", tariff=values["tariff"], load_factor=values["load_factor"],
                pv_available_kw=values["pv_available_kw"], plan_battery_kw=commands["trace_plan_battery_kw"], command_battery_kw=commands["cmd_battery_kw"],
                actual_battery_kw=values["actual_battery_kw"], command_pv_kw=commands["cmd_pv_kw"], actual_pv_kw=values["actual_pv_kw"],
                pcc_a_kw=values["pcc_a_kw"], pcc_b_kw=values["pcc_b_kw"], pcc_c_kw=values["pcc_c_kw"], soc_start=before["soc"], soc_end=after["soc"],
                normal_on=bool(values["candidate_normal_on"]), important_on=bool(values["candidate_important_on"]), requested_load_kw=values["requested_load_kw"],
                served_load_kw=values["served_load_kw"], critical_requested_kw=values["critical_requested_kw"], critical_served_kw=values["critical_served_kw"],
                normal_requested_kw=values["normal_requested_kw"], important_requested_kw=values["important_requested_kw"], loss_kw=values["loss_kw"],
                min_v_pu=values["min_v_pu"], max_v_pu=values["max_v_pu"], control_iterations=float(row["attempts"]))


def check_plan(initialization, solvers, scenario, policy, reference, errors, maxima):
    if len(initialization) != 2 or {int(float(r["model_id"])) for r in initialization} != {70001, 70002}:
        errors.append("初始化必须恰好有两模型各一次扫描")
    if len(solvers) != int(policy == "optimized"):
        errors.append("优化必须初始化求解一次，规则不能执行求解")
    actions = []
    for record in initialization:
        if record["phase"] != "initialize" or float(record["now_ms"]) != 0:
            errors.append("初始化阶段或时钟错误")
        raw = json.loads(record["pass_json"])
        if raw["commands"]:
            errors.append("初始化发布了设备命令")
        actions.extend(raw["actions"])
    candidates = [result["num_result"] for start, end, result in actions if [start, end] == [10, 11]]
    if policy == "rule":
        if candidates:
            errors.append("规则策略发布了优化计划")
        return None
    if len(solvers) != 1 or solvers[0]["status"] != "optimal" or solvers[0]["phase"] != "initialize":
        errors.append("缺少唯一真实初始化最优 MILP 审计")
        return None
    if len(candidates) != 1:
        errors.append("缺少唯一日前 MILP 动作结果")
        return None
    values = candidates[0]
    names = {f"{kind}_{t}_{p}" for kind in "cdg" for t in range(96) for p in range(3)}
    names |= {f"{kind}_{t}" for kind in ["pv", "soc", "mode"] for t in range(96)}
    if set(values) != names or not all(math.isfinite(v) for v in values.values()):
        errors.append("日前计划变量集合必须完整且恰好1152个有限数值")
        return None
    battery = scenario["battery"]
    previous = battery["soc_initial"]
    full_objective = 0.0
    for t, slot in enumerate(scenario["forecast"]):
        charge = [values[f"c_{t}_{p}"] for p in range(3)]
        discharge = [values[f"d_{t}_{p}"] for p in range(3)]
        grid = [values[f"g_{t}_{p}"] for p in range(3)]
        pv, soc, mode = (values[f"{key}_{t}"] for key in ["pv", "soc", "mode"])
        if min(charge+discharge) < -1e-5 or max(charge+discharge) > battery["power_kw"]/3+1e-5:
            errors.append(f"计划{t}段逐相充放电越限")
        if abs(mode-round(mode)) > 1e-6 or not -1e-6 <= mode <= 1+1e-6 or min(sum(charge), sum(discharge)) > 1e-5:
            errors.append(f"计划{t}段充放电互斥或整数模式无效")
        if sum(charge) > battery["power_kw"]*mode+1e-5 or sum(discharge) > battery["power_kw"]*(1-mode)+1e-5:
            errors.append(f"计划{t}段模式功率约束无效")
        if not -1e-5 <= pv <= slot["pv_available_kw"]+1e-5 or not battery["soc_min"]-1e-5 <= soc <= battery["soc_max"]+1e-5:
            errors.append(f"计划{t}段PV或SOC越界")
        expected_soc = previous + slot["duration_h"]*(sum(charge)*battery["eta_charge"]-sum(discharge)/battery["eta_discharge"])/battery["energy_kwh"]
        close(soc, expected_soc, 1e-8, "plan_soc_residual", errors, maxima)
        for p in range(3):
            close(grid[p]+pv/3+discharge[p]-charge[p], slot["load_kw"][p]+0.5, 1e-5, "plan_phase_balance_kw", errors, maxima)
            if abs(discharge[p]-charge[p]) > battery["power_kw"]/3+1e-5:
                errors.append(f"计划{t}段电池端口越限")
            if slot["grid_connected"]:
                if grid[p] < 1-1e-5 or abs(discharge[p]-charge[p]-(sum(discharge)-sum(charge))/3) > 1e-5:
                    errors.append(f"计划{t}段并网逐相约束失败")
            elif abs(grid[p]) > 1e-5:
                errors.append(f"计划{t}段离网PCC非零")
        full_objective += slot["duration_h"]*(slot["tariff"]*sum(grid)+0.01*(sum(charge)+sum(discharge))+0.00001*(slot["pv_available_kw"]-pv))
        previous = soc
    if previous < max(battery["soc_initial"], battery["soc_terminal"])-1e-5:
        errors.append("日前终值SOC不足")
    constant = sum(slot["duration_h"]*slot["pv_available_kw"]*0.00001 for slot in scenario["forecast"])
    close(full_objective, float(solvers[0]["objective"])+constant, 1e-5, "plan_objective_recompute", errors, maxima)
    baseline_plan = json.loads((reference / "plan.json").read_text())
    close(full_objective, baseline_plan["objective"], 1e-4, "baseline_plan_objective", errors, maxima)
    return full_objective


def check_voltage(directory, reference, errors, maxima):
    baseline = reference / "voltages.csv.gz"
    opener = gzip.open if baseline.exists() else open
    if not baseline.exists():
        baseline = reference / "voltages.csv"
    count = 0
    with opener(baseline, "rt", newline="") as stream:
        old_groups = itertools.groupby(csv.DictReader(stream), key=lambda r: int(r["minute"]))
        new_rows = (r for r in rows(directory / "voltage.csv") if r["phase"] in ["1", "2", "3"])
        new_groups = itertools.groupby(new_rows, key=lambda r: int(r["request_id"].split("_")[-1]))
        for old_item, new_item in itertools.zip_longest(old_groups, new_groups):
            if old_item is None or new_item is None:
                errors.append("母线相电压时间网格不完整")
                break
            minute, left = old_item
            other, right = new_item
            if minute != other:
                errors.append("母线相电压分钟次序不同")
            a = {(r["bus"].lower(), r["phase"]): r for r in left}
            b = {(r["bus"].lower(), r["phase"]): r for r in right}
            if a.keys() != b.keys():
                errors.append(f"分钟{minute}母线相集合变化")
                continue
            for key in a:
                close(float(b[key]["v_mag"]), float(a[key]["v_v"]), 1e-4, "all_bus_voltage_v", errors, maxima)
                close(float(b[key]["v_pu"]), float(a[key]["v_pu"]), 1e-8, "all_bus_voltage_pu", errors, maxima)
                count += 1
    return count


def check_passes(directory, attempts, available, points, errors, config_hash, points_hash, accepted_values=None, battery=None):
    scans = collections.Counter()
    feedback = collections.defaultdict(list)
    proposal = collections.defaultdict(list)
    candidates = {}
    models = {70001: hashlib.sha256((directory / "_inputs/case/aoes/grid.csv").read_bytes()).hexdigest(),
              70002: hashlib.sha256((directory / "_inputs/case/aoes/island.csv").read_bytes()).hexdigest()}
    for record in rows(directory / "passes.csv"):
        phase = record["phase"]
        minute = int(record["request_id"].split("_")[-1])
        attempt, model = int(float(record["attempt"])), int(float(record["model_id"]))
        if record["config_sha256"] != config_hash or record["points_sha256"] != points_hash:
            errors.append("扫描配置或点表哈希与冻结身份不符")
        if record["model_sha256"] != models[model] or float(record["now_ms"]) != minute*60000:
            errors.append("扫描模型哈希或仿真时钟不符")
        raw = json.loads(record["pass_json"])
        if phase in ["feedback", "commit"] and accepted_values is not None:
            candidate = json.loads(record["candidate_values_json"])
            key = (minute, attempt)
            if key in candidates and candidates[key] != candidate:
                errors.append(f"分钟{minute}同一试算的模型反馈或提交物理读数不一致")
            candidates[key] = candidate
            if candidate["candidate_valid"] != 1 or candidate["soc"] != accepted_values[minute]["soc"] or candidate["minute"] != minute or candidate["time_s"] != minute*60:
                errors.append(f"分钟{minute}试算使用了错误旧状态或物理时钟")
            net = candidate["actual_battery_kw"]+8
            expected_soc = candidate["soc"]-(net/battery["eta_discharge"] if net>=0 else net*battery["eta_charge"])/60/battery["energy_kwh"]
            if abs(candidate["candidate_soc"]-expected_soc)>2e-13:
                errors.append(f"分钟{minute}候选SOC重复积分或未使用实际端口功率")
            if phase=="commit" and candidate != accepted_values[minute]:
                errors.append(f"分钟{minute}接受轨迹与实际提交候选不同")
        scans[(minute, attempt, phase, model)] += 1
        if phase != "initialize" and raw["solvers"]:
            errors.append("分钟控制阶段重复调用求解器")
        for _, _, action in raw["actions"]:
            if action["start_time"] != minute*60000 or action["end_time"] != minute*60000:
                errors.append("AOE动作推进了物理时间")
        commands = [(points[int(c["point_id"])], c["value"], model) for c in raw["commands"]]
        if phase in ["initialize", "commit"] and commands:
            errors.append("初始化或提交阶段发布了命令")
        if phase == "feedback":
            feedback[(minute, attempt)].extend(commands)
        if phase == "proposal":
            proposal[(minute, attempt)].extend(commands)
    for model in models:
        if scans.pop((0, 0, "initialize", model), 0) != 1:
            errors.append("初始化扫描次数错误")
    physical = {"cmd_battery_kw", "cmd_pv_kw", "cmd_normal_on", "cmd_important_on", "cmd_grid_connected", "cmd_storage_gfm"}
    for minute, count in enumerate(attempts):
        active = 70001 if available[minute] else 70002
        for attempt in range(count):
            for phase in ["proposal", "feedback"]:
                for model in models:
                    if scans.pop((minute, attempt, phase, model), 0) != 1:
                        errors.append(f"分钟{minute}双AOE扫描缺失或重复")
            decision = feedback.pop((minute, attempt), [])
            if decision != [("step_decision", int(attempt == count-1), active)]:
                errors.append(f"分钟{minute}重试或接受决定与轨迹不一致")
            commands = proposal.pop((minute, attempt), [])
            actual = [(alias, value, owner) for alias, value, owner in commands if alias in physical]
            if len(actual) != 6 or {r[0] for r in actual} != physical or any(r[2] != active for r in actual):
                errors.append(f"分钟{minute}物理命令所有权不完整")
        for model in models:
            if scans.pop((minute, count-1, "commit", model), 0) != 1:
                errors.append(f"分钟{minute}提交不是唯一双模型扫描")
    if scans or proposal or feedback:
        errors.append("存在接受轨迹之外的扫描或命令")
    if accepted_values is not None and set(candidates)!={(minute,attempt) for minute,count in enumerate(attempts) for attempt in range(count)}:
        errors.append("实际试算反馈读数不完整")


def check_one(directory, reference):
    scenario_name, policy = directory.parent.name, directory.name
    config_hash, points_hash = check_native_identity(directory, reference)
    frozen = directory / "_inputs/case"
    scenario = json.loads((frozen / "scenarios" / f"{scenario_name}.json").read_text())
    config = json.loads((frozen / "native/cases" / scenario_name / f"{policy}.json").read_text())
    battery = scenario["battery"]
    check_config_inputs(config, scenario, policy)
    errors, maxima = [], collections.defaultdict(float)
    attempts, available = [], []
    baseline_rows = list(rows(reference / "measurements.csv"))
    device_rows = list(rows(reference / "devices.csv"))
    accepted = list(rows(directory / "steps.csv"))
    if len(accepted) != 1440 or len(baseline_rows) != 1440 or len(device_rows) != 1440:
        raise ValueError(f"{scenario_name}/{policy}: 不是完整1440分钟轨迹")
    check_actual_inputs(directory, scenario, accepted)
    previous = dict(config["initial_state"])
    cost = throughput = 0.0
    max_kva = 0.0
    min_v, max_v = math.inf, 0.0
    min_soc, max_soc = battery["soc_initial"], battery["soc_initial"]
    min_pcc = [math.inf]*3
    critical_min, control_actions_max = math.inf, 0.0
    for minute, record in enumerate(accepted):
        values, before, after, commands = (json.loads(record[key]) for key in ["values_json", "state_before_json", "state_after_json", "commands_json"])
        count = int(float(record["attempts"]))
        attempts.append(count)
        available.append(scenario["actual"][minute]["grid_available"])
        if record["request_id"] != f"minute_{minute:04}" or float(record["now_ms"]) != minute*60000 or not 1 <= count <= 20:
            errors.append(f"分钟{minute}时钟或试算次数错误")
        if before != previous or after["accepted_steps"] != minute+1:
            errors.append(f"分钟{minute}状态不连续或重复提交")
        actual = expected_values(record, values, before, after, commands)
        for key, value in actual.items():
            expected = baseline_rows[minute][key]
            if isinstance(value, bool):
                if value != truth(expected):
                    errors.append(f"分钟{minute}离散值{key}改变")
            elif isinstance(value, str):
                if value != expected:
                    errors.append(f"分钟{minute}字符串{key}改变")
            else:
                tolerance = 0 if key in ["minute", "control_iterations"] else 2e-8 if key.startswith("soc_") else 1e-8 if key.endswith("_pu") else 1e-4
                close(value, float(expected), tolerance, key, errors, maxima)
        net = values["actual_battery_kw"]+8
        expected_soc = before["soc"]-(net/battery["eta_discharge"] if net >= 0 else net*battery["eta_charge"])/60/battery["energy_kwh"]
        close(after["soc"], expected_soc, 2e-13, "single_commit_soc", errors, maxima)
        close(values["candidate_soc"], expected_soc, 2e-13, "candidate_soc", errors, maxima)
        if not battery["soc_min"]-1e-7 <= after["soc"] <= battery["soc_max"]+1e-7:
            errors.append(f"分钟{minute}SOC越界")
        if values["candidate_grid_connected"] != available[-1] or values["candidate_storage_gfm"] == available[-1]:
            errors.append(f"分钟{minute}真实模式错误")
        if values["critical_energized_count"] != 3 or values["control_actions"] != 0:
            errors.append(f"分钟{minute}关键负荷失电或自动控制未冻结")
        for phase in "abc":
            p, q = values[f"battery_{phase}_kw"], values[f"battery_{phase}_kvar"]
            max_kva = max(max_kva, math.hypot(p, q))
            if math.hypot(p, q) > 800/3+1e-3:
                errors.append(f"分钟{minute}储能逐相容量越界")
            pcc = values[f"pcc_{phase}_kw"]
            if available[-1] and pcc < -1e-6 or not available[-1] and abs(pcc) > 1e-7:
                errors.append(f"分钟{minute}PCC逐相边界无效")
            for key in [f"battery_{phase}_kw", f"battery_{phase}_kvar", f"pv_{phase}_kw"]:
                close(values[key], float(device_rows[minute][key]), 1e-4, key, errors, maxima)
        for phase, group in zip("abc", ["normal", "important", "critical"]):
            close(values[f"{group}_served_kw"], float(device_rows[minute][f"load_{phase}_kw"]), 1e-4, f"load_{phase}_kw", errors, maxima)
        cost += sum(values[f"pcc_{phase}_kw"] for phase in "abc")*values["tariff"]/60 if available[-1] else 0
        throughput += abs(net)/60
        min_v, max_v = min(min_v,values["min_v_pu"]), max(max_v,values["max_v_pu"])
        min_soc, max_soc = min(min_soc,after["soc"]), max(max_soc,after["soc"])
        critical_min=min(critical_min,values["critical_energized_count"])
        control_actions_max=max(control_actions_max,values["control_actions"])
        if available[-1]:
            min_pcc=[min(old,values[f"pcc_{phase}_kw"]) for old,phase in zip(min_pcc,"abc")]
        previous = after
    if previous["soc"] < battery["soc_terminal"]-1e-5:
        errors.append("全天终值SOC不满足要求")
    baseline_summary = json.loads((reference / "summary.json").read_text())
    close(cost, baseline_summary["purchase_cost_yuan"], 1e-4, "purchase_cost_yuan", errors, maxima)
    close(throughput, baseline_summary["battery_ac_throughput_kwh"], 1e-4, "battery_ac_throughput_kwh", errors, maxima)
    close(previous["soc"], baseline_summary["terminal_soc"], 2e-8, "terminal_soc", errors, maxima)
    initialization = list(rows(directory / "initialization.csv"))
    passes_initialization = [r for r in rows(directory / "passes.csv") if r["phase"] == "initialize"]
    def initial_identity(record):
        # 初始化无物理候选；CSV全空列和混合JSON列的空值编码可能不同。
        candidate = record.get("candidate_values_json", "")
        if candidate not in ["", "null"]:
            errors.append("初始化表含不应存在的物理候选")
        return {key:value for key,value in record.items() if key!="candidate_values_json"}
    if [initial_identity(r) for r in initialization] != [initial_identity(r) for r in passes_initialization]:
        errors.append("独立初始化表与实际passes初始化审计不一致")
    solvers=list(rows(directory / "solvers.csv"))
    full_objective = check_plan(initialization, solvers, scenario, policy, reference, errors, maxima)
    points = {p["id"]: p["alias"] for p in json.loads((frozen / "points.json").read_text())["points"]}
    check_passes(directory, attempts, available, points, errors, config_hash, points_hash, [json.loads(r["values_json"]) for r in accepted], battery)
    voltage_count = check_voltage(directory, reference, errors, maxima)
    return dict(scenario=scenario_name, policy=policy, passed=not errors, errors=errors[:30], error_count=len(errors),
                steps=len(accepted), physical_trials=sum(attempts), initialization_solvers=len(solvers), energy_commits=previous["accepted_steps"],
                min_microgrid_v_pu=min_v,max_microgrid_v_pu=max_v,min_soc=min_soc,max_soc=max_soc,min_pcc_phase_kw=min_pcc,
                critical_energized_min=critical_min,control_actions_max=control_actions_max,
                voltage_samples=voltage_count, terminal_soc=previous["soc"], purchase_cost_yuan=cost, max_battery_phase_kva=max_kva,
                full_objective=full_objective, maximum_differences=dict(maxima), reference=str(reference),
                config_sha256=config_hash, points_sha256=points_hash,
                binary_sha256=(directory/"_inputs/binary-sha256.txt").read_text().split()[0],
                case_manifest_sha256=sha256(directory/"_inputs/case-sha256.txt"),
                core_manifest_sha256=sha256(directory/"_inputs/core-source-sha256.txt"),
                actual_input_sha256=sha256(frozen/"native/cases"/scenario_name/"inputs.csv"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("reference", type=Path, help="本次从最新原示例重新生成的12×2完整日输出")
    parser.add_argument("--scenario", action="append")
    parser.add_argument("--policy", action="append", choices=["optimized", "rule"])
    args = parser.parse_args()
    check_reference_identity(args.reference)
    names = [r["name"] for r in json.loads((args.reference/"_inputs/case/scenarios.json").read_text())["scenarios"]]
    if len(names)!=12 or len(set(names))!=12:
        raise ValueError("冻结基准必须恰好有12个不同场景")
    records = []
    for name in names:
        if args.scenario and name not in args.scenario:
            continue
        for policy in args.policy or ["optimized", "rule"]:
            try:
                record = check_one(args.results / name / policy, args.reference / name / policy)
            except (KeyError, OSError, ValueError, StopIteration) as error:
                record = dict(scenario=name, policy=policy, passed=False, errors=[str(error)])
            records.append(record)
            print(name, policy, "通过" if record["passed"] else record["errors"], flush=True)
    binary_hashes = {r["binary_sha256"] for r in records if r["passed"]}
    full_required = not args.scenario and not args.policy
    result = dict(passed=bool(records) and all(r["passed"] for r in records) and len(binary_hashes)==1 and (not full_required or len(records)==24), complete_suite=len(records) == 24,
                  binary_sha256=next(iter(binary_hashes)) if len(binary_hashes)==1 else None,
                  baseline=str(args.reference.resolve()), verifier_sha256=sha256(Path(__file__)),
                  reference_identity_sha256=sha256(args.reference/"_inputs/identity.json"),
                  reference_execution_sha256=sha256(args.reference/"execution.json"), records=records)
    args.results.mkdir(parents=True, exist_ok=True)
    (args.results / "native-migration.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n")
    if not result["passed"]:
        raise SystemExit("原生迁移验收未通过")


if __name__ == "__main__":
    main()
