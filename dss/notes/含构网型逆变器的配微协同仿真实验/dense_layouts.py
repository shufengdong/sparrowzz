"""教学密度版的原生双栏、流程、代码、公式及读图排版。"""

import math
import re
from PIL import ImageFont
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from ppt_helpers import BLUE, INK, MUTED, PALE, FONT, MONO, text, box, line, svg, equation

FIT_RECORDS = []
CJK_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
MONO_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'


def measure(value, width, size, mono=False, wrap=True):
    """按本机实际字体近似核对行宽和行高，预留Office跨软件排版余量。"""
    font = ImageFont.truetype(MONO_PATH if mono else CJK_PATH, round(size * 4))
    available = (width * 72 - 4) * .94
    lines = 0
    for paragraph in value.split('\n'):
        if not wrap:
            if font.getlength(paragraph) / 4 > available:
                return math.inf
            lines += 1
            continue
        length = 0
        lines += 1
        # Office优先保持英文标识和路径连续，按词估计，避免只按汉字宽度低估行数。
        tokens = re.findall(r'[A-Za-z0-9_./+−-]+|[^A-Za-z0-9_./+−-]', paragraph)
        for token in tokens:
            token_width = font.getlength(token) / 4
            if token_width > available:
                for char in token:
                    char_width = font.getlength(char) / 4
                    if length + char_width > available:
                        lines += 1
                        length = 0
                    length += char_width
            else:
                if length + token_width > available:
                    lines += 1
                    length = 0
                length += token_width
    return (lines * size * 1.12 + 2) / 72


def fitted(slide, x, y, w, h, value, size=17, minimum=14, fill=INK, bold=False, mono=False, lead=None):
    chosen = size
    while chosen > minimum and measure(value, w, chosen, mono, not mono) > h:
        chosen -= .5
    needed = measure(value, w, chosen, mono, not mono)
    assert needed <= h + .035, (value, chosen, needed, h)
    shape = text(slide, x, y, w, h, value, size=chosen, fill=fill, bold=bold,
                 font=MONO if mono else FONT, margin=.01)
    shape.text_frame.word_wrap = not mono
    for paragraph in shape.text_frame.paragraphs:
        paragraph.space_after = Pt(0)
        paragraph.line_spacing = 1.08
    if lead and value.startswith(lead):
        paragraph = shape.text_frame.paragraphs[0]
        run = paragraph.runs[0]
        run.text = lead
        run.font.bold = True
        run.font.color.rgb = __import__('ppt_helpers').color(BLUE)
        tail = paragraph.add_run()
        tail.text = value[len(lead):]
        tail.font.name = FONT
        tail.font.size = Pt(chosen)
        tail.font.color.rgb = __import__('ppt_helpers').color(fill)
    FIT_RECORDS.append({'text': value, 'font_size': chosen, 'minimum': minimum, 'height': h,
                        'estimated_height': needed})
    return shape


def question(slide, value):
    box(slide, .6, 6.52, 12.1, .40, PALE, None, False)
    fitted(slide, .75, 6.57, 11.8, .29, value, 13.5, 12)


def panel_title(slide, title, x, y, w):
    fitted(slide, x, y, w, .32, title, 19, 17, BLUE, True)
    line(slide, [(x, y + .42), (x+w, y+.42)], 'CAD8EA', .7)


def grid(slide, teaching, flow=False):
    y = 3.05 if flow else 1.93
    for x, title, rows in [(.72, teaching['left_title'], teaching['left']),
                            (6.92, teaching['right_title'], teaching['right'])]:
        panel_title(slide, title, x, y, 5.65)
        for i, (head, body) in enumerate(rows):
            if flow:
                yy = y + .57 + i*.89
                fitted(slide, x, yy, 5.62, .79, head+'：'+body, 16.5, 15, lead=head+'：')
            else:
                yy = y + .60 + i*1.27
                fitted(slide, x, yy, 5.62, .31, head, 18.5, 17, BLUE, True)
                fitted(slide, x, yy+.36, 5.62, .80, body, 17.5, 15.5)
    question(slide, teaching['question'])


def rail(slide, teaching, x=8.38, y=1.96, w=4.18):
    rows = teaching['left'] + teaching['right']
    for i, (head, body) in enumerate(rows):
        yy = y + i*.75
        fitted(slide, x, yy, w, .69, head+'：'+body, 15.5, 13.5, lead=head+'：')
        if i < 5:
            line(slide, [(x, yy+.72), (x+w, yy+.72)], 'D8E2EF', .5)


