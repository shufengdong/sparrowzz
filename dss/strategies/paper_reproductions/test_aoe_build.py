"""验证公共离线构造合同，不启动旧桥接进程或执行案例控制。"""
import csv
import json
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.aoe_build import Workflow, write_milp


class OfflineAoeBuildContract(unittest.TestCase):
    def test_namespaced_solver_keeps_math_and_failure_action_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            solver_path = root / 'solver.csv'
            write_milp(solver_path, ['x'], 'min(x)', ['x>=demand'], ['x:[3/0/4]'])
            workflow = Workflow(84001, '离线构造合同')
            solver = workflow.import_solver(solver_path, 'main', {'demand':'base+delta'})
            workflow.stage(1, '主问题').solve(solver).complete()
            workflow.stage(2, '备用终止').abort()
            workflow.on_solver_failure(1, 2)
            model = root / 'control.csv'
            workflow.write(model, {'cmd_x':solver.variables['x']}, {'main_x':'0'})
            with model.open(newline='') as stream:
                rows = list(csv.reader(stream))
            actions = [row for row in rows if len(row)>6 and row[4] in ['MILP','SET_POINTS','NONE']]
            index, action = next((i,row) for i,row in enumerate(actions) if row[4]=='MILP')
            self.assertEqual(action[5], 'min(main_x);\nmain_x>=(base+delta);\nmain_x:[3/0/4]')
            self.assertTrue(any(f'wf_error_action=={index}' in row[5] for row in rows if len(row)>5))
            metadata = json.loads(model.with_suffix('.points.json').read_text())
            self.assertEqual(metadata['outputs'], ['cmd_x','cmd_wf_status','cmd_wf_stage'])
            self.assertTrue(metadata['workflow'])

    def test_undeclared_stage_write_and_duplicate_import_rejected(self):
        workflow = Workflow()
        with self.assertRaisesRegex(ValueError, '未声明局部状态'):
            workflow.stage(1, '拒绝非法写入').set({'unknown':'1'})
        with tempfile.TemporaryDirectory() as directory:
            model = Path(directory)/'solver.csv'
            write_milp(model, ['x'], 'min(x)', [], ['x:[3/0/4]'])
            workflow.import_solver(model, 'solver')
            with self.assertRaisesRegex(ValueError, '命名空间重复'):
                workflow.import_solver(model, 'solver')


class SharedBuildSourceIdentity(unittest.TestCase):
    def load_case_module(self, relative):
        path = Path(__file__).resolve().parents[1]/relative
        spec = importlib.util.spec_from_file_location('case_source_identity', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_ieee33_freeze_includes_shared_builder_and_removes_stale_snapshot(self):
        module = self.load_case_module('ieee33_stochastic_aoe/build_native.py')
        with tempfile.TemporaryDirectory() as directory:
            module.ROOT = Path(directory)
            module.NATIVE = module.ROOT/'native'
            (module.ROOT/'inputs').mkdir()
            (module.ROOT/'aoes').mkdir()
            (module.ROOT/'model').mkdir()
            (module.ROOT/'model/Master.dss').write_text('')
            stale = module.NATIVE/'input_snapshot/legacy_run_bridge.py'
            stale.parent.mkdir(parents=True)
            stale.write_text('旧快照项')
            manifest = module.freeze_native_inputs()['input_hashes']
            self.assertIn('shared_sources/aoe_build.py', manifest)
            self.assertIn('shared_sources/paper_support.py', manifest)
            self.assertFalse(stale.exists())
            for name in ['shared_sources/aoe_build.py','shared_sources/paper_support.py']:
                self.assertEqual((module.NATIVE/'input_snapshot'/name).read_bytes(), module.source_path(name).read_bytes())

    def test_restoration_source_identity_covers_shared_offline_builder(self):
        module = self.load_case_module('ieee123_restoration_aoe/scripts/run.py')
        paths = module.source_paths()
        self.assertIn('shared_sources/aoe_build.py', paths)
        self.assertTrue(paths['shared_sources/aoe_build.py'].is_file())


if __name__=='__main__':
    unittest.main()
