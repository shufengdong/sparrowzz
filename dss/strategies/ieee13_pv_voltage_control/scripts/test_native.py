"""独立验收负例：策略哈希、错误测点、输出防覆盖及逐时证据篡改。"""
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from native_identity import CASE, ROOT, digest
from verify_native import check


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--reference',type=Path,required=True)
    args=parser.parse_args()
    output=args.output.resolve(); reference=args.reference.resolve()
    runtime=json.loads((output/'native_run_manifest.json').read_text()); binary=Path(runtime['binary_path'])
    report={}
    def reject(label,command,fragment):
        result=subprocess.run(command,cwd=ROOT,text=True,capture_output=True)
        if result.returncode==0 or fragment not in result.stdout+result.stderr:
            raise ValueError(f'负例未按预期拒绝：{label} {result.stdout} {result.stderr}')
        report[label]={'status':'pass','exit_code':result.returncode,'diagnostic':fragment}
        (output/f'negative_{label}.log').write_text(result.stdout+result.stderr)
    before={p.name:digest(p) for p in output.glob('native_*.csv')}
    reject('nonempty_output',['bash',str(CASE/'run_native.sh'),str(binary),str(output)],'输出目录必须不存在')
    if before!={p.name:digest(p) for p in output.glob('native_*.csv')}: raise ValueError('重复运行损坏既有证据')
    with tempfile.TemporaryDirectory(prefix='ieee13-native-negative-') as directory:
        temporary=Path(directory); bundle=temporary/'invalid_bundle'; bundle.mkdir()
        for name in ['manifest.json','model.csv','points.csv']: shutil.copy2(CASE/name,bundle/name)
        entry=(CASE/'native/main.rss').read_text().replace(
            'strategy = df(alias("sparrowzz/dss/strategies/ieee13_pv_voltage_control", strategy_dir));',
            f'strategy = df(alias("invalid_bundle", strategy_dir), alias({json.dumps(str(temporary))}, strategy_root));')
        rss=temporary/'negative.rss'; rss.write_text(entry)
        (bundle/'model.csv').write_bytes((bundle/'model.csv').read_bytes()+b'\n')
        reject('strategy_hash',[str(binary),'--dataframe',str(rss),'--result-dir',str(temporary/'hash')],'aoe_strategy_hash_mismatch')
        shutil.copy2(CASE/'model.csv',bundle/'model.csv')
        points=bundle/'points.csv'; points.write_text(points.read_text().replace('v_a,bus_vmag,675,1','v_a,bus_vmag,675,max'))
        manifest=json.loads((bundle/'manifest.json').read_text()); manifest['points']['sha256']=digest(points)
        (bundle/'manifest.json').write_text(json.dumps(manifest))
        reject('invalid_phase',[str(binary),'--dataframe',str(rss),'--result-dir',str(temporary/'phase')],'phase max is not valid for kind bus_vmag')
        for name in ['hash','phase']:
            if (temporary/name/'native_bus_phase.csv').exists(): raise ValueError('失败运行产生成功物理输出')
        # 更新产物哈希以越过文件完整性门槛，确认逐时逐相数值比较能够独立识别篡改。
        altered=temporary/'altered'; shutil.copytree(output,altered)
        path=altered/'native_bus_phase.csv'
        with path.open(newline='') as stream:
            reader=csv.DictReader(stream); records=list(reader); columns=reader.fieldnames
        row=next(row for row in records if row['bus']=='675' and row['phase']=='1' and float(row['time'])==10)
        row['v_mag']=str(float(row['v_mag'])+1)
        with path.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=columns); writer.writeheader(); writer.writerows(records)
        changed=json.loads((altered/'native_run_manifest.json').read_text()); changed['output_hashes'][path.name]=digest(path)
        (altered/'native_run_manifest.json').write_text(json.dumps(changed))
        try: check(altered,reference)
        except ValueError as error:
            if '逐相电压' not in str(error): raise
            report['changed_phase_voltage']={'status':'pass','diagnostic':str(error)}
        else: raise ValueError('逐时电压篡改未被识别')
    (output/'negative_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__': main()