def flow_diagram(slide, labels):
    gap = .20
    width = (12.0-gap*(len(labels)-1))/len(labels)
    for i, label in enumerate(labels):
        x = .68+i*(width+gap)
        box(slide, x, 1.91, width, .87, PALE, BLUE)
        fitted(slide, x+.12, 2.02, width-.24, .64, label, 18, 15, BLUE, True)
        if i < len(labels)-1:
            line(slide, [(x+width,2.34),(x+width+gap-.03,2.34)], BLUE, 1.3, True)


def dense_table(slide, rows, x=.65, y=2.06, w=7.45, h=4.2, proportions=None):
    from ppt_helpers import color
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h))
    grid0 = shape.table
    proportions = proportions or ([.23,.31,.46] if len(rows[0]) == 3 else [1/len(rows[0])]*len(rows[0]))
    for j, ratio in enumerate(proportions):
        grid0.columns[j].width = Inches(w*ratio)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = grid0.cell(i,j)
            cell.text = value
            cell.margin_left = cell.margin_right = Inches(.10)
            cell.margin_top = cell.margin_bottom = Inches(.08)
            cell.fill.solid()
            cell.fill.fore_color.rgb = color(BLUE if i==0 else ('EEF3FA' if i%2 else 'F8FAFD'))
            size = 16
            while size > 13.5 and measure(value,w*proportions[j]-.2,size) > h/len(rows)-.18:
                size -= .5
            for paragraph in cell.text_frame.paragraphs:
                paragraph.space_after = Pt(0)
                paragraph.line_spacing = 1.08
                for run in paragraph.runs:
                    run.font.name = FONT
                    run.font.size = Pt(size)
                    run.font.bold = i==0
                    run.font.color.rgb = color('FFFFFF' if i==0 else INK)
    return shape


