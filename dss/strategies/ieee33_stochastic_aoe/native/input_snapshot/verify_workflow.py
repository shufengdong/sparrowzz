"""独立核对自主工作流，并把真实动作投影到既有数学验收的逐求解视图。"""
import csv
import json
import math


def action_values(response, errors):
    workflow=response.get('workflow',{})
    trace=workflow.get('trace',[])
    if workflow.get('status')!=1 or workflow.get('scans')!=len(trace) or not trace:
        errors.append('AOE工作流没有完整完成证据')
    values={}; solvers=[]
    for index,item in enumerate(trace):
        if item.get('error'):
            errors.append('无回退的随机调度出现失败扫描')
            continue
        for action in item.get('actions',[]):
            result=action[2] if isinstance(action,list) else action.get('result',action)
            values.update(result.get('num_result',{}))
        solvers.extend(item.get('solvers',[]))
        if len(item.get('solvers',[]))>1:
            errors.append('单扫描执行了多个业务求解阶段')
        if index<len(trace)-1 and item.get('commands',{}).get('cmd_wf_status')!=0:
            errors.append('工作流提前完成或继续执行已完成请求')
    if values!=response.get('values') or solvers!=response.get('solvers'):
        errors.append('AOE汇总结果与逐扫描动作证据不一致')
    if trace and trace[-1].get('commands')!=response.get('commands'):
        errors.append('AOE最终命令与终结扫描发布不一致')
    if response.get('commands',{}).get('cmd_wf_status')!=1:
        errors.append('缺少AOE终结发布')
    if not trace or trace[0].get('reset') not in [True,1] or any(item.get('reset') for item in trace[1:]):
        errors.append('AOE请求复位协议不正确')
    return values,solvers


def solver_view(root, name, prefix, inputs, values, solver, errors, tolerance):
    with (root/'aoes'/f'{name}.csv').open() as stream:
        rows=list(csv.reader(stream))
    definition=next(row[5] for row in rows if len(row)>5 and row[4]=='MILP')
    fragments=[part.strip() for part in definition.split(';') if part.strip()]
    bounds=fragments[-1].split(',')
    names=[bound.split(':')[0] for bound in bounds]
    result={key:values.get(f'{prefix}_{key}',float('nan')) for key in names}
    if any(not math.isfinite(value) for value in result.values()):
        errors.append('缺少命名空间求解变量')
        return result
    context=dict(inputs); context.update(result)
    def evaluate(expression):
        return eval(expression,{'__builtins__':{}},context)
    objective=evaluate(fragments[0][4:-1])
    if abs(objective-solver['objective'])>max(tolerance,abs(objective)*1e-8):
        errors.append('自主工作流改变原始MILP目标或参数')
    for constraint in fragments[1:-1]:
        relation=next(token for token in ['==','<=','>='] if token in constraint)
        left,right=constraint.split(relation)
        residual=evaluate(left)-evaluate(right)
        violation=abs(residual) if relation=='==' else max(0,residual) if relation=='<=' else max(0,-residual)
        if violation>tolerance:
            errors.append('自主工作流违反原始MILP约束')
    for bound in bounds:
        key,definition=bound.split(':')
        value=result[key]
        if definition=='1':
            valid=-tolerance<=value<=1+tolerance and min(abs(value),abs(value-1))<=tolerance
        else:
            kind,lower,upper=definition.strip('[]').split('/')
            valid=evaluate(lower)-tolerance<=value<=evaluate(upper)+tolerance
        if not valid:
            errors.append('自主工作流违反原始MILP边界')
    return result


