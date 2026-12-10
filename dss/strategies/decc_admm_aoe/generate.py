#!/usr/bin/env python3
"""把同一凸模型展开为集中式、三个MC和DMS的真实AOE NLP动作。"""
import csv
import json
import sys
from pathlib import Path

csv.field_size_limit(2_000_000)
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent/'paper_reproductions'))
from common import write_nlp as common_write_nlp, write_solver


def write_nlp(path, variables, objective, constraints, bounds, outputs=None, model_id=82001):
    # 只改变数值求解初值；目标、约束及边界完全保持原模型。
    warm_bounds = []
    for bound in bounds:
        name, body = bound.split(':',1)
        lower,upper,_ = body[1:-1].split('/')
        warm_bounds.append(f'{name}:[{lower}/{upper}/{name}]')
    if path.stem.startswith(('mc','dms')):
        common_write_nlp(path.with_stem(path.stem+'_cold'),variables,objective,constraints,bounds,outputs,model_id)
    common_write_nlp(path,variables,objective,constraints,warm_bounds,outputs,model_id)
    with path.open(newline='') as stream:
        rows = list(csv.reader(stream))
    rows[4][1] = ';'.join(f'{name}:{100 if name.startswith("e") else 10 if name.startswith("g") else 0}' for name in variables)
    with path.open('w',newline='') as stream:
        csv.writer(stream,lineterminator='\n').writerows(rows)


def num(value):
    return f'{value:.14f}'.rstrip('0').rstrip('.') or '0'


def add(parts):
    return '(' + '+'.join(parts) + ')' if parts else '0'


def local(cfg, buses):
    variables, bounds, constraints, costs, pcc = [], [], [], [], {}
    for b in buses:
        spec = cfg['devices'][str(b)]
        dg = spec['dg']
        for t in range(24):
            g,s = f'g{b}_{t}',f's{b}_{t}'
            variables += [g,s]
            bounds += [f'{g}:[0/{dg["pmax"]}/10]',f'{s}:[0/{num(.8*spec["load_kw"][t])}/0]']
            terms = [g,s,num(spec['renew_kw'][t]-spec['load_kw'][t])]
            costs += [f'{num(dg["a"])}*{g}^2+{num(dg["b"])}*{g}+{s}']
            if spec['battery']:
                c,d,e = f'c{b}_{t}',f'd{b}_{t}',f'e{b}_{t}'
                variables += [c,d,e]
                bounds += [f'{c}:[0/100/0]',f'{d}:[0/100/0]',f'{e}:[50/190/100]']
                prev = '100' if t == 0 else f'e{b}_{t-1}'
                constraints += [f'{e}-({prev})-0.95*{c}+{num(1/.95)}*{d}:[0/0]']
                if t == 23:
                    constraints += [f'{e}:[100/100]']
                terms += [d,f'(-{c})']
                costs += [f'0.02*({c}+{d})']
            pcc[b,t] = add(terms)
            if b in [3,4,5]:
                constraints += [f'{pcc[b,t]}:[-150/150]']
    return variables,bounds,constraints,costs,pcc


def network(cfg, pcc, mode):
    variables,bounds,constraints,costs = [],[],[],[]
    for t in range(24):
        flows = ['(-'+add([pcc[b,t] for b in range(k+2,7)])+')' for k in range(5)]
        if mode == 'grid':
            constraints += [f'{flows[0]}:[-300/300]']
            costs += [f'{num(cfg["price_dollar_kwh"][t])}*{flows[0]}']
        else:
            constraints += [f'{flows[0]}:[0/0]']
        drops = []
        for k,f in enumerate(flows):
            r = cfg['lines'][k]['r_ohm'] / (1000*cfg['base_kv']**2)
            drops += [f'{num(2*r)}*{f}']
            v2 = '(1.0201-'+add(drops)+')'
            constraints += [f'{f}:[-250/250]',f'{v2}:[0.9216/1.0816]']
            h = f'h{k+2}_{t}'
            variables += [h]
            bounds += [f'{h}:[0/1/0]']
            constraints += [f'{h}-{v2}:[-1.0404/100000]',f'{h}+{v2}:[0.9604/100000]']
            costs += [f'{num(.1*r)}*{f}^2',f'10*{h}']
    return variables,bounds,constraints,costs


