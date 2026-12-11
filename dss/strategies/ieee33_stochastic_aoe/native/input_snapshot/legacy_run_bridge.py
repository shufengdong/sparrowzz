"""AOE 自主训练和实际再调度；Python 仅回放共同场景、物理与验收。"""
import argparse
import json
import shutil
from pathlib import Path
import sys
import time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'paper_reproductions'))
from common import AoeClient,load_dss,sha256
from build_models import BASE,TRAIN,C,net
from verify import check
FORECAST={'id':-1,'load':C['load_mw'],'renewable':C['forecast_mw']}


def payment(base,delta,sell):
    return 300*max(base,0)-sell*max(-base,0)+300*max(delta,0)-sell*max(-delta,0)+600*abs(delta)


class Experiment:
    def __init__(self,client,out):
        self.client=client
        self.audit=(out/'aoe_audit.jsonl').open('w')
        self.counter=0
        self.solver_counter=0
        self.models=out/'input_snapshot/aoes'
    def workflow(self,name,inputs,label):
        try:
            response=self.client.run_workflow(self.models/f'{name}.csv',inputs)
        except RuntimeError as error:
            response=getattr(error,'response',{'ok':False,'error':str(error)})
            self.audit.write(json.dumps({'sequence':self.counter,'label':label,'model':name,'inputs':inputs,'response':response},ensure_ascii=False)+'\n')
            self.audit.flush()
            self.counter+=1
            raise
        self.audit.write(json.dumps({'sequence':self.counter,'label':label,'model':name,'inputs':inputs,'response':response},ensure_ascii=False)+'\n')
        self.audit.flush()
        self.counter+=1
        self.solver_counter+=len(response['solvers'])
        return response['commands']
    def training(self):
        commands=self.workflow('training_workflow',{},'training')
        def plan(prefix):
            result={'sell':commands[f'cmd_{prefix}_sell'],
                    'g_base':[commands[f'cmd_{prefix}_g{i}'] for i in range(4)],
                    'mg_base':[commands[f'cmd_{prefix}_mg{i}'] for i in range(3)],
                    'hv_base_linear_mw':commands[f'cmd_{prefix}_hv']}
            return result
        schedules={mode:plan(mode) for mode in ['deterministic','stochastic','centralized']}
        candidates={}
        for mode in ['deterministic','stochastic']:
            schedules[mode]['price_candidate_index']=round(commands[f'cmd_{mode}_price_candidate_index'])
            candidates[mode]=[]
            for index in range(len(C['export_price_candidates_per_mwh'])):
                candidate=plan(f'{mode}_c{index}')
                candidate['dno_cost']=commands[f'cmd_{mode}_c{index}_dno_cost']
                candidates[mode].append(candidate)
        return schedules,candidates
    def recourse(self,strategy,schedule,state):
        inputs={'strategy':{'deterministic':0,'stochastic':1,'centralized':2}[strategy],
                'base0':schedule['g_base'][0],'base1':schedule['g_base'][1],'base2':schedule['g_base'][3],
                'sell':schedule['sell']}
        inputs.update({f'load{i}':value for i,value in enumerate(state['load'])})
        inputs.update({f'renew{i}':value for i,value in enumerate(state['renewable'])})
        commands=self.workflow('replay_workflow',inputs,f'{strategy}/actual/{state["id"]}')
        return [commands[f'cmd_g{i}'] for i in range(4)]



