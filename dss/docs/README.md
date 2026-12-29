# TensorEval 仿真工具文档

[技术文档与案例导航](../../docs/README.md) · [主配微一体化仿真产品](../../products/simulation-validation.md) · [电力系统计算引擎产品](../../products/power-system-engine.md)

本目录围绕三个命令行工具组织：`tensoreval` 负责单进程分析与策略仿真，
`tensoreval-hil` 负责保护场景、外部控制器和实时循环，`tensoreval-helics` 负责多角色联合仿真。
先按研究需要选择工具，再阅读对应输入、运行与结果合同。

## 选择工具

| 仿真需求 | 工具 | 主指南 | 案例资源 |
|---|---|---|---|
| 主网潮流、最优潮流与独立时序 | `tensoreval` / PSA TSA | [RSPower 算法及计算入口](../../rspower/README.md) | [主网案例](../../rspower/examples/) |
| 潮流、QSTS、短路、谐波、RMS 暂态，或在同一进程运行物理与 AOE 策略 | `tensoreval` | [单进程分析与策略仿真](tensoreval.md) | [基础 RSS 与策略目录](../README.md#案例说明)、[便携包](../rssbundle/docs/README.md) |
| 终端保护、通信异常、PLCC/IEC104 闭环，或 I/O 与实时循环 | `tensoreval-hil` | [保护、外部控制与实时](tensoreval-hil.md) | [HIL 案例](../hil/README.md) |
| 将馈线、微网、控制器或主配系统拆成角色，按 HELICS 时间和消息合同联合推进 | `tensoreval-helics` | [多角色联合仿真](tensoreval-helics.md) | [HELICS 案例](../helics/README.md) |

“暂态”或“多个网络”本身不决定工具：独立网络动态可使用 `tensoreval`；
同一求解会话中的多馈线与联络开关可使用 HIL 场景；需要不同 federate 交换量测并协调时间时选择 HELICS。
AOE 策略在同一进程运行时用 `tensoreval`，委派给外部 PLCC 时用 `tensoreval-hil`。

主网平衡交流计算与配微网三相分析之间的接口及协同案例见[主配微仿真技术导航](../../docs/grid-simulation.md)。

## 按工具阅读

### tensoreval：单进程分析与策略仿真

从[主指南](tensoreval.md)选择 RSS、DSS 或 rssbundle，完成输入准备、求解与结果落盘。

- [命令行与暂态参考](tensoreval_cli_reference.md)：执行模式、导出、转换、研究选择与暂态结果。
- [仿真配方](simulation_recipes.md)：静态潮流、QSTS、短路、谐波、储能、保护与混合研究。
- [AOE 自定义策略](aoe_custom_strategy.md)与[原生工作流和物理快照](native_workflow_reference.md)：策略接入、命令与候选事务。
- [OpenDSS 脚本迁移](opendss_to_rss.md)与[DSS→RSS 转换](dss_to_rss.md)：从来源模型建立可执行研究或便携包。

### tensoreval-hil：保护、外部控制与实时

从[主指南](tensoreval-hil.md)选择场景 TOML、完整 RSS、IEC104 文件试验或服务研究。
完整 RSS 路径与 `tensoreval` 共用执行库；`--hil-config` 补充外部控制器分配。

- [输入参考](hil-input-reference.md)：入口参数、场景 TOML、完整脚本兼容、同步配置、IEC104 与实时选项。
- [结果参考](hil-result-reference.md)：目录规则、逐拍表、策略报告、运行状态、退出码与服务复核。
- [通用动态场景](../hil/scenarios/README.md)：独立多馈线、强耦合与扫描。
- [保护案例](../hil/protection/README.md)和[通信异常](../hil/communication/README.md)：动作、确认、预期失败及逐拍证据。
- [完整 RSS 同步 PLCC](../hil/rss_controller/README.md)：本地与远端 AOE 使用同一物理研究。
- [IEEE13 IEC104](../hil/plcc_ieee13_input_change/README.md)与[IEEE123 IEC104](../hil/plcc_ieee123/README.md)：部署、reset 与闭环推进。

PLCC 是对应案例中的外部控制器，启动与连接命令随案例说明给出。
硬件接线、服务 API 和开发回归从主指南末尾进入代码模块的长期合同。

### tensoreval-helics：多角色联合仿真

从[主指南](tensoreval-helics.md)选择案例、核对运行能力、校验输入并启动联邦。
工具负责启动 broker 和原生角色；正常运行消费已准备好的案例资源。

- [完整案例目录](../helics/README.md)：基础馈线、EV、IEEE34 微网以及主配/主配微入口。
- [主指南中的 CLI 参考](tensoreval-helics.md#capabilities)：目标程序的应用合同。
- [输入表](helics-input-reference.md)、[结果表](helics-result-reference.md)与[兼容边界](tensoreval-helics.md#version-matching)：角色、时间、PCC、曲线和交付格式。
- [生成案例命令](tensoreval-helics.md#qsts-published-cases)与[服务端集成流程](tensoreval-helics.md#select-template)：CLI 操作及其与服务端管理职责的边界。

## 共享语言、模型与接口参考

| 文档 | 适用范围 |
|---|---|
| [RSS 语言](rss_language_reference.md)、[RSDss 函数](rsdss_function_reference.md) | `tensoreval` 与 HIL 完整脚本路径；HELICS 正常运行按案例合同装载角色输入 |
| [DSA 函数](dsa_function_reference.md)、[DataFrame schema](dataframe_schema_reference.md) | PSA 数据与研究合同；HELICS 命名投影还须满足其专用输入/结果注册表 |
| [OpenDSS 兼容矩阵](opendss_compatibility_matrix.md) | 对象、命令、分析与生命周期的有界支持范围 |
| [智能体指南](agent_quickstart.md) | 先选工具，再按目标入口编写 RSS 或使用已有案例 |
| [机器目录](catalog/README.md) | RSS 受管门面、输入类别、参数卡与结果条件；HELICS 使用独立的 `catalog/helics-*` 合同 |

同一 PSA 求解能力可以被不同工具调用，命令行参数、案例配置和结果协议仍遵循各工具自己的合同。
例如 `tensoreval` 转换参数中的 `--study` 选择研究，HIL 的 `--study` 指服务研究 JSON。

## 输入选择与输出参数

| 工具或路径 | 选择输入 | 输出 |
|---|---|---|
| `tensoreval` | RSS/DSS/rssbundle 位置参数；RSS DataFrame 模式用 `--df` | `--result-dir`，`--output-format csv|parquet` |
| HIL 完整脚本 | 与普通完整输入共用执行，按需加 `--hil-config` | `--result-dir`，具名结果表 |
| HIL 场景 / IEC104 | `--scenario` / `controller --config`；单项场景直接选文件 | `--out`，策略或物理运行产物 |
| HELICS `cosim` | `--case` 选择案例；覆盖表按专用合同提供 | 原始运行用 `--result-dir`；应用 Parquet 模式同时提供 `--report-dir`、`--output-format parquet` |
| HELICS 主配 / 主配微 | `qsts td-run` / `qsts hierarchical-run --case` | `--output`，完整联邦报告 |

运行目录、相对路径和资源复制见[总览的目录与路径](../README.md#目录与路径)。
输出参数同名时，目录内容也须按对应协议读取；详细格式和覆盖规则在各工具主指南中说明。

## 验证与维护

- [案例验收规则](example_acceptance.md)：区分普通运行、固定数值参考、HIL 预期失败与 HELICS 协议验收。
- [验证与故障排查](validation_and_troubleshooting.md)：先按工具检查入口，再检查模型、参数和输出。
- [维护与发布](documentation_maintenance.md)：文档与机器合同、案例资源、生成物、发布证据和 Git 边界。
- [生成示例索引](example_entrypoints.md)：基础 RSS、策略等入口及历史教学记录；HIL、HELICS 的运行资源由各自案例索引维护。

普通工具指南、总索引及 HIL 的主指南、输入和结果参考为手写文档；HELICS 对应的三份文档由
生产模板及注册表生成。修改生成内容须同步模板、章节索引和文件哈希清单。

## 可信来源

各工具的参数分派、生产解析器和执行结果优先于说明文字；完整优先级及发布约束见
[可信来源](documentation_maintenance.md#可信来源)。

## 已验证案例

当前范围由[各工具的案例索引](#选择工具)和实际运行证据定义。
数值参考与发布依据统一从[验收索引](documentation_maintenance.md#已验证案例)查阅。

## 运行入口

按上方三工具主指南准备输入并运行；版本能力、参数和输出细则由相应参考页维护。

## 文档维护与生成边界

文档、机器合同与生成清单分别维护，具体命令见
[文档维护与生成边界](documentation_maintenance.md#文档维护与生成边界)。

## 历史复核记录

历史计数、停止原因与后续发布状态见
[历史复核记录](documentation_maintenance.md#历史复核记录)，不覆盖当前案例清单。
