"""生成四阶段双 AOE：全部业务决策在 CSV，运行器只应用候选与提交物理区间。"""

import csv
import json
from pathlib import Path

from build_milp_model import economic_model

ROOT = Path(__file__).resolve().parents[1]
csv.field_size_limit(16 * 1024 * 1024)

BASE_INPUTS = [
    "phase", "time_s", "dt_s", "step_end_s", "study_end_s", "attempt", "policy_optimized", "grid_available",
    "soc", "normal_on", "important_on", "grid_connected", "storage_gfm", "load_a_kw", "load_b_kw", "load_c_kw",
    "normal_kw", "important_kw", "pv_available_kw", "price", "soc_terminal", "battery_phase_rating_kva",
]
FEEDBACK_INPUTS = [
    "candidate_valid", "candidate_converged", "candidate_grid_connected", "candidate_storage_gfm",
    "candidate_normal_on", "candidate_important_on", "candidate_soc", "pcc_a_kw", "pcc_b_kw", "pcc_c_kw",
    "actual_battery_kw", "battery_a_kw", "battery_b_kw", "battery_c_kw", "battery_a_kvar", "battery_b_kvar",
    "battery_c_kvar", "critical_energized_count", "candidate_command_battery_kw", "candidate_command_pv_kw",
]
OUTPUTS = ["cmd_battery_kw", "cmd_pv_kw", "cmd_normal_on", "cmd_important_on", "cmd_grid_connected", "cmd_storage_gfm",
           "step_decision", "trace_plan_battery_kw"]
DISCRETE = {
    "policy_optimized", "grid_available", "normal_on", "important_on", "grid_connected", "storage_gfm",
    "candidate_valid", "candidate_converged", "candidate_grid_connected", "candidate_storage_gfm",
    "candidate_normal_on", "candidate_important_on", "cmd_normal_on", "cmd_important_on", "cmd_grid_connected",
    "cmd_storage_gfm", "step_decision",
}
STATE = ["plan_ready", "eff_discharge", "eff_charge", "reverse_feedback", "retry_battery", "retry_pv",
         "prev_island", "stored_restore", "island_started_s", "candidate_restore"]


def choose(condition, yes, no):
    """分支用数值掩码表达；两个分支中的分母必须各自安全。"""
    return f"(({condition})*({yes})+(({condition})==0)*({no}))"


class Model:
    def __init__(self, identity, name, variables):
        self.identity, self.name, self.variables = identity, name, list(variables)
        self.nodes, self.actions = [], []

    def node(self, identity, name, expression="1", kind="Condition"):
        self.nodes.append([self.identity, identity, name, kind, 0, expression, ""])

    def edge(self, source, target, name, analog=None, discrete=None, kind="SET_POINTS", expression=""):
        pack = lambda values: ";".join(f"{key}:{value}" for key, value in (values or {}).items())
        self.actions.append([self.identity, f"{source};{target}", name, "STOP_ALL", kind,
                             expression if kind == "MILP" else pack(discrete), pack(analog)])

    def empty(self, source, target):
        self.edge(source, target, "阶段路径", kind="NONE")

    def write(self, path):
        rows = [
            ["AOE ID", "Enabled", "AOE name", "Trigger Type", "Trigger Parameter", "Variable Definition", ""],
            [self.identity, "TRUE", self.name, "Event_Drive", "", "", ""], [""] * 7,
            ["AOE ID", "Variable Definition", "", "", "", "", ""],
            [self.identity, ";".join(self.variables), "", "", "", "", ""], [""] * 7,
            ["AOE ID", "event ID", "Name", "Type", "Timeout(ms)", "Expression", ""], *self.nodes, [""] * 7,
            ["AOE ID", "Source and Target Node", "Name", "Fail Mode", "Type", "Action Parameters1", "Action Parameters2"],
            *self.actions,
        ]
        with path.open("w", newline="") as stream:
            csv.writer(stream, lineterminator="\n").writerows(rows)


