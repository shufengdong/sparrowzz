"""公共离线 AOE 模型构造：展开求解动作与阶段图，不执行控制、求解或物理。"""

import csv
from dataclasses import dataclass
import json
from pathlib import Path
import re


def write_solver(path, action, expression, variables, outputs=None, model_id=81001):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if len(set(variables)) != len(variables):
        raise ValueError("AOE局部变量重名")
    if outputs is None:
        outputs = {f"cmd_{name}": name for name in variables}
    rows = [
        ["AOE ID", "Enabled", "AOE name", "Trigger Type", "Trigger Parameter", "Variable Definition", ""],
        [model_id, "TRUE", "论文案例自定义控制", "Event_Drive", "", "", ""], [""] * 7,
        ["AOE ID", "Variable Definition", "", "", "", "", ""],
        [model_id, ";".join(f"{name}:0" for name in variables), "", "", "", "", ""], [""] * 7,
        ["AOE ID", "event ID", "Name", "Type", "Timeout(ms)", "Expression", ""],
        [model_id, 1, "接收调度输入", "Condition", 0, "1", ""],
        [model_id, 2, "计算控制候选", "Condition", 0, "1", ""],
        [model_id, 3, "发布控制命令", "Condition", 0, "1", ""], [""] * 7,
        ["AOE ID", "Source and Target Node", "Name", "Fail Mode", "Type", "Action Parameters1", "Action Parameters2"],
        [model_id, "1;2", "同步求解或表达式路径", "STOP_ALL", action, expression, ""],
        [model_id, "2;3", "发布真实控制结果", "STOP_ALL", "SET_POINTS", "",
         ";".join(f"{name}:{value}" for name, value in outputs.items())],
    ]
    with path.open("w", newline="") as stream:
        csv.writer(stream, lineterminator="\n").writerows(rows)
    path.with_suffix(".points.json").write_text(json.dumps({"outputs": list(outputs)}, ensure_ascii=False, indent=2) + "\n")


def write_milp(path, variables, objective, constraints, bounds, outputs=None, model_id=81001):
    expression = ";\n".join([objective, *constraints, ",".join(bounds)])
    write_solver(path, "MILP", expression, variables, outputs, model_id)


def write_nlp(path, variables, objective, constraints, bounds, outputs=None, model_id=81001):
    expression = ";\n".join([objective, *constraints, ",".join(bounds)])
    write_solver(path, "NLP", expression, variables, outputs, model_id)


def rewrite(expression, names):
    """一次替换标识符，避免新命名空间再次被替换。"""
    return re.sub(r"\b[A-Za-z_][A-Za-z_0-9]*\b", lambda item: names.get(item[0], item[0]), expression)


@dataclass
class ImportedSolver:
    source: Path
    prefix: str
    action: str
    expression: str
    parameters: str
    variables: dict
    outputs: dict
    variable_initials: dict


class Stage:
    def __init__(self, workflow, identity, name, condition):
        self.workflow = workflow
        self.identity = identity
        self.name = name
        self.condition = condition
        self.actions = []

    def set(self, values):
        for name in values:
            if name not in self.workflow.locals:
                raise ValueError(f"阶段写入未声明局部状态：{name}")
        self.actions.append(("SET_POINTS", "", ";".join(f"{name}:{value}" for name, value in values.items())))
        return self

    def solve(self, solver):
        self.actions.append((solver.action, solver.expression, solver.parameters))
        return self

    def goto(self, identity):
        return self.set({"wf_stage": str(identity)})

    def complete(self):
        return self.set({"wf_status": "1"})

    def abort(self):
        return self.set({"wf_status": "-1"})


