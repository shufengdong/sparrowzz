"""论文案例共用的AOE进程通信和模型生成；不包含业务优化器。"""

import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys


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


class AoeClient:
    def __init__(self, binary):
        self.process = subprocess.Popen([str(Path(binary).resolve())], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=None, text=True, bufsize=1)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def close(self):
        if self.process.stdin and not self.process.stdin.closed:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            self.process.wait(timeout=10)
        if self.process.stdout:
            self.process.stdout.close()

    def solve(self, model, inputs, outputs=()):
        return self._request(model, inputs, outputs)

    def run_workflow(self, model, inputs, max_scans=10000):
        return self._request(model, inputs, (), workflow=True, max_scans=max_scans)

    def _request(self, model, inputs, outputs, **options):
        model = Path(model).resolve()
        if not outputs:
            points = model.with_suffix(".points.json")
            if points.exists():
                outputs = json.loads(points.read_text())["outputs"]
        payload = {"model": str(model), "inputs": inputs, "outputs": list(outputs), **options}
        serialized = json.dumps(payload, allow_nan=False)
        self.process.stdin.write(serialized + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError(f"AOE桥接进程提前退出，状态={self.process.poll()}")
        try:
            result = json.loads(line)
        except json.JSONDecodeError as error:
            raise RuntimeError(f"AOE桥接返回非JSON：{line[:300]}") from error
        if not result.get("ok"):
            error = RuntimeError(result.get("error", "AOE没有返回成功结果"))
            error.response = result
            raise error
        if set(result["commands"]) != set(outputs):
            raise RuntimeError("AOE实际发布命令与声明的输出合同不一致")
        for group in [result["values"], result["commands"]]:
            if any(not math.isfinite(value) for value in group.values()):
                raise RuntimeError("AOE返回非有限控制结果")
        return result


def load_dss():
    try:
        import opendssdirect
    except ModuleNotFoundError:
        available = Path("/tmp/ieee123-oracle-deps")
        if available.is_dir():
            sys.path.insert(0, str(available))
        import opendssdirect
    return opendssdirect


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
