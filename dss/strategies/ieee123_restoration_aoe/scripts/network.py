"""冻结 IEEE123 模型读取和电气验证；不执行优化。"""
import json
import math
import sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'paper_reproductions'))

def load_dss():
    try:
        import opendssdirect as dss
    except ImportError:
        sys.path.insert(0, '/tmp/ieee123-oracle-deps')
        import opendssdirect as dss
    return dss

def scenario():
    return json.loads((ROOT / 'inputs/scenario.json').read_text())

def canonical(bus):
    bus = bus.lower().split('.')[0]
    return {'150r':'150', '9r':'9', '25r':'25', '160r':'160', '61s':'61', '610':'61'}.get(bus,bus)

def initialize(s):
    dss=load_dss()
    dss.Text.Command(f'compile [{ROOT / "source/IEEE123Master.dss"}]')
    dss.Text.Command('batchedit regcontrol..* enabled=no')
    dss.Text.Command('batchedit capacitor..* enabled=no')
    dss.Text.Command('batchedit load..* model=1')
    dss.Text.Command('edit line.sw7 bus2=300')
    for load in s['supplemental_loads']:
        dss.Text.Command(f'new load.{load["name"]} bus1={load["bus"]} phases={load["phases"]} conn=wye model=1 kv={load["kv"]} kw={load["kw"]} kvar={load["kvar"]}')
    dss.Text.Command('set controlmode=off maxiterations=100 tolerance=0.00000001')
    return dss

def inventory(s):
    dss=initialize(s)
    groups={}
    for name in dss.Loads.AllNames():
        dss.Loads.Name(name)
        bus=canonical(dss.CktElement.BusNames()[0])
        group=groups.setdefault(bus, {'bus':bus,'kw':0,'kvar':0,'loads':[],'weight':100 if bus in s['priority_100'] else 10 if bus in s['priority_10'] else .1})
        group['kw']+=dss.Loads.kW(); group['kvar']+=dss.Loads.kvar(); group['loads'].append(name)
    edges=[]
    for name in dss.Lines.AllNames():
        if name=='sw8': continue
        dss.Lines.Name(name)
        a,b=canonical(dss.Lines.Bus1()),canonical(dss.Lines.Bus2())
        n=dss.Lines.Phases()
        rm=dss.Lines.RMatrix(); xm=dss.Lines.XMatrix()
        edges.append({'id':name,'a':a,'b':b,'r':sum(rm[i*n+i] for i in range(n))/n*dss.Lines.Length(), 'x':sum(xm[i*n+i] for i in range(n))/n*dss.Lines.Length()})
    return groups,edges

def topology(s,mode):
    groups,edges=inventory(s)
    opened={frozenset(e) for e in s['faults']}
    if mode=='independent': opened.update(frozenset(e) for e in s['independent_open'])
    edges=[e for e in edges if frozenset((e['a'],e['b'])) not in opened]
    adj=defaultdict(list)
    for e in edges:
        adj[e['a']].append(e['b']); adj[e['b']].append(e['a'])
    components=[]; seen=set()
    for gen in s['generators']:
        if gen['bus'] in seen: continue
        stack=[gen['bus']]; component=set(stack); seen.update(stack)
        while stack:
            for b in adj[stack.pop()]:
                if b not in component: component.add(b); seen.add(b); stack.append(b)
        gs=[g for g in s['generators'] if g['bus'] in component]
        root=max((g for g in gs if g['kind']=='diesel'),key=lambda g:g['pmax_kw'])
        components.append({'buses':sorted(component),'generators':gs,'root':root['id']})
    live=set().union(*(set(c['buses']) for c in components))
    return groups,[e for e in edges if e['a'] in live and e['b'] in live],components

def topology_commands(s,mode):
    """只在建模阶段将冻结场景拓扑编译为显式 AOE 常量命令。"""
    _,edges,components=topology(s,mode)
    live_edges={e['id'] for e in edges}
    live_buses=set().union(*(set(c['buses']) for c in components))
    roots={c['root'] for c in components}
    dss=initialize(s)
    commands={'cmd_utility_enabled':0}
    for name in dss.Lines.AllNames():
        commands['cmd_line_enabled_'+name]=int(name in live_edges)
    for name in dss.Transformers.AllNames():
        dss.Transformers.Name(name)
        commands['cmd_transformer_enabled_'+name]=int(all(canonical(b) in live_buses for b in dss.CktElement.BusNames()))
    for g in s['generators']:
        commands['cmd_resource_enabled_'+g['id']]=1
        commands['cmd_reference_'+g['id']]=int(g['id'] in roots)
        if g['id'] in roots: commands['cmd_reference_pu_'+g['id']]=1
    return commands


