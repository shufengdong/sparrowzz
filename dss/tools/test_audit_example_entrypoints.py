"""入口目录工具的缺件、递归引用与身份拒绝合同；不构建或运行仿真。"""
import importlib.util
from pathlib import Path
import tempfile
import json
import hashlib
from unittest.mock import patch
import unittest
MODULE = Path(__file__).resolve().with_name('audit_example_entrypoints.py')
spec = importlib.util.spec_from_file_location('audit_example_entrypoints', MODULE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
class AuditContract(unittest.TestCase):
    def test_only_bundle_inventory_requires_opendss_parity(self):
        self.assertEqual(audit.official_inventory()['acceptance'], 'opendss_fixed_reference')
        for entry in audit.root_entries() + audit.strategy_entries() + audit.teaching_entries()['entries']:
            self.assertEqual(entry['acceptance'], 'runtime')
        for entry in audit.helics_entries():
            self.assertEqual(entry['acceptance'], 'runtime_protocol')
    def test_rss_dependency_rejects_missing_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); source=root/'case.rss'
            source.write_text('voltage = import_dss("model.dss");\n')
            self.assertTrue(audit.audit_rss(source, root)['errors'])
            (root/'model.dss').write_text('New Circuit.example\n')
            self.assertEqual(audit.audit_rss(source, root)['errors'], [])
    def test_include_dependency_recurses_and_stops_cycle(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'case.rss').write_text('#include library.txt\n')
            (root/'library.txt').write_text('#include case.rss\n#include missing.txt\n')
            result=audit.audit_rss(root/'case.rss', root)
            self.assertTrue(any('missing.txt' in x for x in result['errors']))
    def test_teaching_identity_rejects_modified_rss(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); case=root/'examples/microgrid_snapshots';case.mkdir(parents=True)
            source=case/'case.rss';source.write_text('before')
            identity={'files': [], 'rss':[{'path':'case.rss','sha256':hashlib.sha256(source.read_bytes()).hexdigest()}]}
            (case/'source_identity.json').write_text(json.dumps(identity))
            source.write_text('after')
            with patch.object(audit,'DSS',root):
                self.assertTrue(audit.teaching_entries()['errors'])
    def test_official_inventory_never_reads_bundle_manifests(self):
        original=Path.read_text
        def guarded(path,*args,**kwargs):
            if '.rssbundle' in path.parts or any(part.endswith('.rssbundle') for part in path.parts):
                self.fail('不得重复读取bundle：'+str(path))
            return original(path,*args,**kwargs)
        with patch.object(Path,'read_text',guarded):
            data=audit.official_inventory()
        self.assertGreater(data['counts']['converted'], 0)
if __name__=='__main__': unittest.main()
