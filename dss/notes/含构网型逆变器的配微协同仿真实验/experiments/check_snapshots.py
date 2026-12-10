"""独立核查两套tensoreval快照的输出身份和关键物理量。"""

import csv
import json
import sys
from pathlib import Path

root=Path(sys.argv[1])
report={}
for mode in ['gfl','gfm']:
    data=root/(mode+'-readable')
    status=list(csv.DictReader((data/'status.csv').open()))
    assert len(status)==1 and status[0]['converged']=='true',mode+'快照未收敛'
    volts=list(csv.DictReader((data/'volts.csv').open()))
    assert len(volts)==284,mode+'母线相数量不匹配'
    flows=[r for r in csv.DictReader((data/'pcc.csv').open()) if r['element'].lower()=='sw5']
    assert len(flows)==3 and {r['phase_from'] for r in flows}=={'1','2','3'}
    assert all(r['bus_from']=='97' and r['bus_to']=='197' for r in flows)
    gfm=list(csv.DictReader((data/'forming.csv').open()))
    power=[float(r['p_from'])/1000 for r in flows]
    if mode=='gfl':
        assert not gfm and all(p<0 for p in power),'本高光伏无策略并网点应出现反送'
    else:
        assert len(gfm)==3 and all(r['owner_class']=='Storage' for r in gfm)
        assert all(abs(p)<1e-9 for p in power),'离网联络仍有功率'
        assert sum(float(r['p']) for r in gfm)<0,'本高光伏构网点应吸收余光'
    report[mode]={'converged':True,'voltage_rows':len(volts),'pcc_kw':power,'gfm_rows':len(gfm)}
(root/'checks.json').write_text(json.dumps({'status':'passed','scope':'仅两套稳态快照，未执行全天AOE调度。','results':report},ensure_ascii=False,indent=2)+'\n')
print('两套快照检查通过；范围为单工作点，不代表全天运行。')
