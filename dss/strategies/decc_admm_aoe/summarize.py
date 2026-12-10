#!/usr/bin/env python3
"""把独立验收量导出为简表与可分享的标准SVG残差图。"""
import argparse
import csv
import json
import math
from pathlib import Path
from acceptance import validate


def summarize(path):
    path = Path(path).resolve()
    checked = validate(path)
    with (path/'summary.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['运行模式','集中式目标','ADMM目标','相对目标差','ADMM迭代次数','最终原始残差kW','最终对偶残差'])
        for mode,r in checked['modes'].items():
            w.writerow([mode,r['central']['objective'],r['admm']['objective'],r['relative_objective_gap'],r['iterations'],r['last_residual']['primal_inf_kw'],r['last_residual']['dual_inf']])
    result=json.loads((path/'result.json').read_text())
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="460" viewBox="0 0 1000 460">',
         '<rect width="1000" height="460" fill="white"/>',
         '<style>text{font-family:sans-serif;font-size:14px;fill:#263238}.title{font-size:20px}</style>']
    for col,mode in enumerate(['grid','island']):
        x0=70+col*490; y0=70; width=390; height=300
        hist=result[mode]['admm']['history']; n=len(hist)
        svg += [f'<text class="title" x="{x0}" y="35">{mode}：ADMM收敛</text>',f'<path d="M{x0},{y0}v{height}h{width}" fill="none" stroke="#455a64"/>']
        for exponent in range(-5,3):
            y=y0+height*(2-exponent)/7
            svg += [f'<path d="M{x0},{y}h{width}" stroke="#eceff1"/>',f'<text x="{x0-50}" y="{y+5}">1e{exponent}</text>']
        for key,color,label in [('primal_inf_kw','#1565c0','原始残差/kW'),('dual_inf','#c62828','标准对偶残差')]:
            points=[]
            for i,row in enumerate(hist):
                x=x0+width*i/max(n-1,1); y=y0+height*(2-max(-5,math.log10(max(row[key],1e-5))))/7
                points.append(f'{x:.3f},{y:.3f}')
            svg += [f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2"/>']
            offset=0 if key=='primal_inf_kw' else 180
            svg += [f'<rect x="{x0+offset}" y="402" width="20" height="3" fill="{color}"/>',f'<text x="{x0+offset+25}" y="408">{label}</text>']
        svg += [f'<text x="{x0}" y="390">1</text>',f'<text x="{x0+width-30}" y="390">{n}</text>',f'<text x="{x0+170}" y="440">迭代次数</text>']
    svg += ['</svg>']
    (path/'convergence.svg').write_text('\n'.join(svg)+'\n')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('output',type=Path); args=parser.parse_args()
    summarize(args.output)
