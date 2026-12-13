"""离线生成原始场景、物理字段绑定和原生 RSDss；不计算训练计划或潮流。"""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent
REL = ROOT.relative_to(Path(__file__).resolve().parents[4])
NATIVE = ROOT / 'native'
DSS = ROOT.parents[1]


def write_csv(path, rows, columns):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def generate():
    NATIVE.mkdir(exist_ok=True)
    for split in ['development', 'validation']:
        states = json.loads((ROOT / 'inputs' / f'{split}.json').read_text())
        rows = []
        for strategy in range(3):
            for state in states:
                row = {'request_id':f'actual_{strategy}_{state["id"]}', 'strategy':float(strategy), 'state_id':state['id']}
                row.update({f'load{i}':value for i,value in enumerate(state['load'])})
                row.update({f'renew{i}':value for i,value in enumerate(state['renewable'])})
                rows.append(row)
        write_csv(NATIVE / f'{split}.csv', rows, list(rows[0]))
    network = json.loads((ROOT / 'inputs/network.json').read_text())
    bindings = []
    def bind(table, element, column, source, scale):
        bindings.append(dict(table=table, element=element, column=column, source=source, scale=scale, offset=0.0, index=-1))
    for item in network['loads']:
        if item['kw']:
            bind('load', f'ld{item["bus"]}', 'p_nom', 'load0', item['kw'] * 1000 / 3 / 3.715)
            bind('load', f'ld{item["bus"]}', 'q_nom', 'load0', item['kvar'] * 1000 / 3 / 3.715)
    for buses, source, p, q in [([34,35,37,38,39,40],'load1',1,.72/1.2),
                               ([42,43,44,45,46,47],'one',.9,.6),
                               ([48,49,50,51,52,53],'load2',1,.48/.72)]:
        for bus in buses:
            bind('load', f'ld{bus}', 'p_nom', source, p * 1e6 / 18)
            bind('load', f'ld{bus}', 'q_nom', source, q * 1e6 / 18)
    for bus in [2,7,19,26]:
        for column in ['p_nom','q_nom']:
            bind('generator', f'g{bus}', column, 'cmd_g0', 1e6 / 12)
    for bus, source in [(39,'cmd_g1'),(52,'cmd_g3')]:
        for column in ['p_nom','q_nom']:
            bind('generator', f'g{bus}', column, source, 1e6 / 3)
    for bus in [42,45,47]:
        bind('generator', f'g{bus}', 'p_nom', 'cmd_g2', 1e6 / 9)
        bind('generator', f'g{bus}', 'q_nom', 'one', .2e6 / 3)
    for bus, index in zip([10,35,36,49], range(4)):
        bind('generator', f'g{bus}', 'p_nom', f'renew{index}', 1e6 / 3)
        bind('generator', f'g{bus}', 'q_nom', 'zero', 1.0)
    write_csv(NATIVE / 'bindings.csv', bindings, list(bindings[0]))
    # 静态投影去除执行命令和恒 PQ 不使用的动态容量铭牌；原始 DSS 保留用于独立验收。
    static_rows = [line.replace(' kva=900', '') for line in (ROOT/'model/Master.dss').read_text().splitlines() if line.strip().lower() != 'solve']
    (NATIVE/'network.dss').write_text('\n'.join(static_rows)+'\n')
    differences = {'source':'model/Master.dss','projection':'native/network.dss','removed_commands':['solve'],'generator_nameplate_kva':{f'g{bus}':900 for bus in [2,7,19,26,39,42,45,47,52,10,35,36,49]},'scope':'model=1 恒 PQ 静态投影；容量由原始优化约束验收，物理等价由独立 OpenDSS 逐快照核查'}
    (NATIVE/'static_projection.json').write_text(json.dumps(differences,ensure_ascii=False,indent=2)+'\n')
    r = str(REL)
    lines = ['// 训练、三策略共同场景回放、原生交流物理与统一结算由一次 CLI 执行。',
             '// replay_states 与 physics_bindings 仅含离线冻结的原始数据和设备布局。',
             f'replay_states = import_df("{r}/native/validation.csv");',
             f'physics_bindings = import_df("{r}/native/bindings.csv");',
             'training_inputs = df(alias("training", request_id));',
             f'training_spec = df(alias("{r}/aoes/training_workflow.csv", model_csv));',
             '[training_commands, training_audit, training_solvers] = aoe_workflow(training_inputs, training_spec);']
    for strategy, mode in enumerate(['deterministic','stochastic','centralized']):
        fields = [f'alias({strategy}, strategy)',f'alias("forecast_{strategy}", forecast_request_id)']
        for target, source in [('base0','g0'),('base1','g1'),('base2','g3'),('base_g2','g2'),('sell','sell'),('mg_base0','mg0'),('mg_base1','mg1'),('mg_base2','mg2'),('hv_base_linear_mw','hv')]:
            fields.append(f'alias(col(cmd_{mode}_{source}), {target})')
        fields.append(f'alias({"-1" if strategy == 2 else f"col(cmd_{mode}_price_candidate_index)"}, price_candidate_index)')
        lines.append(f'{mode}_plan = select({", ".join(fields)}, training_commands);')
    lines.extend(['plans = concat("vertical", deterministic_plan, stochastic_plan, centralized_plan);',
                  'replay_inputs = join(replay_states, plans, strategy, strategy, "inner");',
                  f'replay_spec = df(alias("{r}/aoes/replay_workflow.csv", model_csv), alias("strategy,base0,base1,base2,sell,load0,load1,load2,renew0,renew1,renew2,renew3", input_columns));',
                  '[replay_commands, replay_audit, replay_solvers] = aoe_workflow(replay_inputs, replay_spec);'])
    actual = ['col(request_id)'] + [f'col({name})' for name in ['load0','load1','load2','renew0','renew1','renew2','renew3','cmd_g0','cmd_g1','cmd_g2','cmd_g3']] + ['alias(1.0, one)','alias(0.0, zero)']
    forecast = ['alias(col(forecast_request_id), request_id)'] + [f'alias({value}, {name})' for name,value in [('load0',3.715),('load1',1.2),('load2',.72),('renew0',.3),('renew1',.6),('renew2',.6),('renew3',.5)]] + [f'alias(col({source}), cmd_g{i})' for i,source in enumerate(['base0','base1','base_g2','base2'])] + ['alias(1.0, one)','alias(0.0, zero)']
    lines.extend([f'actual_snapshots = select({", ".join(actual)}, replay_commands);',
                  f'forecast_snapshots = select({", ".join(forecast)}, plans);',
                  'snapshots = concat("vertical", actual_snapshots, forecast_snapshots);',
                  f'[bus, line, linecode, load, transformer, voltage_source, motor, transformer_winding, transformer_impedance, current_source, generator, ibr, switch, shunt, capacitor, reactor, spectrum, control_profile, xy_curve, storage, imported_para] = project_dss_static_model("{r}/native/network.dss");',
                  'physics_para = with_columns(alias("exact", line_model), alias("radial", batch_method), alias(1e-10, tol), alias(100, max_iter), alias(12660 / sqrt(3), batch_voltage_base_v), imported_para);',
                  '[physical_summary, physical_bus_phase, physical_branch_flow, physical_source_flow, physical_load_state, physical_generator_state, physical_transformer_winding_flow, physical_port_audit] = ds_pf_batch(bus, line, linecode, load, transformer, voltage_source, motor, transformer_winding, transformer_impedance, current_source, generator, ibr, switch, shunt, capacitor, reactor, spectrum, control_profile, xy_curve, storage, snapshots, physics_bindings, physics_para);',
                  'actual_physics = join(replay_commands, physical_summary, request_id, request_id, "inner");',
                  'forecast_physics = join(plans, physical_summary, forecast_request_id, request_id, "inner");',
                  'baseline = select(col(strategy), alias(col(hv_p_w) / 1e6, hv_base_physical_mw), forecast_physics);',
                  'actual_with_baseline = join(actual_physics, baseline, strategy, strategy, "inner");',
                  'physical_units = with_columns(alias(col(hv_p_w) / 1e6, hv_mw), alias(col(hv_q_var) / 1e6, hv_mvar), alias(col(p_loss) / 1e6, loss_mw), alias(col(vmin_pu), vmin), alias(col(vmax_pu), vmax), actual_with_baseline);',
                  'trades = with_columns(alias(col(load0)+col(load1)+col(load2)+0.9-col(renew0)-col(renew1)-col(renew2)-col(renew3)-col(cmd_g0)-col(cmd_g1)-col(cmd_g2)-col(cmd_g3), hv_linear_mw), alias(col(load1)-col(renew1)-col(renew2)-col(cmd_g1), mg_exchange0), alias(0.0, mg_exchange1), alias(col(load2)-col(renew3)-col(cmd_g3), mg_exchange2), physical_units);'])
    payment_fields=[]
    for i in range(3):
        b=f'col(mg_base{i})'; delta=f'(col(mg_exchange{i})-{b})'
        positive=lambda x:f'(({x})+abs({x}))/2'
        negative=lambda x:f'(abs({x})-({x}))/2'
        payment_fields.append(f'alias(300*{positive(b)}-col(sell)*{negative(b)}+300*{positive(delta)}-col(sell)*{negative(delta)}+600*abs({delta}), mg_payment{i})')
    lines.append(f'payments = with_columns({", ".join(payment_fields)}, trades);')
    mt_move='+'.join(f'abs(col(cmd_g{i})-col({base}))' for i,base in enumerate(['base0','base1','base_g2','base2']))
    lines.extend([f'cost_parts = with_columns(alias(150*({mt_move}), mt_redispatch_cost), alias(600*abs(col(hv_mw)-col(hv_base_physical_mw)), balancing_cost), payments);',
                  'costs = with_columns(alias(col(mt_redispatch_cost)+col(balancing_cost), redispatch_cost), alias(100*(col(cmd_g0)+col(cmd_g1)+col(cmd_g2)+col(cmd_g3))+280*col(hv_mw)+col(mt_redispatch_cost)+col(balancing_cost), total_cost), cost_parts);'])
    profits=[]
    own=[f'(100*col(cmd_g{i})+150*abs(col(cmd_g{i})-col({base})))' for i,base in enumerate(['base0','base1','base_g2','base2'])]
    expressions=[f'300*col(load0)-{own[0]}-280*col(hv_mw)-col(balancing_cost)+col(mg_payment0)+col(mg_payment1)+col(mg_payment2)',f'200*col(load1)-{own[1]}-col(mg_payment0)',f'180-{own[2]}',f'200*col(load2)-{own[3]}-col(mg_payment2)']
    for i,expression in enumerate(expressions):
        profits.append(f'alias({expression}, profit{i})')
    lines.append(f'dispatch = with_columns({", ".join(profits)}, costs);')
    names=['training_commands','training_audit','training_solvers','plans','replay_commands','replay_audit','replay_solvers','physical_summary','physical_bus_phase','physical_branch_flow','physical_source_flow','physical_load_state','physical_generator_state','physical_transformer_winding_flow','physical_port_audit','snapshots','dispatch']
    lines.append(f'[{", ".join("native_"+n for n in names)}] = collect_frames({", ".join(names)});')
    script='\n\n'.join(lines)+'\n'
    (NATIVE / 'main.rss').write_text(script)
    (NATIVE / 'development.rss').write_text(script.replace('/native/validation.csv','/native/development.csv'))
    freeze_native_inputs()
    print('已生成原始场景、物理绑定和原生阶段图；没有执行训练或物理。')


