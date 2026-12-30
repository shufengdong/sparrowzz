"""验证公开网站的流程图可以作为静态资源离线阅读。"""

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote
from unittest.mock import patch

import build_docs


class StaticDiagramTests(unittest.TestCase):
    def test_published_mermaid_is_static_svg(self):
        output = build_docs.build(check=True)
        count = 0
        for names in build_docs.source_groups().values():
            for name in names:
                source = build_docs.ROOT / name
                expected = len(re.findall(r'^```mermaid\s*$', build_docs.public_markdown(source), re.M))
                if not expected:
                    continue
                page = build_docs.page_path(source)
                content = output[page]
                images = re.findall(r'<img class="mermaid-diagram" src="([^"]+)"', content)
                self.assertEqual(len(images), expected, name)
                self.assertNotIn('language-mermaid', content, name)
                for image in images:
                    path = (page.parent / unquote(image)).resolve()
                    self.assertIn(path, output, name)
                    svg = ET.fromstring(output[path])
                    self.assertEqual(svg.tag, '{http://www.w3.org/2000/svg}svg')
                    self.assertTrue(list(svg.iter('{http://www.w3.org/2000/svg}text')))
                    self.assertFalse(list(svg.iter('{http://www.w3.org/2000/svg}foreignObject')))
                count += len(images)
        self.assertGreater(count, 0)

    def test_regular_code_blocks_are_preserved(self):
        output = build_docs.build(check=True)
        page = build_docs.page_path(build_docs.ROOT / 'dss/docs/opendss_to_rss.md')
        self.assertIn('<pre><code class="language-', output[page])

    def test_check_does_not_generate_missing_diagrams(self):
        with tempfile.TemporaryDirectory() as directory:
            assets = Path(directory) / 'diagrams'
            with patch.object(build_docs, 'DIAGRAMS', assets), patch.object(build_docs.shutil, 'which') as which:
                with self.assertRaisesRegex(RuntimeError, '流程图缺失或源码已变化'):
                    build_docs.build(check=True)
                which.assert_not_called()
            self.assertFalse(assets.exists())

    def test_changed_diagram_cannot_reuse_stale_svg(self):
        source = build_docs.ROOT / 'products/control-runtime.md'
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(build_docs, 'DIAGRAMS', Path(directory)):
                with self.assertRaisesRegex(RuntimeError, '流程图缺失或源码已变化'):
                    build_docs.render_mermaid('flowchart LR\n A --> B\n', source, check=True)
        with self.assertRaisesRegex(RuntimeError, '流程图缺失或源码已变化'):
            build_docs.render_mermaid('flowchart LR\n A[回归测试的新节点] --> B\n', source, check=True)


if __name__ == '__main__':
    unittest.main()
