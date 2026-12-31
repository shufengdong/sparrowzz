#!/usr/bin/env python3
"""从现有 Markdown 生成 GitHub Pages 可直接访问的静态文档。"""

import argparse
import hashlib
import html
import json
import posixpath
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'index' / 'library'
DIAGRAMS = ROOT / 'index' / 'assets' / 'diagrams'
REPO_URL = 'https://github.com/shufengdong/sparrowzz'
ENGINE_URL = 'https://github.com/shufengdong/eig-rc'
MARKER = '<!-- 由 index/build_docs.py 生成；请编辑原始 Markdown。 -->'
MERMAID_VERSION = '11.12.0'
MERMAID_CONFIG = {
    'theme': 'neutral',
    'securityLevel': 'strict',
    'fontFamily': 'Arial, "Noto Sans CJK SC", sans-serif',
    # 外链 SVG 作为图片加载时不依赖 HTML 标签或远程字体。
    'htmlLabels': False,
    'flowchart': {'htmlLabels': False},
    'deterministicIds': True,
}


def render_mermaid(code, source, check=False, puppeteer_config=None):
    """按源码、配置与工具版本缓存 SVG；一致性检查只读已有产物。"""
    identity = json.dumps([MERMAID_VERSION, MERMAID_CONFIG, code], ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha256(identity.encode()).hexdigest()[:24]
    path = DIAGRAMS / f'mermaid-{digest}.svg'
    if path.exists():
        svg = path.read_text(encoding='utf-8')
        if MARKER not in svg:
            raise RuntimeError(f'拒绝覆盖手写流程图: {path}')
    else:
        if check:
            raise RuntimeError(f'流程图缺失或源码已变化，请重新生成网站: {source.relative_to(ROOT)}')
        command = shutil.which('mmdc')
        if not command:
            raise RuntimeError(f'生成流程图需要 Mermaid CLI {MERMAID_VERSION}；安装与用法见 index/README.md')
        version = subprocess.check_output([command, '--version'], text=True).strip()
        if version != MERMAID_VERSION:
            raise RuntimeError(f'Mermaid CLI 版本应为 {MERMAID_VERSION}，当前为 {version}')
        with tempfile.TemporaryDirectory(prefix='sparrowzz-mermaid-') as directory:
            work = Path(directory)
            (work / 'input.mmd').write_text(code, encoding='utf-8')
            config = dict(MERMAID_CONFIG, deterministicIDSeed=digest)
            (work / 'config.json').write_text(json.dumps(config), encoding='utf-8')
            args = [command, '-i', str(work / 'input.mmd'), '-o', str(work / 'output.svg'),
                    '-c', str(work / 'config.json'), '-I', f'diagram-{digest}', '-b', 'white', '-q']
            if puppeteer_config:
                args.extend(['-p', str(puppeteer_config)])
            try:
                subprocess.run(args, check=True, capture_output=True, text=True, timeout=90)
            except subprocess.CalledProcessError as error:
                raise RuntimeError(f'流程图生成失败: {source.relative_to(ROOT)}\n{error.stderr}') from error
            svg = MARKER + '\n' + (work / 'output.svg').read_text(encoding='utf-8') + '\n'
    try:
        document = ET.fromstring(svg)
    except ET.ParseError as error:
        raise RuntimeError(f'流程图不是有效 SVG，请删除后重新生成: {path}') from error
    if document.tag != '{http://www.w3.org/2000/svg}svg':
        raise RuntimeError(f'流程图根元素不是 SVG: {path}')
    return path, svg


def published_files():
    """只收录受 Git 管理的资源和待纳管文件，避免把本地实验草稿带入网站。"""
    result = subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '-z', '--cached', '--others', '--exclude-standard'])
    return {ROOT / name for name in result.decode().split('\0') if name and (ROOT / name).is_file()}