def render_dense(slide, item, root, vectors, formulas):
    teaching = item.get('teaching')
    if not teaching:
        return False
    layout = item['layout']
    number = item.get('source_number', item['number'])
    if layout == 'grid_feedback':
        # 原生形状与连接线保留可编辑性，顺序与最终grid.csv节点一致。
        def node(x, y, w, h, value, fill=PALE):
            box(slide, x, y, w, h, fill, BLUE)
            fitted(slide, x+.10, y+.07, w-.20, h-.11, value, 16, 14, BLUE, True)
        node(2.80,1.90,3.55,.46,'300｜读取本轮实际潮流')
        decisions = [
            (2.60,'301｜收敛、模式、开关\n及关键供电正确？'),
            (3.44,'303｜最低相PCC\n≥ 0.05 kW？'),
            (4.28,'305｜实际储能逐相\n容量合格？'),
            (5.12,'307｜候选SOC合格？')]
        line(slide,[(4.57,2.36),(4.57,2.60)],BLUE,1.2,True)
        for y,label in decisions:
            node(2.80,y,3.55,.62,label)
            line(slide,[(4.57,y+.62),(4.57,y+.84)],BLUE,1.2,True)
            fitted(slide,4.70,y+.62,.45,.20,'是',11,10.5,BLUE)
        node(.67,2.60,1.72,.62,'中止本步\n保留失败','FFF3E4')
        line(slide,[(2.80,2.91),(2.39,2.91)],BLUE,1.2,True)
        fitted(slide,2.42,2.66,.30,.20,'否',11,10.5,BLUE)
        actions = [(3.44,'304｜累计反送反馈'),
                   (4.28,'306｜光储请求×0.9'),
                   (5.12,'308｜储能按10 kW纠偏')]
        for y,label in actions:
            node(6.73,y,2.28,.62,label,'FFF3E4')
            line(slide,[(6.35,y+.31),(6.73,y+.31)],BLUE,1.2,True)
            fitted(slide,6.39,y+.04,.30,.20,'否',11,10.5,BLUE)
            line(slide,[(9.01,y+.31),(9.16,y+.31)],BLUE,1.1)
        line(slide,[(9.16,5.43),(9.16,2.13),(6.35,2.13)],BLUE,1.2,True)
        fitted(slide,6.60,2.40,2.40,.55,'重提案 → 重算潮流\n保持同一时刻与SOC',13.5,12.5,BLUE,True)
        node(2.80,5.96,6.21,.44,'309请求接受 → 独立硬验收 → Commit与能量一次提交')
        for i,(head,body) in enumerate([
            ('三种裕度别混用','日前购电≥1 kW；反馈门槛0.05 kW；累计纠偏减0.5 kW。'),
            ('累计反送反馈','r ← r + 最低相PCC − 0.5 kW；收紧下一候选的共同注入边界。'),
            ('重试最多20次','候选丢弃或修正，已提交SOC不变；失败不进入下一分钟。'),
            ('对照第30页08:30','14次试算后最低相PCC为0.218623 kW，能量只提交一次。')]):
            y=1.94+i*1.10
            fitted(slide,9.48,y,3.10,.31,head,16,15,BLUE,True)
            fitted(slide,9.48,y+.35,3.10,.69,body,14.5,13)
        question(slide,teaching['question'])
        return True
    if layout == 'tool_system':
        box(slide,.68,1.88,12.0,1.07,'F6F9FD',BLUE)
        fitted(slide,.87,2.04,3.6,.32,'ZJUDSS系统',20,18,BLUE,True)
        fitted(slide,.87,2.46,3.6,.28,'界面、资源、实验与结果管理',13.5,12.5)
        box(slide,4.72,2.01,7.74,.80,PALE,BLUE)
        fitted(slide,4.89,2.12,3.22,.57,'tensoreval工具\nRSS解析、计算与输出',16.5,15,BLUE,True)
        box(slide,8.38,2.12,3.87,.57,'FFFFFF',BLUE)
        fitted(slide,8.51,2.18,3.62,.44,'包含：AOE运行引擎\n执行结构化控制策略',14.5,13,BLUE,True)
        grid(slide,teaching,True)
        return True
    if layout == 'figure':
        before = len(vectors)
        if number == 6:
            svg(slide,root/item['svg'],.60,1.82,7.48,4.98,vectors,root)
            rail(slide,teaching,8.28,1.96,4.32)
        else:
            svg(slide,root/item['svg'],.60,1.76,12.1,4.18,vectors,root)
            for i,(head,body) in enumerate(teaching['left']):
                x=.70+i*4.12
                fitted(slide,x,5.98,3.93,.29,head,15.5,14.5,BLUE,True)
                fitted(slide,x,6.31,3.93,.57,body,14.5,12.5)
        for record in vectors[before:]:
            record['slide'] = item['number']
        return True
    if layout == 'equation':
        box(slide,.65,1.98,7.05,4.42,PALE,None)
        values = item['equation']
        gap = .82 if len(values)>2 else 1.10
        for i,value in enumerate(values):
            size = 23 if len(value)<40 else 18 if len(value)<70 else 15
            equation(slide,.87,2.34+i*gap,6.60,.70,value,size)
            formulas.append({'slide':item['number'],'text':value,'format':'OfficeMath'})
        if item.get('formula_note'):
            fitted(slide,.88,5.95,6.55,.35,item['formula_note'],12.5,11.5,MUTED)
        rail(slide,teaching,7.94,1.98,4.67)
        question(slide,teaching['question'])
        return True
    if layout in ('code','filetree'):
        code = item.get('code','')
        box(slide,.65,1.98,7.42,4.42,'F3F6FB','D8E2EF',False)
        fitted(slide,.84,2.19,7.02,3.94,code,15,11.5,mono=True)
        rail(slide,teaching,8.29,1.98,4.31)
        if number == 45:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        if paragraph.text == 'https://sgool.zju.edu.cn/zh-CN/solutions/calculator/':
                            for run in paragraph.runs:
                                run.hyperlink.address = paragraph.text
        question(slide,teaching['question'])
        return True
    rows = item.get('table')
    if layout == 'load_groups':
        rows = [['组别','额定需求','实际端口 / 母线'],['普通 A相','140 kW','L107 → 109、111—114'],
                ['重要 B相','80 kW','L104 → 106、107'],['关键 C相','100 kW','102、103、104逐个验证']]
    if layout == 'milp_variables':
        rows = [['每段变量','数量','意义'],['c / d / g','3＋3＋3','充电 / 放电 / 购电'],
                ['pv / soc / mode','1＋1＋1','光伏 / 电量状态 / 二进制模式'],
                ['全天合计','96×12','1056连续＋96二进制']]
    if rows:
        dense_table(slide,rows,proportions=[.21,.36,.43] if number == 68 else None)
        rail(slide,teaching,8.37,1.98,4.23)
        question(slide,teaching['question'])
        return True
    if teaching.get('flow'):
        flow_diagram(slide,teaching['flow'])
        grid(slide,teaching,True)
        return True
    grid(slide,teaching)
    if number == 61:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            address = None
            if shape.text == '案例入口':
                address = 'https://github.com/shufengdong/sparrowzz/tree/master/dss/strategies/ieee123_microgrid_aoe'
            elif shape.text.startswith('双AOE控制策略与执行流程'):
                address = 'https://github.com/shufengdong/sparrowzz/blob/master/dss/strategies/ieee123_microgrid_aoe/docs/aoe-control-explained.md'
            elif shape.text.startswith('从场景理解运行效果'):
                address = 'https://github.com/shufengdong/sparrowzz/blob/master/dss/strategies/ieee123_microgrid_aoe/docs/scenario-control-effects.md'
            elif shape.text.startswith('LCC in Action'):
                address = 'https://sgool.zju.edu.cn/docs/lcc_in_action/'
            if address:
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        run.hyperlink.address = address
    return True
