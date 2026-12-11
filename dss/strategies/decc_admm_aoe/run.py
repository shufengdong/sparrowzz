#!/usr/bin/env python3
"""兼容入口：仅替换进程启动一次原生tensoreval，不执行业务或物理。"""
import argparse
import os
from pathlib import Path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tensoreval-bin',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    launcher = Path(__file__).resolve().with_name('run_native.sh')
    os.execv(str(launcher),[str(launcher),str(args.tensoreval_bin.resolve()),str(args.output.resolve())])
