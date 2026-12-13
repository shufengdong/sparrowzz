"""离线展开通用快照配置和分钟输入；运行时不参与策略、潮流或能量提交。"""

import csv
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "native"
GROUPS = {"normal": ["109", "111", "112", "113", "114"], "important": ["106", "107"], "critical": ["102", "103", "104"]}
MICROGRID = ["197", "101", "102", "103", "104", "105", "106", "107", "108", "109", "110", "111", "112", "113", "114", "300", "stobus", "pvbus"]
COMMANDS = ["cmd_battery_kw", "cmd_pv_kw", "cmd_normal_on", "cmd_important_on", "cmd_grid_connected", "cmd_storage_gfm", "trace_plan_battery_kw"]


def named(name, expression):
    return {"name": name, "expression": expression}


def read(name, table, column, filters=None, aggregate="one", rows=1, **kwargs):
    return dict(name=name, table=table, filters=filters or {}, column=column, aggregate=aggregate, min_rows=rows, max_rows=rows, **kwargs)


def binding(table, element, column, expression=None, **kwargs):
    result = dict(table=table, element=element, column=column, **kwargs)
    if expression is not None:
        result["expression"] = expression
    return result


def base_config():
    patches = [binding("transformer", "*", column, value=value, column_type=kind)
               for column, value, kind in [("band", 1e12, "float"), ("rev_band", 1e12, "float"),
                                           ("v_limit", 0.0, "float"), ("max_tap_change", 0.0, "float"),
                                           ("reversible", False, "bool"), ("cogen", False, "bool")]]
    loads = []
    for match in re.finditer(r"New\s+Load\.(\w+)\s+Bus1=(\w+)\.([123])\b", (ROOT / "source/IEEE123Loads.DSS").read_text(), re.I):
        name, bus, phase = match.groups()
        if any(bus in buses for buses in GROUPS.values()):
            loads.append((name, bus, phase))
    assert len(loads) == 10
    bindings = [binding("load", name, column, f"base*load_factor*phase_factor_{phase}", index=0)
                for name, bus, phase in loads for column in ["p_nom", "q_nom"]]
    bindings += [binding("line", line, "open_from", f"1-{command}", column_type="list_bool")
                 for line, command in [("sw5", "cmd_grid_connected"), ("l107", "cmd_normal_on"), ("l104", "cmd_important_on")]]
    bindings += [binding("ibr", "mypv", "p_avail", "cmd_pv_kw*1000"),
                 binding("ibr", "mypv", "irradiance", "cmd_pv_kw/800"),
                 binding("storage", "mystorage", "soc_initial", "soc"),
                 binding("storage", "mystorage", "p_nom", "cmd_battery_kw*1000/3", when="cmd_grid_connected==1"),
                 binding("storage", "mystorage", "dispatch_mode", value="EXTERNAL", when="cmd_grid_connected==1"),
                 binding("storage", "mystorage", "dispatch_state", "(cmd_battery_kw>0)-(cmd_battery_kw<0)",
                         when="cmd_grid_connected==1", text_cases={"-1": "CHARGING", "0": "IDLING", "1": "DISCHARGING"})]
    reads = [read("candidate_converged", "summary", "converged"), read("control_actions", "summary", "control_actions"),
             read("physical_iterations", "summary", "iterations"),
             read("pcc_open_1", "line", "open_from", {"name": ["sw5"]}, index=0),
             read("pcc_open_2", "line", "open_from", {"name": ["sw5"]}, index=1),
             read("pcc_open_3", "line", "open_from", {"name": ["sw5"]}, index=2),
             read("normal_open", "line", "open_from", {"name": ["l107"]}, index=0),
             read("important_open", "line", "open_from", {"name": ["l104"]}, index=0),
             read("candidate_storage_gfm", "storage_terminal", "gfm", {"name": ["mystorage"], "phase": ["1"]})]
    for i, phase in enumerate("abc", 1):
        # 并网必须恰好一行；离网允许原生开断线路没有支路功率行。
        reads += [dict(name=f"pcc_{phase}_w", table="branch_flow", column="p_from", filters={"element": ["sw5", "line.sw5"], "bus_from": ["97"], "bus_to": ["197"], "phase_from": [str(i)]},
                       aggregate="one", min_rows=0, max_rows=1, absent=0.0),
                  dict(name=f"pcc_{phase}_rows", table="branch_flow", column="p_from", filters={"element": ["sw5", "line.sw5"], "bus_from": ["97"], "bus_to": ["197"], "phase_from": [str(i)]}, aggregate="count", min_rows=0, max_rows=1),
                  read(f"battery_{phase}_w", "storage_terminal", "p", {"name": ["mystorage"], "phase": [str(i)]}),
                  read(f"battery_{phase}_var", "storage_terminal", "q", {"name": ["mystorage"], "phase": [str(i)]}),
                  read(f"pv_{phase}_w", "ibr_state", "p_output", {"ibr": ["mypv"], "phase": [str(i)]})]
    for group, buses in GROUPS.items():
        reads += [read(f"{group}_served_w", "load_state", "served_p", {"bus": buses}, "sum", len(buses))]
    for bus in GROUPS["critical"]:
        reads += [read(f"critical_{bus}_w", "load_state", "served_p", {"bus": [bus]}, "sum"),
                  read(f"critical_{bus}_v", "bus_phase", "v_mag", {"bus": [bus], "phase": ["3"]})]
    reads += [dict(name=f"{kind}_v_pu", table="bus_phase", column="v_pu", filters={"bus": MICROGRID, "phase": ["1", "2", "3"]},
                   aggregate=kind, min_rows=1, where_expression="v_mag>0.000001") for kind in ["min", "max"]]
    measurements = [named("price", "tariff"), named("normal_kw", "140*load_factor*phase_factor_1"),
                    named("important_kw", "80*load_factor*phase_factor_2"), named("critical_kw", "100*load_factor*phase_factor_3"),
                    named("load_a_kw", "normal_kw*normal_on"), named("load_b_kw", "important_kw*important_on"),
                    named("load_c_kw", "critical_kw")]
    physical = [named("candidate_grid_connected", "pcc_open_1==0 && pcc_open_2==0 && pcc_open_3==0"), named("candidate_normal_on", "1-normal_open"), named("candidate_important_on", "1-important_open")]
    for phase in "abc":
        physical += [named(f"pcc_{phase}_kw", f"pcc_{phase}_w/1000"), named(f"battery_{phase}_kw", f"battery_{phase}_w/1000"),
                     named(f"battery_{phase}_kvar", f"battery_{phase}_var/1000"), named(f"pv_{phase}_kw", f"pv_{phase}_w/1000")]
    physical += [named("actual_battery_kw", "battery_a_kw+battery_b_kw+battery_c_kw"), named("actual_pv_kw", "pv_a_kw+pv_b_kw+pv_c_kw"),
                 named("critical_energized_count", "+".join(f"(critical_{bus}_w>0.000001 && critical_{bus}_v>1)" for bus in GROUPS["critical"])),
                 named("normal_served_kw", "normal_served_w/1000"), named("important_served_kw", "important_served_w/1000"), named("critical_served_kw", "critical_served_w/1000"),
                 named("served_load_kw", "normal_served_kw+important_served_kw+critical_served_kw"),
                 named("normal_requested_kw", "140*load_factor*phase_factor_1"), named("important_requested_kw", "80*load_factor*phase_factor_2"), named("critical_requested_kw", "100*load_factor*phase_factor_3"),
                 named("requested_load_kw", "normal_requested_kw+important_requested_kw+critical_requested_kw"),
                 named("loss_kw", "pcc_a_kw+pcc_b_kw+pcc_c_kw+actual_battery_kw+actual_pv_kw-served_load_kw")]
    candidate = [named("candidate_command_battery_kw", "cmd_battery_kw"), named("candidate_command_pv_kw", "cmd_pv_kw"),
                 named("candidate_soc", "soc-(max(actual_battery_kw+idle_kw,0)/eta_discharge+min(actual_battery_kw+idle_kw,0)*eta_charge)*dt_s/3600/energy_capacity")]
    updates = [named("soc", "candidate_soc"), named("normal_on", "candidate_normal_on"), named("important_on", "candidate_important_on"),
               named("grid_connected", "candidate_grid_connected"), named("storage_gfm", "candidate_storage_gfm"), named("accepted_steps", "accepted_steps+1")]
    guards = ["dt_s==60 && time_s==minute*60 && minute==accepted_steps", "load_factor>=0 && phase_factor_1>=0 && phase_factor_2>=0 && phase_factor_3>=0", "pv_available_kw>=0 && pv_available_kw<=800 && tariff>=0", "soc>=0 && soc<=1", "candidate_converged==1", "control_actions==0", "candidate_grid_connected==cmd_grid_connected", "candidate_storage_gfm==cmd_storage_gfm", "candidate_normal_on==cmd_normal_on", "candidate_important_on==cmd_important_on", "critical_energized_count==3", "candidate_soc>=soc_min-0.0000001 && candidate_soc<=soc_max+0.0000001", "cmd_storage_gfm!=cmd_grid_connected"]
    guards += [f"cmd_grid_connected==0 || (pcc_{phase}_rows==1 && pcc_{phase}_kw>=-0.000001)" for phase in "abc"]
    guards += [f"cmd_grid_connected==1 || abs(pcc_{phase}_kw)<=0.0000001" for phase in "abc"]
    guards += [f"sqrt(battery_{phase}_kw^2+battery_{phase}_kvar^2)<=battery_phase_rating_kva+0.001" for phase in "abc"]
    # 同旧适配器一样，为所有高压母线使用相电压基准；原610与两个新增低压母线单列。
    dss = "\n".join(p.read_text() for p in (ROOT / "source").glob("*.[dD][sS][sS]"))
    buses = set(re.findall(r"\bbus(?:[12])?\s*=\s*([\w]+)", dss, re.I))
    for group in re.findall(r"\bbuses\s*=\s*[\[(]([^\])]+)[\])]", dss, re.I):
        buses.update(value.strip("\"\'").split(".")[0] for value in re.split(r"[ ,]+", group.strip()) if value)
    bases = {bus.lower(): 4160 / math.sqrt(3) for bus in sorted(buses)}
    bases.update({"610": 480 / math.sqrt(3), "stobus": 480 / math.sqrt(3), "pvbus": 480 / math.sqrt(3)})
    return dict(templates={"0": dict(path="../../../templates/gfm.dss", acquisition_root="../../.."), "1": dict(path="../../../templates/gfl.dss", acquisition_root="../../..")},
                template_expression="cmd_grid_connected", points_json="../../../points.json", models=["../../../aoes/grid.csv", "../../../aoes/island.csv"],
                constants={}, initial_state={}, commands=COMMANDS, decision_alias="step_decision", max_attempts=20, patches=patches, bindings=bindings,
                reads=reads, measurements=measurements, physical_expressions=physical, candidate_expressions=candidate, state_updates=updates,
                candidate_guards=guards, final_guards=["accepted_steps==1440", "soc>=soc_terminal-0.00001"], initialization_guards=[],
                voltage_bases=bases, para=dict(line_model="exact", algorithm="newton", tol=1e-8, max_iter=100, max_control_iter=100))