def derived_variables(grid):
    values = {
        "safe_dt_h": "max(dt_s,0.000001)/3600",
        "safe_remaining_h": "max(study_end_s-time_s,0.000001)/3600",
        "discharge_limit": "min(power_limit,max(0,(soc-soc_min)*energy_capacity/safe_dt_h*eta_discharge-8))",
        "charge_limit": "min(power_limit,max(0,(soc_max-soc)*energy_capacity/safe_dt_h/max(eta_charge,0.000000001)+8))",
        "discharge_cap": "eff_discharge*(soc>0.2)",
        "charge_cap": "eff_charge*(soc<1)",
        "critical_kw": "max(0,load_a_kw+load_b_kw+load_c_kw-normal_on*normal_kw-important_on*important_kw)",
        "minimum_pcc": "min(pcc_a_kw,min(pcc_b_kw,pcc_c_kw))",
        "phase_overload": "max(0,max(sqrt(battery_a_kw^2+battery_a_kvar^2)-battery_phase_rating_kva,max(sqrt(battery_b_kw^2+battery_b_kvar^2)-battery_phase_rating_kva,sqrt(battery_c_kw^2+battery_c_kvar^2)-battery_phase_rating_kva)))",
        "mode_valid": "candidate_grid_connected==grid_available && candidate_storage_gfm==(grid_available==0)",
        "candidate_safe": "candidate_valid==1 && candidate_converged==1 && critical_energized_count==3 && mode_valid",
        "soc_invalid": "candidate_soc<soc_min-0.0000001 || candidate_soc>soc_max+0.0000001",
    }
    if grid:
        values.update({f"slot_{t}": f"time_s>={t * 900} && time_s<{(t + 1) * 900}" for t in range(96)})
        values["plan_battery_kw"] = "+".join(f"slot_{t}*(d_{t}_0+d_{t}_1+d_{t}_2-c_{t}_0-c_{t}_1-c_{t}_2)" for t in range(96))
        values["plan_pv_kw"] = "+".join(f"slot_{t}*pv_{t}" for t in range(96))
        values["rule_battery_kw"] = "-400*(price<=0.31 && soc<0.90)+400*(price>=0.89 && soc>0.30)"
        values["selected_battery_kw"] = choose("policy_optimized==1", "plan_battery_kw", "rule_battery_kw")
        values["terminal_net_kw"] = choose("soc>=soc_terminal+0.000001",
            "(soc-soc_terminal-0.000001)*energy_capacity*eta_discharge/safe_remaining_h",
            "(soc-soc_terminal-0.000001)*energy_capacity/max(eta_charge,0.000000001)/safe_remaining_h")
        values["initial_battery_kw"] = choose("time_s>=study_end_s-7200",
            "min(discharge_limit,max(-charge_limit,terminal_net_kw-8))", "selected_battery_kw")
        values["initial_pv_kw"] = choose("policy_optimized==1", "min(plan_pv_kw,pv_available_kw)", "pv_available_kw")
        values["phase_limit"] = "max(0,3*min(load_a_kw,min(load_b_kw,load_c_kw))+3*min(0,reverse_feedback))"
        values["solar_plan"] = "min(pv_available_kw,max(0,retry_pv))"
        values["battery_target"] = "max(-charge_cap,min(discharge_cap,min(retry_battery,phase_limit-solar_plan)))"
        values["pv_target"] = "min(solar_plan,max(0,phase_limit-battery_target))"
        values["normal_target"], values["important_target"] = "1", "1"
    else:
        values["next_recovery_kw"] = choose("important_on==0", "critical_kw+important_kw", "critical_kw+important_kw+normal_kw")
        values["recovery_possible"] = "(important_on==0 || normal_on==0) && pv_available_kw+discharge_limit-next_recovery_kw>40"
        values["next_restore"] = choose("recovery_possible", choose("prev_island==1", "stored_restore+dt_s", "dt_s"), "0")
        values["elapsed_island_s"] = "max(0,time_s-island_started_s)"
        values["restore_ready"] = "prev_island==1 && elapsed_island_s>=300 && candidate_restore>=300"
        values["supply_cap"] = "pv_available_kw+discharge_cap"
        values["important_target"] = "(important_on==1 && supply_cap>=critical_kw+important_kw) || (important_on==0 && restore_ready && supply_cap>=critical_kw+important_kw+40)"
        values["normal_target"] = "important_target && ((normal_on==1 && supply_cap>=critical_kw+important_kw+normal_kw) || (normal_on==0 && important_on==1 && restore_ready && supply_cap>=critical_kw+important_kw+normal_kw+40))"
        values["demand_target"] = "critical_kw+important_target*important_kw+normal_target*normal_kw"
        values["pv_target"] = "min(pv_available_kw,max(0,demand_target+charge_cap))"
        values["battery_target"] = "max(-charge_cap,min(discharge_cap,demand_target-pv_target))"
    values["switches_valid"] = "candidate_normal_on==normal_target && candidate_important_on==important_target"
    return [f"{name}:{expression}" for name, expression in values.items()]


