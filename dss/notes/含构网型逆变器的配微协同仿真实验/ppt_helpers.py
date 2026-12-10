"""原生PPT的文字、形状、公式和SVG嵌入工具。"""

import hashlib
import math
from pathlib import Path
import xml.etree.ElementTree as ET
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

BLUE='003F88'
INK='16283F'
MUTED='63758B'
PALE='EEF3FA'
GOLD='B58B47'
GREEN='2E7D5B'
FONT='Noto Sans CJK SC'
MONO='DejaVu Sans Mono'
ASVG='http://schemas.microsoft.com/office/drawing/2016/SVG/main'
A14='http://schemas.microsoft.com/office/drawing/2010/main'
MATH='http://schemas.openxmlformats.org/officeDocument/2006/math'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def color(value):
    return RGBColor.from_string(value.lstrip('#'))


def text(slide,x,y,w,h,value,size=20,fill=INK,bold=False,align=None,font=FONT,margin=.02):
    shape=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    frame=shape.text_frame
    frame.clear();frame.word_wrap=True
    frame.margin_left=frame.margin_right=Inches(margin)
    frame.margin_top=frame.margin_bottom=Inches(margin)
    for i,line in enumerate(value.split('\n')):
        p=frame.paragraphs[0] if i==0 else frame.add_paragraph()
        p.space_after=Pt(5)
        p.line_spacing=1.12
        if align is not None:p.alignment=align
        run=p.add_run();run.text=line
        run.font.name=font;run.font.size=Pt(size);run.font.bold=bold;run.font.color.rgb=color(fill)
        rpr=run._r.get_or_add_rPr()
        ea=parse_xml(f'<a:ea xmlns:a="{A}" typeface="{FONT}"/>');rpr.append(ea)
    return shape


def box(slide,x,y,w,h,fill=PALE,line=BLUE,radius=True,lw=1.2):
    shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h))
    if radius:
        try:shape.adjustments[0]=.09
        except (IndexError,AttributeError):pass
    shape.fill.solid();shape.fill.fore_color.rgb=color(fill)
    if line:
        shape.line.color.rgb=color(line);shape.line.width=Pt(lw)
    else:shape.line.fill.background()
    return shape


def line(slide,points,fill=BLUE,width=1.7,arrow=False):
    out=[]
    for i,((x1,y1),(x2,y2)) in enumerate(zip(points,points[1:])):
        shape=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2))
        shape.line.color.rgb=color(fill);shape.line.width=Pt(width)
        if arrow and i==len(points)-2:
            shape.line._get_or_add_ln().append(parse_xml(f'<a:tailEnd xmlns:a="{A}" type="triangle" w="sm" len="sm"/>'))
        out.append(shape)
    return out


def bullets(slide,items,x=.6,y=2,w=5.2,size=21,step=1.2):
    for i,item in enumerate(items):
        text(slide,x,y+i*step,.38,.45,f'{i+1:02}',size=13,fill=BLUE,bold=True)
        line(slide,[(x+.46,y+i*step+.05),(x+.46,y+i*step+.47)],BLUE,1)
        text(slide,x+.64,y+i*step,w-.64,step-.10,item,size=size)


def header(slide,title,chapter,source=''):
    slide.background.fill.solid();slide.background.fill.fore_color.rgb=color('FFFFFF')
    text(slide,.55,.18,10.8,.28,'配微协同仿真实验  ·  '+chapter,size=11,fill=MUTED)
    size=30 if len(title)<27 else 26
    text(slide,.55,.69,12.20,.75,title,size=size,fill=BLUE,bold=True)
    line(slide,[(.55,1.58),(12.78,1.58)],BLUE,1.4)
    line(slide,[(.55,7.03),(12.78,7.03)],'D8E2EF',.7)
    label=source or 'ZJUDSS配微协同仿真实验'
    if len(label)>100:label=label[:97]+'…'
    text(slide,.55,7.12,11.3,.24,label,size=9.2,fill=MUTED)
    text(slide,11.8,7.10,.95,.26,'sgool.zju.edu.cn',size=8.2,fill=MUTED,align=PP_ALIGN.RIGHT)


def takeaway(slide,value,y=6.3):
    box(slide,.6,y,12.1,.50,PALE,None,False)
    text(slide,.78,y+.05,11.7,.37,value,size=17,fill=BLUE,bold=True)


def svg_size(path):
    root=ET.parse(path).getroot()
    if root.get('viewBox'):
        a=list(map(float,root.get('viewBox').split()));return a[2],a[3]
    def number(value):
        import re
        return float(re.match(r'[\d.]+',value).group())
    return number(root.get('width')),number(root.get('height'))


