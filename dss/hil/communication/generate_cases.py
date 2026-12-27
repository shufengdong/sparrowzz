#!/usr/bin/env python3
"""从已验收的标准保护输入派生独立通信案例，不改写原试验包v1。"""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODES = {
    'latency': ('fa_isolate', 0.0045, 0.0, 0.0, 0.01, []),
    'jitter': ('fa_isolate', 0.004, 0.002, 0.0, 0.01, [0.9, 0.9]),
    'late_delivery': ('fa_isolate', 0.05, 0.0, 0.0, 0.005, []),
    'drop_open': ('fa_isolate', 0.003, 0.0, 1.0, 0.01, [0.0, 0.5]),
    'drop_close': ('reclose_temporary', 0.003, 0.0, 0.5, 0.01, [0.9, 0.5, 0.1, 0.5]),
    'recovery': ('reclose_temporary', 0.0045, 0.0, 0.0, 0.01, []),
}

def generated():
    for system in ['ieee13','ieee34','ieee37','ieee123']:
        for mode, (base, latency, jitter, loss, timeout, draws) in MODES.items():
            name = f'{system}_{mode}'
            text = (ROOT.parent/'protection'/f'{system}_{base}.toml').read_text()
            text = text.replace(f'name = "{system}_{base}"', f'name = "{name}"')
            text = text.replace('kind = "trip_within"', 'kind = "trip_confirmed_v1"').replace('kind = "restore_within"', 'kind = "restore_confirmed_v1"')
            text = '# 通信证据v1；预期结果见通信矩阵说明，不属于原保护试验包v1。\n' + text
            text += f'\n[channel]\nlatency_s = {latency}\njitter_s = {jitter}\nloss_p = {loss}\ntimeout_s = {timeout}\ndraws = {draws}\n'
            yield ROOT/f'{name}.toml', text

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    expected=dict(generated())
    if args.check:
        if set(ROOT.glob('*.toml')) != set(expected): parser.error('通信配置文件集合漂移')
        for path,text in expected.items():
            if path.read_text()!=text: parser.error(f'通信配置已漂移：{path.name}')
    else:
        for path,text in expected.items():path.write_text(text)

if __name__=='__main__':main()
