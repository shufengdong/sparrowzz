"""独立验收原生 AOE/PSA 产物，再以 OpenDSS 作离线物理对标。"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from network import ROOT, canonical, command_components, inventory, scenario, simulate, topology_commands
from verify import hashes, verify
from run import validate_execution_identity

MODES = ['independent', 'coordinated']


def read_rows(output, mode, name):
    path = output / f'native_{mode}_{name}.csv'
    assert path.is_file(), '缺少原生证据：' + str(path)
    with path.open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert all(row['request_id'] == mode for row in rows), '快照身份错配'
    return rows


def number(value):
    result = float(value)
    assert math.isfinite(result), '物理结果存在非有限数值'
    return result


def truth(value):
    assert str(value).lower() in ['true', 'false', '1', '0'], '无效布尔值'
    return str(value).lower() in ['true', '1']


def close_json(actual, expected):
    if isinstance(actual, list):
        return bool(actual) and all(close_json(item, expected) for item in actual)
    return isinstance(actual, (int, float)) and abs(actual - expected) < 1e-6


def native_physics(output, mode, commands, mapping):
    s = scenario()
    groups, all_edges = inventory(s)
    expected = topology_commands(s, mode)
    assert all(commands.get(key) == value for key, value in expected.items()), '拓扑/参考命令身份不同'
    edges = [edge for edge in all_edges if commands['cmd_line_enabled_' + edge['id']] > .5]
    components = command_components(s, edges, commands)
    live = set().union(*(set(component['buses']) for component in components))
    restored = [bus for bus in groups if commands['cmd_u' + bus] > .5]
    summary = read_rows(output, mode, 'summary')
    assert len(summary) == 1
    summary = summary[0]
    assert len(summary['network_sha256']) == 64, '缺少实际原生基准表身份'
    voltages = []
    for row in read_rows(output, mode, 'bus_phase'):
        bus = row['bus'].lower()
        if canonical(bus) in live and row['phase'] in ['1', '2', '3']:
            base = mapping['voltage_bases_v'][bus]
            assert base > 0, '母线缺少冻结额定电压'
            voltages.append({'bus': bus, 'phase': int(row['phase']), 'pu': number(row['v_mag']) / base})
    currents = {}
    line_names = set(mapping['line_names'])
    branch_rows = read_rows(output, mode, 'branch_flow')
    for row in branch_rows:
        name = row['element'].lower()
        if name in line_names:
            current = max(number(row['i_from_mag']), number(row['i_to_mag']))
            currents[name] = max(currents.get(name, 0), current)
    assert set(currents) == {edge['id'] for edge in edges}, '实际带电线路量测不完整或存在多余线路'
    source_rows = read_rows(output, mode, 'source_flow')
    generator_rows = read_rows(output, mode, 'generator_state')
    reference_ids = {gen['id'] for gen in s['generators'] if commands['cmd_reference_' + gen['id']] > .5}
    assert {(row['source'].lower(), int(row['terminal']), row['phase']) for row in source_rows} == {(name, 1, str(phase)) for name in reference_ids for phase in [1, 2, 3]}, '实际参考源相端口身份不符'
    assert {(row['generator'].lower(), row['phase']) for row in generator_rows} == {(gen['id'], str(phase)) for gen in s['generators'] if gen['id'] not in reference_ids for phase in gen['phases']}, '实际PQ资源相端口身份不符'
    generators = []
    for gen in s['generators']:
        name = gen['id']
        reference = commands['cmd_reference_' + name] > .5
        rows = [row for row in (source_rows if reference else generator_rows)
                if row['source' if reference else 'generator'].lower() == name
                and (not reference or int(row['terminal']) == 1)]
        assert rows, '缺少资源真实功率：' + name
        sign = -1 if reference else 1
        generators.append({'id': name, 'kw': sign * sum(number(row['p']) for row in rows) / 1000,
                           'kvar': sign * sum(number(row['q']) for row in rows) / 1000, 'reference': reference})
    utility = [row for row in source_rows if row['source'].lower() == 'source' and int(row['terminal']) == 1]
    loads = []
    load_rows = read_rows(output, mode, 'load_state')
    assert {row['load'].lower() for row in load_rows} == {name for bus in restored for name in groups[bus]['loads']}, '实际负荷启停集合不符'
    for bus in restored:
        rows = [row for row in load_rows if row['load'].lower() in groups[bus]['loads']]
        assert all(not truth(row['deenergized']) for row in rows), '恢复负荷未带电'
        loads.append({'bus': bus, 'kw': sum(number(row['served_p']) for row in rows) / 1000,
                      'kvar': sum(number(row['served_q']) for row in rows) / 1000, 'weight': groups[bus]['weight']})
    # 独立核对每一条绑定：实际设备端口必须与本次 AOE 命令的明确单位换算一致。
    with (ROOT / 'native' / f'{mode}_bindings.csv').open(newline='') as stream:
        bindings = list(csv.DictReader(stream))
    ports = read_rows(output, mode, 'port_audit')
    assert len(ports) == len(bindings), '端口回读不完整'
    lookup = {(row['table'], row['element'].lower(), row['column'], int(row['index'])): row for row in ports}
    assert len(lookup) == len(ports), '端口回读重复'
    snapshots = dict(commands)
    for gen in s['generators']:
        name = gen['id']
        snapshots['native_generator_enabled_' + name] = commands['cmd_resource_enabled_' + name] * (1 - commands['cmd_reference_' + name])
        snapshots['native_source_enabled_' + name] = commands['cmd_resource_enabled_' + name] * commands['cmd_reference_' + name]
    for binding in bindings:
        key = binding['table'], binding['element'].lower(), binding['column'], int(binding['index'])
        port = lookup[key]
        assert port['source'] == binding['source'], '端口来源被替换'
        wanted = snapshots[binding['source']] * float(binding['scale']) + float(binding['offset'])
        assert close_json(json.loads(port['applied_json']), wanted), '端口回读与真实命令不同：' + str(key)
        assert close_json(json.loads(port['requested_json']), wanted), '端口请求与真实命令不同：' + str(key)
    applied = {key: value for key, value in commands.items() if key in expected or key.startswith('cmd_u')}
    for gen in s['generators']:
        if commands['cmd_reference_' + gen['id']] < .5:
            for prefix in ['cmd_p', 'cmd_q']:
                applied[prefix + gen['id']] = commands[prefix + gen['id']]
    return {'applied_commands': applied, 'utility_kw': -sum(number(row['p']) for row in utility) / 1000,
            'utility_kvar': -sum(number(row['q']) for row in utility) / 1000,
            'converged': truth(summary['converged']), 'iterations': summary.get('last_iterations'),
            'restored': restored, 'weighted_value': sum(groups[bus]['weight'] for bus in restored),
            'restored_kw': sum(groups[bus]['kw'] for bus in restored), 'generators': generators, 'loads': loads,
            'voltages': voltages, 'currents': [{'line': name, 'max_a': value} for name, value in sorted(currents.items())],
            'loss_kw': number(summary['p_loss']) / 1000, 'loss_kvar': number(summary['q_loss']) / 1000,
            'edges': edges, 'components': components, 'network_sha256': summary['network_sha256']}


def verify_native(output, allow_probe=False):
    output = Path(output).resolve()
    execution_identity = None if allow_probe else validate_execution_identity(output)
    s = scenario()
    mapping = json.loads((ROOT / 'native/inventory.json').read_text())
    assert mapping['input_hashes'] == hashes(), '冻结输入已变化'
    manifest = json.loads((ROOT / 'native/manifest.json').read_text())
    assert all(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest for path, digest in manifest.items()), '原生静态产物已变化，请离线重新生成'
    run = {'scenario': s['id'], 'input_hashes': hashes(), 'runtime': 'tensoreval-native',
           'formal': not allow_probe, 'execution_identity': execution_identity,
           'provenance': {'native_manifest': manifest, 'source_lock_sha256': hashlib.sha256((ROOT / 'source-lock.json').read_bytes()).hexdigest(),
                          'frozen_sha256': hashlib.sha256((ROOT / 'inputs/frozen.json').read_bytes()).hexdigest(),
                          'runner_hashes': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                            for path in sorted((ROOT / 'scripts').glob('*.py'))}}}
    artifacts = output / 'aoes'
    artifacts.mkdir(exist_ok=True)
    for mode in MODES:
        audits = read_rows(output, mode, 'audit')
        assert len(audits) == 1
        result = json.loads(audits[0]['response_json'])
        commands = result['commands']
        published = read_rows(output, mode, 'commands')
        assert len(published) == 1
        assert set(published[0]) == {'request_id'} | set(commands), '命令表发布合同不完整'
        assert all(abs(number(published[0][key]) - value) < 1e-7 for key, value in commands.items()), '命令表与执行审计不一致'
        solvers = read_rows(output, mode, 'solvers')
        assert solvers and all(row['status'] == 'optimal' for row in solvers), '缺少真实最优 MILP 证据'
        model = ROOT / 'aoes' / f'{mode}.csv'
        assert audits[0]['model_sha256'] == hashlib.sha256(model.read_bytes()).hexdigest(), '实际 AOE 模型字节身份不同'
        assert audits[0]['points_sha256'] == hashlib.sha256(model.with_suffix('.points.json').read_bytes()).hexdigest(), '实际发布点表身份不同'
        for path in [model, model.with_suffix('.points.json'), model.with_suffix('.model.json')]:
            target = artifacts / path.name
            if target.exists():
                assert target.read_bytes() == path.read_bytes(), '拒绝覆盖不同身份的已有 AOE 产物'
            else:
                target.write_bytes(path.read_bytes())
        run[mode] = {'request': {'model': str(model), 'inputs': {}}, 'model_sha256': hashlib.sha256(model.read_bytes()).hexdigest(),
                     'model': json.loads(model.with_suffix('.model.json').read_text()), 'aoe': result,
                     'physics': native_physics(output, mode, commands, mapping)}
    (output / 'run.json').write_text(json.dumps(run, ensure_ascii=False, indent=2) + '\n')
    # 原验收复核原 MILP 数学与独立 OpenDSS，原生安全门槛在下方另外逐项执行。
    oracle_summary = verify(output)
    oracle = json.loads((output / 'recomputed_physics.json').read_text())
    checks = []
    def check(label, condition):
        checks.append({'check': label, 'passed': bool(condition)})
    comparisons = {}
    for mode in MODES:
        physics = run[mode]['physics']
        check(mode + ' 原生交流收敛', physics['converged'])
        check(mode + ' 上级电网无供电', abs(physics['utility_kw']) < 1e-6 and abs(physics['utility_kvar']) < 1e-6)
        check(mode + ' 原生电压', bool(physics['voltages']) and all(s['voltage_min_pu'] <= row['pu'] <= s['voltage_max_pu'] for row in physics['voltages']))
        check(mode + ' 原生线路电流', bool(physics['currents']) and all(row['max_a'] <= s['line_limit_a'] for row in physics['currents']))
        for actual in physics['generators']:
            spec = next(gen for gen in s['generators'] if gen['id'] == actual['id'])
            p, q, pm = actual['kw'], actual['kvar'], spec['pmax_kw']
            check(mode + ' ' + actual['id'] + ' 原生P容量', -1e-4 <= p <= pm + 1e-4)
            check(mode + ' ' + actual['id'] + ' 原生Q容量', abs(q) <= s['qmax_fraction'] * pm + 1e-4)
            check(mode + ' ' + actual['id'] + ' 原生S容量', math.hypot(p, q) <= s['kva_fraction'] * pm + 1e-4)
            if spec['kind'] == 'pv':
                check(mode + ' ' + actual['id'] + ' 恒定PV', abs(p - pm) < 1e-3)
            if spec['kind'] == 'storage':
                check(mode + ' 储能能量', p * s['duration_h'] <= spec['energy_kwh'] + 1e-4)
        for key, loss in [('kw', 'loss_kw'), ('kvar', 'loss_kvar')]:
            check(mode + ' 原生功率平衡 ' + key, abs(sum(gen[key] for gen in physics['generators']) - sum(load[key] for load in physics['loads']) - physics[loss]) < .001)
        check(mode + ' 原生负荷实际受电', all(abs(load['kw'] - mapping['groups'][load['bus']]['kw']) < .01 for load in physics['loads']))
        live = set().union(*(set(component['buses']) for component in physics['components']))
        check(mode + ' 原生恢复可达', all(bus in live for bus in physics['restored']))
        check(mode + ' 原生故障隔离', not any(frozenset([edge['a'], edge['b']]) in {frozenset(fault) for fault in s['faults']} for edge in physics['edges']))
        reference = oracle[mode]
        va = {(row['bus'].lower(), row['phase']): row['pu'] for row in physics['voltages']}
        vb = {(row['bus'].lower(), row['phase']): row['pu'] for row in reference['voltages']}
        check(mode + ' 跨引擎带电相身份', set(va) == set(vb))
        voltage_error = max((abs(va[key] - vb[key]) for key in set(va) & set(vb)), default=float('inf'))
        ca = {row['line']: row['max_a'] for row in physics['currents']}
        cb = {row['line']: row['max_a'] for row in reference['currents']}
        current_error = max((abs(ca[key] - cb[key]) for key in set(ca) & set(cb)), default=float('inf'))
        ga = {row['id']: row for row in physics['generators']}
        gb = {row['id']: row for row in reference['generators']}
        resource_error = max(abs(ga[name][key] - gb[name][key]) for name in ga for key in ['kw', 'kvar'])
        loss_error = max(abs(physics[key] - reference[key]) for key in ['loss_kw', 'loss_kvar'])
        comparisons[mode] = {'max_voltage_error_pu': voltage_error, 'max_line_current_error_a': current_error,
                             'max_resource_power_error_kw_kvar': resource_error, 'max_loss_error_kw_kvar': loss_error}
        # 跨引擎容差与原安全门槛独立；采用完整相域模型的明确绝对误差预算。
        check(mode + ' OpenDSS电压对标', voltage_error < 1e-4)
        check(mode + ' OpenDSS电流对标', set(ca) == set(cb) and current_error < .05)
        check(mode + ' OpenDSS资源功率对标', resource_error < .02)
        check(mode + ' OpenDSS损耗对标', loss_error < .02)
    check('原生协同价值严格增加', run['coordinated']['physics']['weighted_value'] > run['independent']['physics']['weighted_value'])
    check('原生协同一级负荷严格增加', sum(row['weight'] == 100 for row in run['coordinated']['physics']['loads']) > sum(row['weight'] == 100 for row in run['independent']['physics']['loads']))
    result = {'passed': oracle_summary['passed'] and all(row['passed'] for row in checks), 'formal': not allow_probe, 'checks': checks,
              'cross_engine_errors': comparisons, 'native_metrics': {mode: {key: run[mode]['physics'][key] for key in ['weighted_value', 'restored_kw', 'loss_kw', 'loss_kvar']} for mode in MODES}}
    (output / 'verification_native.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    for row in checks:
        if not row['passed']:
            print('失败：' + row['check'])
    print(json.dumps(comparisons, ensure_ascii=False, indent=2))
    assert result['passed'], '原生运行独立验收未通过'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--allow-probe', action='store_true', help='仅诊断裸 CLI 数据，不标记为正式验证')
    args = parser.parse_args()
    verify_native(args.output, args.allow_probe)
