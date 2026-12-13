"""独立重算冻结输入、功率平衡、统一成本与物理验收。"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from independent_physics import solve as independent_power_flow
from build_native import source_path

ROOT = Path(__file__).resolve().parent


def check(output):
    output = Path(output)
    report = json.loads((output / 'summary.json').read_text())
    config = json.loads((ROOT / 'inputs/experiment.json').read_text())
    rows = [json.loads(line) for line in (output / 'dispatch.jsonl').read_text().splitlines()]
    tol = config['feasibility_tolerance']
    states = {x['id']:x for x in json.loads((ROOT/'inputs'/f"{report['split']}.json").read_text())}
    schedules = json.loads((output/'schedules.json').read_text())['selected']
    audit = [json.loads(x) for x in (output / 'aoe_audit.jsonl').read_text().splitlines()]
    errors = []
    workflow_requests = len(audit) if audit and 'workflow' in audit[0]['response'] else None
    if workflow_requests is not None:
        from verify_workflow import expand_audit
        audit = expand_audit(output,audit,schedules,rows,config,errors)
        if report.get('workflow_requests')!=workflow_requests or report.get('aoe_calls')!=len(audit):
            errors.append('工作流请求或真实求解次数与汇总不一致')
    published = {x['label']:x['response']['commands'] for x in audit}
    manifest = json.loads((output/'run_manifest.json').read_text())
    if manifest['input_hashes'] != report['input_hashes'] or manifest['aoe_binary_sha256'] != report['aoe_binary_sha256']:
        errors.append('运行前后输入身份不一致')
    for name,digest in manifest['input_hashes'].items():
        if hashlib.sha256((output/'input_snapshot'/name).read_bytes()).hexdigest() != digest:
            errors.append('运行前冻结副本身份不一致')
    if manifest.get('runtime_hashes',{}) != report.get('runtime_hashes',{}):
        errors.append('共享工作流运行源码身份不一致')
    for name,digest in manifest.get('runtime_hashes',{}).items():
        if hashlib.sha256((output/'input_snapshot/runtime'/name).read_bytes()).hexdigest()!=digest:
            errors.append('共享工作流源码副本身份不一致')
    seen = set()
    forecast = {'load':config['load_mw'],'renewable':config['forecast_mw']}
    forecast_net = [forecast['load'][1]-forecast['renewable'][1]-forecast['renewable'][2],0,forecast['load'][2]-forecast['renewable'][3]]
    for strategy,schedule in schedules.items():
        if strategy == 'centralized':
            training = published['centralized/training']
            original_base = [training['cmd_g0'],training['cmd_g1'],.9,training['cmd_g2']]
        else:
            selected = round(published[f'{strategy}/upper_price_choice']['cmd_index'])
            sell = config['export_price_candidates_per_mwh'][selected]
            original_base = [published[f'{strategy}/sell={sell}/dno']['cmd_g'],published[f'{strategy}/sell={sell}/mg1']['cmd_g'],.9,published[f'{strategy}/sell={sell}/mg2']['cmd_g']]
            if schedule['sell'] != sell or schedule['price_candidate_index'] != selected:
                errors.append('所选价格未绑定AOE发布命令')
        if any(abs(a-b)>tol for a,b in zip(original_base,schedule['g_base'])):
            errors.append('第一阶段计划未绑定原始训练发布命令')
        expected_trade = [forecast_net[0]-original_base[1],0,forecast_net[2]-original_base[3]]
        if any(abs(a-b)>tol for a,b in zip(expected_trade,schedule['mg_base'])):
            errors.append('第一阶段PCC计划未绑定训练解')
        base_physics = independent_power_flow(forecast,original_base)
        if abs(base_physics['hv_mw']-schedule['base_physical']['hv_mw'])>.0002:
            errors.append('第一阶段HV基准未通过独立预测潮流复核')
    for name, digest in report['input_hashes'].items():
        if hashlib.sha256(source_path(name).read_bytes()).hexdigest() != digest:
            errors.append(f'冻结输入变化：{name}')
    expected_count = config['validation_count'] if report['split'] == 'validation' else config['development_count']
    if len(rows) != expected_count * 3:
        errors.append('三个策略没有完整覆盖共同场景')
    collected = {}
    physical_max_error = {'hv_mw':0,'loss_mw':0,'vmin':0,'vmax':0}
    for row in rows:
        strategy = row['strategy']
        state = row['state']
        identity = (strategy,state['id'])
        if identity in seen or state != states.get(state['id']):
            errors.append('共同扰动被重复、替换或修改')
        seen.add(identity)
        if row['g_base'] != schedules[strategy]['g_base']:
            errors.append('实际回放时修改了第一阶段决策')
        if abs(row['hv_base_physical_mw']-schedules[strategy]['base_physical']['hv_mw'])>1e-10:
            errors.append('实际回放篡改了冻结HV第一阶段基准')
        if row['sell_price'] != schedules[strategy]['sell']:
            errors.append('实际回放修改了第一阶段价格')
        g, base = row['g_actual'], row['g_base']
        loads, renew = state['load'], state['renewable']
        totals = [loads[0] - renew[0], loads[1] - renew[1] - renew[2], .9, loads[2] - renew[3]]
        for idx, capacity in enumerate(config['mt_capacity_mw']):
            if not -tol <= base[idx] <= capacity + tol or not -tol <= g[idx] <= capacity + tol:
                errors.append(f'{strategy} MT容量越界')
        if abs(g[2] - .9) > tol or abs(row['mg_exchange'][1]) > tol:
            errors.append('MG2未保持固定自平衡')
        if abs(row['mg_exchange'][0] - totals[1] + g[1]) > tol or abs(row['mg_exchange'][2] - totals[3] + g[3]) > tol:
            errors.append('微网有功不平衡')
        hv = sum(totals) - sum(g)
        if abs(hv - row['hv_linear_mw']) > tol:
            errors.append('全网线性有功不平衡')
        if abs(row['physical']['hv_mw'] - hv - row['physical']['loss_mw']) > .0001:
            errors.append('OpenDSS有功含损耗平衡不成立')
        mt_redispatch = config['redispatch_per_mwh'] * sum(abs(x-y) for x,y in zip(g,base))
        fuel = config['fuel_per_mwh'] * sum(g)
        energy = config['wholesale_per_mwh'] * row['physical']['hv_mw']
        imbalance = config['balancing_premium_per_mwh'] * abs(row['physical']['hv_mw'] - schedules[strategy]['base_physical']['hv_mw'])
        redispatch = mt_redispatch + imbalance
        cost = fuel + redispatch + energy
        if abs(cost - row['total_cost']) > .002 or abs(redispatch - row['redispatch_cost']) > .002:
            errors.append('统一结算或再调度成本无法重算')
        retail = 300 * loads[0] + 200 * (loads[1] + .9 + loads[2])
        if abs(sum(row['profit']) + cost - retail) > .002:
            errors.append('内部结算未抵消或主体利润错误')
        sell = row['sell_price']
        calculated_payments = []
        for actual,scheduled in zip(row['mg_exchange'],schedules[strategy]['mg_base']):
            delta = actual-scheduled
            calculated_payments.append(300*max(scheduled,0)-sell*max(-scheduled,0)+300*max(delta,0)-sell*max(-delta,0)+600*abs(delta))
        subject_cost = [100*x+150*abs(x-y) for x,y in zip(g,base)]
        calculated_profit = [300*loads[0]-subject_cost[0]-energy-imbalance+sum(calculated_payments),200*loads[1]-subject_cost[1]-calculated_payments[0],180-subject_cost[2],200*loads[2]-subject_cost[3]-calculated_payments[2]]
        if any(not math.isfinite(a) or abs(a-b)>.002 for a,b in zip(row['profit'],calculated_profit)):
            errors.append('各主体收益无法独立重算')
        independent = independent_power_flow(state,g)
        for key in physical_max_error:
            error = abs(independent[key]-row['physical'][key])
            physical_max_error[key] = max(physical_max_error[key],error)
            if error > (.0002 if key in ['hv_mw','loss_mw'] else .0001):
                errors.append('OpenDSS与独立交流前推回代结果不符')
        if row['physical']['bus_count'] != 53 or row['physical']['line_count'] != 52:
            errors.append('交流网络节点或支路不完整')
        if not all(math.isfinite(row[key]) for key in ['total_cost','redispatch_cost','hv_linear_mw']):
            errors.append('存在非有限值')
        if not row['physical']['converged'] or not config['physical_vmin'] <= row['physical']['vmin'] <= row['physical']['vmax'] <= config['physical_vmax']:
            errors.append('交流潮流或电压验收失败')
        collected.setdefault(strategy, []).append(row)
    if seen != {(strategy,i) for strategy in ['deterministic','stochastic','centralized'] for i in states}:
        errors.append('三个策略没有逐一覆盖相同场景标识')
    metrics = {}
    for strategy, samples in collected.items():
        metrics[strategy] = {key: sum(r[key] for r in samples)/len(samples) for key in ['total_cost','redispatch_cost']}
        for key in metrics[strategy]:
            if abs(metrics[strategy][key] - report['metrics'][strategy][key]) > .002:
                errors.append('汇总指标与逐场景数据不符')
    det, sto = metrics['deterministic'], metrics['stochastic']
    for key, threshold in [('total_cost','min_total_improvement_fraction'),('redispatch_cost','min_redispatch_improvement_fraction')]:
        if sto[key] >= det[key] * (1-config[threshold]):
            errors.append(f'随机调度的{key}改善未达到预登记门槛')
    if len(audit) != 21+5*expected_count or any(not x['response'].get('ok') or not x['response'].get('solvers') or any(s['status'] != 'optimal' for s in x['response']['solvers']) for x in audit):
        errors.append('缺少真实AOE求解证据')
    for item in audit:
        values = item['response']['values']
        commands = item['response']['commands']
        if item['model'] == 'upper_price_choice':
            expected = {'cmd_index':sum(i*values[f'z{i}'] for i in range(len(config['export_price_candidates_per_mwh'])))}
        else:
            expected = {f'cmd_{key}':value for key,value in values.items()}
        if set(commands) != set(expected) or any(not math.isfinite(commands[key]) or abs(commands[key]-value)>tol for key,value in expected.items() if key in commands):
            errors.append('AOE实际发布命令与求解值不一致')
    actual = {x['label']:x['response']['values'] for x in audit}
    for row in rows:
        strategy = row['strategy']
        prefix = f"{strategy}/actual/{row['state']['id']}"
        b = row['g_base']
        if strategy == 'centralized':
            response = actual[prefix]
            reconstructed = [b[0]+response['u0']-response['d0'],b[1]+response['u1']-response['d1'],.9,b[3]+response['u2']-response['d2']]
        else:
            m,d = actual[prefix+'/mg'],actual[prefix+'/dno']
            reconstructed = [b[0]+d['u0']-d['d0'],b[1]+m['u1']-m['d1'],.9,b[3]+m['u2']-m['d2']]
        if any(abs(x-y)>tol for x,y in zip(reconstructed,row['g_actual'])):
            errors.append('实际设点与AOE局部求解输出不一致')
    result = {'passed': not errors, 'checks': ['冻结输入哈希','共同扰动完整覆盖','MT容量与MG2平衡','分主体及全网功率平衡','独立成本重算','内部交易抵消','OpenDSS交流潮流和电压','随机平均成本与再调度改善','真实AOE求解审计','独立交流前推回代复核'], 'errors': sorted(set(errors)), 'metrics': metrics, 'aoe_calls': len(audit), 'workflow_requests':workflow_requests, 'independent_physics_max_error':physical_max_error}
    (output / 'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if errors:
        raise SystemExit(1)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    check(parser.parse_args().output)
