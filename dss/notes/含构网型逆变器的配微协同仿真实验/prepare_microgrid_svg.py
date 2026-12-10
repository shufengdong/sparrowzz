"""按已核验连接重新排版微网教学SVG，提高投影可读性。"""

import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent
NS='http://www.w3.org/2000/svg'
ET.register_namespace('',NS)
source=json.loads((ROOT/'assets/case-v3/topology-check.json').read_text())
positions={'97':(50,270),'197':(210,270),'101':(400,270),'105':(650,270),'108':(900,270),'300':(1160,270),
           '102':(400,140),'103':(560,140),'104':(720,140),'106':(650,390),'107':(800,390),
           '109':(900,140),'110':(1030,140),'111':(1160,140),'112':(1030,40),'113':(1160,40),'114':(1280,40),
           'stobus':(400,390),'pvbus':(900,390)}
root=ET.Element('{'+NS+'}svg',width='1360',height='500',viewBox='0 0 1360 500',role='img')
def add(parent,tag,**attrs):return ET.SubElement(parent,'{'+NS+'}'+tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
def text(x,y,value,size=25,fill='#003F88',anchor='start',weight=600):
 e=add(root,'text',x=x,y=y,font_family='Noto Sans CJK SC, Microsoft YaHei, sans-serif',font_size=size,fill=fill,text_anchor=anchor,font_weight=weight);e.text=value
add(root,'title').text='IEEE123微网实际连接的横向教学图'
add(root,'desc').text='保留18个微网母线、上游97和18条边；重新布局以便投影阅读，不改变连接、对象或额定值。'
add(root,'rect',width=1360,height=500,fill='white')
selected=[e for e in source['连接元件'] if set(e['buses'])<=positions.keys() and ('97' not in e['buses'] or e['name']=='line.sw5')]
assert len(selected)==18
for e in selected:
 a,b=e['buses'];x1,y1=positions[a];x2,y2=positions[b];c='#B58B47' if e['name']=='line.sw5' else '#003F88'
 g=add(root,'g',id='edge-'+e['name'],data_bus_from=a,data_bus_to=b,data_element=e['name'])
 add(g,'line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=c,stroke_width=4)
 mx,my=(x1+x2)/2,(y1+y2)/2
 if e['kind']=='transformer':
  for offset in [-7,7]:add(g,'circle',cx=mx,cy=my+offset,r=11,fill='white',stroke=c,stroke_width=2.5)
  text(mx+21,my+7,'TSto1' if 'tsto' in e['name'] else 'TPV1',20)
 elif e['name'] in ['line.sw5','line.l104','line.l107']:
  add(g,'rect',x=mx-7,y=my-7,width=14,height=14,fill='white',stroke=c,stroke_width=3)
  if e['name']=='line.sw5':text(mx,my-25,'sw5 / PCC',22,c,'middle')
  else:text(mx+18,my+7,e['name'].split('.')[1].upper(),21)
for bus,(x,y) in positions.items():
 c='#7955A3' if bus in ['102','103','104'] else '#BD7414' if bus in ['106','107'] else '#2375B8' if bus in ['109','111','112','113','114'] else '#003F88'
 g=add(root,'g',id='bus-'+bus,data_bus=bus);add(g,'circle',cx=x,cy=y,r=6.5,fill=c)
 label={'stobus':'StoBus','pvbus':'PVBus'}.get(bus,bus)
 text(x+12,y-13,label,27,c)
for x,label1,label2 in [(400,'储能 0.48 kV','800 kW / 800 kVA / 6000 kWh'),(900,'光伏 0.48 kV','800 kW / 800 kVA')]:
 add(root,'line',x1=x,y1=397,x2=x,y2=422,stroke='#003F88',stroke_width=3)
 add(root,'rect',x=x-160,y=422,width=320,height=70,rx=9,fill='#EEF3FA',stroke='#003F88',stroke_width=1.5)
 text(x,448,label1,23,anchor='middle');text(x,477,label2,19,anchor='middle',weight=400)
text(445,205,'关键 C相 · 100 kW',23,'#7955A3')
text(735,415,'重要 B相 · 80 kW',20,'#BD7414',anchor='middle')
text(1100,205,'普通 A相 · 140 kW',22,'#2375B8',anchor='middle')
text(1200,440,'接入变压器',18,'#63758B',anchor='middle',weight=400)
text(1200,472,'1 MVA / 台',18,'#63758B',anchor='middle',weight=400)
add(root,'metadata').text=json.dumps({'source':'assets/case-v3/topology-check.json','bus_count':19,'edge_count':18,'note':'按同一连接重新布局，非原图像素裁剪。'},ensure_ascii=False)
ET.indent(root);out=ROOT/'assets/figures/topology-micro-wide.svg';ET.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True)
assert len({e.get('data-bus') for e in root.iter() if e.get('data-bus')})==19
assert {(e.get('data-bus-from'),e.get('data-bus-to')) for e in root.iter() if e.get('data-bus-from')}=={tuple(e['buses']) for e in selected}
print('微网教学SVG：19母线、18连接，与核验模型一致。')
