"""真实 AOE 与交流执行之间的命令合同回归；缺失或篡改拓扑不得验收通过。"""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path

from legacy_run_bridge import DEFAULT_BIN, run
from verify import verify
from network import scenario, simulate


class PublishedCommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = tempfile.TemporaryDirectory(prefix='restoration-command-test-')
        cls.root = Path(cls.directory.name)
        with contextlib.redirect_stdout(io.StringIO()):
            run(DEFAULT_BIN, cls.root)
        cls.valid = json.loads((cls.root / 'run.json').read_text())

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def assert_rejected(self, mutate):
        record = copy.deepcopy(self.valid)
        mutate(record['independent']['aoe']['commands'])
        (self.root / 'run.json').write_text(json.dumps(record))
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises((AssertionError, ValueError)):
                    verify(self.root)
        finally:
            (self.root / 'run.json').write_text(json.dumps(self.valid))

    def test_missing_topology_commands_are_rejected(self):
        def remove(commands):
            for name in list(commands):
                if name.startswith(('cmd_line_', 'cmd_transformer_', 'cmd_reference_', 'cmd_resource_')) or name == 'cmd_utility_enabled':
                    del commands[name]
        self.assert_rejected(remove)

    def test_faulted_line_command_is_rejected(self):
        self.assert_rejected(lambda commands: commands.update(cmd_line_enabled_sw1=1))

    def test_wrong_reference_source_is_rejected(self):
        self.assert_rejected(lambda commands: commands.update(cmd_reference_dg2=1))

    def test_load_and_resource_command_tampering_is_rejected(self):
        for name in ['cmd_u49', 'cmd_pdg2', 'cmd_qdg2']:
            with self.subTest(command=name):
                self.assert_rejected(lambda commands: commands.update({name: commands[name] + 1}))

    def test_physics_uses_published_resource_setpoint(self):
        commands = copy.deepcopy(self.valid['independent']['aoe']['commands'])
        commands['cmd_qdg2'] += 1
        physics = simulate(scenario(), commands)
        actual = next(g for g in physics['generators'] if g['id'] == 'dg2')
        self.assertAlmostEqual(actual['kvar'], commands['cmd_qdg2'], places=3)
        self.assertNotAlmostEqual(actual['kvar'], self.valid['independent']['aoe']['values']['qdg2'], places=3)

    def test_physics_rejects_raw_solver_values(self):
        with self.assertRaisesRegex(ValueError, '缺少物理控制命令'):
            simulate(scenario(), self.valid['independent']['aoe']['values'])

    def test_missing_device_port_and_wrong_transformer_commands_are_rejected(self):
        for name in ['cmd_pdg2', 'cmd_reference_dg1', 'cmd_transformer_enabled_xfm1', 'cmd_utility_enabled']:
            with self.subTest(command=name):
                self.assert_rejected(lambda commands: commands.pop(name))
        self.assert_rejected(lambda commands: commands.update(cmd_transformer_enabled_xfm1=1))


if __name__ == '__main__':
    unittest.main()
