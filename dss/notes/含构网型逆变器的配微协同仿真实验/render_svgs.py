"""给真实SVG生成PPT兼容预览，不修改矢量原件。"""

from pathlib import Path
import json
import gi

gi.require_version('Rsvg','2.0')
from gi.repository import Rsvg

ROOT=Path(__file__).resolve().parent
content=json.loads((ROOT/'content.json').read_text())
paths={ROOT/s['svg'] for s in content['slides'] if s.get('svg')}
for path in sorted(paths):
    out=path.with_suffix('.preview.png')
    Rsvg.Handle.new_from_file(str(path)).get_pixbuf().savev(str(out),'png',[],[])
print(f'已渲染{len(paths)}份SVG兼容预览；矢量原件保留。')
