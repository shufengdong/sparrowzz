#!/usr/bin/env python3
"""独立OpenDSS GFL单点核对：保留原始相序、端口符号和不同功率支路定义。"""

import argparse
import hashlib
import json
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--deps', default='/tmp/ieee123-oracle-deps')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    sys.path.insert(0, args.deps)
    import opendssdirect as dss

    case_dir = Path(__file__).resolve().parent.parent
    output = (args.output or case_dir / 'experiments/native_spot_check.json').resolve()
    probe_path = case_dir / 'experiments/physics-probes.json'
    psa_probe = json.loads(probe_path.read_text())
    selected = next(case for case in psa_probe['cases'] if case['input']['grid_connected'] and case['input']['pv_kw'] == 300.0)
    expected_input = dict(grid_connected=True, load_factor=1.0, phase_factor=[1.0, 1.0, 1.0],
                          pv_kw=300.0, battery_kw=0.0, soc=0.8, normal_on=True, important_on=True)
    if selected['input'] != expected_input:
        raise RuntimeError('PSA证据输入与目标单点不一致')
    psa = selected['result']

    def command(text):
        dss.Text.Command(text)
        error = dss.Error.Number()
        if error:
            raise RuntimeError(f'{text}: {dss.Error.Description()}')

    def transformer_taps():
        rows = {}
        for name in dss.Transformers.AllNames():
            dss.Transformers.Name(name)
            taps = []
            for winding in range(1, dss.Transformers.NumWindings() + 1):
                dss.Transformers.Wdg(winding)
                taps.append(dss.Transformers.Tap())
            rows[name] = taps
        return rows

    command(f'Compile "{case_dir / "templates/gfl.dss"}"')
    initial_taps = transformer_taps()
    # 与PSA冻结自动调档的设置一致，并以Off禁止控制队列执行。
    for name in dss.RegControls.AllNames():
        command(f'Edit RegControl.{name} band=1e12 revband=1e12 vlimit=0 maxtapchange=0 reversible=no cogen=no')
    command('Edit PVSystem.myPV irradiance=0.375')
    command('Edit Storage.mystorage dispmode=external state=idling kW=0 %stored=80')
    command('Close Line.sw5 terminal=1')
    command('Close Line.L107 terminal=1')
    command('Close Line.L104 terminal=1')
    command('Set mode=snapshot controlmode=off algorithm=normal tolerance=1e-8 maxiterations=1000 maxcontroliter=100')
    dss.Solution.Solve()
    if not dss.Solution.Converged():
        raise RuntimeError('原生OpenDSS没有收敛，禁止发布为通过的reference')
    final_taps = transformer_taps()
    if initial_taps != final_taps:
        raise RuntimeError('原生求解中调压器或变压器tap发生改变')

    def element(name):
        if dss.Circuit.SetActiveElement(name) < 0:
            raise RuntimeError(f'缺少原生元件{name}')
        powers = dss.CktElement.Powers()
        count = dss.CktElement.NumConductors()
        terminals = dss.CktElement.NumTerminals()
        nodes = dss.CktElement.NodeOrder()
        buses = dss.CktElement.BusNames()
        rows = []
        for terminal in range(terminals):
            for conductor in range(count):
                offset = terminal * count + conductor
                rows.append(dict(terminal=terminal + 1, conductor=conductor + 1,
                                 bus=buses[terminal], node=nodes[offset],
                                 p_into_element_kw=powers[2 * offset], q_into_element_kvar=powers[2 * offset + 1]))
        return dict(name=name, buses=buses, node_order=nodes, num_conductors=count, rows=rows)

    elements = {name: element(name) for name in ['Line.sw5', 'PVSystem.myPV', 'Storage.mystorage', 'Transformer.TPV1', 'Transformer.TSto1']}
    pcc_rows = [row for row in elements['Line.sw5']['rows'] if row['terminal'] == 1 and row['node'] in [1, 2, 3]]
    if [row['node'] for row in pcc_rows] != [1, 2, 3] or elements['Line.sw5']['buses'] != ['97', '197']:
        raise RuntimeError('原生sw5相序或方向与证据不符')
    native_pcc = [row['p_into_element_kw'] for row in pcc_rows]

    def injection(name):
        rows = [row for row in elements[name]['rows'] if row['terminal'] == 1 and row['node'] in [1, 2, 3]]
        return [-row['p_into_element_kw'] for row in rows], [-row['q_into_element_kvar'] for row in rows]

    pv_conductor_p, pv_conductor_q = injection('PVSystem.myPV')
    storage_p, storage_q = injection('Storage.mystorage')
    native_voltages = {}
    for bus in dss.Circuit.AllBusNames():
        dss.Circuit.SetActiveBus(bus)
        nodes = dss.Bus.Nodes()
        volts = dss.Bus.VMagAngle()
        per_unit = dss.Bus.puVmagAngle()
        for index, node in enumerate(nodes):
            if node in [1, 2, 3]:
                native_voltages[(bus.lower(), str(node))] = dict(bus=bus, phase=str(node), v_v=volts[2 * index], v_pu=per_unit[2 * index])
    voltage_comparison = []
    for row in psa['bus_voltages']:
        native = native_voltages[(row['bus'].lower(), row['phase'])]
        voltage_comparison.append(dict(bus=row['bus'], phase=row['phase'], psa_v_v=row['v_v'], native_v_v=native['v_v'],
                                       error_v=row['v_v'] - native['v_v'], psa_v_pu=row['v_pu'], native_v_pu=native['v_pu'],
                                       error_pu=row['v_pu'] - native['v_pu']))
    if len(voltage_comparison) != 284:
        raise RuntimeError('对比母线相电压行数发生变化，须重新核验覆盖范围')

    def compare(psa_values, native_values):
        error = [left - right for left, right in zip(psa_values, native_values)]
        return dict(psa=psa_values, native=native_values, error=error, max_abs_error=max(map(abs, error)))

    high_side = {}
    for name in ['Transformer.TPV1', 'Transformer.TSto1']:
        rows = [row for row in elements[name]['rows'] if row['terminal'] == 2 and row['node'] in [1, 2, 3]]
        high_side[name] = dict(bus=rows[0]['bus'], phase_injection_kw=[-row['p_into_element_kw'] for row in rows],
                               phase_injection_kvar=[-row['q_into_element_kvar'] for row in rows])

    comparison = dict(pcc_phase_kw=compare(psa['pcc_kw'], native_pcc),
                      storage_terminal_phase_kw=compare(psa['battery_phase_kw'], storage_p),
                      storage_terminal_phase_kvar=compare(psa['battery_phase_kvar'], storage_q),
                      pv_total_kw=compare([psa['pv_kw']], [sum(pv_conductor_p)]),
                      voltage_max_abs_error_v=max(abs(row['error_v']) for row in voltage_comparison),
                      voltage_max_abs_error_pu=max(abs(row['error_pu']) for row in voltage_comparison))
    passed = (comparison['pcc_phase_kw']['max_abs_error'] < 1e-4
              and comparison['storage_terminal_phase_kw']['max_abs_error'] < 1e-4
              and comparison['pv_total_kw']['max_abs_error'] < 1e-4
              and comparison['voltage_max_abs_error_v'] < 1e-3)
    sources = [case_dir / 'templates/gfl.dss', case_dir / 'IEEELineCodes.DSS', *sorted((case_dir / 'source').glob('*'))]
    hashes = {str(path.relative_to(case_dir)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources if path.is_file()}
    evidence = dict(
        purpose='仅GFL静态单点的独立OpenDSS数值核对，不对GFM声明原生数值等价',
        passed=passed, input=expected_input, version=dss.Basic.Version(),
        settings=dict(native_algorithm='normal', native_tolerance=1e-8, native_max_iterations=1000,
                      native_converged=bool(dss.Solution.Converged()), native_iterations=dss.Solution.Iterations(),
                      control_mode='OFF', psa_algorithm='Newton', psa_line_model='exact', psa_tolerance=1e-8,
                      grid_forming=False, initial_taps=initial_taps, final_taps=final_taps),
        comparison=comparison, raw_native_elements=elements, native_high_side_transformer_injections=high_side,
        pv_phase_definition=dict(psa_delta_branch_kw=psa['pv_phase_kw'], native_terminal_conductor_kw=pv_conductor_p,
                                 native_terminal_conductor_kvar=pv_conductor_q,
                                 explanation='PSA的ibr_state逐Delta功率支路输出100kW，原生Powers逐相对地导体输出；两者总功率可直接对比，逐相数值定义不同，不能当作同一物理量相减'),
        interpretation='sw5取端口1、实际NodeOrder1/2/3、97→197正输入，原生与PSA逐相一致。Delta/Wye变压器高压侧各相注入不等于低压Delta支路功率，且空闲Storage侧变压器存在相间有功交换，故不能由A140/B80/C100减去低压PV每支路100直接推导PCC各相。',
        voltage_comparison=voltage_comparison, source_sha256=hashes,
        reproduction=dict(install='python3 /tmp/codex-ppt-pip.pyz install --target /tmp/ieee123-oracle-deps opendssdirect.py',
                          run='OPENBLAS_NUM_THREADS=1 python3 sparrowzz/dss/strategies/ieee123_microgrid_aoe/experiments/native_spot_check.py',
                          dependencies_location='/tmp/ieee123-oracle-deps', modifies_system_packages=False))
    output.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(output=str(output), passed=passed, comparison=comparison), ensure_ascii=False, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
