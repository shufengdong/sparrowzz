"""把冻结的分主体模型组合为 AOE 自主训练及实际回放阶段图。"""
from build_models import BASE, C, ROOT, TRAIN
from tools.aoe_build import Workflow

STRATEGIES = {'deterministic':0, 'stochastic':1, 'centralized':2}


def payment_expression(base, delta, sell):
    return f'(300*max(({base}),0)-({sell})*max(-({base}),0)+300*max(({delta}),0)-({sell})*max(-({delta}),0)+600*abs(({delta})))'


def training():
    w=Workflow(model_id=83011,name='三微网完整训练与价格选择')
    outputs={}
    reset={}
    selected={}
    stage=1
    for mode in ['deterministic','stochastic']:
        candidates=[]
        for candidate,sell in enumerate(C['export_price_candidates_per_mwh']):
            tag=f'{mode}_c{candidate}'
            mg=[]
            for index in [1,2]:
                solver=w.import_solver(ROOT/'aoes'/f'mg{index}_{mode}.csv',f'{tag}_mg{index}',{'sell':str(sell)})
                reset.update({name:'0' for name in solver.variables.values()})
                mg.append(solver.variables)
                s=w.stage(stage,f'{mode}价格{candidate}微网{index}')
                s.solve(solver); s.goto(stage+1); stage+=1
            trades=[f'({m["bp"]}-{m["bm"]})' for m in mg]
            bindings={'mgbase':'+'.join(trades)}
            if mode=='stochastic':
                bindings.update({f'dm{j}':'+'.join(f'({m[f"ip{j}"]}-{m[f"im{j}"]})' for m in mg) for j in range(len(TRAIN))})
            solver=w.import_solver(ROOT/'aoes'/f'dno_{mode}.csv',f'{tag}_dno',bindings)
            reset.update({name:'0' for name in solver.variables.values()})
            d=solver.variables
            cost=f'100*{d["g"]}+280*{d["h"]}-'+ '-'.join(payment_expression(b,'0',str(sell)) for b in trades)
            if mode=='stochastic':
                for j,state in enumerate(TRAIN):
                    settlement='-'.join(payment_expression('0',f'{m[f"ip{j}"]}-{m[f"im{j}"]}',str(sell)) for m in mg)
                    cost+=f'+({state["weight"]})*(250*{d[f"u{j}"]}+50*{d[f"d{j}"]}+880*{d[f"hp{j}"]}+320*{d[f"hm{j}"]}-{settlement})'
            cost_name=f'{tag}_cost'
            w.state(cost_name,0); reset[cost_name]='0'
            s=w.stage(stage,f'{mode}价格{candidate}配电网响应与目标')
            s.solve(solver); s.set({cost_name:cost}); s.goto(stage+1); stage+=1
            plan={'sell':str(sell),'dno_cost':cost_name,'g0':d['g'],'g1':mg[0]['g'],'g2':'0.9','g3':mg[1]['g'],
                  'mg0':trades[0],'mg1':'0','mg2':trades[1],'hv':d['h']}
            candidates.append(plan)
            outputs.update({f'cmd_{tag}_{key}':value for key,value in plan.items()})
        solver=w.import_solver(ROOT/'aoes/upper_price_choice.csv',f'{mode}_price',{f'cost{i}':p['dno_cost'] for i,p in enumerate(candidates)})
        reset.update({name:'0' for name in solver.variables.values()})
        s=w.stage(stage,f'{mode}上层选价与计划选择'); s.solve(solver)
        plan={key:sum_expression(candidates,solver.variables,key) for key in candidates[0]}
        plan['price_candidate_index']='+'.join(f'{i}*{solver.variables[f"z{i}"]}' for i in range(len(candidates)))
        selected[mode]={}
        for key,value in plan.items():
            local=f'{mode}_selected_{key}'
            w.state(local,0); reset[local]='0'; selected[mode][key]=local
        s.set({selected[mode][key]:value for key,value in plan.items()}); s.goto(stage+1); stage+=1
        outputs.update({f'cmd_{mode}_{key}':value for key,value in selected[mode].items()})
    solver=w.import_solver(ROOT/'aoes/central_training.csv','central_training')
    reset.update({name:'0' for name in solver.variables.values()})
    g=solver.variables
    s=w.stage(stage,'集中式随机参照训练'); s.solve(solver); s.goto(stage+1); stage+=1
    central={'sell':selected['stochastic']['sell'],'g0':g['g0'],'g1':g['g1'],'g2':'0.9','g3':g['g2'],
             'mg0':f'{BASE[1]}-{g["g1"]}','mg1':'0','mg2':f'{BASE[2]}-{g["g2"]}','hv':g['h']}
    outputs.update({f'cmd_centralized_{key}':value for key,value in central.items()})
    w.stage(stage,'发布全部冻结第一阶段计划').complete()
    w.write(ROOT/'aoes/training_workflow.csv',outputs=outputs,reset=reset)


