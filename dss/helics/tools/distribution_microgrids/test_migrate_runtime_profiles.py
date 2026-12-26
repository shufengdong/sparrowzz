"""迁移开发工具的独立夹具测试，不调用 Rust 构建。"""

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import migrate_runtime_profiles as migration

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except ImportError:
    pa = pq = None


class MigrationTests(unittest.TestCase):
    def test_qsts_selection_and_closed_window(self):
        rows = [{"name": "mg3/b", "terminal_map": ["4", "2"], "configuration": "DELTA"},
                {"name": "mg3/a", "terminal_map": ["1", "4"]},
                {"name": "other/b", "terminal_map": ["2", "4"]}]
        actual = migration.qsts_profiles(rows, "mg3", {"start_tick": 1, "end_tick": 2, "factor": 1.2}, 4)
        self.assertEqual(actual, {"mg3/b": [1.0, 1.2, 1.2, 1.0]})

    def test_qsts_disabled_window_cannot_be_migrated_losslessly(self):
        row = {"name": "mg/b", "terminal_map": ["2", "4"], "qsts_profile_enabled": False}
        with self.assertRaisesRegex(migration.MigrationError, "无损迁移"):
            migration.qsts_profiles([row], "mg", {"start_tick": 0, "end_tick": 0, "factor": 2}, 1)
        self.assertEqual(migration.qsts_profiles([row], "mg", {"start_tick": 0, "end_tick": 0, "factor": 1}, 1), {})

    def test_hierarchy_grounding_and_profile_flag(self):
        def row(name, terminals, **changes):
            return {"name": name, "bus": "b", "configuration": "WYE", "terminal_map": terminals,
                    "p_nom": [1.0], "q_nom": [0.2], **changes}
        buses = [{"id": "b", "grounded": ["earth"]}]
        rows = [row("mg/b", ["2", "earth"]), row("mg/implicit", ["2"]),
                row("mg/off", ["2", "0"], qsts_profile_enabled=False), row("mg/delta", ["2", "4"], configuration="DELTA")]
        actual = migration.hierarchical_profiles(rows, buses, {"start_tick": 0, "end_tick": 0, "factor": 2}, 2)
        self.assertEqual(actual, {"mg/b": [2.0, 1.0], "mg/implicit": [2.0, 1.0]})
        for neutral in ["4", "N"]:
            with self.subTest(neutral=neutral), self.assertRaises(migration.MigrationError):
                migration.hierarchical_profiles([row("mg/b", ["2", neutral])], buses,
                                                {"start_tick": 0, "end_tick": 0, "factor": 2}, 2)

    def test_window_overflow_and_duplicate_owned_names(self):
        with self.assertRaises(migration.MigrationError):
            migration.qsts_profiles([], "mg", {"start_tick": 0, "end_tick": 3, "factor": 2}, 3)
        row = {"name": "mg/b", "terminal_map": ["2", "4"]}
        with self.assertRaises(migration.MigrationError):
            migration.qsts_profiles([row, row], "mg", {"start_tick": 0, "end_tick": 0, "factor": 2}, 1)

    def test_file_escape(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaises(migration.MigrationError):
                migration.safe_path(root, "../outside")
            (root / "link").symlink_to(root.parent / "outside")
            with self.assertRaises(migration.MigrationError):
                migration.safe_path(root, "link/a")

    def test_profile_targets_and_values_must_be_valid(self):
        migration.validate_profiles({"mg/b": [0.0]}, {"mg/b": {}}, 1)
        for profiles in [{"foreign": [1.0]}, {"mg/b": []}, {"mg/b": [float("nan")]}, {"mg/b": [False]}]:
            with self.subTest(profiles=profiles), self.assertRaises(migration.MigrationError):
                migration.validate_profiles(profiles, {"mg/b": {}}, 1)

    @unittest.skipIf(pa is None, "当前解释器未安装 pyarrow")
    def test_hierarchical_parquet_migration_and_atomic_validation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            rows = [{"name": "b", "bus": "bus", "configuration": "WYE", "terminal_map": ["2", "earth"],
                     "p_nom": [1.0], "q_nom": [0.2], "qsts_profile_enabled": True}]
            for owner in ["dn", "mg"]:
                (root / owner).mkdir()
                pq.write_table(pa.Table.from_pylist(rows), root / owner / "load.parquet")
            pq.write_table(pa.Table.from_pylist([{"id": "bus", "grounded": ["earth"]}]), root / "mg/bus.parquet")
            document = {"schema_version": 1, "tick_count": 2, "distribution": {"id": "dn"}, "microgrid": {"id": "mg"},
                        "phase_b_extra": {"start_tick": 0, "end_tick": 0, "factor": 1.5}, "files": {}}
            case_path = root / "case.json"
            case_path.write_text(json.dumps(document), encoding="utf-8")
            migration.migrate(root)
            new = json.loads(case_path.read_text())
            self.assertEqual(new["schema_version"], 2)
            self.assertEqual(new["distribution"]["load_profiles"], {})
            self.assertEqual(new["microgrid"]["load_profiles"], {"b": [1.5, 1.0]})
            self.assertNotIn("phase_b_extra", new)
            self.assertEqual(migration.migrate(root)["changed_files"], [])
            document["phase_b_extra"]["end_tick"] = 9
            case_path.write_text(json.dumps(document), encoding="utf-8")
            before = case_path.read_bytes()
            with self.assertRaises(migration.MigrationError):
                migration.migrate(root)
            self.assertEqual(case_path.read_bytes(), before)

    @unittest.skipIf(pa is None, "当前解释器未安装 pyarrow")
    def test_parquet_dry_run_identity_closure_and_idempotency(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            assets = root / "sample/assets"
            network = assets / "variants/only/partition/mg3"
            network.mkdir(parents=True)
            pq.write_table(pa.Table.from_pylist([{"name": "mg3/b", "terminal_map": ["2", "4"]}]), network / "load.parquet")
            scenario = {"tick_count": 3, "distribution_load_multiplier": [1.0] * 3,
                        "microgrids": [{"id": "mg3", "phase_b_extra": {"start_tick": 1, "end_tick": 1, "factor": 1.2}}],
                        "scaling_formulas": {"mg3.phase_b_wye.load.p_nom/q_nom": "old"}}
            manifest = {"schema_version": 1, "scenario": copy.deepcopy(scenario), "variants": [
                {"id": "only", "partition": [{"id": "mg3", "tables": [{"name": "load", "path": "variants/only/partition/mg3/load.parquet"}]}]}]}
            def write(path, value):
                path.write_text(json.dumps(value), encoding="utf-8")
            write(assets / "manifest.json", manifest)
            write(assets / "scenario.json", scenario)
            expected = root / "sample/baseline/expected.json"
            expected.parent.mkdir()
            expected.write_bytes(b'{"phase_b_extra": "historical", "value": 1.234}')
            files = [{"path": "assets/manifest.json", "sha256": "old", "byte_size": 0},
                     {"path": "assets/scenario.json", "sha256": "old", "byte_size": 0}]
            write(root / "sample/manifest.json", {"case_id": "sample", "schema_version": 1, "files": files})
            write(root / "catalog.json", {"schema_version": 1, "cases": [{"case_id": "sample", "manifest_sha256": "old"}]})
            parquet_before = (network / "load.parquet").read_bytes()
            expected_before = expected.read_bytes()
            original = (assets / "manifest.json").read_bytes()
            self.assertTrue(migration.migrate(root, dry_run=True)["changed_files"])
            self.assertEqual((assets / "manifest.json").read_bytes(), original)
            migration.migrate(root)
            new = json.loads((assets / "manifest.json").read_text())
            self.assertEqual(new["schema_version"], 2)
            mg = new["scenario"]["microgrids"][0]
            self.assertEqual(mg["microgrid_bus"], "650")
            self.assertNotIn("phase_b_extra", mg)
            self.assertEqual(mg["load_profiles"], {"mg3/b": [1.0, 1.2, 1.0]})
            case = json.loads((root / "sample/manifest.json").read_text())
            for record in case["files"]:
                data = (root / "sample" / record["path"]).read_bytes()
                self.assertEqual(record["sha256"], hashlib.sha256(data).hexdigest())
                self.assertEqual(record["byte_size"], len(data))
            catalog = json.loads((root / "catalog.json").read_text())
            self.assertEqual(catalog["cases"][0]["manifest_sha256"], hashlib.sha256((root / "sample/manifest.json").read_bytes()).hexdigest())
            self.assertEqual((network / "load.parquet").read_bytes(), parquet_before)
            self.assertEqual(expected.read_bytes(), expected_before)
            self.assertEqual(migration.migrate(root)["changed_files"], [])


if __name__ == "__main__":
    unittest.main()
