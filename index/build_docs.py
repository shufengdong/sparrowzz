#!/usr/bin/env python3
"""从现有 Markdown 生成 GitHub Pages 可直接访问的静态文档。"""

import argparse
import html
import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'index' / 'library'
REPO_URL = 'https://github.com/shufengdong/sparrowzz'
ENGINE_URL = 'https://github.com/shufengdong/eig-rc'
MARKER = '<!-- 由 index/build_docs.py 生成；请编辑原始 Markdown。 -->'


def published_files():
    """只收录受 Git 管理的资源和待纳管文件，避免把本地实验草稿带入网站。"""
    result = subprocess.check_output(['git', '-C', str(ROOT), 'ls-files', '-z', '--cached', '--others', '--exclude-standard'])
    return {ROOT / name for name in result.decode().split('\0') if name and (ROOT / name).is_file()}


def source_groups():
    return {
        '软件产品': ['products/README.md', *sorted(str(p.relative_to(ROOT)) for p in (ROOT / 'products').glob('*.md') if p.name != 'README.md')],
        '技术导航与集成': ['docs/README.md', 'docs/controller-integration.md', 'docs/grid-simulation.md', 'docs/reference-platform.md'],
        '电网计算与数值工具': ['rspower/README.md', 'rspower/docs/README.md', 'rspower/docs/OPF.md', 'rspower/bench/PF_PERFORMANCE.md', 'rustscript/README.md', 'rustscript/docs/RustScript手册.md', 'math/README.md', 'math/leq/README.md', 'math/neq/README.md', 'math/nlp/README.md', 'math/milp/README.md'],
        '仿真工具与接口': ['dss/README.md', 'dss/docs/README.md', *sorted(str(p.relative_to(ROOT)) for p in (ROOT / 'dss/docs').glob('*.md') if p.name != 'README.md')],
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


def render_source(source, current, selected, published):
    md = MarkdownIt('commonmark', {'html': True}).enable('table')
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
    tokens = md.parse(source.read_text(encoding='utf-8'))
    headings = []
    seen = {}
    title = source.stem
    for i, token in enumerate(tokens):
        if token.type == 'heading_open':
            label = heading_text(tokens[i + 1])
            base = slug(label) or 'section'
            number = seen.get(base, 0)
            seen[base] = number + 1
            anchor = f'{base}-{number}' if number else base
            token.attrSet('id', anchor)
            if token.tag == 'h1':
                title = label
            elif token.tag in ('h2', 'h3'):
                headings.append((token.tag, anchor, label))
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
<body><a class="skip-link" href="#main">跳至主要内容</a><header class="site-header"><div class="shell header-inner"><a class="brand" href="{home}"><span class="brand-symbol" aria-hidden="true"></span><strong>Sparrow<span>Zz</span></strong></a><nav class="main-nav" aria-label="主导航"><a href="{home}#products">软件产品</a><a href="{home}#grid">主配微仿真</a><a href="{home}#cases">应用案例</a><a href="{home}#reference">参考平台</a><a href="{library}">技术文档</a></nav><a class="github-link" href="{REPO_URL}">GitHub ↗</a></div></header>
{body}
<footer class="site-footer"><div class="shell footer-inner"><div><a class="brand" href="{home}"><strong>Sparrow<span>Zz</span></strong></a><p>杭州极简物控科技有限公司</p></div><div class="footer-links"><a href="{library}">文档中心</a><a href="{start}">开始使用</a><a href="{REPO_URL}">GitHub ↗</a></div></div></footer></body></html>
'''


def build():
    groups = source_groups()
    published = published_files()
    selected = {ROOT / name for names in groups.values() for name in names}
    missing = selected - published
    if missing:
        raise RuntimeError(f'文档未纳管或不存在: {sorted(str(p) for p in missing)}')
    output = {}
    titles = {}
    for source in sorted(selected):
        current = page_path(source)
        title, headings, article = render_source(source, current, selected, published)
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
    content = f'''<main id="main"><section class="library-hero"><div class="shell"><p class="eyebrow">SparrowZz 技术资源</p><h1>文档与案例中心</h1><p>从软件产品、开发技术到电网仿真与控制器闭环。技术文档由仓库 Markdown 原文生成。</p></div></section><div class="shell library-layout"><div class="library-filter"><label for="doc-search">搜索文档</label><input type="search" id="doc-search" placeholder="例如：RSPower、IEC104、主配微"><span id="search-status" role="status"></span></div>{''.join(sections)}</div></main>'''
    output[current] = page_frame('文档与案例中心', current, content, True)
    return output


def main():
    parser = argparse.ArgumentParser(description='生成静态文档中心')
    parser.add_argument('--check', action='store_true', help='校验已生成页面是否与 Markdown 一致')
    args = parser.parse_args()
    output = build()
    stale = [p for p in SITE.rglob('*.html') if p not in output and MARKER in p.read_text()]
    if args.check:
        mismatches = [p for p, text in output.items() if not p.exists() or p.read_text() != text]
        if stale or mismatches:
            raise SystemExit('静态文档需要重新生成: ' + ', '.join(str(p.relative_to(ROOT)) for p in stale+mismatches))
        print(f'静态文档一致性检查通过: {len(output)-1} 份文档及 1 份索引')
    else:
        for path in stale:
            path.unlink()
        for path, text in output.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() and MARKER not in path.read_text():
                raise RuntimeError(f'拒绝覆盖手写页面: {path}')
            path.write_text(text, encoding='utf-8')
        print(f'生成 {len(output)-1} 份文档及 1 份索引')


if __name__ == '__main__':
    main()
