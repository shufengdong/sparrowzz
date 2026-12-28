"""用真实 CLI 验证 DSS 开关线路的策略绑定、延时动作与物理重求解。"""
import csv
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


DSS = Path(__file__).resolve().parents[1]
REPOSITORY = DSS.parents[1]
SOURCE = DSS / 'basic/aoe_switch_control_qsts.rss'


@unittest.skipUnless(os.environ.get('TENSOREVAL_BIN'), '需设置 TENSOREVAL_BIN 指向带 Newton 与 AOE 功能的 CLI')
class SwitchControlRuntimeTests(unittest.TestCase):
    def setUp(self):
        requested = os.environ['TENSOREVAL_BIN']
        self.binary = Path(shutil.which(requested) or requested).resolve()
        self.assertTrue(self.binary.is_file(), f'CLI 不存在：{self.binary}')
        directory = tempfile.TemporaryDirectory(prefix='dss-switch-control-')
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def run_case(self, source):
        output = self.directory / 'results'
        completed = subprocess.run(
            [str(self.binary), '--df', str(source), '--result-dir', str(output), '--output-format', 'csv'],
            cwd=REPOSITORY, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)
        return output

    def read_table(self, output, name):
        with (output / (name + '.csv')).open(newline='') as stream:
            return list(csv.DictReader(stream))

    def test_checked_in_rss_exports_valid_final_voltage(self):
        output = self.run_case(SOURCE)
        voltage = self.read_table(output, 'qsts_voltage')
        self.assertEqual({row['bus'] for row in voltage}, {'sourcebus', 'loadbus', 'swbus'})
        self.assertEqual(len(voltage), 3)
        for row in voltage:
            self.assertEqual(float(row['time']), 120.0)
            self.assertTrue(math.isfinite(float(row['v_mag'])) and float(row['v_mag']) > 0)
        load = next(row for row in voltage if row['bus'] == 'loadbus')
        self.assertLess(float(load['v_mag']), 228.5)
        actions = [row for row in self.read_table(output, 'strategy_step') if row['row_kind'] == 'action']
        self.assertEqual(len(actions), 1)
        self.assertEqual(actions[0]['action_status'], 'success')
        self.assertEqual(float(actions[0]['planned_time_s']), 30.0)

    def test_delayed_line_command_opens_branch_and_resolves_physics(self):
        # 只扩大结果投影，模型、点表、策略清单和动作仍直接使用受控案例。
        source = SOURCE.read_text()
        replacements = [
            ('alias(exact, line_model),', 'alias(exact, line_model),\n    alias("all", result_steps),'),
            ('bus_phase,strategy_summary,strategy_step',
             'bus_phase,strategy_summary,strategy_step,strategy_audit,branch_flow,summary'),
            ('[qsts_voltage, strategy_summary, strategy_step]',
             '[qsts_voltage, strategy_summary, strategy_step, strategy_audit, branches, summary]'),
        ]
        for old, new in replacements:
            self.assertEqual(source.count(old), 1, '案例结果投影已改变，需同步测试适配')
            source = source.replace(old, new)
        instrumented = self.directory / 'all-steps.rss'
        instrumented.write_text(source)
        output = self.run_case(instrumented)
        voltage = self.read_table(output, 'qsts_voltage')
        load = {float(row['time']): float(row['v_mag']) for row in voltage if row['bus'] == 'loadbus'}
        self.assertEqual(set(load), {30.0, 60.0, 90.0, 120.0})
        self.assertGreater(load[30.0], 228.5)
        for time in (60.0, 90.0, 120.0):
            self.assertLess(load[time], 228.5)
            self.assertGreater(load[30.0] - load[time], 1.0)
        audit = self.read_table(output, 'strategy_audit')
        pending = [row for row in audit if row['state'] == 'pending']
        applied = [row for row in audit if row['state'] == 'applied']
        self.assertTrue(pending)
        self.assertEqual(len(applied), 1)
        command = applied[0]
        self.assertEqual(command['alias'], 'sw_states')
        self.assertEqual(float(command['due_time_s']), 60.0)
        self.assertEqual(float(command['applied_time_s']), 60.0)
        self.assertTrue(any(row['command_id'] == command['command_id'] for row in pending))
        switches = {float(row['time']): row for row in self.read_table(output, 'branches') if row['element'] == 'sw1'}
        self.assertEqual(set(switches), set(load))
        self.assertGreater(float(switches[30.0]['i_from_mag']), 1.0)
        for time in (60.0, 90.0, 120.0):
            self.assertAlmostEqual(float(switches[time]['i_from_mag']), 0.0, delta=1e-9)
        summary = {float(row['time']): row for row in self.read_table(output, 'summary')}
        self.assertEqual(set(summary), set(load))
        self.assertTrue(all(row['converged'] == 'true' for row in summary.values()))
        self.assertEqual(int(summary[60.0]['control_actions']), 1)
        self.assertGreaterEqual(int(summary[60.0]['solve_count']), 2)
        self.assertEqual(sum(int(row['control_actions']) for row in summary.values()), 1)


if __name__ == '__main__':
    unittest.main()
