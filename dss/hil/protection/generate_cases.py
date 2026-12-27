#!/usr/bin/env python3
"""生成标准保护策略配置；--check核对已提交文件，不改电气网络。"""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SYSTEMS = [('ieee13', '671', '670671', '632670', 1000.0),
           ('ieee34', '848', 'L23', 'L22', 50.0),
           ('ieee37', '730', 'L6', 'L4', 400.0),
           ('ieee123', '60', 'L58', 'L55', 800.0)]
KINDS = ['healthy', 'fa_isolate', 'fa_short_fault', 'reclose_temporary', 'reclose_permanent', 'coordination']

def terminal(name, kind, owns, pickup, delay=0.01):
    text = f'\n[[terminals]]\nid = "{name}"\nkind = "virtual_{kind}"\nfeeder = "standard"\nowns = {json.dumps(owns)}\nmeasurement_cycles = 0.5\n'
    if kind == 'fa':
        return text + f'[terminals.fa]\npickup_a = {pickup}\nconfirm_s = 0.02\n'
    if kind == 'recloser':
        text += 'reclose_delay_s = 0.04\n'
    return text + f'[terminals.overcurrent]\npickup_a = {pickup}\ntime_dial = 1.0\n[[terminals.overcurrent.stages]]\nmultiple = 1.5\ndelay_s = {delay}\n'

products = {}
for system, bus, target, parent, pickup in SYSTEMS:
    for case in KINDS:
        name = f'{system}_{case}'
        text = f'# 标准{system}策略验证；只脚本投切故障，开关动作来自虚拟终端。\nname = "{name}"\ndt_io_s = 0.0001\ndt_solve_s = 0.001\nduration_s = 0.16\ntables = ["BusVoltage", "BranchCurrent", "SwitchState", "Event"]\n\n[[feeders]]\nid = "standard"\ndss = "../models/{system}_dynamic.dss"\n'
        if case != 'healthy':
            text += f'\n[[scripted_events]]\nat_s = 0.02\nkind = "FaultOn"\ntarget = "strategy_fault"\nbus = "{bus}"\nphases = ["1", "2", "3"]\nfault_kind = "ThreePhaseGrounded"\nfault_impedance = [0.1, 0.0]\n'
            clear = 0.025 if case == 'fa_short_fault' else 0.06 if case == 'reclose_temporary' else None
            if clear is not None:
                text += f'\n[[scripted_events]]\nat_s = {clear}\nkind = "FaultOff"\ntarget = "strategy_fault"\n'
        if case.startswith('reclose_'):
            text += terminal('DOWN', 'recloser', [target], pickup)
        elif case == 'coordination':
            text += terminal('DOWN', 'overcurrent', [target], pickup)
            text += terminal('UP', 'overcurrent', [parent], pickup, 0.08)
        else:
            text += terminal('DOWN', 'fa', [parent, target], pickup)
        assertion = 'no_trip' if case in ('healthy', 'fa_short_fault') else 'trip_within'
        text += f'\n[[assertions]]\nid = "target_action"\nkind = "{assertion}"\ntarget = "{target}"\n'
        if assertion == 'trip_within': text += 'within_s = 0.08\n'
        text += f'\n[[assertions]]\nid = "parent_stays_closed"\nkind = "no_trip"\ntarget = "{parent}"\n'
        if case == 'reclose_temporary':
            text += f'\n[[assertions]]\nid = "target_restored"\nkind = "restore_within"\ntarget = "{target}"\nwithin_s = 0.08\n'
        products[name+'.toml'] = text

if sys.argv[1:] not in ([], ['--check']): raise SystemExit('参数只允许--check')
check = sys.argv[1:] == ['--check']
assert {p.name for p in HERE.glob('*.toml')} <= set(products), '存在未登记的策略配置'
for name, text in products.items():
    path = HERE / name
    if check:
        if not path.is_file() or path.read_bytes() != text.encode(): raise SystemExit(f'策略配置不一致：{path}')
    else: path.write_text(text)
print(f'标准保护策略配置核对完成：{len(products)}个案例')
