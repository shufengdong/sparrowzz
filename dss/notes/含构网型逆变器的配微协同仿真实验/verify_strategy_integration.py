"""只读核对新教学内容与冻结场景、原始轨迹和经济比较表的一致性。"""

import csv
import hashlib
import json
from datetime import datetime, timezone


def verify_integration(root, content, presentation):
    frozen = root/'assets/case-v3'
    results = frozen/'results/v3'
    source_files = ['docs/aoe-control-explained.md', 'docs/scenario-control-effects.md']
    index = {x['snapshot']:x for x in json.loads((root/'source_snapshot.json').read_text())['files']}
    for name in source_files:
        item = index['assets/case-v3/'+name]
        assert hashlib.sha256((frozen/name).read_bytes()).hexdigest() == item['sha256']

    by_original = {s['source_number']:s for s in content['slides']}
    assert [s['number'] for s in content['slides']] == list(range(1,76))
    assert by_original[41]['number'] == 41 and by_original[42]['number'] == 43
    assert by_original[74]['number'] == 75
    assert 'phase==0 && plan_ready==0' in by_original[41]['points'][0]
    assert all('planning_requested' not in p for s in content['slides'] for p in s['points'])
    feedback = presentation.slides[41]
    text = ''.join(s.text for s in feedback.shapes if s.has_text_frame)
    for term in ['301', '303', '304', '305', '306', '307', '308', '309',
                 '0.05 kW', '×0.9', '10 kW', '独立硬验收', '最多20次', '一次提交']:
        assert term in text, term
    assert all(s.shape_type != 13 for s in feedback.shapes)

    evidence = []
    def measurements(scene):
        return {int(x['minute']):x for x in csv.DictReader((results/scene/'optimized/measurements.csv').open())}

    def near(scene, rows, minute, field, expected, tolerance=.005):
        actual = float(rows[minute][field])
        assert abs(actual-expected) <= tolerance, (scene,minute,field,actual,expected)
        evidence.append(dict(scene=scene,minute=minute,field=field,actual=actual,
                             teaching_value=expected,tolerance=tolerance))

    normal = measurements('tou__normal')
    near('tou__normal',normal,720,'actual_pv_kw',670.97)
    near('tou__normal',normal,720,'actual_battery_kw',-352.32)
    cloud = measurements('island_cloud')
    for minute,field,value in [(719,'actual_battery_kw',-355.34),
                               (720,'pv_available_kw',13.42),(720,'actual_pv_kw',0),
                               (720,'actual_battery_kw',315.93),
                               (779,'actual_battery_kw',314.35),
                               (780,'actual_battery_kw',-386.74)]:
        near('island_cloud',cloud,minute,field,value)
    near('island_cloud',cloud,720,'soc_start',.6858,.0001)
    near('island_cloud',cloud,779,'soc_end',.6260,.0001)
    forecast = measurements('grid_forecast_error')
    for field,value in [('plan_battery_kw',37.29),('command_battery_kw',-178.67),
                        ('pv_available_kw',566.82),('actual_pv_kw',190.52),
                        ('pcc_a_kw',.282),('pcc_b_kw',44.333),('pcc_c_kw',64.964)]:
        near('grid_forecast_error',forecast,1020,field,value)
    assert all(abs(float(forecast[m]['plan_battery_kw'])-float(forecast[m]['command_battery_kw']))>1e-6
               for m in range(1020,1140))

    surge = measurements('island_load_surge')
    events = [m for m in range(1,1440) if any(surge[m][key] != surge[m-1][key]
               for key in ['normal_on','important_on'])]
    assert events == [660,720,754,784]
    base_forecast = json.loads((frozen/'scenarios/tou__normal.json').read_text())['forecast']
    for scene in ['island_cloud','island_load_surge','grid_forecast_error']:
        assert json.loads((frozen/f'scenarios/{scene}.json').read_text())['forecast'] == base_forecast

    comparison = {x['scenario']:x for x in csv.DictReader((results/'comparison.csv').open())}
    economic_checks = {}
    for scene,pct in [('tou__normal',6.42),('island_cloud',-1.32),
                      ('island_load_surge',-1.29),('grid_forecast_error',8.87)]:
        row = comparison[scene]
        actual = float(row['inventory_adjusted_saving_pct'])
        assert abs(actual-pct)<.005
        economic_checks[scene] = dict(actual_pct=actual,teaching_pct=pct)
    assert abs(float(comparison['tou__normal']['saving_pct'])-23.25)<.005
    assert all(float(row['inventory_adjusted_saving_pct'])>0 for key,row in comparison.items() if key.startswith('shifted__'))
    assert all(float(row['inventory_adjusted_saving_pct'])<0 for key,row in comparison.items() if key.startswith('flat__'))

    resources = presentation.slides[61]
    links = [r.target_ref for r in resources.part.rels.values() if r.is_external]
    for name in source_files:
        assert any(url.endswith(name) for url in links),name
    for doc in ['实验手册.md','README.md']:
        value = (root/doc).read_text()
        assert all(name in value for name in source_files)
    report = dict(status='passed',checked_at=datetime.now(timezone.utc).isoformat(timespec='seconds'),
                  slide_count=75,new_feedback_slide=42,original_page_identity='passed',
                  strategy_documents=source_files,editable_native_feedback='passed',
                  sample_checks=evidence,load_switch_minutes=events,
                  economic_checks=economic_checks,pressure_forecasts_unchanged='passed',
                  resource_hyperlinks='passed',simulation_rerun=False,
                  note='本轮只读核对教学数值与已冻结v3数据，未重新执行24条完整日仿真。')
    (root/'strategy_effect_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return report