def source_groups():
    return {
        '软件产品': ['products/README.md', *sorted(str(p.relative_to(ROOT)) for p in (ROOT / 'products').glob('*.md') if p.name != 'README.md')],
        '技术导航与集成': ['docs/README.md', 'docs/controller-integration.md', 'docs/grid-simulation.md', 'docs/reference-platform.md'],
        '电网计算与数值工具': ['rspower/README.md', 'rspower/docs/README.md', 'rspower/docs/OPF.md', 'rspower/bench/PF_PERFORMANCE.md', 'rustscript/README.md', 'rustscript/docs/RustScript手册.md', 'math/README.md', 'math/leq/README.md', 'math/neq/README.md', 'math/nlp/README.md', 'math/milp/README.md'],
        '仿真工具与接口': ['dss/README.md', 'dss/docs/README.md', *sorted(str(p.relative_to(ROOT)) for p in (ROOT / 'dss/docs').glob('*.md') if p.name not in ('README.md', 'documentation_maintenance.md'))],
        '联合仿真与控制器案例': ['dss/helics/README.md', 'dss/helics/single_feeder/README.md', 'dss/helics/two_feeders/README.md', 'dss/helics/ieee34_one_microgrid/README.md', 'dss/helics/ieee34_three_microgrids/README.md', 'dss/helics/td_tsa_dsa/README.md', 'dss/helics/transmission_distribution_microgrid/README.md', 'dss/helics/ev_grid_control/README.md', 'dss/helics/ev_grid_control/unmanaged/README.md', 'dss/helics/ev_grid_control/managed/README.md', 'dss/helics/ev_grid_control/voltage_dip/README.md', 'dss/hil/README.md', 'dss/hil/plcc_ieee13_input_change/README.md', 'dss/hil/plcc_ieee123/README.md', 'dss/hil/rss_controller/README.md', 'dss/hil/protection/README.md', 'dss/hil/communication/README.md', 'dss/hil/scenarios/README.md', 'dss/strategies/README.md', 'dss/strategies/ieee123_microgrid_aoe/README.md', 'dss/strategies/ieee13_pv_voltage_control/README.md', 'dss/strategies/paper_reproductions/README.md', 'dss/rssbundle/docs/README.md'],
        '专题与数据': ['dss/notes/README.md', 'data/README.md'],
    }


def relative(path, current):
    return quote(posixpath.relpath(path.as_posix(), current.parent.as_posix()), safe='/')


def page_path(source):
    return SITE / source.relative_to(ROOT).with_suffix('.html')


def slug(text):
    return re.sub(r'[^\w\- ]', '', text.lower()).replace(' ', '-')


def heading_text(token):
    return ''.join(t.content for t in token.children or [] if t.type in ('text', 'code_inline', 'image')).strip() or token.content.strip()


def public_markdown(source):
    """从生成文档和冻结案例中提取用户侧运行说明，保留原始资料身份。"""
    document = source.read_text(encoding='utf-8')
    name = source.relative_to(ROOT).as_posix()

    def replace_section(start, end, replacement):
        # 明确段落边界；上游结构变化时应重新核对公开说明。
        first = document.index(start)
        last = document.index(end, first + len(start))
        return document[:first] + replacement + document[last:]

    if name == 'dss/docs/tensoreval-helics.md':
        document = replace_section(
            '本 crate 默认连接原生 HELICS', 'QSTS 运行器自动选择',
            'TensorEval-HELICS 提供 TSA、DSA、主配耦合、Parquet 和 RSS 准备能力。'
            '选择包含 HELICS 及所需 MUMPS 或 MKL 后端的软件版本，并准备配套运行库。'
            '研究类型与角色由案例配置决定。\n\n',
        )
        document = document.replace('安装与构建要求', '运行要求').replace('原生能力与构建条件', '原生运行能力')
        document = document.replace('以下命令从 eig-rs 根目录执行', '以下命令从名为 `sparrowzz` 的资源目录的上一级执行')
    elif name == 'dss/strategies/ieee123_microgrid_aoe/README.md':
        document = document.replace('## 构建与运行', '## 运行')
        document = replace_section(
            '以下命令从 eig-rs 根目录执行。', '## 输出与独立验收',
            r'''选择支持 AOE 策略、MUMPS 物理求解及 HiGHS MILP 的 TensorEval 版本。
从 SparrowZz 资源目录的上一级执行以下命令，直接使用已展开的场景与策略配置。

~~~bash
CASE=sparrowzz/dss/strategies/ieee123_microgrid_aoe
SCENARIO=tou__normal
POLICY=optimized
SPEC=$(mktemp --suffix=.csv)
printf 'config_json\n%s\n' "$CASE/native/cases/$SCENARIO/$POLICY.json" > "$SPEC"
tensoreval --df \
  --input "inputs=$CASE/native/cases/$SCENARIO/inputs.csv" \
  --input "spec=$SPEC" \
  --result-dir /tmp/ieee123-native-one "$CASE/native/main.rss"
~~~

修改场景及策略名称可运行其他组合，结果目录须为空或不存在。
完整开发工作区中的批量取证和冻结源码说明见本页 GitHub 原文。

''',
        )
    elif name == 'dss/docs/example_entrypoints.md':
        document = replace_section(
            '本文件由', '## 当前验收规则',
            '案例入口及既有证据见 [example_entrypoints.json](example_entrypoints.json)。\n\n',
        )
        document = replace_section(
            '## PSA Rust Cargo 示例与输入', '## 历史课件与已移除教学快照',
            '## 库接口与参考验证\n\n'
            '[PSA 示例索引](../../../psa/examples/README.md)记录库级 API、离线工具及独立参考研究。'
            '普通仿真使用上述 RSS 或相应联邦案例入口。\n\n',
        )
        document = document.split('## 更新目录', 1)[0]
        document = document.replace('命令均从 eig-rs 根目录运行', '命令均从名为 `sparrowzz` 的资源目录的上一级运行')

    # 冻结的案例说明中保留历史描述，公开页面仅展示实际运行依赖。
    document = document.replace('Python、Cargo、', 'Python、').replace('PYPOWER、Cargo、', 'PYPOWER、')
    document = document.replace('PYPOWER、Cargo 或 eig-rs 源码', 'PYPOWER 或源码')
    document = document.replace('Cargo、Python、', 'Python、').replace('Cargo、Python 或', 'Python 或')
    document = document.replace('Python 或 Cargo', 'Python').replace('Cargo 或 Python', 'Python')
    document = document.replace('Python、Cargo 或源码', 'Python 或源码')
    document = document.replace('需要 `native-helics,mumps`。', '需要支持原生 HELICS 及 MUMPS 后端的版本。')
    document = document.replace('工具需要 `native-helics,mumps`；', '工具需要原生 HELICS 和 MUMPS 后端；')
    document = document.replace(
        '基础 RMS 需要 `native-helics`；QSTS 另需 数值求解后端；主配和主配微另需 主配研究能力。完整发行默认组合为 `native-helics,mumps`，HELICS 版本为 3.7.1，当前验收平台为 Linux x86_64。',
        '基础 RMS 需要原生 HELICS 支持；QSTS 另需数值求解后端；主配和主配微需要相应联合研究能力。当前完整发行使用 HELICS 3.7.1 和 MUMPS 后端，既有验收平台为 Linux x86_64。',
    )
    document = document.replace('含 `plcc-iec104` 的 `tensoreval-hil` 和含内置 MQTT（`with_mqttd`）的 `plcc`',
                                '支持 IEC104 的 `tensoreval-hil` 和具有内置 MQTT 的 `plcc`')
    return document