class Physics:
    def __init__(self,model_root=ROOT):
        self.dss=load_dss()
        self.dss.Text.Command(f'compile [{model_root/"model/Master.dss"}]')
        self.network=json.loads((model_root/'inputs/network.json').read_text())
        self.base_load=[x for x in self.network['loads'] if x['kw']]
        self.groups=[([34,35,37,38,39,40],1,1200,720),([48,49,50,51,52,53],2,720,480)]
    def solve(self,state,g):
        d=self.dss
        ratio=state['load'][0]/C['load_mw'][0]
        for load in self.base_load:
            d.Loads.Name(f'ld{load["bus"]}')
            d.Loads.kW(load['kw']*ratio)
            d.Loads.kvar(load['kvar']*ratio)
        for buses,index,p,q in self.groups:
            scale=state['load'][index]/C['load_mw'][index]
            for bus in buses:
                d.Loads.Name(f'ld{bus}')
                d.Loads.kW(p/6*scale)
                d.Loads.kvar(q/6*scale)
        for bus in [2,7,19,26]:
            d.Generators.Name(f'g{bus}')
            d.Generators.kW(1000*g[0]/4)
        for bus,p in [(39,g[1]),(52,g[3]),*zip([10,35,36,49],state['renewable'])]:
            d.Generators.Name(f'g{bus}')
            d.Generators.kW(1000*p)
        d.Solution.Solve()
        volts=d.Circuit.AllBusMagPu()
        losses=d.Circuit.Losses()
        power=d.Circuit.TotalPower()
        if not d.Solution.Converged():
            raise RuntimeError('OpenDSS不收敛')
        return {'converged':bool(d.Solution.Converged()),'vmin':min(volts),'vmax':max(volts),'loss_mw':losses[0]/1e6,'hv_mw':-power[0]/1000,'hv_mvar':-power[1]/1000,'bus_count':d.Circuit.NumBuses(),'line_count':d.Lines.Count()}