def source_path(name):
    """快照键保持稳定；共享离线生成器和验收支持源显式列入身份。"""
    shared = {'shared_sources/aoe_build.py':DSS/'tools/aoe_build.py',
              'shared_sources/paper_support.py':DSS/'strategies/paper_reproductions/common.py'}
    return shared[name] if name in shared else ROOT/name


def freeze_native_inputs():
    """只冻结现有源和原始输入，不重新生成数据或执行求解。"""
    frozen = sorted((ROOT/'inputs').glob('*.json')) + sorted((ROOT/'aoes').glob('*')) + [ROOT/'model/Master.dss']
    frozen += [NATIVE/name for name in ['main.rss','development.rss','development.csv','validation.csv','bindings.csv','network.dss','static_projection.json']]
    frozen += sorted(ROOT.glob('*.py'))
    sources = {str(path.relative_to(ROOT)):path for path in frozen if path.is_file()}
    for name in ['shared_sources/aoe_build.py','shared_sources/paper_support.py']:
        sources[name] = source_path(name)
    hashes = {name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in sources.items()}
    snapshot = NATIVE/'input_snapshot'
    # 在空目录构建当前快照，避免已移除的历史宿主或测试残留。
    with tempfile.TemporaryDirectory(prefix='input_snapshot_',dir=NATIVE) as directory:
        temporary = Path(directory)/'snapshot'
        temporary.mkdir()
        for name,path in sources.items():
            target = temporary/name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(path,target)
        if snapshot.exists(): shutil.rmtree(snapshot)
        shutil.move(str(temporary),snapshot)
    (NATIVE/'input_manifest.json').write_text(json.dumps({'input_hashes':hashes,'purpose':'离线生成身份；不包含运行结果或可执行文件身份'},ensure_ascii=False,indent=2)+'\n')
    return json.loads((NATIVE/'input_manifest.json').read_text())


if __name__ == '__main__':
    generate()
