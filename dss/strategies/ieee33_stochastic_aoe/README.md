# IEEE33三微网随机分层协调

以Wang等论文为依据，保留10 MVA基准、三种微网、单时段两阶段调度和共同扰动下的EEV比较。真实AOE拥有训练和回放的完整业务阶段图，执行微网局部MILP、DNO响应、候选交易与成本、有限价格选择、计划形成和最终再调度命令，以及独立集中式参照；53母线OpenDSS模型检查交流可行性。模型取舍见[SOURCES.md](SOURCES.md)。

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
  --output sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_aoe_autonomy_validation_final
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/verify.py \
  sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_aoe_autonomy_validation_final
```

运行脚本拒绝覆盖非空目录，默认使用冻结验证集。`--split development`可重跑96个开发场景。输入与AOE CSV已维护；`build_models.py`可由冻结输入重新生成原始求解CSV、完整工作流CSV与DSS模型；`build_workflows.py`只重建工作流，`freeze_inputs.py`只用于首次生成输入并拒绝覆盖。

结果包含运行前`run_manifest.json`与`input_snapshot/`，以及`summary.json`、`schedules.json`、逐场景`dispatch.jsonl`、完整请求/响应与逐扫描动作证据`aoe_audit.jsonl`和独立`verification.json`。共享执行器源码与工作流映射也保存在冻结副本中。成本与收益均采用实际负荷、实际发电、含交流损耗的购电和同一偏差结算；MG内部交易在系统总成本中抵消。验收同时逐一核对冻结场景、第一阶段决策、AOE真实输出、设备容量、功率平衡、主体收益及交流结果。

发布命令及HV基准篡改的回归检查可直接复用真实结果，无需重跑优化：

```bash
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/test_integrity.py \
  sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_aoe_autonomy_validation_final
```

该检查验证原始产物通过、发布命令、候选成本、所选计划、完成状态及按实际场景改写的HV基准均不能绕过验收。即使同步修改最终扫描记录，候选成本和计划仍须满足原始MILP与独立选择关系。

训练只发起一次 `training_workflow.csv` 请求，21个真实MILP按AOE阶段执行；各价格的微网交易、DNO目标及one-hot选价全部在CSV内，最终直接发布三个方案的价格与基准计划。回放统一调用 `replay_workflow.csv`，输入原始共同扰动和冻结计划，由AOE按策略编号选择集中式或微网→DNO路径，计算偏差并发布 `cmd_g0..3`。Python仅枚举实验策略/场景、转发已发布字段、执行物理模型及统计结算。

共享宿主只重复同步扫描至AOE发布完成；每次请求先由AOE复位局部状态，每次扫描锁存阶段入口。逐扫描证据、21个原训练MILP和逐场景原再调度MILP的目标、全部约束与边界均由独立验收重新代入核对。真实等价与复位回归可运行：

```bash
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/test_workflow.py \
  --aoe-bin target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge
```

历史结果保持原目录与数学口径；其源码身份属于当时冻结版本，历史验收应使用相应 `input_snapshot/verify.py`，新源码的冻结清单与历史版本不同。

自主工作流已在 `results_aoe_autonomy_validation_final` 完成同一1500场景回归：4501次工作流请求、7521次真实最优MILP及4500个交流快照全部通过，基准计划与历史有效结果完全一致，实际发电最大数值差为 $1.33\times10^{-15}$ MW。三项真实工作流等价/复位/异常审计回归及六项完整产物与反篡改回归均通过。
