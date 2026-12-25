"""主配准备工具的外部编号、采样绑定与来源记录回归。"""
import math
import unittest
import numpy as np
from prepare import build_transmission_inputs


class PrepareTests(unittest.TestCase):
    def case(self):
        return {"baseMVA": 100., "bus": np.array([[42., 1., 10., 2., 0., 0., 1., 1., 0., 138., 1., 1.1, .9],
                                                    [118., 1., 20., 4., 0., 0., 1., 1., 0., 138., 1., 1.1, .9]]),
                "gen": np.array([[42., 0., 0., 10., -10., 1., 100., 1., np.inf, -np.inf]]),
                "branch": np.array([[42., 118., .1, .2, 0., 0., 0., 0., 0., 0., 1., -360., 360.]]),
                "gencost": np.array([[2., 0., 0., 2., 1., 0.]])}

    def test_original_row_profile_binding_and_external_ids_are_preserved(self):
        profiles = np.ones((288, 9)); profiles[:, 1] = 2.
        data, scenario = build_transmission_inputs(self.case(), profiles, 3)
        self.assertEqual([r[0] for r in data["bus"]], [42., 118.])
        self.assertEqual(data["gen"][0][8:], ["Infinity", "-Infinity"])
        self.assertEqual(data["gen_ids"], ["gen:0"])
        bindings = {(p["object_id"], p["field"]): p["values"] for p in scenario["profiles"]}
        self.assertEqual(bindings[("42", "pd_mw")], [10., 10., 10.])
        self.assertEqual(bindings[("118", "pd_mw")], [40., 40., 40.])
        self.assertAlmostEqual(bindings[("118", "qd_mvar")][0], 40. * math.tan(math.acos(.85)))
        self.assertEqual(scenario["grid"], {"start_ns": 0, "step_ns": 300_000_000_000, "ticks": 3})
        self.assertEqual(scenario["mode"], {"PeriodicOpf": {"stride_ticks": 3}})

    def test_short_or_invalid_profiles_are_rejected(self):
        for count in (0, 289):
            with self.assertRaises(ValueError):
                build_transmission_inputs(self.case(), np.ones((288, 9)), count)
        with self.assertRaises(ValueError):
            build_transmission_inputs(self.case(), np.ones((2, 9)), 3)


if __name__ == "__main__":
    unittest.main()
