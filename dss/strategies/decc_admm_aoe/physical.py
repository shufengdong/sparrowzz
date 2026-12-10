"""使用冻结DSS和最终设备计划重新计算交流潮流，不依赖汇总物理字段。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'paper_reproductions'))
from common import load_dss

def physics(cfg, plan, mode, dss_model):
    dss = load_dss()
    dss.Text.Command(f'compile [{dss_model}]')
    if mode == 'island':
        dss.Text.Command('edit vsource.source bus1=b2')
    records = []
    for t in range(24):
        for b in range(2,7):
            dss.Loads.Name(f'net{b}')
            dss.Loads.kW(-plan[str(b)][t]['p'])
            dss.Loads.kvar(0)
        dss.Solution.Solve()
        volts = dss.Circuit.AllBusMagPu()
        slack = -dss.Circuit.TotalPower()[0]
        loss = dss.Circuit.Losses()[0]/1000
        loading = []
        for k in range(1,6):
            dss.Lines.Name(f'l{k}')
            amps = dss.Lines.NormAmps()
            dss.Circuit.SetActiveElement(f'line.l{k}')
            loading.append(max(dss.CktElement.CurrentsMagAng()[::2])/amps)
        reserve = slack if mode == 'island' else 0
        if mode == 'island' and (reserve < -.1001 or reserve > min(cfg['physical']['island_loss_reserve_kw'],cfg['devices']['2']['dg']['pmax']-plan['2'][t]['g'])+.1001):
            raise RuntimeError(f'第{t+1}小时离网损耗备用不足：{reserve}')
        records.append({'hour':t+1,'converged':bool(dss.Solution.Converged()),'vmin_pu':min(volts),'vmax_pu':max(volts),
            'line_loading_max':max(loading),'slack_kw':slack,'loss_kw':loss,'external_import_kw':slack if mode=='grid' else 0,
            'loss_reserve_kw':reserve,'source_kvar':-dss.Circuit.TotalPower()[1],
            'power_balance_error_kw':abs(slack+sum(plan[str(b)][t]['p'] for b in range(2,7))-loss)})
    return records

