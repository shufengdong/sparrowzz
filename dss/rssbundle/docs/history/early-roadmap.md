# 早期改造路线与首诊断分布

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

<a id="改造路线和状态"></a>

## 改造路线和状态

本节及下节的路线、状态和诊断分布保留 ExpControl 发布阶段的历史口径，不是当前待办清单。
当前发布和扫描统计见[结果](../README.md#结果)，现行准入与拒绝边界以生产代码、可执行测试及各批次证据为准。

1. **已完成：所有带 `Solve` 的入口交给 PSA execution plan。** 单次 Snapshot、Snapshot 初始化后
   继续 Daily/Duty 均由同一有序执行合同处理；`StaticPowerFlow` 只用于显式指定的纯模型 Snapshot。
2. **首轮已完成：求解设置由 PSA 统一解释。** `EarthModel`、`Algorithm`、
   `maxiter/maxiterations`、`maxcontroliter/maxcontroli` 和 `tolerance` 已纳入执行合同；写在 `Set`
   或最终 `Solve` 上的迭代参数都会进入实际潮流参数。`miniterations` 尚无 PSA 等价语义，继续明确失败。
   旧 `snapshot_set` 代码只保留给静态投影兼容测试，原生 `Solve` 不再经过该白名单。
3. **已完成：暴露 `tensoreval --study`。** 支持 `snapshot`、`execution`、`harmonic`、`auto-add`、
   `relcalc` 和 `dynamic`；`--study snapshot` 可为纯模型入口指定单次静态研究。
4. **已完成：以 PSA 的机器可读诊断合同为准。** `dss2rss` 以 import profile 返回的 `severity`
   决定 Warning 放行、Error 阻断，不再解析诊断码或英文 message。
5. **部分完成：保留 Source 图和声明目录。** 未删改的纯模型直接沿用原始 `Source`；execution epoch
   会重新附加坐标文件和已识别的数据资产。跨目录 `../` 和 LoadShape 的文本/Sng/Dbl 资产已进入
   同一来源与 bundle 合同；其余 64 个尚未发布入口仍须逐项验证其他对象和执行语义。
6. **已完成分类层改造：让 PSA 判断连续执行是否可表达。** Snapshot+Daily/Duty 不再被分类器统一
   拒绝；具体状态转换仍由 execution plan fail closed。
7. **部分完成：为非电气副作用定义显式策略。** `BusCoords/LatLongCoords` 已保留资产并产生稳定
   Warning，`Plot/Show` 已作为不改变电气状态的输出副作用处理。`Export/CaseName/CPU/Parallel`
   的 calculation/exact 模式和 bundle manifest 清单仍待补齐。`Open/Close/Enable/Disable/BatchEdit`
   继续按电气状态修改处理。
8. **已完成三个优先入口的 FaultStudy 适配。** 已规定母线、故障类型、相别、0.1 Ω 默认故障电阻和结果
   长表主键，并通过 IEEE123、IEEE34 和 IEEE37 官方入口及对应数值参考。

对应代码落点如下：

| 位置 | 修改职责 |
|---|---|
| `mems/src/dss2rss/classify.rs` | 归一化 `snap`；取消单 Snapshot 静态化和可表达 continuation 的预拒绝；分类只选择 PSA adapter，不重复验证对象语义。 |
| `mems/src/dss2rss.rs` | 原生 `Solve` 绕过 `snapshot_set`；移除基于 message 的安全白名单；未删改纯模型保留原始 Source。 |
| `mems/src/dss2rss/compiler.rs` | 所有原生 `Solve` 优先调用 `import_dss_execution_plan`；把 DSS 求解预算传入生成 RSS 的 `para`；保留 PSA Error 原样诊断。 |
| `mems/src/bin/tensoreval.rs` | 增加并记录 `--study`；帮助文本、错误提示、check 和 bundle 模式使用同一枚举。 |
| `psa/src/dsa/parse/dss_import.rs` | 统一区分网络全局设置、求解参数和研究调度；`execution_epoch_source` 保留 referrer directory；需要时增加稳定的诊断 disposition。 |
| `mems/src/dss2rss/bundle.rs` | 在 calculation 模式的 manifest 中记录被省略的非电气命令及源位置，bundle 复跑时校验同一清单。 |

后续回归门禁应直接使用上述已识别官方入口，并把验证分成三层：转换和 bundle 自执行、PSA 与
OpenDSS 的 V/I/P/Q/loss/control 数值比较、被省略副作用的 manifest 精确比较。每修复一个首要阻断都要
复测当前 64 个尚未发布入口，因为当前报告只保证首个稳定诊断，不能据此推断该文件后面没有第二个缺口。

<a id="主要原因"></a>

## 主要原因

`primary_diagnostic` 是报告所保存的首个阻断。本轮七个后续入口已按排序修复后的严格检查更新；
其余入口沿用此前的首诊断，均不能据此推断后面没有其他缺口。`all_diagnostic_codes` 保存该次检查的诊断集合。

| 数量 | 分类 | 诊断码 | 原因 |
|---:|---|---|---|
| 9 | `unsupported` | `PSA.DSS.EXECUTION.INCLUDE_LOAD_FAILED` | 展开后的 include 在 execution epoch 中无法便携重建。 |
| 9 | `unsupported` | `TENSOREVAL.DSS.CLASSIFY.NATIVE_LIFECYCLE_UNSUPPORTED` | 记录的完整入口请求尚未完成适配的生命周期；不从其他同名或初始化案例外推。 |
| 6 | `unsupported` | `READ.IO.OPEN` | 官方快照引用的数据文件确实缺失。 |
| 5 | `unsupported` | `PSA.DSS.SET.UNSUPPORTED` | PSA execution plan 不支持该 Set 选项。 |
| 4 | `unsupported` | `PSA.DSS.EXECUTION.COMMAND_UNSUPPORTED` | 本轮四个 DOC 入口的 Relay BatchEdit 无已准入的执行映射。 |
| 4 | `unsupported` | `PSA.DSS.LINE.GEOMETRY_INVALID` | 引用导线参数或几何无法形成当前合同下的有效线路；IEEE9500 含非正载流量。 |
| 4 | `unsupported` | `PSA.DSS.NODE.PHASE_LABEL_UNSUPPORTED` | 节点/相导体编号超出当前网络表约束。 |
| 3 | `unsupported` | `READ.DSS.RETAINED_SOURCE_ONLY` | 属性只保留在源信息中，当前计算合同不会消费。 |
| 3 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED` | 模型可导入，但所选求解器不支持该拓扑、后端不可用或未收敛。 |
| 2 | `unsupported` | `PSA.DSS.GENERATOR.MODEL3.EXECUTION_UNSUPPORTED` | Generator Model 3 尚无 execution plan 等价运行语义。 |
| 2 | `unsupported` | `PSA.DSS.OBJECT.UNSUPPORTED` | 使用了当前 importer 未覆盖的 DSS 对象。 |
| 2 | `unsupported` | `READ.DSS.PROPERTY_UNKNOWN` | 包含导入器未知的对象属性。 |
| 2 | `unsupported` | `READ.DSS.VALUE_UNSUPPORTED` | 对象值或控制行为被识别，但当前计算合同不能保持。 |
| 2 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.SET_UNSUPPORTED` | `Set` 选项尚无可验证的 RSS 执行语义。 |
| 1 | `unsupported` | `PSA.DSS.EXECUTION.ORDER_UNREPRESENTABLE` | 对象／设置的执行时序尚不能由当前入口合同表达。 |
| 1 | `unsupported` | `PSA.DSS.GENERATOR.USER_MODEL_UNSUPPORTED` | Generator 用户模型依赖外部实现，PSA 无法无损执行。 |
| 1 | `unsupported` | `PSA.DSS.PROPERTY.SEMANTIC_UNREPRESENTABLE` | Storage-target InvControl 不能由当前 PVSystem-only typed runtime 无损表达。 |
| 1 | `unsupported` | `PSA.DSS.REGCONTROL.PROPERTY_UNSUPPORTED` | RegControl 属性尚无 transformer/control 表语义。 |
| 1 | `unsupported` | `READINESS.SOURCE.DEFAULTED` | 关键源参数需要默认值，严格 profile 不能证明等价。 |
| 1 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.COMMAND_UNSUPPORTED` | 运行命令尚无可验证的 RSS 映射。 |
| 1 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.POST_SOLVE_MUTATION` | 独立入口在首次 Solve 后修改模型，尚无 execution-plan 映射。 |
