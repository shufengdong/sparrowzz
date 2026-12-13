"""独立验收原生训练、共同扰动回放、PSA 物理绑定与 OpenDSS 逐快照对标。"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from build_native import source_path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MODES = ['deterministic','stochastic','centralized']
# 完整训练阶段图的动作证据超过 csv 模块默认 128 KiB 字段限制。
csv.field_size_limit(sys.maxsize)


def read_frame(output, name):
    path=output/f'native_{name}.csv'
    if not path.exists():
        raise ValueError(f'缺少原生产物：{path}')
    with path.open(newline='') as stream:
        records=list(csv.DictReader(stream))
    def scalar(value):
        if value is None or value=='': return None
        if value.lower() in ['true','false']: return value.lower()=='true'
        try: return float(value)
        except ValueError: return value
    return [{key:scalar(value) for key,value in row.items()} for row in records]


def physical(row):
    return {'converged':row['converged'],'hv_mw':row['hv_p_w']/1e6,'hv_mvar':row['hv_q_var']/1e6,
            'loss_mw':row['p_loss']/1e6,'vmin':row['vmin_pu'],'vmax':row['vmax_pu'],
            'bus_count':int(row['bus_count']),'line_count':int(row['line_count'])}


class OpenDssReference:
    """仅在独立验收中执行原始 DSS，不参与原生 CLI 的任何输入。"""
    def __init__(self):
        try:
            import opendssdirect as dss
        except ImportError:
            dependency=Path('/tmp/ieee123-oracle-deps')
            if dependency.is_dir(): sys.path.insert(0,str(dependency))
            import opendssdirect as dss
        self.dss=dss
        dss.Text.Command(f'compile [{ROOT/"model/Master.dss"}]')
        self.network=json.loads((ROOT/'inputs/network.json').read_text())
    def solve(self,state,g):
        d=self.dss
        for load in self.network['loads']:
            if load['kw']:
                ratio=state['load'][0]/3.715
                d.Text.Command(f'edit load.ld{load["bus"]} kw={load["kw"]*ratio} kvar={load["kvar"]*ratio}')
        for buses,index,reactive in [([34,35,37,38,39,40],1,.72/1.2),([48,49,50,51,52,53],2,.48/.72)]:
            for bus in buses:
                d.Text.Command(f'edit load.ld{bus} kw={state["load"][index]*1000/6} kvar={state["load"][index]*reactive*1000/6}')
        for bus in [2,7,19,26]:
            d.Text.Command(f'edit generator.g{bus} kw={1000*g[0]/4} kvar={1000*g[0]/4}')
        for bus,p in [(39,g[1]),(52,g[3])]:
            d.Text.Command(f'edit generator.g{bus} kw={1000*p} kvar={1000*p}')
        for bus,p in zip([10,35,36,49],state['renewable']):
            d.Text.Command(f'edit generator.g{bus} kw={1000*p} kvar=0')
        d.Solution.Solve()
        if not d.Solution.Converged(): raise ValueError('独立 OpenDSS 不收敛')
        power=d.Circuit.TotalPower(); volts=d.Circuit.AllBusMagPu()
        return {'hv_mw':-power[0]/1000,'hv_mvar':-power[1]/1000,'loss_mw':d.Circuit.Losses()[0]/1e6,
                'vmin':min(volts),'vmax':max(volts)}


def check(output, split='validation', allow_probe=False):
    output=Path(output).resolve()
    run_manifest=output/'native_run_manifest.json'
    if not run_manifest.is_file() and not allow_probe:
        raise ValueError('缺少正式运行身份；裸 CLI 探测必须显式使用 --allow-probe')
    manifest=json.loads((run_manifest if run_manifest.exists() else ROOT/'native/input_manifest.json').read_text())
    if not {'shared_sources/aoe_build.py','shared_sources/paper_support.py'}.issubset(manifest['input_hashes']):
        raise ValueError('缺少共享离线生成与验收支持源身份')
    frozen_root=output/'input_snapshot' if run_manifest.exists() else ROOT/'native/input_snapshot'
    if run_manifest.exists():
        if hashlib.sha256((output/'native_input_manifest.json').read_bytes()).hexdigest()!=manifest['input_manifest_sha256']:
            raise ValueError('运行前离线输入清单身份不符')
        offline=json.loads((output/'native_input_manifest.json').read_text())
        if offline['input_hashes']!=manifest['input_hashes'] or manifest['split']!=split:
            raise ValueError('正式运行输入清单或场景身份不符')
        entry=ROOT/manifest['entry']
        if hashlib.sha256(entry.read_bytes()).hexdigest()!=manifest.get('entry_sha256'):
            raise ValueError('正式原生入口身份变化')
        binary=Path(manifest['binary_path'])
        if not binary.is_file() or hashlib.sha256(binary.read_bytes()).hexdigest()!=manifest['binary_sha256']:
            raise ValueError('本次实际原生可执行文件身份变化')
    for name,digest in manifest['input_hashes'].items():
        for path in [source_path(name),frozen_root/name]:
            if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
                raise ValueError(f'离线冻结输入身份变化：{path}')
    training=read_frame(output,'training_audit'); replay=read_frame(output,'replay_audit')
    if len(training)!=1: raise ValueError('训练必须只有一个原生请求')
    audit=[]
    for item in training+replay:
        request=item['request_id']
        if request=='training': label='training'; model='training_workflow'
        else:
            fields=request.split('_')
            if len(fields)!=3 or fields[0]!='actual': raise ValueError('原生回放请求标识非法')
            label=f'{MODES[int(fields[1])]}/actual/{int(fields[2])}'; model='replay_workflow'
        audit.append({'label':label,'model':model,'inputs':json.loads(item['inputs_json']),'response':json.loads(item['response_json'])})
    for frame, records in [('training_commands',training),('replay_commands',replay)]:
        commands=read_frame(output,frame)
        by_request={item['request_id']:item for item in records}
        if len(commands)!=len(records) or {item['request_id'] for item in commands}!=set(by_request):
            raise ValueError('原生命令表请求数量或标识错误')
        for command in commands:
            response=json.loads(by_request[command['request_id']]['response_json'])
            for key,value in response['commands'].items():
                if key not in command or not math.isfinite(command[key]) or abs(command[key]-value)>1e-10:
                    raise ValueError('原生命令表与真实动作发布不一致')
    count=len(json.loads((ROOT/'inputs'/f'{split}.json').read_text()))
    if len(replay)!=3*count: raise ValueError('原生回放缺少共同场景')
    summaries=read_frame(output,'physical_summary')
    by_physical={row['request_id']:physical(row) for row in summaries}
    expected={f'actual_{strategy}_{state["id"]}' for strategy in range(3) for state in json.loads((ROOT/'inputs'/f'{split}.json').read_text())}
    expected.update(f'forecast_{i}' for i in range(3))
    if len(by_physical)!=len(summaries) or set(by_physical)!=expected:
        raise ValueError('原生物理必须独立覆盖全部实际与三个预测基准快照')
    plans=read_frame(output,'plans')
    if len(plans)!=3 or {int(row['strategy']) for row in plans}!={0,1,2}: raise ValueError('第一阶段计划不完整')
    schedules={}
    for plan in plans:
        strategy=int(plan['strategy']); mode=MODES[strategy]
        schedules[mode]={'sell':plan['sell'],'g_base':[plan['base0'],plan['base1'],plan['base_g2'],plan['base2']],
                         'mg_base':[plan[f'mg_base{i}'] for i in range(3)],'hv_base_linear_mw':plan['hv_base_linear_mw'],
                         'base_physical':by_physical[f'forecast_{strategy}']}
        if strategy!=2: schedules[mode]['price_candidate_index']=round(plan['price_candidate_index'])
    rows=[]; raw=read_frame(output,'dispatch')
    for row in raw:
        strategy=int(row['strategy']); mode=MODES[strategy]
        state={'id':int(row['state_id']),'load':[row[f'load{i}'] for i in range(3)],'renewable':[row[f'renew{i}'] for i in range(4)]}
        rows.append({'strategy':mode,'state':state,'g_base':[row['base0'],row['base1'],row['base_g2'],row['base2']],
                     'g_actual':[row[f'cmd_g{i}'] for i in range(4)],'mg_exchange':[row[f'mg_exchange{i}'] for i in range(3)],
                     'mg_payment':[row[f'mg_payment{i}'] for i in range(3)],'sell_price':row['sell'],
                     'hv_linear_mw':row['hv_linear_mw'],'hv_base_physical_mw':row['hv_base_physical_mw'],
                     'physical':by_physical[row['request_id']],
                     **{key:row[key] for key in ['total_cost','redispatch_cost','mt_redispatch_cost','balancing_cost']},
                     'profit':[row[f'profit{i}'] for i in range(4)]})
    metrics={}
    for mode in MODES:
        subset=[row for row in rows if row['strategy']==mode]
        if len(subset)!=count: raise ValueError('原生结算缺少策略场景')
        metrics[mode]={key:sum(row[key] for row in subset)/count for key in ['total_cost','redispatch_cost','mt_redispatch_cost','balancing_cost']}
        metrics[mode].update(profit=[sum(row['profit'][i] for row in subset)/count for i in range(4)],
                             vmin=min(row['physical']['vmin'] for row in subset),vmax=max(row['physical']['vmax'] for row in subset))
    solver_rows=read_frame(output,'training_solvers')+read_frame(output,'replay_solvers')
    if len(solver_rows)!=21+5*count or any(row['status']!='optimal' for row in solver_rows):
        raise ValueError('原生真实最优求解证据不完整')
    # 复用原验收完整数学检查；这里只做独立结果格式转换，不产生运行输入。
    from verify import check as legacy_check
    with tempfile.TemporaryDirectory(prefix='ieee33_native_verify_') as temporary:
        target=Path(temporary)
        shutil.copytree(frozen_root,target/'input_snapshot')
        def write(name,value): (target/name).write_text(json.dumps(value,ensure_ascii=False)+'\n')
        identity={'input_hashes':manifest['input_hashes'],'aoe_binary_sha256':manifest.get('binary_sha256'),'runtime_hashes':{}}
        write('run_manifest.json',identity)
        write('summary.json',dict(identity,split=split,metrics=metrics,aoe_calls=len(solver_rows),workflow_requests=len(audit)))
        write('schedules.json',{'selected':schedules})
        (target/'dispatch.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows))
        (target/'aoe_audit.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in audit))
        result=legacy_check(target)
    # 逐一检查绑定回读，不允许把外部物理结果或虚构原生字段混入证据。
    snapshot_rows=read_frame(output,'snapshots')
    snapshots={row['request_id']:row for row in snapshot_rows}
    if len(snapshot_rows)!=len(expected) or set(snapshots)!=expected:
        raise ValueError('原生物理快照原始输入不完整或重复')
    for row in raw:
        request=f'actual_{int(row["strategy"])}_{int(row["state_id"])}'
        if row['request_id']!=request: raise ValueError('原生结算请求标识与策略场景不一致')
        snapshot=snapshots[request]
        for name in [f'load{i}' for i in range(3)]+[f'renew{i}' for i in range(4)]:
            if snapshot[name]!=row[name]: raise ValueError('物理快照未直接消费原始共同场景')
        if any(abs(snapshot[f'cmd_g{i}']-row[f'cmd_g{i}'])>1e-12 for i in range(4)):
            raise ValueError('物理快照未直接消费真实 AOE 命令')
    config=json.loads((ROOT/'inputs/experiment.json').read_text())
    for strategy,mode in enumerate(MODES):
        snapshot=snapshots[f'forecast_{strategy}']
        if [snapshot[f'load{i}'] for i in range(3)]!=config['load_mw'] or [snapshot[f'renew{i}'] for i in range(4)]!=config['forecast_mw']:
            raise ValueError('预测物理基准未消费冻结预测场景')
        if any(abs(snapshot[f'cmd_g{i}']-schedules[mode]['g_base'][i])>1e-12 for i in range(4)):
            raise ValueError('预测物理快照未直接消费真实 AOE 计划')
    with (ROOT/'native/bindings.csv').open() as stream: bindings=list(csv.DictReader(stream))
    ports=read_frame(output,'physical_port_audit')
    if len(ports)!=len(expected)*len(bindings): raise ValueError('原生物理端口应用审计不完整')
    binding_index={(item['table'],item['element'].lower(),item['column']):item for item in bindings}
    seen=set()
    for port in ports:
        key=(port['request_id'],port['table'],port['element'].lower(),port['column'])
        if key in seen: raise ValueError('原生物理端口应用审计重复')
        seen.add(key)
        binding=binding_index[key[1:]]
        if port['source']!=binding['source'] or port['index']!=float(binding['index']): raise ValueError('物理端口来源不符')
        expected_value=snapshots[port['request_id']][binding['source']]*float(binding['scale'])+float(binding['offset'])
        applied=json.loads(port['applied_json'])
        values=applied if isinstance(applied,list) else [applied]
        if not values or any(not math.isfinite(value) or abs(value-expected_value)>max(1e-7,abs(expected_value)*1e-12) for value in values):
            raise ValueError('原生物理字段未按原始场景与真实 AOE 命令绑定')
    # 恒 PQ 的逐相实际发电和负荷请求须与已应用字段一致，包含原始容量铭牌关联设备。
    generation=read_frame(output,'physical_generator_state')
    if len(generation)!=len(expected)*13*3: raise ValueError('原生实际发电逐相证据不完整')
    for row in generation:
        for column,field in [('p_nom','p'),('q_nom','q')]:
            binding=binding_index[('generator',row['generator'].lower(),column)]
            requested=snapshots[row['request_id']][binding['source']]*float(binding['scale'])+float(binding['offset'])
            if abs(row[field]-requested)>max(1e-5,abs(requested)*1e-9):
                raise ValueError('恒 PQ 实际发电与原始字段绑定不一致')
    grouped={}
    for row in read_frame(output,'physical_source_flow'):
        values=grouped.setdefault(row['request_id'],[0.0,0.0])
        values[0]-=row['p']/1e6; values[1]-=row['q']/1e6
    for request,values in grouped.items():
        if abs(values[0]-by_physical[request]['hv_mw'])>1e-10 or abs(values[1]-by_physical[request]['hv_mvar'])>1e-10:
            raise ValueError('原生源端口功率与物理摘要不一致')
    if set(grouped)!=expected: raise ValueError('原生源端口证据不完整')
    reference=OpenDssReference()
    maxima={key:0.0 for key in ['hv_mw','hv_mvar','loss_mw','vmin','vmax']}
    for request in sorted(expected):
        state=snapshots[request]
        observed=reference.solve({'load':[state[f'load{i}'] for i in range(3)],'renewable':[state[f'renew{i}'] for i in range(4)]},[state[f'cmd_g{i}'] for i in range(4)])
        actual=by_physical[request]
        for key in maxima:
            error=abs(actual[key]-observed[key]); maxima[key]=max(maxima[key],error)
            threshold=.0001 if key in ['vmin','vmax'] else .0002
            if error>threshold: raise ValueError(f'PSA 与独立 OpenDSS 不符：{request} {key} 误差={error}')
    result.update(native=True,formal=run_manifest.exists(),probe=not run_manifest.exists(),input_manifest_sha256=manifest.get('input_manifest_sha256',hashlib.sha256((ROOT/'native/input_manifest.json').read_bytes()).hexdigest()),physical_snapshots=len(expected),native_workflow_requests=len(audit),
                  native_solver_calls=len(solver_rows),opendss_max_error=maxima,
                  executable_identity={'binary_path':manifest['binary_path'],'binary_sha256':manifest['binary_sha256']} if run_manifest.exists() else '探测产物没有正式运行身份；不以离线生成身份代替',
                  checks=result['checks']+['原生端口应用回读','原始 OpenDSS 逐快照独立对标'])
    (output/'verification_native.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('--split',choices=['development','validation'],default='validation')
    parser.add_argument('--allow-probe',action='store_true',help='仅验收裸 CLI 数据，明确不作为正式运行身份')
    args=parser.parse_args()
    check(args.output,args.split,args.allow_probe)
