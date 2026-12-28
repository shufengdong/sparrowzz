"""入口目录工具的缺件、递归引用与身份拒绝合同；不构建或运行仿真。"""
import importlib.util
from pathlib import Path
import tempfile
import json
import hashlib
from contextlib import redirect_stdout
import io
from unittest.mock import patch
import unittest
MODULE = Path(__file__).resolve().with_name('audit_example_entrypoints.py')
spec = importlib.util.spec_from_file_location('audit_example_entrypoints', MODULE)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
class AuditContract(unittest.TestCase):
    def test_execution_report_registration_accepts_missing_optional_regression_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = {'basic_rss': {'passed': True, 'count': 0, 'records': []}}
            incoming = root / 'report.json'
            incoming.write_text(json.dumps(report))
            catalog = root / 'catalog.json'
            document = root / 'catalog.md'
            with patch.object(audit, 'CATALOG', catalog), patch.object(audit, 'DOCUMENT', document), \
                    patch('sys.argv', ['audit', '--write', '--execution-report', str(incoming)]), redirect_stdout(io.StringIO()):
                self.assertEqual(audit.main(), 0)
            self.assertEqual(json.loads(catalog.read_text())['execution_evidence'], report)
            self.assertTrue(document.is_file())
    def test_basic_inventory_checks_models_and_recursive_txt_dependencies(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            basic = root / 'basic'
            (basic / 'feeder').mkdir(parents=True)
            model = basic / 'feeder/main.dss'
            model.write_text('New Circuit.example\n')
            library = basic / 'bundle.txt'
            library.write_text(f'voltage = import_dss("{model}");\n')
            source = basic / 'case.rss'
            source.write_text(f'#include {library}\n')
            (root / 'unrelated.rss').write_text('voltage = import_dss("missing.dss");\n')
            with patch.object(audit, 'DSS', root):
                entries = audit.basic_entries()
                self.assertEqual([entry['path'] for entry in entries], [str(source)])
                self.assertEqual(entries[0]['errors'], [])
                self.assertEqual({item['path'] for item in entries[0]['dependencies']}, {str(model), str(library)})
                library.unlink()
                self.assertTrue(any(str(library) in error for error in audit.basic_entries()[0]['errors']))
    def test_only_bundle_inventory_requires_opendss_parity(self):
        self.assertEqual(audit.official_inventory()['acceptance'], 'opendss_fixed_reference')
        for entry in audit.basic_entries() + audit.strategy_entries():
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
    def test_retired_teaching_entries_only_keep_historical_evidence(self):
        data = audit.make_catalog({})
        self.assertNotIn('teaching_snapshots', data)
        history = data['notes']['historical_teaching_evidence']
        identity = json.loads((audit.REPOSITORY / history['source_identity']).read_text())
        execution = json.loads((audit.REPOSITORY / history['execution']).read_text())
        self.assertEqual(len(identity['files']), 11)
        self.assertEqual(len(identity['rss']), 8)
        self.assertEqual(len(execution['records']), 8)
    def test_registered_active_execution_rejects_missing_or_modified_source(self):
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'case.rss';source.write_text('before')
            report={'records':[{'path':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}]}
            source.write_text('after')
            self.assertTrue(any('实际运行身份不符' in error for error in audit.make_catalog({'active':report})['errors']))
            source.unlink()
            self.assertTrue(any('实际运行身份不符' in error for error in audit.make_catalog({'active':report})['errors']))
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
