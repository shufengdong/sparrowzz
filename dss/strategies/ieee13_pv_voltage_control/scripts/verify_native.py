"""独立读取原生输出，与本轮原 Rust 运行器比较全部时步、母线相及设备命令。"""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess

from native_identity import CASE, ROOT, digest, validate


def rows(path):
    with path.open(newline='') as stream: return list(csv.DictReader(stream))


def near(actual,expected,tolerance,label):
    a,b=float(actual),float(expected)
    if not math.isfinite(a) or not math.isfinite(b) or not math.isclose(a,b,abs_tol=tolerance,rel_tol=1e-10):
        raise ValueError(f'{label}：{a} != {b}')
    return abs(a-b)


def indexed(records,columns):
    result={tuple(row[column] for column in columns):row for row in records}
    if len(result)!=len(records): raise ValueError(f'重复物理身份：{columns}')
    return result


def check(output,reference):
    validate()
    output=output.resolve(); reference=reference.resolve()
    manifest=json.loads((output/'native_run_manifest.json').read_text())
    if manifest['status']!='completed': raise ValueError('本轮原生CLI未完成')
    binary=Path(manifest['binary_path'])
    if digest(binary)!=manifest['binary_sha256']: raise ValueError('实际原生二进制身份变化')
    if digest(CASE/'native/input_manifest.json')!=manifest['input_manifest_sha256']: raise ValueError('输入清单身份变化')
    for name,identity in manifest['support_hashes'].items():
        for path in [CASE/name,output/'input_snapshot'/name]:
            if digest(path)!=identity: raise ValueError(f'冻结文件身份变化：{name}')
    for name,identity in manifest['output_hashes'].items():
        if digest(output/name)!=identity: raise ValueError(f'原生产物身份变化：{name}')
    if digest(output/'input_snapshot/upstream/ieee13.json')!=json.loads((CASE/'native/input_manifest.json').read_text())['upstream_sha256']:
        raise ValueError('原始BMOPF网络副本身份变化')
    reference_identity=json.loads((reference/'reference_identity.json').read_text())
    if digest(Path(reference_identity['binary_path']))!=reference_identity['binary_sha256']:
        raise ValueError('本轮原运行器身份变化')
    if reference_identity['scenario_sha256']!=digest(CASE/'experiment_archive/scenarios/validation_final.json'):
        raise ValueError('对照场景身份变化')
    if reference_identity['input_hashes']!={name:digest(CASE/name) for name in ['manifest.json','model.csv','points.csv']}:
        raise ValueError('原运行器未加载本轮V3策略')
    for name,identity in reference_identity['output_hashes'].items():
        if digest(reference/name)!=identity: raise ValueError('原运行器输出身份变化')
    sample=rows(reference/'samples.csv')
    if len(sample)!=120: raise ValueError('原运行器必须真实完成120步')
    scenario=json.loads((CASE/'experiment_archive/scenarios/validation_final.json').read_text())
    time_keys={float(item['time_s']) for item in sample}
    if time_keys!={10.0*(i+1) for i in range(120)}: raise ValueError('时间轴改变')
    bus=rows(output/'native_bus_phase.csv'); ibr=rows(output/'native_ibr_state.csv')
    summary=rows(output/'native_summary.csv'); load=rows(output/'native_load_state.csv')
    capacitor=rows(output/'native_capacitor_state.csv')
    by_time={}
    for name,records in [('bus',bus),('ibr',ibr),('summary',summary),('load',load),('capacitor',capacitor)]:
        grouped={}
        for row in records: grouped.setdefault(float(row['time']),[]).append(row)
        if set(grouped)!=time_keys: raise ValueError(f'{name} 未完整导出120时步')
        by_time[name]=grouped
    maxima={key:0.0 for key in ['v_mag_v','v_pu','p_output_w','q_output_var','p_command_w','q_command_var','loss_w']}
    expected_voltages={(float(row['time_s']),row['bus'],row['phase']):row for row in rows(reference/'voltages.csv')}
    selected=[row for row in bus if row['phase'] in ['1','2','3']]
    observed=indexed(selected,['time','bus','phase'])
    if {(float(t),bus,phase) for t,bus,phase in observed}!=set(expected_voltages): raise ValueError('母线相物理身份改变')
    for row in selected:
        time=float(row['time']); key=(time,row['bus'],row['phase']); expected=expected_voltages[key]
        base=(115000.0 if row['bus'].lower()=='sourcebus' else 480.0 if row['bus']=='634' else 4160.0)/math.sqrt(3)
        maxima['v_mag_v']=max(maxima['v_mag_v'],near(row['v_mag'],expected['v_mag_v'],1e-6,'逐相电压'))
        maxima['v_pu']=max(maxima['v_pu'],near(float(row['v_mag'])/base,expected['v_pu'],1e-9,'逐相标幺电压'))
    network=json.loads((CASE/'native/network.json').read_text())
    for index,expected in enumerate(sample):
        time=float(expected['time_s']); units=by_time['ibr'][time]; summ=by_time['summary'][time]
        if len(units)!=3 or {(r['ibr'],r['bus'],r['phase']) for r in units}!={('pv675','675',str(i)) for i in [1,2,3]}:
            raise ValueError('逆变器逐相物理身份改变')
        for row in units:
            for name,value in [('p_available',1000000),('p_output',1000000),('p_command',1000000),('s_max',1200000),('p_curtailed',0)]:
                near(row[name],value,1e-6,f'逆变器{name}')
            near(row['q_command'],float(expected['q_command_var'])/3,1e-6,'逐相无功命令')
            near(row['q_output'],float(expected['q_output_var'])/3,1e-6,'逐相实际无功')
        for native,key in [('p_output','p_output_w'),('q_output','q_output_var'),('p_command','p_command_w'),('q_command','q_command_var')]:
            maxima[key]=max(maxima[key],near(sum(float(row[native]) for row in units),expected[key],1e-6,key))
        if len(summ)!=1 or summ[0]['converged']!='true' or expected['converged']!='true': raise ValueError('存在未收敛时步')
        maxima['loss_w']=max(maxima['loss_w'],near(summ[0]['p_loss'],expected['loss_w'],1e-5,'网损'))
        near(summ[0]['control_actions'],expected['control_actions'],0,'原生设备动作计数')
        loads=indexed(by_time['load'][time],['load'])
        if set(key[0] for key in loads)!=set(network['load']): raise ValueError('原生负荷设备身份改变')
        for key,row in loads.items():
            model=network['load'][key[0]]
            for column,target in [('p_nom','requested_p'),('q_nom','requested_q')]:
                near(row[target],sum(model[column])*scenario['load_multipliers'][index],1e-6,'负荷扰动原生回读')
        capacitors=indexed(by_time['capacitor'][time],['capacitor'])
        if set(key[0] for key in capacitors)!=set(network['capacitor']): raise ValueError('静态电容设备身份改变')
        for key,row in capacitors.items():
            if row['enabled']!='true' or row['states']!='1': raise ValueError('静态电容投切状态改变')
            near(row['q_rated'],network['capacitor'][key[0]]['q_rated'],1e-6,'电容额定无功')
    if rows(output/'native_regulator_state.csv'): raise ValueError('原场景没有配置动态调压器控制')
    audits=rows(output/'native_strategy_audit.csv')
    expected_audits=json.loads((reference/'audit.json').read_text())
    if len(audits)!=len(expected_audits): raise ValueError('设备动作审计行数改变')
    for actual,expected in zip(audits,expected_audits):
        for key,value in expected.items():
            if key=='state':
                if actual[key].lower()!=value.lower(): raise ValueError('动作审计状态改变')
            elif value is None:
                if actual[key] not in ['',None]: raise ValueError('空审计字段改变')
            elif isinstance(value,(int,float)):
                near(actual[key],value,1e-9,f'动作审计{key}')
            elif actual[key]!=str(value): raise ValueError(f'动作审计{key}改变')
    applied=[row for row in audits if row['state']=='applied']
    if len(applied)!=2: raise ValueError('V3必须实际执行两次无功动作')
    for action in applied:
        # pending 可跨候选版本更新；命令首次进入队列的控制时刻为 due_time_s-20。
        due=float(action['due_time_s']); applied_time=float(action['applied_time_s'])
        near(applied_time,due,1e-9,'20秒命令到期执行')
        earlier=[row for row in audits if row['command_id']==action['command_id'] and row['state']=='pending' and row['due_time_s']==action['due_time_s']]
        if not earlier or min(int(row['step_index']) for row in earlier)*10+10!=due-20:
            raise ValueError('真实命令未经历原定20秒延时')
    source=rows(output/'native_strategy_source.csv')
    if len(source)!=1 or source[0]['manifest_sha256']!=digest(CASE/'manifest.json'): raise ValueError('原生策略来源身份缺失')
    scans=rows(output/'native_strategy_summary.csv')
    if len(scans)!=1 or int(scans[0]['scan_count'])!=122: raise ValueError('策略扫描不完整')
    report={'status':'pass','steps':120,'bus_phase_rows':len(bus),'compared_phase_rows':len(selected),'ibr_phase_rows':len(ibr),'load_rows':len(load),'capacitor_rows':len(capacitor),
            'audit_rows':len(audits),'audit_identical':True,'applied_actions':len(applied),'command_delay_s':20,
            'applied_times_s':[float(row['applied_time_s']) for row in applied],'max_error':maxima,
            'binary_sha256':manifest['binary_sha256'],'reference_binary_sha256':reference_identity['binary_sha256'],
            'runtime_inputs':'仅原BMOPF网络、最终保留负荷场景和V3策略；历史结果不进入原生运行'}
    (output/'verification_native.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return report


def reference_run(runner,output):
    runner=runner.resolve(strict=True); output=output.resolve()
    if output.exists(): raise ValueError('本轮原运行器对照目录必须不存在')
    before=digest(runner)
    result=subprocess.run([str(runner),str(CASE/'experiment_archive/scenarios/validation_final.json'),str(CASE),str(output)],cwd=ROOT,text=True,capture_output=True)
    output.mkdir(parents=True,exist_ok=True)
    (output/'command.log').write_text(result.stdout+result.stderr)
    if result.returncode: raise ValueError(f'原运行器失败：{result.stderr}')
    if digest(runner)!=before: raise ValueError('原运行器在执行中改变')
    identity={'binary_path':str(runner),'binary_sha256':before,'scenario_sha256':digest(CASE/'experiment_archive/scenarios/validation_final.json'),
              'input_hashes':{name:digest(CASE/name) for name in ['manifest.json','model.csv','points.csv']},
              'output_hashes':{name:digest(output/name) for name in ['samples.csv','voltages.csv','audit.json','run.json']}}
    (output/'reference_identity.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reference',type=Path,required=True)
    parser.add_argument('--runner',type=Path,help='运行当前Rust例程并冻结本轮独立对照')
    args=parser.parse_args()
    if args.runner: reference_run(args.runner,args.reference)
    print(json.dumps(check(args.output,args.reference),ensure_ascii=False,indent=2))


if __name__=='__main__': main()
