"""验证案例统计的时间、电量和完整性口径。"""

import unittest
import pathlib
import tempfile
import json
import hashlib
import reproduce
from analyze import evaluate
from reproduce import compare_rows


class MetricsTest(unittest.TestCase):
    def rows(self):
        return [dict(time_s=10.0, load_multiplier=1.0, v_min_pu=0.97, v_max_pu=1.06,
                     pv_v_max_pu=1.06, p_output_w=900.0, q_output_var=0.0,
                     p_command_w=900.0, q_command_var=0.0, loss_w=36.0,
                     control_actions=0.0, converged="true"),
                dict(time_s=20.0, load_multiplier=1.0, v_min_pu=0.98, v_max_pu=1.04,
                     pv_v_max_pu=1.04, p_output_w=800.0, q_output_var=-50.0,
                     p_command_w=800.0, q_command_var=-50.0, loss_w=36.0,
                     control_actions=1.0, converged="true")]

    def test_first_interval_and_energy(self):
        result = evaluate(self.rows(), dict(step_s=10.0, rows=2, pv_available_w=1000.0))
        self.assertEqual(result["overvoltage_sample_seconds"], 10.0)
        self.assertAlmostEqual(result["curtailed_kwh"], 300.0 * 10.0 / 3_600_000.0)
        self.assertAlmostEqual(result["loss_kwh"], 72.0 * 10.0 / 3_600_000.0)
        self.assertEqual(result["setpoint_transitions"], 1)

    def test_missing_step_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(self.rows()[:1], dict(step_s=10.0, rows=2, pv_available_w=1000.0))

    def test_nonconvergence_is_rejected(self):
        rows = self.rows()
        rows[1]["converged"] = "false"
        with self.assertRaises(ValueError):
            evaluate(rows, dict(step_s=10.0, rows=2, pv_available_w=1000.0))

    def test_nonfinite_is_rejected(self):
        rows = self.rows()
        rows[1]["q_output_var"] = float("nan")
        with self.assertRaises(ValueError):
            evaluate(rows, dict(step_s=10.0, rows=2, pv_available_w=1000.0))

    def test_repeated_time_is_rejected(self):
        rows = self.rows()
        rows[1]["time_s"] = 10.0
        with self.assertRaises(ValueError):
            evaluate(rows, dict(step_s=10.0, rows=2, pv_available_w=1000.0))

    def test_voltage_comparison_uses_physical_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = pathlib.Path(directory) / "a.csv", pathlib.Path(directory) / "b.csv"
            a.write_text("time_s,bus,phase,v_pu\n10,633,1,1.01\n10,645,2,1.02\n")
            b.write_text("time_s,bus,phase,v_pu\n10,645,2,1.02\n10,633,1,1.01\n")
            compare_rows(a, b, 1e-6, ("time_s", "bus", "phase"))

    def test_numeric_looking_ids_remain_distinct(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = pathlib.Path(directory) / "a.csv", pathlib.Path(directory) / "b.csv"
            a.write_text("time_s,bus,phase,v_pu\n10,001,1,1.01\n")
            b.write_text("time_s,bus,phase,v_pu\n10,1,1,1.01\n")
            with self.assertRaises(ValueError):
                compare_rows(a, b, 1e-6, ("time_s", "bus", "phase"))

    def test_changed_integral_is_rejected(self):
        with self.assertRaises(ValueError):
            reproduce.compare_metrics({"loss_kwh": 100.0}, {"loss_kwh": 1.0})

    def test_changed_registration_identity_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            base = pathlib.Path(directory)
            (base / "scenario.json").write_text('{"role":"holdout"}')
            snapshot = {"scenario.json": hashlib.sha256((base / "scenario.json").read_bytes()).hexdigest()}
            (base / "scenario.json").write_text('{"role":"development"}')
            with self.assertRaises(ValueError):
                reproduce.check_file_identity(base, snapshot)

    def test_previous_success_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            base = pathlib.Path(directory)
            marker = base / "verification.json"
            marker.write_text('{"status":"pass"}')
            with self.assertRaises(ValueError):
                reproduce.require_empty_output(base)
            self.assertEqual(json.loads(marker.read_text())["status"], "pass")


if __name__ == "__main__":
    unittest.main()
