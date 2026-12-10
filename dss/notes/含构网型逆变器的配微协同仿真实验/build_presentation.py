"""组装浙大蓝原生可编辑实验课件，SVG原件与备注一并写入。"""

import hashlib
import json
import re
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from ppt_helpers import BLUE,INK,MUTED,PALE,GOLD,GREEN,FONT,MONO,color,text,box,line,bullets,header,takeaway,svg,equation,table

from dense_layouts import render_dense, FIT_RECORDS

ROOT=Path(__file__).resolve().parent
CONTENT=json.loads((ROOT/'content.json').read_text())
W,H=13.333333,7.5
VECTORS=[]
FORMULAS=[]


def nodes(slide,labels,x=.7,y=2.5,w=11.8,h=1.25,gap=.25,fill=PALE,fontsize=19):
    width=(w-gap*(len(labels)-1))/len(labels)
    for i,label in enumerate(labels):
        left=x+i*(width+gap)
        box(slide,left,y,width,h,fill,BLUE)
        text(slide,left+.12,y+.19,width-.24,h-.25,label,size=fontsize,fill=BLUE,bold=True,align=PP_ALIGN.CENTER)
        if i<len(labels)-1:line(slide,[(left+width,y+h/2),(left+width+gap-.04,y+h/2)],BLUE,1.5,True)
    return width


def lower_points(slide,points,y=6.3,size=14):
    width=12.1/len(points)
    for i,point in enumerate(points):
        text(slide,.65+i*width,y,width-.18,.62,point,size=size,fill=INK)


def comparison(slide,left,right):
    for x,title,items in [(.7,left[0],left[1]),(6.9,right[0],right[1])]:
        box(slide,x,2.1,5.7,3.65,'F6F9FD','D8E2EF')
        text(slide,x+.28,2.35,5.1,.55,title,size=28,fill=BLUE,bold=True)
        for i,item in enumerate(items):text(slide,x+.3,3.22+i*.67,5.05,.58,item,size=20)


def render_minute(slide):
    labels=[('场景与计划','负荷 / 光伏\n已发布计划'),('模式选择','并网 / 离网'),('AOE策略','功率指令\n负荷投切'),('三相网络求解','设备约束\n实际 P、Q'),('工作点验收','PCC / 容量\nSOC')]
    x0,y,ww,gap=.6,2.3,2.18,.30
    for i,(title,detail) in enumerate(labels):
        x=x0+i*(ww+gap);box(slide,x,y,ww,1.55,PALE,BLUE)
        text(slide,x+.10,y+.15,.35,.43,str(i+1),size=22,fill=BLUE,bold=True)
        text(slide,x+.48,y+.16,ww-.58,.45,title,size=17,fill=BLUE,bold=True)
        text(slide,x+.14,y+.77,ww-.28,.6,detail,size=17,align=PP_ALIGN.CENTER)
        if i<4:line(slide,[(x+ww,y+.78),(x+ww+gap-.03,y+.78)],BLUE,1.6,True)
    line(slide,[(11.50,3.85),(11.50,4.48),(6.65,4.48),(6.65,3.88)],GOLD,2,True)
    box(slide,7.15,4.21,3.85,.55,'FFFFFF',GOLD)
    text(slide,7.22,4.30,3.71,.35,'未通过：同一分钟内纠偏',size=17,fill=GOLD,bold=True,align=PP_ALIGN.CENTER)
    line(slide,[(12.3,3.85),(12.3,5.10)],GREEN,2,True)
    box(slide,8.20,5.1,4.5,.62,'FFFFFF',GREEN)
    text(slide,8.32,5.22,4.25,.37,'通过：提交一次SOC与结果',size=20,fill=GREEN,bold=True,align=PP_ALIGN.CENTER)
    line(slide,[(10.45,5.72),(10.45,6.13),(1.69,6.13),(1.69,3.88)],BLUE,2,True)
    box(slide,3.1,5.91,2.8,.45,'FFFFFF',BLUE)
    text(slide,3.22,5.98,2.56,.3,'时间推进 60 s',size=17,fill=BLUE,bold=True,align=PP_ALIGN.CENTER)
    takeaway(slide,'试算可以多次，时间与能量只推进一次。',6.47)


