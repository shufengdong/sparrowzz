"""只离线投影原 BMOPF 网络和保留场景，不计算控制或物理结果。"""
import csv
import hashlib
import json
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
ROOT = CASE.parents[3]


def artifacts():
    scenario = json.loads((CASE/'experiment_archive/scenarios/validation_final.json').read_text())
    source = ROOT/'psa/tests/bmopf/ieee13.json'
    network = json.loads(source.read_text())
    assert len(network['voltage_source']) == 1
    voltage_source = next(iter(network['voltage_source'].values()))
    voltage_source['v_magnitude'] = [v*scenario['source_voltage_multiplier'] for v in voltage_source['v_magnitude']]
    network['ibr'] = {'pv675': {'bus':'675', 'terminal_map':['1','2','3'], 'topology':'THREE_LEG', 'prime_mover':'PV',
                               's_max':[scenario['inverter_va']/3]*3, 'p_avail':scenario['pv_available_w'], 'q_setpoint':0.0}}
    return scenario, network


def main():
    scenario, network = artifacts()
    (CASE/'native/network.json').write_text(json.dumps(network,ensure_ascii=False,indent=2)+'\n')
    with (CASE/'native/load_shape.csv').open('w',newline='') as stream:
        writer=csv.writer(stream); writer.writerow(['name','time_s','p_multiplier','q_multiplier'])
        for i, value in enumerate(scenario['load_multipliers']):
            writer.writerow(['case_load',i*scenario['step_s'],value,value])
    inputs=['native/network.json','native/load_shape.csv','native/main.rss','manifest.json','model.csv','points.csv',
            'experiment_archive/scenarios/validation_final.json','scripts/prepare_native.py']
    identity={'schema':1,'scenario':'validation_final','steps':len(scenario['load_multipliers']),
              'upstream_path':'psa/tests/bmopf/ieee13.json','upstream_sha256':hashlib.sha256((ROOT/'psa/tests/bmopf/ieee13.json').read_bytes()).hexdigest(),
              'input_hashes':{name:hashlib.sha256((CASE/name).read_bytes()).hexdigest() for name in inputs}}
    (CASE/'native/input_manifest.json').write_text(json.dumps(identity,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__': main()
