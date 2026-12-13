"""原生适配的数学身份和物理端口绑定回归。"""
import csv
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class NativeContract(unittest.TestCase):
    def generate(self, target):
        completed = subprocess.run([sys.executable,str(ROOT/'generate_native.py'),'--output',str(target)],capture_output=True,text=True)
        self.assertEqual(completed.returncode,0,completed.stderr)

    def test_original_solver_identity_and_published_reference(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            self.generate(target)
            csv.field_size_limit(2_000_000)
            with (ROOT/'aoes/control.csv').open() as stream:
                original = list(csv.reader(stream))
            with (target/'control.csv').open() as stream:
                native = list(csv.reader(stream))
            self.assertEqual(native[:-1],original[:-1])
            self.assertEqual(native[-1][:6],original[-1][:6])
            self.assertTrue(native[-1][6].startswith(original[-1][6]+';cmd_reference_bus:1+island_mode;'))
            self.assertIn('cmd_central_p2_0:',native[-1][6])
            self.assertIn('cmd_p6_23:',native[-1][6])

    def test_96_snapshots_bind_each_actual_hour_total_to_three_phases(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            self.generate(target)
            with (target/'layout.csv').open() as stream:
                snapshots = list(csv.DictReader(stream))
            with (target/'bindings.csv').open() as stream:
                ports = list(csv.DictReader(stream))
            self.assertEqual(len(snapshots),96)
            self.assertEqual(len({row['request_id'] for row in snapshots}),96)
            self.assertEqual(len(ports),96*11)
            cfg = json.loads((ROOT/'input.json').read_text())
            for snapshot in snapshots:
                own = [row for row in ports if row['request_id']==snapshot['request_id']]
                p = [row for row in own if row['column']=='p_nom']
                self.assertEqual({row['element'] for row in p},{f'net{bus}' for bus in range(2,7)})
                for row in p:
                    bus,t = int(row['element'][-1]),int(snapshot['hour'])-1
                    prefix = 'central_' if snapshot['method']=='central' else ''
                    self.assertEqual(row['source'],f'cmd_{prefix}p{bus}_{t}')
                    self.assertAlmostEqual(float(row['scale']),-1000/3)
                    self.assertEqual(int(row['index']),-1)
                source = next(row for row in own if row['table']=='voltage_source')
                self.assertEqual(source['source'],'source_bus')
                self.assertNotIn('source_bus',snapshot)
            program = (target/'main.rss').read_text()
            self.assertFalse(any(name.endswith('_columns') for name in re.findall(r'(?m)^([a-z_][a-z_0-9]*)\s*=',program)), '生成帧名不能使用RSDss保留的_columns后缀')
            self.assertEqual(program.count('aoe_workflow('),1)
            self.assertEqual(program.count('ds_pf_batch('),1)
            self.assertIn('join(commands, source_catalog',program)
            self.assertIn('col(cmd_reference_bus)',program)
            self.assertNotIn('AoeClient',program)
            self.assertEqual(cfg['hours'],24)

class NativeVerification(unittest.TestCase):
    def test_changed_export_expression_is_rejected(self):
        from generate_native import generate
        from verify_native import check_adapter
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            generate(target)
            check_adapter(ROOT,target)
            control = target/'control.csv'
            control.write_text(control.read_text().replace('cmd_reference_bus:1+island_mode','cmd_reference_bus:1'))
            with self.assertRaises(AssertionError):
                check_adapter(ROOT,target)

    def test_applied_port_injection_and_reference_cannot_be_forged(self):
        from verify_native import check_ports
        commands = {'cmd_reference_bus':2,'cmd_p2_0':3.0,'cmd_p3_0':4.0,'cmd_p4_0':5.0,'cmd_p5_0':6.0,'cmd_p6_0':7.0}
        rows = []
        for bus in range(2,7):
            for column,source,value in [('p_nom',f'cmd_p{bus}_0',-1000*commands[f'cmd_p{bus}_0']/3),('q_nom','zero_var',0)]:
                rows.append(dict(table='load',element=f'net{bus}',column=column,source=source,index='-1',applied_json=json.dumps([value]*3)))
        rows.append(dict(table='voltage_source',element='source',column='bus',source='source_bus',index='-1',applied_json='"b2"'))
        check_ports(rows,commands,'admm',0)
        rows[-1]['applied_json']='"b1"'
        with self.assertRaises(AssertionError):
            check_ports(rows,commands,'admm',0)


if __name__ == '__main__':
    unittest.main()
