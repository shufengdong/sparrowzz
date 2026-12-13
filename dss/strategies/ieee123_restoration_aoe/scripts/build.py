"""生成逐母线恢复 MILP；求解由真实 AOE 执行。"""
import json
from pathlib import Path
import sys
from network import ROOT, scenario, topology, topology_commands

sys.path.insert(0, str(ROOT.parents[1]))
from tools.aoe_build import write_milp

def expression(terms):
    return '+'.join(f'({coefficient:.15f})*{variable}' for coefficient,variable in terms) or '0'

def build(mode):
    s=scenario(); groups,edges,components=topology(s,mode)
    live=set().union(*(set(c['buses']) for c in components))
    variables=[]; bounds=[]; constraints=[]
    def var(name,lower=None,upper=None):
        variables.append(name); bounds.append(f'{name}:1' if lower is None else f'{name}:[3/{lower}/{upper}]')
    for bus,g in groups.items():
        var('u'+bus)
        if bus not in live: constraints.append(f'u{bus}==0')
    for bus in sorted(live): var('v'+bus,1000*s['voltage_min_pu']**2,1000*s['voltage_max_pu']**2)
    for e in edges:
        var('f'+e['id'],-s['linear_branch_limit_kw'],s['linear_branch_limit_kw'])
        var('h'+e['id'],-s['linear_branch_limit_kw'],s['linear_branch_limit_kw'])
        factor=2/ (4.16**2)
        resistance=0 if e["id"].startswith("sw") else e["r"]
        reactance=0 if e["id"].startswith("sw") else e["x"]
        constraints.append(f'v{e["b"]}-v{e["a"]}+{factor*resistance:.15f}*f{e["id"]}+{factor*reactance:.15f}*h{e["id"]}==0')
    for g in s['generators']:
        pm=g['pmax_kw']; pmin=pm if g['kind']=='pv' else 0; pmax=pm*s['diesel_scheduled_fraction'] if g['kind']=='diesel' else pm
        var('p'+g['id'],pmin,pmax); var('q'+g['id'],-pm*s['qmax_fraction'],pm*s['qmax_fraction'])
        if g['kind']=='storage': constraints.append(f'{s["duration_h"]}*p{g["id"]}<={g["energy_kwh"]}')
    for c in components:
        root=next(g for g in c['generators'] if g['id']==c['root'])
        constraints.append(f'v{root["bus"]}==1000')
    for bus in sorted(live):
        for resource,prefix,demand in [('kw','f','p'),('kvar','h','q')]:
            terms=[]
            for e in edges:
                if e['a']==bus: terms.append((-1,prefix+e['id']))
                if e['b']==bus: terms.append((1,prefix+e['id']))
            for g in s['generators']:
                if g['bus']==bus: terms.append((1,demand+g['id']))
            if bus in groups: terms.append((-(1+s['loss_reserve_fraction'])*groups[bus][resource],'u'+bus))
            constraints.append(expression(terms)+'==0')
    objective='max('+expression([(g['weight'],'u'+bus) for bus,g in groups.items()])+')'
    path=ROOT/'aoes'/f'{mode}.csv'
    outputs={f'cmd_{name}':name for name in variables}
    constants=topology_commands(s,mode)
    outputs.update(constants)
    write_milp(path,variables,objective,constraints,bounds,outputs=outputs,model_id=81101 if mode=='independent' else 81102)
    (path.with_suffix('.model.json')).write_text(json.dumps({'variables':variables,'objective':objective,'constraints':constraints,'bounds':bounds,'topology_commands':constants},indent=2)+'\n')
    return path

if __name__=='__main__':
    for mode in ['independent','coordinated']: print(build(mode))
