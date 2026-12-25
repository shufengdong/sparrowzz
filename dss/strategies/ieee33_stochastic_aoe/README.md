# IEEE33三微网随机分层协调

当前案例按运行成功与有效输出验收，OpenDSS 独立对标工具及下述既有数值作为可选研究和历史记录；详见[案例验收规则](../../docs/example_acceptance.md)。

一次原生 CLI 入口为 `native/main.rss`：真实 AOE 完成训练、有限价格选择和 1500 个共同场景下的三策略回放，原生 PSA 完成 4500 个实际快照与 3 个预测基准快照，RSDss 用交流购电和冻结预测基准完成结算。`native/development.rss` 使用同一数学模型与 96 个开发场景。Python 负责离线生成、启动前身份冻结与独立验收；所有训练、回放、物理和结算由一次原生 CLI 完成。

```bash
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/build_native.py
cargo build -p mems --release --no-default-features --target-dir target/psa-full-regression-cache-20261204 \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy --bin tensoreval
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/run.py \
  --output sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_native_validation
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/verify_native.py \
  sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_native_validation
```

清理前冻结二进制曾由默认启动入口在 `results_native_validation_final_03` 完成完整原生回归，CLI、独立验收及三项正式身份/篡改回归均退出 0：4501 次工作流、7521 次最优 MILP、4503 个交流快照和 567378 条物理端口回读全部通过。三策略总成本分别为 1148.083431、1073.782484、1028.801125 美元，再调度成本分别为 264.662706、126.372576、132.687265 美元；随机协调改善 6.47% 和 52.25%。逐快照对原始 OpenDSS 的最大有功差为 $5.28\times10^{-10}$ MW、无功差为 $5.91\times10^{-10}$ Mvar、电压差为 $2.36\times10^{-11}$ p.u.。本例仅验证冻结的平衡三相恒 PQ 网络、原始场景与登记设备范围；所有原始门槛保持不变。

该历史运行的完整 SHA-256 为 `0fb33734e68339930babb42e513ffaf4ca130b59e8ef5cd6471ee9b2858776a7`，实际二进制与入口 SHA、当时的 55 份源/输入文件清单与运行前完整快照保存在结果目录的 `native_run_manifest.json`、`native_input_manifest.json` 和 `input_snapshot/`，独立验收结论为 `verification_native.json`。`results_native_validation_final_01`、`results_native_validation_final_02` 和 `results_native_probe_*` 保留前期证据，不作为最终源身份。薄启动器默认使用已记录的正常构建目录；需要指定其它构建时传入 `--tensoreval-bin`。

开发回归在启动器和验收命令中都增加 `--split development`，输出改为 `results_native_development`。结果目录应为新目录，历史结果保留。完整运行应有 4501 次工作流请求、7521 次真实最优求解以及 4503 个交流快照。原生命令、逐扫描审计、求解证据、物理端口实际写入回读、逐相物理结果和逐场景结算均落为 `native_*.csv`。

离线生成器只展开冻结原始扰动和固定设备布局；三策略计划必须从本次训练的真实命令投影，经 RSDss 联接送到回放。物理绑定显式保留 DNO、MG1、MG3 的 Q=P，新能源 Q=0，以及 MG2 固定发电与负荷。`static_projection.json` 保存原始发电机 900 kVA 铭牌与静态投影差异；`network.dss` 去除末尾执行命令及静态恒 PQ 导入器不接收的铭牌字段，原始 `model/Master.dss` 保持完整，是否等价由逐快照独立 OpenDSS 对标判定。

独立验收需要 `OpenDSSDirect.py`。它复用原始 MILP 目标、约束、边界、共同场景、容量、冻结 HV 基准、结算和改善门槛检查，并逐个核对原生端口回读、实际 PQ 和原始 OpenDSS。跨引擎门槛沿用原独立物理门槛：有功、无功与损耗 0.0002 MW/Mvar，电压 0.0001 p.u.；原始成本重算门槛不变。离线输入身份保存在 `native/input_manifest.json` 和完整 `native/input_snapshot/`，正式运行身份由结果目录的 `native_run_manifest.json` 单独记录；离线清单不代替实际二进制身份。

`run.py` 使用标准库在启动前冻结现有源/输入，记录实际二进制与入口 SHA、完整清单，然后通过 `exec` 启动一次原生 CLI；它不编排训练、物理或统计。默认二进制为正常构建目录 `target/psa-full-regression-cache-20261204/release/tensoreval`，也接受显式 `--tensoreval-bin`。正式验收默认要求运行前身份清单；裸 CLI 必须用 `verify_native.py DIR --allow-probe` 显式验收，结果标为 `formal=false`。

共享离线生成器位于 [aoe_build.py](../../tools/aoe_build.py)，不参与运行期调度。`build_models.py` 从冻结输入重建原始求解模型、阶段图和 DSS；`build_workflows.py` 只重建阶段图；`freeze_inputs.py` 仅供首次生成输入并拒绝覆盖。`verify_workflow.py` 仍被当前原生验收调用，独立核对完整目标、约束、边界、候选价格、计划和实际命令绑定。

当前输入清单显式记录共享生成器与独立验收支持源，并在空目录重建快照，移除已不再维护的旧宿主/测试项。旧 Python 宿主、旧桥接测试和历史结果篡改测试已从当前源删除；源码保留在 Git 历史及历史运行快照。清理前的正式结果只代表其冻结版本；新源必须在新结果目录启动并验收，历史快照与运行身份不改写。

原生反篡改回归复用新正式结果，验证完整身份、实际命令与端口不能被同步改写：

```bash
python3 sparrowzz/dss/strategies/ieee33_stochastic_aoe/test_native_integrity.py \
  sparrowzz/dss/strategies/ieee33_stochastic_aoe/results_native_development --split development
```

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

当前仿真只需要上述原生 CLI；`OpenDSSDirect.py` 用于离线独立验收。训练只发起一次 `training_workflow.csv` 请求，21 个真实 MILP 按 AOE 阶段执行；各价格的微网交易、DNO 目标、one-hot 选价和计划形成都在 CSV 内。统一回放接受原始共同扰动和冻结计划，由 AOE 按策略编号选择集中式或微网到 DNO 的求解路径，计算偏差并发布 `cmd_g0..3`。RSDss 直接消费命令完成物理与结算。

每次请求由 AOE 复位局部状态，每次扫描锁存阶段入口。逐扫描证据、21 个原训练 MILP 和逐场景原再调度 MILP 的目标、全部约束与边界均由独立验收重新代入核对。

历史 `results_aoe_autonomy_validation_final` 记录了旧外部宿主的同一 1500 场景回归：4501 次请求、7521 次最优 MILP 及 4500 个交流快照。其第一阶段计划与更早结果一致，实际发电最大差为 $1.33\times10^{-15}$ MW；这些数值仅属于当时源码与冻结输入，不作为当前整理后源码的重新运行证据。
