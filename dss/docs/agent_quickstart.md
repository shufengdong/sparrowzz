# 智能体选择仿真入口与编写 RSS 指南

先按[三个工具总索引](README.md)选择入口，再决定是否需要编写 RSS：

| 研究目标 | 首选入口 | 后续工作 |
|---|---|---|
| 独立分析或同进程物理与策略 | [`tensoreval`](tensoreval.md) | 复用现有 RSS/bundle，或按本页步骤编写脚本 |
| 保护场景、外部 PLCC 或实时 I/O | [`tensoreval-hil`](tensoreval-hil.md) | 优先选择场景/控制器配置；完整 RSS 可沿用普通脚本合同 |
| 多角色交换数据与联邦时间协调 | [`tensoreval-helics`](tensoreval-helics.md) | 选择已有案例，再按专用合同准备角色、模型与输入表 |

本页后续步骤描述 RSS 的编写和接口检查，不把 HELICS 联邦改写成普通单进程脚本。
函数签名和表结构分别以
[DSA 函数参考](dsa_function_reference.md) 和
[DataFrame schema 参考](dataframe_schema_reference.md) 为准。代码生成器还必须读取
[`catalog/study_facades.json`](catalog/study_facades.json)：它是逐门面参数位置、
`inputKind` 和 `schemaRef` 的权威机器合同；列 dtype、Struct 参数卡和结果继承由
[`catalog/dataframes.json`](catalog/dataframes.json) 定义，格式见
[`catalog/README.md`](catalog/README.md)。禁止从函数名、参数名、样例或 Rust 源码自行推断执行事实。
`study_facades` 当前格式为 version 2，生成器必须检查版本并执行 `unless.anyEnabledRow`
结果条件，不能静默读取旧 version 1 或忽略新版字段；参考语义见[机器目录说明](catalog/README.md#结果条件合同study_facades-version-2)。

已有案例还直接调用 `import_df`、`collect_frames` 及 `aoe-strategy` 下的
`aoe_workflow`、`ds_pf_batch`、`ds_aoe_snapshot`，具体合同见[原生工作流参考](native_workflow_reference.md)。
这些直接接口未登记为受管门面，目录驱动生成不能自行补造参数卡；独立 RSS 可按明确签名调用。

本轮机器目录已登记通用 `ds_qsts` 并同步算法与 solver 参数卡；目录驱动 Agent/ZJUDSS
仍必须核对实际加载的 snapshot。重启加载要求见[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

## 1. 先把需求归入分析类型

先确定运行入口：单进程 RSS 分析使用 `tensoreval`；外部 PLCC/IEC104 闭环、保护策略场景或实时循环
使用 [`tensoreval-hil`](tensoreval-hil.md)；HELICS 联合仿真使用 [`tensoreval-helics`](tensoreval-helics.md#docs-overview)。
HIL 可直接运行同一完整 `.rss` 或 `.rssbundle`；有必要时用 `--hil-config` 提供独立控制器/通信配置，不把物理参数重复写入 HIL 配置。
已有标准保护或通信案例时，优先从 [`hil/`](../hil/README.md) 选择对应 TOML，通过 `--scenario` 运行；
不为选择一项案例另造 RSS、Rust 包装入口或生成步骤。场景报告使用 `--out`，完整 RSS 导出使用
`--result-dir`；IEC104 案例用 `controller --config`，配置不能与 `--hil-config` 互换。
下表用于选择 `tensoreval` 的 RSS 函数。

| 用户目标 | 首选函数 | 选择条件 |
|---|---|---|
| 单电源、连通、无环配电网静态潮流 | `ds_radial_pf` | 前推回代，无稀疏后端要求 |
| Normal/电流注入法或按参数选择算法的通用静态潮流 | `ds_pf` | 固定 21 参数；缺省 Normal，`para.algorithm=normal/current_injection/radial/newton`；Normal/Newton 需要 Native 稀疏后端 |
| 明确要求完整 Newton 的静态潮流 | `ds_newton_raphson_pf` | 固定算法，需要 MUMPS 或 MKL feature |
| 按参数选择算法的通用时序 | `ds_qsts` | 33 参数、可选第 34 个策略表；缺省 Normal；门面 `id=qsts` |
| Daily/Yearly/Duty/PeakDay/LoadDuration 时序 | `ds_radial_qsts` | 网络满足 Radial 边界 |
| 通用网络时序 | `ds_newton_raphson_qsts` | 需要 MUMPS 或 MKL feature |
| 保留 DSS 单/多 `Solve` 命令流 | `ds_dss_execution_plan` | 输入满足 PSA ExecutionStudy 有界合同；由 `para.solver=normal|radial|newton` 选择求解器 |
| 谐波扫频 | `ds_harmonic_study` | 需要 Spectrum 和 `h_max` |
| 故障/短路 | `ds_fault_study` | 显式构造 `fault` 表 |
| WLS、MNMR、MCE 状态估计 | `ds_wls_se`、`ds_mnmr_se`、`ds_mce_se` | 需要 measurement 表和稀疏后端 |
| Monte Carlo | `ds_monte_carlo` | 需要 spec、multipliers、para |
| 供电恢复重构 | `ds_restore` | 需要显式 switch 和 fault 表 |
| 保护配合审计 | `ds_protection_coordination` | 消费故障和量测样本，不自行求故障电流 |
| 故障定位 | `ds_fault_location` | 需要量测和候选开关/线路表 |
| 完整 RMS/phasor 网络动态 | `ds_network_dynamics` | V12/V13/V14 分别为 29/30/35 参数；需要 timeline，可接 Storage、Generator、故障、保护和有界初始化交接表 |
| 保留受支持的 DSS Dynamic 命令流 | `ds_dss_dynamic_plan` | 本地 `.dss`，固定步长，按 V12 基础及 V13/V14 扩展合同导入 |
| Snapshot/Direct/FaultStudy/Harmonic 有序研究 | `ds_dss_study_sequence` / `ds_study_sequence` | 本地命令流 / 48 张路径无关投影表；只接纳已注册的阶段续接 |
| 兼容电机网络动态 | `ds_motor_dynamics` | 28 参数；只返回三种旧结果且拒绝非空 Storage |

先保留用户明确选择的门面与算法，再核对网络和设备边界；不要按拓扑自动改写显式算法。
`ds_pf` / `ds_qsts` 的 Normal 与 `current_injection` 同义，另接受 `radial` 和 `newton`，
去除首尾空白并忽略 ASCII 大小写。固定静态与固定 QSTS 门面忽略 `para.algorithm`；
参数卡仍必须读取已加载门面的 `ignoredParameters`，不得用文档补写运行时合同。
边界及后端要求见[静态潮流参考](dsa_function_reference.md#3-静态潮流)。

execution plan 和 mixed sequence 的 `solver` 忽略 ASCII 大小写但不去除首尾空白，缺省保持省略。
`solver=normal` 固定 Normal，`solver=radial` 固定辐射状，
冲突算法被拒绝；旧 `solver=newton` 为矩阵路由，可搭配 Normal/Newton。无 `solver` 且显式
`algorithm=radial` 时走辐射状，其它情况按调用方算法、DSS 源算法、Normal 默认值依次选择。
详见[执行计划参考](dsa_function_reference.md#dss-execution-plan)及上面的受管目录边界。

## 2. 优先复用 DSS 静态模型

标准入口返回固定的 20 张网络表和一张参数表：

```text
[
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage, para
] = import_dss("path/to/model.dss");
```

必须保留位置。空对象表也占据自己的槽位。当前 `import_dss` 使用静态导入 profile；
`Solve`、运行时 `Set`、`Export` 等执行命令不能作为静态模型的一部分。

收到只有模型声明的 DSS 时，不要删除控制、曲线、Monitor 或 EnergyMeter 来满足静态导入。
应先用 `tensoreval --dss-to-rss --study snapshot --check MODEL.dss`：可静态表示的模型保留
21 表路径，静态导入失败后由严格的调用方 Snapshot 执行计划再次验证，获准时使用 40 表合同。
`--study execution` 不为无 Solve 模型追加求解；已有研究命令通常省略 `--study`。
研究类型与求解器分别选择，不能把 `--study snapshot` 当成指定 Newton 或禁用控制。
完整选择表、优先级和 bundle 命令见[研究类型选择](dss_to_rss.md#study-selection)。

这里描述的是**独立 RSS 自行读取模型**的场景。若宿主改用
`tensoreval --df --input NAME=FILE` 注入 DataFrame，脚本必须直接引用这些 `NAME`，禁止再次
调用 `import_dss` 读取同一模型。每个 `--input` 只注入一张表；完整潮流仍需分别注入并传递
全部 20 张网络表和参数表。两种模式都有效，但不能在同一模型工作流中混用。

需要保留受支持的单 `Solve` 时，可用 `import_dss_execution` 得到完整 33 项 QSTS bundle
及 `diagnostics/events`；需要直接连续执行多个 `Solve` 时，使用 `ds_*_dss_plan`，不要先走
静态 `import_dss`。

暂态不要走静态 `import_dss` 后再猜测 DSS 命令语义。已有 Dynamic/Dynamics 命令流时使用
`ds_dss_dynamic_plan`，或直接执行 `.dss/.rssbundle`；上游已经提供 20 张网络表、timeline 和
保护表时才使用 `ds_network_dynamics`。三种命令行路径和落盘规则见
[tensoreval 命令行与暂态仿真参考](tensoreval_cli_reference.md)。

## 3. 显式构造分析配置

准备 `--input` 或生成输入卡片时，先按所选 facade 的 `inputs` 顺序处理：`model` 是具有
身份和引用关系的网络、设备或持久控制对象，`data` 是可替换的量测、曲线样本、场景、事件、
工况或假设行，`struct` 是零行或单行配置。必须使用该项的 `schemaRef`；同名
`measurement` 或 `fault` 不能跨门面复用 schema。

静态潮流的最小参数表：

```text
pf_para = with_columns(
    alias(exact, line_model),
    alias(bus_phase, result),
    para
);
```

多结果使用逗号分隔字符串，并按同一顺序绑定：

```text
pf_para = with_columns(
    alias("bus_phase,branch_flow,summary", result),
    para
);

[voltage, branch, summary] = ds_radial_pf(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage,
    pf_para
);
```

`result` 的数量、顺序和左值数量必须一致。单个结果可使用 `value = ...` 或
`[value] = ...`；多个结果必须用方括号。

## 4. QSTS 使用 33 个固定研究参数，可选第 34 个策略表

完整网络的 20 个参数之后依次为：

```text
solution, load_shape, shape_assignment, storage_controller,
switch_control, tcc_curve, fuse, recloser, relay,
monitor, energy_meter, fault, para
```

没有配置的子系统仍需传入一张零行 DataFrame。导入所得的空 `spectrum` 可在示例中作为
通用空表占位，但有真实 Spectrum 时应选择另一张确定为空的表，避免把频谱误当成控制表。

需要 AOE 自定义控制策略时，在上述 33 个参数之后追加第 34 个 `strategy` DataFrame。
该表零行表示不启用；非空时每行一个策略来源，本地行用 `strategy_dir`（非空安全相对
目录）和可选的 `strategy_root`（缺省为进程当前工作目录），远程行用 `strategy_url`
（HTTPS，需 `aoe-strategy-remote` + `PSA_AOE_ALLOW_REMOTE=1`）；每行只能选择一种来源。
另有可选的 `enabled`（默认 `true`）和多行时必需的 `strategy_id`（非空唯一；单行可省略或为 null）。
启用时还要求
`solution.control_mode` 为 `TIME`、`STATIC` 或 `EVENT`。非空 `fault` 和
`execution_trace` 可以与策略同时使用；故障候选不可用时保护优先，策略命令以
`strategy_audit` 为准，轨迹记录原生控制与保护动作。
目录内的 `manifest.json` 使用单一 schema `psa.aoe.strategy.bundle` / `schema_version=1`，按有序 `models`
加载多个模型文件，`case` 可选。多来源时点别名和 AOE 模型 ID 必须在整个研究内唯一，
跨策略可写目标冲突以 `aoe_strategy_ownership_conflict` 拒绝。需要包身份时请求
`strategy_source` 收据表；远程来源只输出脱敏 origin。

```text
strategy = select(
    alias("sparrowzz/dss/strategies/low_voltage_cap", strategy_dir),
    para
);

// 完整 34 参数调用与侧车请求见 aoe_low_voltage_cap_qsts.rss
```

`enabled` 省略即启用；需要显式布尔列时，RSS 没有布尔字面量，可用
`alias(gt(1.0, 0.0), enabled)`（`true`）或 `alias(gt(0.0, 1.0), enabled)`（`false`）。
策略包格式、调用根和错误族见 [AOE 自定义控制策略](aoe_custom_strategy.md)；可运行示例为
[`../basic/aoe_low_voltage_cap_qsts.rss`](../basic/aoe_low_voltage_cap_qsts.rss)。

参考 [`../basic/4bus_daily_qsts.rss`](../basic/4bus_daily_qsts.rss)。该案例的曲线在时步起点
`0/3600/7200 s` 采样，Solution 结果在时步结束时刻 `3600/7200/10800 s` 输出。

## 5. 只请求任务所需结果

常用结果选择：

| 需求 | `result` |
|---|---|
| OpenDSS 母线相电压对照 | `bus_phase` |
| 支路电流、功率和损耗 | `branch_flow` |
| 电源端口功率 | `source_flow` |
| 收敛、迭代和总损耗 | `summary` |
| QSTS Monitor | `monitor` 或 `monitor_save` |
| QSTS 电量计 | `energy_meter`、`meter_loss_breakdown` |
| QSTS 跨步设备状态 | `storage_state`、`storage_controller_state`、`switch_control_state`、`fuse_state`、`recloser_state`、`relay_state`、`fault_state` |
| QSTS AOE 策略审计 | `strategy_summary`、`strategy_step`、`strategy_audit`、`strategy_source`（前三个仅策略启用时；收据无启用策略时为空表） |
| DSS 执行计划证据 | `execution_trace`、`diagnostics`、`events` |
| 谐波母线结果 | `bus_voltage` |
| 故障和故障支路电流 | `fault,branch_flow` |
| 暂态电压和收敛 | `bus_voltage,solver_trace` |
| 暂态故障与保护动作 | `branch_current,event,fault_state,protection_state,device_protection_connection` |
| 暂态 DER/电机/Generator | `pvsystem_state,storage_state,motor_state,generator_state,frt_state,device_state` |
| 暂态 V13 Monitor | `monitor`（须使用 30 或 35 参数入口） |
| 暂态 V14 GFM 与孤岛分类 | `gfm_state,island_status`（须提供完整初始化交接） |
| 混合研究阶段与状态 | `<index>.<result>`、`study_status` |

输出变量名不能与随后仍作为裸标识符使用的枚举值同名。例如参数中使用
`alias(bus_phase, result)` 时，把输出命名为 `voltage` 或 `qsts_voltage`，避免形成意外
依赖或循环。

## 6. 暂态输入和输出检查

显式 V12 兼容入口为 29 个参数：20 张网络表，随后依次是
`timeline,event,tcc_curve,fuse,recloser,relay,fault,spec,para`。`timeline` 必须非空且
`time_s` 严格递增；其他研究表没有配置时仍传零行 DataFrame。不要交换 `event` 与 `fault`：
前者描述明确时刻的操作，后者描述带 on/off 生命周期的保护故障对象。

V13 在这 29 项之后追加第 30 个 `monitor` 表；V14 再按顺序追加
`handoff_bus_phase,handoff_storage_state,handoff_control_state,prelude_island_status,dynamic_handoff`，
共 35 项。V14 交接必须由受支持的 Snapshot/GFM 前序生成且身份匹配，不能用随意空表占位。
V13 的 `monitor` 对 PVSystem/Storage/VCCS terminal 1 的 mode 0/1/3 及 Fault terminal 1 的 mode 0 生成长表，
VCCS 和普通 Line/Transformer 还接纳 VI mode 16/32/48 及 residual；
不能据此假定存在完整 OpenDSS Monitor 缓冲区生命周期。
原样 `Examples/VCCS/DG_Prot_Fdr.dss` 已完成 9600 步、12 个 Monitor 和真实整端 Voltage Relay 动作的完整验收，
范围及近零序电流比较策略见[发布记录](../rssbundle/docs/history/publication-2026-12.md#vccs-protection-publication)。

V12 的 15 张基础暂态结果使用 `time_s,sequence`；内部故障、保护、控制和 FRT 边界可能在外部
时间轴之间插入行。同一时间的动作前后状态靠 `sequence` 区分。验收至少同时检查
`solver_trace.converged`、`event.applied/reason`、保护终态和 `device_protection_connection`，
不能只看最终母线电压。

V13 `monitor` 沿用 QSTS Monitor 的 `time` 和表计/设备/端子/相/通道键，不带 `sequence`；
它只在外部时点（排除初始点）投影同刻最小 `sequence` 的设备状态，目标须有与实际端口相数对应的可投影动态状态。V14 `gfm_state` 使用
`time_s` 和 owner 身份，`island_status` 使用 `epoch,step,island`，扩展表按各自 schema 连接。

已有 DSS Dynamic 入口时优先运行已验证 bundle：

```bash
tensoreval --result-dir /tmp/dynamic-results \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
```

函数调用省略 `para.result` 时只返回 `bus_voltage`；转换器生成的 RSS/bundle 默认请求
15 张基础结果，有 V13 Monitor 定义时为 16 张，有 V14 交接时为 18 张。V14 使用
`psa_gfm_approx_v1`，不能将其电气模型称为 OpenDSS 内置 GFM 的完整复现。
完整输入、输出和 fail-closed 条件见
[tensoreval 暂态参考](tensoreval_cli_reference.md#5-暂态仿真的三种入口)。

混合研究要先保留源阶段：Snapshot 可续接 Direct、FaultStudy 或 Harmonic，FaultStudy 可续接
Harmonic；其他跨模式组合仍失败关闭。路径入口用 `ds_dss_study_sequence(path, selector_or_para)`，
受管入口使用 `project_dss_study_sequence` 产生的 48 张表并调用 `ds_study_sequence`。
结果需写 `1.fault_result` 这样的阶段限定名，索引必须按源顺序非递减；初始化专用阶段
不发布电气结果。`study_status` 必须显式请求，不能把成功的前序阶段当成失败研究的部分交付。

## 7. 生成脚本的最小语法检查

代码生成 Agent 在运行前必须逐项确认：

- 顶层只写 `NAME = RHS;`、`[NAME1, NAME2] = RHS;` 或以 `{ ... };` 为右值的具名声明；
- 最大依赖层 DataFrame 声明的结果绑定就是输出，不需要额外的输出语句；
- 禁止在末尾追加 `summary;`、`voltage;` 或其他裸变量表达式；
- `para.result` 请求的结果数量和顺序必须与左侧绑定的数量和顺序完全一致；
- 标量只能作为后续声明消费的中间节点，不能留在最大依赖层作为最终输出；
- 模型由脚本读取时使用 `import_dss`；模型由 `--input` 注入时直接引用绑定名，不重复导入。

## 8. 运行并检查

```bash
tensoreval --df path/to/case.rss
tensoreval --df --verbose --result-dir results path/to/case.rss
```

`--result-dir` 默认写 CSV；结果含 List/Struct 等嵌套列时必须增加
`--output-format parquet`，否则落盘失败。需要保留 dtype 的多表注入也优先使用 Parquet。

验收至少检查：

1. 进程退出码为 0；
2. 输出变量名和 DataFrame 数量与脚本声明一致；
3. 结果行数覆盖全部预期时点、设备、母线和相；
4. `summary` 显示收敛；
5. 电压单位为 V、电流为 A、功率为 W/var；
6. 与 OpenDSS 对照时按稳定键连接，不依赖行顺序；
7. 比较复数实部/虚部，并记录每类量的容差。

## 9. 生成脚本时的禁止推断

- 不从函数名或参数名猜测 `model/data/struct`；读取 `study_facades.json`。
- 不把同名参数当成同一 schema；状态估计与故障定位的 `measurement`、短路与恢复的
  `fault` 都有不同合同。
- 不从 OpenDSS 属性名直接猜测 DataFrame 列名；查 schema 参考。
- 不交换 `import_dss` 返回位置或完整网络参数位置。
- 不省略 QSTS 的空子系统参数。
- 不把 AOE `strategy` 表插到 `para` 之前；它只能是第 34 个参数。
- 不在未启用策略时请求 `strategy_summary`、`strategy_step` 或 `strategy_audit`；
  `strategy_source` 是例外，无启用策略时返回空表。
- 不把 `import_dss` 当成 OpenDSS 命令解释器。
- 不假设所有网络都能使用 Radial。
- 不假设角度单位统一；静态 `bus_phase.v_ang` 为 rad，谐波角度为 degree。
- 不使用结果表的当前行顺序作为业务身份。
- 不把测试的 `1e-3` 容差推广为所有网络的通用验收标准。
- 不把有界 RMS/phasor 暂态称为 EMT 或完整 OpenDSS Dynamic Mode。
- 不按 `time_s` 单列去重暂态输出；同刻的不同 `sequence` 表示确定的动作前后边界。
