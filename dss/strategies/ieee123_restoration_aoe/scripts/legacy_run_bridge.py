"""历史桥接链归档；仅供旧回归复查，当前运行入口为 run.py / native/main.rss。"""
import argparse
import hashlib
import json
from pathlib import Path
from network import ROOT, scenario, simulate
from build import build
from verify import hashes, verify
from common import AoeClient

DEFAULT_BIN=ROOT.parents[3]/'target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge'

def run(binary,output):
    output=output.resolve(); binary=binary.resolve()
    if output.exists() and any(output.iterdir()): raise RuntimeError('结果目录非空，拒绝覆盖')
    frozen=json.loads((ROOT/'inputs/frozen.json').read_text())
    assert frozen['input_hashes']==hashes(), '场景未冻结或运行前输入已变化'
    output.mkdir(parents=True,exist_ok=True)
    provenance={'source_lock_sha256':hashlib.sha256((ROOT/'source-lock.json').read_bytes()).hexdigest(),
        'frozen_sha256':hashlib.sha256((ROOT/'inputs/frozen.json').read_bytes()).hexdigest(),
        'runner_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'scripts').glob('*.py'))}}
    run={'provenance':provenance,'scenario':scenario()['id'],'input_hashes':hashes(),'binary':str(binary),'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest()}
    with AoeClient(binary) as client:
        for mode in ['independent','coordinated']:
            model=build(mode)
            artifact=output/'aoes'; artifact.mkdir(exist_ok=True)
            for path in [model,model.with_suffix('.points.json'),model.with_suffix('.model.json')]:
                (artifact/path.name).write_bytes(path.read_bytes())
            result=client.solve(model,{})
            run[mode]={'request':{'model':str(model),'inputs':{}},'model_sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'model':json.loads(model.with_suffix('.model.json').read_text()),'aoe':result,'physics':simulate(scenario(),result['commands'])}
            (output/'run.json').write_text(json.dumps(run,ensure_ascii=False,indent=2)+'\n')
    verify(output)

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--aoe-bin',type=Path,default=DEFAULT_BIN); parser.add_argument('--output',type=Path,default=ROOT/'results'); args=parser.parse_args(); run(args.aoe_bin,args.output)
