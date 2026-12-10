"""从第三版冻结教学输入派生单因素保持门槛实验，不改正式案例。"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/case-v3'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--hold-seconds', default=180, type=int)
    args = parser.parse_args()
    if args.hold_seconds <= 0 or args.output.exists():
        parser.error('保持门槛必须为正整数，输出目录必须尚不存在。')
    identity = json.loads((SOURCE / 'results/v3/_inputs/identity.json').read_text())
    inputs = [(name.removeprefix('case/'), digest) for name,digest in identity.items() if name.startswith('case/')]
    for name,digest in inputs:
        if hashlib.sha256((SOURCE/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'冻结输入身份变化：{name}')
    args.output.mkdir(parents=True)
    for name,_ in inputs:
        target = args.output/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(SOURCE/name,target)
    target = args.output/'aoes/island.csv'
    original = target.read_bytes()
    before = b'candidate_restore>=300'
    after = f'candidate_restore>={args.hold_seconds}'.encode()
    if original.count(before) != 1:
        raise ValueError('保持门槛表达式必须唯一，拒绝模糊替换。')
    target.write_bytes(original.replace(before,after))
    record = {'hold_before_seconds':300,'hold_after_seconds':args.hold_seconds,
              'changed_file':'aoes/island.csv','before_expression':before.decode(),'after_expression':after.decode(),
              'before_sha256':hashlib.sha256(original).hexdigest(),'after_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
              'copied_input_count':len(inputs),'unchanged':'最短离网时长300秒、恢复裕度40kW、其他输入均不改。'}
    (args.output/'variant_change.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    print(args.output.resolve())


if __name__ == '__main__':
    main()