def render_source(source, current, selected, published, diagrams, check=False, puppeteer_config=None):
    md = MarkdownIt('commonmark', {'html': True}).enable('table')
    default_fence = md.renderer.rules['fence']

    def render_fence(tokens, idx, options, env):
        token = tokens[idx]
        if token.info.strip().split(maxsplit=1)[:1] != ['mermaid']:
            return default_fence(tokens, idx, options, env)
        path, svg = render_mermaid(token.content, source, check, puppeteer_config)
        diagrams[path] = svg
        url = relative(path, current)
        label = html.escape(token.meta['diagram_title'], quote=True)
        return (f'<figure class="doc-diagram"><img class="mermaid-diagram" src="{url}" '
                f'alt="{label}流程图" loading="lazy"><figcaption>{label} · '
                f'<a href="{url}">查看原图</a></figcaption></figure>\n')

    md.renderer.rules['fence'] = render_fence
    # 允许技术文档中的显式锚点，其他原始 HTML 作为文本呈现。
    def safe_html(tokens, idx, options, env):
        value = tokens[idx].content.strip()
        match = re.fullmatch(r'<a\s+id=["\']([^"\']+)["\']\s*>\s*</a>', value)
        if match:
            return '<a id="' + html.escape(match.group(1), quote=True) + '"></a>'
        # Markdown 解析器也可能把独立锚点拆成两个内联 HTML token。
        match = re.fullmatch(r'<a\s+id=["\']([^"\']+)["\']\s*>', value)
        if match:
            return '<a id="' + html.escape(match.group(1), quote=True) + '">'
        if value == '</a>':
            return '</a>'
        if value.startswith('<!--') and value.endswith('-->'):
            return ''
        return html.escape(value)

    md.renderer.rules['html_block'] = safe_html
    md.renderer.rules['html_inline'] = safe_html
    md.renderer.rules['table_open'] = lambda *args: '<div class="table-scroll"><table>\n'
    md.renderer.rules['table_close'] = lambda *args: '</table></div>\n'
    tokens = md.parse(public_markdown(source))
    headings = []
    seen = {}
    title = source.stem
    diagram_title = title
    for i, token in enumerate(tokens):
        if token.type == 'heading_open':
            label = heading_text(tokens[i + 1])
            diagram_title = label
            base = slug(label) or 'section'
            number = seen.get(base, 0)
            seen[base] = number + 1
            anchor = f'{base}-{number}' if number else base
            token.attrSet('id', anchor)
            if token.tag == 'h1':
                title = label
            elif token.tag in ('h2', 'h3'):
                headings.append((token.tag, anchor, label))
        elif token.type == 'fence':
            token.meta['diagram_title'] = diagram_title
        for child in token.children or []:
            attr = 'href' if child.type == 'link_open' else 'src' if child.type == 'image' else None
            if not attr or not child.attrGet(attr):
                continue
            raw = child.attrGet(attr)
            parts = urlsplit(raw)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            target = (source.parent / unquote(parts.path)).resolve()
            if target.is_dir() and target / 'README.md' in selected:
                target = target / 'README.md'
            suffix = ('?' + parts.query if parts.query else '') + ('#' + parts.fragment if parts.fragment else '')
            if target in selected:
                child.attrSet(attr, relative(page_path(target), current) + suffix)
            elif target.is_relative_to(ROOT):
                # 本地生成的实验文件不属于网站发布资源。
                is_published = target in published or (target.is_dir() and any(p.is_relative_to(target) for p in published))
                if not is_published:
                    if attr == 'href':
                        child.attrs.pop('href', None)
                        child.attrSet('class', 'unavailable')
                        child.attrSet('title', '本地实验产物或未发布资源，请查看原文中的生成与验收说明。')
                    else:
                        child.attrSet('src', '')
                elif attr == 'src' or (target.is_file() and target.suffix.lower() in ('.png', '.jpg', '.jpeg', '.svg', '.webp', '.csv', '.json', '.pdf', '.txt', '.rss', '.toml', '.parquet')):
                    child.attrSet(attr, relative(target, current) + suffix)
                else:
                    action = 'tree' if target.is_dir() else 'blob'
                    child.attrSet(attr, f'{REPO_URL}/{action}/master/{quote(str(target.relative_to(ROOT)), safe="/")}' + suffix)
            elif target.is_relative_to(ROOT.parent) and attr == 'href':
                action = 'tree' if target.is_dir() else 'blob'
                child.attrSet(attr, f'{ENGINE_URL}/{action}/master/{quote(str(target.relative_to(ROOT.parent)), safe="/")}' + suffix)
            elif attr == 'href':
                child.attrs.pop('href', None)
                child.attrSet('class', 'unavailable')
    body = md.renderer.render(tokens, md.options, {})
    return title, headings, body


