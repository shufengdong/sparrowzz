"""批量运行调用真实子进程，普通案例不要求独立参考环境。"""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_all


class RuntimeAcceptanceTests(unittest.TestCase):
    def test_launcher_output_succeeds_without_research_verifier(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            here = root / 'strategies/paper_reproductions'
            here.mkdir(parents=True)
            case = here.parent / 'case'
            case.mkdir()
            # 测试入口交付真实 CSV；不提供 OpenDSS 验收器或参考文件。
            (case / 'run.py').write_text('import argparse\nfrom pathlib import Path\n'
                                        'p=argparse.ArgumentParser()\np.add_argument("--tensoreval-bin")\np.add_argument("--output")\n'
                                        'a=p.parse_args()\nr=Path(a.output)\nr.mkdir()\n'
                                        '(r/"result.csv").write_text("value\\n123.4\\n")\n')
            binary = root / 'tensoreval'
            binary.write_bytes(b'candidate identity')
            output = root / 'output'
            with patch.object(run_all, 'HERE', here), patch.object(run_all, 'PROJECT', root), \
                 patch.object(run_all, 'CASES', [('case', 'run.py', '')]):
                run_all.run(binary, output)
            report = json.loads((output / 'summary.json').read_text())
            self.assertTrue(report['passed'])
            self.assertEqual(report['cases']['case']['acceptance'], 'runtime')


if __name__ == '__main__':
    unittest.main()
