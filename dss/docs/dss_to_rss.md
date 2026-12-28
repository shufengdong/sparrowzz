# DSS 到 RSS 严格转换

转换命令由 [tensoreval](tensoreval.md)提供。后续独立执行、外部控制与联邦协同的选择见[三个工具总索引](README.md)，不要把转换参数直接套用于 HIL 或 HELICS。

`tensoreval --dss-to-rss` 把一个本地 OpenDSS `.dss` 入口文件转换成可由
`tensoreval --df` 执行的
`.rss` 脚本。转换器在写文件前展开并审计本地 `Redirect`/`Compile` 文件树，按 PSA
当前契约导入电气内容并生成对应入口。普通 linked 转换不执行求解；`--check` 执行求解校验，
bundle 构建在暂存目录中完成自执行后发布。`tensoreval` 的全部输入模式、输出文件和暂态结果见
[命令行与暂态仿真参考](tensoreval_cli_reference.md)。

## 1. 命令

直接计算 DSS：

```bash
tensoreval path/to/run.dss
```

只转换为 linked RSS，不执行生成脚本：

```bash
tensoreval --dss-to-rss --output path/to/run.rss path/to/run.dss
```

随后执行生成文件：

```bash
tensoreval --df path/to/run.rss
```

省略 `--output` 时生成同目录同名的 `path/to/run.rss`：

```bash
tensoreval --dss-to-rss path/to/run.dss
```

`--dss2rss`、`--dsstorss` 和 `--dss_to_rss` 是 `--dss-to-rss` 的等价别名，输出和错误
处理合同完全相同。

普通 linked 转换仍执行解析、分类和转换所需的导入检查，但生成成功不等于求解成功。
需要实际求解校验时添加 `--check`，或随后运行生成的 RSS。目标 RSS 已存在时拒绝覆盖；
使用 `--output` 选择路径，使用 `--force` 覆盖已有输出。

直接计算和转换共用同一个分类、导入和求解实现。一个 `.dss` 必须是唯一位置参数。
直接计算不接受 `--input`；转换时 `--input NAME=FILE` 只与不带 `--check` 的 `--mode bundle`
联用，运行已有 bundle 时也不接受外部输入覆盖。
自动选择时保留受支持的 DSS `Algorithm` 数值算法；未指定时默认 Normal（`current_injection`），
不会仅按辐射状拓扑改选前推回代。Snapshot 转换对要求完整 Newton 的常功率 PV 模型有专门边界：
Auto 选择 Newton，显式 Normal/Radial 会返回边界诊断。

