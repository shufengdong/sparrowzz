# 策略案例与AOE业务控制归属

本目录包含七个案例和共享工具。运行中的策略判断、求解顺序、协调状态、反馈修正、重试和停止条件由真实AOE事件、表达式、求解动作及局部状态完成。

| 案例 | 当前业务控制入口 | 外部程序职责 |
|---|---|---|
| [低电压观察](low_voltage_cap/model.csv) | AOE判定电压，仅`NONE`观察动作 | 原生QSTS推进与量测；此例不主动投切电容 |
| [开关控制](switch_control/model.csv) | AOE电压条件和开关设点 | 原生设备绑定、执行延时及QSTS |
| [IEEE13光伏电压控制](ieee13_pv_voltage_control/README.md) | AOE三相电压档位、实际无功反馈、保持和退出 | 原生设备接口、执行延时与QSTS |
| [IEEE123双AOE微网](ieee123_microgrid_aoe/README.md) | `aoes/grid.csv`、`island.csv`决定计划、模式权限、逐相纠偏和切复负荷 | 通用提案/反馈/提交事务、物理解与能量提交 |
| [IEEE123故障恢复](ieee123_restoration_aoe/README.md) | AOE恢复MILP及负荷、电源、拓扑、参考源命令 | 仅应用实际发布命令，交流回读与独立验收 |
| [DECC分布式调度](decc_admm_aoe/README.md) | `aoes/control.csv`决定完整集中式/MC/DMS顺序、模式、冷热重试、对偶/残差及停止 | 每模式一次工作流请求；物理适配、审计与独立验收 |
| [IEEE33随机协调](ieee33_stochastic_aoe/README.md) | `aoes/training_workflow.csv`和`replay_workflow.csv`决定上下层求解、价格/计划、偏差与最终设点 | 共同场景/基线实验枚举、一次工作流请求、物理及事后成本核查 |

本轮发现并消除的额外业务调度主要位于DECC和IEEE33的Python运行入口；恢复案例同时补齐了拓扑与参考源的发布命令闭环。其余四例已经使用真实AOE或原生AOE事务驱动，不改写冻结历史实验。

`paper_reproductions`是[共享运行工具](paper_reproductions/README.md)，不是第八个案例。通用宿主只扫描AOE、传递结构化失败、落实资源上限并交付AOE最终状态，不按案例名、微网、价格或收敛指标选择下一业务步骤。失败请求回滚，不把上一次成功命令当作新结果。

物理仿真、设备端口映射、单位换算、日志和独立拒绝性验收仍由宿主负责。完整实验的场景/基线枚举属于输入配置。开关的30秒、IEEE13的20秒点表延时保留为通用设备执行配置，由原生队列实现；该队列没有案例专属控制分支，不是额外的业务调度器。

实现边界与验证计划见[AOE自主控制设计](paper_reproductions/aoe-autonomy-design.md)和[实施计划](paper_reproductions/aoe-autonomy-plan.md)。

## 本轮验证

共享真实求解合同9项、恢复命令集成7项、DECC工作流9项、IEEE33工作流3项及防篡改6项，共34项测试通过。三例独立验收通过，未改场景输入或放宽验收门槛。

| 案例 | 完整运行结果 | 本地证据目录 |
|---|---|---|
| IEEE123恢复 | 924项检查；独立/协同恢复价值631.0/860.7，与原结果一致 | [结果](ieee123_restoration_aoe/results_aoe_autonomy_validation/verification.json) |
| DECC | 并网28轮、离网19轮；目标差0.312679%/0.0335635%；离网聚合残差0.0923533kW，96个交流工作点通过 | [结果](decc_admm_aoe/results_aoe_autonomy_03/acceptance.json) |
| IEEE33 | 1500个共同场景、4500个交流快照、7521次真实MILP；迁移前后计划及成本仅有浮点舍入差 | [结果](ieee33_stochastic_aoe/results_aoe_autonomy_validation_final/verification.json) |

DECC本次完整运行没有触发冷启，冷启选择与失败回滚由共享真实求解合同覆盖；案例测试另核对原问题和冷热缓存隔离。其余四例本轮进行了入口与控制归属审计，没有重跑其历史全部数值实验。本地结果与逐扫描日志不提交Git，汇总见[自主控制验收总表](paper_reproductions/results/aoe-autonomy-verification.json)。