def initialization_guards():
    """把原完整日前模型的独立数学验收展开为通用初始化断言。"""
    guards = ["init_solver_count==1 && init_optimal_count==1", "power_limit>0 && energy_capacity>0",
              "eta_charge>0 && eta_charge<=1 && eta_discharge>0 && eta_discharge<=1",
              "soc_min>=0 && soc_max<=1 && soc_min<=soc_max",
              "soc_initial>=soc_min && soc_initial<=soc_max && soc_terminal>=soc_min && soc_terminal<=soc_max"]
    objective, constant = [], []
    for t in range(96):
        charge = "(" + "+".join(f"c_{t}_{p}" for p in range(3)) + ")"
        discharge = "(" + "+".join(f"d_{t}_{p}" for p in range(3)) + ")"
        grid = "(" + "+".join(f"g_{t}_{p}" for p in range(3)) + ")"
        previous = "soc_initial" if t == 0 else f"soc_{t-1}"
        guards += [f"duration_{t}>0 && available_{t}>=0 && load_a_{t}>=0 && load_b_{t}>=0 && load_c_{t}>=0",
                   f"abs(mode_{t}-round(mode_{t}))<=0.000001 && mode_{t}>=-0.000001 && mode_{t}<=1.000001",
                   f"{charge}<=power_limit*mode_{t}+0.00001 && {discharge}<=power_limit*(1-mode_{t})+0.00001",
                   f"min({charge},{discharge})<=0.00001 && max({charge},{discharge})<=power_limit+0.00001",
                   f"pv_{t}>=-0.00001 && pv_{t}<=available_{t}+0.00001",
                   f"soc_{t}>=soc_min-0.00001 && soc_{t}<=soc_max+0.00001",
                   f"abs(soc_{t}-({previous}+duration_{t}*({charge}*eta_charge-{discharge}/eta_discharge)/energy_capacity))<=0.00001"]
        for p, phase in enumerate("abc"):
            guards += [f"c_{t}_{p}>=-0.00001 && c_{t}_{p}<=power_limit/3+0.00001 && d_{t}_{p}>=-0.00001 && d_{t}_{p}<=power_limit/3+0.00001",
                       f"abs(g_{t}_{p}+pv_{t}/3+d_{t}_{p}-c_{t}_{p}-load_{phase}_{t}-0.5)<=0.00001",
                       f"abs(d_{t}_{p}-c_{t}_{p})<=power_limit/3+0.00001",
                       f"connected_{t}==0 || (g_{t}_{p}>=0.99999 && abs(d_{t}_{p}-c_{t}_{p}-({discharge}-{charge})/3)<=0.00001)",
                       f"connected_{t}==1 || abs(g_{t}_{p})<=0.00001"]
        objective.append(f"duration_{t}*(price_{t}*{grid}+0.01*({charge}+{discharge})+0.00001*(available_{t}-pv_{t}))")
        constant.append(f"duration_{t}*available_{t}*0.00001")
    guards += ["soc_95>=terminal_target-0.00001", "abs((" + "+".join(objective) + ")-init_objective-(" + "+".join(constant) + "))<=0.00001"]
    return guards


