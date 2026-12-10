"""核查原生课件、公式、SVG身份、备注和实验记录。"""

import hashlib
import json
import re
import subprocess
import zipfile
from datetime import datetime,timezone
from pathlib import Path
from pptx import Presentation

ROOT=Path(__file__).resolve().parent

def sha(value):return hashlib.sha256(value).hexdigest()


def main():
    manifest=json.loads((ROOT/'assembly_manifest.json').read_text())
    content=json.loads((ROOT/'content.json').read_text())
    path=ROOT/manifest['pptx'];pres=Presentation(path)
    assert len(pres.slides)==len(content['slides'])==75
    assert path.stem.startswith('含构网型逆变器的配微协同仿真实验')
    speech=(ROOT/'speech.md').read_text();parts=re.split(r'^## Slide (\d+):[^\n]*\n',speech,flags=re.M)
    notes={int(parts[i]):parts[i+1].strip() for i in range(1,len(parts),2)}
    assert set(notes)==set(range(1,76))
    shape_count=text_count=0
    for number,(slide,data) in enumerate(zip(pres.slides,content['slides']),1):
        assert slide.notes_slide.notes_text_frame.text==notes[number]==data['notes'],number
        assert all(term not in notes[number] for term in ['PSA','Codex'])
        for shape in slide.shapes:
            shape_count+=1
            assert shape.left>=0 and shape.top>=0,(number,shape.name)
            assert shape.left+shape.width<=pres.slide_width+5,(number,shape.name,'宽度')
            assert shape.top+shape.height<=pres.slide_height+5,(number,shape.name,'高度')
            if shape.has_text_frame:
                text_count+=1
                assert all(term not in shape.text for term in ['PSA','Codex']),(number,shape.text)
    with zipfile.ZipFile(path) as z:
        media={sha(z.read(n)) for n in z.namelist() if n.startswith('ppt/media/')}
        math_count=sum(z.read(f'ppt/slides/slide{i}.xml').count(b'<a14:m') for i in range(1,76))
        sub_count=sum(z.read(f'ppt/slides/slide{i}.xml').count(b'<m:sSub') for i in range(1,76))
        svg_count=sum(n.endswith('.svg') for n in z.namelist() if n.startswith('ppt/media/'))
    assert math_count==len(manifest['editable_equations'])==18
    assert sub_count>20
    for item in manifest['svg_embeddings']:
        assert sha((ROOT/item['svg']).read_bytes())==item['sha256']
        assert item['sha256'] in media
        slide=pres.slides[item['slide']-1]
        rel=slide.part.rels[item['svg_rid']]
        assert rel.target_part.content_type=='image/svg+xml'
        assert sha(rel.target_part.blob)==item['sha256']
        assert (ROOT/item['fallback']).exists()
    assert svg_count==len({x['sha256'] for x in manifest['svg_embeddings']})==10
    assert manifest['pptx_sha256']==sha(path.read_bytes())
    links=[r.target_ref for r in pres.slides[65].part.rels.values() if r.is_external]
    assert 'https://sgool.zju.edu.cn/zjudss/' in links
    pdf=path.with_suffix('.pdf')
    info=subprocess.check_output(['pdfinfo',str(pdf)],text=True)
    assert re.search(r'^Pages:\s+75$',info,re.M)
    for relative in ['experiments/tensoreval-snapshot/verification.json','experiments/tensoreval-snapshot/script-replay-checks.json',
                     'experiments/tensoreval-snapshot/pv-comparison-checks.json','experiments/tensoreval-snapshot/invalid-result-checks.json',
                     'experiments/tensoreval-snapshot/v3-path-checks.json','experiments/aoe-v3-replay/single-day-check.json',
                     'experiments/aoe-v3-variant/single-day-check.json']:
        assert json.loads((ROOT/relative).read_text())['status']=='passed'
    snapshot=json.loads((ROOT/'source_snapshot.json').read_text())
    for item in snapshot['files']:assert sha((ROOT/item['snapshot']).read_bytes())==item['sha256'],item['snapshot']
    merged=(ROOT/'逐页思路与讲稿.md').read_text()
    chunks=re.split(r'^## 第 (\d+) 页：[^\n]*\n',merged,flags=re.M)
    for i in range(1,len(chunks),2):assert chunks[i+1].split('**讲稿**：',1)[1].strip()==notes[int(chunks[i])]
    # 按用户纠正核查概念与工具分开呈现，避免重新退回四者并列或混淆表达与引擎。
    assert content['slides'][7]['layout']=='concepts'
    assert content['slides'][8]['layout']=='tool_system'
    assert all('计算内核' not in s['notes'] for s in content['slides'])
    concept_text=''.join(shape.text for shape in pres.slides[7].shapes if shape.has_text_frame)
    tool_text=''.join(shape.text for shape in pres.slides[8].shapes if shape.has_text_frame)
    assert '脚本语言' in concept_text and '控制策略的结构化表达' in concept_text
    assert all(term in tool_text for term in ['ZJUDSS系统','tensoreval工具','AOE运行引擎'])
    density_manifest=json.loads((ROOT/'teaching_layout_checks.json').read_text())
    assert manifest['expanded_teaching_pages']==sum('teaching' in s for s in content['slides'])==65
    assert density_manifest['checked_text_blocks']==manifest['text_fit_checks']
    assert all(x['estimated_height']<=x['height']+.035 for x in density_manifest['blocks'])
    assert (ROOT/'课堂练习与自检.md').exists()
    assert not manifest['pending_case_handoff_pages']
    assert not (ROOT/'delivery').exists()
    scene_catalog=json.loads((ROOT/'assets/case-v3/scenarios.json').read_text())['scenarios']
    scene_names={scene['name'] for scene in scene_catalog}
    assert all(row[1] in scene_names for row in content['slides'][68]['table'][1:])
    assert json.loads((ROOT/'experiments/first-run-guide/verification.json').read_text())['status']=='passed'
    download_links=[r.target_ref for r in pres.slides[45].part.rels.values() if r.is_external]
    assert 'https://sgool.zju.edu.cn/zh-CN/solutions/calculator/' in download_links
    assert json.loads((ROOT/'experiments/aoe-v3-replay/verification.json').read_text())['status']=='passed'
    assert json.loads((ROOT/'experiments/aoe-v3-variant/verification.json').read_text())['status']=='passed'
    handoff=json.loads((ROOT/'experiments/v3-handoff-checks/verification.json').read_text())
    assert handoff['status']=='passed' and handoff['electrical_runs']==handoff['stage_and_parity_runs']==24
    forbidden=['等待另一位','仍待验证','待最终AOE','入口正在','最终交付后']
    assert all(term not in data['notes'] for data in content['slides'] for term in forbidden)
    from verify_strategy_integration import verify_integration
    integration=verify_integration(ROOT,content,pres)
    report={'strategy_effect_integration':integration['status'],'status':'production_checks_passed_with_pending_case_handoff' if manifest['pending_case_handoff_pages'] else 'passed',
            'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'slide_count':75,
            'official_download_link':'passed','first_run_instructions':'passed','concept_and_tool_separation':'passed','native_editable_slides':75,'expanded_teaching_pages':65,'text_fit_checks':density_manifest['checked_text_blocks'],'shape_count':shape_count,'text_shape_count':text_count,
            'office_math_objects':math_count,'structured_subscripts':sub_count,'svg_embeddings':len(manifest['svg_embeddings']),
            'distinct_original_svg_media':svg_count,'svg_package_identity':'passed','speaker_notes_exact_match':75,
            'combined_notes_exact_match':75,'shape_bounds':'passed','snapshot_identity':'passed','snapshot_experiment_checks':'passed',
            'pdf_page_count':75,'pending_case_handoff_pages':manifest['pending_case_handoff_pages'],
            'case_version':3,'independently_audited_complete_days':24,'independent_normal_day_replay':'passed','hold_180s_experiment':'passed',
            'limitation':'完整日当前由案例示例调用公开AOE事务驱动，快照使用tensoreval；GFM为准稳态近似，不含频率暂态或全天电压质量保证。',
            'pptx':path.name,'pdf':pdf.name,'pptx_sha256':sha(path.read_bytes()),'pdf_sha256':sha(pdf.read_bytes())}
    (ROOT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