def build(cfg, output):
    output.mkdir(exist_ok=True,parents=True)
    for mode in ['grid','island']:
        v,b,c,j,p = local(cfg,range(2,7))
        nv,nb,nc,nj = network(cfg,p,mode)
        write_nlp(output/f'central_{mode}.csv',v+nv,'min('+add(j+nj)+')',c+nc,b+nb,model_id=82001 if mode=='grid' else 82002)
        v,b,c,j,p = local(cfg,[2,6])
        for m in [3,4,5]:
            for t in range(24):
                z=f'z{m}_{t}'
                v += [z]
                b += [f'{z}:[-150/150/0]']
                p[m,t]=z
                j += [f'0.5*rho*(x{m}_{t}-{z}+u{m}_{t})^2']
        nv,nb,nc,nj = network(cfg,p,mode)
        write_nlp(output/f'dms_{mode}.csv',v+nv,'min('+add(j+nj)+')',c+nc,b+nb,model_id=82011 if mode=='grid' else 82012)
    for m in [3,4,5]:
        v,b,c,j,p=local(cfg,[m])
        j += [f'0.5*rho*({p[m,t]}-z{m}_{t}+u{m}_{t})^2' for t in range(24)]
        outputs={f'cmd_p{m}_{t}':p[m,t] for t in range(24)}
        outputs.update({f'cmd_{name}':name for name in v})
        write_nlp(output/f'mc{m}.csv',v,'min('+add(j)+')',c,b,outputs=outputs,model_id=82020+m)
    outputs = {f'cmd_u{m}_{t}':f'u{m}_{t}+x{m}_{t}-z{m}_{t}' for m in [3,4,5] for t in range(24)}
    write_solver(output/'dual.csv','NONE','',[],outputs=outputs,model_id=82030)
    build_workflow(cfg,output)