def run(args):
    global C,BASE,TRAIN,FORECAST
    args.output=args.output.resolve()
    args.aoe_bin=args.aoe_bin.resolve()
    if args.output.exists() and any(args.output.iterdir()):
        raise SystemExit('输出目录非空，拒绝覆盖。')
    args.output.mkdir(parents=True,exist_ok=True)
    files=sorted((ROOT/'inputs').glob('*.json'))+sorted((ROOT/'aoes').glob('*.csv'))+sorted((ROOT/'aoes').glob('*.points.json'))+sorted((ROOT/'aoes').glob('*.workflow.json'))+sorted(ROOT.glob('*.py'))+[ROOT/'model/Master.dss']
    hashes={str(p.relative_to(ROOT)):sha256(p) for p in files}
    runtime_files=[ROOT.parent/'paper_reproductions'/name for name in ['common.py','workflow.py']]
    runtime_hashes={path.name:sha256(path) for path in runtime_files}
    binary_hash=sha256(args.aoe_bin)
    snapshot=args.output/'input_snapshot'
    for source in files:
        target=snapshot/source.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
    (snapshot/'runtime').mkdir(exist_ok=True)
    for source in runtime_files:
        shutil.copyfile(source,snapshot/'runtime'/source.name)
    if any(sha256(snapshot/name)!=digest for name,digest in hashes.items()) or any(sha256(snapshot/'runtime'/name)!=digest for name,digest in runtime_hashes.items()):
        raise RuntimeError('复制冻结输入时检测到变化')
    manifest={'split':args.split,'created_unix_seconds':time.time(),'input_hashes':hashes,'aoe_binary_sha256':binary_hash,'runtime_hashes':runtime_hashes}
    (args.output/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    C=json.loads((snapshot/'inputs/experiment.json').read_text())
    TRAIN=json.loads((snapshot/'inputs/training_reduced.json').read_text())
    BASE=[C['load_mw'][0]-.3,C['load_mw'][1]-1.2,C['load_mw'][2]-.5]
    FORECAST={'id':-1,'load':C['load_mw'],'renewable':C['forecast_mw']}
    states=json.loads((snapshot/'inputs'/f'{args.split}.json').read_text())
    physics=Physics(snapshot)
    started=time.time()
    with AoeClient(args.aoe_bin) as client:
        exp=Experiment(client,args.output)
        schedules,candidates=exp.training()
        for schedule in schedules.values():
            schedule['base_physical']=physics.solve(FORECAST,schedule['g_base'])
        (args.output/'schedules.json').write_text(json.dumps({'selected':schedules,'candidates':candidates},ensure_ascii=False,indent=2)+'\n')
        metrics={}
        with (args.output/'dispatch.jsonl').open('w') as stream:
            for strategy,schedule in schedules.items():
                sums={'total_cost':0,'redispatch_cost':0,'mt_redispatch_cost':0,'balancing_cost':0,'profit':[0,0,0,0],'vmin':2,'vmax':0,'loss_mw':0}
                for state in states:
                    g=exp.recourse(strategy,schedule,state)
                    base=schedule['g_base']
                    physical=physics.solve(state,g)
                    l,r=state['load'],state['renewable']
                    trades=[l[1]-r[1]-r[2]-g[1],0,l[2]-r[3]-g[3]]
                    payments=[payment(b,a-b,schedule['sell']) for a,b in zip(trades,schedule['mg_base'])]
                    moves=[150*abs(x-y) for x,y in zip(g,base)]
                    imbalance=600*abs(physical['hv_mw']-schedule['base_physical']['hv_mw'])
                    costs=[100*x+move for x,move in zip(g,moves)]
                    profit=[300*l[0]-costs[0]-280*physical['hv_mw']-imbalance+sum(payments),200*l[1]-costs[1]-payments[0],180-costs[2],200*l[2]-costs[3]-payments[2]]
                    total=sum(costs)+280*physical['hv_mw']+imbalance
                    redispatch=sum(moves)+imbalance
                    row={'strategy':strategy,'state':state,'g_base':base,'g_actual':g,'mg_exchange':trades,'mg_payment':payments,'sell_price':schedule['sell'],'hv_linear_mw':sum(net(state))-g[0]-g[1]-g[3],'hv_base_physical_mw':schedule['base_physical']['hv_mw'],'physical':physical,'total_cost':total,'redispatch_cost':redispatch,'mt_redispatch_cost':sum(moves),'balancing_cost':imbalance,'profit':profit}
                    stream.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n')
                    for key in ['total_cost','redispatch_cost','mt_redispatch_cost','balancing_cost']:
                        sums[key]+=row[key]
                    sums['profit']=[a+b for a,b in zip(sums['profit'],profit)]
                    sums['vmin']=min(sums['vmin'],physical['vmin'])
                    sums['vmax']=max(sums['vmax'],physical['vmax'])
                    sums['loss_mw']+=physical['loss_mw']
                metrics[strategy]={k:(v if k in ['vmin','vmax'] else [x/len(states) for x in v] if isinstance(v,list) else v/len(states)) for k,v in sums.items()}
                print(strategy,json.dumps(metrics[strategy],ensure_ascii=False),flush=True)
        exp.audit.close()
    if any(sha256(ROOT/name)!=digest or sha256(snapshot/name)!=digest for name,digest in hashes.items()) or sha256(args.aoe_bin)!=binary_hash or any(sha256(path)!=runtime_hashes[path.name] or sha256(snapshot/'runtime'/path.name)!=runtime_hashes[path.name] for path in runtime_files):
        raise RuntimeError('运行期间输入、求解模型或AOE可执行文件变化')
    report={'split':args.split,'scenario_count':len(states),'input_hashes':hashes,'aoe_binary_sha256':binary_hash,'metrics':metrics,'aoe_calls':exp.solver_counter,'workflow_requests':exp.counter,'runtime_hashes':runtime_hashes,'elapsed_seconds':time.time()-started,'settlement':'统一实际负荷、实际MT燃料、150美元/MWh MT移动成本、280美元/MWh含交流损耗HV购电、600美元/MWh实际HV偏差费用；内部MG交易抵消。'}
    (args.output/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    check(args.output)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--aoe-bin',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--split',choices=['development','validation'],default='validation')
    run(parser.parse_args())
