"""原生运行前检查输入，保存实际二进制与输入副本；不执行控制计算。"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from prepare_native import CASE, ROOT, artifacts


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def validate():
    manifest=json.loads((CASE/'native/input_manifest.json').read_text())
    for name,value in manifest['input_hashes'].items():
        if digest(CASE/name)!=value: raise ValueError(f'冻结输入身份变化：{name}')
    if digest(ROOT/manifest['upstream_path'])!=manifest['upstream_sha256']:
        raise ValueError('原始 BMOPF 来源身份变化')
    scenario,network=artifacts()
    if json.loads((CASE/'native/network.json').read_text())!=network: raise ValueError('离线网络未准确投影原始场景')
    with (CASE/'native/load_shape.csv').open() as stream: rows=list(csv.DictReader(stream))
    if len(rows)!=120 or len(scenario['load_multipliers'])!=120: raise ValueError('最终保留工况必须为120步')
    for index,row in enumerate(rows):
        if row['name']!='case_load' or float(row['time_s'])!=index*scenario['step_s'] or any(float(row[key])!=scenario['load_multipliers'][index] for key in ['p_multiplier','q_multiplier']):
            raise ValueError('原始负荷曲线投影发生变化')
    if (CASE/'model.csv').read_bytes()!=(CASE/'experiment_archive/strategies/v3/model.csv').read_bytes() or (CASE/'points.csv').read_bytes()!=(CASE/'experiment_archive/strategies/v3/points.csv').read_bytes():
        raise ValueError('当前模型和点表不等于冻结V3')
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['check','start','finish'])
    parser.add_argument('--binary',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    manifest=validate()
    if args.action=='check': print('离线网络、场景、V3策略身份检查通过'); return
    binary=args.binary.resolve(strict=True); output=args.output.resolve()
    if args.action=='start':
        if output.exists(): raise ValueError('输出目录必须不存在，保护已有证据')
        output.mkdir(parents=True)
        names=list(manifest['input_hashes'])+['native/input_manifest.json','scripts/native_identity.py','scripts/verify_native.py','scripts/test_native.py','run_native.sh','experiment_archive/strategies/v3/model.csv','experiment_archive/strategies/v3/points.csv']
        for name in names:
            target=output/'input_snapshot'/name; target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(CASE/name,target)
        upstream=output/'input_snapshot/upstream/ieee13.json'; upstream.parent.mkdir(parents=True); shutil.copy2(ROOT/manifest['upstream_path'],upstream)
        runtime={'binary_path':str(binary),'binary_sha256':digest(binary),'input_manifest_sha256':digest(CASE/'native/input_manifest.json'),
                 'input_hashes':manifest['input_hashes'],'support_hashes':{name:digest(CASE/name) for name in names},'status':'started'}
    else:
        runtime=json.loads((output/'native_run_manifest.json').read_text())
        if runtime['binary_path']!=str(binary) or runtime['binary_sha256']!=digest(binary) or runtime['input_manifest_sha256']!=digest(CASE/'native/input_manifest.json'):
            raise ValueError('本次实际二进制或输入在运行中发生变化')
        runtime['status']='completed'
        runtime['output_hashes']={p.name:digest(p) for p in output.glob('native_*.csv')}
    (output/'native_run_manifest.json').write_text(json.dumps(runtime,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__': main()
