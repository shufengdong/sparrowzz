"""生成由真实AOE MILP执行的下层响应、DNO响应、价格选择和集中式参照。"""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'paper_reproductions'))
from common import write_milp
C=json.loads((ROOT/'inputs/experiment.json').read_text())
TRAIN=json.loads((ROOT/'inputs/training_reduced.json').read_text())
BASE=[C['load_mw'][0]-.3,C['load_mw'][1]-1.2,C['load_mw'][2]-.5]
CAP=[1.2,.3,.3]


def net(state):
    l,r=state['load'],state['renewable']
    return [l[0]-r[0],l[1]-r[1]-r[2],l[2]-r[3]]


class LP:
    def __init__(self):
        self.variables=[]
        self.bounds=[]
        self.constraints=[]
        self.terms=[]
    def var(self,name,cap=20):
        self.variables.append(name)
        self.bounds.append(f'{name}:[3/0/{cap}]')
        return name
    def term(self,c,expr):
        self.terms.append(f'({c})*({expr})')
    def recourse(self,tag,base,cap):
        up=self.var(f'u{tag}',cap)
        dn=self.var(f'd{tag}',cap)
        self.constraints += [f'{base}+{up}-{dn}>=0',f'{base}+{up}-{dn}<={cap}']
        return up,dn
    def write(self,name,outputs=None):
        write_milp(ROOT/'aoes'/f'{name}.csv',self.variables,'min('+ '+'.join(self.terms)+')',self.constraints,self.bounds,outputs,model_id=83001)


def mg_training(mode):
    states=TRAIN if mode=='stochastic' else []
    for index in [1,2]:
        lp=LP()
        g=lp.var('g',.3)
        bp=lp.var('bp')
        bm=lp.var('bm')
        lp.constraints.append(f'{g}+{bp}-{bm}=={BASE[index]}')
        lp.term(100,g)
        lp.term(300,bp)
        lp.term('-sell',bm)
        for j,state in enumerate(states):
            up,dn=lp.recourse(str(j),g,.3)
            ip,im=lp.var(f'ip{j}'),lp.var(f'im{j}')
            delta=net(state)[index]-BASE[index]
            lp.constraints.append(f'{up}-{dn}+{ip}-{im}=={delta}')
            w=state['weight']
            lp.term(w,f'250*{up}+50*{dn}+900*{ip}+(600-sell)*{im}')
        lp.write(f'mg{index}_{mode}')


def dno_training(mode):
    states=TRAIN if mode=='stochastic' else []
    lp=LP()
    g,h=lp.var('g',1.2),lp.var('h')
    lp.constraints.append(f'{g}+{h}=={BASE[0]}+mgbase')
    lp.term(100,g)
    lp.term(280,h)
    for j,state in enumerate(states):
        up,dn=lp.recourse(str(j),g,1.2)
        hp,hm=lp.var(f'hp{j}'),lp.var(f'hm{j}')
        delta=net(state)[0]-BASE[0]
        lp.constraints.append(f'{up}-{dn}+{hp}-{hm}=={delta}+dm{j}')
        lp.term(state['weight'],f'250*{up}+50*{dn}+880*{hp}+320*{hm}')
    lp.write(f'dno_{mode}')


def central_training():
    lp=LP()
    gs=[lp.var(f'g{i}',CAP[i]) for i in range(3)]
    h=lp.var('h')
    lp.constraints.append('+'.join(gs+[h])+f'=={sum(BASE)}')
    lp.term(100,'+'.join(gs))
    lp.term(280,h)
    for j,state in enumerate(TRAIN):
        us,ds=[],[]
        for i in range(3):
            up,dn=lp.recourse(f'{i}s{j}',gs[i],CAP[i])
            us.append(up)
            ds.append(dn)
            lp.term(state['weight'],f'250*{up}+50*{dn}')
        hp,hm=lp.var(f'hp{j}'),lp.var(f'hm{j}')
        lp.constraints.append('+'.join(us)+f'+{hp}-'+ '-'.join(ds)+f'-{hm}=={sum(net(state))-sum(BASE)}')
        lp.term(state['weight'],f'880*{hp}+320*{hm}')
    lp.write('central_training')