def build_workflow(cfg, output):
    """将原求解器作为独立局部命名空间展开，全部阶段和停止分支由CSV执行。"""
    from workflow import Workflow
    w = Workflow(model_id=82040, name='DECC自主集中及分布式调度')
    reset = {}
    def state(name, value=0):
        w.state(name, value)
        reset[name] = str(value)
    for name in ['iteration','primal_inf_kw','dual_inf','aggregate_island_mismatch_kw','solver_id','record_kind']:
        state(name)
    w.state('rho',cfg['admm']['rho'])
    for kind in ['x','z','u','new_z']:
        for m in [3,4,5]:
            for t in range(24):
                state(f'{kind}{m}_{t}')
    plan_variables = local(cfg,range(2,7))[0]
    for name in plan_variables:
        state(f'plan_{name}')
        state(f'central_{name}')
    exports = {f'cmd_{name}':f'plan_{name}' for name in plan_variables}
    exports.update({f'cmd_central_{name}':f'central_{name}' for name in plan_variables})
    exports.update({f'cmd_{kind}{m}_{t}':f'{kind}{m}_{t}' for kind in ['x','z','u','new_z'] for m in [3,4,5] for t in range(24)})
    exports.update({f'cmd_{name}':name for name in ['iteration','primal_inf_kw','dual_inf','aggregate_island_mismatch_kw','solver_id','record_kind']})
    manifest = {'version':1,'solvers':{}}
    def imported(name, sid, stage, role, mode=None):
        bindings = {'rho':'rho'}
        solver = w.import_solver(output/f'{name}.csv', name, bindings)
        manifest['solvers'][str(sid)] = {'name':name,'stage':stage,'role':role,'mode':mode,
            'variables':solver.variables,'outputs':solver.outputs}
        return solver
    for mode,sid in [('grid',1),('island',2)]:
        solver = imported(f'central_{mode}',sid,1,'central',mode)
        stage = w.stage(1,f'{mode}集中式求解',condition=f'island_mode=={int(mode=="island")}')
        stage.solve(solver)
        stage.set({f'central_{name}':solver.variables[name] for name in plan_variables})
        stage.set({'solver_id':str(sid),'record_kind':'1'})
        stage.goto(10)
    sid = 3
    for m,stage_id,next_stage in [(3,10,20),(4,20,30),(5,30,40)]:
        for cold in [False,True]:
            name = f'mc{m}'+('_cold' if cold else '')
            solver = imported(name,sid,stage_id+int(cold),'mc')
            stage = w.stage(stage_id+int(cold),f'微网{m}'+('冷启' if cold else '热启'))
            stage.solve(solver)
            stage.set({**{f'plan_{name}':target for name,target in solver.variables.items()},
                       **{f'x{m}_{t}':solver.outputs[f'cmd_p{m}_{t}'] for t in range(24)}})
            stage.set({'solver_id':str(sid),'record_kind':'2'})
            stage.goto(next_stage)
            sid += 1
        w.on_solver_failure(stage_id=stage_id,next_stage=stage_id+1)
    for mode in ['grid','island']:
        for cold in [False,True]:
            name = f'dms_{mode}'+('_cold' if cold else '')
            solver = imported(name,sid,40+int(cold),'dms',mode)
            stage = w.stage(40+int(cold),f'{mode}配网'+('冷启' if cold else '热启'),condition=f'island_mode=={int(mode=="island")}')
            stage.solve(solver)
            stage.set({**{f'plan_{name}':solver.variables[name] for name in local(cfg,[2,6])[0]},
                       **{f'new_z{m}_{t}':solver.variables[f'z{m}_{t}'] for m in [3,4,5] for t in range(24)}})
            stage.set({'solver_id':str(sid),'record_kind':'3'})
            stage.goto(50)
            sid += 1
    w.on_solver_failure(stage_id=40,next_stage=41)
    stage = w.stage(50,'原子提交对偶与收敛残差')
    residuals = [f'abs(x{m}_{t}-new_z{m}_{t})' for m in [3,4,5] for t in range(24)]
    changes = [f'abs(new_z{m}_{t}-z{m}_{t})' for m in [3,4,5] for t in range(24)]
    aggregate = [f'abs('+ '+'.join(f'(x{m}_{t}-new_z{m}_{t})' for m in [3,4,5])+')' for t in range(24)]
    def maximum(parts):
        value = parts[0]
        for term in parts[1:]:
            value = f'max({value},{term})'
        return value
    stage.set({**{f'u{m}_{t}':f'u{m}_{t}+x{m}_{t}-new_z{m}_{t}' for m in [3,4,5] for t in range(24)},
               **{f'z{m}_{t}':f'new_z{m}_{t}' for m in [3,4,5] for t in range(24)},
               'primal_inf_kw':maximum(residuals),'dual_inf':f'rho*{maximum(changes)}',
               'aggregate_island_mismatch_kw':maximum(aggregate),'iteration':'iteration+1','record_kind':'4'})
    stage.goto(60)
    converged = f'primal_inf_kw<={num(cfg["admm"]["primal_tolerance_kw"])} && dual_inf<={num(cfg["admm"]["dual_tolerance"])} && (island_mode==0 || aggregate_island_mismatch_kw<=0.1)'
    stage = w.stage(60,'收敛交付',condition=converged)
    stage.set({'record_kind':'5'})
    stage.complete()
    stage = w.stage(60,'继续分布式迭代',condition=f'({converged})==0 && iteration<{cfg["admm"]["max_iterations"]}')
    stage.set({'record_kind':'5'})
    stage.goto(10)
    stage = w.stage(60,'达到迭代上限终止',condition=f'({converged})==0 && iteration>={cfg["admm"]["max_iterations"]}')
    stage.set({'record_kind':'5'})
    stage.abort()
    w.write(output/'control.csv',outputs=exports,reset=reset,first_stage=1)
    import re
    with (output/'control.csv').open(newline='') as stream:
        actions = [row for row in csv.reader(stream) if len(row)>5 and row[4] in ['NLP','NONE','SET_POINTS']]
    for spec in manifest['solvers'].values():
        token = next(iter(spec['variables'].values()))
        matches = [index for index,row in enumerate(actions) if row[4]=='NLP' and re.search(r'(?<![A-Za-z0-9_])'+re.escape(token)+r'(?![A-Za-z0-9_])',row[5])]
        if len(matches) != 1:
            raise ValueError('工作流求解动作身份不唯一')
        spec['action_index'] = matches[0]
    (output/'workflow-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')


if __name__ == '__main__':
    build(json.loads((ROOT/'input.json').read_text()),ROOT/'aoes')