def page_frame(title, current, body, use_search=False):
    esc = html.escape
    css = relative(ROOT / 'index/assets/css/portal.css', current)
    logo = relative(ROOT / 'index/assets/img/sparrowzz.png', current)
    home = relative(ROOT / 'index.html', current)
    library = relative(SITE / 'index.html', current)
    start = relative(ROOT / 'index/start.html', current)
    script = f'<script defer src="{relative(ROOT / "index/assets/js/portal.js", current)}"></script>' if use_search else ''
    return f'''<!doctype html>
{MARKER}
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#102a43"><title>{esc(title)} | SparrowZz</title><link rel="icon" href="{logo}"><link rel="stylesheet" href="{css}">{script}</head>
<body><a class="skip-link" href="#main">跳至主要内容</a><header class="site-header"><div class="shell header-inner"><a class="brand" href="{home}"><span class="brand-symbol" aria-hidden="true"></span><strong>Sparrow<span>Zz</span></strong></a><nav class="main-nav" aria-label="主导航"><a href="{home}#advantages">核心优势</a><a href="{home}#products">软件产品</a><a href="{home}#grid">主配微仿真</a><a href="{home}#cases">应用案例</a><a href="{home}#reference">参考平台</a><a href="{library}">技术文档</a><a href="{start}#personal-editions">软件获取</a></nav><a class="github-link" href="{REPO_URL}">GitHub ↗</a></div></header>
{body}
<footer class="site-footer"><div class="shell footer-inner"><div><a class="brand" href="{home}"><strong>Sparrow<span>Zz</span></strong></a><p><a href="https://www.easiestiot.com/">杭州极简物控科技有限公司</a></p></div><div class="footer-links"><a href="{library}">文档中心</a><a href="{start}#personal-editions">软件获取</a><a href="{start}">开始使用</a><a href="{REPO_URL}">GitHub ↗</a></div></div></footer></body></html>
'''


