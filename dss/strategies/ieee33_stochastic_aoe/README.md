# IEEE33三微网随机分层协调

以Wang等论文为依据，保留10 MVA基准、三种微网、单时段两阶段调度和共同扰动下的EEV比较。真实AOE执行微网局部MILP、DNO响应、有限价格选择以及独立集中式参照；53母线OpenDSS模型检查交流可行性。模型取舍见[SOURCES.md](SOURCES.md)。

1500个独立冻结场景的实际结果如下，金额为单时段平均美元。

| 指标 | 确定性协调 | 随机协调 | 集中式随机参照 |
|---|---:|---:|---:|
| 全系统总成本 | 1148.0834 | 1073.7825 | 1028.8011 |
| 全系统再调度费 | 264.6627 | 126.3726 | 132.6873 |
| 其中MT移动成本 | 48.7588 | 76.2145 | 49.1130 |
| 其中HV偏差费用 | 215.9039 | 50.1580 | 83.5743 |
| DNO收益 | 323.3061 | 402.5439 | 521.5089 |
| MG1收益 | 94.9146 | 91.0147 | 58.3680 |
| MG2收益 | 90.0000 | 90.0000 | 90.0000 |
| MG3收益 | 21.9183 | 20.8813 | -20.4556 |

随机协调较确定性总成本降低6.47%，全系统再调度费降低52.25%；配对总成本节省的近似95%置信区间为66.02–82.58美元。集中式总成本最低。此次没有复现“每个新能源微网收益均增加”：收益增加主要归于DNO，MG1/MG3略降；MT移动单项也升高。集中式参照使用同一固定交易价格进行收益分摊，并未给予补偿，故MG3可能出现负收益。

全部4500个交流快照收敛，电压范围为0.931732–1.039980 p.u.，满足预登记0.9–1.1范围；MG2始终以0.9 MW发电匹配0.9 MW负荷，计划交易为零。7521次AOE求解均为`optimal`。独立前推回代与OpenDSS的最大电压幅值差小于0.000043 p.u.，最大损耗差小于0.019 kW。

运行需要Python、`numpy`和`OpenDSSDirect.py`，以及共享目录生成的真实AOE桥接程序。在仓库根目录执行：

```bash
python3 -m pip install numpy OpenDSSDirect.py
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/run.py \
  --aoe-bin target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge \
  --output sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_replay
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/verify.py \
  sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_replay
```

运行脚本拒绝覆盖非空目录，默认使用冻结验证集。`--split development`可重跑96个开发场景。输入与AOE CSV已维护；`build_models.py`可由冻结输入重新生成CSV与DSS模型，`freeze_inputs.py`只用于首次生成输入并拒绝覆盖。

结果包含运行前`run_manifest.json`与`input_snapshot/`，以及`summary.json`、`schedules.json`、逐场景`dispatch.jsonl`、完整请求/响应`aoe_audit.jsonl`和独立`verification.json`。成本与收益均采用实际负荷、实际发电、含交流损耗的购电和同一偏差结算；MG内部交易在系统总成本中抵消。验收同时逐一核对冻结场景、第一阶段决策、AOE真实输出、设备容量、功率平衡、主体收益及交流结果。

发布命令及HV基准篡改的回归检查可直接复用真实结果，无需重跑优化：

```bash
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/test_integrity.py \
  sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_validation_final
```

该检查验证原始产物通过、仅篡改发布命令被拒绝、按实际场景改写HV基准并同步重算成本收益仍被拒绝。
