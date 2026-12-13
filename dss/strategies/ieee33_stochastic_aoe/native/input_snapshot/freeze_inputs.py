"""运行优化前一次性生成并冻结开发、训练和验证扰动。"""
import json
from pathlib import Path
import sys
sys.path.insert(0,'/tmp/ieee123-oracle-deps')
import numpy as np
ROOT = Path(__file__).resolve().parent


def generate(config, seed, n):
    rng = np.random.default_rng(seed)
    forecast = np.array(config['forecast_mw'])
    mean = forecast / config['renewable_capacity_mw']
    sigma = .2 * mean + .21
    concentration = mean*(1-mean)/sigma**2 - 1
    renewable = rng.beta(mean*concentration, (1-mean)*concentration, size=(n,4)) * config['renewable_capacity_mw']
    load = rng.normal(config['load_mw'],np.array(config['load_mw'])*config['load_std_fraction'],size=(n,3))
    return [{'id':i,'renewable':r.tolist(),'load':l.tolist()} for i,(r,l) in enumerate(zip(renewable,load))]


def reduce_scenarios(raw,n):
    # 标准化后的前向覆盖与四次簇内中心样本更新；这是统计场景压缩，不是电力调度优化。
    values=np.array([r['renewable']+r['load'] for r in raw])
    norm=(values-values.mean(axis=0))/values.std(axis=0)
    chosen=[int(np.argmin(np.sum(norm**2,axis=1)))]
    distance=np.sum((norm-norm[chosen[0]])**2,axis=1)
    while len(chosen)<n:
        chosen.append(int(np.argmax(distance)))
        distance=np.minimum(distance,np.sum((norm-norm[chosen[-1]])**2,axis=1))
    for _ in range(4):
        labels=np.argmin(np.sum((norm[:,None,:]-norm[chosen][None,:,:])**2,axis=2),axis=1)
        for j in range(n):
            ids=np.where(labels==j)[0]
            center=norm[ids].mean(axis=0)
            chosen[j]=int(ids[np.argmin(np.sum((norm[ids]-center)**2,axis=1))])
    labels=np.argmin(np.sum((norm[:,None,:]-norm[chosen][None,:,:])**2,axis=2),axis=1)
    return [dict(raw[idx],weight=float(np.mean(labels==j)),source_index=idx) for j,idx in enumerate(chosen)]


if __name__=='__main__':
    config=json.loads((ROOT/'inputs/experiment.json').read_text())
    paths=[ROOT/'inputs'/f'{name}.json' for name in ['training_raw','training_reduced','development','validation']]
    if any(p.exists() for p in paths):
        raise SystemExit('冻结输入已存在；禁止覆盖。')
    training=generate(config,config['training_seed'],config['training_count'])
    sets=[training,reduce_scenarios(training,config['reduced_count']),generate(config,config['development_seed'],config['development_count']),generate(config,config['validation_seed'],config['validation_count'])]
    for path,data in zip(paths,sets):
        path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    print('已冻结1000个训练场景、15个缩减场景、96个开发场景和1500个独立验证场景。')
