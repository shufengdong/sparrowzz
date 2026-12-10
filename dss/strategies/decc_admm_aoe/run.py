#!/usr/bin/env python3
"""一次请求执行完整AOE业务流程，Python仅冻结输入、保存命令并执行物理核查。"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'paper_reproductions'))
from common import AoeClient
from physical import physics
from generate import build
from acceptance import validate, command_dispatch


def summarize_workflow(reply, manifest):
    """从实际发布命令整理历史，不计算协调量、不决定下一控制阶段。"""
    history, retries, solvers = [], [], []
    central_solvers = []
    by_action = {spec['action_index']:spec for spec in manifest['solvers'].values()}
    for record in reply['workflow']['trace']:
        if 'error' in record:
            error = record['error']
            spec = by_action.get(error['action_index'])
            retries.append({'solver':None if spec is None else spec['name'],'error':error})
            continue
        commands = record['commands']
        if record['solvers']:
            spec = manifest['solvers'][str(int(commands['cmd_solver_id']))]
            if spec['role'] == 'central':
                central_solvers.extend(record['solvers'])
            else:
                solvers.extend(record['solvers'])
        if int(commands['cmd_record_kind']) == 4:
            history.append({'iteration':int(commands['cmd_iteration']),
                'primal_inf_kw':commands['cmd_primal_inf_kw'],'dual_inf':commands['cmd_dual_inf'],
                'aggregate_island_mismatch_kw':commands['cmd_aggregate_island_mismatch_kw']})
    return history,retries,central_solvers,solvers


def run(binary, output):
    if output.exists() and any(output.iterdir()):
        raise RuntimeError('结果目录必须为空，以保护已有运行记录')
    output.mkdir(parents=True,exist_ok=True)
    for name in ['input.json','decc.dss','validation-lock.json']:
        shutil.copyfile(ROOT/name,output/name)
    (output/'code').mkdir()
    for source in ROOT.glob('*.py'):
        shutil.copyfile(source,output/'code'/source.name)
    cfg_bytes = (output/'input.json').read_bytes()
    cfg = json.loads(cfg_bytes)
    build(cfg,output/'aoes')
    manifest = json.loads((output/'aoes'/'workflow-manifest.json').read_text())
    result = {'aoe_workflow_version':1,'input_sha256':hashlib.sha256(cfg_bytes).hexdigest(),
        'aoe_binary':str(Path(binary).resolve()),'aoe_binary_sha256':hashlib.sha256(Path(binary).read_bytes()).hexdigest(),
        'dss_sha256':hashlib.sha256((output/'decc.dss').read_bytes()).hexdigest(),
        'aoe_model_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (output/'aoes').glob('*.csv')},
        'workflow_manifest_sha256':hashlib.sha256((output/'aoes'/'workflow-manifest.json').read_bytes()).hexdigest()}
    lock = json.loads((output/'validation-lock.json').read_text())
    for key in ['input_sha256','dss_sha256','aoe_model_sha256']:
        if lock[key] != result[key]:
            raise RuntimeError(f'运行输入偏离预先冻结的验证锁：{key}')
    result['code_sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (output/'code').glob('*.py')}
    with AoeClient(binary) as client, (output/'audit.jsonl').open('w') as log:
        # 两个外部模式是实验场景输入；共享模型缓存保留MC自身跨场景热启状态。
        for mode in ['grid','island']:
            inputs = {'island_mode':float(mode=='island')}
            try:
                reply = client.run_workflow(output/'aoes'/'control.csv',inputs,max_scans=10000)
            except RuntimeError as error:
                log.write(json.dumps({'mode':mode,'inputs':inputs,'error':str(error),
                    'response':getattr(error,'response',None)},allow_nan=False)+'\n')
                log.flush()
                raise
            log.write(json.dumps({'mode':mode,'inputs':inputs,'reply':reply},allow_nan=False)+'\n')
            log.flush()
            commands = reply['commands']
            central_commands = {key.replace('cmd_central_','cmd_',1):value for key,value in commands.items() if key.startswith('cmd_central_')}
            central_plan = command_dispatch(cfg,central_commands,range(2,7))
            plan = command_dispatch(cfg,commands,range(2,7))
            history,retries,central_solvers,solvers = summarize_workflow(reply,manifest)
            result[mode] = {'central':{'dispatch':central_plan,'solvers':central_solvers,
                'physical':physics(cfg,central_plan,mode,output/'decc.dss')},
                'numerical_retries':retries,'admm':{'dispatch':plan,'history':history,
                'solve_count':len(solvers),'dual_update_count':len(history),
                'consensus':{f'z{m}_{t}':commands[f'cmd_z{m}_{t}'] for m in [3,4,5] for t in range(24)},
                'scaled_dual':{f'u{m}_{t}':commands[f'cmd_u{m}_{t}'] for m in [3,4,5] for t in range(24)},
                'physical':physics(cfg,plan,mode,output/'decc.dss')}}
            (output/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
            print(f'{mode}：AOE自主完成，{len(history)}轮，{reply["workflow"]["scans"]}次扫描',flush=True)
    checked = validate(output)
    (output/'acceptance.json').write_text(json.dumps(checked,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(checked,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--aoe-bin',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    run(args.aoe_bin,args.output.resolve())