def render_detail(slide,item):
    n=item['number'];layout=item['layout'];p=item['points']
    if layout=='cover':
        line(slide,[(.8,.7),(12.55,.7)],BLUE,1.5)
        text(slide,.84,1.38,11.7,.5,'ZJUDSS  ·  配微协同仿真实验',size=18,fill=MUTED)
        text(slide,.8,2.25,11.9,1.8,'含构网型逆变器的\n配微协同仿真实验',size=43,fill=BLUE,bold=True)
        line(slide,[(.85,4.43),(5.2,4.43)],BLUE,2.5)
        text(slide,.85,5.0,8,.5,'报告人：董树锋',size=25)
        text(slide,.85,5.75,8,.5,'sgool.zju.edu.cn',size=22,fill=MUTED)
        return
    if layout=='closing':
        text(slide,.85,2.15,11.5,1.2,'请批评指正',size=55,fill=BLUE,bold=True)
        line(slide,[(.9,3.7),(5.5,3.7)],BLUE,2)
        text(slide,.9,4.2,10,.6,'董树锋  ·  sgool.zju.edu.cn',size=24)
        site=text(slide,.9,5.15,11,.55,'https://sgool.zju.edu.cn/zjudss/',size=24,fill=BLUE)
        site.text_frame.paragraphs[0].runs[0].hyperlink.address='https://sgool.zju.edu.cn/zjudss/'
        return
    if layout=='chapter':
        text(slide,.8,1.65,5,.7,item['chapter_number'],size=39,fill=BLUE,bold=True)
        text(slide,.8,2.72,11.5,1.02,item['title'],size=43,fill=BLUE,bold=True)
        line(slide,[(.85,4.15),(8.7,4.15)],BLUE,1.5)
        text(slide,.8,4.64,11.5,1,item['points'][0],size=25,fill=MUTED)
        text(slide,10.0,1.62,2.7,2.3,item['chapter_number'],size=105,fill='EEF3FA',bold=True)
        text(slide,.85,6.6,11.5,.35,'案例、概念与工具  →  电气模型  →  构网设备  →  时序推进  →  AOE控制  →  实验与学习',size=14,fill=MUTED)
        return
    header(slide,item['title'],item['chapter'],item.get('source',''))
    if render_dense(slide,item,ROOT,VECTORS,FORMULAS):return
    if layout=='agenda':
        for i,point in enumerate(p):
            text(slide,.82,1.95+i*.64,7.4,.5,point,size=24,fill=BLUE if i%2==0 else INK,bold=True)
        box(slide,9.0,2.4,3.15,3.25,PALE,None)
        text(slide,9.25,2.78,2.65,2.6,'看懂系统\n理解机制\n跑通基线\n修改并验证',size=25,fill=BLUE,bold=True)
        return
    if layout=='minute_loop':render_minute(slide);return
    if layout=='figure':
        path=ROOT/item['svg'];before=len(VECTORS)
        if n==6:
            svg(slide,path,.6,1.85,7.1,4.95,VECTORS,ROOT);bullets(slide,p,7.95,2.15,4.8,20,1.30)
        else:
            svg(slide,path,.65,1.82,12.0,4.62,VECTORS,ROOT);lower_points(slide,p,6.43,13.3)
        for record in VECTORS[before:]:record['slide']=n
        return
    if layout=='code' or layout=='filetree':
        code=item.get('code','');long=max(map(len,code.splitlines()),default=30)
        size=16 if long<76 else 14
        box(slide,.65,1.92,12.0,3.85,'F3F6FB','D8E2EF',False)
        shape=text(slide,.88,2.10,11.55,3.4,code,size=size,fill=INK,font=MONO)
        shape.name='可复制命令或代码'
        if item.get('code_note'):text(slide,.82,5.89,11.6,.35,item['code_note'],size=12.4,fill=MUTED)
        lower_points(slide,p,6.35,13.5)
        return
    if layout=='equation':
        bullets(slide,p,.65,2.06,4.42,19.5,1.28)
        eqs=item['equation'];box(slide,5.25,2.08,7.35,3.85,PALE,None)
        for i,eq in enumerate(eqs):
            size=25 if len(eq)<40 else 18 if len(eq)<70 else 15
            equation(slide,5.48,2.48+i*.75,6.85,.7,eq,size)
            FORMULAS.append({'slide':n,'text':eq,'format':'OfficeMath'})
        if item.get('formula_note'):text(slide,5.5,6.12,6.9,.60,item['formula_note'],size=14.5,fill=MUTED)
        return
    if layout=='table':
        table(slide,item['table'],y=2.05,h=3.45)
        lower_points(slide,p,6.12,15)
        return
    if layout in ['goals','three_questions','checklist','experiment_record','summary','evidence']:
        for i,point in enumerate(p):
            yy=2.0+i*1.40
            text(slide,.75,yy,.8,.72,f'{i+1:02}',size=33,fill=BLUE,bold=True)
            line(slide,[(1.8,yy+.02),(1.8,yy+.86)],'CBD9EA',1)
            text(slide,2.05,yy+.12,10.3,.90,point,size=25 if len(point)<30 else 22)
        return
    if layout=='architecture':
        comparison(slide,('概念：RSS与AOE',['RSS是我们创造的脚本语言','AOE是控制策略的结构化表达','由相应工具与运行引擎解析执行']),('工具：ZJUDSS与tensoreval',['ZJUDSS是系统','tensoreval是工具','tensoreval包含AOE运行引擎']))
        return
    if layout=='timescales':
        bars=[('日前计划','15 min / 段','预测、约束与经济目标'),('运行推进','60 s / 步','实际场景、模式与能量状态'),('同一步内','重复试算','控制—网络—验收')]
        for i,(a,b,c) in enumerate(bars):
            yy=2.05+i*1.4;box(slide,.7,yy,11.9,1.05,PALE,None,False)
            text(slide,.95,yy+.23,2.8,.5,a,size=26,fill=BLUE,bold=True)
            text(slide,4,yy+.23,3.0,.5,b,size=23,fill=BLUE)
            text(slide,7.2,yy+.23,5.1,.5,c,size=21)
        return
    if layout=='gfl_gfm':
        comparison(slide,('跟网型 GFL',['给定功率请求','上级网络提供电压参考','读取实际功率与限制']),('构网型 GFM',['建立电压参考','参与网络残差平衡','实际P/Q由电气求解确定']))
        takeaway(slide,'目标与实际量同时保存，用实际端口有功更新电量。')
        return
    if layout=='storage_specs':
        for i,(value,caption) in enumerate([('800 kW','有功额定值'),('800 kVA','视在功率容量'),('6000 kWh','额定能量')]):
            xx=.8+i*4.15;text(slide,xx,2.45,3.7,.8,value,size=34,fill=BLUE,bold=True,align=PP_ALIGN.CENTER);text(slide,xx,3.45,3.7,.6,caption,size=22,align=PP_ALIGN.CENTER)
        box(slide,.9,4.65,11.5,1.05,PALE,None)
        text(slide,1.1,4.93,11.1,.5,'初始SOC 60%  ·  最低20%  ·  充放电效率90%  ·  辅助消耗8 kW',size=20,align=PP_ALIGN.CENTER)
        return
    if layout=='busphase':
        bullets(slide,p,.65,2.1,5.2,21,1.28)
        for i,(label0,c) in enumerate([('A相  ·  端子1',BLUE),('B相  ·  端子2',GOLD),('C相  ·  端子3',GREEN)]):
            yy=2.5+i*1.05;line(slide,[(7.1,yy),(11.75,yy)],c,2.2);box(slide,8.4,yy-.22,2.0,.5,'FFFFFF',c);text(slide,8.45,yy-.13,1.9,.3,label0,size=16,fill=c,bold=True,align=PP_ALIGN.CENTER)
        return
    if layout=='line_model':
        bullets(slide,p,.65,2.1,5.15,21,1.3)
        line(slide,[(7.15,3.3),(8.5,3.3)],BLUE,2)
        box(slide,8.5,2.9,2.0,.8,PALE,BLUE,False);text(slide,8.65,3.1,1.7,.4,'串联 Z',size=22,fill=BLUE,bold=True,align=PP_ALIGN.CENTER)
        line(slide,[(10.5,3.3),(12.2,3.3)],BLUE,2)
        for xx in [7.6,11.7]:
            line(slide,[(xx,3.3),(xx,4.2)],BLUE,1.5);text(slide,xx-.65,4.35,1.3,.5,'Ysh / 2',size=18,fill=BLUE,align=PP_ALIGN.CENTER)
        text(slide,7.1,5.2,5.1,.6,'精确线路模型：保留两端并联导纳',size=19,fill=MUTED,align=PP_ALIGN.CENTER)
        return
    if layout=='transformer':
        nodes(slide,['0.48 kV\nDelta支路','接入变压器\n1 MVA','4.16 kV\n高压导体'],y=2.25,h=1.6,fontsize=23)
        bullets(slide,p,.8,4.45,11.8,20,.65)
        return
    if layout=='pv_chain':
        nodes(slide,['可用功率\n光照与场景','控制请求\n限发与约束','实际输出\n设备投切与电气结果'],y=2.2,h=1.55,fontsize=22)
        takeaway(slide,'800 kVA × 20% = 160 kW；低出力请求可能实际为0。',4.65)
        text(slide,.9,5.6,11.5,.6,'状态是否跨快照保留，必须按实际执行入口说明。',size=22,fill=MUTED)
        return
    if layout=='load_groups':
        rows=[['组别','额定需求','实际端口 / 母线'],['普通 A相','140 kW','L107 → 109、111—114'],['重要 B相','80 kW','L104 → 106、107'],['关键 C相','100 kW','102、103、104逐个验证']]
        table(slide,rows,y=2.0,h=3.5)
        takeaway(slide,'分级是案例定义；实际需求随场景倍率变化。')
        return
    if layout=='recovery_timing':
        text(slide,.85,2.05,11.6,.6,'v2：连续5次合格扫描 → 满足恢复计量门槛',size=25,fill=BLUE,bold=True)
        line(slide,[(1.5,4.0),(11.7,4.0)],BLUE,2,True)
        for i in range(5):
            xx=1.8+i*2.1;circle=slide.shapes.add_shape(MSO_SHAPE.OVAL,Inches(xx-.10),Inches(3.9),Inches(.2),Inches(.2));circle.fill.solid();circle.fill.fore_color.rgb=color(BLUE);circle.line.fill.background()
            text(slide,xx-.65,3.15,1.3,.5,f'第{i+1}次',size=20,fill=BLUE,bold=True,align=PP_ALIGN.CENTER)
            text(slide,xx-.75,4.4,1.5,.45,f't₀ + {i} min',size=18,align=PP_ALIGN.CENTER)
        takeaway(slide,'首次合格到第5次扫描：4个分钟间隔；不等同连续时间精确等待300 s。',5.7)
        return
    if layout=='mode_transition':
        comparison(slide,('并网',['sw5：闭合','储能：GFL','PCC：逐相量测与纠偏']),('离网',['sw5：断开','储能：GFM','PCC：边界功率为0']))
        takeaway(slide,'SOC等连续状态继承；模式和控制职责交接需要审计。')
        return
    if layout=='milp_variables':
        table(slide,[['每段变量','数量','意义'],['c / d / g','3＋3＋3','充电 / 放电 / 购电'],['pv / soc / mode','1＋1＋1','光伏 / 电量状态 / 二进制模式']],y=2.0,h=2.75)
        text(slide,.9,5.2,11.4,.9,'96 × 12 = 1152 个变量\n1056连续变量 ＋ 96二进制变量',size=27,fill=BLUE,bold=True,align=PP_ALIGN.CENTER)
        return
    if layout=='resources':
        table(slide,[['顺序','阅读资源','用途'],['1','案例README、技术与结果报告','先复现再读机制'],['2','CLI、RSS、函数与字段参考','对照实际输入输出'],['3','AOE模型、求解与状态实现','解释动作与物理结果']],y=2.0,h=3.55)
        takeaway(slide,'完整链接与文件入口集中在实验手册。')
        return
    if layout=='handoff':
        bullets(slide,p,.65,2.15,12.0,22,1.22)
        takeaway(slide,'AOE完整执行入口正在交付；最终命令必须实际复验后写入。',6.25)
        return
    diagrams={
        'capacity_loop':['设备动作','实际逐相P/Q','容量与SOC验收','纠偏 / 接受'],
        'actual_power':['计划目标','电气网络平衡','实际端口P/Q'],
        'iteration':['同一时刻输入','控制＋电气试算','约束检查','接受 / 继续'],
        'state_commit':['已接受状态','候选1 / 2 / 3','提交一次'],
        'aoe_structure':['事件条件','动作：求解 / 设点','设备与网络','真实反馈'],
        'aoe_planning':['计划请求','MILP候选','校验与发布','分钟执行'],
        'aoe_island':['当前能力','普通组 / 重要组','关键供电检查','按条件逐组恢复'],
        'binding':['物理对象与相别','点别名与策略','真实设备动作','接受与审计'],
        'results_layers':['预测计划','接受工作点','试探审计','汇总与复核'],
        'experiment_change':['保留基线','只改一项','同场景复跑','比较收益与代价'],
        'failure_tree':['输入与功能','优化与AOE','电气求解','接受与状态'],
        'ui_mapping':['资源与配置','确认执行','tensoreval计算','结果与比较'],
        'traceability':['异常结果','对象 / 相别 / 单位','控制与设备','约束与提交']}
    if layout in diagrams:
        labels=diagrams[layout];nodes(slide,labels,y=2.25,h=1.25,fontsize=18 if len(labels)==4 else 20)
        for i,point in enumerate(p):
            text(slide,.9,4.2+i*.69,11.8,.55,point,size=21)
        return
    bullets(slide,p,.8,2.15,11.8,24,1.32)


