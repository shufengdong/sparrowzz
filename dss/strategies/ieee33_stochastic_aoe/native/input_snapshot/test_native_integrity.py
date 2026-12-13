"""使用真实原生结果验证命令、原始场景与物理端口不可被同步改写。"""
import argparse
import contextlib
import csv
import io
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from verify_native import check

BASELINE=None
SPLIT='development'


def edit_csv(path, update):
    with path.open(newline='') as stream:
        reader=csv.DictReader(stream); fields=reader.fieldnames; rows=list(reader)
    update(rows)
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader(); writer.writerows(rows)


class NativeIntegrityChecks(unittest.TestCase):
    def test_original_formal_result_passes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(check(BASELINE,SPLIT)['formal'])

    def test_missing_formal_identity_rejected(self):
        with tempfile.TemporaryDirectory(prefix='ieee33_native_identity_') as temporary:
            output=Path(temporary)
            for source in BASELINE.glob('native_*.csv'):
                (output/source.name).symlink_to(source.resolve())
            with contextlib.redirect_stdout(io.StringIO()),self.assertRaisesRegex(ValueError,'缺少正式运行身份'):
                check(output,SPLIT)

    def test_removed_shared_builder_identity_rejected_even_when_manifests_match(self):
        with tempfile.TemporaryDirectory(prefix='ieee33_shared_identity_') as temporary:
            output=Path(temporary)
            run=json.loads((BASELINE/'native_run_manifest.json').read_text())
            offline=json.loads((BASELINE/'native_input_manifest.json').read_text())
            for document in [run,offline]:
                document['input_hashes'].pop('shared_sources/aoe_build.py')
            frozen=output/'native_input_manifest.json'
            frozen.write_text(json.dumps(offline)+'\n')
            run['input_manifest_sha256']=hashlib.sha256(frozen.read_bytes()).hexdigest()
            (output/'native_run_manifest.json').write_text(json.dumps(run)+'\n')
            with self.assertRaisesRegex(ValueError,'缺少共享离线生成与验收支持源身份'):
                check(output,SPLIT)

    def test_synchronized_snapshot_and_ports_cannot_change_aoe_command(self):
        # 小于跨引擎物理误差门槛的设点改写，也必须被直接命令依赖检查拒绝。
        with tempfile.TemporaryDirectory(prefix='ieee33_native_integrity_') as temporary:
            output=Path(temporary)
            changed={'native_snapshots.csv','native_physical_port_audit.csv','native_physical_generator_state.csv'}
            for source in BASELINE.glob('native_*.csv'):
                target=output/source.name
                if source.name in changed: shutil.copyfile(source,target)
                else: target.symlink_to(source.resolve())
            for name in ['native_run_manifest.json','native_input_manifest.json']:
                shutil.copyfile(BASELINE/name,output/name)
            (output/'input_snapshot').symlink_to(BASELINE/'input_snapshot',target_is_directory=True)
            request='actual_0_0'; delta=1e-6
            def snapshots(rows):
                row=next(item for item in rows if item['request_id']==request)
                row['cmd_g0']=str(float(row['cmd_g0'])+delta)
            edit_csv(output/'native_snapshots.csv',snapshots)
            def ports(rows):
                for row in rows:
                    if row['request_id']==request and row['source']=='cmd_g0':
                        values=json.loads(row['applied_json'])
                        row['applied_json']=json.dumps([value+delta*1e6/12 for value in values])
            edit_csv(output/'native_physical_port_audit.csv',ports)
            def generation(rows):
                for row in rows:
                    if row['request_id']==request and row['generator'].lower() in ['g2','g7','g19','g26']:
                        row['p']=str(float(row['p'])+delta*1e6/12)
                        row['q']=str(float(row['q'])+delta*1e6/12)
            edit_csv(output/'native_physical_generator_state.csv',generation)
            with contextlib.redirect_stdout(io.StringIO()),self.assertRaisesRegex(ValueError,'物理快照未直接消费真实 AOE 命令'):
                check(output,SPLIT)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('baseline',type=Path)
    parser.add_argument('--split',choices=['development','validation'],default='development')
    args=parser.parse_args(); BASELINE=args.baseline.resolve(); SPLIT=args.split
    unittest.main(argv=['test_native_integrity.py'])
