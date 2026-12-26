"""独立审计必须识别输入篡改和保存结果篡改。"""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from pypower.api import case9, ppoption, runpf

from audit import physical_audit, read_artifact, compare_pf, validate_master, verify_final_tables


def boundary_fixture():
    link = dict(pcc_id="pcc", network_id="feeder", transmission_bus=118, distribution_base_kv=138.,
                distribution_bus="pcc", load_scale=15., initial_vm_scale=1.043, initial_va_deg=0., zb_r_ohm=.1, zb_x_ohm=.1)
    e = [138000 / np.sqrt(3) * 1.043 * np.exp(1j * np.deg2rad(angle)) for angle in (0, -120, 120)]
    power = [[1000., 100.] for _ in range(3)]
    bus = [118., 3., .045, .0045, 0., 0., 1., 1.043, 0., 138., 1., 1.06, .94]
    voltage = dict(pcc_id="pcc", voltage_v=[[z.real, z.imag] for z in e])
    master = dict(tick=0, time_ns=0, powers=[dict(pcc_id="pcc", power_va=power)], pcc_loads=[dict(bus_id=118, pd_mw=.045, qd_mvar=.0045)],
                  boundary_input=[voltage], boundary_output=[copy.deepcopy(voltage)],
                  transmission=dict(tick=0, time_ns=0, input=dict(data=dict(bus=[bus], base_mva=100.)), opf_input=None, opf=None, pf=dict(bus=[copy.deepcopy(bus)])))
    master["transmission"]["input"]["data"]["bus"][0][7] = 1.
    scenario = dict(links=[link], transmission=dict(grid=dict(start_ns=0, step_ns=300000000000, ticks=1), mode="PfOnly"))
    return master, scenario


