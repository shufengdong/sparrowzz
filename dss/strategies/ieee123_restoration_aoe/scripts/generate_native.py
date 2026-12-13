"""离线生成原生运行入口、候选设备和静态端口；不求解优化或潮流。"""
import csv
import hashlib
import json
from pathlib import Path

from network import ROOT, initialize, inventory, scenario, topology_commands
from verify import hashes

TABLES = 'bus line linecode load transformer voltage_source motor transformer_winding transformer_impedance current_source generator ibr switch shunt capacitor reactor spectrum control_profile xy_curve storage'.split()
MODES = ['independent', 'coordinated']
RESULTS = 'summary bus_phase branch_flow source_flow load_state generator_state transformer_winding_flow port_audit'.split()


def write_csv(path, fields, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def generate():
    frozen = json.loads((ROOT / 'inputs/frozen.json').read_text())
    assert frozen['input_hashes'] == hashes(), '冻结场景输入已变化'
    s = scenario()
    native = ROOT / 'native'
    native.mkdir(exist_ok=True)
    relative = ROOT.relative_to(ROOT.parents[3]).as_posix()
    # 候选端口在导入阶段保留，实际互斥启停只能由 AOE 发布的参考命令决定。
    roots = {name.removeprefix('cmd_reference_') for mode in MODES for name, value in topology_commands(s, mode).items()
             if name.startswith('cmd_reference_') and not name.startswith('cmd_reference_pu_') and value == 1}
    def expand(path):
        result = []
        for line in path.read_text().splitlines():
            line = line.split('!', 1)[0].strip()
            if not line:
                continue
            if line.lower().startswith('redirect '):
                target = line.split(None, 1)[1].strip()
                result.extend(expand(path.parent / target))
            else:
                result.append(line)
        return result
    dss_lines = ['! 冻结 IEEE123 的原生物理基准；源指令按原顺序离线展开。'] + expand(ROOT / 'source/IEEE123Master.dss') + [
                 'BatchEdit RegControl..* enabled=no', 'BatchEdit Capacitor..* enabled=no',
                 'BatchEdit Load..* model=1', 'Edit Line.sw7 bus2=300']
    for load in s['supplemental_loads']:
        dss_lines.append(f'New Load.{load["name"]} bus1={load["bus"]} phases={load["phases"]} conn=wye model=1 kv={load["kv"]} kw={load["kw"]} kvar={load["kvar"]}')
    for gen in s['generators']:
        bus = gen['bus'] + '.' + '.'.join(map(str, gen['phases']))
        phases = len(gen['phases'])
        dss_lines.append(f'New Generator.{gen["id"]} bus1={bus} phases={phases} conn=wye kv={4.16 if phases == 3 else 2.402} kw=0 kvar=0 model=1 vminpu=.8 vmaxpu=1.2')
        if gen['id'] in roots:
            dss_lines.append(f'New Vsource.{gen["id"]} bus1={bus} phases=3 basekv=4.16 pu=1 r1=.00001 x1=.00001 r0=.00001 x0=.00001')
    dss_lines += ['CalcVoltageBases']
    (native / 'base.dss').write_text('\n'.join(dss_lines) + '\n')
    groups, _ = inventory(s)
    dss = initialize(s)
    dss.Text.Command('calcvoltagebases')
    voltage_bases = {}
    for bus in dss.Circuit.AllBusNames():
        dss.Circuit.SetActiveBus(bus)
        voltage_bases[bus.lower()] = dss.Bus.kVBase() * 1000
    lines = list(dss.Lines.AllNames())
    transformers = list(dss.Transformers.AllNames())
    # 开关按 DSS 电气参数保留为带阻抗线路；导入探针验证此处的设备身份。
    mapping = {'voltage_bases_v': voltage_bases, 'groups': groups, 'resources': s['generators'], 'reference_candidates': sorted(roots),
               'line_names': lines, 'transformer_names': transformers, 'input_hashes': hashes()}
    (native / 'inventory.json').write_text(json.dumps(mapping, ensure_ascii=False, indent=2) + '\n')
    rss = ['// 一次 CLI 执行两个真实 AOE MILP，并逐一执行原生 PSA 交流潮流。',
           '[' + ', '.join(TABLES + ['para']) + f'] = import_dss("{relative}/native/base.dss");',
           'pf_para = with_columns(alias("exact", line_model), alias("normal", batch_method), alias(1e-10, tol), alias(100, max_iter), para);']
    outputs = []
    for mode in MODES:
        write_csv(native / f'{mode}_inputs.csv', ['request_id'], [{'request_id': mode}])
        write_csv(native / f'{mode}_spec.csv', ['model_csv', 'input_columns', 'workflow'],
                  [{'model_csv': f'{relative}/aoes/{mode}.csv', 'input_columns': '', 'workflow': 'false'}])
        bindings = []
        def bind(table, element, column, source, scale=1, offset=0):
            bindings.append(dict(table=table, element=element, column=column, source=source, scale=float(scale), offset=float(offset), index=-1))
        bind('voltage_source', 'source', 'enabled', 'cmd_utility_enabled')
        for name in lines:
            bind('line', name, 'enabled', 'cmd_line_enabled_' + name)
        for name in transformers:
            bind('transformer', name, 'enabled', 'cmd_transformer_enabled_' + name)
        for bus, group in groups.items():
            for name in group['loads']:
                bind('load', name, 'enabled', 'cmd_u' + bus)
        derived = []
        for gen in s['generators']:
            name = gen['id']
            resource, reference = 'cmd_resource_enabled_' + name, 'cmd_reference_' + name
            derived.append(f'alias(col({resource}) * (1 - col({reference})), native_generator_enabled_{name})')
            bind('generator', name, 'enabled', 'native_generator_enabled_' + name)
            bind('generator', name, 'p_nom', 'cmd_p' + name, 1000 / len(gen['phases']))
            bind('generator', name, 'q_nom', 'cmd_q' + name, 1000 / len(gen['phases']))
            if name in roots:
                derived.append(f'alias(col({resource}) * col({reference}), native_source_enabled_{name})')
                bind('voltage_source', name, 'enabled', 'native_source_enabled_' + name)
                if topology_commands(s, mode).get('cmd_reference_' + name):
                    bind('voltage_source', name, 'v_magnitude', 'cmd_reference_pu_' + name, 4160 / 3 ** .5)
        write_csv(native / f'{mode}_bindings.csv', ['table', 'element', 'column', 'source', 'scale', 'offset', 'index'], bindings)
        rss += [f'{mode}_inputs = import_df("{relative}/native/{mode}_inputs.csv");',
                f'{mode}_spec = import_df("{relative}/native/{mode}_spec.csv");',
                f'{mode}_bindings = import_df("{relative}/native/{mode}_bindings.csv");',
                f'[{mode}_commands, {mode}_audit, {mode}_solvers] = aoe_workflow({mode}_inputs, {mode}_spec);',
                f'{mode}_snapshots = with_columns(' + ', '.join(derived) + f', {mode}_commands);',
                '[' + ', '.join(mode + '_' + name for name in RESULTS) + '] = ds_pf_batch(' + ', '.join(TABLES) + f', {mode}_snapshots, {mode}_bindings, pf_para);']
        outputs += [mode + '_' + name for name in ['commands', 'audit', 'solvers'] + RESULTS]
    rss += ['[' + ', '.join('native_' + name for name in outputs) + '] = collect_frames(' + ', '.join(outputs) + ');']
    (native / 'main.rss').write_text('\n\n'.join(rss) + '\n')
    probe = ['// 仅验证导入设备、相别和候选源身份，不执行潮流。', rss[1]]
    for table in ['line', 'switch', 'voltage_source', 'generator', 'transformer']:
        probe.append(f'probe_{table} = select(col(name), {table});')
    (native / 'import_probe.rss').write_text('\n'.join(probe) + '\n')
    manifest = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(native.iterdir()) if path.is_file() and path.name != 'manifest.json'}
    (native / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(native / 'main.rss')


if __name__ == '__main__':
    generate()
