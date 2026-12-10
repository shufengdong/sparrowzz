"""对真实运行产物做发布命令与HV基准篡改回归，不重新求解调度。"""
import argparse
import contextlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from verify import check
ROOT=Path(__file__).resolve().parent
BASELINE=None


class IntegrityChecks(unittest.TestCase):
    def test_original_passes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(check(BASELINE)['passed'])

    def test_published_command_tampering_rejected(self):
        with tempfile.TemporaryDirectory(prefix='results_integrity_',dir=ROOT) as temporary:
            output=Path(temporary)/'copy'
            shutil.copytree(BASELINE,output)
            path=output/'aoe_audit.jsonl'
            lines=path.read_text().splitlines()
            item=json.loads(lines[0])
            item['response']['commands']['cmd_g']+=.1
            lines[0]=json.dumps(item)
            path.write_text('\n'.join(lines)+'\n')
            with contextlib.redirect_stdout(io.StringIO()),self.assertRaises(SystemExit):
                check(output)
            self.assertIn('AOE实际发布命令与求解值不一致',json.loads((output/'verification.json').read_text())['errors'])

    def test_scenario_dependent_hv_baseline_rejected(self):
        with tempfile.TemporaryDirectory(prefix='results_integrity_',dir=ROOT) as temporary:
            output=Path(temporary)/'copy'
            shutil.copytree(BASELINE,output)
            path=output/'dispatch.jsonl'
            rows=[json.loads(line) for line in path.read_text().splitlines()]
            row=rows[0]
            saved=row['balancing_cost']
            row['hv_base_physical_mw']=row['physical']['hv_mw']
            row['total_cost']-=saved
            row['redispatch_cost']-=saved
            row['profit'][0]+=saved
            row['balancing_cost']=0
            path.write_text('\n'.join(json.dumps(r) for r in rows)+'\n')
            summary=json.loads((output/'summary.json').read_text())
            metrics=summary['metrics'][row['strategy']]
            for key in ['total_cost','redispatch_cost','balancing_cost']:
                metrics[key]-=saved/summary['scenario_count']
            metrics['profit'][0]+=saved/summary['scenario_count']
            (output/'summary.json').write_text(json.dumps(summary))
            with contextlib.redirect_stdout(io.StringIO()),self.assertRaises(SystemExit):
                check(output)
            self.assertIn('实际回放篡改了冻结HV第一阶段基准',json.loads((output/'verification.json').read_text())['errors'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('baseline',type=Path)
    BASELINE=parser.parse_args().baseline.resolve()
    unittest.main(argv=['test_integrity.py'])
