"""用删除、篡改和替换身份清单验证迁移验收器不能接受脱离实际输入的结果。"""

import csv
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("verify_native_migration", ROOT / "scripts/verify_native_migration.py")
VERIFY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VERIFY)


def manifest(path, root, files):
    path.write_text("".join(f"{VERIFY.sha256(root/name)}  {name}\n" for name in sorted(files)))


class NativeIdentity(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        self.run = self.root / "native/tou__normal/rule"
        self.inputs = self.run / "_inputs"
        self.case = self.inputs / "case"
        self.case.mkdir(parents=True)
        # 身份测试使用小型冻结副本；不会伪造或发布任何原生物理结果。
        for name in ["points.json", "scenarios.json", "source-lock.json", "IEEELineCodes.DSS"]:
            shutil.copy2(ROOT/name, self.case/name)
        for name in ["source", "templates", "aoes"]:
            shutil.copytree(ROOT/name, self.case/name)
        (self.case/"scenarios").mkdir()
        shutil.copy2(ROOT/"scenarios/tou__normal.json", self.case/"scenarios/tou__normal.json")
        self.config = self.case/"native/cases/tou__normal/rule.json"
        self.config.parent.mkdir(parents=True)
        for name in ["rule.json", "inputs.csv"]:
            shutil.copy2(ROOT/"native/cases/tou__normal"/name, self.config.parent/name)
        self.reference = self.root/"reference/tou__normal/rule"
        self.reference.mkdir(parents=True)
        shutil.copytree(self.case, self.root/"reference/_inputs/case")
        (self.inputs/"tensoreval").write_bytes("身份测试用冻结可执行文件占位".encode("utf-8"))
        core = self.inputs/"core-source"
        core.mkdir()
        for crate in ["psa", "eig-aoe", "eig-expr"]:
            (core/crate/"src").mkdir(parents=True)
            (core/crate/"src/source.rs").write_text("// 身份测试用源码\n")
        shutil.copytree(core, self.root/"reference/_inputs/core-source")
        manifest(self.inputs/"case-sha256.txt", self.case, {str(p.relative_to(self.case)) for p in self.case.rglob("*") if p.is_file()})
        manifest(self.inputs/"binary-sha256.txt", self.inputs, {"tensoreval"})
        manifest(self.inputs/"core-source-sha256.txt", core, {str(p.relative_to(core)) for p in core.rglob("*") if p.is_file()})
        (self.inputs/"scenario.txt").write_text("tou__normal\n")
        (self.inputs/"policy.txt").write_text("rule\n")
        with (self.inputs/"spec.csv").open("w", newline="") as stream:
            writer=csv.writer(stream); writer.writerow(["config_json"]); writer.writerow([self.config])

    def check(self):
        return VERIFY.check_native_identity(self.run, self.reference)

    def test_clean_identity_then_missing_or_modified_inputs(self):
        self.check()
        path = self.config.parent/"inputs.csv"
        original=path.read_bytes()
        path.write_bytes(original+b"\n")
        with self.assertRaises(ValueError): self.check()
        path.write_bytes(original)
        path.unlink()
        with self.assertRaises(ValueError): self.check()

    def test_missing_or_modified_config(self):
        self.check()
        original=self.config.read_bytes()
        self.config.write_bytes(original+b"\n")
        with self.assertRaises(ValueError): self.check()
        self.config.write_bytes(original)
        self.config.unlink()
        with self.assertRaises(ValueError): self.check()

    def test_binary_core_and_manifest_are_required(self):
        for name in ["tensoreval", "core-source/psa/src/source.rs"]:
            path=self.inputs/name
            original=path.read_bytes()
            path.write_bytes(original+b"x")
            with self.assertRaises(ValueError): self.check()
            path.write_bytes(original)
        for name in ["case-sha256.txt", "binary-sha256.txt", "core-source-sha256.txt"]:
            path=self.inputs/name
            original=path.read_bytes(); path.unlink()
            with self.assertRaises(OSError): self.check()
            path.write_bytes(original)

    def test_pass_config_or_points_hash_cannot_change(self):
        config_hash, points_hash=self.check()
        def passes(config_value, points_value):
            path=self.run/"passes.csv"
            with path.open("w",newline="") as stream:
                names=["request_id","attempt","phase","model_id","model_sha256","config_sha256","points_sha256","now_ms","pass_json"]
                writer=csv.DictWriter(stream,fieldnames=names); writer.writeheader()
                for model,name in [(70001,"grid"),(70002,"island")]:
                    writer.writerow(dict(request_id="minute_0000",attempt=0,phase="initialize",model_id=model,now_ms=0,
                        model_sha256=VERIFY.sha256(self.case/f"aoes/{name}.csv"), config_sha256=config_value,points_sha256=points_value,
                        pass_json=json.dumps(dict(actions=[],solvers=[],commands=[]))))
            errors=[]
            VERIFY.check_passes(self.run,[],[],{},errors,config_hash,points_hash)
            return errors
        self.assertEqual(passes(config_hash,points_hash),[])
        self.assertTrue(passes("0"*64,points_hash))
        self.assertTrue(passes(config_hash,"0"*64))

    def test_actual_values_cannot_detach_from_csv(self):
        scenario=json.loads((self.case/"scenarios/tou__normal.json").read_text())
        with (self.config.parent/"inputs.csv").open() as stream:
            inputs=list(csv.DictReader(stream))
        accepted=[dict(request_id=r["request_id"],now_ms=r["now_ms"],values_json=json.dumps({k:float(v) for k,v in r.items() if k!="request_id"})) for r in inputs]
        VERIFY.check_actual_inputs(self.run,scenario,accepted)
        value=json.loads(accepted[5]["values_json"]); value["phase_factor_2"]+=0.1
        accepted[5]["values_json"]=json.dumps(value)
        with self.assertRaises(ValueError): VERIFY.check_actual_inputs(self.run,scenario,accepted)

    def test_replacement_reference_without_identity_is_rejected(self):
        with self.assertRaises(OSError): VERIFY.check_reference_identity(self.root/"reference")


if __name__=="__main__":
    unittest.main()
