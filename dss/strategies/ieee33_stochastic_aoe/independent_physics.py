"""用独立的平衡三相前推回代核对OpenDSS交流潮流，不参与调度。"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NETWORK=json.loads((ROOT/'inputs/network.json').read_text())
ZBASE=12.66**2/10
BRANCHES=[(r['from'],r['to'],complex(r['r_ohm'],r['x_ohm'])/ZBASE) for r in NETWORK['lines']]
BRANCHES += [(a,b,complex(.006,.01)) for a,b in NETWORK['mg_branches']]


def solve(state,generation):
    # 按三相总功率与线电压定义标幺值，正值表示负荷消耗。
    demand=[0j]*54
    for load in NETWORK['loads']:
        demand[load['bus']]=complex(load['kw'],load['kvar'])/10000*(state['load'][0]/3.715)
    for buses,p,q in [([34,35,37,38,39,40],state['load'][1],.72*state['load'][1]/1.2),([42,43,44,45,46,47],.9,.6),([48,49,50,51,52,53],state['load'][2],.48*state['load'][2]/.72)]:
        for b in buses:
            demand[b]=complex(p,q)/60
    for b in [2,7,19,26]:
        demand[b]-=complex(generation[0]/4,generation[0]/4)/10
    for b,p,q in [(39,generation[1],generation[1]),(42,.3,.2),(45,.3,.2),(47,.3,.2),(52,generation[3],generation[3])]:
        demand[b]-=complex(p,q)/10
    for b,p in zip([10,35,36,49],state['renewable']):
        demand[b]-=p/10
    voltage=[1.04+0j]*54
    for iteration in range(100):
        current=[(s/v).conjugate() for s,v in zip(demand,voltage)]
        for a,b,z in reversed(BRANCHES):
            current[a]+=current[b]
        updated=voltage[:]
        for a,b,z in BRANCHES:
            updated[b]=updated[a]-z*current[b]
        error=max(abs(a-b) for a,b in zip(voltage,updated))
        voltage=updated
        if error<1e-11:
            break
    else:
        raise RuntimeError('独立前推回代不收敛')
    loss=sum(abs(current[b])**2*z.real*10 for a,b,z in BRANCHES)
    hv=(voltage[1]*current[1].conjugate()).real*10
    return {'hv_mw':hv,'loss_mw':loss,'vmin':min(abs(x) for x in voltage[1:]),'vmax':max(abs(x) for x in voltage[1:])}
