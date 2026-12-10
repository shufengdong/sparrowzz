"""冻结 IEEE123 模型读取和电气验证；不执行优化。"""
import json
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
    dss.Text.Command('edit vsource.source enabled=no')
    dss.Text.Command('batchedit regcontrol..* enabled=no')
    dss.Text.Command('batchedit capacitor..* enabled=no')
    dss.Text.Command('batchedit load..* model=1')
    dss.Text.Command('edit line.sw7 bus2=300')
    dss.Text.Command('edit line.sw8 enabled=no')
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

def power_pair(dss):
    p=dss.CktElement.Powers(); n=dss.CktElement.NumConductors()
    return sum(p[2*i] for i in range(n)),sum(p[2*i+1] for i in range(n))

def simulate(s,mode,values):
    groups,edges,components=topology(s,mode)
    dss=initialize(s)
    live_edges={e['id'] for e in edges}
    live_buses=set().union(*(set(c['buses']) for c in components))
    for name in dss.Transformers.AllNames():
        dss.Transformers.Name(name)
        if not all(canonical(b) in live_buses for b in dss.CktElement.BusNames()):
            dss.Text.Command(f'edit transformer.{name} enabled=no')
    for name in dss.Lines.AllNames():
        if name not in live_edges: dss.Text.Command(f'edit line.{name} enabled=no')
    restored=[]
    for bus,g in groups.items():
        active=values.get('u'+bus,0)>.5
        for name in g['loads']: dss.Text.Command(f'edit load.{name} enabled={"yes" if active else "no"}')
        if active: restored.append(bus)
    roots={c['root'] for c in components}
    for g in s['generators']:
        phases=g['phases']; bus=g['bus']+'.'+'.'.join(str(p) for p in phases)
        if g['id'] in roots:
            dss.Text.Command(f'new vsource.{g["id"]} bus1={bus} phases=3 basekv=4.16 pu=1 r1=0.00001 x1=0.00001 r0=0.00001 x0=0.00001')
        else:
            dss.Text.Command(f'new generator.{g["id"]} bus1={bus} phases={len(phases)} conn=wye kv={4.16 if len(phases)==3 else 2.402} kw={values["p"+g["id"]]} kvar={values["q"+g["id"]]} model=1 vminpu=0.8 vmaxpu=1.2')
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
    return {'mode':mode,'utility_kw':-utility_p,'utility_kvar':-utility_q,'converged':dss.Solution.Converged(),'iterations':dss.Solution.Iterations(),'restored':restored,'weighted_value':sum(groups[b]['weight'] for b in restored),'restored_kw':sum(groups[b]['kw'] for b in restored),'generators':actual,'loads':loads,'voltages':voltages,'currents':currents,'loss_kw':losses[0]/1000,'loss_kvar':losses[1]/1000,'edges':edges,'components':components}
