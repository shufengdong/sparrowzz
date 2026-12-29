# 技术文档与案例导航

[返回资源首页](../README.md) · [软件产品总览](../products/README.md)

本页连接产品介绍、专业技术资料及实验资源。按应用需求进入对应产品，按技术文档理解接口和使用条件，再选择能够直接阅读或运行的参考案例。产品目标、技术实现范围与案例实际证据分层维护。

## 从产品进入技术与案例

| 产品或研究需求 | 技术文档 | 推荐参考案例 |
| --- | --- | --- |
| [微网协调控制器](../products/control-runtime.md) | [控制器集成与策略开发](controller-integration.md)、[AOE 自定义策略](../dss/docs/aoe_custom_strategy.md) | [IEEE123 规则与优化策略闭环](../dss/hil/plcc_ieee123/README.md) |
| [输电网分析与优化](../products/power-system-engine.md) | [RSPower 算法与数据](../rspower/README.md)、[最优潮流](../rspower/docs/OPF.md) | [IEEE30 交流潮流脚本](../rspower/examples/runpf_case30.txt)、[输电网测试脚本](../rspower/tests/) |
| [三相配网与微网计算](../products/power-system-engine.md) | [TensorEval](../dss/docs/tensoreval.md)、[DSA 函数与数据表](../dss/docs/dsa_function_reference.md) | [基础仿真入口](../dss/docs/example_entrypoints.md)、[便携案例](../dss/rssbundle/docs/README.md) |
| [工业通信与设备接入](../products/industrial-communication.md) | [工业通信与设备接入](controller-integration.md#工业通信与设备接入)、[HIL 输入](../dss/docs/hil-input-reference.md) | [IEC104 控制器联调](../dss/hil/plcc_ieee13_input_change/README.md)、[通信异常](../dss/hil/communication/README.md) |
| [主配微一体化联合仿真](../products/simulation-validation.md) | [主配微模型与仿真工具](grid-simulation.md)、[HELICS 输入](../dss/docs/helics-input-reference.md)、[结果](../dss/docs/helics-result-reference.md) | [IEEE118／123 主配](../dss/helics/td_tsa_dsa/README.md)、[IEEE118／34／ISource 主配微](../dss/helics/transmission_distribution_microgrid/README.md) |
| [控制器半实物验证](../products/reference-platform.md) | [核心板与 I/O 平台技术说明](reference-platform.md)、[HIL 工具](../dss/docs/tensoreval-hil.md) | [通信闭环](../dss/hil/README.md)、[保护策略](../dss/hil/protection/README.md) |

## 按技术领域探索

| 技术领域 | 专业文档与资源 |
| --- | --- |
| 电力系统模型与算法 | [RSPower](../rspower/docs/README.md)、[DSA 函数](../dss/docs/dsa_function_reference.md)、[配电网理论笔记](../dss/notes/README.md) |
| 数学优化与数值求解 | [数学模型与案例](../math/README.md)、[RSPower OPF](../rspower/docs/OPF.md) |
| 脚本与数据处理 | [RustScript 手册](../rustscript/docs/RustScript手册.md)、[RSS 语言](../dss/docs/rss_language_reference.md)、[RSDss 函数](../dss/docs/rsdss_function_reference.md)、[DataFrame schema](../dss/docs/dataframe_schema_reference.md) |
| 控制模型、命令与反馈 | [控制器集成](controller-integration.md)、[AOE 策略](../dss/docs/aoe_custom_strategy.md)、[工作流与快照](../dss/docs/native_workflow_reference.md) |
| 电网仿真与多角色协同 | [主配微仿真](grid-simulation.md)、[三个工具的技术索引](../dss/docs/README.md) |
| 硬件与真实设备 | [参考平台技术说明](reference-platform.md)、[HIL 输入及实时选项](../dss/docs/hil-input-reference.md) |
| 兼容性、验收与结果复核 | [OpenDSS 兼容矩阵](../dss/docs/opendss_compatibility_matrix.md)、[案例验收规范](../dss/docs/example_acceptance.md)、[验证与故障排查](../dss/docs/validation_and_troubleshooting.md) |
| 专项数据与教学资料 | [通用数据索引](../data/README.md)、[配电网专题笔记与课件](../dss/notes/README.md) |

## 文档职责与维护约定

| 归属 | 维护内容 |
| --- | --- |
| `products/` | 客户需求、产品功能、优势、典型应用及目标交付形态。具体支持范围和版本证据通过链接查询技术资料。 |
| `docs/` | 跨模块导航、组合关系、参考部署与集成说明。专业算法、接口字段与命令参数指向各自技术文档。 |
| `rspower/`、`dss/`、`math/`、`rustscript/` | 所属领域的实际算法、输入输出、脚本语言、技术原理及案例。 |
| 各案例目录 | 模型与配置、运行步骤、预期输出、参考证据及案例适用条件。 |
| 专业目录的 `docs/`、`bench/`、`notes/` 等 | 技术说明、性能基准、理论笔记与专题材料按用途归档。冻结的历史证据保持原位置与身份，本地草稿与运行产物不列为正式发布文档。 |
| `eig-rs` 各代码模块的文档 | 实现架构、构建特性、内部协议、发布和验收记录。完整工作区可通过链接进入。 |

同一操作及接口的详细说明由一个权威技术页面维护，其他页面通过链接引用。产品页使用能力架构图和应用示意图帮助客户理解价值；技术页维护执行条件、参数及模型约束。案例入口应能返回相关技术指南与对应产品。生成文档和机器合同遵循[维护规范](../dss/docs/documentation_maintenance.md)，导航通过手写索引维护。

各专业目录以 `README.md` 作为入口，较长的正式技术文档归属相应 `docs/`，案例操作说明与案例资源放在一起。专题笔记、课件和历史证据各自保留出处。对于不随 Git 分发的运行结果或历史本地快照，在相关案例说明内明确其证据属性和生成方式；无需本地结果即可阅读的技术指南与案例入口使用纳管资源。已完成的一次性设计与实施计划提炼至长期技术契约，原版本通过 Git 历史查阅；被冻结身份清单引用的历史文档保持原位置和原字节。
