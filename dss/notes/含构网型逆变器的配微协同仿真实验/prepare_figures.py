"""从版本化真实结果生成课件SVG子图，并保留拓扑的原生矢量内容。"""

import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

ROOT=Path(__file__).resolve().parent
CASE=ROOT/'assets/case-v3'
OUT=ROOT/'assets/figures'
OUT.mkdir(parents=True,exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
plt.rcParams.update({'font.family':FontProperties(fname=FONT).get_name(),'font.size':14,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.labelcolor':'#16283F','text.color':'#16283F',
                     'axes.edgecolor':'#A3B5C8','xtick.color':'#63758B','ytick.color':'#63758B',
                     'svg.fonttype':'none','axes.prop_cycle':plt.cycler(color=['#003F88','#B58B47','#2E7D5B','#8A5EA0']),
                     'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})


def read(scenario,policy='optimized'):
    return list(csv.DictReader((CASE/f'results/v3/{scenario}/{policy}/measurements.csv').open()))


def values(rows,key):
    return [float(r[key]) for r in rows]


def finish(fig,name):
    fig.align_ylabels()
    fig.savefig(OUT/f'{name}.svg',bbox_inches='tight')
    fig.savefig(OUT/f'{name}.png',dpi=140,bbox_inches='tight')
    plt.close(fig)


def grid(ax,xlim=(0,24)):
    ax.grid(axis='y',alpha=.2)
    ax.set_xlim(*xlim)
    ax.set_xlabel('时间 / h')


def shade(ax):
    ax.axvspan(10,16,color='#EEF3FA',alpha=.9,zorder=-10)


scenario=json.loads((CASE/'scenarios/tou__normal.json').read_text())
actual=scenario['actual']
x=[r['minute']/60 for r in actual]
fig,axes=plt.subplots(3,1,figsize=(12.4,4.7),layout='constrained',sharex=True)
axes[0].plot(x,[r['tariff'] for r in actual],label='实际电价')
axes[0].set_ylabel('元 / kWh')
axes[1].plot(x,[320*r['load_factor'] for r in actual],label='正常三相额定需求曲线')
axes[1].set_ylabel('负荷 / kW')
axes[2].plot(x,[r['pv_available_kw'] for r in actual],label='可用光伏')
axes[2].set_ylabel('光伏 / kW')
for ax in axes:
    grid(ax);shade(ax);ax.legend(loc='upper left',frameon=False)
axes[0].text(10.2,.92,'离网区间 10:00—16:00',transform=axes[0].get_xaxis_transform(),va='top',fontsize=12,color='#63758B')
finish(fig,'input-timeline')

r=read('tou__normal');h=values(r,'hour')
fig,axes=plt.subplots(3,1,figsize=(12.4,4.7),layout='constrained',sharex=True)
axes[0].plot(h,values(r,'plan_battery_kw'),'--',label='日前计划')
axes[0].plot(h,values(r,'actual_battery_kw'),label='实际储能')
axes[0].set_ylabel('储能 / kW')
for p in ['a','b','c']:axes[1].plot(h,values(r,f'pcc_{p}_kw'),label=f'PCC {p.upper()}相')
axes[1].axhline(0,color='#63758B',lw=.8);axes[1].set_ylabel('PCC / kW')
axes[2].plot([t+1/60 for t in h],[100*v for v in values(r,'soc_end')],label='区间末SOC')
axes[2].set_ylabel('SOC / %')
for ax in axes:
    grid(ax);shade(ax);ax.legend(ncol=3,loc='upper left',frameon=False,fontsize=12)
finish(fig,'normal-operation')

fig,axes=plt.subplots(2,2,figsize=(12.4,4.7),layout='constrained',sharex='col')
for col,(left,right,title) in enumerate([(9.8,10.3,'10:00 转离网'),(15.8,16.3,'16:00 恢复并网')]):
    axes[0,col].set_title(title,fontsize=16,color='#003F88')
    for p in ['a','b','c']:axes[0,col].step(h,values(r,f'pcc_{p}_kw'),where='post',label=p.upper()+'相')
    axes[1,col].step(h,values(r,'actual_battery_kw'),where='post',label='实际储能')
    axes[1,col].axhline(0,color='#63758B',lw=.8)
    axes[0,col].set_ylabel('PCC / kW');axes[1,col].set_ylabel('储能 / kW')
    for row in [0,1]:grid(axes[row,col],(left,right));axes[row,col].legend(frameon=False,fontsize=12,ncol=3)
finish(fig,'mode-transitions')

r=read('island_cloud');h=values(r,'hour')
fig,axes=plt.subplots(3,1,figsize=(12.4,4.7),layout='constrained',sharex=True)
axes[0].plot(h,values(r,'pv_available_kw'),'--',label='可用光伏');axes[0].plot(h,values(r,'actual_pv_kw'),label='实际光伏');axes[0].set_ylabel('光伏 / kW')
axes[1].plot(h,values(r,'actual_battery_kw'),label='实际储能');axes[1].set_ylabel('储能 / kW')
axes[2].plot([t+1/60 for t in h],[100*v for v in values(r,'soc_end')],label='区间末SOC');axes[2].set_ylabel('SOC / %')
for ax in axes:grid(ax,(11,14));ax.axvspan(12,13,color='#EEF3FA',zorder=-10);ax.legend(frameon=False,fontsize=12)
finish(fig,'cloud-operation')

r=read('island_load_surge');h=values(r,'hour')
fig,axes=plt.subplots(3,1,figsize=(12.4,4.7),layout='constrained',sharex=True)
for k,label in [('normal_requested_kw','普通A相'),('important_requested_kw','重要B相'),('critical_requested_kw','关键C相')]:
    axes[0].plot(h,values(r,k),label=label)
axes[0].set_ylabel('需求 / kW')
normal=[1 if row['normal_on'].lower()=='true' else 0 for row in r]
important=[3 if row['important_on'].lower()=='true' else 2 for row in r]
axes[1].step(h,normal,where='post',label='普通组');axes[1].step(h,important,where='post',label='重要组')
axes[1].set_yticks([0,1,2,3],['普通切除','普通投入','重要切除','重要投入']);axes[1].set_ylim(-.3,3.3)
axes[2].plot(h,values(r,'actual_battery_kw'),label='实际储能');axes[2].set_ylabel('储能 / kW')
for ax in axes:grid(ax,(10,16));ax.legend(frameon=False,fontsize=12,ncol=3)
for t,label in [(11,'普通切除'),(12,'重要切除'),(12+34/60,'重要恢复'),(13+4/60,'普通恢复')]:
    axes[2].axvline(t,color='#A3B5C8',ls=':',lw=1)
finish(fig,'shedding-operation')

r=read('grid_forecast_error');h=values(r,'hour')
fig,axes=plt.subplots(3,1,figsize=(12.4,4.7),layout='constrained',sharex=True)
for k,label,ls in [('plan_battery_kw','日前计划','--'),('command_battery_kw','执行指令',':'),('actual_battery_kw','实际储能','-')]:
    axes[0].plot(h,values(r,k),ls,label=label)
axes[0].set_ylabel('储能 / kW')
for p in ['a','b','c']:axes[1].plot(h,values(r,f'pcc_{p}_kw'),label=p.upper()+'相')
axes[1].set_ylabel('PCC / kW');axes[1].axhline(0,color='#63758B',lw=.8)
axes[2].plot(h,values(r,'requested_load_kw'),label='实际负荷需求');axes[2].plot(h,values(r,'pv_available_kw'),label='实际可用光伏');axes[2].set_ylabel('输入 / kW')
for ax in axes:grid(ax,(16,20));ax.axvspan(17,19,color='#EEF3FA',zorder=-10);ax.legend(frameon=False,fontsize=12,ncol=3)
finish(fig,'forecast-operation')

# 仅改变SVG视窗，不重画、改名或删除任何拓扑连接。
for name,box in [('topology-full',(40,150,1345,1260)),('topology-micro',(1400,150,990,1250))]:
    tree=ET.parse(CASE/'topology.svg');root=tree.getroot()
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    # 零起点视窗配平移组，提高Office与LibreOffice对局部SVG的兼容性。
    group=ET.Element('{http://www.w3.org/2000/svg}g', {'transform':f'translate({-box[0]} {-box[1]})'})
    for child in list(root):root.remove(child);group.append(child)
    root.append(group)
    # 去除Office不完整支持的白色文字描边，不改变编号与连接。
    for style in root.iter('{http://www.w3.org/2000/svg}style'):
        if style.text:style.text=style.text.replace('paint-order:stroke;stroke:#fff;stroke-width:5;stroke-linejoin:round;','stroke:none;')
    root.set('viewBox',f'0 0 {box[2]} {box[3]}');root.set('width',str(box[2]));root.set('height',str(box[3]))
    tree.write(OUT/f'{name}.svg',encoding='utf-8',xml_declaration=True)
print('已生成6组真实轨迹SVG/PNG及2份原生拓扑视窗。')
