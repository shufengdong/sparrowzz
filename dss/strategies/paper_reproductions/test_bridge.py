"""用真实求解检查跨进程AOE合同和失败后恢复，不使用替代优化器。"""

import json
import os
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[4]
BIN = Path(os.environ.get("PAPER_AOE_BIN", ROOT / "target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge"))


class BridgeContract(unittest.TestCase):
    def test_executable_exists(self):
        self.assertTrue(BIN.is_file(), "尚未构建真实AOE桥接示例")

    def test_milp_parameter_refresh_and_infeasible_rollback(self):
        from common import AoeClient, write_milp
        with tempfile.TemporaryDirectory() as directory:
            model = Path(directory) / "milp.csv"
            write_milp(model, ["x", "y"], "min(x+2*y)", ["x+y>=demand"], ["x:[3/0/3]", "y:[3/0/2]"])
            with AoeClient(BIN) as client:
                first = client.solve(model, {"demand": 2})
                self.assertAlmostEqual(first["commands"]["cmd_x"], 2)
                self.assertEqual(first["solvers"][0]["status"], "optimal")
                with self.assertRaises(RuntimeError):
                    client.solve(model, {"demand": 6})
                last = client.solve(model, {"demand": 4})
                self.assertAlmostEqual(last["values"]["x"], 3)
                self.assertAlmostEqual(last["values"]["y"], 1)
                self.assertGreater(last["now_ms"], first["now_ms"])

    def test_real_nlp_and_expression_commands(self):
        from common import AoeClient, write_nlp, write_solver
        with tempfile.TemporaryDirectory() as directory:
            model = Path(directory) / "nlp.csv"
            update = Path(directory) / "update.csv"
            write_nlp(model, ["x"], "min((x-target)^2)", [], ["x:[0/10/1]"])
            write_solver(update, "NONE", "", [], {"cmd_dual": "dual+rho*residual"})
            with AoeClient(BIN) as client:
                result = client.solve(model, {"target": 3})
                self.assertAlmostEqual(result["commands"]["cmd_x"], 3, places=5)
                self.assertTrue(result["solvers"])
                expression = client.solve(update, {"dual": 1, "rho": 2, "residual": 3})
                self.assertEqual(expression["commands"]["cmd_dual"], 7)
                self.assertEqual(expression["solvers"], [])

    def test_nonfinite_input_and_model_replacement_rejected(self):
        from common import AoeClient, write_milp
        with tempfile.TemporaryDirectory() as directory:
            model = Path(directory) / "model.csv"
            write_milp(model, ["x"], "min(x)", ["x>=demand"], ["x:[3/0/10]"])
            with AoeClient(BIN) as client:
                with self.assertRaises((ValueError, RuntimeError)):
                    client.solve(model, {"demand": float("nan")})
                client.solve(model, {"demand": 2})
                model.write_text(model.read_text().replace("min(x)", "max(x)"))
                with self.assertRaises(RuntimeError):
                    client.solve(model, {"demand": 2})

    def test_declared_but_unpublished_command_is_rejected(self):
        from common import AoeClient, write_solver
        with tempfile.TemporaryDirectory() as directory:
            model = Path(directory) / "incomplete.csv"
            write_solver(model, "NONE", "", [], {"cmd_x": "1"})
            with AoeClient(BIN) as client:
                with self.assertRaises(RuntimeError):
                    client.solve(model, {}, outputs=["cmd_x", "cmd_missing"])


if __name__ == "__main__":
    unittest.main()