class AuditTests(unittest.TestCase):
    def test_physical_audit_uses_original_input(self):
        case = case9()
        for name in ("bus", "gen", "branch", "gencost"):
            case[name] = case[name].astype(float)
        solved, success = runpf(case, ppoption(VERBOSE=0, OUT_ALL=0))
        self.assertTrue(success)
        original = {"base_mva": case["baseMVA"], **{k: case[k].tolist() for k in ("bus", "gen", "branch", "gencost")}}
        point = {k: solved[k].tolist() for k in ("bus", "gen", "branch")}
        self.assertTrue(physical_audit(original, point)["passed"])
        changed = copy.deepcopy(original)
        changed["bus"][4][2] += 100
        self.assertFalse(physical_audit(changed, point)["passed"])

    def test_reference_comparison_checks_branch_and_bus(self):
        case = case9()
        for name in ("bus", "gen", "branch", "gencost"):
            case[name] = case[name].astype(float)
        solved, _ = runpf(case, ppoption(VERBOSE=0, OUT_ALL=0))
        point = {k: solved[k].tolist() for k in ("bus", "gen", "branch")}
        self.assertTrue(compare_pf(point, solved)["passed"])
        point["branch"][0][13] += 1
        self.assertFalse(compare_pf(point, solved)["passed"])

    def test_artifact_rejects_replaced_bytes_and_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw = b'{"tick":0}'
            (root / "master.json").write_bytes(raw)
            identity = dict(path="master.json", bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            self.assertEqual(json.loads(read_artifact(root, identity)), {"tick": 0})
            (root / "master.json").write_bytes(b'{"tick":1}')
            with self.assertRaises(ValueError):
                read_artifact(root, identity)
            (root / "link").symlink_to(root / "master.json")
            with self.assertRaises(ValueError):
                read_artifact(root, {**identity, "path": "link"})

    def test_exchange_requires_complete_payload_and_actual_input_mapping(self):
        master, scenario = boundary_fixture()
        validate_master(master, scenario, None)
        for field in ("powers", "pcc_loads", "boundary_input", "boundary_output"):
            changed = copy.deepcopy(master)
            changed[field] = []
            with self.assertRaises(ValueError):
                validate_master(changed, scenario, None)
        changed = copy.deepcopy(master)
        changed["transmission"]["input"]["data"]["bus"][0][2] += 1
        with self.assertRaises(ValueError):
            validate_master(changed, scenario, None)

    def test_exchange_requires_opf_schedule_and_voltage_formula(self):
        master, scenario = boundary_fixture()
        scenario["transmission"]["mode"] = {"PeriodicOpf": {"stride_ticks": 3}}
        with self.assertRaises(ValueError):
            validate_master(master, scenario, None)
        master, scenario = boundary_fixture()
        master["boundary_output"][0]["voltage_v"][0][0] += 1
        with self.assertRaises(ValueError):
            validate_master(master, scenario, None)

    def test_final_tables_require_readable_matching_projection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("ts_bus", "ts_gen", "ts_branch", "ds_bus_phase", "ds_branch_flow", "pcc_exchange", "step_summary", "metadata"):
                (root / (name + ".parquet")).write_bytes(b"")
            with self.assertRaises((ValueError, OSError)):
                verify_final_tables(root, [], dict(run_id="run", complete=True))

    def test_valid_parquet_tampering_and_embedded_metadata_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            step = root / "steps/000000"
            step.mkdir(parents=True)
            table = pa.table(dict(run_id=["run"], value=[1.]))
            artifacts = []
            for name in ("ts_bus", "ts_gen", "ts_branch", "ds_bus_phase", "ds_branch_flow", "pcc_exchange", "step_summary"):
                pq.write_table(table, root / (name + ".parquet"))
                pq.write_table(table, step / (name + ".parquet"))
                raw = (step / (name + ".parquet")).read_bytes()
                artifacts.append(dict(name=name, path=name + ".parquet", bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
            metadata = dict(run_id="run", complete=True, schema_version=1, case_numeric_digest="a" * 64,
                            package_digest="b" * 64, configuration=dict(value=3), failure=None)
            final = {**{key: metadata[key] for key in ("run_id", "complete", "schema_version", "case_numeric_digest", "package_digest")}, "metadata_json": json.dumps(metadata)}
            pq.write_table(pa.Table.from_pylist([final]), root / "metadata.parquet")
            records = [dict(tick=0, tables=artifacts)]
            verify_final_tables(root, records, metadata)
            pq.write_table(pa.table(dict(run_id=["run"], value=[9.])), root / "pcc_exchange.parquet")
            with self.assertRaises(ValueError):
                verify_final_tables(root, records, metadata)
            pq.write_table(table, root / "pcc_exchange.parquet")
            changed = copy.deepcopy(metadata)
            changed["configuration"]["value"] = 9
            final["metadata_json"] = json.dumps(changed)
            pq.write_table(pa.Table.from_pylist([final]), root / "metadata.parquet")
            with self.assertRaises(ValueError):
                verify_final_tables(root, records, metadata)

    def test_multiple_feeders_cannot_exchange_each_others_pcc_details(self):
        master, scenario = boundary_fixture()
        link = copy.deepcopy(scenario["links"][0])
        link.update(pcc_id="pcc2", network_id="feeder2", transmission_bus=119)
        scenario["links"].append(link)
        for field in ("boundary_input", "boundary_output", "powers"):
            second = copy.deepcopy(master[field][0])
            second["pcc_id"] = "pcc2"
            master[field].append(second)
        master["pcc_loads"].append(dict(bus_id=119, pd_mw=.045, qd_mvar=.0045))
        for rows in (master["transmission"]["input"]["data"]["bus"], master["transmission"]["pf"]["bus"]):
            rows.append([119.] + rows[0][1:])
        record = dict(feeders=[])
        def encoded(values):
            return [[z.real, z.imag] for z in values]
        for i, link in enumerate(scenario["links"]):
            e = np.asarray([complex(*z) for z in master["boundary_input"][i]["voltage_v"]])
            power = np.asarray([complex(*z) for z in master["powers"][i]["power_va"]])
            current = (power / e).conjugate()
            voltage = e - (.1 + .1j) * current
            pcc = dict(pcc_id=link["pcc_id"], bus="pcc", phase_order=[1, 2, 3], voltage=encoded(e), bus_voltage=encoded(voltage),
                       current=encoded(current), source_current=encoded(current), power=encoded(power), source_power=encoded(voltage * current.conjugate()))
            record["feeders"].append(dict(network_id=link["network_id"], pccs=[pcc]))
        validate_master(master, scenario, None, record)
        a, b = record["feeders"]
        a["pccs"], b["pccs"] = b["pccs"], a["pccs"]
        with self.assertRaises(ValueError):
            validate_master(master, scenario, None, record)


if __name__ == "__main__":
    unittest.main()
