"""通过真实 AOE 验证候选选价、回放分支与同进程请求复位。"""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from legacy_run_bridge import C, Experiment, ROOT
from common import AoeClient

BINARY = ROOT.parents[3]/'target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge'
BASELINE = ROOT/'results_validation_final'


class WorkflowChecks(unittest.TestCase):
    def test_training_is_one_autonomous_request(self):
        # 若宿主仍逐候选调用子模型，或 AOE 选回错误计划，此检查会失败。
        with tempfile.TemporaryDirectory(prefix='aoe_workflow_', dir=ROOT) as temporary:
            output=Path(temporary)
            shutil.copytree(ROOT/'aoes', output/'input_snapshot/aoes')
            with AoeClient(BINARY) as client:
                experiment=Experiment(client, output)
                schedules,candidates=experiment.training()
                experiment.audit.close()
            audit=[json.loads(line) for line in (output/'aoe_audit.jsonl').read_text().splitlines()]
            self.assertEqual(len(audit), 1, '训练顺序与所有价格候选必须属于一次 AOE 工作流请求')
            self.assertEqual(len(audit[0]['response']['solvers']), 21)
            previous=json.loads((BASELINE/'schedules.json').read_text())
            for mode in ['deterministic','stochastic','centralized']:
                for left,right in zip(schedules[mode]['g_base'],previous['selected'][mode]['g_base']):
                    self.assertAlmostEqual(left,right,places=6)
                self.assertEqual(schedules[mode]['sell'],previous['selected'][mode]['sell'])
            for mode in ['deterministic','stochastic']:
                for actual,expected in zip(candidates[mode],previous['candidates'][mode]):
                    self.assertAlmostEqual(actual['dno_cost'],expected['dno_cost'],places=5)


    def test_failed_workflow_is_audited_before_raising(self):
        # 真正被AOE拒绝的请求必须保留原请求和逐扫描失败证据，不能只抛出消息。
        inputs={'strategy':99,'base0':1.2,'base1':.3,'base2':.3,'sell':230,
                'load0':3.715,'load1':1.2,'load2':.72,'renew0':.3,'renew1':.6,'renew2':.6,'renew3':.5}
        with tempfile.TemporaryDirectory(prefix='aoe_workflow_',dir=ROOT) as temporary:
            output=Path(temporary)
            shutil.copytree(ROOT/'aoes',output/'input_snapshot/aoes')
            with AoeClient(BINARY) as client:
                experiment=Experiment(client,output)
                try:
                    with self.assertRaises(RuntimeError) as failure:
                        experiment.workflow('replay_workflow',inputs,'invalid-strategy')
                    records=[json.loads(line) for line in (output/'aoe_audit.jsonl').read_text().splitlines()]
                    self.assertEqual(len(records),1,'失败的真实工作流必须在抛异常前落盘')
                    self.assertEqual(records[0]['inputs'],inputs)
                    self.assertEqual(records[0]['response'],failure.exception.response)
                    self.assertFalse(records[0]['response']['ok'])
                    self.assertEqual(records[0]['response']['workflow']['status'],-1)
                    self.assertTrue(records[0]['response']['workflow']['trace'])
                finally:
                    experiment.audit.close()

    def test_unified_replay_resets_and_recovers_after_rejected_requests(self):
        # 相同进程交错策略、重复场景及失败请求，最终命令必须只依赖当前冻结输入。
        states=json.loads((ROOT/'inputs/validation.json').read_text())
        previous={ (row['strategy'],row['state']['id']):row for row in (json.loads(line) for line in (BASELINE/'dispatch.jsonl').read_text().splitlines()) }
        schedules=json.loads((BASELINE/'schedules.json').read_text())['selected']
        with tempfile.TemporaryDirectory(prefix='aoe_workflow_',dir=ROOT) as temporary:
            output=Path(temporary)
            shutil.copytree(ROOT/'aoes',output/'input_snapshot/aoes')
            with AoeClient(BINARY) as client:
                experiment=Experiment(client,output)
                for strategy,index in [('stochastic',0),('centralized',1499),('deterministic',1),('stochastic',0)]:
                    actual=experiment.recourse(strategy,schedules[strategy],states[index])
                    expected=previous[strategy,states[index]['id']]['g_actual']
                    for left,right in zip(actual,expected): self.assertAlmostEqual(left,right,places=6)
                experiment.audit.flush()
                request=json.loads((output/'aoe_audit.jsonl').read_text().splitlines()[-1])
                invalid=dict(request['inputs']); invalid['strategy']=99
                with self.assertRaises(RuntimeError):
                    client.run_workflow(experiment.models/'replay_workflow.csv',invalid,max_scans=8)
                invalid=dict(request['inputs']); invalid['base0']=1000
                with self.assertRaises(RuntimeError):
                    client.run_workflow(experiment.models/'replay_workflow.csv',invalid,max_scans=8)
                recovered=experiment.recourse('stochastic',schedules['stochastic'],states[0])
                for left,right in zip(recovered,previous['stochastic',states[0]['id']]['g_actual']):
                    self.assertAlmostEqual(left,right,places=6)
                experiment.audit.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--aoe-bin',type=Path,default=BINARY)
    parser.add_argument('--baseline',type=Path,default=BASELINE)
    args=parser.parse_args()
    BINARY=args.aoe_bin.resolve(); BASELINE=args.baseline.resolve()
    unittest.main(argv=['test_workflow.py'])
