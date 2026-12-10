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


if __name__ == '__main__':
    build(json.loads((ROOT/'input.json').read_text()),ROOT/'aoes')
