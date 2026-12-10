#!/usr/bin/env python3
"""独立验收：只读取原始输入、解和交流核查量，重新计算约束与目标。"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def local_cost(cfg, bus, rows):
    dg = cfg['devices'][str(bus)]['dg']
    return sum(dg['a'] * r['g'] ** 2 + dg['b'] * r['g'] + cfg['battery']['degradation'] * (r['c'] + r['d']) + r['shed'] for r in rows)


def check_dispatch(cfg, dispatch, mode):
    local = 0.0
    injections = {}
    for b in range(2, 7):
        spec = cfg['devices'][str(b)]
        rows = dispatch[str(b)]
        require(len(rows) == 24, '必须为24个1小时时段')
        energy = 100.0
        for t, r in enumerate(rows):
            require(all(math.isfinite(float(v)) for v in r.values()), '不允许非有限数值')
            require(-1e-5 <= r['g'] <= spec['dg']['pmax'] + 1e-5, '发电容量越界')
            require(-1e-5 <= r['shed'] <= 0.8 * spec['load_kw'][t] + 1e-5, '减载容量越界')
            if spec['battery']:
                require(-1e-5 <= r['c'] <= 100.00001 and -1e-5 <= r['d'] <= 100.00001, '储能功率越界')
                require(min(r['c'], r['d']) < 0.001, '出现同时充放电，连续松弛失去物理有效性')
                energy += 0.95 * r['c'] - r['d'] / 0.95
                require(abs(energy - r['e']) < 1e-4, 'SOC转移不满足')
                require(49.9999 <= energy <= 190.0001, 'SOC越界')
            else:
                require(abs(r['c']) + abs(r['d']) < 1e-6, '无储能节点出现储能功率')
            p = r['g'] + r['d'] - r['c'] + spec['renew_kw'][t] - spec['load_kw'][t] + r['shed']
            require(abs(p - r['p']) < 1e-4, '节点功率与设备计划不一致')
            if b in [3, 4, 5]:
                require(abs(p) <= 150.0001, '微网PCC越界')
        if spec['battery']:
            require(abs(energy - 100) < 1e-4, '末端SOC不是50%')
        injections[b] = [r['p'] for r in rows]
        local += local_cost(cfg, b, rows)
    network = 0.0
    max_balance = 0.0
    min_v, max_v = 10.0, 0.0
    for t in range(24):
        flows = [-sum(injections[b][t] for b in range(k + 2, 7)) for k in range(5)]
        grid = flows[0]
        max_balance = max(max_balance, abs(grid) if mode == 'island' else 0)
        require(abs(grid) <= (0.1001 if mode == 'island' else cfg['grid_limit_kw'] + 1e-4), '离网购电或并网容量不满足')
        v2 = 1.01 ** 2
        vpen = 0.0
        loss = 0.0
        for k, f in enumerate(flows):
            require(abs(f) <= cfg['line_limit_kw'] + 0.1001, '线路容量越界')
            v2 -= 2 * cfg['lines'][k]['r_ohm'] * f / (1000 * cfg['base_kv'] ** 2)
            require(v2 > 0, '线性电压平方非正')
            v = math.sqrt(v2)
            min_v, max_v = min(min_v, v), max(max_v, v)
            require(cfg['planning_voltage_min_pu']-.001 <= v <= cfg['planning_voltage_max_pu']+.001, '线性电压越界')
            vpen += max(0.98 ** 2 - v2, v2 - 1.02 ** 2, 0)
            loss += cfg['lines'][k]['r_ohm'] * f * f / (1000 * cfg['base_kv'] ** 2)
        network += (cfg['price_dollar_kwh'][t] * grid if mode == 'grid' else 0) + 0.1 * loss + 10 * vpen
    return {'objective': local + network, 'operating_cost': local, 'network_cost': network, 'max_island_mismatch_kw': max_balance, 'linear_voltage_min': min_v, 'linear_voltage_max': max_v}


def command_dispatch(cfg, commands, buses):
    plan = {}
    for b in buses:
        spec = cfg['devices'][str(b)]
        rows = []
        for t in range(24):
            row = {key:commands[f'cmd_{name}{b}_{t}'] if name in ['g','s'] or spec['battery'] else 0.0
                   for key,name in [('g','g'),('shed','s'),('c','c'),('d','d'),('e','e')]}
            row['p'] = row['g']+row['d']-row['c']+row['shed']+spec['renew_kw'][t]-spec['load_kw'][t]
            rows.append(row)
        plan[str(b)] = rows
    return plan


def require_plan_equal(actual, expected):
    require(set(actual) == set(expected), '交付调度节点集合与发布命令不符')
    for b,rows in expected.items():
        require(len(actual[b]) == len(rows), '交付调度长度与发布命令不符')
        for a,e in zip(actual[b],rows):
            require(set(a) == set(e) and all(abs(a[k]-v) < 1e-8 for k,v in e.items()), '交付调度未来自本次实际发布命令')


def check_same_problem(warm, cold):
    import csv
    csv.field_size_limit(2_000_000)
    def parts(path):
        with path.open() as f:
            rows = list(csv.reader(f))
        return next(r[5] for r in rows if len(r)>5 and r[4]=='NLP').split(';')
    a,b = parts(warm),parts(cold)
    require(a[:-1] == b[:-1], '冷启重试修改了目标或约束')
    def bounds(value):
        return [(s.split(':')[0],s.split(':')[1][1:-1].split('/')[:2]) for s in value[-1].strip().split(',')]
    require(bounds(a) == bounds(b), '冷启重试修改了上下界')


def check_audit(path, cfg, result):
    # 从实际AOE发布动作重算消息、最终交付、残差和对偶更新。
    state = {mode:{'z':{f'z{m}_{t}':0.0 for m in [3,4,5] for t in range(24)},
                   'u':{f'u{m}_{t}':0.0 for m in [3,4,5] for t in range(24)},
                   'x':{},'mc':set(),'count':0,'step':0,'central_count':0,'plan':{},'retries':[]}
             for mode in ['grid','island']}
    pending = None
    previous_success = {}
    for cold in (path/'aoes').glob('*_cold.csv'):
        check_same_problem(cold.with_stem(cold.stem.removesuffix('_cold')),cold)
    for line in (path/'audit.jsonl').open():
        record = json.loads(line)
        mode, phase = record['phase'].split('_',1)
        st = state[mode]
        inputs = record['inputs']
        require(record['iteration'] == (0 if phase == 'central' else st['step']+1), '迭代编号不连续')
        if 'error' in record:
            require(pending is None and phase in ['mc','dms'] and '_cold' not in record['model'], '未恢复的失败或不允许的重试')
            pending = record
            st['retries'].append({'phase':record['phase'],'iteration':record['iteration'],'error':record['error'],
                                  'fallback':Path(record['model']).stem+'_cold.csv'})
            continue
        if pending is not None:
            require(record['phase'] == pending['phase'] and record['iteration'] == pending['iteration'] and inputs == pending['inputs'], '失败后重试改变了消息或推进ADMM')
            require(record['model'] == Path(pending['model']).stem+'_cold.csv', '失败后未使用同问题固定初值重求')
            pending = None
        else:
            require('_cold' not in record['model'], '无失败时不得绕过本地主模型')
        require(record['initial_guess_source'] == ('configured_csv_constants' if '_cold' in record['model'] else 'own_cached_aoe_locals'), '数值初值来源不符')
        require(record['previous_success'] == previous_success.get(record['model']), '热启来源不是本模型上次成功求解')
        previous_success[record['model']] = [record['phase'],record['iteration']]
        reply = record['reply']
        commands = reply['commands']
        require(all(math.isfinite(v) for v in commands.values()), '发布了非有限命令')
        if phase != 'dual':
            require(len(reply['solvers']) == 1 and reply['solvers'][0]['status'] == 'locally_optimal', '必须有真实成功AOE NLP记录')
            for name,value in reply['values'].items():
                require(f'cmd_{name}' in commands and abs(commands[f'cmd_{name}']-value) < 1e-8, '实际发布命令缺失或不等于求解值')
        if phase == 'central':
            require(inputs == {} and st['central_count'] == 0, '每种模式只能有一次无答案输入的中央求解')
            st['central_count'] += 1
            require_plan_equal(result[mode]['central']['dispatch'],command_dispatch(cfg,commands,range(2,7)))
        elif phase == 'mc':
            m = int(record['model'][2])
            expected = {'rho':cfg['admm']['rho'],
                        **{k:v for k,v in st['z'].items() if k.startswith(f'z{m}_')},
                        **{k:v for k,v in st['u'].items() if k.startswith(f'u{m}_')}}
            require(inputs == expected, 'MC收到集中式答案或错误协调消息')
            require(m not in st['mc'], '同一步MC重复或消息顺序错误')
            st['mc'].add(m)
            plan = command_dispatch(cfg,commands,[m])
            require(all(abs(row['p']-commands[f'cmd_p{m}_{t}']) < 1e-8 for t,row in enumerate(plan[str(m)])), 'PCC消息未来自MC设备发布命令')
            st['plan'].update(plan)
            st['x'].update({f'x{m}_{t}':commands[f'cmd_p{m}_{t}'] for t in range(24)})
            st['count'] += 1
        elif phase == 'dms':
            require(st['mc'] == {3,4,5}, 'DMS缺少三个本地求解')
            require(inputs == {'rho':cfg['admm']['rho'],**st['x'],**st['u']}, 'DMS使用了MC内部变量或错误消息')
            st['new_z'] = {f'z{m}_{t}':commands[f'cmd_z{m}_{t}'] for m in [3,4,5] for t in range(24)}
            st['plan'].update(command_dispatch(cfg,commands,[2,6]))
            st['count'] += 1
        elif phase == 'dual':
            require(inputs == {**st['x'],**st['new_z'],**st['u']}, '对偶动作输入与局部解不符')
            require(set(commands) == {f'cmd_{k}' for k in st['u']}, '对偶发布命令不完整')
            new_u = {k.removeprefix('cmd_'):v for k,v in commands.items()}
            require(all(abs(new_u['u'+k[1:]]-(st['u']['u'+k[1:]]+st['x']['x'+k[1:]]-v)) < 1e-8 for k,v in st['new_z'].items()), 'AOE对偶更新不符合ADMM')
            primal = max(abs(st['x']['x'+k[1:]]-v) for k,v in st['new_z'].items())
            dual = cfg['admm']['rho']*max(abs(st['new_z'][k]-st['z'][k]) for k in st['z'])
            hist = result[mode]['admm']['history'][st['step']]
            require(abs(hist['primal_inf_kw']-primal) < 1e-9 and abs(hist['dual_inf']-dual) < 1e-9, '汇总残差与AOE实际发布输出不符')
            if mode == 'island':
                aggregate = max(abs(sum(st['x'][f'x{m}_{t}']-st['new_z'][f'z{m}_{t}'] for m in [3,4,5])) for t in range(24))
                require(abs(hist['aggregate_island_mismatch_kw']-aggregate) < 1e-9, '离网聚合能量残差未对应真实消息')
            st.update(z=st['new_z'],u=new_u,x={},mc=set(),step=st['step']+1)
        else:
            require(False,'未知审计阶段')
    require(pending is None, '存在未成功恢复的AOE失败')
    for mode,st in state.items():
        require(st['central_count'] == 1, '缺少唯一中央求解')
        require(st['step'] == len(result[mode]['admm']['history']), '审计迭代次数不符')
        require(st['count'] == 4*st['step'], '实际局部求解数量不符')
        require_plan_equal(result[mode]['admm']['dispatch'],st['plan'])
        require(result[mode]['admm']['consensus'] == st['z'] and result[mode]['admm']['scaled_dual'] == st['u'], '最终共识或对偶未绑定审计')
        require(result[mode]['numerical_retries'] == st['retries'], '数值重试汇总与失败记录不符')


def validate(path):
    path = Path(path).resolve()
    cfg_bytes = (path / 'input.json').read_bytes()
    cfg = json.loads(cfg_bytes)
    result = json.loads((path / 'result.json').read_text())
    require(hashlib.sha256(cfg_bytes).hexdigest() == result['input_sha256'], '冻结输入哈希不符')
    require(hashlib.sha256((path/'decc.dss').read_bytes()).hexdigest() == result['dss_sha256'], '运行DSS模型哈希不符')
    for name,digest in result['aoe_model_sha256'].items():
        require(hashlib.sha256((path/'aoes'/name).read_bytes()).hexdigest() == digest, '运行AOE模型哈希不符')
    lock = json.loads((path/'validation-lock.json').read_text())
    require(lock == json.loads((Path(__file__).resolve().parent/'validation-lock.json').read_text()), '运行冻结锁偏离维护的验证锁')
    for key in ['input_sha256','dss_sha256','aoe_model_sha256']:
        require(lock[key] == result[key], '运行输入偏离事先冻结的验证锁')
    for name,digest in result['code_sha256'].items():
        require(hashlib.sha256((path/'code'/name).read_bytes()).hexdigest() == digest, '运行代码快照哈希不符')
        patch = result.get('verification_patches',{}).get(name)
        expected = digest
        if patch is not None:
            require(name in ['acceptance.py','summarize.py'] and patch['original_sha256'] == digest, '运行后不得修改优化或物理代码')
            expected = patch['sha256']
            require(hashlib.sha256((path/'verification_code'/name).read_bytes()).hexdigest() == expected, '运行后验证脚本快照不符')
        require(hashlib.sha256((Path(__file__).resolve().parent/name).read_bytes()).hexdigest() == expected, '验收时源代码已偏离记录快照')
    check_audit(path,cfg,result)
    summary = {}
    for mode in ['grid', 'island']:
        r = result[mode]
        central = check_dispatch(cfg, r['central']['dispatch'], mode)
        admm = check_dispatch(cfg, r['admm']['dispatch'], mode)
        history = r['admm']['history']
        require(len(history) > 2, 'ADMM必须实际迭代')
        require(history[-1]['primal_inf_kw'] <= 0.1, '原始残差未收敛到0.1kW')
        require(history[-1]['dual_inf'] <= 0.005, '标准对偶残差未收敛')
        require(history[-1]['primal_inf_kw'] < history[0]['primal_inf_kw'], '原始残差未下降')
        gap = abs(admm['objective'] - central['objective']) / max(abs(central['objective']), 1)
        require(gap <= 0.01, 'ADMM与集中式目标差异超过1%')
        for method in ['central', 'admm']:
            from physical import physics
            physical = physics(cfg,r[method]['dispatch'],mode,path/'decc.dss')
            recorded = r[method]['physical']
            require(len(recorded) == len(physical), '物理统计时段数不符')
            for actual,saved in zip(physical,recorded):
                require(set(actual) == set(saved), '物理统计字段不符')
                require(all(abs(actual[k]-saved[k]) < 1e-6 for k in actual), '保存的物理统计未来自最终交付计划')
                require(abs(actual['slack_kw']+sum(r[method]['dispatch'][str(b)][actual['hour']-1]['p'] for b in range(2,7))-actual['loss_kw']) < .001, '独立重算交流功率守恒失败')
            require(len(physical) == 24 and all(s['converged'] for s in physical), 'OpenDSS未收敛')
            require(all(0.95 <= s['vmin_pu'] <= s['vmax_pu'] <= 1.05 for s in physical), '交流电压不满足0.95-1.05pu')
            require(all(s['line_loading_max'] <= 1.0001 for s in physical), '交流线路过载')
            require(all(s['power_balance_error_kw'] < 0.001 for s in physical), '交流功率守恒不满足')
            if mode == 'island':
                require(all(abs(s['external_import_kw']) < 1e-12 for s in physical), '离网模式不得保留外部购电')
                require(all(abs(s['slack_kw'] - s['loss_kw']) <= 0.1001 for s in physical), '离网平衡源承担超出线路损耗及ADMM容差的功率')
                require(all(-.1001 <= s['loss_reserve_kw'] <= min(cfg['physical']['island_loss_reserve_kw'],cfg['devices']['2']['dg']['pmax']-r[method]['dispatch']['2'][t]['g'])+.1001 for t,s in enumerate(physical)), '离网损耗备用或燃料电池容量不足')
        require(r['admm']['solve_count'] >= 4 * len(history), '缺少真实局部求解')
        summary[mode] = {'central': central, 'admm': admm, 'relative_objective_gap': gap, 'iterations': len(history), 'last_residual': history[-1]}
    return {'passed': True, 'modes': summary}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.output), ensure_ascii=False, indent=2))
