"""冻结运行身份后只启动一次原生 CLI；历史宿主见 legacy_run_bridge.py。"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
from build_native import freeze_native_inputs

ROOT=Path(__file__).resolve().parent
REPOSITORY=ROOT.parents[3]


def sha256(path):
    """流式记录实际启动文件的字节身份。"""
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            digest.update(chunk)
    return digest.hexdigest()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tensoreval-bin',type=Path,default=REPOSITORY/'target/psa-full-regression-cache-20261204/release/tensoreval')
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--split',choices=['development','validation'],default='validation')
    args=parser.parse_args()
    binary=args.tensoreval_bin.resolve()
    output=args.output.resolve()
    if not binary.is_file(): raise SystemExit(f'原生二进制不存在：{binary}')
    if output.exists() and any(output.iterdir()): raise SystemExit('输出目录非空，拒绝覆盖。')
    entry=ROOT/'native'/('main.rss' if args.split=='validation' else 'development.rss')
    # 此处只复制已有源与输入、记录元数据；所有训练、回放、物理和结算仍由 CLI 执行。
    manifest=freeze_native_inputs()
    output.mkdir(parents=True,exist_ok=True)
    shutil.copytree(ROOT/'native/input_snapshot',output/'input_snapshot')
    shutil.copyfile(ROOT/'native/input_manifest.json',output/'native_input_manifest.json')
    manifest.update(binary_path=str(binary),binary_sha256=sha256(binary),entry=str(entry.relative_to(ROOT)),
                    entry_sha256=sha256(entry),split=args.split,provisional=False,
                    input_manifest_sha256=sha256(ROOT/'native/input_manifest.json'),
                    created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    (output/'native_run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    os.chdir(REPOSITORY)
    os.execv(binary,[str(binary),'--df',str(entry),'--result-dir',str(output)])
