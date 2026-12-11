"""验收工作流数学身份、运行器控制边界及真实轨迹的负向用例。"""
import copy
import csv
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT.parent/'paper_reproductions'))
from generate import build
from acceptance import check_workflow_models, check_workflow_audit


class WorkflowIdentity(unittest.TestCase):
    def test_twelve_original_problems_and_independent_caches(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            build(json.loads((ROOT/'input.json').read_text()),path/'aoes')
            manifest,names = check_workflow_models(path)
            self.assertEqual(len(manifest['solvers']),12)
            self.assertTrue(names)
            self.assertEqual(manifest['solvers']['3']['name'],'mc3')
            self.assertEqual(manifest['solvers']['4']['name'],'mc3_cold')

    def test_native_runtime_keeps_all_control_in_one_workflow(self):
        program = (ROOT/'native/main.rss').read_text()
        self.assertEqual(program.count('aoe_workflow('),1)
        self.assertEqual(program.count('ds_pf_batch('),1)
        for name in ['run.py','run_native.sh']:
            runtime = (ROOT/name).read_text()
            self.assertNotIn('AoeClient',runtime)
            self.assertNotIn('from physical',runtime)
            self.assertNotIn('load_dss',runtime)
        self.assertNotIn('tolerance', (ROOT/'run.py').read_text())


@unittest.skipUnless(os.environ.get('DECC_AOE_RESULT'),'需先完成真实工作流运行')
class WorkflowTraceRejection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = Path(os.environ['DECC_AOE_RESULT']).resolve()
        cls.cfg = json.loads((cls.path/'input.json').read_text())
        result_path = cls.path/('result-native.json' if (cls.path/'result-native.json').exists() else 'result.json')
        cls.result = json.loads(result_path.read_text())
        native_audit = cls.path/'frames/out_audit.csv'
        if native_audit.exists():
            csv.field_size_limit(1_000_000_000)
            with native_audit.open(newline='') as stream:
                cls.records = [{'mode':row['request_id'],'inputs':json.loads(row['inputs_json']),
                                'reply':json.loads(row['response_json'])} for row in csv.DictReader(stream)]
        else:
            with (cls.path/'audit.jsonl').open() as stream:
                cls.records = [json.loads(line) for line in stream]


    def check_modified(self, mutate):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path/'aoes').symlink_to(self.path/'aoes',target_is_directory=True)
            records = copy.deepcopy(self.records)
            result = copy.deepcopy(self.result)
            mutate(records,result)
            (path/'audit.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in records))
            with self.assertRaises((AssertionError,KeyError,IndexError)):
                check_workflow_audit(path,self.cfg,result)

    def test_actual_trace_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path/'aoes').symlink_to(self.path/'aoes',target_is_directory=True)
            (path/'audit.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in self.records))
            check_workflow_audit(path,self.cfg,self.result)

    def test_forged_residual_is_rejected(self):
        self.check_modified(lambda records,result:result['grid']['admm']['history'][-1].update(primal_inf_kw=0))

    def test_forged_final_dispatch_is_rejected(self):
        self.check_modified(lambda records,result:result['grid']['admm']['dispatch']['3'][0].update(g=result['grid']['admm']['dispatch']['3'][0]['g']+1))

    def test_missing_solver_audit_is_rejected(self):
        def mutate(records,result):
            next(row for row in records[0]['reply']['workflow']['trace'] if row.get('solvers'))['solvers'] = []
        self.check_modified(mutate)

    def test_false_completion_is_rejected(self):
        def mutate(records,result):
            first = next(row for row in records[0]['reply']['workflow']['trace'] if row.get('commands'))
            first['commands']['cmd_wf_status'] = 1
        self.check_modified(mutate)

    def test_wrong_cold_identity_is_rejected(self):
        def mutate(records,result):
            row = next(row for row in records[0]['reply']['workflow']['trace'] if row.get('solvers') and row['commands']['cmd_record_kind']==2)
            row.pop('commands')
            row['error'] = {'kind':'SolverFailure','code':1,'action_index':-1,'message':'非法动作编号的负向验收'}
        self.check_modified(mutate)

    def test_island_aggregate_stop_regression(self):
        self.check_modified(lambda records,result:result['island']['admm']['history'][-1].update(aggregate_island_mismatch_kw=.278002))


if __name__ == '__main__':
    unittest.main()
