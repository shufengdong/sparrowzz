# tensoreval RSS 文档索引

[案例验收规则](example_acceptance.md)：仅 `rssbundle/` 固定 OpenDSS 数值基准；其他案例检查运行与有效输出，候选引擎不绑定版本。

本目录描述 `tensoreval --dataframe` 执行的 RustScriptSimulation（RSS）脚本、
`with_dsa` 提供的配电系统分析函数，以及 `tensoreval-helics` 和 `tensoreval-hil` 的应用合同。文档以当前仓库生产代码为准，目标是让用户和
代码智能体能够从仿真需求生成可运行、可检查的 `.rss` 脚本。

## 按任务查阅

| 当前任务 | 先读 |
|---|---|
| 选择程序、确认运行目录和资源路径 | [目录与路径](../README.md#目录与路径)、[命令行参考](tensoreval_cli_reference.md) |
| 编写 RSS 或给现有研究绑定输入表 | [智能体指南](agent_quickstart.md)、[RSS 语言参考](rss_language_reference.md) |
| 选择一个 HIL 案例、接外部 PLCC 或查看策略判定 | [HIL 使用说明](hil.md)、[案例目录](../hil/README.md) |
| 搬移一个已准备好的研究 | [bundle 使用](tensoreval_cli_reference.md)、[案例资源与生成物](generated_artifacts.md) |
| 检查退出码、缺少资源或结果文件 | [验证与故障排查](validation_and_troubleshooting.md) |
| 修改受管函数、参数卡或表结构 | [机器目录合同](catalog/README.md)、[DataFrame schema](dataframe_schema_reference.md) |

## 推荐阅读顺序

1. [tensoreval 命令行与暂态仿真参考](tensoreval_cli_reference.md)：下载工具、选择执行模式、准备输入、落盘输出并区分 V12/V13/V14 暂态合同。
2. [智能体快速指南](agent_quickstart.md)：从需求选择求解器、输入和输出。
3. [RSS 语言参考](rss_language_reference.md)：语法、求值图和多结果规则。
4. [RSDss 函数参考](rsdss_function_reference.md)：DataFrame 变换函数。
5. [DSA 函数参考](dsa_function_reference.md)：`import_*` 与全部 `ds_*` 入口。
6. [AOE 自定义控制策略](aoe_custom_strategy.md)：说明 PSA Rust API、示例以及
   `ds_qsts`/`ds_radial_qsts`/`ds_newton_raphson_qsts` 的可选第 34 个 `strategy` 输入，涵盖命令审计、
   投影流、多来源所有权、检查点、故障/轨迹组合、运行模式与远程来源的验收边界。
7. [DataFrame schema 参考](dataframe_schema_reference.md)：输入表的列、类型和单位。
8. [OpenDSS 兼容矩阵](opendss_compatibility_matrix.md)：对象、命令和分析模式的对应关系。
9. [仿真配方](simulation_recipes.md)：按任务组织的可执行脚本模板。
10. [验证与故障排查](validation_and_troubleshooting.md)：结果核验、容差和错误处理。
11. [从 OpenDSS 迁移到 RSS](opendss_to_rss.md)：完整迁移流程和数值对照方法。
12. [DSS 到 RSS 严格转换](dss_to_rss.md)：`tensoreval --dss-to-rss`、bundle、成功条件和不支持诊断。
13. [PSA HELICS 应用 API](helics.md)：HELICS 3.7.1 与 QSTS 的 CLI、输入/结果 schema、PCC/曲线约束、用户确认与结果读取；机器目录为 `catalog/helics-manifest.json`。
14. [原生 AOE 工作流与物理快照](native_workflow_reference.md)：本地表导入、多结果整理、
    `aoe_workflow`、23 参数 `ds_pf_batch` 和两参数 `ds_aoe_snapshot` 的直接 RSS 调用合同。
15. [tensoreval-hil 使用说明](hil.md)：标准场景与单项选择、完整 RSS/DSS/bundle 执行、各类独立配置、报告与退出码，以及 IEEE13/IEEE123 外部控制案例。

VCCS 的公共输入新增可选 String `rms_dynamics`，用于显式选择有界 RMS 动态；
旧输入缺列行为不变，字段与限制见[电源输入合同](dataframe_schema_reference.md#voltage_source-与-current_source)。
真实动态端口及六状态有增量输出合同，HWPLL/HWPLL3 原始完整轨迹已通过固定 `1e-3` 门禁并发布。
HELICS 输入注册表与生成目录、哈希已用 `native-helics,mumps` 生成器统一刷新并校验。

只有模型、没有 Solve 的 DSS 入口先读[研究类型选择](dss_to_rss.md#study-selection)：
`--study` 选择研究，`--solver` 选择算法，`--mode` 选择交付格式；已有研究命令优先按源分类。

通用 `ds_pf` / `ds_qsts` 默认 Normal，支持 Normal、辐射状和 Newton 选择。本文档描述直接引擎能力；
机器目录已同步通用 QSTS、算法枚举与固定门面忽略声明；目录驱动 Agent/ZJUDSS 的 snapshot 加载边界见[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

启用 `with_tsa` 的 `tensoreval --df` 还提供 `ts_import_case`、`ts_runpf`、`ts_runopf` 和
`ts_time_series` 输电网入口，见[RSDss 函数参考](rsdss_function_reference.md)。它们使用
TSA 表合同，不属于 DSA 的20张网络表门面；本目录的 DSA 受管机器目录尚未发布对应 TSA 门面。
原生 AOE 工作流和物理快照入口也尚未登记为受管门面；33 个 DSA 函数及 20 个研究门面的
目录校验不代表覆盖全部 feature 下的整表函数，不能用该计数推断这些直接入口不可用。

机器可读合同的格式见 [`catalog/README.md`](catalog/README.md)。RSS 研究使用四个互补目录：

- [`catalog/functions.json`](catalog/functions.json) 固定函数分派名称、规范 arity、参数组和结果名；
- [`catalog/dataframes.json`](catalog/dataframes.json) 固定各输入、Struct 参数卡和输出 DataFrame 的完整执行 schema、dtype grammar 与继承规则；
- [`catalog/study_facades.json`](catalog/study_facades.json)（schema version 2）是 DataFrame 研究门面的权威机器合同，
  把每个函数的每个位置参数映射到精确 `schemaRef`，并用 `inputKind=model|data|struct`
  声明输入类别；结果条件的 `unless.anyEnabledRow` 表达启用策略时允许故障与轨迹组合；
  可选 `ignoredParameters` 声明当前门面忽略的 Struct 字段，详见[目录说明](catalog/README.md#门面忽略参数study_facades-version-2)。
- [`catalog/case_projections.json`](catalog/case_projections.json) 把 DSS/rssbundle 来源函数映射到
  路径无关的 DataFrame 门面，以 `projectorOutputs` 声明投影器全部有序返回表及其
  `facade_input|diagnostic` 去向，并发布结果映射和稳定 fail-closed 诊断。

HELICS 使用独立的 [`catalog/helics-manifest.json`](catalog/helics-manifest.json)、
[`catalog/helics-engine.json`](catalog/helics-engine.json) 与输入/结果目录，协议为 `psa-helics-parquet-v1`。
文档由启用 `native-helics,mumps` 的生成器导出，并与目标程序的 `cosim contract --json` 对齐；
案例位于 `../helics`，当前支持 IEEE34 一微网和三微网 QSTS。按需章节索引为
[`catalog/helics-document_index.json`](catalog/helics-document_index.json)。

生成器必须联合读取四者。禁止根据函数名、参数名或对 PSA 源码的猜测推断输入类别；同名
参数在不同门面可以引用不同 schema，例如两类 `measurement` 和恢复重构、短路研究使用的
两类 `fault`。
消费者须明确支持 `study_facades` version 2 并拒绝不支持的版本；禁止忽略新条件或回退到
未表达策略例外的 version 1。参考执行语义和迁移规则见[结果条件合同](catalog/README.md#结果条件合同study_facades-version-2)。

当前 `rssbundle` manifest 支持单研究 schema v2 和有序研究序列 schema v3，均发布
`projection` 和 `managed.rss`；schema v1 已不接受。`main.rss` 用于
复放原始 DSS 来源；受管运行必须使用 `managed.rss` 并由宿主注入 catalog 声明的全部
DataFrame 别名。受管入口中禁止出现 DSS 路径、`source_root` 或 `import_dss(...)`。

## 可信来源

文档冲突时按下列优先级判断实际行为：

1. `tensoreval` 当前发布版本中的 RSDss 整表和 DSA 函数分派实现；
2. `tensoreval` 当前发布版本中的 DataFrame 函数和表达式翻译实现；
3. `psa/src/dsa/parse/` 及各分析模块的表解析器：schema、默认值和校验；
4. 随发布版本执行的集成测试与 `psa/tests/`：可执行行为和数值边界；
5. 本目录文档。

新增或修改函数时，应在同一变更中更新函数参考、相关 schema、机器可读 catalog 和至少
一个可运行案例。不能根据 OpenDSS 属性名推测 RSS 列名，也不能根据 PSA 内部结构推测
RSDss 已公开相同入口。

文档发布流程会运行目录一致性检查，核对四个 JSON 的版本和内部引用、完整网络顺序、全部
DataFrame 研究门面、Rust `*_RESULT_NAMES` 常量与 catalog 结果列表、QSTS 状态、计量和轨迹
构造器及四张策略结果表的固定列，以及 Markdown 本地链接；潮流的详细结果表也
直接与 PSA DataFrame 构造器核对。它不会替代 Rust 编译和仿真案例测试；QSTS 的
fault/trace 条件合同仍有[已知差异](catalog/README.md#aoe-策略合同与已知边界)，不能据此宣称全部语义已同步。

HELICS 的 Markdown 是生成文档，修改时还须同步
`psa-helics/src/app_contract/docs.rs` 模板并重新生成清单哈希；单独手改 Markdown 会造成清单失配，
后续生成也会丢失修订。注册表校验只能证明目录与声明结构一致，不能代替 CLI 参数联用约束、
输入覆盖校验和应用结果导出代码的检查。

常见的跨页使用边界如下，完整说明以对应参考页为准：

- 普通 linked DSS 转换不求解；`--check` 执行求解校验，bundle 构建在暂存目录自执行。
- `--result-dir` 只保存入口返回的具名表；CSV 拒绝 List 等嵌套列，完整类型归档使用 Parquet。
- `ds_network_dynamics` 支持 29/30/35 参数，分别对应 V12/V13/V14；不能把所有扩展表都按
  `time_s,sequence` 连接。
- HELICS 的应用 Parquet 输出与原始运行报告是不同模式，`--report-dir` 和 `--output-format`
  必须联用；RMS 运行能力不等于 RMS 的应用 Parquet 结果接口已实现。

## 已验证案例

截至 2026-12-20，官方转换报告的 848 条来源记录中，245 个已发布、54 个未支持入口、
549 个模型或片段；发布 manifest 的投影均为 enabled。目录检查与既有运行时验收分别记账，
本次文档更新不代表重新求解全部案例。
上一批 12 个发布中，Celso 1 个来自原 unsupported，ADiakoptics 11 个来自原模型入口，
由调用方明确请求单次 Snapshot。其高精度独立参考通过固定门槛不等于原始 OpenDSS API
比较全部通过，也不扩展为年度或多 actor 等价。实时数量、参考口径及哈希见
[发布清单](../rssbundle/README.md#结果)，根 RSS、策略和教学入口见[示例目录](example_entrypoints.md)。
随后 DOC `ExamplesMaster.dss` 已按原始单 Solve 与末尾日志元数据合同发布，具体数值范围仍以
其发布证据为准，不能沿用早期尾部 BatchEdit 阻塞结论。

| 案例 | 分析 | 主要输出 | 验证 |
|---|---|---|---|
| [SeasonTarget基础](../rssbundle/season_base_publication_evidence.md) | 原始单步Snapshot，保留季节源设置 | 41行 `bus_phase` | 双算法exact、源V/I/PQ/损耗/3tap；年度共同队列未闭合，未发布 |
| [RunVplot](../rssbundle/runvplot_ckt5_publication_evidence.md) | 补官方同字节主文件别名的Snapshot | 3473行 `bus_phase` | 3437原生节点、36零节点、源/损耗/4电容；搬移一致 |
| [DOC 2_2](../rssbundle/doc_2_2_publication_evidence.md) | 相间故障与DOC／过流保护原始两阶段 | 最终1170行 `bus_phase` | 35个实际开断及执行时刻、77计量器完整原生门禁；改名搬移一致 |
| [DOC 2_1](../rssbundle/doc_2_1_publication_evidence.md) | 馈线退出原始两阶段Snapshot | 最终1170行 `bus_phase` | 9个实际DOC开断、77计量器和公开端口完整原生门禁；改名搬移一致 |
| [DOC 1_2](../rssbundle/doc_1_2_publication_evidence.md) | S203故障原始两阶段Snapshot | 最终1170行 `bus_phase` | Normal／Newton完整保护与计量门禁；改名搬移一致；后续2_1的已验证开断边界见上一行 |
| [DOC 1_1](../rssbundle/doc_1_1_publication_evidence.md) | 原始两阶段Snapshot | 最终1170行 `bus_phase` | 两阶段全节点、68保护/77计量、完整区域和231边界相V/I/PQ；改名搬移一致 |
| [ExpControl](../rssbundle/expcontrol_publication_evidence.md) | 原始五段Daily／Static | 最后阶段5个节点 | 独立消费者逐时点V/I/PQ、25最终节点和五段源／损耗；原位／改名搬移一致 |
| [Civanlar](../rssbundle/civanlar_snapshot_publication_evidence.md) | 显式调用方Snapshot | 51行 `bus_phase` | 114线路相端口、源／损耗、16控制；裸Solve与显式模式反例分别验证 |
| [单 PV Watt-Var](../rssbundle/Examples/InverterModels/PVSystem/InvControl/watt-pf_watt-var/dss/SnapShot_wattvar.rssbundle) | 显式Snapshot | 3行 `bus_phase` | 原始点及十二个VARMAX变体，静态／执行计划双入口；全节点、PV／源功率与损耗；搬移一致 |
| [CIM IEEE13](../rssbundle/Examples/CIM/IEEE13_CDPSM.rssbundle) | 两阶段Snapshot | 最终`bus_phase` | 各阶段57个原生节点、24个绕组相端口及控制／储能；非零中性点由消费者恢复 |
| [北美低压网 Master](../rssbundle/IEEETestCases/LVTestCaseNorthAmerican/Master.rssbundle) | Snapshot | `bus_phase` | 1170节点、420变压器物理相端口V/I/PQ、源功率及损耗 |
| [北美低压网 SecPar](../rssbundle/IEEETestCases/LVTestCaseNorthAmerican/SecPar.rssbundle) | Snapshot | `bus_phase` | 1170节点、420变压器物理相端口V/I/PQ、源功率及损耗 |
| [`../bmopf_4bus_power_flow.rss`](../bmopf_4bus_power_flow.rss) | BMOPF 4Bus Radial 静态潮流 | `bus_phase` | OpenDSS 复电压 |
| [`../bmopf_ieee13_power_flow.rss`](../bmopf_ieee13_power_flow.rss) | BMOPF IEEE13 Radial 静态潮流 | `bus_phase` | OpenDSS 复电压 |
| [`../bmopf_ieee34_power_flow.rss`](../bmopf_ieee34_power_flow.rss) | BMOPF IEEE34 Radial 静态潮流 | `bus_phase` | OpenDSS 复电压 |
| [`../ieee13_power_flow.rss`](../ieee13_power_flow.rss) | Radial 静态潮流 | `bus_phase` | OpenDSS 复电压 |
| [`../ieee34_power_flow.rss`](../ieee34_power_flow.rss) | Radial 静态潮流 | `bus_phase` | OpenDSS 复电压 |
| [`../ieee123_power_flow.rss`](../ieee123_power_flow.rss) | Radial 静态潮流 | `bus_phase` | OpenDSS 复电压 |
| [`../ieee13_harmonic.rss`](../ieee13_harmonic.rss) | 谐波 | `bus_voltage` | OpenDSS 复电压 |
| [`../ieee34_harmonic.rss`](../ieee34_harmonic.rss) | 谐波 | `bus_voltage` | OpenDSS 复电压 |
| [`../ieee13_short_circuit.rss`](../ieee13_short_circuit.rss) | 单相接地短路 | `fault` | OpenDSS 复相量 |
| [`../ieee34_short_circuit.rss`](../ieee34_short_circuit.rss) | 单相接地短路 | `fault` | OpenDSS 复相量 |
| [`../4bus_daily_qsts.rss`](../4bus_daily_qsts.rss) | 三时点 Daily QSTS | `bus_phase` | 36 行 OpenDSS 复电压 |
| [`../ieee13_daily_qsts.rss`](../ieee13_daily_qsts.rss) | IEEE13 全负荷三时点 Daily QSTS | `bus_phase`, `load_state`, `summary` | 可执行行为与完整行覆盖 |
| [`../case14_4bus_master_slave_pf.rss`](../case14_4bus_master_slave_pf.rss) | case14 正序主网 + 4Bus 三相配网主从分裂 | `bus0..3` 等各轮 DataFrame | 显式执行三轮、PCC 功率与电压交换 |
| [`../rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle`](../rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle) | 10 ms Distance Relay 网络暂态 V12 | 15 张 V12 长表 | OpenDSS 数值、29 个事件、9 组 Relay 终态 |
| [`../rssbundle/Examples/DistanceRelays/TD21RelayTest.rssbundle`](../rssbundle/Examples/DistanceRelays/TD21RelayTest.rssbundle) | 1 ms TD21 网络暂态 V12 | 15 张 V12 长表 | OpenDSS 数值、动作顺序/次数和 Relay 终态 |

## 运行入口

```bash
tensoreval --df sparrowzz/dss/4bus_daily_qsts.rss
```

暂态 bundle 直接运行并把 15 张结果完整写入目录：

```bash
tensoreval --result-dir /tmp/dynamic-results \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
```

`--dataframe` 和 `--df` 等价。Normal（`current_injection`）与 Newton 的静态潮流、QSTS 和
状态估计还需要选择包含 Native 稀疏后端（MUMPS 或 MKL）的发布版本。
通用 `ds_pf` 的 21 参数、`ds_qsts` 的 33/34 参数、Normal 默认值、固定门面的参数忽略及 execution/sequence 的算法选择
见[DSA 函数参考](dsa_function_reference.md#3-静态潮流)。谐波整网案例应使用发布版二进制。

## 文档维护与生成边界

手写指南、机器合同与生成索引分别维护。修改功能时先核对实际 CLI 和函数分派，再更新
函数签名、输入/结果 schema、相关指南及案例；直接引擎可用与受管 catalog 可用须分别声明。
发布计数取 `conversion_report.csv`，profile 分布取实际 manifest；历史日志中的数字不能
覆盖当前清单。`converted` 是各自验收范围内的发布状态，不保证原始研究流程和原始 API
比较全部等价。

从 eig-rs 根目录运行以下不求解仿真的检查：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/docs/catalog/validate_catalog.py
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/docs/catalog/test_validate_catalog.py
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/tools/test_audit_example_entrypoints.py
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/tools/audit_example_entrypoints.py --check
tensoreval-helics api-docs --layout helics --out sparrowzz/dss/docs --verify
```

`example_entrypoints.json/md` 必须用 `audit_example_entrypoints.py --write` 一起生成，保留
`execution_evidence` 原身份；`--write` 不执行报告中的命令，不能刷新历史运行结论。
HELICS 的 13 个受控文件由同版本、启用 `native-helics,mumps` 的
`tensoreval-helics api-docs --layout helics --out sparrowzz/dss/docs` 生成，再执行 `--verify`。
修改生成内容须同步 `psa-helics/src/app_contract/docs.rs` 模板或对应注册表，不能单改
Markdown 或手算清单哈希。所有检查通过后，还需按功能变更选择相应 Rust/CLI 和独立数值测试；
文档校验本身不重新执行全部 bundle 或启动 HELICS 联邦。

## 历史复核记录

本节保留当时的发布数量和停止原因，不作为当前状态；后续发布以[当前清单](../rssbundle/README.md#结果)为准。

2026-12-10已完成剩余60项官方入口复扫，当时发布保持212；6项值得优先验证已有运行时／调用环境方向，
其余按编排／模型、会话片段、缺资产和原生参考分类。逐项依据与后续顺序见[扫描报告](../rssbundle/remaining60_scan_20261210.md)。

2026-12-10按扫描顺序接入RunVplot，当时213个bundle；本例补充官方同字节主文件别名，原归档仍缺该资产。
数值、控制与搬移范围见[发布证据](../rssbundle/runvplot_ckt5_publication_evidence.md)。60项扫描保留接入前历史口径。

2026-12-10继续接入SeasonTarget基础Snapshot，当时214个bundle；保留全局季节设置，仅无StorageController／EnergyMeter单步Snapshot。
年度控制队列轨迹尚不等价，未发布；完整边界见[基础发布与年度停止](../rssbundle/season_base_publication_evidence.md)。

2026-12-10继续复核Celso，原始模型的调用方Snapshot候选可执行，但近零线路端口PQ未过固定门禁，未新增bundle；
当时仍214个发布入口。原生参考自身也有mVA级端口残差，停止依据见[Celso复核](../rssbundle/celso_recheck_evidence.md)。
后续 Celso 已按显式 Snapshot 和高精度独立参考发布，原始 API 差异与原生 Newton 不收敛边界
继续保留，不能用早期停止记录覆盖当前发布状态。

可独立运行的 HIL 案例与两个二进制的启动命令见 [HIL 案例目录](../hil/README.md)。