def evaluation():
    lp=LP()
    for i in [1,2]:
        up,dn=lp.recourse(str(i),f'base{i}',.3)
        ip,im=lp.var(f'ip{i}'),lp.var(f'im{i}')
        lp.constraints.append(f'{up}-{dn}+{ip}-{im}==delta{i}')
        lp.term(1,f'250*{up}+50*{dn}+900*{ip}+(600-sell)*{im}')
    lp.write('mg_evaluate')
    lp=LP()
    up,dn=lp.recourse('0','base0',1.2)
    hp,hm=lp.var('hp'),lp.var('hm')
    lp.constraints.append(f'{up}-{dn}+{hp}-{hm}==delta')
    lp.term(1,f'250*{up}+50*{dn}+880*{hp}+320*{hm}')
    lp.write('dno_evaluate')
    lp=LP()
    us,ds=[],[]
    for i in range(3):
        up,dn=lp.recourse(str(i),f'base{i}',CAP[i])
        us.append(up)
        ds.append(dn)
        lp.term(1,f'250*{up}+50*{dn}')
    hp,hm=lp.var('hp'),lp.var('hm')
    lp.constraints.append('+'.join(us)+f'+{hp}-'+'-'.join(ds)+f'-{hm}==delta')
    lp.term(1,f'880*{hp}+320*{hm}')
    lp.write('central_evaluate')
    lp=LP()
    for j in range(len(C['export_price_candidates_per_mwh'])):
        lp.variables.append(f'z{j}')
        lp.bounds.append(f'z{j}:1')
        lp.term(f'cost{j}',f'z{j}')
    lp.constraints.append('+'.join(lp.variables)+'==1')
    outputs={'cmd_index':'+'.join(f'{i}*z{i}' for i in range(len(lp.variables)))}
    lp.write('upper_price_choice',outputs)


def dss_model():
    n=json.loads((ROOT/'inputs/network.json').read_text())
    rows=['! 线路来源和近似范围见SOURCES.md；三相平衡恒功率负荷。','clear','new circuit.ieee33 basekv=12.66 pu=1.04 phases=3 bus1=b1 mvasc3=100000 mvasc1=100000','set defaultbasefrequency=60']
    for line in n['lines']:
        a,b,r,x=line['from'],line['to'],line['r_ohm'],line['x_ohm']
        rows.append(f'new line.l{a}_{b} bus1=b{a} bus2=b{b} phases=3 r1={r} x1={x} r0={r} x0={x} c1=0 c0=0 length=1 units=km')
    zbase=12.66**2/10
    for a,b in n['mg_branches']:
        r,x=n['mg_r_pu']*zbase,n['mg_x_pu']*zbase
        rows.append(f'new line.l{a}_{b} bus1=b{a} bus2=b{b} phases=3 r1={r} x1={x} r0={r} x0={x} c1=0 c0=0 length=1 units=km')
    for load in n['loads']:
        if load['kw']:
            rows.append(f"new load.ld{load['bus']} bus1=b{load['bus']} phases=3 conn=wye kv=12.66 kw={load['kw']} kvar={load['kvar']} model=1 vminpu=.5")
    mg=[([34,35,37,38,39,40],1200,720),([42,43,44,45,46,47],900,600),([48,49,50,51,52,53],720,480)]
    for buses,p,q in mg:
        for b in buses:
            rows.append(f'new load.ld{b} bus1=b{b} phases=3 conn=wye kv=12.66 kw={p/6} kvar={q/6} model=1 vminpu=.5')
    for b,p,q in [(2,300,300),(7,300,300),(19,300,300),(26,300,300),(39,300,300),(42,300,200),(45,300,200),(47,300,200),(52,300,300),(10,300,0),(35,600,0),(36,600,0),(49,500,0)]:
        rows.append(f'new generator.g{b} bus1=b{b} phases=3 conn=wye kv=12.66 kw={p} kvar={q} kva=900 model=1 vminpu=.5')
    rows+=['set voltagebases=[12.66]','calcvoltagebases','set tolerance=1e-10','set maxiterations=100','set maxcontroliter=100','solve']
    (ROOT/'model/Master.dss').write_text('\n'.join(rows)+'\n')


if __name__=='__main__':
    for mode in ['deterministic','stochastic']:
        mg_training(mode)
        dno_training(mode)
    central_training()
    evaluation()
    dss_model()
    from build_workflows import training, replay
    training(); replay()
    print('已生成AOE分主体求解模型和53节点OpenDSS网络。')