def svg(slide,path,x,y,w,h,manifest,root):
    path=Path(path)
    png=path.with_suffix('.preview.png')
    if not png.exists():raise FileNotFoundError(f'SVG兼容预览尚未生成：{png}')
    sw,sh=svg_size(path)
    scale=min(w/sw,h/sh);rw,rh=sw*scale,sh*scale
    px,py=x+(w-rw)/2,y+(h-rh)/2
    picture=slide.shapes.add_picture(str(png),Inches(px),Inches(py),width=Inches(rw),height=Inches(rh))
    package=slide.part.package
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    cache=getattr(package,'_zjudss_svg_parts',None)
    if cache is None:cache={};package._zjudss_svg_parts=cache
    if digest not in cache:
        partname=PackURI(f'/ppt/media/zjudss-vector-{len(cache)+1:03d}.svg')
        cache[digest]=Part(partname,'image/svg+xml',package,path.read_bytes())
    rid=slide.part.relate_to(cache[digest],RT.IMAGE)
    blip=picture._pic.blipFill.blip
    extlst=blip.find(f'{{{A}}}extLst')
    if extlst is None:extlst=parse_xml(f'<a:extLst xmlns:a="{A}"/>');blip.append(extlst)
    ext=parse_xml(f'<a:ext xmlns:a="{A}" uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}"><asvg:svgBlip xmlns:asvg="{ASVG}" xmlns:r="{R}" r:embed="{rid}"/></a:ext>')
    extlst.append(ext)
    picture.name='SVG｜'+path.name
    manifest.append({'slide':None,'svg':str(path.relative_to(root)),
                     'sha256':digest,'fallback':str(png.relative_to(root)),'svg_rid':rid})
    return picture


def equation(slide,x,y,w,h,value,size=24):
    """加入可编辑的OfficeMath公式，保留线性表达便于复制与修改。"""
    shape=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    frame=shape.text_frame;frame.margin_left=frame.margin_right=0;frame.margin_top=frame.margin_bottom=0
    paragraph=frame.paragraphs[0]
    paragraph.font.name='Cambria Math';paragraph.font.size=Pt(size)
    p=paragraph._p
    for child in list(p):
        if child.tag != '{'+A+'}pPr':p.remove(child)
    # PowerPoint的a14:m容器保存OfficeMath；公式使用文本运行而非位图。
    container=parse_xml(f'<a14:m xmlns:a14="{A14}" xmlns:m="{MATH}" xmlns:a="{A}"/>')
    mathpara=parse_xml(f'<m:oMathPara xmlns:m="{MATH}"/>')
    math= parse_xml(f'<m:oMath xmlns:m="{MATH}"/>')
    import xml.sax.saxutils as sx
    def math_run(value0):
        return parse_xml(f'<m:r xmlns:m="{MATH}" xmlns:a="{A}"><m:rPr><m:sty m:val="p"/></m:rPr><a:rPr sz="{int(size*100)}"><a:solidFill><a:srgbClr val="{BLUE}"/></a:solidFill><a:latin typeface="Cambria Math"/><a:ea typeface="{FONT}"/></a:rPr><m:t xml:space="preserve">{sx.escape(value0)}</m:t></m:r>')
    subs={'Pterminal':('P','terminal'),'PVavail,t':('PV','avail,t'),'Erated':('E','rated'),
          'Jsolver':('J','solver'),'Jplan':('J','plan'),'Yref':('Y','ref'),'Pnet':('P','net'),
          'PDC':('P','DC'),'Pmax':('P','max'),'starget':('s','target'),'ηd':('η','d'),'ηc':('η','c'),
          'gφ,t':('g','φ,t'),'cφ,t':('c','φ,t'),'dφ,t':('d','φ,t'),'Sφ':('S','φ'),
          'Vφ':('V','φ'),'Iφ':('I','φ'),'Pφ':('P','φ'),'Qφ':('Q','φ'),'sₙ₊₁':('s','n+1'),
          'sₙ':('s','n'),'s₉₆':('s','96'),'pvₜ':('pv','t'),'πₜ':('π','t'),'zₜ':('z','t'),'Jₛ':('J','s')}
    import re
    pattern='|'.join(re.escape(k) for k in sorted(subs,key=len,reverse=True))
    pos=0
    for match in re.finditer(pattern,value):
        if match.start()>pos:math.append(math_run(value[pos:match.start()]))
        base,sub=subs[match.group()]
        node=parse_xml(f'<m:sSub xmlns:m="{MATH}"><m:e/><m:sub/></m:sSub>')
        node[0].append(math_run(base));node[1].append(math_run(sub));math.append(node);pos=match.end()
    if pos<len(value):math.append(math_run(value[pos:]))
    mathpara.append(math);container.append(mathpara);p.append(container)
    p.append(parse_xml(f'<a:endParaRPr xmlns:a="{A}" lang="zh-CN" sz="{int(size*100)}"/>'))
    shape.name='可编辑公式｜'+value[:25]
    return shape


def table(slide,rows,x=.65,y=2,w=12.05,h=3.8):
    columns=len(rows[0]);shape=slide.shapes.add_table(len(rows),columns,Inches(x),Inches(y),Inches(w),Inches(h))
    grid=shape.table
    for i,row in enumerate(rows):
        for j,value in enumerate(row):
            cell=grid.cell(i,j);cell.text=value;cell.margin_left=cell.margin_right=Inches(.15)
            cell.margin_top=cell.margin_bottom=Inches(.1);cell.vertical_anchor=MSO_ANCHOR.MIDDLE
            cell.fill.solid();cell.fill.fore_color.rgb=color(BLUE if i==0 else ('EEF3FA' if i%2 else 'F8FAFD'))
            for p in cell.text_frame.paragraphs:
                p.space_after=Pt(0)
                for r in p.runs:r.font.name=FONT;r.font.size=Pt(18 if columns<=3 else 15);r.font.bold=i==0;r.font.color.rgb=color('FFFFFF' if i==0 else INK)
    return shape
