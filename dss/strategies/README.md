# 策略案例与AOE业务控制归属

本目录包含七个案例和共享工具。运行中的策略判断、求解顺序、协调状态、反馈修正、重试和停止条件由真实AOE事件、表达式、求解动作及局部状态完成。

| 案例 | 当前业务控制入口 | 外部程序职责 |
|---|---|---|
| [低电压观察](low_voltage_cap/model.csv) | AOE判定电压，仅`NONE`观察动作 | 原生QSTS推进与量测；此例不主动投切电容 |
| [开关控制](switch_control/model.csv) | AOE电压条件和开关设点 | 原生设备绑定、执行延时及QSTS |
| [IEEE13光伏电压控制](ieee13_pv_voltage_control/README.md) | AOE三相电压档位、实际无功反馈、保持和退出 | 原生设备接口、执行延时与QSTS |
| [IEEE123双AOE微网](ieee123_microgrid_aoe/README.md) | `aoes/grid.csv`、`island.csv`决定计划、模式权限、逐相纠偏和切复负荷 | 通用提案/反馈/提交事务、物理解与能量提交 |
| [IEEE123故障恢复](ieee123_restoration_aoe/README.md) | `native/main.rss`在tensoreval内运行AOE恢复MILP及原生PSA物理；发布完整拓扑/参考源/资源命令 | 离线生成与独立OpenDSS验收；薄启动器仅记录身份并启动一次CLI |
| [DECC分布式调度](decc_admm_aoe/README.md) | `native/main.rss`在tensoreval内运行完整控制CSV和96个原生物理快照 | 离线生成与独立验收，无外部协调、求解或物理运行 |
| [IEEE33随机协调](ieee33_stochastic_aoe/README.md) | `native/main.rss`在tensoreval内完成训练、三策略回放、4503个物理快照及结算 | 离线场景生成与独立验收，无外部AOE或物理进程 |

本轮发现并消除的额外业务调度主要位于DECC和IEEE33的Python运行入口；恢复案例同时补齐了拓扑与参考源的发布命令闭环。其余四例已经使用真实AOE或原生AOE事务驱动，不改写冻结历史实验。

`paper_reproductions`是[共享运行工具](paper_reproductions/README.md)，不是第八个案例。后三例现在由同一个tensoreval进程通过`aoe_workflow`执行AOE，再通过`ds_pf_batch`把真实命令绑定到原生网络；没有桥接子进程或Python业务/物理循环。通用工作流库只扫描AOE、传递失败、落实资源上限并交付最终状态，不按案例名、微网、价格或残差选择下一业务步骤。失败请求完整回滚，不交付旧命令。

物理仿真、设备端口映射、单位换算、日志和独立拒绝性验收仍由宿主负责。完整实验的场景/基线枚举属于输入配置。开关的30秒、IEEE13的20秒点表延时保留为通用设备执行配置，由原生队列实现；该队列没有案例专属控制分支，不是额外的业务调度器。

实现边界与验证计划见[AOE自主控制设计](paper_reproductions/aoe-autonomy-design.md)和[实施计划](paper_reproductions/aoe-autonomy-plan.md)。

## 本轮验证

2026-12-11完成三例原生迁移：

| 案例 | 正式原生结果 | 实际控制效果 |
|---|---|---|
| IEEE123恢复 | [正式验收](ieee123_restoration_aoe/results_native_validation_final_04/verification_native.json)；两模式及7项负例通过 | 恢复价值631.0→860.7；3个独立参考源与1个协同参考源均正确求解 |
| DECC | [正式验收](decc_admm_aoe/results_native_validation_final_02/acceptance-native.json)；96个快照与13项trace检查通过 | 并/离网28/19轮，目标差0.312679%/0.0335635%，离网聚合残差0.0923533kW |
| IEEE33 | [正式验收](ieee33_stochastic_aoe/results_native_validation_final_03/verification_native.json)；4501工作流、7521 MILP、4503物理快照及身份/依赖篡改检查通过 | 随机协调平均成本降低6.47%，再调度及偏差成本降低52.25% |

三例均逐快照独立对标OpenDSS，原数学、冻结场景、设备容量与安全门槛保留。薄启动器只在执行前保存源/输入及实际二进制身份，然后运行一次CLI；直接执行RSS也能完成仿真，但无运行前身份的数据只能显式作为探测验收，不能冒充正式结果。历史桥接代码仅在明确归档或旧结果快照中保留。

共享执行迁移通过MEMS完整227项测试、3项原生接口合同（已包含于227项）、1项单次请求事务回归及旧协议9项兼容合同。入口、边界与本地证据索引见[原生迁移计划](../../../psa/docs/plans/2026-12-11-paper-cases-native-migration.md)及[共享说明](paper_reproductions/README.md)。

### 迁移前自主控制记录

共享真实求解合同9项、恢复命令集成7项、DECC工作流9项、IEEE33工作流3项及防篡改6项，共34项测试通过。三例独立验收通过，未改场景输入或放宽验收门槛。

| 案例 | 完整运行结果 | 本地证据目录 |
|---|---|---|
| IEEE123恢复 | 924项检查；独立/协同恢复价值631.0/860.7，与原结果一致 | [结果](ieee123_restoration_aoe/results_aoe_autonomy_validation/verification.json) |
| DECC | 并网28轮、离网19轮；目标差0.312679%/0.0335635%；离网聚合残差0.0923533kW，96个交流工作点通过 | [结果](decc_admm_aoe/results_aoe_autonomy_03/acceptance.json) |
| IEEE33 | 1500个共同场景、4500个交流快照、7521次真实MILP；迁移前后计划及成本仅有浮点舍入差 | [结果](ieee33_stochastic_aoe/results_aoe_autonomy_validation_final/verification.json) |

DECC本次完整运行没有触发冷启，冷启选择与失败回滚由共享真实求解合同覆盖；案例测试另核对原问题和冷热缓存隔离。其余四例本轮进行了入口与控制归属审计，没有重跑其历史全部数值实验。本地结果与逐扫描日志不提交Git，汇总见[自主控制验收总表](paper_reproductions/results/aoe-autonomy-verification.json)。