def expand_audit(output, audit, schedules, rows, config, errors):
    """只在独立验收中重算，不参与任何实际命令生成或执行。"""
    root=output/'input_snapshot'
    training=json.loads((root/'inputs/training_reduced.json').read_text())
    base=[config['load_mw'][0]-.3,config['load_mw'][1]-1.2,config['load_mw'][2]-.5]
    tolerance=config['feasibility_tolerance']
    projected=[]
    response=audit[0]['response']
    values,solvers=action_values(response,errors)
    if audit[0]['label']!='training' or audit[0]['model']!='training_workflow' or len(solvers)!=21:
        errors.append('训练未由一个AOE工作流完成21次真实MILP')
        return []
    index=0
    def project(name,prefix,inputs,label,source,solver):
        solution=solver_view(root,name,prefix,inputs,source,solver,errors,tolerance)
        commands={f'cmd_{key}':value for key,value in solution.items()}
        if name=='upper_price_choice':
            commands={'cmd_index':sum(i*solution[f'z{i}'] for i in range(len(config['export_price_candidates_per_mwh'])))}
        projected.append({'label':label,'model':name,'response':{'ok':True,'values':solution,'commands':commands,'solvers':[solver]}})
        return solution
    def payment(base_value,delta,sell):
        return 300*max(base_value,0)-sell*max(-base_value,0)+300*max(delta,0)-sell*max(-delta,0)+600*abs(delta)
    for mode in ['deterministic','stochastic']:
        costs=[]; plans=[]
        for candidate,sell in enumerate(config['export_price_candidates_per_mwh']):
            tag=f'{mode}_c{candidate}'
            mg=[]
            for i in [1,2]:
                mg.append(project(f'mg{i}_{mode}',f'{tag}_mg{i}',{'sell':sell},f'{mode}/sell={sell}/mg{i}',values,solvers[index])); index+=1
            trades=[m['bp']-m['bm'] for m in mg]
            inputs={'mgbase':sum(trades)}
            if mode=='stochastic':
                inputs.update({f'dm{j}':sum(m[f'ip{j}']-m[f'im{j}'] for m in mg) for j in range(len(training))})
            dno=project(f'dno_{mode}',f'{tag}_dno',inputs,f'{mode}/sell={sell}/dno',values,solvers[index]); index+=1
            cost=100*dno['g']+280*dno['h']-sum(payment(b,0,sell) for b in trades)
            if mode=='stochastic':
                for j,state in enumerate(training):
                    cost+=state['weight']*(250*dno[f'u{j}']+50*dno[f'd{j}']+880*dno[f'hp{j}']+320*dno[f'hm{j}']-sum(payment(0,m[f'ip{j}']-m[f'im{j}'],sell) for m in mg))
            plan={'sell':sell,'dno_cost':cost,'g0':dno['g'],'g1':mg[0]['g'],'g2':.9,'g3':mg[1]['g'],
                  'mg0':trades[0],'mg1':0,'mg2':trades[1],'hv':dno['h']}
            plans.append(plan); costs.append(cost)
            for key,value in plan.items():
                if abs(response['commands'].get(f'cmd_{tag}_{key}',float('inf'))-value)>tolerance:
                    errors.append('候选交易成本或计划未绑定真实求解动作')
        z=project('upper_price_choice',f'{mode}_price',{f'cost{i}':value for i,value in enumerate(costs)},f'{mode}/upper_price_choice',values,solvers[index]); index+=1
        for key in plans[0]:
            selected=sum(z[f'z{i}']*plan[key] for i,plan in enumerate(plans))
            if abs(response['commands'].get(f'cmd_{mode}_{key}',float('inf'))-selected)>tolerance:
                errors.append('AOE未按选价变量发布所选第一阶段计划')
    central=project('central_training','central_training',{},'centralized/training',values,solvers[index])
    central_expected={'sell':response['commands']['cmd_stochastic_sell'],'g0':central['g0'],'g1':central['g1'],'g2':.9,'g3':central['g2'],
                      'mg0':base[1]-central['g1'],'mg1':0,'mg2':base[2]-central['g2'],'hv':central['h']}
    for key,value in central_expected.items():
        if abs(response['commands'].get(f'cmd_centralized_{key}',float('inf'))-value)>tolerance:
            errors.append('集中式基准计划或统一交易价格未绑定AOE训练结果')
    for strategy,schedule in schedules.items():
        expected={'sell':schedule['sell'],'hv':schedule['hv_base_linear_mw']}
        expected.update({f'g{i}':value for i,value in enumerate(schedule['g_base'])})
        expected.update({f'mg{i}':value for i,value in enumerate(schedule['mg_base'])})
        if strategy!='centralized': expected['price_candidate_index']=schedule['price_candidate_index']
        for key,value in expected.items():
            if abs(response['commands'].get(f'cmd_{strategy}_{key}',float('inf'))-value)>tolerance:
                errors.append('第一阶段计划未直接消费AOE发布命令')
    by_label={item['label']:item for item in audit[1:]}
    if len(by_label)!=len(rows) or len(audit)!=len(rows)+1:
        errors.append('每个策略场景必须只有一个独立工作流请求')
    for row in rows:
        strategy=row['strategy']; prefix=f'{strategy}/actual/{row["state"]["id"]}'
        item=by_label.get(prefix)
        if not item:
            errors.append('缺少实际场景工作流'); continue
        values,solvers=action_values(item['response'],errors)
        b=row['g_base']; state=row['state']
        expected={'strategy':{'deterministic':0,'stochastic':1,'centralized':2}[strategy],
                  'base0':b[0],'base1':b[1],'base2':b[3],'sell':row['sell_price']}
        expected.update({f'load{i}':value for i,value in enumerate(state['load'])})
        expected.update({f'renew{i}':value for i,value in enumerate(state['renewable'])})
        if item['model']!='replay_workflow' or item['inputs']!=expected:
            errors.append('回放未向统一AOE传递原始共同状态与冻结计划')
        net=[state['load'][0]-state['renewable'][0],state['load'][1]-state['renewable'][1]-state['renewable'][2],state['load'][2]-state['renewable'][3]]
        delta=[a-b for a,b in zip(net,base)]
        if len(solvers)!=(1 if strategy=='centralized' else 2):
            errors.append('实际场景AOE求解分支或次数错误'); continue
        if strategy=='centralized':
            project('central_evaluate','actual_central',{'base0':b[0],'base1':b[1],'base2':b[3],'delta':sum(delta)},prefix,values,solvers[0])
        else:
            m=project('mg_evaluate','actual_mg',{'base1':b[1],'base2':b[3],'delta1':delta[1],'delta2':delta[2],'sell':row['sell_price']},prefix+'/mg',values,solvers[0])
            dm=m['ip1']-m['im1']+m['ip2']-m['im2']
            project('dno_evaluate','actual_dno',{'base0':b[0],'delta':delta[0]+dm},prefix+'/dno',values,solvers[1])
        for i,value in enumerate(row['g_actual']):
            if abs(item['response']['commands'].get(f'cmd_g{i}',float('inf'))-value)>tolerance:
                errors.append('最终发电设点未直接消费AOE发布命令')
    return projected
