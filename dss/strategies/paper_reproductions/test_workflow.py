"""真实AOE阶段、回退和请求事务合同；没有案例专用调度回调。"""

import os
from pathlib import Path
import tempfile
import unittest

from common import AoeClient, write_milp

PROJECT = Path(__file__).resolve().parents[4]
BIN = Path(os.environ.get("PAPER_AOE_BIN", PROJECT / "target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge"))


class WorkflowContract(unittest.TestCase):
    def test_workflow_protocol_available(self):
        self.assertTrue(hasattr(AoeClient, "run_workflow"), "尚未实现通用AOE自主扫描入口")

    def test_stage_latch_reset_and_failed_request_rollback(self):
        from workflow import Workflow
        with tempfile.TemporaryDirectory() as folder:
            model = Path(folder) / "stages.csv"
            w = Workflow(84001, "阶段锁存与事务")
            w.state("counter", 0)
            w.state("durable", 0)
            s = w.stage(1, "累计")
            s.set({"counter": "counter+increment", "durable": "durable+1"})
            s.goto(2)
            s = w.stage(2, "倍增")
            s.set({"counter": "counter*2"})
            s.complete()
            w.write(model, {"cmd_counter": "counter", "cmd_durable": "durable"}, {"counter": "0"})
            with AoeClient(BIN) as client:
                first = client.run_workflow(model, {"increment": 1})
                self.assertEqual(first["commands"]["cmd_counter"], 2)
                self.assertEqual(first["workflow"]["scans"], 3)
                self.assertEqual(first["commands"]["cmd_durable"], 1)
                with self.assertRaises(RuntimeError) as failed:
                    client.run_workflow(model, {"increment": 7}, max_scans=2)
                self.assertFalse(failed.exception.response["ok"])
                self.assertFalse(failed.exception.response.get("commands"))
                final = client.run_workflow(model, {"increment": 3})
                self.assertEqual(final["commands"]["cmd_counter"], 6)
                self.assertEqual(final["commands"]["cmd_durable"], 2)

    def test_csv_selects_solver_failure_route_and_aborts_without_old_commands(self):
        from workflow import Workflow
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            warm, cold = folder / "warm.csv", folder / "cold.csv"
            write_milp(warm, ["x"], "min(x)", ["x>=demand"], ["x:[3/0/1]"])
            write_milp(cold, ["x"], "min(x)", ["x>=demand"], ["x:[3/0/3]"])
            w = Workflow(84002, "由CSV选择失败回退")
            w.state("partial", 0)
            a = w.import_solver(warm, "warm")
            b = w.import_solver(cold, "cold")
            s = w.stage(1, "先求主问题")
            s.set({"partial": "99"})
            s.solve(a)
            s.complete()
            s = w.stage(2, "显式备用问题")
            s.solve(b)
            s.complete()
            w.on_solver_failure(1, 2)
            model = folder / "workflow.csv"
            w.write(model, {"cmd_result": b.variables["x"], "cmd_partial": "partial"}, {"partial": "0"})
            with AoeClient(BIN) as client:
                result = client.run_workflow(model, {"demand": 2})
                self.assertEqual(result["commands"]["cmd_result"], 2)
                self.assertEqual(result["commands"]["cmd_partial"], 0)
                errors = [t for t in result["workflow"]["trace"] if "error" in t]
                self.assertEqual(len(errors), 1)
                self.assertEqual(errors[0]["error"]["code"], 1)
                with self.assertRaises(RuntimeError) as failed:
                    client.run_workflow(model, {"demand": 4})
                self.assertFalse(failed.exception.response.get("commands"))

    def test_overlapping_business_branches_cannot_publish_success(self):
        from workflow import Workflow
        with tempfile.TemporaryDirectory() as folder:
            w = Workflow(84003, "重叠分支拒绝")
            w.stage(1, "分支甲").complete()
            w.stage(1, "分支乙").complete()
            path = Path(folder) / "overlap.csv"
            w.write(path, {}, {})
            with AoeClient(BIN) as client:
                with self.assertRaises(RuntimeError):
                    client.run_workflow(path, {})


if __name__ == "__main__":
    unittest.main()
