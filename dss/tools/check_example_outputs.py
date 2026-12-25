#!/usr/bin/env python3
"""检查普通案例的 CSV 结果结构与有限值，不进行 OpenDSS 数值对标。"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys


def check_outputs(directory):
    """只读取指定结果目录，避免把输入快照误算为仿真输出。"""
    # AOE 审计的表达式可超过标准库默认 128 KiB，逐行读取时保留完整字段。
    csv.field_size_limit(sys.maxsize)
    tables = []
    total_rows = 0
    for path in sorted(Path(directory).glob('*.csv')):
        with path.open(newline='', encoding='utf-8-sig') as stream:
            rows = csv.reader(stream)
            header = next(rows, None)
            if not header or any(not name for name in header) or len(set(header)) != len(header):
                raise ValueError(f'结果表头无效：{path}')
            count = 0
            for number, row in enumerate(rows, 2):
                if len(row) != len(header):
                    raise ValueError(f'结果列数不符：{path}:{number}')
                values = dict(zip(header, row))
                for column, value in values.items():
                    try:
                        numeric = float(value)
                    except ValueError:
                        continue
                    # 生产结果用 NaN 表示未声明的无功限值，以及不适用的变压器绕组列。
                    winding = column.rsplit('_', 2)[0] if column.endswith(('_v_re', '_v_im', '_i_re', '_i_im')) else column.removesuffix('_tap')
                    optional_nan = column in {'q_min', 'q_max'} or (
                        winding in {'winding_1', 'winding_2'} and values.get(winding + '_phase') == '')
                    if not math.isfinite(numeric) and not (math.isnan(numeric) and optional_nan):
                        raise ValueError(f'结果含非有限值：{path}:{number}')
                count += 1
            tables.append({'name': path.name, 'rows': count})
            total_rows += count
    if total_rows == 0:
        raise ValueError(f'缺少非空 CSV 结果表：{directory}')
    return {'passed': True, 'acceptance': 'runtime', 'tables': tables, 'rows': total_rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--result-dir', type=Path, required=True)
    arguments = parser.parse_args()
    print(json.dumps(check_outputs(arguments.result_dir), ensure_ascii=False, indent=2))