def proposal(model, grid):
    active = "grid_available==1" if grid else "grid_available==0"
    model.node(200, "本模式候选提案", f"phase==1 && {active}")
    model.node(201, "每分钟首次提案", "attempt==0", "Switch")
    model.node(202, "重置本分钟试探状态")
    model.node(203, "应用本轮候选命令")
    model.node(204, "提案结束")
    model.empty(20, 200)
    model.empty(200, 201)
    model.empty(201, 202)
    model.empty(201, 203)
    reset = {"eff_discharge": "discharge_limit", "eff_charge": "charge_limit", "reverse_feedback": "0"}
    if grid:
        reset.update(retry_battery="initial_battery_kw", retry_pv="initial_pv_kw")
    else:
        reset.update(candidate_restore="next_restore", island_started_s=choose("prev_island==0", "time_s", "island_started_s"))
    model.edge(202, 203, "首次试探只计算一次限额和恢复样本", analog=reset)
    model.edge(203, 204, "下发六个物理候选命令", analog={"cmd_battery_kw": "battery_target", "cmd_pv_kw": "pv_target"},
        discrete={"cmd_normal_on": "normal_target", "cmd_important_on": "important_target", "cmd_grid_connected": "1" if grid else "0", "cmd_storage_gfm": "0" if grid else "1"})
    if grid:
        model.node(205, "并网计划审计输出完成")
        model.edge(204, 205, "导出原始优化计划或当前规则请求供审计",
            analog={"trace_plan_battery_kw": choose("policy_optimized==1", "plan_battery_kw", "retry_battery")})
        model.node(210, "离网时仍从并网私有计划导出审计", "phase==1 && grid_available==0")
        model.node(211, "离网计划审计输出完成")
        model.empty(20, 210)
        model.edge(210, 211, "离网只导出计划不下发设备命令",
            analog={"trace_plan_battery_kw": choose("policy_optimized==1", "plan_battery_kw", "rule_battery_kw")})


def feedback(model, grid):
    active = "grid_available==1" if grid else "grid_available==0"
    model.node(300, "本模式物理反馈", f"phase==2 && {active}")
    model.node(301, "物理有效性和模式确认", "candidate_safe && switches_valid", "Switch")
    model.node(302, "有效性失败终止")
    model.node(303, "逐相反送检查", "minimum_pcc<0.05" if grid else "0", "Switch")
    model.node(304, "反送反馈收紧")
    model.node(305, "逐相实际容量检查", "phase_overload>0.001", "Switch")
    model.node(306, "容量反馈收紧")
    model.node(307, "实际SOC边界检查", "soc_invalid", "Switch")
    model.node(308, "SOC反馈纠偏")
    model.node(309, "候选合格")
    model.node(390, "反馈完成")
    model.empty(20, 300)
    model.empty(300, 301)
    model.empty(301, 303)
    model.empty(301, 302)
    model.edge(302, 390, "拒绝无效物理候选", discrete={"step_decision": "-1"})
    model.empty(303, 304)
    model.empty(303, 305)
    model.edge(304, 390, "按最低相累计反送量并重试",
        analog={"reverse_feedback": "reverse_feedback+minimum_pcc-0.5", "retry_battery": "candidate_command_battery_kw", "retry_pv": "candidate_command_pv_kw"}, discrete={"step_decision": "0"})
    model.empty(305, 306)
    model.empty(305, 307)
    if grid:
        model.edge(306, 390, "容量超限同时收紧光储请求", analog={"retry_battery": "candidate_command_battery_kw*0.9", "retry_pv": "candidate_command_pv_kw*0.9"}, discrete={"step_decision": "0"})
    else:
        model.node(310, "按实际功率方向降低能力", "actual_battery_kw>=0", "Switch")
        model.node(311, "降低可放电能力")
        model.node(312, "降低可充电能力")
        model.node(313, "关键负荷容量不可行检查", "candidate_normal_on==0 && candidate_important_on==0 && eff_discharge==0", "Switch")
        model.node(314, "关键容量不足终止")
        model.node(315, "负荷协调继续重试")
        model.empty(306, 310)
        model.empty(310, 311)
        model.empty(310, 312)
        model.edge(311, 313, "按最重相降低可放电能力", analog={"eff_discharge": "min(eff_discharge,max(0,candidate_command_battery_kw-3*phase_overload-20))"})
        model.edge(312, 313, "按最重相降低可充电能力", analog={"eff_charge": "max(0,eff_charge-3*phase_overload-20)"})
        model.empty(313, 314)
        model.empty(313, 315)
        model.edge(314, 390, "关键负荷超过逐相能力", discrete={"step_decision": "-1"})
        model.edge(315, 390, "再次协调光伏与负荷", discrete={"step_decision": "0"})
    model.empty(307, 308)
    model.empty(307, 309)
    if grid:
        model.edge(308, 390, "按实际SOC纠偏电池目标且保留光伏重试值",
            analog={"retry_battery": choose("candidate_soc<soc_min", "candidate_command_battery_kw-10", "candidate_command_battery_kw+10")}, discrete={"step_decision": "0"})
    else:
        model.edge(308, 390, "离网实际SOC越界终止", discrete={"step_decision": "-1"})
    model.edge(309, 390, "接受当前分钟物理候选", discrete={"step_decision": "1"})


