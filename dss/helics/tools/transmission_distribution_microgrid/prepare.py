"""导出原始静态PYPOWER case118，不依赖官方全天曲线。"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from pypower.case118 import case118

def neutral(value):
    if isinstance(value, list):
        return [neutral(v) for v in value]
    if isinstance(value, float):
        if math.isnan(value):
            raise ValueError('模型包含NaN')
        if math.isinf(value):
            return 'Infinity' if value > 0 else '-Infinity'
    return value

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
case = case118()
data = dict(base_mva=float(case['baseMVA']), bus=neutral(case['bus'].tolist()),
            gen=neutral(case['gen'].tolist()), branch=neutral(case['branch'].tolist()),
            gencost=neutral(case['gencost'].tolist()),
            gen_ids=[f'gen:{i}' for i in range(len(case['gen']))],
            branch_ids=[f'branch:{i}' for i in range(len(case['branch']))])
data['source_sha256'] = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
with args.out.open('x') as stream:
    json.dump(data, stream, allow_nan=False, indent=2)
    stream.write('\n')
print(args.out)