pres=Presentation();pres.slide_width=Inches(W);pres.slide_height=Inches(H)
for item in CONTENT['slides']:
    slide=pres.slides.add_slide(pres.slide_layouts[6])
    render_detail(slide,item)
    # 清除主题继承的阴影，保留用户选择的平整蓝白视觉。
    for shape in slide.shapes:
        style=shape._element.find(qn('p:style'))
        if style is not None:shape._element.remove(style)
        props=shape._element.find(qn('p:spPr'))
        if props is not None:
            for effect in list(props.findall(qn('a:effectLst'))):props.remove(effect)
            props.append(parse_xml('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))
    slide.notes_slide.notes_text_frame.text=item['notes']
    if item.get('status'):
        # 生产稿明确标识尚未对齐的接口，正式交付前必须解决。
        text(slide,9.65,6.88,3.0,.20,'生产稿：待最终AOE接口对齐',size=8.5,fill=MUTED,align=PP_ALIGN.RIGHT)

pres.core_properties.title=CONTENT['title'];pres.core_properties.subject='ZJUDSS系统中的配微协同仿真实验'
pres.core_properties.author='董树锋';pres.core_properties.keywords='ZJUDSS,tensoreval,AOE,IEEE123,GFM'
blocked=[s['number'] for s in CONTENT['slides'] if s.get('status')]
name=CONTENT['title']+('.production.draft.pptx' if blocked else '.pptx')
path=ROOT/name;pres.save(path)
manifest={'status':'production_draft' if blocked else 'assembled','pptx':name,'page_count':len(pres.slides),'native_editable_slides':len(pres.slides),
          'svg_embeddings':VECTORS,'editable_equations':FORMULAS,'speaker_notes':len(pres.slides),'pending_case_handoff_pages':blocked,
          'teaching_density':'教学密度修订计划.md','expanded_teaching_pages':sum(bool(s.get('teaching')) for s in CONTENT['slides']),
          'text_fit_checks':len(FIT_RECORDS),'minimum_fitted_font':min(r['font_size'] for r in FIT_RECORDS),'approved_format':'workflow_exception.json','approved_style':'style-options/style-d.png','pptx_sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
(ROOT/'assembly_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(f'已组装{len(pres.slides)}页原生可编辑生产稿，包含{len(VECTORS)}处SVG和{len(FORMULAS)}条可编辑公式。')
print(path)

(ROOT/'teaching_layout_checks.json').write_text(json.dumps({'checked_text_blocks':len(FIT_RECORDS),'blocks':FIT_RECORDS},ensure_ascii=False,indent=2)+'\n')