def main():
    NATIVE.mkdir(exist_ok=True)
    catalog = json.loads((ROOT / "scenarios.json").read_text())
    manifest = []
    for record in catalog["scenarios"]:
        source = ROOT / record["path"]
        assert hashlib.sha256(source.read_bytes()).hexdigest() == record["sha256"]
        scenario = json.loads(source.read_text())
        assert len(scenario["actual"]) == 1440 and len(scenario["forecast"]) == 96 and scenario["step_s"] == 60
        directory = NATIVE / "cases" / record["name"]
        directory.mkdir(parents=True, exist_ok=True)
        with (directory / "inputs.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["request_id", "now_ms", "dt_ms", "minute", "load_factor", "phase_factor_1", "phase_factor_2", "phase_factor_3", "pv_available_kw", "tariff", "grid_available"])
            for index, row in enumerate(scenario["actual"]):
                assert row["minute"] == index
                writer.writerow([f"minute_{index:04}", index * 60000, 60000, index, row["load_factor"], *row["phase_factor"], row["pv_available_kw"], row["tariff"], int(row["grid_available"])])
        b = scenario["battery"]
        constants = dict(power_limit=b["power_kw"], energy_capacity=b["energy_kwh"], eta_charge=b["eta_charge"], eta_discharge=b["eta_discharge"],
                         soc_min=b["soc_min"], soc_max=b["soc_max"], soc_initial=b["soc_initial"], terminal_target=max(b["soc_initial"], b["soc_terminal"]),
                         soc_terminal=b["soc_terminal"], battery_phase_rating_kva=800 / 3, idle_kw=8, study_end_s=sum(s["duration_h"] * 3600 for s in scenario["forecast"]))
        for t, slot in enumerate(scenario["forecast"]):
            constants.update({f"{name}_{t}": value for name, value in [("duration", slot["duration_h"]), ("connected", int(slot["grid_connected"])), ("load_a", slot["load_kw"][0]), ("load_b", slot["load_kw"][1]), ("load_c", slot["load_kw"][2]), ("available", slot["pv_available_kw"]), ("price", slot["tariff"])]})
        for policy in ["optimized", "rule"]:
            config = base_config()
            config["constants"] = dict(constants, policy_optimized=int(policy == "optimized"))
            config["initial_state"] = dict(soc=b["soc_initial"], normal_on=1, important_on=1, grid_connected=1, storage_gfm=0, accepted_steps=0)
            config["expected_initialization_solvers"] = int(policy == "optimized")
            config["initialization_guards"] = initialization_guards() if policy == "optimized" else []
            (directory / f"{policy}.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
        manifest.append(dict(scenario=record["name"], scenario_sha256=record["sha256"], input_csv=str((directory / "inputs.csv").relative_to(NATIVE)), policies=["optimized", "rule"]))
    (NATIVE / "catalog.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(f"已离线展开 {len(manifest)} 场景、{len(manifest)*2} 配置；原模型与场景保持原字节。")


if __name__ == "__main__":
    main()
