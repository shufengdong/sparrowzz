#!/usr/bin/env python3
"""离线生成原生工作流、静态时段布局和物理端口绑定，不求解调度或潮流。"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
NETWORK = ['bus','line','linecode','load','transformer','voltage_source','motor','transformer_winding',
           'transformer_impedance','current_source','generator','ibr','switch','shunt','capacitor','reactor',
           'spectrum','control_profile','xy_curve','storage']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def location(path):
    try:
        return path.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return str(path.resolve())


def write_csv(path, fields, rows):
    with path.open('w',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=fields,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def extra_exports(cfg):
    exports = {'cmd_reference_bus':'1+island_mode'}
    for central in [False,True]:
        prefix = 'central_' if central else 'plan_'
        output = 'central_' if central else ''
        for bus in range(2,7):
            spec = cfg['devices'][str(bus)]
            for time in range(24):
                terms = [f'{prefix}g{bus}_{time}',f'{prefix}s{bus}_{time}',
                         format(spec['renew_kw'][time]-spec['load_kw'][time],'.17g')]
                if spec['battery']:
                    terms += [f'{prefix}d{bus}_{time}',f'(-{prefix}c{bus}_{time})']
                exports[f'cmd_{output}p{bus}_{time}'] = '('+'+'.join(terms)+')'
    return exports


def generate(output):
    output = Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    cfg = json.loads((ROOT/'input.json').read_text())
    lock = json.loads((ROOT/'validation-lock.json').read_text())
    assert digest(ROOT/'input.json')==lock['input_sha256'], '输入偏离冻结锁'
    assert digest(ROOT/'decc.dss')==lock['dss_sha256'], '物理模型偏离冻结锁'
    for name,value in lock['aoe_model_sha256'].items():
        assert digest(ROOT/'aoes'/name)==value, f'原AOE模型偏离冻结锁：{name}'
    omitted = {'set controlmode=off','set maxiterations=100','set tolerance=0.0000000001'}
    physical_lines = (ROOT/'decc.dss').read_text().splitlines()
    assert set(physical_lines[-3:])==omitted, '冻结运行设置不符合静态投影合同'
    (output/'network.dss').write_text('\n'.join(line for line in physical_lines if line not in omitted)+'\n')
    csv.field_size_limit(2_000_000)
    with (ROOT/'aoes/control.csv').open(newline='') as stream:
        rows = list(csv.reader(stream))
    exports = extra_exports(cfg)
    assert rows[-1][4]=='SET_POINTS', '最后动作必须是统一实际发布'
    rows[-1][6] += ';'+';'.join(f'{name}:{value}' for name,value in exports.items())
    with (output/'control.csv').open('w',newline='') as stream:
        csv.writer(stream,lineterminator='\n').writerows(rows)
    points = json.loads((ROOT/'aoes/control.points.json').read_text())
    points['outputs'].extend(exports)
    (output/'control.points.json').write_text(json.dumps(points,ensure_ascii=False,indent=2)+'\n')
    layout,bindings = [],[]
    for mode in ['grid','island']:
        for method in ['central','admm']:
            for time in range(24):
                identity = f'{mode}_{method}_{time+1:02}'
                layout.append({'request_id':identity,'scenario_id':mode,'method':method,'hour':time+1})
                def bind(table,element,column,source,scale=1.,offset=0.,index=-1):
                    bindings.append(dict(request_id=identity,table=table,element=element,column=column,
                                         source=source,scale=scale,offset=offset,index=index))
                prefix = 'central_' if method=='central' else ''
                for bus in range(2,7):
                    bind('load',f'net{bus}','p_nom',f'cmd_{prefix}p{bus}_{time}',-1000/3)
                    bind('load',f'net{bus}','q_nom','zero_var')
                bind('voltage_source','source','bus','source_bus')
    write_csv(output/'layout.csv',['request_id','scenario_id','method','hour'],layout)
    write_csv(output/'bindings.csv',['request_id','table','element','column','source','scale','offset','index'],bindings)
    quoted = lambda path: json.dumps(location(path),ensure_ascii=False)
    selections = ',\n    '.join(['alias(col(request_id), scenario_id)']+[f'col({name})' for name in points['outputs']]+['col(source_bus)'])
    program = f'''// 离线静态布局只含固定标识；调度、阶段与终止全部由真实AOE执行。
[bus, line, linecode, load, transformer, voltage_source, motor,
 transformer_winding, transformer_impedance, current_source, generator, ibr,
 switch, shunt, capacitor, reactor, spectrum, control_profile, xy_curve, storage, para]
 = import_dss({quoted(output/'network.dss')});
layout = import_df({quoted(output/"layout.csv")});
bindings = import_df({quoted(output/"bindings.csv")});
grid_input = df(alias("grid", request_id), alias(0.0, island_mode));
island_input = df(alias("island", request_id), alias(1.0, island_mode));
workflow_inputs = concat("vertical", grid_input, island_input);
workflow_spec = df(alias({quoted(output/'control.csv')}, model_csv),
 alias("island_mode", input_columns), alias(10000, max_scans));
[commands, audit, solvers] = aoe_workflow(workflow_inputs, workflow_spec);

// 参考源位置来自本次实际发布的命令；静态表仅转换母线标识。
reference_grid = df(alias(1.0, cmd_reference_bus), alias("b1", source_bus));
reference_island = df(alias(2.0, cmd_reference_bus), alias("b2", source_bus));
source_catalog = concat("vertical", reference_grid, reference_island);
commands_with_source = join(commands, source_catalog, "cmd_reference_bus", "cmd_reference_bus", "inner");
command_projection = select(
    {selections},
    commands_with_source
);
// layout只有场景、方法、小时和唯一快照编号，不包含计划或物理答案。
joined_snapshots = join(layout, command_projection, "scenario_id", "scenario_id", "inner");
snapshots = with_columns(alias(0.0, zero_var), joined_snapshots);
pf_para = with_columns(alias("exact", line_model), alias("normal", batch_method),
 alias(100, max_iter), alias(0.0000000001, tol), alias({480/(3**.5):.17g}, batch_voltage_base_v), para);
[summary, voltage, branches, sources, loads, generators, windings, ports] = ds_pf_batch(
 {', '.join(NETWORK)}, snapshots, bindings, pf_para);
[out_commands, out_audit, out_solvers, out_snapshots, out_summary, out_voltage,
 out_branches, out_sources, out_loads, out_generators, out_windings, out_ports]
 = collect_frames(commands, audit, solvers, snapshots, summary, voltage,
 branches, sources, loads, generators, windings, ports);
'''
    (output/'main.rss').write_text(program)
    identity = {'schema':1,'original':{name:digest(ROOT/name) for name in ['input.json','decc.dss','validation-lock.json']},
                'original_aoes':{p.name:digest(p) for p in sorted((ROOT/'aoes').glob('*')) if p.is_file()},
                'native':{p.name:digest(p) for p in sorted(output.iterdir()) if p.is_file() and p.name!='identity.json'},
                'exports':exports}
    (output/'identity.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2)+'\n')
    return identity


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'native')
    args = parser.parse_args()
    generate(args.output)
