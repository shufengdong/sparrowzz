# 配电网与 AOE 自定义策略仿真环境 TensorEval

[资源首页](../README.md) · [技术文档与案例导航](../docs/README.md) · [主配微一体化仿真产品](../products/simulation-validation.md) · [RSPower 输电网分析](../rspower/README.md)

`tensoreval` 将配电网物理仿真、AOE 自定义控制策略和优化求解放在统一的 Rust 运行环境中，
支持策略开发、闭环验证与可复现实验。

本目录提供配电网模型、RustScriptSimulation（RSS）脚本、AOE 自定义策略案例和便携仿真 bundle。
当前仅 `rssbundle/` 要求固定 OpenDSS 数值对标；其他案例按声明检查运行与有效输出，HIL
区分预期失败并核对动作与通信证据，HELICS 继续验收协议。候选 tensoreval 不绑定版本或 SHA，
详见[案例验收规则](docs/example_acceptance.md)。
RSS 脚本统一使用 `.rss` 扩展名；各案例的运行入口与验证范围由对应说明和发布记录给出。
本文中以 `sparrowzz/dss/` 开头的命令在 eig-rs 工作区根目录运行。
普通 RSS 中的相对资源路径按进程工作目录解析；便携 bundle、HIL 场景和控制器配置各有自己的
路径基准，进入案例目录运行前先核对对应 README，见[目录与路径](#目录与路径)。

从现有 OpenDSS 模型和 Python 仿真脚本迁移时，请参阅
[从 OpenDSS Python 脚本迁移到 RSS](docs/opendss_to_rss.md)。
三种仿真需求分别从 [tensoreval](docs/tensoreval.md)、[tensoreval-hil](docs/tensoreval-hil.md)、
[tensoreval-helics](docs/tensoreval-helics.md)主指南进入，工具选择与共享参考见[文档总索引](docs/README.md)。
完整命令行模式和暂态入口见 [tensoreval 命令行与暂态仿真参考](docs/tensoreval_cli_reference.md)；
语法、函数、schema、兼容范围和智能体编写指南见 [`docs/README.md`](docs/README.md)。
HELICS 分布式仿真案例与 API 文档见 [`helics/README.md`](helics/README.md) 和
[HELICS 主指南](docs/tensoreval-helics.md#docs-overview)。

AOE 自定义策略的控制模型目录采用 `aoes/`，策略包清单字段采用 `control_models`；
模型格式及配置要求见 [AOE 自定义策略](docs/aoe_custom_strategy.md)。
基础 RSS、策略等入口、离线工具、未支持项及证据等级见[示例入口目录](docs/example_entrypoints.md)，可运行
`python3 sparrowzz/dss/tools/audit_example_entrypoints.py --check` 检查非 bundle 入口。
官方源树 bundle 的当前数量、运行合同与独立验收证据见[发布清单](rssbundle/docs/README.md)。
生成物分类及重新生成入口见[案例生成物与 Git 提交约定](docs/documentation_maintenance.md#案例资源与生成物)。
历史数值证据保留原身份；CLI 运行成功与独立数值对标分别说明。
`basic/` 集中保存基础 RSS、配套 TXT 和 DSS 电气网络模型，AOE 控制模型放在策略包的 `aoes/` 中。

## 目录与路径

| 目录 | 内容与阅读入口 |
|---|---|
| `basic/` | 静态潮流、短路、谐波、QSTS 等 RSS、共用 TXT 和 DSS 模型；从工作区根目录运行 |
| `bmopf/` | BMOPF JSON 电气模型，由 `basic/bmopf_*_power_flow.rss` 调用 |
| [`rssbundle/`](rssbundle/docs/README.md) | 已发布的便携研究、固定输入及数值验收记录 |
| [`strategies/`](strategies/README.md) | AOE 策略、场景与案例说明；按各案例要求准备优化后端 |
| [`hil/`](hil/README.md) | 标准动态、保护、通信、IEC104 与完整 RSS 外部控制案例 |
| [`helics/`](helics/README.md) | HELICS 联合仿真的角色输入、运行和协议说明 |
| [`docs/`](docs/README.md) | 仿真工具、接口、输入输出和维护合同 |
| [`tools/`](tools/) | 离线资源准备、生成及验收工具 |
| [`notes/`](notes/README.md) | 配电网理论笔记、研究与教学课件 |

输入路径与资源搬移规则分别见[普通脚本与 bundle 输入](docs/tensoreval_cli_reference.md#2-输入模式)、
[HIL 配置与路径](docs/hil-input-reference.md#配置入口与路径基准)和[HELICS 资源准备](docs/tensoreval-helics.md#准备程序与资源)。
按所选案例 README 确定启动位置和需要一起复制的资源。

标准保护和通信案例可以直接选择一份 TOML 运行，不需要 Python 生成步骤；
完整 RSS 本地执行只需 `tensoreval-hil`，外部控制时再准备对应的 `plcc`。
案例选择、报告模式和输出目录参数见[HIL 使用说明](docs/tensoreval-hil.md)。

## 定位

`tensoreval` 是以 PSA 原生电力计算和 AOE 策略引擎为基础的配电网仿真与控制策略验证环境。
它在同一个 Rust 进程中组织电气网络求解、时序与事件推进、自定义策略、优化求解及 DataFrame
后处理，让用户在同一网络和场景下编写、替换、比较控制策略，观察设备动作及其电气反馈。

AOE 自定义策略仿真是核心用途之一：策略以模型 CSV、点绑定及配置表达事件条件、控制动作和
求解任务，仿真环境提供量测、设备端口、物理求解与审计，支持“量测—策略决策／优化—设备动作—物理反馈”
闭环。既可做 QSTS 时序闭环控制，也可做带候选反馈的快照事务及多阶段调度、故障恢复实验，
入口与案例见[AOE 自定义策略案例](#aoe-自定义策略案例)。

OpenDSS 模型接入是该环境的一条输入路径：静态 `import_dss` 返回 20 张网络表与一张参数表，
执行型入口按各自合同保留研究命令及跨 Solve 状态；`ds_*` 使用 PSA 求解，`--dss-to-rss`
生成 RSS 或 `.rssbundle`。适用案例以 OpenDSS 或其他独立参考验证数值；GFM 近似模型及
`numerical_parity=false` 发布项按各自有界合同说明，运行成功不等于完整数值等价。

## 核心优势

- **AOE 自定义策略的闭环仿真环境**：策略逻辑与电气模型独立配置，支持量测采样、事件判断、
  优化求解、设点与延时动作，再通过网络重求解检验控制效果。可用于光伏调压、储能调度、
  多策略协调和故障恢复；多来源策略、命令所有权及执行审计由通用运行时管理。
- **控制、优化与物理计算在同一进程运行**：AOE 可执行 `MILP`、`SIMPLE_MILP`、`SOLVE`、
  `NLSOLVE`、`NLP` 等动作，并把结果通过显式设点用于设备控制。策略扫描、求解与原生电气
  仿真由 tensoreval 执行，运行期无需 Python 业务循环或 OpenDSS 进程；所需数值后端按构建选择。
- **模型复用与多种分析组合**：同一份受支持的 DSS 模型可用于独立参考和 PSA 仿真；
  RSS 将潮流、QSTS、短路、谐波、暂态及状态估计、故障定位、恢复重构等已公开入口与
  DataFrame 处理组合，便于组织场景、基线与策略对比实验。
- **类型化输入、结果与过程审计**：DataFrame 的列、类型、单位和结果选择由接口合同定义；
  策略扫描、命令生命周期和实际求解记录按请求输出，可把控制效果追溯到输入、模型及动作。
- **可复现运行与便携部署**：受支持的 DSS 研究可将模型、脚本、参数及数据资产冻结为
  `.rssbundle`，在包含相应功能和数值后端的 tensoreval 中搬移运行；AOE 策略实验另保留
  各入口规定的策略包、绑定和配置身份，具体复现步骤见案例说明。
- **明确的兼容与失败诊断**：DSS 导入和执行只接纳能够表达的对象及生命周期；超出合同的
  输入返回明确诊断。策略命令还受设备能力、所有权、执行队列和事务边界校验。

AOE 能力需要构建启用 `aoe-strategy`，求解动作还需对应后端；设备可写范围及模式组合以
各接口合同为准。受支持的 DSS 研究可直接执行，接入自定义策略须显式选择下述策略入口，
DSS 导入不会自动加载策略。性能数据按各自模型、算法、后端与输出范围解读，
实测口径见[PF/OPF 性能记录](../rspower/bench/PF_PERFORMANCE.md)。

## tensoreval 功能入口

按运行方式选择命令行工具：

| 工具 | 用途 | 输入入口 |
|---|---|---|
| `tensoreval` | 单进程网络分析与 AOE 策略仿真 | RSS、DSS 或 `.rssbundle` |
| `tensoreval-helics` | HELICS 联合仿真 | 角色与案例配置，见 [HELICS 主指南](docs/tensoreval-helics.md) |
| `tensoreval-hil` | 保护策略场景、实时循环与外部 PLCC 闭环 | 完整 RSS/DSS/rssbundle，或显式 `--scenario`／`controller --config`；见 [HIL 使用说明](docs/tensoreval-hil.md) |

`tensoreval-hil` 是 eig-rs 中 `psa-hil` crate 的可执行文件名，完整脚本路径与 tensoreval 共用执行库。
同一脚本保留模型、求解、AOE 与后处理；`--hil-config` 只补充外部控制器和通信分配，不重复声明物理研究。
场景 TOML、完整脚本同步配置与 IEC104 配置分别由对应入口解析，不能按文件名互换。

`tensoreval` 按输入类型选择功能：

| 输入与参数 | 功能 | 主要输出 |
|---|---|---|
| `tensoreval --df FILE.rss` | 执行 RSDss DataFrame 图；调用构建已启用的分析和 AOE 策略入口 | 脚本最深依赖层的具名 DataFrame |
| `tensoreval FILE.dss` | 自动分类并直接执行受支持的 DSS 研究 | 研究对应的规范结果表 |
| `tensoreval FILE.rssbundle` | 校验并执行便携 bundle | bundle `main.rss` 声明的结果表 |
| `tensoreval --dss-to-rss FILE.dss` | 只转换为 linked RSS 或 bundle | `.rss` 文件或 `.rssbundle` 目录 |
| `tensoreval FILE.rss` | 普通 Tensor 表达式图或 RustScript VM | Tensor/标量调试文本 |

`--result-dir DIR --output-format csv|parquet` 将每张具名 DataFrame 完整落盘；终端表格仅供查看，
可能截断。输入组合、参数约束、退出码和结果文件命名见
[tensoreval 命令行参考](docs/tensoreval_cli_reference.md)。

普通 linked RSS 转换默认不求解，`--check` 增加求解校验；bundle 构建会在暂存目录自执行。

## 暂态仿真

暂态能力为有界 RMS/phasor 网络动态，提供 V12/V13/V14 合同，主要使用路径为：

- 已有 OpenDSS Dynamic/Dynamics 入口时，直接运行 `.dss`，或先用
  `tensoreval --dss-to-rss --study dynamic` 生成可审查的 RSS/bundle；
- 已有类型化网络和事件表时，在 `--df` 脚本中调用 `ds_network_dynamics`；29/30/35 参数
  分别对应 V12/V13/V14，按研究需要选择。

DSS 命令流必须保持固定正步长和连续时钟。显式表入口必须提供严格递增的 `timeline.time_s`，
并按固定位置传入网络、事件、保护、故障、spec 和 para 表。各合同分别提供最多 15/16/18 项
结果，覆盖电压、支路电流、电源功率、设备状态、事件、求解轨迹、故障、保护与连接审计；
V13 追加受支持的 DER Monitor，V14 追加有界 Snapshot/GFM 交接，具体准入见参考文档。
同一 `time_s` 可出现多个 `sequence`，
动作前后状态不能只按时间去重。

这是 PSA 已取证的有界暂态子集，不是 EMT，也不代表完整 OpenDSS Dynamic Mode。逐项输入、输出、
单位和失败条件见 [暂态仿真参考](docs/tensoreval_cli_reference.md#5-暂态仿真的三种入口)。

## 与 mems DataFrame 流程引擎（DFF）结合

[`mems`](../../mems/README.md) 的 DFF 是 eig-rs 工作区的 DataFrame 流程引擎：
`DffModel` 定义可持久化流程（节点、边、触发方式、保存策略），编译为 `DfFlow` 运行时
计划，由调度器触发、执行器执行，结果落库或走 Web 服务。RSS/RSDss 脚本通过
`DfNodeType::TensorEval` 节点 + `TE_PARA_DF` 参数位作为流程中的一个节点嵌入：节点输入
边的别名成为脚本变量，脚本末层变量成为节点输出。由此获得：

- **配网分析成为流程编排的一等节点**：DSA 脚本与 `Source`/`Transform`/`Sql`/`Solve`/
  `NLP`/`MILP`/`Wasm` 节点混编成一条流水线，而不是孤立的命令行计算。
- **类型化 DataFrame 在节点间显式流动**：潮流输出的 `bus_phase` 等结果直接沿边进入
  下游变换、优化或持久化，无需 CSV/pickle 中转。
- **共享原生 DataFrame 运行时**：DSA、DataFrame 变换与优化使用 polars 与 `eig_expr`/`eig_aoe`，
  结果沿流程以 DataFrame 交接，减少跨语言数据转换。
- **触发与持久化**：`DfTriggerType`（定时/手动/依赖）让 QSTS/时序潮流成为可周期性重跑
  的持续仿真任务，结果按 `DfSaveMode` 落库。
- **与优化/求解混编闭环**：潮流或状态估计结果可作为 `NLP`/`MILP` 节点的初值与约束
  输入，形成从电气分析到调度决策的计算流程。

## 脚本

下表脚本均位于 `basic/`；命令仍从 eig-rs 工作区根目录运行，文件内的仓库相对路径保持这一基准。

| 脚本 | 计算 |
| --- | --- |
| `bmopf_4bus_power_flow.rss` | BMOPF JSON 4Bus-DY-Bal 辐射状配电网潮流 |
| `bmopf_ieee13_power_flow.rss` | BMOPF JSON IEEE13 辐射状配电网潮流 |
| `bmopf_ieee34_power_flow.rss` | BMOPF JSON IEEE34 辐射状配电网潮流 |
| `ieee13_power_flow.rss` | IEEE13 辐射状配电网潮流 |
| `ieee34_power_flow.rss` | IEEE34 辐射状配电网潮流 |
| `ieee123_power_flow.rss` | IEEE123 辐射状配电网潮流 |
| `ieee13_harmonic.rss` | IEEE13 1/3/5/7 次谐波 |
| `ieee34_harmonic.rss` | IEEE34 1/3/5/7 次谐波 |
| `IEEE13Nodeckt_harmonic_run.rss` | 从完整 IEEE13 谐波 DSS 入口生成的链接脚本 |
| `ieee34Mod1_harmonic_run.rss` | 从完整 IEEE34 谐波 DSS 入口生成的链接脚本 |
| `ieee13_short_circuit.rss` | IEEE13 母线 652 单相接地短路 |
| `ieee34_short_circuit.rss` | IEEE34 母线 810 单相接地短路 |
| `4bus_daily_qsts.rss` | 4Bus-DY-Bal 三时点 Daily QSTS |
| `4bus_dy_run.rss` | 从完整 4Bus-DY-Bal Daily DSS 入口生成的链接脚本 |
| `ieee13_daily_qsts.rss` | IEEE13 全负荷三时点 Daily QSTS |
| `aoe_low_voltage_cap_qsts.rss` | 230 V 两母线 TIME QSTS + AOE 只读策略示例 |
| `aoe_switch_control_qsts.rss` | 230 V 两母线 TIME QSTS + AOE 开关写控制示例（Newton） |
| `case14_4bus_master_slave_pf.rss` | IEEE case14 主网与 4Bus-DY-Bal 配网显式展开三轮的单 PCC 主从分裂案例 |

## 案例说明

以下案例均可从 eig-rs 工作区根目录用 `tensoreval --df` 运行；除特别说明外，
`--result-dir DIR --output-format csv|parquet` 可把每张具名结果表完整落盘。独立数值对照范围以各案例发布记录为准；实际CLI运行成功与独立OpenDSS复相量门禁不是同一证据。

### 静态潮流

**目的**：用 `import_dss` / `import_bmopf` 载入标准测试馈线，验证辐射状前推回代潮流和
`bus_phase` 投影。

**如何使用**：

| 脚本 | 数据来源 |
|---|---|
| `ieee13_power_flow.rss` | `basic/ieee13_static/IEEE13Nodeckt.dss` |
| `ieee34_power_flow.rss` | `basic/ieee34_static/ieee34Mod1.dss` |
| `ieee123_power_flow.rss` | `basic/ieee123_static/IEEE123Master.dss` |
| `bmopf_4bus_power_flow.rss` | `sparrowzz/dss/bmopf/4bus_dy.json` |
| `bmopf_ieee13_power_flow.rss` | `sparrowzz/dss/bmopf/ieee13.json` |
| `bmopf_ieee34_power_flow.rss` | `sparrowzz/dss/bmopf/ieee34.json` |

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_power_flow.rss
```

脚本统一设置 `line_model=exact`，结果请求 `bus_phase`；无需 MUMPS/MKL 后端。

**预期结果**：`bus_phase` 为按母线×相展开的复电压，可与 OpenDSS 复电压逐点对照；
`voltage` 是可直接交给后续 RSDss 处理的 DataFrame。

### 谐波

**目的**：在电源频谱和负荷基波频谱上计算 1/3/5/7 次谐波母线电压。

**如何使用**：

- `ieee13_harmonic.rss` / `ieee34_harmonic.rss`：显式构造 `source_shape`
  （3/5/7 次幅值 5%/3%/2%，相角 30°/-20°/15°）和 `load_flat`（100% 基波），绑定到电源
  和负荷，设置 `h_max=7`，调用 `ds_harmonic_study`；
- `IEEE13Nodeckt_harmonic_run.rss` / `ieee34Mod1_harmonic_run.rss`：由 `dss2rss` 生成，
  调用 `ds_dss_harmonic_plan`，返回 `bus_voltage`、`branch_flow`、`conductor_flow`、
  `bus_sequence`、`branch_sequence`、`monitor` 六张表。

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_harmonic.rss
```

谐波计算应使用发布版 `tensoreval`。

**预期结果**：`harmonic_voltage` / `bus_voltage` 覆盖母线、相和谐波次数；与 OpenDSS
谐波复电压逐点对照。

### 短路

**目的**：在 IEEE13 母线 652 / IEEE34 母线 810 施加单相接地故障（`zf=0.1`），验证短路
电流和故障点电压。

**如何使用**：`ieee13_short_circuit.rss` / `ieee34_short_circuit.rss` 从线路表取故障
母线的终端相映射，显式构造 `fault` 表，设置 `line_model=exact`，调用 `ds_fault_study`。

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_short_circuit.rss --output-format parquet --result-dir /tmp/ieee13-sc
```

`fault_result` 包含 List 嵌套列，落盘须用 Parquet；CSV 导出会明确拒绝，不能将其误判为仿真失败。

**预期结果**：`fault_result` 包含故障电流、故障点电压及相关结果；与 OpenDSS 复相量
逐点对照。

### QSTS

**目的**：在显式时间轴和负荷曲线上验证多时步潮流和结果投影。

**如何使用**：

- `4bus_daily_qsts.rss`：Daily 3 时点，步长 3600 s，曲线倍率 0.5/1.0/1.5，`OFF` 控制；
  曲线在 0/3600/7200 s 采样，结果时间为 3600/7200/10800 s，请求 `bus_phase`。
- `ieee13_daily_qsts.rss`：IEEE13 全部负荷共享 Daily 曲线，倍率 0.8/1.0/1.1，请求
  `bus_phase,load_state,summary`。
- `4bus_dy_run.rss`：`dss2rss` 生成的执行计划脚本，调用 `ds_dss_execution_plan`，
  以 `basic/4bus_daily_qsts/4bus_dy_run.dss` 为权威输入。

```bash
tensoreval --df sparrowzz/dss/basic/4bus_daily_qsts.rss
```

**当前默认输出**：`4bus_daily_qsts` 求解3个时点，`qsts_voltage` 仅导出末态12行；
`ieee13_daily_qsts` 的电压、负荷与摘要分别为41、15、1行；链接执行计划 `4bus_dy_run` 也导出末态12行。
结果带 `time`、`load_multiplier`、`generation_multiplier`，不应把求解过的时步数当作已导出的时步数。

需要原生QSTS全部时步时，在已有参数表上显式加入 `alias("all", result_steps)`，例如
`qsts_para = with_columns(alias("all", result_steps), qsts_para);` 后再传入求解函数。
这不改变时间轴、控制条件或默认行为；DSS执行计划门面应按其输入/输出合同配置。

### 主从分裂

**目的**：IEEE14 输电网与 4Bus-DY-Bal 配电网通过 PCC 交换功率和电压，验证三轮显式
主从计算流程。

**如何使用**：`case14_4bus_master_slave_pf.rss` 显式展开三轮：配网潮流 → 将 PCC 等值
功率叠加到母线 14 负荷后调用 `runpf_case` → 把 PCC 电压回写配网电源再求解。需要主网
数值求解器和配网后端。

```bash
tensoreval --df sparrowzz/dss/basic/case14_4bus_master_slave_pf.rss
```

**当前默认输出**：脚本最深依赖层只导出 `td_iteration_report`（4行）；中间 `bus0..3`、
`gen`、`branch` 等参与三轮计算，不会自动全部落盘。前三行是主网输入/求解，第四行仅为第三轮配网反馈；第三轮显式展开，不表示已经收敛。

### 暂态 bundle

**目的**：验证 10 ms Distance Relay / 1 ms TD21 Relay 网络暂态 V12（RMS/phasor）。

**如何使用**：

```bash
tensoreval --result-dir /tmp/distance-dynamic \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
```

TD21 案例把路径换成 `TD21RelayTest.rssbundle`。

**预期结果**：输出目录包含 `bus_voltage.csv`、`branch_current.csv`、`event.csv`、
`protection_state.csv`、`device_protection_connection.csv` 等 15 张 V12 结果表；数值与
OpenDSS 对照，Distance 案例含 29 个事件、9 组 Relay 终态。

通用 `ds_pf` / `ds_qsts` 缺省 Normal，通过 `para.algorithm` 选择 Normal、辐射状或 Newton；
固定算法入口仍固定算法。机器目录已同步；直接引擎能力、execution/sequence 路由及受管 snapshot 加载边界见
[DSA 函数参考](docs/dsa_function_reference.md#直接调用与受管目录边界)。

## AOE 自定义策略案例

策略由 AOE 模型描述事件、表达式、求解动作和局部状态；网络求解、量测与设备绑定由仿真环境提供。
根据需要把策略嵌入时序仿真，或组织候选试算、反馈与接受提交，当前入口如下：

| 入口 | 策略与物理计算的配合 | 适用场景 |
|---|---|---|
| `ds_qsts` / `ds_radial_qsts` / `ds_newton_raphson_qsts` + 第 34 个 `strategy` 表 | 按时钟和控制模式采样量测、扫描策略、应用设备命令并重求解 | 电压控制、开关与储能时序控制、多来源策略对比 |
| `ds_aoe_snapshot(inputs, spec)` | 初始化、候选试算、物理反馈与接受提交；未接受的试算不推进已提交状态 | 双 AOE 微网等需要多轮反馈的策略实验 |
| `aoe_workflow(inputs, spec)` + `ds_pf_batch` | AOE 执行业务阶段图与求解，实际输出命令映射到批量物理快照 | 故障恢复、分布式调度、随机协调与场景对比 |

QSTS 的包格式、绑定和审计见[AOE 自定义控制策略](docs/aoe_custom_strategy.md)；
快照事务配置见[声明式 AOE 快照接口](../../mems/docs/aoe-snapshot.md)；
光伏电压控制、双 AOE 微网、恢复和调度的完整实验见[策略案例目录](strategies/README.md)。
以下两个入门案例演示只读咨询和开关写控制，均通过可选第 34 个 `strategy` DataFrame 加载策略包。
所有命令从 eig-rs 工作区根目录执行。

### 只读咨询：`aoe_low_voltage_cap_qsts.rss`

**目的**：验证从策略包加载、`strategy` 表启用、AOE 模型解析、每步系统状态采样、
表达式/事件求值到侧车输出的完整只读链路；动作类型为 `NONE`，不修改设备。

**如何使用**：

| 文件 | 内容 |
|---|---|
| [`aoe_low_voltage_cap_qsts.rss`](basic/aoe_low_voltage_cap_qsts.rss) | TIME QSTS + 第 34 个策略表 |
| [`basic/aoe_low_voltage_cap/two_bus.dss`](basic/aoe_low_voltage_cap/two_bus.dss) | 230 V 单相两母线模型 |
| [`strategies/low_voltage_cap/`](strategies/low_voltage_cap/) | 策略包 |

需要带 `aoe-strategy` 的构建（`--no-default-features --features tensoreval-cli,with_tsa,with_dsa,aoe-strategy`）：

```bash
tensoreval --df sparrowzz/dss/basic/aoe_low_voltage_cap_qsts.rss
```

**预期结果**：

- `qsts_voltage` (2, 9)（末态）、`strategy_summary` (1, 2)、`strategy_step` (16, 16)；
- `scan_count=4`、`skipped_count=0`；
- 30/60/90/120 s 每步 model=sampled、事件 1（`load_v < 228`）和事件 2（`done`）均
  happened=true、`NONE` 动作 action_status=success、command_count=0；
- `loadbus` 在四个求解时步均为 226.209936 V（无设备变化），常规电压表默认仅导出120 s末态；策略审计累计保留全部扫描。

### 开关写控制：`aoe_switch_control_qsts.rss`

**目的**：验证 AOE 写设备链路：`line_state` 命令、30 s 延时挂起、到期执行、断开并联
辅助支路后的重求解与电压变化。网络存在并联路径，必须使用 Newton 法。

**如何使用**：

| 文件 | 内容 |
|---|---|
| [`aoe_switch_control_qsts.rss`](basic/aoe_switch_control_qsts.rss) | TIME QSTS + 第 34 个策略表 |
| [`basic/aoe_switch_control/two_bus.dss`](basic/aoe_switch_control/two_bus.dss) | 含并联辅助支路和开关 `sw1` 的模型 |
| [`strategies/switch_control/`](strategies/switch_control/) | 策略包（写目标 `Line.sw1`） |

DSS 中的 `Line.sw1 switch=yes` 按有限阻抗和并联电容导入为可开断线路，因此点表使用
`line_state,Line.sw1`。`switch_state,Switch.sw1` 仅匹配显式 PSA 开关表，不能绑定这里的线路。

需要 MUMPS 后端（`--no-default-features --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy`）：

```bash
tensoreval --df sparrowzz/dss/basic/aoe_switch_control_qsts.rss
```

**预期结果**：

- 30 s：`loadbus` 电压 228.941772 V > 228.5，事件 1 触发，`sw_states:0` 延时 30 s
  挂起（command_count=1）；
- 60 s：命令到期执行，开关 `sw1` 断开，电压降到 224.650188 V；事件 1 变为 false；
- 90/120 s：电压保持 224.650188 V，不再动作；
- `qsts_voltage` (3, 9)（末态）、`strategy_summary` 为 `scan_count=5, skipped_count=0`、
  `strategy_step` (10, 16)；30 s 的动作行 action_status=success，60 s 起无新 action 行。

真实 CLI 集成回归同时检查原脚本的末态交付，以及显式请求全部时步和 `strategy_audit` 后的
命令到期、支路电流、控制动作计数与重求解；从工作区根目录执行：

```bash
TENSOREVAL_BIN="$PWD/target/release/tensoreval" \
  python3 -B sparrowzz/dss/tests/test_switch_control_runtime.py
```

主从分裂案例的每轮主网计算都是独立 Prog，通过
[`runpf_bundle.txt`](basic/runpf_bundle.txt) 递归装入相同的 RSPower 依赖，避免在案例中重复维护
函数清单。共享清单仍需写在每个 `{ ... }` 内，使对应 VM 获得完整函数定义。

`basic/*_static`、`basic/*_harmonic` 和 `basic/4bus_daily_qsts` 保存测试所用的
OpenDSS 模型。基础模型保留网络定义，`*_run.dss` 是可由 OpenDSS 直接执行的完整入口，
包含计算模式、必要参数和 `Solve`。模型同时补齐 PSA 严格导入所需的线路额定值。

## OpenDSS 算例与转换结果

| OpenDSS 执行入口 | RSS 结果 | 说明 |
| --- | --- | --- |
| `basic/ieee13_static/IEEE13Nodeckt_run.dss` | `ieee13_power_flow.rss` | IEEE13 Snapshot 潮流；已有脚本与生成结果等价，不重复保存 `_run.rss` |
| `basic/ieee34_static/ieee34Mod1_run.dss` | `ieee34_power_flow.rss` | IEEE34 Snapshot 潮流；已有脚本与生成结果等价，不重复保存 `_run.rss` |
| `basic/ieee123_static/IEEE123Master_run.dss` | `ieee123_power_flow.rss` | IEEE123 Snapshot 潮流；已有脚本与生成结果等价，不重复保存 `_run.rss` |
| `basic/4bus_daily_qsts/4bus_dy_run.dss` | `4bus_dy_run.rss` | 三个一小时时步的 Daily 执行计划；RSS 调用 DSS 执行计划门面 |
| `basic/ieee13_harmonic/IEEE13Nodeckt_harmonic_run.dss` | `IEEE13Nodeckt_harmonic_run.rss` | 完整内联 IEEE13 模型，先求解基频，再计算 1/3/5/7 次谐波 |
| `basic/ieee34_harmonic/ieee34Mod1_harmonic_run.dss` | `ieee34Mod1_harmonic_run.rss` | 完整内联 IEEE34 模型，先求解基频，再计算 1/3/5/7 次谐波 |

三个生成的链接 RSS 保留 DSS 入口路径和源树摘要，运行时以表中 `.dss` 文件为权威输入。
`4bus_daily_qsts.rss`、`ieee13_harmonic.rss` 和 `ieee34_harmonic.rss` 则显式组装
DataFrame，便于查看和修改每张输入表。

回归测试会重新转换静态入口，并将静态潮流、Daily QSTS 和谐波结果逐节点、逐相、
逐时点或逐谐波与 OpenDSS 复电压基准比较，最大允许相对误差为 `1e-3`。

官方 OpenDSS 发行文件的便携转换结果集中在 [`rssbundle`](rssbundle/docs/README.md)，
其中列出 261 个已发布入口、尚未支持文件的原因和各自的独立数值验收范围。官方
`Examples/FreqScan/Run_Scan.dss` 已转换为可搬移 bundle，完整重放 188 个非整数频点并以
564 行 Monitor 数据与 OpenDSS 逐点比较。
WindGen模型及两个完整研究入口当前暂不支持：独立原生参考尚未建立，原因、版本核验现状及恢复条件
见[WindGen暂缓说明](rssbundle/docs/README.md#windgen-deferred)。该决定不影响既有发布包，运行仍只需 `tensoreval`。
此前一批候选的定向分析见
[历史能力覆盖审计](rssbundle/docs/history/capability-coverage-audit.md)：IEEE34 的两个入口、
三个 IEEE123 入口和 IEEE37 已补齐 `LoadShape.default`、RegControl `Like` 有序回放、`Mode=F`
规范化、Mode 时钟/控制队列和 DSS 母线名大小写语义，完成 OpenDSS 数值门禁并发布 bundle。
YYD 已按有序多研究合同发布；InductionMachine 的 `Run.dss` 也已按有界 Dynamic 合同发布，
初始化、保护动作和数值验证范围见发布记录。
`Examples/DistanceRelays` 的 4 个固定步长 Distance/TD21 入口已经完成上述门禁并发布 bundle。

2026-12-21 另将 InductionMachine 的完整 `Master.DSS` 以显式调用方 Snapshot 发布，
复用既有电机模型，包含普通稳态 22 状态监测；保留全部控制保护与定时 Fault 原文，
并对 36 节点完整电气快照和补充监测值按固定 `1e-3` 验收，不扩大动态模型合同。

同日新增 Kundur 的原样稳态入口，通用校验并保留未执行的 DynamicExp 元数据，复用 Model=1；
9 节点完整电气量通过固定 `1e-3`，40 表离线及搬移一致，不扩大自定义动态方程执行能力。

原样 DG_Prot_Fdr 的完整9600步、12个Monitor及整端Voltage Relay动作已通过高精度原生验收：
7,307,391项零失败，最大归一化误差 `4.219980826e-6`；30输入/16结果的四种运行方式逐字节一致。
用户仅授权两侧幅值均≤`1e-3 A`的I0/I2按复数实虚部及幅值验收，原始相角5750项失败与默认原生975项失败保留；
其他角度、功率和近零Q不放宽，详见[本次发布记录](rssbundle/docs/history/publication-2026-12.md#vccs-protection-publication)。

原样 HWDyn 的 Snapshot→125 步波形动态已发布，保留 2ms 外部步长、10kHz 内部采样、临时 Fault 和全部 4 个 Monitor。
18,974 项逐分量检查按固定 `1e-3` 全部通过，最大归一化误差 `7.0263270667e-8`；原生默认参考也通过。
30 输入与 16 结果的四种运行方式逐字节一致，业务运行仅需 tensoreval；详见[波形发布记录](rssbundle/docs/history/publication-2026-12.md#vccs-waveform-publication)。

原样 Kundur 的 Generator DynamicExp 已发布：完整5000步与7个Monitor，通用表达式绑定和两阶段积分，
1720242项授权口径检查零失败。仅按用户授权处理近零V0/V2及I0/I2/中性I4相角，
保留24996项原始角度失败和默认原生精度偏差审计；其他角度及P/Q不放宽。
运行只需tensoreval，详见[表达式发布记录](rssbundle/docs/history/publication-2026-12.md#generator-dynamic-expression-publication)。
原样 IEEE123 GFL Daily DynExp 现已独立验收并发布：完整470步、6个Monitor，PVSystem/Storage
逐相电流、PI调制器及单DynOut表达式，含Daily与Snapshot运行点交接。2,155,220项检查按原`1e-3`门槛
零失败，无近零量豁免；原始API精度误差与独立70位无源参考分别保留，运行仍只需tensoreval。
详见[逆变器表达式发布记录](rssbundle/docs/history/publication-2026-12.md#inverter-dynamic-expression-publication)。

<!-- VCCS RMS 总览 -->
2026-12-21新增HWPLL、HWPLL3原样RMS动态入口；完整时间点、真实端口、六状态与监测通道均通过固定`1e-3`，30表/16结果的四种运行方式一致，仅需tensoreval。

新增官方 `Test/PVSystemTest-Duty.dss`：原样两次 Snapshot 与 288 个 5 秒时步，复用既有模型。
官方 EPRI C++ 10.1.0.1 严格参考下 18,238 项检查通过固定 `1e-3`，保留与 CAPI 的半间隔取样差异；
40 表离线、搬移运行一致，仅需 tensoreval，详见[光伏 Duty 发布记录](rssbundle/docs/history/publication-2026-12.md#pv-duty-publication)。

当前转换报告含 261 个已发布入口、46 个未支持入口和 545 个模型或片段，总记录 852。
最新三个官方 Test 模型/调压入口已完成原生、完整端口及离线门禁；培训 PV 两候选继续未发布，
详见[本轮发布范围与通用性边界](rssbundle/docs/history/publication-2026-12.md#official-four-candidates)。
其中原发行树 848 条保持身份，另补充四个官方 Test 来源，不表示扩大范围后的全树扫描。
三类为互斥来源分类，模型中仍可有适合显式研究请求的完整电路，未发布项也不都需要新设备模型。
当前统计及每批分类迁移以[发布清单](rssbundle/docs/README.md#结果)为准。
同日继续接入 PST 原样完整模型，由调用方显式请求单次 Snapshot；复用既有 Isource 和恒阻抗 Load，
补齐通用电流驱动分量、电压基准和 Load 端口监测，90 项数值检查通过固定 `1e-3`。
官方波形仅增加同字节大小写别名，40 表受管、搬移和隐藏 DSS 来源的离线运行一致，仅需 tensoreval；
不声明 Matlab 编排、闪变时间序列、自动采样或原生时间戳等价。发布后同步整理通用实现及现有文档。
PST 发布后的 54 条历史复扫保留；新增模型获授权后继续发布原样 HWtest 唯一 Snapshot，新增通用 VCCS 各相电压跟随恒幅值稳态本构。
收紧精度原生、独立声明解析解及补充 VI/PQ 均通过固定 `1e-3`；原生默认精度约 `0.00922 VAR` 的近零 Q 残差失败单列保留。
原位、搬移、40 表受管及隐藏 DSS 来源的离线结果一致，仅需 tensoreval；上述为稳态发布口径；本轮另按真实RMS动态模型接入HWPLL/HWPLL3，短路、谐波仍不套用稳态规律。
当前默认候选 10 条，主要受并行编排和年度储能控制合同阻塞；NCIM、GIC、VSConverter、UPFC 及 WindGen 按范围决定跳过。
另已逐项核实并排除 25 条非独立来源及 4 条缺必要曲线／波形输入的来源，连同后续范围决定合计排除 581 条；
原分类、主案例依赖和历史证据保留，原生重试选项不会恢复这些片段或缺输入来源。
CIM IEEE13 两阶段及北美低压网 Master／SecPar 均固定完整 Newton
和精确线路模型，通过独立原生数值门禁及原位／改名搬移验证。CIM 各阶段覆盖57个原生节点；
低压网每例覆盖1170个节点及420个变压器物理相端口。证据见
[CIM 发布记录](rssbundle/docs/evidence/feeders.md#cim-ieee13)和
[北美低压网发布记录](rssbundle/docs/evidence/feeders.md#lv-north-american)。
当前 256 个发布入口均启用运行时投影；同一最终冻结 CLI 在 `PATH=/nonexistent` 下完成既有255包及新增Kundur发布目录实跑，合计256通过、0失败，16份语义审计通过；
完整范围和冻结构建见[发布清单](rssbundle/docs/README.md)。
2026-12-20 的两项 Manual 历史发布包含原样 2400 步 Duty，以及全局导纳 Snapshot 的
完整电气量和补充监测验收；这些记录保留各自范围，不改写为新增研究模式的支持声明。
此前十五个 GFM 案例的独立历史证据继续见
[GFM 十五例最终统一审计](rssbundle/docs/evidence/gfm.md#gfm-fifteen-final-audit-completion)。

## 运行

完整 OpenDSS 执行文件可先严格转换为 RSS；详细边界见
[DSS 到 RSS 严格转换](docs/dss_to_rss.md)：

```bash
tensoreval --dss-to-rss \
  --output sparrowzz/dss/basic/4bus_dy_run.rss \
  sparrowzz/dss/basic/4bus_daily_qsts/4bus_dy_run.dss
```

潮流或短路脚本可直接运行：

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_power_flow.rss
```

BMOPF JSON 潮流脚本同样从工作区根目录运行：

```bash
tensoreval --df sparrowzz/dss/basic/bmopf_ieee13_power_flow.rss
```

QSTS 脚本也可直接运行：

```bash
tensoreval --df sparrowzz/dss/basic/4bus_daily_qsts.rss
```

该脚本用0、3600和7200秒负荷曲线样本求解三个一小时时步；对应结束时刻为3600、7200和10800秒。
当前默认只导出10800秒末态；全部时点输出须显式请求 `result_steps="all"`。

已发布的 Distance 暂态保护 bundle 可直接运行并完整落盘：

```bash
tensoreval --result-dir /tmp/distance-dynamic \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
```

输出目录包含 `bus_voltage.csv`、`branch_current.csv`、`event.csv`、`protection_state.csv`、
`device_protection_connection.csv` 等 15 张 V12 结果表。直接运行受支持的 Dynamic `.dss` 使用相同
结果合同。

联合潮流案例需要主网数值求解器和配网后端：

```bash
tensoreval --df sparrowzz/dss/basic/case14_4bus_master_slave_pf.rss
```

谐波计算应使用 release 构建：

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_harmonic.rss
```

普通工具的功能和数值后端按[构建参考](docs/tensoreval_cli_reference.md#1-构建能力)选择，
HIL 与 HELICS 的要求分别见[HIL 构建](docs/tensoreval-hil.md#二进制能力与开发构建)和[HELICS 兼容合同](docs/tensoreval-helics.md#版本与运行边界)。
准备好相应二进制后，按各案例命令运行。

HIL 运行案例统一位于 [`hil/`](hil/README.md)，包含全部运行文件，使用 `tensoreval-hil` 与必要的 `plcc` 即可运行，无需 Rust example 或 Python 生成步骤。
