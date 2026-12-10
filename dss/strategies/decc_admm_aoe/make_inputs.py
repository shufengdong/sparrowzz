#!/usr/bin/env python3
"""维护论文参数与公开补充的24小时预测，生成固定运行输入。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    load_shape = [0.70,0.66,0.62,0.60,0.62,0.68,0.80,0.95,1.05,1.08,1.10,1.05,1.00,0.98,1.00,1.08,1.18,1.28,1.30,1.22,1.10,0.98,0.86,0.76]
    solar = [0,0,0,0,0,0,0.02,0.12,0.34,0.62,0.84,0.96,1.0,0.94,0.78,0.55,0.30,0.10,0.01,0,0,0,0,0]
    wind = [0.60,0.64,0.67,0.70,0.68,0.62,0.55,0.47,0.40,0.35,0.32,0.30,0.28,0.30,0.34,0.42,0.50,0.58,0.66,0.72,0.75,0.73,0.68,0.64]
    price = [8.65,8.11,8.25,8.10,8.14,8.13,8.34,9.35,12.0,9.19,12.3,20.7,26.82,27.35,13.81,17.31,16.42,9.83,8.63,8.87,8.35,16.44,16.19,8.87]
    devices = {}
    for b, name, pm, first, last, load, pv, wt in [
        (2,'fuel_cell_4',30,.4531,.6885,12,10,0),
        (3,'microturbine_1',30,.2172,.3016,22,15,10),
        (4,'microturbine_2',30,.1324,.1880,25,65,0),
        (5,'diesel_3',30,.1284,.1541,20,15,10),
        (6,'fuel_cell_5',60,.3359,.5239,10,10,0),
    ]:
        devices[str(b)] = {'battery': b in [2,3,4,5], 'dg': {'type':name,'pmax':pm,'a':(last-first)/(2*pm),'b':first},
            'load_kw':[round(load*s,5) for s in load_shape], 'renew_kw':[round(pv*s+wt*w,5) for s,w in zip(solar,wind)],
            'pv_capacity_kw':pv,'wind_capacity_kw':wt}
    cfg = {'schema':1,'case':'DECC六节点凸连续调度','dt_hours':1,'hours':24,'base_kv':0.48,'source_pu':1.01,'planning_voltage_min_pu':0.96,'planning_voltage_max_pu':1.04,
        'grid_limit_kw':300,'line_limit_kw':250,'price_dollar_kwh':[p/100 for p in price],
        'battery':{'power_kw':100,'energy_kwh':200,'energy_min_kwh':50,'energy_max_kwh':190,'energy_initial_kwh':100,'energy_terminal_kwh':100,'eta_charge':.95,'eta_discharge':.95,'degradation':.02},
        'lines':[{'from':i+1,'to':i+2,'r_ohm':r,'x_ohm':x} for i,(r,x) in enumerate([(.0205,.0284),(.0644,.0667),(.0205,.0284),(.0644,.0667),(.0205,.0284)])],
        'devices':devices,'admm':{'rho':.01,'primal_tolerance_kw':.1,'dual_tolerance':.005,'max_iterations':600},
        'physical':{'local_reactive_compensation':True,'island_loss_reserve_bus':2,'island_loss_reserve_kw':10},
        'acceptance':{'objective_relative_gap_max':.01,'primal_inf_max_kw':.1,'dual_inf_max':.005}}
    (ROOT/'input.json').write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
    lines = ['! DECC六节点平衡三相模型；线路阻抗采用论文表1，基准电压为补充参数。',
        'clear','new circuit.decc phases=3 bus1=b1 basekv=0.48 pu=1.01 frequency=60',
        'edit vsource.source r1=0.000001 x1=0.000001 r0=0.000001 x0=0.000001']
    for k,l in enumerate(cfg['lines']):
        lines.append(f"new line.l{k+1} phases=3 bus1=b{l['from']} bus2=b{l['to']} r1={l['r_ohm']} x1={l['x_ohm']} r0={l['r_ohm']} x0={l['x_ohm']} c1=0 c0=0 length=1 units=none normamps={250/(3**.5*.48):.12f}")
    for b in range(2,7):
        lines.append(f'new load.net{b} phases=3 bus1=b{b} kv=0.48 kw=0 kvar=0 model=1 vminpu=0.8 vmaxpu=1.2')
    lines += ['set voltagebases=[0.48]','calcvoltagebases','set controlmode=off','set maxiterations=100','set tolerance=0.0000000001']
    (ROOT/'decc.dss').write_text('\n'.join(lines)+'\n')


if __name__ == '__main__':
    main()