只检查而不写文件时使用 `tensoreval --dss-to-rss --check INPUT.dss`；`--check` 不创建目标产物，
因此不会因该目标已存在而要求 `--force`。实际生成时才检查已有输出并要求显式覆盖。
`--solver auto` 是默认值；`--solver normal`、`--solver radial` 和 `--solver newton-raphson`
可显式覆盖选择。Normal 与 Newton 都要求可用的 Native 稀疏后端（MUMPS 或 MKL）。
execution/mixed sequence 的 `para.solver=normal` 同样有效，固定 Normal；`radial` 固定辐射状，
两者拒绝冲突的 `algorithm`。旧 `solver=newton` 为矩阵路由，可搭配 Normal/Newton。
固定静态和固定 QSTS 门面忽略 `para.algorithm`，通用 `ds_pf` / `ds_qsts` 保留该选择。
详见[潮流函数参考](dsa_function_reference.md#3-静态潮流)及[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

只有模型定义、没有 `Solve` 或专用研究命令的文件必须显式指定研究类型。例如：

```bash
tensoreval --dss-to-rss --check --study snapshot path/to/model.dss
```

`--study` 支持 `snapshot`、`execution`、`fault-study`、`harmonic`、`study-sequence`、`auto-add`、
`relcalc` 和 `dynamic`。模型入口需要显式选择适用的研究；已有命令流仍先自动分类，并不是
任何 `--study` 都会强行覆盖源生命周期。`execution` 可提升单 Snapshot 为执行计划；无 Solve 的唯一完整 Circuit 则在声明后执行一次调用方裸 Solve，保留源中的 Mode、Number、步长和控制设置，
`study-sequence` 可提升符合续接合同且至少包含两个阶段的命令流；它们不跳过严格语义检查。

<a id="study-selection"></a>

### 1.1 研究类型选择：`--study`

三个转换参数分别回答不同问题：`--study` 选择研究类型，`--solver` 选择求解方法，
`--mode linked|bundle` 选择交付格式。它们都要求 `--dss-to-rss`，不能用来覆盖已有
`.rss` 或 `.rssbundle` 的运行配置。`--study` 每次只接受一个值，没有 `auto` 取值；
省略时按 DSS 命令流自动分类，只有模型而没有研究命令时返回
`TENSOREVAL.DSS.CLASSIFY.STUDY_REQUIRED`。

| 取值 | 作用 | 输入前提与边界 |
|---|---|---|
| `snapshot` | 对完整声明模型请求单个稳态运行点 | 无 Solve 模型先试静态投影；静态导入失败后由单步 Snapshot 执行计划再次严格验证 |
| `execution` | 使用执行计划合同 | 可将已有的普通单 Snapshot 提升为执行计划；本身不为无 Solve 模型追加求解命令 |
| `fault-study` | 选择 FaultStudy 适配器 | 须满足 FaultStudy 生命周期和模型合同；参数本身不构造故障或补齐研究命令 |
| `harmonic` | 选择谐波研究适配器 | 须满足 Harmonic/HarmonicT 的频率、设备和研究合同，不从基波模型猜测谐波配置 |
| `study-sequence` | 显式提升有序多阶段研究 | 至少两个阶段，且所有阶段及状态续接均可导入；不能给纯模型自动生成阶段 |
| `auto-add` | 选择 AutoAdd 适配器 | 须满足有界 AutoAdd 输入合同；不保证存在受管 DataFrame 投影 |
| `relcalc` | 选择可靠性计算适配器 | 须满足 Snapshot 初始化、计量区域及辐射状可靠性合同；不自动补齐可靠性参数 |
| `dynamic` | 选择 Dynamic 适配器 | 须有可导入的动态生命周期、固定正步长和连续时钟；不自动生成 timeline 或设备动态模型 |

列出取值表示转换器可以选择相应适配器，不表示任意纯模型都能凭这个参数开展相应研究。
其中 `snapshot` 有专门为无 Solve 完整模型追加一次求解请求的路径；其他研究仍须通过自己的
导入检查。CLI 的 `newton-raphson` 是 `--solver` 的取值，不是 `--study` 的取值。

### 1.2 源命令与显式参数的优先级

当前编译器先分类源命令流，只有全部分类诊断均为 `STUDY_REQUIRED` 时，才用显式研究类型
补充分类。已有研究不因传入另一个 `--study` 就改写，也不保证产生参数冲突错误。

| DSS 内容 | 转换参数 | 当前行为 |
|---|---|---|
| 完整声明模型，无 Solve | 省略 `--study` | 报 `STUDY_REQUIRED` |
| 完整声明模型，无 Solve | `--study snapshot` | 进入静态投影或调用方 Snapshot 执行计划 |
| 完整声明模型，无 Solve | `--study execution` | 普通执行计划仍要求 Solve，不会自动补一次求解 |
| 一个普通 Snapshot Solve | 省略 `--study` | 根据模型和命令选择静态或执行计划路径 |
| 一个普通 Snapshot Solve | `--study execution` | 提升为执行计划；不改变 Snapshot 研究方式 |
| 已有 Yearly Solve | `--study snapshot` | 保留源 Yearly 分类，不截取为 Snapshot |
| 无 Solve，但已 Set mode=yearly/harmonic | `--study snapshot` | 两条 Snapshot 导入路径均不能覆盖该模式，拒绝转换 |
| 至少两个符合续接合同的阶段 | `--study study-sequence` | 显式提升为有序研究；单阶段或不兼容组合拒绝 |

多个 Snapshot、QSTS 及混合命令流按第 2 节分类。未支持的原生模式、无法解析的依赖和不兼容
阶段不会因指定 `--study` 而被跳过。对已有研究，通常省略该参数即可；参数值与源命令不同
时，应检查实际生成的 `dss2rss.study` 或 manifest 的 `study.kind`，不能仅根据命令行推断结果。

### 1.3 调用方 Snapshot 的两条路径

1. 对显式 `--study snapshot` 且无 Solve 的源，先执行静态能力导入。
   成功则保留静态合同，投影为 20 张网络表和 `para`，调用 `ds_pf` 或固定算法门面。
2. 静态能力导入失败时，设置 `caller_snapshot=true`，进入
   `import_dss_snapshot_execution_plan`，由通用执行计划重新验证；静态失败不等于最终获准。
3. 执行计划要求展开后恰好一个 `New Circuit`、原始无 Solve；在内存事件流末尾追加裸
   `Solve`，来源标记为 `caller-snapshot-request.dss`。不改写 DSS 字节，不追加
   `Set mode=snapshot`，不强制关闭控制。
4. 最终必须恰好一个 epoch、模式为 Snapshot、`Number=1`。依赖、对象、参数、控制和
   状态转换仍按执行计划合同校验；不满足条件则失败。

该分流以静态导入是否成功为依据，不按案例名分流。含文件曲线、Monitor、EnergyMeter、
开关控制或其他超出静态合同的声明时，执行计划可保留相应表；仅声明但未被设备引用的
Spectrum 等内容不必然改变静态路由。已有 Solve 的 Snapshot 则由分类器决定路径，
其求解事件来自原文件，不能与调用方追加求解事件混为一谈。

一个 Snapshot 接受点内部仍可能经历多次潮流和控制迭代。普通负荷的 Daily/Yearly 曲线
在 Snapshot 不展开为时序倍率；电容 FOLLOW 等控制信号按支持合同读取当前时刻。
保留曲线、监测和计量定义不表示已执行年度研究、跨步能量积分或原作者的多 actor 编排。

调用方执行计划投影使用 `project_dss_snapshot_execution_plan`，profile 为
`dss_snapshot_execution`，复用 40 张位置输入及 `ds_execution_plan`。静态路径是 21 表合同。
40 表表示投影器和受管门面的输入 ABI，不表示原始 bundle 必须直接保存 40 个 Parquet 文件。
`main.rss` 可从包内 DSS 投影，宿主导入后用路径无关表运行 `managed.rss`；求解与数值验收仍是
独立步骤。最近发布的 Newton/exact/tol=`1e-10` 是具体案例的冻结设置，不是 Snapshot 的统一默认值。

### 1.4 常用命令组合

无 Solve 的完整模型先求解检查，不写转换产物：

```bash
tensoreval --dss-to-rss --study snapshot --solver newton-raphson \
  --check --source-root path/to/models path/to/models/Master.dss
```

生成并运行便携 Snapshot：

```bash
tensoreval --dss-to-rss --study snapshot --solver newton-raphson \
  --mode bundle --source-root path/to/models \
  --output /tmp/case.rssbundle path/to/models/Master.dss
tensoreval --result-dir /tmp/case-results --output-format parquet /tmp/case.rssbundle
```

已有普通 Snapshot Solve，需要执行计划合同：

```bash
tensoreval --dss-to-rss --study execution --mode bundle \
  --output /tmp/snapshot-plan.rssbundle path/to/Snapshot.dss
```

已有 Yearly、FaultStudy、Harmonic 或 Dynamic 研究命令时，优先省略 `--study`：

```bash
tensoreval --dss-to-rss --check path/to/Run.dss
tensoreval --dss-to-rss --mode bundle --output /tmp/run.rssbundle path/to/Run.dss
```

符合有序续接合同的多阶段入口可显式提升：

```bash
tensoreval --dss-to-rss --study study-sequence --check path/to/MultiStudy.dss
```

以上路径为布局示例。依赖越出入口父目录时须设置包含真实依赖的 `--source-root`；
目录不能代替缺失资产。linked 转换默认只生成脚本；`--check` 执行求解但不写产物，
bundle 构建先自执行再发布。输出和错误处理见 [CLI 参考](tensoreval_cli_reference.md)。

### 1.5 便携 bundle

需要把 DSS 文件树、数据资产和外部输入一起交付时，生成便携 bundle：

```bash
tensoreval --dss-to-rss --mode bundle \
  --output path/to/case.rssbundle path/to/run.dss

tensoreval path/to/case.rssbundle
```

默认 `--mode linked` 仍生成单个 `.rss`。`--mode bundle` 生成一个目录，包含
`manifest.json`、`main.rss`、`managed.rss`、`dss/` 以及可选的 `inputs/`。DSS 源文件和文件型数据资产都按
原始 source-root 相对路径复制到 `dss/`；manifest 使用 `dss-source` 和 `data-asset` 角色区分二者。
这种布局让 Redirect 引入的 DSS 仍能在 acquisition root 内读取 CSV。转换器在临时目录中完成
路径重写、清单校验和一次自执行后再原子发布；不会先从源树重复求解一遍。当前运行器仅接受
schema v2（单研究）和 v3（`study_sequence`）；schema v1 会被拒绝，必须重新生成，才能获得
`managed.rss` 和 `projection` 合同。schema v2 不把旧版顶层 `assets/` 布局视为受管运行输入。
`--source-root` 可显式指定依赖树边界；`--force` 只在新 bundle 完整验证后替换旧目录。
本页后续章节定义清单字段、路径约束和验证顺序。

schema v2 中，`main.rss` 是原始 DSS 生命周期的便携复放入口；`managed.rss` 是 V4 受管入口。
后者只调用 `projection.target_function`，参数只能是宿主注入的 DataFrame 别名，禁止包含
`.dss` 路径、URL、`source_root` 或 `import_dss(...)`。`manifest.projection.profile` 指向
[`catalog/case_projections.json`](catalog/case_projections.json)，其中机器可读地声明每个输入的
`model|data|struct` 角色、schema、位置、结果映射和稳定诊断，并通过有序
`projectorOutputs` 覆盖 projector 返回的全部 DataFrame。`facade_input` 按 `targetInput` 注入；
`diagnostic` 作为普通诊断资源保存，不传给研究门面。DSS 文件只用于首次投影和审计；
模型、普通 Data/Struct 资源建立后，受管执行不再读取 `dss/`。

主要路径生命周期的映射为：

| DSS 来源函数 | profile | DataFrame 门面 |
|---|---|---|
| `ds_dss_execution_plan` | `dss_execution` | `ds_execution_plan` |
| 调用方显式 Snapshot 的 `ds_dss_execution_plan` | `dss_snapshot_execution` | `ds_execution_plan` |
| 调用方显式 Execution 的 `ds_dss_execution_plan` | `dss_requested_execution` | `ds_execution_plan` |
| `ds_dss_fault_study` | `dss_fault_study_v1` | `ds_fault_study` |
| `ds_dss_harmonic_plan` | `dss_harmonic_plan_v1` | `ds_harmonic_execution_plan` |
| `ds_dss_dynamic_plan` | `dss_dynamic_plan_v1` | `ds_network_dynamics` |
| 含有界 GFM Snapshot 交接的 `ds_dss_dynamic_plan` | `dss_dynamic_plan_v14` | `ds_network_dynamics` |
| `ds_dss_study_sequence` | `dss_study_sequence_v1` | `ds_study_sequence` |

V14 使用 35 张位置输入及 18 类结果；普通 V13 原生入口可返回 16 类结果，但旧受管
`dss_dynamic_plan_v1` 仍可只选择基础 15 类。不能用某一入口的版本推断另一入口的结果全集。
发布带 `island_status` 的 GFM execution bundle 或 V14 bundle 时，还要求
`--locked-source-revision REVISION`；此参数仅适用于 bundle 转换。当前 V14 锁定版本为
`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，并在 manifest 中记录 `gfm_provenance`。

不具备无损 DataFrame 投影的生命周期由生成器发布 `disabled` profile 和
`TENSOREVAL.RSS.BUNDLE.PROJECTION_UNAVAILABLE`，不会伪造近似结果。

## 2. 转换路径

转换器根据 DSS 命令流选择一种执行路径：

| DSS 输入 | 生成的 RSS | 条件 |
|---|---|---|
| Daily/Yearly/Duty/PeakDay/LD1/LD2 单个或多个 `Solve` | `ds_dss_execution_plan` | 整个命令流满足 PSA ExecutionStudy 合同；`para.solver` 冻结求解器；LD1/LD2 必须显式设置 `LDCurve` |
| 一个普通 Snapshot `Solve`，且没有执行敏感对象或 Open/Close | 静态导入或 `project_dss_static_model` 后调用 `ds_pf` 或固定算法版本 | 由分类器选择静态路径，须满足该路径的导入和转换合同 |
| Snapshot 含控制、保护、曲线、Monitor、计量或 Open/Close；或含多个 Snapshot `Solve` | `ds_dss_execution_plan` | 保留控制和有序命令语义；也可用 `--study execution` 显式提升单 Snapshot |
| 无 Solve 的完整模型 + `--study snapshot`，且可静态表示 | 静态导入/`project_dss_static_model` 后调用 `ds_pf` 或固定算法版本 | 保留已有 StaticPowerFlow 合同和冻结参数 |
| 无 Solve 的完整模型 + `--study snapshot`，需要控制、开断或量测执行语义 | `project_dss_snapshot_execution_plan` 后调用 `ds_execution_plan` | 静态导入失败后由严格 Snapshot 执行计划独立验证；受管 profile 为 `dss_snapshot_execution`，复用 40 表 |
| 无 Solve 的完整模型 + `--study execution` | `project_dss_requested_execution_plan` 后调用 `ds_execution_plan` | 追加一次裸 Solve，保留原有 Duty/Daily/Yearly 等调度；受管 profile 为 `dss_requested_execution`，复用 40 表 |
| `Mode=Harmonic/HarmonicT` | `ds_dss_harmonic_plan` | 满足 PSA 原生谐波执行合同 |
| `Mode=AutoAdd` | `ds_dss_auto_add` | 满足 PSA 有界单次 AutoAdd 合同 |
| Snapshot 后执行 `RelCalc` | `ds_dss_relcalc` | 满足 PSA 辐射状分区可靠性合同 |
| 可选 Snapshot 初始化后执行 `Dynamic/Dynamics` | `ds_dss_dynamic_plan` | 固定正步长、连续时钟，且满足 V12/V13 或有界 V14 导入合同 |
| 支持续接的混合研究命令流 | `ds_dss_study_sequence` | PSA 研究序列导入器认可全部阶段、顺序与状态续接 |

三个执行投影器共用 40 表位置，但 profile 身份和研究来源必须对应上表。
`--study snapshot` 要求最终仍是单步 Snapshot，`--study execution` 保留原声明的调度，
两者均不覆盖源中的 Mode 或 Number；Snapshot 的 `Number != 1` 不能解释为多步时序。
执行结果默认只交付常规电气表末态；需要全部时步时，在传给执行门面的参数表上加入
`result_steps="all"`，详见[执行计划结果选择](dsa_function_reference.md#dss-execution-plan)。
它改变结果保留范围，不改变实际执行调度；bundle 默认交付的结果仍以 manifest 为准。

普通执行路径可保留 IndMach012 的 terminal 1、mode 3 状态监测，复用现有电机模型和
`monitor` 长表，不降低为普通负荷，也不增加设备模型。调用方 Snapshot 模型的监测值可以
使用原生显式 `SampleAll` 做补充验收；自动采样及时间戳是否等价须按研究模式单独判断。

LoadShape 新增位置语法支持数值变量和字面文件路径；文件来源、依赖闭包与便携搬移共用属性游标。
位置文件参数的路径变量尚缺原 token 与赋值路径的联合来源，返回
`PSA.DSS.LOADSHAPE.VARIABLE_FILE_SOURCE_UNSUPPORTED`；既有命名式单配置的文件变量绑定保持原合同，
不能据此推断跨目录扁平化或任意变量路径搬移已获支持。

转换器先解析完整命令流再分类。专用生命周期优先于其准备阶段的 Snapshot；Snapshot 初始化
后继续 Daily/Yearly/Duty 等 QSTS 由同一个 execution plan 表达。混合研究会尝试 PSA 有序
研究导入；符合续接合同的组合进入 `study_sequence`，其余才返回
`TENSOREVAL.DSS.TRANSLATE.MIXED_STUDY_UNSUPPORTED`。它不表示任意研究类型都可混合。
只有模型定义、没有研究命令的入口不会由转换器猜测研究类型，必须使用合适的 `--study`。

显式请求 Snapshot 不会改写官方 DSS。已有研究命令先按源分类；无 Solve 模型的调用方
Snapshot 不覆盖已有非 Snapshot 模式，具体优先级与拒绝条件见[研究类型选择](#study-selection)。
完整模型必须有唯一 Circuit 和可解析的依赖；没有 Circuit 的会话片段不能靠增加 --study 参数变为
独立案例。两种来源都可在验收通过后发布，因此发布数量的增加不一定全部来自原 `unsupported` 清单；
`converted`、`unsupported` 与 `not_standalone_entry` 的统计口径及本轮 12=1+11 来源见
[发布清单](../rssbundle/docs/README.md#结果)。

布局资产 `BusCoords`、`LatLongCoords`、`GIScoords` 按依赖账本冻结，不参与电气求解；
有效且无需移植改写的相对反斜杠路径保持原字节。缺失数据、变量模板、执行编排、原生不收敛和
设备模型缺口必须分别记录，不能只因第一次诊断被修正就宣称整个入口已可发布。

为保持已有生成脚本合同，普通 Snapshot 和 ExecutionPlan 的 linked RSS 把所选 `bus_phase`
结果绑定为终端变量 `voltage`；直接 DSS 使用计算路径返回的结果名。要求权威岛状态或失败感知
结果的执行计划另有 `bus_phase`、`island_status`、`solve_attempt` 等合同，不能假设所有案例
都只返回电压。研究序列也可能有阶段前缀或兼容聚合绑定；运行 bundle 应以 `study.results`
为准。结果选择和文件命名见[CLI 输出协议](tensoreval_cli_reference.md#3-输出协议)。

Dynamic 转换把 `h/step/stepsize`、`number`、`hour`、`sec/seconds` 降为严格等间隔 timeline，
基础路径输出 V12 的 15 张长表；V13 增加 `monitor`，有界 V14 再增加 `gfm_state` 和
`island_status`。多个 Dynamic `Solve` 可累计，但步长不能改变、时钟不能回拨；
实际时点按原生秒字段逐拍累加并按小时进位，保持多次 Solve 之间的浮点时钟历史；
有界 VCCS 使用显式 RMS 参数、一相本相或三相正序方向及真实六状态，已接入原始 HWPLL/HWPLL3 和 DG_Prot_Fdr；
VCCS三相整端单次Voltage Relay可执行实际断开；波形模型只接纳已验证的单设备、单相、强外部参考。
Generator有界Time域DynamicEq/DynOut保留原始方程和唯一显式绑定，两个输出按速度偏差／转角顺序解释，
mode 3保留接受态变量／导数；PVSystem/Storage自定义方程仍拒绝。
运行期有界New Fault及该身份的enabled编辑／Enable/Disable、只指定一个目标的Line/Switch Open/Close，
下放为下一实际动态样本的事件。故障启停只引用此前运行期创建的身份；Open/Close不接受额外端子／导体，
Line表示第一端全部导体，Switch表示整开关拓扑动作。其他未映射修改／启停、未验证保护/失电/孤岛、
用户DLL和EMT仍fail closed。该适配器表示 PSA 已覆盖的 RMS/phasor 子集，
不表示兼容 OpenDSS 全部暂态扩展。新生成的受管入口与原生入口保留相同版本的完整结果集，
在参数表冻结结果选择；不能省略 Monitor 或按默认选择只交付一表。
`Tolerance` 同时约束基础潮流与动态网络耦合，省略时采用 OpenDSS 缺省值 `1e-4`。
动态bundle可绑定单行`para.tol`及正整数`max_iter`／`max_network_iterations`；
`project_dss_dynamic_plan(path, para)`同步生成精度与动态预算的`spec`，专用预算优先于`max_iter`，只能提高默认40轮。
单参数投影器和既有30表ABI保持兼容；源中的显式`Tolerance`仍优先，源码预算仍可继续提高。
配置与边界见[动态CLI输入要求](tensoreval_cli_reference.md#6-dss-dynamicdynamics-输入要求)。
无 Snapshot 的 VCCS 从 CalcV SERIESONLY 解冻结初值和首预测阶段电压；动态 Exact 模型不改变，
不会补一次 Snapshot。DG 的完整数值、四模式离线和验收策略见[发布记录](../rssbundle/docs/history/publication-2026-12.md#vccs-protection-publication)。
`MaxIterations` 约束基础潮流迭代；对算法不同的 PSA 动态网络耦合迭代，它只能提高、不能降低
默认的 40 次预算。`MaxControlIter` 约束基础潮流控制迭代。
`ControlMode=Time` 和零时钟 `Time=(0,0)` 可直接导入；其他控制模式或非零时钟重置会明确失败。
若 Dynamic 前有 Snapshot `Solve`，`ds_dss_dynamic_plan` 先按 DSS `Vsource` 的实际 `pu`/电压
幅值和 STATIC 控制队列收敛 RegControl/CapControl，再以该终态初始化 t=0 动态设备；进入
Dynamic 后普通控制按 `ControlMode=Time` 的延时队列继续运行。结果中的 STATIC 控制行是初始化
审计，后续 TIME 行是动态时钟上的控制状态，调用方不应把初始 tap 重置为 1.0。
Monitor 当前只接受不改变计算的有界观察器：mode 0 的 Line/Transformer 投影到
`bus_voltage`/`branch_current`，mode 3 的 IndMach012 投影到 `motor_state`，mode 5 的 Vsource
投影到 V12 时间轴和 `solver_trace` 可表示的求解状态子集，mode 32 的 Line/Fault 投影到电气量、
故障、保护和事件表。V13 还保留 terminal=1 的 PVSystem/Storage/VCCS mode 0/1/3 及 Fault mode 0 定义，并产生
`monitor` 长表。转换不会另行生成 OpenDSS 原生 Monitor 缓冲区；相应投影以
`PSA.DSS.DYNAMIC.MONITOR_PROJECTED` 警告说明，采样、保存缓冲区或运行期修改仍有拒绝边界。
IndMach012 的 Daily/Yearly/Duty LoadShape 会完整解析、校验引用并保留在 motor 输入中，但当前
原生动态运行时不采样；Load/Generator/PVSystem/Storage 的 Dynamic 曲线消费者仍失败关闭。
完整三相、整端动作的 Distance/TD21 Relay 已由 `Examples/DistanceRelays` 的 4 个官方入口覆盖；
逐导体、不完整三相端口和其他未映射 Monitor 模式仍 fail closed。

静态 Snapshot 投影用于显式静态模型，以及分类器认可的单 Snapshot 兼容路径；含控制、保护
或多个求解屏障的命令流使用 execution plan。投影只在验证可等价表示之后移除语句：

- `Set VoltageBases=...`：PSA 从已导入网络得到电压基准；
- `CalcV` / `CalcVoltageBases`：对应工作已包含在网络构造和潮流入口中；
- 一个符合静态投影合同的 Snapshot `Solve`；该投影要求 `ControlMode=Static`，不能把
  `ControlMode=Off` 视为通用可接受输入；需要执行计划语义时显式选 `--study execution`；
- `BusCoords` / `LatLongCoords`：只影响 OpenDSS 图形布局，不影响生成脚本返回的 `bus_phase`
  电气结果；文件参数可使用引号、括号及行尾注释，转换器按 DSS 词法取得规范化路径；
- `Plot`、`Show` 和 `Dump`：只读取模型或已求解状态生成图形/报告，不改变电气状态；转换诊断和
  执行计划诊断会以 Warning 保留省略原因及源位置。

`Set DefaultBaseFrequency`、对象声明、`Edit`、`More`、属性引用、变量以及本地 include
继续留在模型中。多个 Snapshot `Solve`、求解后的模型修改和其他未列出的运行时命令不会被忽略。

生成的 RSS 保留 `.dss` 文件作为权威输入，路径写成规范化绝对路径。ExecutionPlan 指向
原执行入口；Snapshot 指向经过验证、可由现有 `import_dss` 读取的静态模型入口。移动或
删除相关 DSS 文件树后，生成脚本不能运行。它不是把所有 DataFrame 内联进单个文本文件。

ExecutionPlan 会按源码顺序保留 `Set` 和最终 `Solve` 上的执行设置。
`MaxIter/MaxIterations`、`MaxControlIter/MaxControlI` 和 `Tolerance` 会覆盖对应 epoch 的 PSA
潮流参数；矩阵路由的 `Algorithm` 选择 Normal 或完整 Newton，显式 `para.algorithm` 优先，
否则继承逐 epoch 源设置、缺省 Normal。execution/mixed sequence 的
`para.solver=normal|radial|newton` 中，前两者固定算法并拒绝冲突，旧 `newton` 保留矩阵路由；
无 `solver` 且 `algorithm=radial` 时走辐射状。`EarthModel` 由 PSA 统一校验，完整规则见
[执行计划参考](dsa_function_reference.md#dss-execution-plan)。
`MinIterations` 当前没有 PSA 等价参数，因此仍返回明确的不支持诊断，不会被静默忽略。

整个执行计划都由单步 Snapshot 构成时，PSA 还会在可证明的窄边界省略
`BatchEdit Load..* Daily=default`，以及只监测仍处于 GFL/PQ 状态 DER 的
`InvControl mode=GFM`。两者分别返回
`PSA.DSS.EXECUTION.SNAPSHOT_BATCH_EDIT_IGNORED` 和
`PSA.DSS.EXECUTION.INERT_GFM_MONITOR_IGNORED` Warning。非 Snapshot、多步求解、额外
InvControl 属性、控制器后续修改或任一成员切换为 `ControlMode=GFM` 都不适用该规则。

`BatchEdit LoadShape..* UseActual=no` 只有在整个入口是单步 Snapshot、命令位于首次 `Solve`
之前、其后所有 Load 都以 `New` 声明，且每个 Load 都显式给出 `kW` 及 `PF` 或 `kvar` 时，
才能降为 `PSA.DSS.EXECUTION.SNAPSHOT_LOADSHAPE_USEACTUAL_BATCH_EDIT_LOWERED` Warning。
这样可以证明负荷基值不依赖 LoadShape 的 `UseActual` 推导；缺少任一基值或出现后续修改都会失败。

旧脚本中的 Windows 绝对 `Redirect`/`Compile` 需要显式 `--source-root`。转换器在该根内按
不区分大小写的最长路径后缀寻找唯一依赖，至少要求父目录和文件名同时匹配；未找到或存在多个
同样具体的候选时返回明确诊断。bundle 会复制选中的依赖并把绝对路径改写为内部相对路径。

`LoadShape Action=Normalize` 在导入期把 P、Q 序列分别除以各自最大绝对值。该 Action 必须是
该 LoadShape 的最后一次修改；其他 Action 或 Normalize 后继续修改曲线会返回明确诊断。

每个 linked RSS 的头部记录 `mode=linked`、分类、规范化源入口、依赖树 SHA-256 和 PSA
合同版本。依赖树来自 PSA 导入器实际读取的 `Redirect`/`Compile` 和数据资产清单；哈希按
规范化相对路径排序并覆盖原始文件字节。头部哈希用于溯源，linked 运行时仍重新读取原文件；
bundle 则复制这些文件，并在解析或执行 RSS 前强制验证清单、路径、文件哈希和输入 schema。

纯模型使用 `--study snapshot` 时保留原始 `Source` 和依赖目录，不为删除
`Set VoltageBases`/`CalcVoltageBases` 重建扁平内存源。带原生 `Solve` 的入口则由 linked RSS
由分类器决定使用静态兼容入口还是 execution plan，不能仅根据是否出现 `Solve` 判断。

## 3. 失败诊断

普通 Snapshot/QSTS 执行计划允许 `New→Open/Close→New` 的初始化交错，前提是动作目标已经声明，
后续声明不改写该目标。`Solve` 才形成运行屏障；同目标的布局、Like等非 enabled 后写仍以
`PSA.DSS.EXECUTION.STATE_REPLAY_ORDER_UNREPRESENTABLE` 拒绝。执行计划按源位置处理
Enable/Disable及enabled覆盖，单 execution profile 和 Dynamic adapter 的既有拒绝边界不变。
这些规则不是忽略命令的开关，也不能用删除故障／控制语句替代严格转换。

失败输出包含全部可获得的稳定诊断码、源文件/行号或对象名以及原因。例如原始 IEEE13
案例的 `RegControl` 调压语义若不能由当前 PSA Snapshot 路径执行，转换器会报告：

```text
DSS import produced findings that can change OpenDSS results
- [READ.DSS.VALUE_UNSUPPORTED] IEEE13Nodeckt.dss:29 (regcontrol.Reg1): regcontrol Reg1: ...
- [READ.DSS.VALUE_UNSUPPORTED] IEEE13Nodeckt.dss:33 (regcontrol.Reg2): regcontrol Reg2: ...
- [READ.DSS.VALUE_UNSUPPORTED] IEEE13Nodeckt.dss:37 (regcontrol.Reg3): regcontrol Reg3: ...
```

转换器以 PSA 在所选 import profile 下给出的机器可读 `severity` 为唯一边界：Warning 保留并
输出，Error 阻断转换。转换器不再根据诊断码或英文消息维护第二套白名单；若某项 Warning
实际会改变所选研究结果，应在 PSA 修正严重性合同。

常见失败码：

| 诊断码 | 含义 |
|---|---|
| `TENSOREVAL.DSS.TRANSLATE.COMMAND_UNSUPPORTED` | 命令没有 RSS/PSA Snapshot 等价语义 |
| `TENSOREVAL.DSS.TRANSLATE.SET_UNSUPPORTED` | `Set` 选项尚未映射 |
| `TENSOREVAL.DSS.TRANSLATE.SOLVE_ARGUMENT_UNSUPPORTED` | Snapshot `Solve` 带有未映射参数 |
| `TENSOREVAL.DSS.TRANSLATE.POST_SOLVE_MUTATION` | `Solve` 后仍修改模型，且不能进入 execution plan |
| `TENSOREVAL.DSS.TRANSLATE.MULTIPLE_SNAPSHOT_SOLVES` | 静态投影不能忽略多个求解屏障；符合合同的多 Snapshot 应走 execution plan |
| `TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED` | 导入成功，但所选 PSA 求解器未能完成计算 |
| `TENSOREVAL.DSS.TRANSLATE.STATIC_ENTRY_UNAVAILABLE` | 可直接计算，但没有可供生成 RSS 使用的单一静态模型入口 |
| `TENSOREVAL.DSS.CLASSIFY.STUDY_REQUIRED` | 入口只定义模型，没有可分类的研究命令 |
| `TENSOREVAL.DSS.CLASSIFY.NATIVE_LIFECYCLE_UNSUPPORTED` | 请求 M1/M2/M3/MonteFault 等尚无原生 adapter 的生命周期 |
| `PSA.DSS.DYNAMIC.COMMAND_UNSUPPORTED` / `PSA.DSS.DYNAMIC.SET_UNSUPPORTED` / `PSA.DSS.DYNAMIC.SET_GROUP_UNREPRESENTABLE` | Dynamic 命令或设置不能无损降低到 V12 执行合同；声明设置与运行设置需分开书写 |
| `PSA.DSS.DYNAMIC.STEP_CHANGE_UNSUPPORTED` / `PSA.DSS.DYNAMIC.CLOCK_RESET_UNSUPPORTED` | Dynamic 生命周期改变步长或重置时钟 |
| `TENSOREVAL.DSS.TRANSLATE.MIXED_STUDY_UNSUPPORTED` | 一个命令流混合了没有 continuation 合同的研究类型 |
| `TENSOREVAL.DSS.TRANSLATE.GENERATED_RSS_FAILED` | 生成文本已形成，但通过同一 RSDss/PSA 门面自校验失败 |
| `TENSOREVAL.RSS.BUNDLE.PATH_INVALID` / `TENSOREVAL.RSS.BUNDLE.PATH_ESCAPE` | 清单路径不规范，或解析后越过 bundle 根目录 |
| `TENSOREVAL.RSS.BUNDLE.HASH_MISMATCH` | bundle 内文件内容与清单中的 SHA-256 不一致 |
| `TENSOREVAL.RSS.BUNDLE.INPUT_SCHEMA_MISMATCH` | 外部输入文件的列名或数据类型与清单不一致 |
| `TENSOREVAL.RSS.BUNDLE.RESULT_MISMATCH` | 执行结果的名称或顺序与清单声明不一致 |

另外还会原样返回 PSA 的 `PSA.DSS.*`、`READ.DSS.*` 和 `READINESS.*` 诊断。调用方应以
退出码和诊断码判断结果，不能只搜索提示文本。

## 4. OpenDSS 官方发行文件扫描

仓库使用 OpenDSS 官方 SVN 公开发行内容的 `electricdss-tst` 镜像，对固定提交
`3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Version8/Distrib` 做了完整扫描。
扫描覆盖 848 个 `.dss` 文件：`Examples` 642 个、`IEEETestCases` 116 个、
`EPRITestCircuits` 90 个。每个文件都实际执行严格 `--check`；依赖越过当前案例目录时，
以整个 `Version8/Distrib` 作为 `--source-root` 重试。

基线重扫结果是：10 个官方原始入口通过严格检查、生成 bundle 并完成构建期自执行；589 个文件
是没有独立研究命令的模型或公共依赖片段；另有 249 个独立入口因当时未映射的生命周期、对象
属性、路径、执行顺序或求解问题失败，没有文件超时。后续只在这 249 个独立入口中做定向改造，
后续发布数量和剩余诊断随案例持续更新，以[实时发布清单](../rssbundle/docs/README.md)及
[`conversion_report.csv`](../rssbundle/conversion_report.csv)为准；不要把历史批次数量当成
当前支持数量。后续新增入口包括 Snapshot/QSTS、
FaultStudy、HarmonicT、固定步长 Dynamic，以及 `Examples/FreqScan/Run_Scan.dss` 的 188 点
非整数频率扫描；不包含对官方文件的删改或静态化包装。Dynamic 入口
`Examples/InductionMachine/Run.dss` 已完成 Snapshot 初始化、5,000 步连续执行、共享目标保护动作、
调压器终态和便携 bundle 自执行门禁；完整证据见实时清单。

本轮新增 CIM IEEE13 两阶段及北美低压网 Master／SecPar，bundle均显式冻结
`solver=newton, algorithm=newton, line_model=exact`，完成独立原生数值与原位／改名搬移验证。
只写旧路由 `solver=newton` 不保证实际算法为完整Newton。边界和证据见
[CIM记录](../rssbundle/docs/evidence/feeders.md#cim-ieee13)与
[低压网记录](../rssbundle/docs/evidence/feeders.md#lv-north-american)。

同日新增无 Solve 的官方 `SnapShot_wattvar.dss`，由显式 `--study snapshot` 选择研究，
使用 `ds_newton_raphson_pf` 和 `exact`，不把模型改写为预置研究。
唯一三相 PV 的 VARMAX 控制通过十三个原生工作点及原位／搬移门禁；单成员 VARAVAL 与
新 QSTS 仍拒绝，见[单 PV Watt-Var 证据](../rssbundle/docs/evidence/pv-controls.md#wattvar-singleton)。

原始无Solve且含SwtControl的Civanlar模型在显式 `--study snapshot` 下使用调用方执行计划投影，
保留原始控制队列，追加裸Solve而不切换Mode；复用 `ds_execution_plan`。
新profile为 `dss_snapshot_execution`，冻结Newton与exact，见
[Civanlar证据](../rssbundle/docs/evidence/feeders.md#civanlar-snapshot)。

纯模型 `IEEE123Master.dss` 另用 `--study snapshot` 完成定向检查和 bundle 自执行，但因原文件
没有研究命令，不计入无 `--study` 扫描的 10 个可运行入口。实时清单、全部剩余诊断和 IEEE8500
EnergyMeter 自动分区边界见[官方发行文件转换清单](../rssbundle/docs/README.md)。

[官方发行文件转换清单](../rssbundle/docs/README.md)汇总各诊断码；
[`conversion_report.csv`](../rssbundle/conversion_report.csv)逐一列出 848 个文件、状态、
全部诊断码和带源位置的首要原因。以后升级转换能力时，应使用同一固定输入重新扫描；只有
检查、生成和 bundle 自执行都成功的案例才能改为 `converted`。

## 5. 数值一致性

普通 linked 转换成功只表示生成脚本所需的解析、分类和导入检查通过，不证明数值求解成功。
`--check`、直接运行及 bundle 自执行才验证求解；通过 PSA 仍不等于通过 OpenDSS 独立数值
对标。当前生成的 Harmonic/HarmonicT、AutoAdd 和 RelCalc 结果数量分别为 `7/4/4`，其中
谐波包括 `monitor_save`；零行结果仍保留固定 schema。仓库的数值测试还会：

1. 用 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 直接运行
   `models/ieee13_static/IEEE13Nodeckt_run.dss`，锁定 41 个节点的复电压；
2. 从同一个入口文件生成 IEEE13 Snapshot RSS；
3. 重新解析并执行生成文本；
4. 按 `bus + phase` 与锁定结果连接，检查全部节点覆盖和 `1e-3` 最大相对误差。

需要完整导出命名结果表时，使用 `--result-dir`。缺省每个结果写入 `DIR/结果名.csv`，普通
电压 bundle 的 `voltage` 因而写入 `DIR/voltage.csv`；含 List 等嵌套列的结果必须改用 Parquet：

```bash
tensoreval --result-dir /tmp/case-psa path/to/case.rssbundle
tensoreval --result-dir /tmp/case-parquet --output-format parquet path/to/case.rssbundle
```

官方发行扫描的基线 10 个成功 bundle 已完成最终母线复电压对照，并全部通过已有 PSA 案例门限。
EPRI J1 无/有 PV 案例的最大复电压相对误差分别为 0.007131% 和 0.006013%；SG2012 的两个
三相 RegControl 最终 tap 均与 OpenDSS 一致，129 个节点最大相对误差为 0.03344%。完整节点
集合、比较口径和误差见[官方发行文件转换清单](../rssbundle/docs/README.md)及
[`numerical_comparison.csv`](../rssbundle/numerical_comparison.csv)。

FreqScan bundle 另以 Monitor 结果对照：188 个频点、3 相、564 行均有唯一稳定键；电压幅值最大
缩放误差 `9.3144e-6`，电压相角最大误差 `0.000555966°`，不小于 1 A 的电流相角最大误差
`0.000199377°`。复制整个 bundle 后仍可用 `tensoreval --result-dir DIR INPUT.rssbundle` 运行，
证明脚本不依赖生成机绝对路径。

`tensoreval` 的直接 `.dss` 入口还原地使用 PSA 仓库中的三个输入及其 OpenDSS 基准：

| PSA DSS 输入 | 覆盖语义 | 比较结果 |
|---|---|---|
| `generator_voltage_models_reference.dss` | 单相 Generator Model 1 | Generator 母线复电压 |
| `generator_model7_balanced_reference.dss` | 三相不平衡负荷、Generator Model 7 | Generator 母线三相复电压 |
| `pvsystem_balanced_extended_reference.dss` | 三相不平衡负荷、PVSystem | PV 母线三相复电压 |

这些测试调用 `tensoreval` 实际使用的 `run_dss` 路径，按 `bus + phase` 比较 `v_re/v_im`，
最大相对误差门限为 `5e-6`。输入和 CSV 都从 `psa/tests/bmopf` 原地读取，不维护第二份基准。
可直接用公开入口复核运行结果：

```bash
tensoreval path/to/reference-case.dss
```

对应的独立基准保存在
`models/ieee13_static/IEEE13Nodeckt_run_opendss_voltage.csv`。OpenDSS 与原有 PSA 基准之间
另行核对得到的最大复电压相对差为 `1.86e-4`，低于上述验收门限。

该保证只覆盖被测试的分析、对象组合和结果表。业务模型仍应按
[验证与故障排查](validation_and_troubleshooting.md)保留独立 OpenDSS oracle。转换器发现
不支持项时应扩展 PSA 语义和对照测试，不能通过删除诊断或放宽白名单绕过。

## 2026-12-09 ExpControl完整五段

原始 `Examples/ExpControl/Master.dss` 已发布，复用 `dss_execution`／40表 `ds_execution_plan`，冻结Newton／exact。
五段各86400步，完整432000时点V/I/PQ、25最终节点及五段源／损耗通过固定1e-3原生门禁。
新增单相动态限单PV相对中性点、Daily／Static、固定续算步长、PreferQ=false和LimitCurrent=false；零Qmax及其他调度组合继续拒绝。
Clear重建声明和控制状态，普通Solve续算；原位和独立改名搬移的Parquet逐字节一致。
该批发布时为208个bundle、全部可投影、0禁用；当前数量见第4节和
[发布清单](../rssbundle/docs/README.md)。详见[发布证据](../rssbundle/docs/evidence/pv-controls.md#expcontrol)。
