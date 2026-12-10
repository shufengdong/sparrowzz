"""独立重算恢复价值、资源容量和交流潮流约束。"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from network import ROOT, scenario, topology, topology_commands, simulate

def hashes():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for folder in ['inputs','source'] for p in sorted((ROOT/folder).rglob('*')) if p.is_file() and p.name != "frozen.json"}

def verify(output):
    s=scenario(); output=Path(output).resolve()
    assert (output/'run.json').is_file(), '缺少真实 AOE 运行产物 run.json'
    run=json.loads((output/'run.json').read_text()); assert run['input_hashes']==hashes(), '冻结输入已变化'
    checks=[]; reports={}
    def check(label,condition):
        checks.append({'check':label,'passed':bool(condition)})
    for mode in ['independent','coordinated']:
        entry=run[mode]; result=entry['aoe']; values=result['values']
        check(mode+' AOE 求解成功',result['ok'] and bool(result['solvers']) and all(solver['status']=='optimal' for solver in result['solvers']))
        artifact=output/'aoes'/f'{mode}.csv'
        check(mode+' AOE模型身份',artifact.is_file() and hashlib.sha256(artifact.read_bytes()).hexdigest()==entry['model_sha256'])
        check(mode+' 设点与求解一致',all(abs(result['commands'].get('cmd_'+name,float('inf'))-value)<1e-7 for name,value in values.items()))
        check(mode+' 全部求解数值有限',all(math.isfinite(v) for v in values.values()))
        model=entry['model']; residuals=[]
        # 这里只代入已求得解，独立核对每一条生成的线性约束和边界，不调用优化器。
        for constraint in model['constraints']:
            relation=next(token for token in ['==','<=','>='] if token in constraint)
            lhs,rhs=constraint.split(relation)
            left=eval(lhs,{'__builtins__':{}},values); right=eval(rhs,{'__builtins__':{}},values)
            residuals.append(abs(left-right) if relation=='==' else max(0,left-right) if relation=='<=' else max(0,right-left))
        check(mode+' MILP全部约束',max(residuals,default=0)<1e-5)
        for bound in model['bounds']:
            name,definition=bound.split(':'); value=values[name]
            if definition=='1': valid=-1e-6<=value<=1+1e-6 and abs(value-round(value))<1e-6
            else:
                kind,lower,upper=definition.strip('[]').split('/')
                valid=float(lower)-1e-6<=value<=float(upper)+1e-6
            check(mode+' MILP边界 '+name,valid)
        expected=topology_commands(s,mode)
        check(mode+' 拓扑及参考命令身份',all(result['commands'].get(name)==value for name,value in expected.items()))
        check(mode+' 完整发布合同',set(result['commands'])=={'cmd_'+name for name in values} | set(expected))
        # 再运行交流潮流，防止直接信任已有统计量。
        physics=simulate(s,result['commands']); reports[mode]=physics
        groups,_,_=topology(s,mode)
        edges=physics['edges']; components=physics['components']
        check(mode+' 实际端口与发布一致',all(abs(result['commands'][name]-value)<1e-6 for name,value in physics['applied_commands'].items()))
        for bus in groups:
            value=values['u'+bus]; check(mode+' 二进制 '+bus,math.isfinite(value) and min(abs(value),abs(value-1))<1e-5)
        check(mode+' 交流收敛',physics['converged'])
        check(mode+' 上级电网无供电',abs(physics['utility_kw'])<1e-6 and abs(physics['utility_kvar'])<1e-6)
        check(mode+' 电压',all(s['voltage_min_pu']<=v['pu']<=s['voltage_max_pu'] for v in physics['voltages']))
        check(mode+' 线路电流',all(c['max_a']<=s['line_limit_a'] for c in physics['currents']))
        specs={g['id']:g for g in s['generators']}
        for actual in physics['generators']:
            spec=specs[actual['id']]; p,q=actual['kw'],actual['kvar']; pm=spec['pmax_kw']
            check(mode+' '+actual['id']+' 有功容量',-1e-4<=p<=pm+1e-4)
            check(mode+' '+actual['id']+' 无功容量',abs(q)<=s['qmax_fraction']*pm+1e-4)
            check(mode+' '+actual['id']+' 视在容量',math.hypot(p,q)<=s['kva_fraction']*pm+1e-4)
            if spec['kind']=='pv': check(mode+' '+actual['id']+' 恒定PV',abs(p-pm)<1e-3)
            if spec['kind']=='storage': check(mode+' 储能能量',p*s['duration_h']<=spec['energy_kwh']+1e-4)
        check(mode+' 有功平衡',abs(sum(g['kw'] for g in physics['generators'])-sum(l['kw'] for l in physics['loads'])-physics['loss_kw'])<.001)
        check(mode+' 无功平衡',abs(sum(g['kvar'] for g in physics['generators'])-sum(l['kvar'] for l in physics['loads'])-physics['loss_kvar'])<.001)
        check(mode+' 负荷实际受电',all(abs(l['kw']-groups[l['bus']]['kw'])<.01 for l in physics['loads']))
        live=set().union(*(set(c['buses']) for c in components))
        check(mode+' 故障隔离',not any(frozenset([e['a'],e['b']]) in {frozenset(f) for f in s['faults']} for e in edges))
        check(mode+' 恢复可达',all(b in live for b in physics['restored']))
    check('协同恢复价值严格增加',reports['coordinated']['weighted_value']>reports['independent']['weighted_value'])
    check('协同恢复一级负荷增加',sum(l['weight']==100 for l in reports['coordinated']['loads'])>sum(l['weight']==100 for l in reports['independent']['loads']))
    summary={'passed':all(c['passed'] for c in checks),'checks':checks,'metrics':{mode:{'weighted_value':p['weighted_value'],'restored_kw':p['restored_kw'],'loss_kw':p['loss_kw'],'min_v_pu':min(v['pu'] for v in p['voltages']),'max_v_pu':max(v['pu'] for v in p['voltages']),'max_line_a':max(c['max_a'] for c in p['currents']),'level1':sum(l['weight']==100 for l in p['loads']),'level2':sum(l['weight']==10 for l in p['loads'])} for mode,p in reports.items()}}
    (output/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    (output/'recomputed_physics.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
    for c in checks:
        if not c['passed']: print('失败：'+c['check'])
    print(json.dumps(summary['metrics'],ensure_ascii=False,indent=2))
    assert summary['passed'], '独立验收未通过'
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--output',type=Path,default=ROOT/'results'); args=parser.parse_args(); verify(args.output)