class Workflow:
    def __init__(self, model_id=84001, name="AOE自主控制"):
        self.model_id, self.name = model_id, name
        self.locals = {"wf_stage": "0", "wf_entry_stage": "0", "wf_status": "0", "wf_branch_count": "0"}
        self.stages = []
        self.routes = {}
        self.imports = []

    def state(self, name, initial=0):
        if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name):
            raise ValueError(f"非法局部状态名：{name}")
        value = str(initial)
        if name in self.locals and self.locals[name] != value:
            raise ValueError(f"局部状态初值冲突：{name}")
        self.locals[name] = value
        return name

    def stage(self, identity, name, condition="1"):
        stage = Stage(self, identity, name, condition)
        self.stages.append(stage)
        return stage

    def on_solver_failure(self, stage_id, next_stage):
        if stage_id in self.routes:
            raise ValueError("同一阶段不能定义多个数值回退")
        self.routes[stage_id] = next_stage

    def import_solver(self, path, prefix, bindings=None):
        path = Path(path)
        if any(s.prefix == prefix for s in self.imports):
            raise ValueError(f"求解器命名空间重复：{prefix}")
        with path.open(newline="") as stream:
            rows = list(csv.reader(stream))
        variable_row = next((rows[i + 1] for i, row in enumerate(rows[:-1])
                             if len(row) > 1 and row[0] == "AOE ID" and row[1] in ["Variable Definition", "变量定义"]), None)
        if variable_row is None:
            raise ValueError(f"缺少显式局部变量：{path}")
        originals = dict(item.split(":", 1) for item in variable_row[1].split(";") if item)
        variables = {name: f"{prefix}_{name}" for name in originals}
        replacements = {}
        for name, value in (bindings or {}).items():
            value = str(value)
            simple = re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*|[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", value)
            replacements[name] = value if simple else f"({value})"
        names = {**replacements, **variables}
        initial = {variables[name]: rewrite(value, names) for name, value in originals.items()}
        for name, value in initial.items():
            self.state(name, value)
        actions = [row for row in rows if len(row) > 5 and row[4] in ["MILP", "NLP", "SIMPLEMILP", "SOLVE", "NLSOLVE"]]
        if len(actions) != 1:
            raise ValueError(f"每个导入模型必须恰有一个求解动作：{path}")
        action = actions[0]
        outputs = {}
        for row in rows:
            if len(row) > 6 and row[4] == "SET_POINTS":
                for item in row[6].split(";"):
                    if item:
                        name, value = item.split(":", 1)
                        outputs[name] = rewrite(value, names)
        solver = ImportedSolver(path.resolve(), prefix, action[4], rewrite(action[5], names),
                                rewrite(action[6], names), variables, outputs, initial)
        self.imports.append(solver)
        return solver

    def write(self, path, outputs, reset, first_stage=1):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        for name in reset:
            if name not in self.locals:
                raise ValueError(f"复位写入未声明状态：{name}")
        exports = {**outputs, "cmd_wf_status": "wf_status", "cmd_wf_stage": "wf_stage"}
        nodes, edges, branches = [], [], []
        next_node = 0

        def node(name, expression="1"):
            nonlocal next_node
            next_node += 1
            nodes.append([self.model_id, next_node, name, "Condition", 0, expression, ""])
            return next_node

        def edge(source, target, name, action="NONE", first="", second=""):
            edges.append([self.model_id, f"{source};{target}", name, "STOP_ALL", action, first, second])

        entry = node("进入扫描")
        gate = node("阶段入口已锁存")
        edge(entry, gate, "锁存入口阶段并清空分支计数", "SET_POINTS", "", "wf_entry_stage:wf_stage;wf_branch_count:0")
        ends = []

        solver_actions = {}

        def branch(name, condition, actions, stage_id=None):
            start = node(name, condition)
            edge(gate, start, name + "门控")
            current = node(name + "唯一分支")
            edge(start, current, "记录活跃分支", "SET_POINTS", "", "wf_branch_count:wf_branch_count+1")
            action_links = []
            for index, (kind, first, second) in enumerate(actions):
                target = node(f"{name}动作{index}已执行")
                edge(current, target, f"{name}动作{index}", kind, first, second)
                if kind in ["MILP", "NLP", "SIMPLEMILP", "SOLVE", "NLSOLVE"]:
                    solver_actions.setdefault(stage_id, []).append(len(edges) - 1)
                action_links.append([current, target])
                current = target
            ends.append(current)
            branches.append({"stage": stage_id, "name": name, "condition": condition,
                             "entry_node": start, "actions": action_links})

        values = {**reset, "wf_stage": str(first_stage), "wf_status": "0"}
        branch("工作流请求复位", "wf_reset==1", [("SET_POINTS", "", ";".join(f"{name}:{value}" for name, value in values.items()))])
        for stage in self.stages:
            condition = f"wf_reset==0 && wf_scan_failed==0 && wf_entry_stage=={stage.identity} && ({stage.condition})"
            branch(stage.name, condition, stage.actions, stage.identity)
        route_conditions = []
        for source, target in self.routes.items():
            indices = solver_actions.get(source, [])
            if not indices:
                raise ValueError(f"失败路由源阶段没有求解动作：{source}")
            identity = " || ".join(f"wf_error_action=={index}" for index in indices)
            specific = f"wf_entry_stage=={source} && wf_error_kind==1 && ({identity})"
            route_conditions.append(f"({specific})")
            branch(f"阶段{source}失败由AOE选择备用", f"wf_reset==0 && wf_scan_failed!=0 && ({specific})",
                   [("SET_POINTS", "", f"wf_stage:{target};wf_status:0")], source)
        fallback = f"({' || '.join(route_conditions)})==0" if route_conditions else "1"
        branch("AOE拒绝不可恢复失败", f"wf_reset==0 && wf_scan_failed!=0 && ({fallback})",
               [("SET_POINTS", "", "wf_status:-1")])
        publish = node("唯一业务分支已经完成", "wf_branch_count==1")
        final = node("本次阶段命令已发布")
        for end in ends:
            edge(end, publish, "汇合到唯一发布尾")
        edge(publish, final, "发布实际控制与工作流状态", "SET_POINTS", "",
             ";".join(f"{name}:{value}" for name, value in exports.items()))
        rows = [
            ["AOE ID", "Enabled", "AOE name", "Trigger Type", "Trigger Parameter", "Variable Definition", ""],
            [self.model_id, "TRUE", self.name, "Event_Drive", "", "", ""], [""] * 7,
            ["AOE ID", "Variable Definition", "", "", "", "", ""],
            [self.model_id, ";".join(f"{name}:{value}" for name, value in self.locals.items()), "", "", "", "", ""], [""] * 7,
            ["AOE ID", "event ID", "Name", "Type", "Timeout(ms)", "Expression", ""], *nodes, [""] * 7,
            ["AOE ID", "Source and Target Node", "Name", "Fail Mode", "Type", "Action Parameters1", "Action Parameters2"], *edges,
        ]
        with path.open("w", newline="") as stream:
            csv.writer(stream, lineterminator="\n").writerows(rows)
        path.with_suffix(".points.json").write_text(json.dumps({"outputs": list(exports), "workflow": True}, ensure_ascii=False, indent=2) + "\n")
        path.with_suffix(".workflow.json").write_text(json.dumps({"model_id": self.model_id, "stages": branches,
            "solvers": [{"prefix": s.prefix, "source": str(s.source), "variables": s.variables,
                         "action": s.action, "expression": s.expression, "parameters": s.parameters} for s in self.imports]}, ensure_ascii=False, indent=2) + "\n")