def build(check=False, puppeteer_config=None):
    groups = source_groups()
    published = published_files()
    selected = {ROOT / name for names in groups.values() for name in names}
    missing = selected - published
    if missing:
        raise RuntimeError(f'文档未纳管或不存在: {sorted(str(p) for p in missing)}')
    output = {}
    diagrams = {}
    titles = {}
    for source in sorted(selected):
        current = page_path(source)
        title, headings, article = render_source(source, current, selected, published, diagrams, check, puppeteer_config)
        titles[source] = title
        toc = ''.join(f'<li class="level-{tag[-1]}"><a href="#{quote(anchor)}">{html.escape(label)}</a></li>' for tag, anchor, label in headings)
        source_url = f'{REPO_URL}/blob/master/{quote(str(source.relative_to(ROOT)), safe="/")}'
        toc_section = f'<h2>本页目录</h2><ul class="doc-toc">{toc}</ul>' if toc else ''
        content = f'''<main id="main" class="shell doc-layout"><aside class="doc-sidebar"><a href="{relative(SITE/'index.html', current)}">← 文档中心</a><a href="{relative(SITE/'products/README.html', current)}">产品体系</a><a href="{relative(SITE/'docs/README.html', current)}">技术与案例导航</a>{toc_section}</aside><article class="doc-content"><div class="doc-meta"><a href="{source_url}">GitHub 原文 ↗</a><span>{html.escape(str(source.relative_to(ROOT)))}</span></div>{article}</article></main>'''
        output[current] = page_frame(title, current, content)
    current = SITE / 'index.html'
    sections = []
    for group, names in groups.items():
        items = []
        for name in names:
            source = ROOT / name
            items.append(f'<li><a href="{relative(page_path(source), current)}">{html.escape(titles[source])}<small>{html.escape(name)}</small></a></li>')
        sections.append(f'<section class="library-group"><h2>{html.escape(group)}</h2><ul class="library-list">{"".join(items)}</ul></section>')
    content = f'''<main id="main"><section class="library-hero"><div class="shell"><p class="eyebrow">SparrowZz 技术资源</p><h1>文档与案例中心</h1><p>从软件产品、开发技术到电网仿真与控制器闭环。技术文档包含软件运行说明、输入输出参考及案例资料。</p></div></section><div class="shell library-layout"><div class="library-filter"><label for="doc-search">搜索文档</label><input type="search" id="doc-search" placeholder="例如：RSPower、IEC104、主配微"><span id="search-status" role="status"></span></div>{''.join(sections)}</div></main>'''
    output[current] = page_frame('文档与案例中心', current, content, True)
    output.update(diagrams)
    return output


def check_public_commands(output):
    """阻止内部编译命令、编译选项及构建目录进入公开网站。"""
    pattern = re.compile(
        r'(?i)\bcargo(?:\s+\+\S+)?\s+(?:build|test|run|bench|install|check|clippy|rustc)\b'
        r'|\brustup\s|--no-default-features|--features\b|--target-dir\b'
        r'|\btarget/[^\s<"]*(?:release|debug)/'
    )
    pages = dict(output)
    for path in [ROOT / 'index.html', *(ROOT / 'index').glob('*.html')]:
        pages[path] = path.read_text(encoding='utf-8')
    for path, content in pages.items():
        if path.suffix != '.html':
            continue
        match = pattern.search(html.unescape(content))
        if match:
            raise RuntimeError(f'公开文档含内部编译指令: {path.relative_to(ROOT)}: {match.group()}')


def main():
    parser = argparse.ArgumentParser(description='生成静态文档中心')
    parser.add_argument('--check', action='store_true', help='校验已生成页面是否与 Markdown 一致')
    parser.add_argument('--puppeteer-config', type=Path, help='生成流程图时使用的 Chromium 配置 JSON')
    args = parser.parse_args()
    output = build(args.check, args.puppeteer_config)
    check_public_commands(output)
    stale = [p for p in SITE.rglob('*.html') if p not in output and MARKER in p.read_text()]
    stale.extend(p for p in DIAGRAMS.glob('*.svg') if p not in output and MARKER in p.read_text())
    pages = sum(p.suffix == '.html' for p in output)
    diagrams = sum(p.suffix == '.svg' for p in output)
    if args.check:
        mismatches = [p for p, text in output.items() if not p.exists() or p.read_text() != text]
        if stale or mismatches:
            raise SystemExit('静态文档需要重新生成: ' + ', '.join(str(p.relative_to(ROOT)) for p in stale+mismatches))
        print(f'静态文档一致性检查通过: {pages-1} 份文档、1 份索引及 {diagrams} 张流程图')
    else:
        for path in stale:
            path.unlink()
        for path, text in output.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() and MARKER not in path.read_text():
                raise RuntimeError(f'拒绝覆盖手写页面: {path}')
            path.write_text(text, encoding='utf-8')
        print(f'生成 {pages-1} 份文档、1 份索引及 {diagrams} 张流程图')


if __name__ == '__main__':
    main()