def command_components(s,edges,commands):
    """仅由已发布的线路及参考端口重建实际连通性，不选择参考电源。"""
    adj=defaultdict(list)
    for edge in edges:
        adj[edge['a']].append(edge['b']); adj[edge['b']].append(edge['a'])
    components=[]; seen=set()
    for gen in s['generators']:
        if commands['cmd_resource_enabled_'+gen['id']]<.5 or gen['bus'] in seen: continue
        stack=[gen['bus']]; component=set(stack); seen.update(stack)
        while stack:
            for bus in adj[stack.pop()]:
                if bus not in component: component.add(bus); seen.add(bus); stack.append(bus)
        generators=[g for g in s['generators'] if g['bus'] in component and commands['cmd_resource_enabled_'+g['id']]>.5]
        roots=[g['id'] for g in generators if commands['cmd_reference_'+g['id']]>.5]
        if len(roots)!=1: raise ValueError('每个已供电分量必须收到唯一参考电源命令')
        components.append({'buses':sorted(component),'generators':generators,'root':roots[0]})
    return components

def power_pair(dss):
    p=dss.CktElement.Powers(); n=dss.CktElement.NumConductors()
    return sum(p[2*i] for i in range(n)),sum(p[2*i+1] for i in range(n))

def simulate(s,commands):
    groups,all_edges=inventory(s)
    dss=initialize(s)
    line_names=list(dss.Lines.AllNames()); transformer_names=list(dss.Transformers.AllNames())
    required={'cmd_utility_enabled'} | {'cmd_u'+bus for bus in groups}
    required.update('cmd_line_enabled_'+name for name in line_names)
    required.update('cmd_transformer_enabled_'+name for name in transformer_names)
    for g in s['generators']:
        required.update(prefix+g['id'] for prefix in ['cmd_p','cmd_q','cmd_resource_enabled_','cmd_reference_'])
    for g in s['generators']:
        if commands.get('cmd_reference_'+g['id'],0)>.5: required.add('cmd_reference_pu_'+g['id'])
    if not required.issubset(commands): raise ValueError('缺少物理控制命令：'+','.join(sorted(required-set(commands))))
    if any(not isinstance(value,(int,float)) or not math.isfinite(value) for value in commands.values()):
        raise ValueError('命令必须为有限数值')
    for name in required:
        if name.startswith(('cmd_u','cmd_line_enabled_','cmd_transformer_enabled_','cmd_resource_enabled_','cmd_reference_')) and not name.startswith('cmd_reference_pu_'):
            if min(abs(commands[name]),abs(commands[name]-1))>1e-6: raise ValueError('开关命令必须为二进制：'+name)
    edges=[e for e in all_edges if commands['cmd_line_enabled_'+e['id']]>.5]
    if commands['cmd_utility_enabled']!=0: raise ValueError('冻结恢复场景禁止上级电网供电')
    if any(frozenset((e['a'],e['b'])) in {frozenset(f) for f in s['faults']} for e in edges):
        raise ValueError('命令尝试接通外部故障线路')
    components=command_components(s,edges,commands)
    live_buses=set().union(*(set(c['buses']) for c in components))
    applied={}
    dss.Text.Command(f'edit vsource.source enabled={"yes" if commands["cmd_utility_enabled"]>.5 else "no"}')
    dss.Circuit.SetActiveElement('vsource.source'); applied['cmd_utility_enabled']=int(dss.CktElement.Enabled())
    for kind,names in [('line',line_names),('transformer',transformer_names)]:
        for name in names:
            alias=f'cmd_{kind}_enabled_{name}'
            dss.Text.Command(f'edit {kind}.{name} enabled={"yes" if commands[alias]>.5 else "no"}')
            dss.Circuit.SetActiveElement(kind+'.'+name); applied[alias]=int(dss.CktElement.Enabled())
    restored=[]
    for bus,g in groups.items():
        active=commands['cmd_u'+bus]>.5
        if active and bus not in live_buses: raise ValueError('恢复命令指向未供电母线：'+bus)
        for name in g['loads']:
            dss.Text.Command(f'edit load.{name} enabled={"yes" if active else "no"}')
            dss.Circuit.SetActiveElement('load.'+name)
            if dss.CktElement.Enabled()!=active: raise ValueError('负荷端口未应用命令')
        applied['cmd_u'+bus]=int(active)
        if active: restored.append(bus)
    roots={g['id'] for g in s['generators'] if commands['cmd_reference_'+g['id']]>.5}
    for g in s['generators']:
        phases=g['phases']; bus=g['bus']+'.'+'.'.join(str(p) for p in phases)
        if g['id'] in roots:
            dss.Text.Command(f'new vsource.{g["id"]} bus1={bus} phases=3 basekv=4.16 pu={commands["cmd_reference_pu_"+g["id"]]} r1=0.00001 x1=0.00001 r0=0.00001 x0=0.00001')
        else:
            dss.Text.Command(f'new generator.{g["id"]} bus1={bus} phases={len(phases)} conn=wye kv={4.16 if len(phases)==3 else 2.402} kw={commands["cmd_p"+g["id"]]} kvar={commands["cmd_q"+g["id"]]} model=1 vminpu=0.8 vmaxpu=1.2')
        element=('vsource.' if g['id'] in roots else 'generator.')+g['id']
        dss.Text.Command(f'edit {element} enabled={"yes" if commands["cmd_resource_enabled_"+g["id"]]>.5 else "no"}')
        dss.Circuit.SetActiveElement(element)
        applied['cmd_resource_enabled_'+g['id']]=int(dss.CktElement.Enabled())
        applied['cmd_reference_'+g['id']]=int(dss.CktElement.Name().lower().startswith('vsource.'))
        if g['id'] in roots:
            dss.Vsources.Name(g['id']); applied['cmd_reference_pu_'+g['id']]=dss.Vsources.PU()
        else:
            dss.Generators.Name(g['id'])
            applied['cmd_p'+g['id']]=dss.Generators.kW(); applied['cmd_q'+g['id']]=dss.Generators.kvar()
    if any(abs(commands[alias]-value)>1e-6 for alias,value in applied.items()):
        raise ValueError('实际设备端口状态与发布命令不一致')
    dss.Text.Command('calcvoltagebases')
    dss.Text.Command('solve mode=snapshot')
    actual=[]
    for g in s['generators']:
        dss.Circuit.SetActiveElement(('vsource.' if g['id'] in roots else 'generator.')+g['id'])
        p,q=power_pair(dss)
        actual.append({'id':g['id'],'kw':-p,'kvar':-q,'reference':g['id'] in roots})
    voltages=[]
    live_buses=set().union(*(set(c['buses']) for c in components))
    for bus in dss.Circuit.AllBusNames():
        if canonical(bus) in live_buses:
            dss.Circuit.SetActiveBus(bus)
            for node,v in zip(dss.Bus.Nodes(),dss.Bus.puVmagAngle()[::2]):
                if node>0: voltages.append({'bus':bus,'phase':node,'pu':v})
    currents=[]
    for e in edges:
        dss.Circuit.SetActiveElement('line.'+e['id'])
        currents.append({'line':e['id'],'max_a':max(dss.CktElement.CurrentsMagAng()[::2])})
    loads=[]
    for bus in restored:
        p=q=0
        for name in groups[bus]['loads']:
            dss.Circuit.SetActiveElement('load.'+name); a,b=power_pair(dss); p+=a; q+=b
        loads.append({'bus':bus,'kw':p,'kvar':q,'weight':groups[bus]['weight']})
    dss.Circuit.SetActiveElement('vsource.source')
    utility_p,utility_q=power_pair(dss)
    losses=dss.Circuit.Losses()
    return {'applied_commands':applied,'utility_kw':-utility_p,'utility_kvar':-utility_q,'converged':dss.Solution.Converged(),'iterations':dss.Solution.Iterations(),'restored':restored,'weighted_value':sum(groups[b]['weight'] for b in restored),'restored_kw':sum(groups[b]['kw'] for b in restored),'generators':actual,'loads':loads,'voltages':voltages,'currents':currents,'loss_kw':losses[0]/1000,'loss_kvar':losses[1]/1000,'edges':edges,'components':components}
