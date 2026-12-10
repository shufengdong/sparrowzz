#!/usr/bin/env python3
"""Python仅编排AOE消息、保存审计并调用OpenDSS，所有优化与对偶更新均由AOE完成。"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'paper_reproductions'))
from common import AoeClient
from physical import physics
from generate import build
from acceptance import validate


def published(reply):
    for name,value in reply['values'].items():
        if f'cmd_{name}' not in reply['commands'] or abs(reply['commands'][f'cmd_{name}']-value) > 1e-8:
            raise RuntimeError(f'发布命令与求解值不一致：{name}')
    return {key.removeprefix('cmd_'):value for key,value in reply['commands'].items()}


def dispatch(cfg, values, buses):
    answer = {}
    for b in buses:
        rows = []
        spec = cfg['devices'][str(b)]
        for t in range(24):
            row = {key:float(values[f'{name}{b}_{t}'] if name in ['g','s'] or spec['battery'] else 0) for key,name in [('g','g'),('shed','s'),('c','c'),('d','d'),('e','e')]}
            row['p'] = row['g']+row['d']-row['c']+spec['renew_kw'][t]-spec['load_kw'][t]+row['shed']
            rows.append(row)
        answer[str(b)] = rows
    return answer


def run(binary, output):
    if output.exists() and any(output.iterdir()):
        raise RuntimeError('结果目录必须为空，以保护已有运行记录')
    output.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT/'input.json',output/'input.json')
    shutil.copyfile(ROOT/'decc.dss',output/'decc.dss')
    shutil.copyfile(ROOT/'validation-lock.json',output/'validation-lock.json')
    (output/'code').mkdir()
    for source in ROOT.glob('*.py'):
        shutil.copyfile(source,output/'code'/source.name)
    cfg_bytes = (output/'input.json').read_bytes()
    cfg = json.loads(cfg_bytes)
    build(cfg,output/'aoes')
    result = {'input_sha256':hashlib.sha256(cfg_bytes).hexdigest(),'aoe_binary':str(Path(binary).resolve()),
        'aoe_binary_sha256':hashlib.sha256(Path(binary).read_bytes()).hexdigest(),
        'dss_sha256':hashlib.sha256((output/'decc.dss').read_bytes()).hexdigest(),
        'aoe_model_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (output/'aoes').glob('*.csv')}}
    lock = json.loads((output/'validation-lock.json').read_text())
    for key in ['input_sha256','dss_sha256','aoe_model_sha256']:
        if lock[key] != result[key]:
            raise RuntimeError(f'运行输入偏离预先冻结的验证锁：{key}')
    result['code_sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (output/'code').glob('*.py')}
    with AoeClient(binary) as client, (output/'audit.jsonl').open('w') as log:
        previous_success = {}
        retries = []
        def solve(name, inputs, phase, iteration):
            try:
                reply = client.solve(output/'aoes'/name,inputs)
            except Exception as error:
                log.write(json.dumps({'phase':phase,'iteration':iteration,'model':name,'inputs':inputs,'error':str(error)},allow_nan=False)+'\n')
                log.flush()
                raise
            expected = json.loads((output/'aoes'/name).with_suffix('.points.json').read_text())['outputs']
            if set(reply['commands']) != set(expected):
                raise RuntimeError('实际发布命令不完整')
            if reply['solvers']:
                published(reply)
            log.write(json.dumps({'phase':phase,'iteration':iteration,'model':name,'inputs':inputs,'reply':reply,
                'initial_guess_source':'configured_csv_constants' if '_cold' in name else 'own_cached_aoe_locals',
                'previous_success':previous_success.get(name)},allow_nan=False)+'\n')
            previous_success[name] = [phase,iteration]
            log.flush()
            return reply
        def solve_local(name, inputs, phase, iteration):
            try:
                return solve(name,inputs,phase,iteration)
            except RuntimeError as error:
                if 'SolverFailure' not in str(error):
                    raise
                cold = Path(name).stem+'_cold.csv'
                retries.append({'phase':phase,'iteration':iteration,'error':str(error),'fallback':cold})
                return solve(cold,inputs,phase,iteration)
        for mode in ['grid','island']:
            central = solve(f'central_{mode}.csv',{},mode+'_central',0)
            central_plan = dispatch(cfg,published(central),range(2,7))
            result[mode] = {'central':{'dispatch':central_plan,'solvers':central['solvers'],'physical':physics(cfg,central_plan,mode,output/'decc.dss')}}
            z = {f'z{m}_{t}':0.0 for m in [3,4,5] for t in range(24)}
            u = {f'u{m}_{t}':0.0 for m in [3,4,5] for t in range(24)}
            history = []
            for iteration in range(1,cfg['admm']['max_iterations']+1):
                x, plans = {}, {}
                for m in [3,4,5]:
                    inputs = {'rho':cfg['admm']['rho']}
                    inputs.update({key:val for key,val in z.items() if key.startswith(f'z{m}_')})
                    inputs.update({key:val for key,val in u.items() if key.startswith(f'u{m}_')})
                    mc = solve_local(f'mc{m}.csv',inputs,mode+'_mc',iteration)
                    plans.update(dispatch(cfg,published(mc),[m]))
                    x.update({f'x{m}_{t}':mc['commands'][f'cmd_p{m}_{t}'] for t in range(24)})
                dms = solve_local(f'dms_{mode}.csv',{'rho':cfg['admm']['rho'],**x,**u},mode+'_dms',iteration)
                old_z = z
                z = {f'z{m}_{t}':dms['commands'][f'cmd_z{m}_{t}'] for m in [3,4,5] for t in range(24)}
                dual = solve('dual.csv',{**x,**z,**u},mode+'_dual',iteration)
                u = {key.removeprefix('cmd_'):value for key,value in dual['commands'].items()}
                primal = max(abs(x['x'+key[1:]]-val) for key,val in z.items())
                dual_residual = cfg['admm']['rho']*max(abs(z[key]-old_z[key]) for key in z)
                island_balance = max(abs(sum(x[f'x{m}_{t}']-z[f'z{m}_{t}'] for m in [3,4,5])) for t in range(24))
                row = {'iteration':iteration,'primal_inf_kw':primal,'dual_inf':dual_residual}
                if mode == 'island':
                    row['aggregate_island_mismatch_kw'] = island_balance
                history.append(row)
                if iteration == 1 or iteration % 10 == 0:
                    print(f'{mode}: k={iteration}, r={primal:.6g} kW, s={dual_residual:.6g}',flush=True)
                if primal <= cfg['admm']['primal_tolerance_kw'] and dual_residual <= cfg['admm']['dual_tolerance'] and (mode != 'island' or island_balance <= .1):
                    break
            else:
                (output/f'{mode}_failed_history.json').write_text(json.dumps(history,indent=2))
                raise RuntimeError(f'{mode} ADMM未在冻结迭代次数内收敛')
            plans.update(dispatch(cfg,published(dms),[2,6]))
            result[mode]['numerical_retries'] = [r for r in retries if r['phase'].startswith(mode+'_')]
            result[mode]['admm'] = {'dispatch':plans,'history':history,'solve_count':4*len(history),
                'dual_update_count':len(history),'consensus':z,'scaled_dual':u,'physical':physics(cfg,plans,mode,output/'decc.dss')}
            (output/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    checked = validate(output)
    (output/'acceptance.json').write_text(json.dumps(checked,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(checked,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--aoe-bin',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    run(args.aoe_bin,args.output.resolve())
