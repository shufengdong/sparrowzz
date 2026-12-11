#!/usr/bin/env python3
"""独立读取原生CLI证据，重建原调度验收并以OpenDSS核对最终物理计划。"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import tempfile

from acceptance import check_dispatch, check_workflow_audit, command_dispatch, require
from generate_native import extra_exports

ROOT = Path(__file__).resolve().parent
csv.field_size_limit(1_000_000_000)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def check_adapter(original, native):
    """独立核对只追加端口exports，原控制图、求解器和物理参数逐字保留。"""
    cfg = json.loads((original/'input.json').read_text())
    exports = extra_exports(cfg)
    with (original/'aoes/control.csv').open(newline='') as stream:
        expected = list(csv.reader(stream))
    expected[-1][6] += ';'+';'.join(f'{name}:{value}' for name,value in exports.items())
    with (native/'control.csv').open(newline='') as stream:
        actual = list(csv.reader(stream))
    require(actual==expected,'原生控制图改变了原模型或实际端口表达式')
    points = json.loads((original/'aoes/control.points.json').read_text())
    points['outputs'].extend(exports)
    require(json.loads((native/'control.points.json').read_text())==points,'原生发布点清单与原模型不一致')
    physical = (original/'decc.dss').read_text().splitlines()
    omitted = ['set controlmode=off','set maxiterations=100','set tolerance=0.0000000001']
    require(physical[-3:]==omitted,'静态投影原始运行设置改变')
    require((native/'network.dss').read_text()=='\n'.join(physical[:-3])+'\n','原生静态投影修改物理参数')


def check_identity(path):
    identity = json.loads((path/'model/identity.json').read_text())
    require((path/'cli.exit-code').read_text().strip()=='0','原生CLI未成功，不能验收')
    for name,value in identity['original'].items():
        require(sha(path/name)==value and sha(ROOT/name)==value,f'冻结原输入身份不符：{name}')
    for name,value in identity['original_aoes'].items():
        require(sha(path/'aoes'/name)==value and sha(ROOT/'aoes'/name)==value,f'冻结原AOE身份不符：{name}')
    for name,value in identity['native'].items():
        require(sha(path/'model'/name)==value and sha(ROOT/'native'/name)==value,f'运行原生适配身份不符：{name}')
    shared = {'aoe_build.py':ROOT.parents[1]/'tools/aoe_build.py',
              'paper_support.py':ROOT.parent/'paper_reproductions/common.py'}
    seen = set()
    for line in (path/'code.sha256').read_text().splitlines():
        value,name = line.split('  ',1)
        basename = Path(name).name
        source = shared.get(basename,ROOT/basename)
        seen.add(basename)
        require(sha(path/name)==value and sha(source)==value,f'运行/验收代码身份不符：{name}')
    require(set(shared).issubset(seen),'缺少共享离线生成与验收支持源身份')
    value,name = (path/'tensoreval.sha256').read_text().strip().split('  ',1)
    require(sha(Path(name))==value,'原生可执行文件已改变')
    lock = json.loads((path/'validation-lock.json').read_text())
    require(lock['input_sha256']==sha(path/'input.json') and lock['dss_sha256']==sha(path/'decc.dss'),'原输入偏离预先冻结锁')
    for name,value in lock['aoe_model_sha256'].items():
        require(sha(path/'aoes'/name)==value,f'原数学模型偏离冻结锁：{name}')
    check_adapter(path,path/'model')
    return identity


def number(value):
    result = float(value)
    require(math.isfinite(result),'结果含非有限电气量')
    return result


def check_ports(rows,commands,method,time):
    require(len(rows)==11,'每个快照必须实际应用十个净PQ字段和一个参考源位置')
    actual = {(row['table'],row['element'],row['column']):row for row in rows}
    require(len(actual)==11,'物理应用端口重复')
    prefix = 'central_' if method=='central' else ''
    for bus in range(2,7):
        for column,source,value in [('p_nom',f'cmd_{prefix}p{bus}_{time}',None),('q_nom','zero_var',0.)]:
            row = actual[('load',f'net{bus}',column)]
            if value is None:
                value = -1000*commands[source]/3
            require(row['source']==source and int(row['index'])==-1,'实际物理端口来源或逐相索引不符')
            applied = json.loads(row['applied_json'])
            require(isinstance(applied,list) and len(applied)==3,'物理端口必须为三相')
            require(all(abs(number(item)-value)<1e-7 for item in applied),'实际负荷铭牌未绑定最终命令')
    row = actual[('voltage_source','source','bus')]
    require(row['source']=='source_bus' and json.loads(row['applied_json'])==f"b{int(commands['cmd_reference_bus'])}",'离网参考源未来自AOE实际命令')


def aggregate_physical(frames,identity,plan,mode):
    rows = {name:[row for row in records if row['request_id']==identity] for name,records in frames.items()}
    voltage = rows['voltage']
    require(len(voltage)==18 and {row['bus'].lower() for row in voltage}=={f'b{bus}' for bus in range(1,7)},'母线/带电相集合不完整')
    volts = [number(row['v_mag'])/(480/math.sqrt(3)) for row in voltage]
    branches = rows['branches']
    require(len(branches)==15 and {row['element'].lower() for row in branches}=={f'l{line}' for line in range(1,6)},'物理线路集合不完整')
    current = max(number(row[name]) for row in branches for name in ['i_from_mag','i_to_mag'])
    loss = sum(number(row['p_loss']) for row in branches)/1000
    sources = rows['sources']
    require(len(sources)==3 and all(row['bus'].lower()==('b2' if mode=='island' else 'b1') for row in sources),'实际参考源母线或相数错误')
    slack = -sum(number(row['p']) for row in sources)/1000
    reactive = -sum(number(row['q']) for row in sources)/1000
    summary = rows['summary']
    require(len(summary)==1 and summary[0]['converged'].lower()=='true','PSA物理未收敛')
    require(abs(number(summary[0]['p_loss'])/1000-loss)<1e-6,'summary损耗与逐相原始电气表不符')
    for name,expected in [('hv_p_w',1000*slack),('hv_q_var',1000*reactive),('vmin_pu',min(volts)),('vmax_pu',max(volts))]:
        require(abs(number(summary[0][name])-expected)<1e-6,'summary与本次原生原始电气表不符：'+name)
    hour = int(identity.rsplit('_',1)[1])
    loads = rows['loads']
    require(len(loads)==5 and {row['load'].lower() for row in loads}=={f'net{bus}' for bus in range(2,7)},'实际负荷集合不完整')
    for row in loads:
        bus = row['bus'].lower()[1:]
        expected = -1000*plan[bus][hour-1]['p']
        require(row['deenergized'].lower()=='false','负荷失电')
        require(abs(number(row['requested_p'])-expected)<1e-6 and abs(number(row['served_p'])-expected)<.001,'实际负荷供电功率未对应最终调度')
        require(abs(number(row['requested_q']))<1e-12,'本地补偿后的净无功铭牌不是零')
        require(abs(number(row['served_q']))<.001,'实际净无功超过潮流数值回读精度')
    return {'hour':hour,'converged':True,'vmin_pu':min(volts),'vmax_pu':max(volts),
            'line_loading_max':current/300.703265202930,'slack_kw':slack,'loss_kw':loss,
            'external_import_kw':slack if mode=='grid' else 0.,'loss_reserve_kw':slack if mode=='island' else 0.,
            'source_kvar':reactive,'power_balance_error_kw':abs(slack+sum(plan[str(bus)][hour-1]['p'] for bus in range(2,7))-loss)}


def check_electrical(cfg,records,plan,mode):
    require(len(records)==24 and all(row['converged'] for row in records),'必须24小时全部收敛')
    for time,row in enumerate(records):
        require(.95<=row['vmin_pu']<=row['vmax_pu']<=1.05,'交流电压不满足0.95-1.05pu')
        require(row['line_loading_max']<=1.0001,'交流线路过载')
        require(row['power_balance_error_kw']<.001,'交流功率守恒不满足')
        if mode=='island':
            require(abs(row['external_import_kw'])<1e-12,'离网存在外部购电')
            require(abs(row['slack_kw']-row['loss_kw'])<=.1001,'内部参考源承担线路损耗和容差以外功率')
            limit = min(cfg['physical']['island_loss_reserve_kw'],cfg['devices']['2']['dg']['pmax']-plan['2'][time]['g'])
            require(-.1001<=row['loss_reserve_kw']<=limit+.1001,'离网损耗备用或燃料电池容量不足')


def workflow_result(reply,cfg,manifest):
    commands = reply['commands']
    central_commands = {key.replace('cmd_central_','cmd_',1):value for key,value in commands.items() if key.startswith('cmd_central_')}
    central = command_dispatch(cfg,central_commands,range(2,7))
    plan = command_dispatch(cfg,commands,range(2,7))
    retries,history,solvers,central_solvers = [],[],[],[]
    by_action = {spec['action_index']:spec for spec in manifest['solvers'].values()}
    for record in reply['workflow']['trace']:
        if 'error' in record:
            error = record['error']
            spec = by_action.get(error['action_index'])
            retries.append({'solver':None if spec is None else spec['name'],'error':error})
            continue
        cmd = record['commands']
        if record['solvers']:
            spec = manifest['solvers'][str(int(cmd['cmd_solver_id']))]
            (central_solvers if spec['role']=='central' else solvers).extend(record['solvers'])
        if int(cmd['cmd_record_kind'])==4:
            history.append({key:int(cmd['cmd_'+key]) if key=='iteration' else cmd['cmd_'+key]
                            for key in ['iteration','primal_inf_kw','dual_inf','aggregate_island_mismatch_kw']})
    for method,dispatch in [('central',central),('admm',plan)]:
        prefix = 'central_' if method=='central' else ''
        for bus,records in dispatch.items():
            for time,row in enumerate(records):
                require(abs(row['p']-commands[f'cmd_{prefix}p{bus}_{time}'])<1e-8,'实际物理净注入命令未对应最终设备计划')
    return {'central':{'dispatch':central,'solvers':central_solvers},'numerical_retries':retries,
            'admm':{'dispatch':plan,'history':history,'solve_count':len(solvers),'dual_update_count':len(history),
                    'consensus':{f'z{bus}_{time}':commands[f'cmd_z{bus}_{time}'] for bus in [3,4,5] for time in range(24)},
                    'scaled_dual':{f'u{bus}_{time}':commands[f'cmd_u{bus}_{time}'] for bus in [3,4,5] for time in range(24)}}}


def verify(path):
    path = Path(path).resolve()
    identity = check_identity(path)
    cfg = json.loads((path/'input.json').read_text())
    manifest = json.loads((path/'aoes/workflow-manifest.json').read_text())
    frames = {name:csv_rows(path/'frames'/f'out_{name}.csv') for name in
              ['commands','audit','solvers','snapshots','summary','voltage','branches','sources','loads','ports']}
    require(len(frames['audit'])==2,'必须一次工作流调用处理并网和离网两行')
    require([row['request_id'] for row in frames['audit']]==['grid','island'],'必须同进程先并网再离网')
    audit,commands,result = [],{}, {'aoe_workflow_version':1,'workflow_manifest_sha256':sha(path/'aoes/workflow-manifest.json')}
    for row in frames['audit']:
        mode = row['request_id']
        reply = json.loads(row['response_json'])
        require(row['model_sha256']==sha(path/'model/control.csv'),'实际执行模型哈希未绑定冻结原生CSV')
        require(row['points_sha256']==sha(path/'model/control.points.json'),'实际发布点身份不符')
        inputs = json.loads(row['inputs_json'])
        require(inputs=={'island_mode':float(mode=='island')},'原生运行器注入额外业务答案')
        require(reply['commands']['cmd_reference_bus']==(2 if mode=='island' else 1),'AOE发布参考源模式不符')
        commands[mode] = reply['commands']
        audit.append({'mode':mode,'inputs':inputs,'reply':reply})
        result[mode] = workflow_result(reply,cfg,manifest)
    require(len(frames['commands'])==2,'最终发布命令行数不符')
    for row in frames['commands']:
        for name,value in commands[row['request_id']].items():
            require(abs(number(row[name])-value)<1e-8,'命令表未对应真实trace末态')
    expected_ids = {f'{mode}_{method}_{hour:02}' for mode in ['grid','island'] for method in ['central','admm'] for hour in range(1,25)}
    require(len(frames['snapshots'])==96 and {row['request_id'] for row in frames['snapshots']}==expected_ids,'96个最终物理快照不完整')
    for name in ['summary','voltage','branches','sources','loads','ports']:
        require({row['request_id'] for row in frames[name]}==expected_ids,f'{name}物理快照编号不完整')
    actual_solvers = [(record['mode'],scan,item,solver) for record in audit
                      for scan,item in enumerate(record['reply']['workflow']['trace'])
                      for solver in item.get('solvers',[])]
    require(len(frames['solvers'])==len(actual_solvers),'真实求解器侧车数量不符')
    for sidecar,(mode,scan,item,solver) in zip(frames['solvers'],actual_solvers):
        require(sidecar['request_id']==mode and int(sidecar['scan_index'])==scan,'求解器侧车场景或扫描编号错误')
        require(int(sidecar['now_ms'])==item['now_ms'],'求解器侧车时钟错误')
        require(sidecar['status']==solver['status'],'求解器侧车状态未绑定真实trace')
        for name in ['action_index','objective','wall_time_ms','variables','constraints','nonzeros']:
            require(abs(number(sidecar[name])-solver[name])<1e-8,'求解器侧车数值未绑定真实trace')
    for snapshot in frames['snapshots']:
        mode,method,hour_text = snapshot['request_id'].split('_')
        require(snapshot['scenario_id']==mode and snapshot['method']==method and int(snapshot['hour'])==int(hour_text),'物理时段标识错误')
        for name,value in commands[mode].items():
            require(abs(number(snapshot[name])-value)<1e-8,'快照命令不是本次实际发布值')
        check_ports([row for row in frames['ports'] if row['request_id']==snapshot['request_id']],commands[mode],method,int(hour_text)-1)
    with tempfile.TemporaryDirectory() as folder:
        audit_path = Path(folder)
        (audit_path/'aoes').symlink_to(path/'aoes',target_is_directory=True)
        (audit_path/'audit.jsonl').write_text(''.join(json.dumps(row,allow_nan=False)+'\n' for row in audit))
        check_workflow_audit(audit_path,cfg,result)
    from physical import physics
    summaries,deltas = {},{}
    for mode in ['grid','island']:
        case = result[mode]
        central = check_dispatch(cfg,case['central']['dispatch'],mode)
        admm = check_dispatch(cfg,case['admm']['dispatch'],mode)
        history = case['admm']['history']
        require(len(history)>2 and history[-1]['primal_inf_kw']<=.1 and history[-1]['dual_inf']<=.005,'原ADMM迭代及残差门槛不满足')
        require(history[-1]['primal_inf_kw']<history[0]['primal_inf_kw'],'原始残差没有下降')
        gap = abs(admm['objective']-central['objective'])/max(abs(central['objective']),1)
        require(gap<=.01,'分布式与中央目标相对差超过1%')
        for method in ['central','admm']:
            plan = case[method]['dispatch']
            native = [aggregate_physical(frames,f'{mode}_{method}_{hour:02}',plan,mode) for hour in range(1,25)]
            check_electrical(cfg,native,plan,mode)
            reference = physics(cfg,plan,mode,path/'decc.dss')
            check_electrical(cfg,reference,plan,mode)
            # 独立引擎采用固定绝对容差；设备/电气门槛仍逐项原样验收。
            tolerances = {'vmin_pu':1e-5,'vmax_pu':1e-5,'line_loading_max':1e-4,
                          'slack_kw':.001,'loss_kw':.001,'source_kvar':.001,'loss_reserve_kw':.001}
            errors = {key:max(abs(a[key]-b[key]) for a,b in zip(native,reference)) for key in tolerances}
            require(all(errors[key]<=tolerance for key,tolerance in tolerances.items()),f'{mode}/{method}原生与独立OpenDSS不一致：{errors}')
            deltas[mode+'_'+method] = {'max_absolute_error':errors,'absolute_tolerance':tolerances}
            case[method]['physical'] = native
        summaries[mode] = {'central':central,'admm':admm,'relative_objective_gap':gap,'iterations':len(history),'last_residual':history[-1]}
    report = {'passed':True,'native_snapshots':96,'modes':summaries,'opendss_comparison':deltas,
              'native_identity_sha256':sha(path/'model/identity.json')}
    (path/'result-native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    (path/'acceptance-native.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    return report


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.output),ensure_ascii=False,indent=2,allow_nan=False))