def sum_expression(candidates,variables,key):
    return '+'.join(f'{variables[f"z{i}"]}*({plan[key]})' for i,plan in enumerate(candidates))


def replay():
    w=Workflow(model_id=83012,name='三微网统一实际再调度')
    for name in ['delta0','delta1','delta2','mg_delta','g0','g1','g2','g3']:
        w.state(name,0)
    s=w.stage(1,'从实际量测形成净负荷偏差')
    s.set({'delta0':f'load0-renew0-({BASE[0]})','delta1':f'load1-renew1-renew2-({BASE[1]})',
           'delta2':f'load2-renew3-({BASE[2]})'})
    s.goto(2)
    mg=w.import_solver(ROOT/'aoes/mg_evaluate.csv','actual_mg')
    s=w.stage(2,'分主体微网响应',condition='(strategy==0)+(strategy==1)')
    s.solve(mg)
    s.set({'mg_delta':f'{mg.variables["ip1"]}-{mg.variables["im1"]}+{mg.variables["ip2"]}-{mg.variables["im2"]}'})
    s.goto(3)
    central=w.import_solver(ROOT/'aoes/central_evaluate.csv','actual_central',{'delta':'delta0+delta1+delta2'})
    s=w.stage(2,'集中式实际响应',condition='strategy==2')
    s.solve(central)
    s.set({'g0':f'base0+{central.variables["u0"]}-{central.variables["d0"]}',
           'g1':f'base1+{central.variables["u1"]}-{central.variables["d1"]}','g2':'0.9',
           'g3':f'base2+{central.variables["u2"]}-{central.variables["d2"]}'})
    s.complete()
    w.stage(2,'拒绝未知策略编号',condition='(strategy!=0)*(strategy!=1)*(strategy!=2)').abort()
    dno=w.import_solver(ROOT/'aoes/dno_evaluate.csv','actual_dno',{'delta':'delta0+mg_delta'})
    s=w.stage(3,'分主体配电网响应与最终发电命令'); s.solve(dno)
    s.set({'g0':f'base0+{dno.variables["u0"]}-{dno.variables["d0"]}',
           'g1':f'base1+{mg.variables["u1"]}-{mg.variables["d1"]}','g2':'0.9',
           'g3':f'base2+{mg.variables["u2"]}-{mg.variables["d2"]}'})
    s.complete()
    # 所有求解输出也明确复位，重复请求不允许沿用上个场景的解或成形计划。
    reset={name:'0' for name in ['delta0','delta1','delta2','mg_delta','g0','g1','g2','g3']}
    for solver in [mg,central,dno]:
        reset.update({name:'0' for name in solver.variables.values()})
    w.write(ROOT/'aoes/replay_workflow.csv',outputs={f'cmd_g{i}':f'g{i}' for i in range(4)},reset=reset)


if __name__=='__main__':
    training(); replay()
    print('已生成真实 AOE 自主训练和统一再调度工作流。')
