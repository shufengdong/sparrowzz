"""来源、预测隔离和结果审计的不变量测试。"""

import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
csv.field_size_limit(16 * 1024 * 1024)


class CaseInputs(unittest.TestCase):
    def test_economic_aoe_contains_milp_before_plan_publication(self):
        with (ROOT / "aoes/grid.csv").open(newline="") as stream:
            rows = list(csv.reader(stream))
        actions = [row for row in rows if len(row) == 7 and row[4].upper() == "MILP"]
        self.assertEqual(len(actions), 1, "并网 AOE 必须包含真正的 MILP 动作")
        self.assertIn("soc_95", actions[0][5])
        self.assertIn("mode_95:1", actions[0][5])
        self.assertIn("price_0", actions[0][5])
        self.assertEqual(actions[0][3].upper(), "STOP_ALL")

    def test_control_generation_is_independent_and_idempotent(self):
        from build_aoe_control import build
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            # 空目录即可生成，不能依赖已有CSV或历史实验反向构造策略。
            build(target)
            paths = [target / "aoes/grid.csv", target / "aoes/island.csv", target / "points.json"]
            first = [path.read_bytes() for path in paths]
            build(target)
            self.assertEqual(first, [path.read_bytes() for path in paths])
            self.assertEqual(first, [(ROOT / path.relative_to(target)).read_bytes() for path in paths])
            points = json.loads(paths[2].read_text())
            self.assertEqual(points["schema"], "ieee123_case_adapter_v2")
            aliases = [point["alias"] for point in points["points"]]
            self.assertEqual(len(aliases), len(set(aliases)))
            self.assertNotIn("plan_battery_kw", aliases, "计划时段选择必须由AOE局部变量完成")

    def test_source_copy_is_locked_and_complete(self):
        lock = json.loads((ROOT / "source-lock.json").read_text())
        self.assertEqual(len(lock["files"]), 7)
        for item in lock["files"]:
            self.assertEqual(hashlib.sha256((ROOT / item["copied_to"]).read_bytes()).hexdigest(), item["sha256"])

    def test_validation_price_variants_are_distinct_and_frozen(self):
        index = json.loads((ROOT / "scenarios.json").read_text())
        self.assertTrue(index["frozen_before_full_run"])
        self.assertEqual(index["schema_version"], 2)
        self.assertEqual(len(index["scenarios"]), 12)
        for item in index["scenarios"]:
            data = (ROOT / item["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), item["sha256"])
            scenario = json.loads(data)
            self.assertEqual(scenario["schema_version"], 2)
            self.assertEqual([v["minute"] for v in scenario["actual"]], list(range(1440)))
            self.assertEqual([v["grid_available"] for v in scenario["actual"]],
                             [not 600 <= minute < 960 for minute in range(1440)])
            self.assertEqual(sum(v["duration_h"] for v in scenario["forecast"]), 24)
            self.assertEqual(sum(not v["grid_connected"] for v in scenario["forecast"]), 24)

    def test_unforecast_stress_is_not_leaked_into_day_ahead_plan(self):
        baseline = json.loads((ROOT / "scenarios/tou__normal.json").read_text())
        for name in ["island_cloud", "island_load_surge", "grid_forecast_error"]:
            stress = json.loads((ROOT / f"scenarios/{name}.json").read_text())
            self.assertEqual(stress["forecast"], baseline["forecast"])
            self.assertNotEqual(stress["actual"], baseline["actual"])


if __name__ == "__main__":
    unittest.main()
