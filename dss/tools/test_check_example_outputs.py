"""普通案例只要求有效结果，不依赖外部电气参考。"""
from pathlib import Path
import tempfile
import unittest

import check_example_outputs as checker


class ExampleOutputTests(unittest.TestCase):
    def test_valid_results_accept_different_numerical_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            table = root / 'voltage.csv'
            for value in ('230.0', '219.7'):
                table.write_text('bus,voltage\ns,' + value + '\n')
                self.assertTrue(checker.check_outputs(root)['passed'])

    def test_missing_empty_or_nonfinite_results_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                checker.check_outputs(root)
            table = root / 'voltage.csv'
            for contents in ('', 'bus,voltage\n', 'bus,voltage\ns,NaN\n', 'bus,voltage\ns,inf\n', 'bus,voltage\ns,230,extra\n'):
                table.write_text(contents)
                with self.subTest(contents=contents), self.assertRaises(ValueError):
                    checker.check_outputs(root)

    def test_empty_optional_table_can_accompany_real_results(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'events.csv').write_text('time,event\n')
            (root / 'voltage.csv').write_text('bus,voltage\ns,230\n')
            self.assertEqual(checker.check_outputs(root)['rows'], 1)

    def test_not_applicable_windings_and_unspecified_limits_allow_nan(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            table = root / 'branch.csv'
            table.write_text('element,winding_1_phase,winding_1_v_re,q_min,q_max\nline,,NaN,NaN,NaN\n')
            self.assertTrue(checker.check_outputs(root)['passed'])
            table.write_text('element,winding_1_phase,winding_1_v_re\ntransformer,1,NaN\n')
            with self.assertRaises(ValueError):
                checker.check_outputs(root)

    def test_large_aoe_expression_is_a_valid_csv_field(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'audit.csv').write_text('expression,value\n' + 'x' * 200000 + ',1\n')
            self.assertEqual(checker.check_outputs(root)['rows'], 1)


if __name__ == '__main__':
    unittest.main()