def build(root=ROOT):
    root = Path(root)
    expression, economic_variables, parameters = economic_model()
    grid = Model(70001, "并网日前优化与四阶段经济控制", [f"{name}:0" for name in STATE] + economic_variables + derived_variables(True))
    island = Model(70002, "离网四阶段光储平衡与分级切复", [f"{name}:0" for name in STATE] + derived_variables(False))
    for model in [grid, island]:
        model.node(20, "同步四阶段采样入口")
        proposal(model, model is grid)
        feedback(model, model is grid)
    grid.node(100, "初始化且计划尚未就绪", "phase==0 && plan_ready==0")
    grid.node(101, "优化或规则初始化选择", "policy_optimized==1", "Switch")
    grid.node(102, "规则模式无需求解")
    grid.node(10, "日前MILP请求")
    grid.node(11, "最优候选已生成")
    grid.node(12, "计划局部状态就绪")
    grid.empty(20, 100)
    grid.empty(100, 101)
    grid.empty(101, 10)
    grid.empty(101, 102)
    grid.edge(10, 11, "求解96段三相光储经济调度", kind="MILP", expression=expression)
    grid.edge(11, 12, "仅标记局部计划就绪", analog={"plan_ready": "1"})
    grid.edge(102, 12, "仅标记规则初始化就绪", analog={"plan_ready": "1"})
    island.node(400, "每分钟只提交恢复历史", "phase==3")
    island.node(401, "根据已完成物理模式提交", "grid_available==0", "Switch")
    island.node(402, "提交完成")
    island.node(403, "并网清理完成")
    island.empty(20, 400)
    island.empty(400, 401)
    island.edge(401, 402, "提交离网恢复历史", analog={
        "stored_restore": choose("candidate_normal_on!=normal_on || candidate_important_on!=important_on", "0", "candidate_restore"), "prev_island": "1"})
    island.edge(401, 403, "并网清除离网恢复历史", analog={"stored_restore": "0", "candidate_restore": "0", "prev_island": "0", "island_started_s": "0"})
    (root / "aoes").mkdir(exist_ok=True)
    grid.write(root / "aoes/grid.csv")
    island.write(root / "aoes/island.csv")
    aliases = BASE_INPUTS + FEEDBACK_INPUTS + parameters + OUTPUTS
    assert len(aliases) == len(set(aliases)), "测点别名不能重名"
    points = {"schema": "ieee123_case_adapter_v2", "description": "四阶段案例测点；phase为0初始化、1提案、2反馈、3提交。全部业务状态归AOE；trace_plan_battery_kw由并网模型始终导出、只供审计不应用设备。step_decision为-1终止、0重试、1接受。",
        "points": [{"id": 300001 + index, "alias": name, "discrete": name in DISCRETE} for index, name in enumerate(aliases)]}
    (root / "points.json").write_text(json.dumps(points, ensure_ascii=False, indent=2) + "\n")
    print(f"已生成四阶段双AOE：{len(aliases)}个测点，日前MILP为1152变量/961行约束。")


if __name__ == "__main__":
    build()
