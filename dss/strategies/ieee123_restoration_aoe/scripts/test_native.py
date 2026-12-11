"""在已通过的原生证据副本上做篡改负例，保留拒绝原因与失败产物。"""
import argparse
import contextlib
import csv
import io
import json
from pathlib import Path
import shutil
import subprocess

from network import ROOT
from verify_native import verify_native


def edit_csv(path, mutate):
    with path.open(newline='') as stream:
        reader = csv.DictReader(stream)
        fields, rows = reader.fieldnames, list(reader)
    mutate(rows)
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def test_setpoint_response(binary, baseline, output):
    output.mkdir()
    original = (ROOT / 'native/main.rss').read_text()
    expression = 'independent_perturbed_snapshots = with_columns(alias(col(cmd_qdg2) + 1, cmd_qdg2), independent_snapshots);\n\n[independent_summary,'
    modified = original.replace('[independent_summary,', expression, 1)
    modified = modified.replace('storage, independent_snapshots, independent_bindings, pf_para);',
                                'storage, independent_perturbed_snapshots, independent_bindings, pf_para);', 1)
    assert modified != original and 'independent_perturbed_snapshots, independent_bindings' in modified
    program = output / 'perturbation.rss'
    program.write_text('// 负例：试验快照增加 dg2 无功 1 kvar，生产 AOE 发布保持原样。\n' + modified)
    execution = subprocess.run([str(binary), '--df', str(program), '--result-dir', str(output)],
                               cwd=ROOT.parents[3], capture_output=True, text=True)
    (output / 'execution.log').write_text(execution.stdout + execution.stderr)
    assert execution.returncode == 0, '真实设点响应试验 CLI 失败'
    def actual_q(directory):
        with (directory / 'native_independent_generator_state.csv').open(newline='') as stream:
            return sum(float(row['q']) for row in csv.DictReader(stream) if row['generator'] == 'dg2') / 1000
    delta = actual_q(output) - actual_q(baseline)
    assert abs(delta - 1) < 1e-8, '原生物理未跟随试验设点变化'
    try:
        verify_native(output)
    except AssertionError as exception:
        assert '缺少启动前执行身份' in str(exception), '裸 CLI 未按身份要求拒绝'
    else:
        raise AssertionError('裸 CLI 不应被标记为正式验证')
    reason = ''
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            verify_native(output, allow_probe=True)
    except AssertionError as exception:
        reason = str(exception)
    assert '端口回读与真实命令不同' in reason, '快照覆盖真实 AOE 命令未被拒绝'
    report = {'case': 'native_setpoint_response', 'rejected': True, 'actual_delta_kvar': delta, 'reason': reason}
    (output / 'setpoint_response.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report


def test_evidence(results, output, binary=None):
    results, output = Path(results).resolve(), Path(output).resolve()
    binary = Path(binary).resolve() if binary else None
    validation = json.loads((results / 'verification_native.json').read_text())
    assert validation['passed'] and validation.get('formal'), '负例必须基于已通过的正式原生结果'
    if output.exists() and any(output.iterdir()):
        raise RuntimeError('负例目录非空，拒绝覆盖')
    output.mkdir(parents=True, exist_ok=True)
    mapping = json.loads((ROOT / 'native/inventory.json').read_text())
    reference = json.loads((results / 'run.json').read_text())['independent']['physics']
    voltage = reference['voltages'][0]
    def bad_voltage(rows):
        row = next(row for row in rows if row['bus'].lower() == voltage['bus'] and int(row['phase']) == voltage['phase'])
        row['v_mag'] = .94 * mapping['voltage_bases_v'][voltage['bus']]
    def bad_port(rows):
        row = next(row for row in rows if row['table'] == 'line' and row['element'] == 'sw1')
        row['applied_json'] = 'true'
    def missing_line(rows):
        name = rows[0]['element']
        rows[:] = [row for row in rows if row['element'] != name]
    cases = [
        ('command_tampering', 'commands', lambda rows: rows[0].update(cmd_u49='0'), '命令表与执行审计不一致', None),
        ('port_tampering', 'port_audit', bad_port, '端口回读与真实命令不同', None),
        ('missing_port', 'port_audit', lambda rows: rows.pop(), '端口回读不完整', None),
        ('missing_line_measurement', 'branch_flow', missing_line, '实际带电线路量测不完整或存在多余线路', None),
        ('unsafe_voltage', 'bus_phase', bad_voltage, '原生运行独立验收未通过', 'independent 原生电压'),
        ('unsafe_reference_power', 'source_flow', lambda rows: rows[0].update(p='-500000'), '原生运行独立验收未通过', 'independent dg1 原生P容量'),
    ]
    report = []
    for name, table, mutate, expected_error, failed_check in cases:
        directory = output / name
        directory.mkdir()
        for source in sorted(results.glob('native_*.csv')):
            shutil.copy2(source, directory / source.name)
        shutil.copy2(results / 'execution_identity.json', directory / 'execution_identity.json')
        shutil.copytree(results / 'input_snapshot', directory / 'input_snapshot')
        with contextlib.redirect_stdout(io.StringIO()):
            baseline = verify_native(directory)
        assert baseline['passed'] and baseline['formal'], '负例副本未篡改时必须正式通过'
        edit_csv(directory / f'native_independent_{table}.csv', mutate)
        log = io.StringIO()
        rejected, error = False, ''
        try:
            with contextlib.redirect_stdout(log):
                verify_native(directory)
        except AssertionError as exception:
            error = str(exception)
            rejected = expected_error in error
        assert rejected, '未按预期拒绝：' + name + '：' + error
        if failed_check:
            native = json.loads((directory / 'verification_native.json').read_text())
            assert any(row['check'] == failed_check and not row['passed'] for row in native['checks']), '未触发指定安全门槛：' + name
        (directory / 'rejection.log').write_text(log.getvalue() + error + '\n')
        report.append({'case': name, 'baseline_formal_passed': True, 'rejected': rejected, 'reason': error, 'expected_failed_check': failed_check})
    if binary:
        report.append(test_setpoint_response(binary, results, output / 'native_setpoint_response'))
    result = {'passed': all(row['rejected'] for row in report), 'baseline': str(results), 'cases': report}
    (output / 'negative_cases.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    assert result['passed'], '篡改证据未被全部拒绝'
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--tensoreval-bin', type=Path)
    args = parser.parse_args()
    test_evidence(args.results, args.output, args.tensoreval_bin)
