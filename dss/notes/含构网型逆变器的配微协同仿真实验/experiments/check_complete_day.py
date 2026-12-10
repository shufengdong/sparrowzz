"""只读验收直接示例产生的一条完整日轨迹，兼容未压缩审计与电压文件。"""

import argparse
import csv
import gzip
import importlib.util
import json
import math
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT/'assets/case-v3/scripts'/filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--result', required=True, type=Path)
    parser.add_argument('--case', required=True, type=Path)
    parser.add_argument('--report', required=True, type=Path)
    args = parser.parse_args()
    args.result, args.case = args.result.resolve(), args.case.resolve()
    if args.report.exists():
        parser.error('检查报告目标必须不存在，请使用新文件名保留旧证据。')
    summary = json.loads((args.result/'summary.json').read_text())
    scenario = json.loads((args.case/'scenarios'/f"{summary['scenario']}.json").read_text())
    assert summary['complete_day'] and summary['steps']==1440
    assert summary['energy_commits']==1440
    assert summary['initialization_solver_calls']==int(summary['policy']=='optimized')
    assert summary['driver']=='psa.aoe_snapshot' and summary['strategy_location']=='aoe_csv'
    for filename in ['measurements.csv','devices.csv']:
        with (args.result/filename).open() as stream:
            for row in csv.DictReader(stream):
                for value in row.values():
                    try: number=float(value)
                    except ValueError: continue
                    if not math.isfinite(number):
                        raise ValueError(f'{filename}包含非有限值。')
    # 用临时目录适配正式批次验收器的布局，原始运行目录不写入、不改压缩格式。
    with tempfile.TemporaryDirectory(prefix='zjudss-day-check-') as temporary:
        suite = Path(temporary)
        run = suite/summary['scenario']/summary['policy']
        run.mkdir(parents=True)
        for source in args.result.iterdir():
            if source.is_file():
                (run/source.name).symlink_to(source)
        frozen = suite/'_inputs/case/scenarios'
        frozen.mkdir(parents=True)
        (frozen/f"{summary['scenario']}.json").write_text(json.dumps(scenario))
        for name in ['voltages.csv','control-passes.ndjson']:
            if not (run/(name+'.gz')).exists():
                with (run/name).open('rb') as source, gzip.open(run/(name+'.gz'),'wb') as target:
                    shutil.copyfileobj(source,target)
        electrical = module('course_electrical_audit','analyze_results.py').audit_run(run)
        assert electrical['passed'], electrical['issues']
        with (run/'measurements.csv').open() as stream:
            rows=list(csv.DictReader(stream))
        points={point['alias'] for point in json.loads((args.case/'points.json').read_text())['points']}
        events=[row['grid_available'] for row in scenario['actual']]
        errors, counts=module('course_stage_audit','verify_strategy_migration.py').audit_phases(run,rows,events,points)
        assert not errors, errors
    report={'status':'passed','result':str(args.result),'case':str(args.case),'electrical':electrical,
            'stage_scan_counts':counts,'energy_commits':1440,'initialization_solver_calls':summary['initialization_solver_calls'],
            'note':'独立复用冻结第三版电气/能量与阶段验收器，只读原始结果；不与旧版比对，不将不同策略参数要求为轨迹相同。'}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('完整日电气、能量、四阶段及单次提交检查通过：', args.report)


if __name__ == '__main__':
    main()
