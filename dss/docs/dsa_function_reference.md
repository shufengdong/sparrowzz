# DSA 函数参考

本页是 PSA 分析函数与 RSS 门面的共享参考，实际可调用范围还取决于目标程序的功能集合。普通脚本见 [tensoreval](tensoreval.md)，外部控制见 [HIL](tensoreval-hil.md)；HELICS 按其[角色与输入合同](tensoreval-helics.md)组织联合研究。

本参考对应 `tensoreval --dataframe` 当前公开的 RSDss DSA 分派。所有函数都
需要 `with_dsa`；Normal（`current_injection`）与 Newton 的静态潮流、QSTS 和状态估计
还需要 Native 稀疏后端（MUMPS 或 Intel MKL）。

## 阅读规则

- `arity` 是顶层调用的参数总数，包含末尾的 DataFrame 参数，不包含左值数量；
- `network[20]` 始终表示第 1 节的固定顺序，不能省略中间位置；
- 完整形式中，第 1–6 张网络表必须能通过各自解析器，位置 7–20 的零行表表示该设备族
  未配置；
- `para?` 表示整个参数可省略，`para` 表示必须传入一张表，但该表可以为零行；
- `returns` 中的顺序由 `para.result` 决定；DSS plan 的第二参数也可直接使用结果字符串；
  两者都没有时使用该函数的默认结果；
- 入口名按 ASCII 大小写不敏感规则匹配，结果名转为小写后精确匹配；
- 本参考给出函数级契约，所有输入列、类型、默认值和结果列以
  [DataFrame schema 参考](dataframe_schema_reference.md)及机器目录为准。

DataFrame 研究门面的参数分类与 schema 映射以
[`catalog/study_facades.json`](catalog/study_facades.json) 为权威合同。
[`catalog/functions.json`](catalog/functions.json) 仍负责函数分派和 arity，
[`catalog/dataframes.json`](catalog/dataframes.json) 仍负责具体表结构。机器字段格式见
[`catalog/README.md`](catalog/README.md)。调用方必须读取 facade 中逐参数的 `inputKind` 和
`schemaRef`，禁止根据参数名推断；`required=true` 表示该位置必须
传一张 DataFrame，允许零行时也不能省略位置。

通用 `ds_pf` / `ds_qsts`、固定 Radial/Newton、WLS/MNMR/MCE、网络动态/电机动态分别是独立门面。用户明确选择算法后，
生成器禁止把函数名规范化为同族的另一个函数。

## 直接调用与受管目录边界

2026-12-09 审计发现的机器合同缺口已在本轮修复：`catalog/functions.json` 登记通用
`ds_qsts` 的 33/34 参数，`catalog/study_facades.json` 登记 `id=qsts`、`family=qsts`，
与固定 QSTS 共用完整输入、结果投影和结果条件。两种固定 QSTS 与固定静态门面均声明
`ignoredParameters={"para":["algorithm"]}`。

`catalog/dataframes.json` 的通用、execution 与 sequence 参数卡已同步
`algorithm=normal/current_injection/radial/newton`、`caseInsensitive=true`；算法解析去除首尾
空白并忽略 ASCII 大小写。DSS `solver` 已登记 `normal/radial/newton`，忽略 ASCII 大小写但
不去除首尾空白；参数卡缺省为省略字段，不能自动填 `newton`，以保留无 `solver` 时的算法继承与默认 Normal 路由。
固定 normal/radial 路由的冲突校验及矩阵路由语义见[执行计划](#dss-execution-plan)。

目录驱动 Agent、ZJUDSS、参数卡和受管投影仍须服从实际加载的 catalog。消费端本轮同步了
目录 fixture、参数归一化、通用 QSTS 策略绑定与冻结/轨迹处理、固定门面参数隐藏及 Agent v5 知识资源。
运行中的旧 snapshot 不热更新；使用匹配 binary 和资源树重启服务后才会加载新合同，既有运行保留冻结身份。
机器目录验证结果为33个 DSA 函数、20个门面、208个 bundle、0个完整性诊断，98项 Python 测试通过；
这不替代新 binary/snapshot 的服务启动、真实方法和发布验收。

AOE 自定义控制策略通过 `ds_qsts` / `ds_radial_qsts` / `ds_newton_raphson_qsts` 的可选第 34 个
`strategy` DataFrame 接入，不新增 `ds_*_aoe_strategy` 函数名；旧 33 参数调用保持原行为。
不要把策略 CSV 拼进 `para`。当前边界、Rust 入口和示例见
[`aoe_custom_strategy.md`](aoe_custom_strategy.md)；目录合同由
`catalog/functions.json`、`catalog/study_facades.json` 和对应测试约束。

| 函数组 | arity | 默认结果 | 返回数量 |
|---|---:|---|---|
| `import_dss/import_dss_url/import_bmopf/import_bmopf_url` | 1 | 不适用 | 固定 21 |
| `import_dss_execution/import_dss_execution_url` | 1 | 不适用 | 固定 35 |
| `ds_dss_execution_plan` | 1 或 2 | `bus_phase` | 由结果字符串或 `para.result` 决定；`para.solver` 选择固定 Normal/辐射状或矩阵执行路径 |
| `ds_execution_plan` | 40 | `bus_phase` | 由 `para.result` 决定；只用于受管投影 |
| `ds_dss_dynamic_plan` | 2 或 3 | `bus_voltage` | 由结果字符串或 `para.result` 决定 |
| `ds_pf` | 21 | `bus_voltage` | 由 `para.result` 决定；`para.algorithm` 选择 Normal/辐射状/Newton |
| `ds_radial_pf/ds_newton_raphson_pf` | 21；兼容 6–11 | `bus_voltage` | 由 `para.result` 决定 |
| `ds_qsts/ds_radial_qsts/ds_newton_raphson_qsts` | 34；兼容 33 | `bus_voltage` | 由 `para.result` 决定；可选策略侧车 |
| `ds_harmonic_study` | 22；兼容 8/14 | `bus_voltage` | 由 `para.result` 决定 |
| `ds_harmonic_execution_plan` | 58 | `bus_voltage` | 由 `para.result` 决定 |
| `ds_fault_study` | 22；兼容 8/13 | `fault` | 由 `para.result` 决定 |
| `ds_wls_se/ds_mnmr_se/ds_mce_se` | 22；兼容 11/12 | 不适用 | 固定 1 |
| `ds_monte_carlo` | 23 | `voltage_statistics` | 由 `para.result` 决定 |
| `ds_restore` | 22；兼容 9 | `switches` | 由 `para.result` 决定 |
| `ds_protection_coordination` | 9 | `operations` | 由 `para.result` 决定 |
| `ds_fault_location` | 24 | 不适用 | 固定 1 |
| `ds_network_dynamics` | V12：29；V13：30；V14：35 | `bus_voltage` | 由 `para.result` 决定 |
| `ds_motor_dynamics` | 28 | `motor_state` | 由 `para.result` 决定 |
| `ds_dss_fault_study/ds_dss_harmonic_plan/ds_dss_auto_add/ds_dss_relcalc` | 2 或 3 | 见第 4 节 | 由结果字符串或 `para.result` 决定 |
| `ds_dss_study_sequence` | 2 或 3 | 每阶段默认结果 | 由结果字符串或 `para.result` 决定 |
| `ds_study_sequence` | 48 | 每阶段默认结果 | 由 selector 或 `sequence_request` 决定 |

## 1. 完整网络参数顺序

所有“完整网络形式”固定使用以下 20 个位置：

| 位置 | 名称 | 空表是否允许 |
|---:|---|---|
| 1 | `bus` | 否 |
| 2 | `line` | 允许无线路的小模型 |
| 3 | `linecode` | 与线路引用一致 |
| 4 | `load` | 是 |
| 5 | `transformer` | 是 |
| 6 | `voltage_source` | 取决于分析 |
| 7 | `motor` | 是 |
| 8 | `transformer_winding` | 是 |
| 9 | `transformer_impedance` | 是 |
| 10 | `current_source` | 是 |
| 11 | `generator` | 是 |
| 12 | `ibr` | 是 |
| 13 | `switch` | 是 |
| 14 | `shunt` | 是 |
| 15 | `capacitor` | 是 |
| 16 | `reactor` | 是 |
| 17 | `spectrum` | 是 |
| 18 | `control_profile` | 是 |
| 19 | `xy_curve` | 是 |
| 20 | `storage` | 是 |

位置 1–6 始终按必需表解析；位置 7–20 的零行表转为 `None`。非空表会进入对应 PSA
解析器，不能用任意非空表充当占位符。

这 20 个固定位置在 facade 合同中全部分类为 `model`，并逐项展开为 `frames.bus` 到
`frames.storage`，不会保留为不可判定的 `network[20]` 占位。

## 2. 导入函数

### `import_dss` / `import_dss_url`

```text
[20 network frames, para] = import_dss("model.dss");
[20 network frames, para] = import_dss_url("https://.../model.dss");
```

固定一个参数并返回 21 张表，顺序为上节 20 张网络表加 `para`。文件/URL 后缀必须是
`.dss`。使用 `DssImportProfile::StaticPowerFlow`；本地 DSS source 可以解析相对 include
文件树，URL 形式只下载单个 source。当前导入结果的 `storage` 固定为空表，`para` 至少
包含 `base_frequency_hz`。

### `import_bmopf` / `import_bmopf_url`

调用与返回顺序相同，后缀必须是 `.json`。

### `import_dss_execution` / `import_dss_execution_url`

```text
[20 network frames,
 solution, load_shape, shape_assignment, storage_controller,
 switch_control, tcc_curve, fuse, recloser, relay,
 monitor, energy_meter, fault, para,
 diagnostics, events] = import_dss_execution("run.dss");
```

固定一个参数并返回 35 张表。输入必须是 PSA ExecutionStudy 支持的单 `Solve` 命令流；
前 33 张表与 QSTS 的固定参数顺序完全相同，其中第 20 位 `storage` 来自执行研究表。
`diagnostics` 保留成功导入时的非致命诊断，`events` 保留 include 展开后的全局命令顺序。
前者列为 `category,severity,code,target,message`；后者列为 `sequence,source,line,kind,verb,
arguments,target_class,target_name,parameters`，其中 `parameters` 是 JSON 字符串。
URL 形式仍只下载一个 source，不能解析远程目录中的相对 include 文件。

### 导入期 `project_dss_*` 投影入口

下列函数各固定接收一个本地 DSS source 路径，执行导入及必要的交接物化，将源生命周期转成
受管门面的固定表位置；它们不是普通潮流函数的别名。`diagnostic` 行只作导入审计。

| 入口 | 返回表数与去向 |
|---|---|
| `project_dss_static_model` | 21；完整网络 20 表及 `para` |
| `project_dss_execution_plan` / `project_dss_snapshot_execution_plan` / `project_dss_requested_execution_plan` | 40；与 `ds_execution_plan` 的固定位置一致 |
| `project_dss_fault_study` | 23；完整网络 20 表、`fault,para,diagnostic`，前 22 表用于 `ds_fault_study` |
| `project_dss_dynamic_plan` | 普通路径 31，GFM V14 交接路径 36；详见第 12 节 |
| `project_dss_harmonic_plan` | 59；前 58 表用于 `ds_harmonic_execution_plan`，末表为 `diagnostic` |
| `project_dss_study_sequence` | 48；与 `ds_study_sequence` 的固定位置一致，含末尾 `diagnostic` |

具体位置必须按 `case_projections.json.projectorOutputs` 与目标 facade 映射，不按数量猜测
资源角色。执行计划的 40 表中含自己的 `diagnostic` 位置；不能统一套用“删除最后诊断表”。

`project_dss_execution_plan` 要求源中已有 Solve。另两个入口均要求无 Solve、唯一 Circuit
且依赖完整的模型，并在导入会话末尾追加一次调用方的裸 Solve：
`project_dss_snapshot_execution_plan` 校验单步 Snapshot；
`project_dss_requested_execution_plan` 继承原 Mode、Number、步长及控制调度，对应 CLI
`--study execution`。它们均不改写原始文件，也不将 Snapshot 的 Number 解释成时序计算。
三者共用 40 表 ABI，分别对应 `dss_execution`、`dss_snapshot_execution`、
`dss_requested_execution` profile；入口和 profile 身份必须匹配。
转换器如何选择静态或执行计划路径，见[研究类型选择](dss_to_rss.md#study-selection)。

此外，`aoe-strategy` 下的 `aoe_workflow`、`ds_pf_batch` 和 `ds_aoe_snapshot` 由整表分派器
直接注册，不在本页 33 个 DSA 名称和 20 个受管门面的统计内。签名、输入输出和数值边界见
[原生工作流参考](native_workflow_reference.md)，不能从前缀推断已存在受管投影。

## 3. 静态潮流

### 推荐完整形式

```text
[results...] = ds_pf(network_1, ..., network_20, para);
[results...] = ds_radial_pf(network_1, ..., network_20, para);
[results...] = ds_newton_raphson_pf(network_1, ..., network_20, para);
```

三个入口的完整形式都固定 21 个参数。通用 `ds_pf` 根据 `para.algorithm` 选择数值算法：
`normal` 与 `current_injection` 同义，均为 Normal 电流注入法；`radial` 为辐射状前推回代法；
`newton` 为完整 Newton。字段缺失、零行或首行 null 时默认 Normal。字符串会去除首尾空白并
按 ASCII 大小写不敏感规则匹配，例如 ` Normal `、`RADIAL` 和 `Newton` 均有效；空字符串、
未知值和非字符串会被通用入口拒绝。Normal 与 Newton 都需要 Native 稀疏后端
（`with_dsa_mumps` 或 `with_dsa_mkl`），辐射状算法不需要该后端。

`ds_radial_pf` 固定前推回代法，`ds_newton_raphson_pf` 固定完整 Newton，均忽略
`para.algorithm`，即使它与函数名冲突也不能切换算法。已登记门面的参数卡须读取
`ignoredParameters` 隐藏字段并保留输入值；见[目录说明](catalog/README.md#门面忽略参数study_facades-version-2)
及[受管目录边界](#直接调用与受管目录边界)。
默认结果为 `bus_voltage`。`para.result` 支持：

```text
bus_voltage, bus_phase, load_state, generator_state, branch_flow, source_flow,
transformer_winding_flow, conductor_flow, regulator_state,
capacitor_state, reactor_state, ibr_state, gfm_state,
violations, summary
```

仅固定 `ds_radial_pf` / `ds_newton_raphson_pf` 兼容短形式接受 6–11 个参数；`ds_pf` 只接受完整 21 参数：

```text
bus, line, linecode, load, transformer, voltage_source,
[generator, shunt, capacitor, storage, para]
```

短形式无法表达完整设备集合，新脚本应使用完整形式。

## 4. QSTS

```text
[results...] = ds_qsts(
    network_1, ..., network_20,
    solution, load_shape, shape_assignment, storage_controller,
    switch_control, tcc_curve, fuse, recloser, relay,
    monitor, energy_meter, fault, para
);
```

`ds_qsts`、`ds_radial_qsts` 和 `ds_newton_raphson_qsts` 使用相同的前 33 个参数，
并同样可选第 34 个 `strategy` 表。通用 `ds_qsts` 缺省 Normal，`para.algorithm` 的合法值、
归一化和后端要求与 `ds_pf` 相同；固定两种 QSTS 分别使用辐射状/完整 Newton，忽略冲突的
`para.algorithm`。三者共用结果投影、`execution_trace`、故障输入和 AOE group 策略能力，
保留下面的 fault/trace 组合限制。受管生成限制见[受管目录边界](#直接调用与受管目录边界)。
位置 21–33 固定为：

| 位置 | 表 |
|---:|---|
| 21 | `solution` |
| 22 | `load_shape` |
| 23 | `shape_assignment` |
| 24 | `storage_controller` |
| 25 | `switch_control` |
| 26 | `tcc_curve` |
| 27 | `fuse` |
| 28 | `recloser` |
| 29 | `relay` |
| 30 | `monitor` |
| 31 | `energy_meter` |
| 32 | `fault` |
| 33 | `para` |

除 `solution` 和 `para` 外，零行表表示未配置该子系统。`fault` 非空时自动选择带故障和
保护量测的 QSTS 入口。默认结果为 `bus_voltage`。支持结果：

QSTS 扩展输入的分类依据是解析器消费方式：`solution` 与 `para` 各表示一个配置对象，属于
`struct`；`load_shape`、`tcc_curve` 和 `fault` 是曲线采样或工况行，属于 `data`；
`shape_assignment`、`storage_controller`、`switch_control`、`fuse`、`recloser`、`relay`、
`monitor`、`energy_meter` 都保存稳定身份或对设备/曲线的持久引用，属于 `model`。

```text
bus_voltage, bus_phase, load_state, generator_state, branch_flow, source_flow,
transformer_winding_flow, conductor_flow, regulator_state,
capacitor_state, reactor_state, ibr_state, gfm_state,
violations, summary, storage_state, storage_controller_state,
switch_control_state, fuse_state, recloser_state, relay_state,
fault_state, monitor, monitor_save, energy_meter, meter_loss_breakdown,
reliability, meter_zone, meter_phase_voltage, meter_save, load_duration,
execution_trace
```

启用第 34 个 AOE 策略表时，还可以请求 `strategy_summary`、`strategy_step` 和
`strategy_audit`；另有按需请求的 `strategy_source` 加载收据，无启用策略时为空表。
这四张表不属于原生逐时步结果，见本节末尾的 AOE 策略参数说明。

逐时步结果自动追加 `time`、`load_multiplier` 和 `generation_multiplier` 三列。

`transformer_winding_flow` 的旧 `v_re/v_im/i_re/i_im` 保留各路径的兼容坐标，
明确的物理线圈电压和电流由 `coil_v_re/coil_v_im/coil_i_re/coil_i_im` 给出，单位 V/A。
四个新列均为可空 Float64，目前 AutoTrans 返回 null；不能以旧列填补未知线圈量。
端子监测与损耗读取实际端口量，Monitor mode 8/10 优先取线圈量并保留既有兼容回退。
完整坐标合同见 [PSA 绕组观测说明](../../../psa/docs/PSA_IMPORT_AND_RELEASE.md#transformer-observation-contract)，
机器 schema 见 [`dataframes.json`](catalog/dataframes.json) 的 `result_frames.transformer_winding_flow`；
QSTS 与 execution 结果通过继承添加元数据，不另行定义线圈列。

潮流表、`summary` 以及七张 typed state 表都是逐时步结果。typed state 表直接对应 PSA
当前的 `TimeSeriesStepResult`：

| 结果名 | 内容 |
|---|---|
| `generator_state` | 发电机逐相 P/Q、电压、电流、无功上下限、控制模式及限幅状态 |
| `storage_state` | 储能 SOC、能量及受限后的实际 P/Q |
| `storage_controller_state` | 控制模式、目标、死区、群组请求/实际有功及锁定状态 |
| `switch_control_state` | 被控端子、逐相状态、量测条件和待执行动作 |
| `fuse_state` | 逐相熔断状态、电流、动作时间和到期时刻 |
| `recloser_state` | 操作序号、快/慢曲线、电流、锁定及待执行动作 |
| `relay_state` | Relay 类型对应的电流、电压、方向、距离、TD21 与多次重合闸状态 |
| `fault_state` | 各输入故障的投退、清除、相别及最近故障电流状态 |

保护状态表中的 `phases` 与 `phase_states` 是位置对应的 `list<str>`。没有配置某个
子系统时，相应结果是保留固定列结构的零行表。
未启用策略的 33 参数入口在 `fault` 非空时不接受 `execution_trace`；带故障轨迹应使用
下面的 DSS execution-plan 入口。启用 AOE 策略后，`fault` 和 `execution_trace` 可以
同时使用，见下一节。

#### AOE 策略参数（可选第 34 个）

`ds_qsts` / `ds_radial_qsts` / `ds_newton_raphson_qsts` 的完整形式额外接受第 34 个 `strategy`
DataFrame；完整调用必须给出这一位置（可为零行），旧 33 参数调用保持原行为。策略表每行
选择一个本地 `strategy_dir` 或远程 `strategy_url`，本地可用 `strategy_root` 指定共享根；
可选 `enabled` 和多行时必需的 `strategy_id`。一个包可按 manifest 的 `models` 数组加载
多个 AOE 模型文件，`case` 可选。多行时点别名和 AOE 模型 ID 必须在整个研究内唯一。
启用时必须
显式设置 `control_mode` 为 `TIME`、`STATIC` 或 `EVENT`。非空 `fault` 和
`execution_trace` 可与策略同时请求；故障候选不可用时保护优先，策略扫描跳过并取消
旧解挂起命令，审计记录 `canceled`/`reason=fault`。`strategy_summary` /
`strategy_step` / `strategy_audit` 只在启用且 `para.result` 请求时出现；
`strategy_source` 收据显式请求时出现，无启用策略时为零行表。
详见 [`aoe_custom_strategy.md`](aoe_custom_strategy.md)。

### DSS execution plan

```text
voltage = ds_dss_execution_plan("run.dss");
voltage = ds_dss_execution_plan("run.dss", "bus_phase");
[results...] = ds_dss_execution_plan("run.dss", para);
[results...] = ds_dss_execution_plan("https://example.test/run.dss", para);
```

入口根据字符串自动识别本地路径、`file:` URI 或 HTTPS URL，并按顺序执行一个或多个
`Solve`，在 epoch 之间延续 PSA 已声明的 Storage、控制、保护、计量和
设备状态。第二个参数可省略、传一张 `para` 表，或直接传一个逗号分隔的结果字符串。
省略时默认返回 `bus_phase`；字符串形式直接选择结果且不改变求解参数。`para.result`
接受上面的全部 QSTS 结果，并额外接受
`diagnostics`、`events`、`island_status` 和 `solve_attempt`。后两项只适用于矩阵执行路径，
分别记录连通分量的权威结果和求解尝试；辐射状路径请求它们会失败。逐 epoch 结果带 `epoch_index`、`solve_event_sequence`；
`execution_trace` 是覆盖全部 `Solve` 的全局轨迹，也支持 fault-aware 执行计划。
计划入口的诊断表也带 epoch 标识；全局事件表把每条事件映射到对应 epoch，最后一个
`Solve` 之后尚未执行的 trailing events 的 epoch 列为空。

常规电气表默认仅输出末态。需要全部电气时步时，在传入的单行参数表上设置
`result_steps="all"`；省略或 `"final"` 均保留默认行为。例如：

```text
all_para = with_columns(alias("all", result_steps), para);
voltage = ds_dss_execution_plan("run.dss", all_para);
```

受管入口 `ds_execution_plan` 使用同一参数。该值严格接受小写 `all` 或 `final`，
同时控制求解投影和结果累积，普通流式与权威缓存路径一致；不改变求解步数、控制时钟或
求解器选择，也不把 Monitor、计量、事件、诊断及求解尝试的专属累积/审计合同改成末态表。

普通 Snapshot/QSTS 中，`Monitor mode=3` 可监测既有三相 `IndMach012` 的 terminal 1，输出
22 个原生名称通道；通道通过 `channel/value/validity/origin` 长表交付，不改变表结构。
电气状态取自已接受的端子量，三种潮流算法共用下列通道含义：

| 通道 | 普通 Snapshot/QSTS 的含义 |
|---|---|
| `Frequency` | 输入 Slip 设置的初始机械速度对应频率，不随已解 Slip 强制重算 |
| `Slip` | 当前工作点的固定滑差或从已接受端子量观测的可变滑差 |
| `Theta (deg)`、`E1`、`Pshaft`、`dSpeed (deg/sec)`、`dTheta (deg)` | 尚未动态初始化的机械／暂态量，保持原生初始零值 |
| 转子电流、损耗、轴功率、功率因数、效率 | 从同一已接受工作点派生；未定义值标记 `NaN/unmodeled` |

这项能力不改变 Dynamic 的 `motor_state` 和 Monitor 准入范围。
Snapshot 的补充数值参考来自原生显式 `SampleAll`，不代表自动样本数或时间戳等价。
原生 Snapshot 物理时钟不随时间步长推进；故障、保护和续算检查点使用物理时刻，
既有结果行的交付标签独立保留，不能用标签提前触发定时事件；连续 Solve 或失败后恢复时，交付区间同样不计入物理时间的推进或回滚。

初始 `Open/Close` 后可继续声明无关对象和求解设置，只有实际 `Solve` 形成运行屏障。
目标必须先声明；动作后再改写同一目标的布局、Like等非 enabled 定义仍返回
`PSA.DSS.EXECUTION.STATE_REPLAY_ORDER_UNREPRESENTABLE`。执行计划按源位置处理启停与后写
enabled覆盖；单 `import_dss_execution` profile 仍拒绝独立 Enable/Disable 生命周期。
这些规则不扩展 Dynamic/Dynamics 的命令准入范围，详见[兼容矩阵](opendss_compatibility_matrix.md)。

`para.solver` 接受 `normal`、`radial` 或 `newton`（ASCII 大小写不敏感、不去除首尾空白，字段存在时要求
恰好一行、字符串且非 null）。`normal` 固定 Normal，`radial` 固定辐射状前推回代；若同时
传入不兼容的 `para.algorithm`，会以 `TENSOREVAL.DSS.EXECUTION.SOLVER_INVALID` 拒绝。
旧 `newton` 仍表示矩阵执行路由，允许 `algorithm=normal/current_injection/newton`，拒绝
`algorithm=radial`，不能把它等同于固定完整 Newton。

无 `solver` 时，显式 `algorithm=radial` 选择辐射状路由，其余走矩阵路由。调用方的
`algorithm` 优先于各 epoch 的 DSS `Algorithm`；调用方未指定时继承源设置，源也未指定时
默认 Normal。`solver=normal` 会固定 Normal，不继承源 Newton。`algorithm` 的值遵循
上面的通用潮流规则；`solver=auto`、`solver=newton_raphson` 无效。受管入口仍须遵循
[已加载目录的能力边界](#直接调用与受管目录边界)。
结果若不适用于所选执行路径，
以稳定诊断 `TENSOREVAL.DSS.EXECUTION.RESULT_UNAVAILABLE` 失败关闭。V4 受管案例不得调用
上述路径入口。`project_dss_execution_plan` 在导入阶段把完整计划投影为
40 张 DataFrame：20 张按 `epoch_index` 分组的模型表、12 张研究表、7 张有序生命周期表和
`para`。运行阶段统一使用 `ds_execution_plan` 和 profile `dss_execution`，求解器仍由
`para.solver` 冻结，不会按拓扑互换。投影保留 `solve_event_sequence`、continuation state、mutation、
Monitor/保护/计量/故障状态、trace、diagnostics 和 events。事件来源使用稳定的 `source:N`
身份，已物化文件参数会被替换为 `<materialized-resource>`，运行时无需也不得恢复服务器路径。

`ds_harmonic_execution_plan` 的 58 个输入由基础网络 20 表、研究 12 表、显式频率轴、频谱、
Monitor、计划 Struct、20 张按 `snapshot_index` 分组的 Solve 快照模型表、快照索引和 `para`
组成。`frequency_order:f64` 保留非整数值；`Run_Scan` 的 1.083333333、1.166666667 等频点
会被实际执行。Harmonic/HarmonicT 的基波初始化和 Solve 间 mutation 通过快照表无损保留。
该门面的七类结果使用独立的 `result_frames.harmonic_execution_*` closed schema，不复用静态
`ds_harmonic_study` schema。所有结果固定以 `frequency_order`、`frequency_hz`、`step_index`、
`time_s` 作为尾部身份列；`harmonic:u32` 可空，仅非整数频点为 null。整数 Harmonic/HarmonicT
同样填写 `frequency_order = harmonic as f64`，因此不同执行 family 不会改变列集合或顺序。

### DSS 原生 FaultStudy、Harmonic、AutoAdd、RelCalc 和 Dynamic

这些入口接收本地 `.dss` 路径和参数 DataFrame 或结果选择字符串；bundle 生成脚本可在两者
之间增加 `source_root`。
字符串形式采用各入口的求解默认值及其原生 DSS 设置继承规则；FaultStudy 和 Dynamic
在未传参数表时使用 `line_model=exact`。DataFrame 形式由 `para.result` 选择结果，并允许设置
通用潮流参数。结果名按逗号顺序与左侧解构位置一一对应；未知名、重复名、错误参数数目
或无法执行的 DSS 生命周期都会失败，不返回部分表。

```text
fault_result = ds_dss_fault_study("run.dss", "fault_result");

[bus_voltage, branch_flow, conductor_flow, bus_sequence, branch_sequence, monitor]
    = ds_dss_harmonic_plan("run.dss", "bus_voltage,branch_flow,conductor_flow,bus_sequence,branch_sequence,monitor");

[ranking, selection, final_voltage, summary]
    = ds_dss_auto_add("run.dss", auto_add_para);

[meter, section, branch, bus]
    = ds_dss_relcalc("run.dss", "meter,section,branch,bus");

[bus_voltage, event, solver_trace, device_state]
    = ds_dss_dynamic_plan("run.dss", "bus_voltage,event,solver_trace,device_state");
```

| 函数 | DSS 生命周期 | 默认结果 | 全部可选结果 |
|---|---|---|---|
| `ds_dss_fault_study` | 有界 `FaultStudy` | `fault_result` | `fault_result` |
| `ds_dss_harmonic_plan` | `Harmonic` / `HarmonicT` | `bus_voltage` | `bus_voltage,branch_flow,conductor_flow,bus_sequence,branch_sequence,monitor,monitor_save` |
| `ds_dss_auto_add` | 有界 `AutoAdd` | `ranking` | `ranking,selection,final_voltage,summary` |
| `ds_dss_relcalc` | Snapshot 后的有界 `RelCalc` | `meter` | `meter,section,branch,bus` |
| `ds_dss_dynamic_plan` | 可选 Snapshot 初始化后的有界 `Dynamic/Dynamics` | `bus_voltage` | 普通路径可选 V13 的 16 项；有界 GFM Snapshot 交接路径可选 V14 的 18 项 |

`ds_dss_dynamic_plan(path, para_or_results)` 读取本地入口；三参数形式
`ds_dss_dynamic_plan(path, source_root, para_or_results)` 为 bundle 限定依赖根。第一个参数必须是
本地字符串路径；最后一个参数必须是结果字符串或具名 DataFrame。直接运行
`tensoreval run.dss` 时，自动分类为 Dynamic 后，无可物化的动态 Monitor 定义时请求 V12 的
15张表，存在符合准入要求且可物化的动态Monitor定义时请求V13的16张表，有界GFM Snapshot交接路径请求V14的
18 张表。在 RSS 中调用函数时只返回结果字符串或 `para.result` 指定的表，缺省为
`bus_voltage`；普通路径可显式选择 `monitor`，即使它为固定 schema 的零行表。命令行模式、落盘文件和退出码见
[tensoreval 命令行参考](tensoreval_cli_reference.md)。它把继承的
`h/step/stepsize`、`number`、`hour` 和 `sec/seconds` 降为一条严格等间隔 timeline，多个
Dynamic `Solve` 必须使用同一步长且时钟连续。`MaxIterations`、`MaxControlIter` 和
`Tolerance` 进入 PSA 求解参数；省略 `para` 时固定使用 `line_model=exact`。运行期有界 `New Fault`
及该身份的 `enabled` 编辑或 Enable/Disable，以及只有单个目标参数的 Line/Switch Open/Close，
在 Solve 屏障后下放为下一实际动态样本的事件。故障启停只引用此前运行期创建的身份；DSS的
Open/Close不接纳额外端子／导体参数，Line表示第一端全部导体，Switch表示整开关拓扑动作。
未映射设置、其他对象编辑／启停、未验证的VCCS保护/失电/孤岛、用户DLL和EMT仍以稳定诊断拒绝。Generator Model=1的
Time域四则标量 `DynamicEq/DynOut` 已接纳，要求唯一显式绑定及速度偏差／转角两个有序输出；
其他设备的自定义方程仍拒绝。Generator电气Monitor mode 0/1/16/17使用真实接受态；绑定自定义程序时才支持mode 3，仅读取变量和导数，
不重新执行方程。字段、单位和范围见[Generator表达式合同](../../../psa/docs/opendss_electromechanical_transient.md#generator-dynamic-expression)。
显式 RMS VCCS 支持真实一相或规范三相端口、
六状态及 terminal 1 的 mode 0/1/3/16/32/48 和 VI residual；三相整端单次 Voltage Relay 可断开。
原样 DG_Prot_Fdr 已完成 9600 步全轨迹验收；无 Snapshot 时以 CalcV 的 SERIESONLY 网络冻结初值和首预测阶段电压，
正式动态仍用 Exact；有 Snapshot 时保持收敛交接。保护在预测求解后动作，同拍校正积分清除六状态。
显式 `para.tol` 进入动态网络耦合，源显式 `Tolerance` 仍优先。DSS动态入口及投影器优先读取
非 null 的 `para.max_network_iterations`，缺列或 null 时再读 `para.max_iter`，正整数预算只能提高默认40轮；
源码仍可进一步提高。直接 `ds_network_dynamics` 使用显式 `spec`，不能只改普通 `para.max_iter`。

显式 `waveform_dynamics` 与 `rms_dynamics` 互斥，通过严格 JSON 的公共
`VoltageControlledWaveformDynamics` 选择两条 PWL、IIR 和截断窗口平方 RMS 波形模型。
当前只接纳单个波形设备、相标签 1/2/3 的单相端口和强外部参考，不混用 Independent；
DSS bp1/bp2 同引用的共享游标、多波形设备、三相波形、波形保护、失电/孤岛/短路/谐波组合显式拒绝，
typed 独立数组允许同值。内部两阶段采样与插值以 `Irms*BaseCurr` 跟随实际端电压角注入相量网络，
不直接注入 `Iwave`，也不表示 EMT。真实端口继续供 Monitor 0/1/3 及既有 VI 投影使用。
`device_state.vccs_states` 的波形六项为 `Vwave,Iwave,Irms,Ipeak,BP1out,Hout`；
仅出现波形模型时追加可选 `vccs_model`（`rms`/`waveform`），RMS-only 的列集和列序不变。
两个动态字段为空时保留旧稳态和 serde；40 表入口、30 张动态输入位置及 29/30/35 参数不变。
原样 HWDyn 保留 Snapshot 后 125 步、`0.002 s`、内部 `10000 Hz` 和 4 个 Monitor，
Fault 的正 `OnTime=0.1 s` 首次投入采样为 `t=0.10000000000000007 s`；
18,974 项固定 `1e-3` 全轨迹检查通过，最大归一化误差 `7.0263270667e-8`，默认原生参考也通过。
30 输入/16 结果四模式逐字节一致，原样案例已发布，见 [rssbundle 记录](../rssbundle/docs/history/publication-2026-12.md#vccs-waveform-publication)。
参数、资源限制及范围见[电源输入合同](dataframe_schema_reference.md#voltage_source-与-current_source)。

路径入口与受管门面的权威映射位于
[`catalog/case_projections.json`](catalog/case_projections.json)。bundle manifest schema v2
引用 profile 并提供有序 `source → target → binding` 结果映射；最终 `managed.rss` 只调用
DataFrame 门面，禁止包含 DSS 路径、URL、`source_root` 或导入函数。profile 的
`projectorOutputs` 完整描述导入阶段返回的每一张表；`facade_input.targetInput` 才会注入门面，
`diagnostic` 只保存为导入诊断资源。调用方禁止使用 `take(22/58/29)` 等硬编码截断。

Harmonic/HarmonicT 的每张非空结果表都含 `step_index:UInt32,time_s:Float64`；含
`harmonic` 的表还含 `frequency_hz:Float64`。角度单位为度，电压为 V，电流为 A，功率
为 W/var，`thd` 为百分比。各结果主体列如下：

| 结果 | 主体列与顺序 |
|---|---|
| `bus_voltage` | `bus,phase,harmonic,voltage_mag,voltage_angle,thd` |
| `branch_flow` | `kind,element,terminal,bus,phase,harmonic,voltage_re,voltage_im,voltage_mag,voltage_angle,current_re,current_im,current_mag,current_angle,p,q` |
| `conductor_flow` | 与潮流 `conductor_flow` 相同，另含 `harmonic,frequency_hz`；内部屏蔽导体的端电压可为空 |
| `bus_sequence` | `bus,harmonic,sequence,voltage_re,voltage_im,voltage_mag,voltage_angle`，`sequence` 为 `zero/positive/negative` |
| `branch_sequence` | `kind,element,terminal,bus,harmonic,sequence` 加与 `branch_flow` 相同的数值列；序功率为 `3·Vseq·conj(Iseq)` |
| `monitor` | `monitor,frequency_hz,harmonic,mode,element,terminal,phase,channel,value`；未配置 Monitor 时返回固定 schema 零行表 |

AutoAdd 只接受 PSA 已限定的单次、辐射状、固定额定值候选搜索。结果按 `score` 升序，分数
相同按源候选顺序排列：

| 结果 | 列与语义 |
|---|---|
| `ranking` | `rank,candidate,kind,bus,converged,p_loss_w,voltage_penalty,unserved_power_w,score,improvement,selected` |
| `selection` | `selected_bus:String,added_device:String`；选中时一行，否则固定 schema 零行 |
| `final_voltage` | `bus,v_mag,v_ang`；V 和弧度；为加入所选设备后的辐射状潮流，未选中时为原网络 |
| `summary` | 单行 `baseline_score,selected,final_score`；未选中时 `final_score=baseline_score` |

RelCalc 只接受 PSA 已限定的互不重叠辐射状 EnergyMeter 区域、显式客户数据和受支持保护
分段。`meter` 每表计一行；`section` 按表计及源顺序分段；`branch` 按区域辐射状顺序；
`bus` 按表计和区域顺序。`*_h` 为小时：

| 结果 | 列与顺序 |
|---|---|
| `meter` | `meter,restore,total_customers,saifi,saifi_kw,saidi_h,caidi_h,customer_interruptions` |
| `section` | `meter,section,ocp_device_type,customers,branches,total_customers,sequence_index,average_repair_time_h,fault_rate_x_repair_h,sum_branch_fault_rates` |
| `branch` | `meter,branch_class,branch,from_terminal,section,lambda,accumulated_lambda,repair_hours,customers,total_customers` |
| `bus` | `meter,bus,section,interruptions,interruption_duration_h,total_customers,customer_duration_h` |

这三个入口只读取本地文件，不提供 URL 变体。它们不会把 Harmonic、AutoAdd 或 RelCalc
与普通 QSTS 自动拆分或串联；混合生命周期应由上层显式编排。

### 有序 study sequence（`ds_dss_study_sequence` / `ds_study_sequence`）

`ds_dss_study_sequence(path, [source_root], selector_or_para)` 接收本地 `.dss` 路径；
`ds_study_sequence` 接收投影后的 48 张路径无关 DataFrame。两者共用同一套有序阶段合同：

- selector 语法为 `<index>.<result>`，例如
  `study_status,0.bus_phase,1.fault_result,2.bus_voltage`；
- 阶段索引在 selector 中必须非递减；重复、未限定、未知、缺失阶段或逆序选择都会失败；
- 所有阶段先完整执行，任一阶段失败时不返回部分表；
- `study_status` 只在显式请求时返回，可使用任意合法阶段索引；
- 未提供 selector 时，每个产生结果的阶段按源顺序返回一个默认结果；
- `para` 必需 `line_model=exact`，还可选 `solver`、`algorithm`、`max_iter`、`max_control_iter`、`tol`；
- 公开 `para.solver` 接受 `normal|radial|newton`（ASCII 大小写不敏感），路由与冲突校验
  同上面的 execution plan；`normal` 映射底层固定 Normal，`radial` 映射固定辐射状，
  旧 `newton` 仍映射底层 Auto，允许显式 Normal/Newton；
- 无 `solver` 且 `algorithm=radial` 时走辐射状；其它情况由显式 `algorithm`、各阶段 DSS
  源设置、Normal 默认值依次选择。底层 API 的显式 Newton 仍固定完整 Newton；
- `solver=auto`、`solver=newton_raphson` 无效；受管消费端须遵循
  [已加载目录的能力边界](#直接调用与受管目录边界)；
- 受管调用用 `sequence_request` 的
  `study_index:u64`、`result:str` 行表达同一选择，同一阶段的多行请求多个结果；
  空请求为每个结果阶段选择一个默认结果。

受管门面的 `sequence_request`、投影器输出和 schema 以
[`catalog/study_facades.json`](catalog/study_facades.json) 与
[`catalog/case_projections.json`](catalog/case_projections.json) 为准；完整的
`dss_study_sequence_v1` profile 说明见
[`catalog/README.md`](catalog/README.md#有序研究序列-v1)。

## 5. 谐波

### 完整形式

```text
[results...] = ds_harmonic_study(
    network_1, ..., network_20,
    monitor, para
);
```

固定 22 个参数。默认结果为 `bus_voltage`。支持结果：

```text
bus_voltage, branch_flow, conductor_flow,
bus_sequence, branch_sequence, monitor, monitor_save
```

兼容形式：

- 8 参数：六张基础网络表、`spectrum`、`para`；
- 14 参数：六张基础网络表、`generator, ibr, shunt, capacitor, storage, spectrum, monitor, para`。

`para` 必须满足谐波 spec，常用列为 `h_max`、`line_model` 和 `result`。

## 6. 故障计算

### 完整形式

```text
[results...] = ds_fault_study(
    network_1, ..., network_20,
    fault, para
);
```

固定 22 个参数。默认结果为 `fault`；可请求 `fault,branch_flow`。

兼容形式：

- 8 参数：六张基础网络表、`fault`、`para`；
- 13 参数：六张基础网络表、`generator, ibr, shunt, capacitor, storage, fault, para`。

## 7. 状态估计

```text
result = ds_wls_se(network_1, ..., network_20, measurement, para);
result = ds_mnmr_se(network_1, ..., network_20, measurement, para);
result = ds_mce_se(network_1, ..., network_20, measurement, para);
```

完整形式固定 22 个参数，并返回单张结果表。兼容形式接受：

- 11 参数：六张基础网络表、`generator, shunt, capacitor, storage, measurement`；
- 12 参数：上述参数再加 `para`。

这里的 `measurement` 是状态估计量测表，必需列和按 `type` 变化的位置列见
[状态估计 measurement](dataframe_schema_reference.md#状态估计-measurement)。它不是第 11 节
故障定位使用的相量列表表。返回列固定为 `bus,v_mag,v_ang`。

## 8. Monte Carlo

```text
[results...] = ds_monte_carlo(
    network_1, ..., network_20,
    spec, multipliers, para
);
```

固定 23 个参数，不接受非空独立 `storage` 表。`spec` 必须恰好一行：

- `mode`：`m1`、`global`、`m1_replay` 或 `global_replay`，默认 `m1`；
- `solver`：`radial`、`newton` 或 `newton_raphson`，默认 `radial`；
- 随机模式可配置 `n_scenarios, seed, mean, std, v_min, v_max`；
- replay 模式从 `multipliers` 读取确定性样本；随机模式要求 `multipliers` 为空。

默认结果为 `voltage_statistics`。支持：

```text
voltage_statistics, scenario_voltage, scenario_load_power, summary
```

`spec` 必须恰好一行；四种 mode 对 `multipliers` 的空表/列要求不同，详见
[Monte Carlo spec 与 multipliers](dataframe_schema_reference.md#monte-carlo-spec-与-multipliers)。
四张结果的固定列见 [Monte Carlo 结果 schema](dataframe_schema_reference.md#monte-carlo)。

## 9. 恢复重构

```text
[results...] = ds_restore(
    network_1, ..., network_20,
    fault, para
);
```

完整形式固定 22 个参数，要求 `switch` 非空，并拒绝当前恢复算法不消费的其他非空可选
设备表。兼容 9 参数形式为：

```text
bus, line, linecode, load, transformer, voltage_source,
switch, fault, para
```

这里的 `fault` 不是短路 `frames.fault`。恢复解析器只读取每行 `name:str`，将其解释为故障
隔离后必须保持断开的开关身份；机器合同引用
`analysis_inputs.restore_fault`。它属于可替换的故障隔离工况 `data`。

默认结果为 `switches`。支持 `switches, restored_loads, bus_voltage, objective`。
四张结果的固定列见[恢复重构结果 schema](dataframe_schema_reference.md#恢复重构)。

## 10. 保护配合审计

```text
[results...] = ds_protection_coordination(
    tcc_curve, fuse, recloser, relay,
    fault_case, current_sample, pair, observed_action, para
);
```

固定 9 个参数。该入口消费给定的故障电流/动作证据，不执行网络故障求解。默认结果为
`operations`。支持：

```text
operations, selectivity, minimum_margins,
misoperations, uncovered, action_diagnostics
```

`fault_case/current_sample/pair/observed_action/para` 的列、引用关系和默认值见
[保护配合输入](dataframe_schema_reference.md#保护配合输入)；六张结果的固定列见
[保护配合结果 schema](dataframe_schema_reference.md#保护配合)。零行 `observed_action` 表示没有
现场动作证据；零行 `pair` 允许只计算设备动作表。

分类上，`fuse/recloser/relay` 是有身份、曲线引用和动作目标的保护 `model`；`tcc_curve`
保存电流—时间采样值，属于 `data`；`fault_case/current_sample/pair/observed_action` 都是本次
审计可替换的工况或证据行，属于 `data`；`para` 是 `struct`。

## 11. 故障定位

```text
result = ds_fault_location(
    network_1, ..., network_20,
    measurement, hypothesis_switch, hypothesis_line, para
);
```

固定 24 个参数，返回单张结果表。当前不接受非空独立 `storage` 表。候选表可为空，表示
不启用对应候选类型。

这里的 `measurement` 使用逐相复电流/电压列表，和状态估计量测表完全不同。精确列、协方差
顺序、假设表约束及输出列见[故障定位输入](dataframe_schema_reference.md#故障定位输入)与
[故障定位结果](dataframe_schema_reference.md#故障定位)。

## 12. 网络动态与兼容入口

选择规则如下：已有 DSS Dynamic/Dynamics 命令流时用 `ds_dss_dynamic_plan`；已经有类型化网络、
timeline、事件和保护表时用 `ds_network_dynamics`；`ds_motor_dynamics` 只用于兼容旧脚本。三个
入口均由 `tensoreval --df` 执行，直接 `.dss/.rssbundle` 的命令行行为见
[tensoreval 暂态参考](tensoreval_cli_reference.md#5-暂态仿真的三种入口)。

不需要 GFM Snapshot 交接时，V13 DataFrame 门面为：

```text
[results...] = ds_network_dynamics(
    network_1, ..., network_20,
    timeline, event, tcc_curve, fuse, recloser, relay, fault, spec, para, monitor
);
```

V13 固定 30 个参数，在 V12 的 29 个位置末尾追加 `monitor` model 表；运行时继续接受旧的
29 参数 V12 调用并返回原有 15 类结果，不要求旧脚本升级。`timeline` 必需且不能是零行；
`event`、四张保护表、`fault`、`spec`、`para` 和 `monitor` 可使用对应 schema 的零行表。
第 20 位 `storage` 可非空。`event` 描述明确时刻的操作，
`fault` 描述带投退生命周期的保护故障对象，两者位置和 schema 不可交换。默认返回
`bus_voltage`。V13 前 15 项与 V12 完全同序，统一采用 PSA V12 的
`time_s,sequence,...` 长表契约。内部事件边界可能在外部 timeline 之间产生额外时点；同刻多行
用 `sequence` 确定动作前后顺序；第 16 项 `monitor` 使用 `result_frames.qsts_monitor`。
新生成的 V13 managed bundle 与原生入口一样保留完整 16 项；既有有序选择 V12 前 15 项的历史包继续兼容。

V14 使用同一个函数名，在 V13 的 30 个位置末尾追加完整的五表交接组：

```text
[results...] = ds_network_dynamics(
    network_1, ..., network_20,
    timeline, event, tcc_curve, fuse, recloser, relay, fault, spec, para, monitor,
    handoff_bus_phase, handoff_storage_state, handoff_control_state,
    prelude_island_status, dynamic_handoff
);
```

固定 35 参数，不能只传其中一部分，也不存在 `ds_network_dynamics_v14` 别名。交接表由
`project_dss_dynamic_plan` 从有界 GFM Snapshot 前奏物化；`para.line_model` 必须显式为
`exact`。入口核查完整 schema、所有者、检查点、行数和模型来源，旧交接数据或伪造占位表
会失败。当前 35 表消费端要求 `owner_class=Storage`；导入器识别 PVSystem 的
GFM 激活元数据不表示 V14 已支持 PVSystem 所有者的端到端交接。V14 保留 V13 前 16 项，再追加 `gfm_state,island_status`，默认仍只返回
`bus_voltage`。GFM 结果记录 `psa_gfm_approx_v1` 及 `numerical_parity=false`，不表示与
OpenDSS 内建 GFM 动态数值完全一致。V12/V13 不接受这两个 V14 结果名。

`project_dss_dynamic_plan(path)` 是一个参数的导入期投影入口：普通路径返回 V13 输入
30 表加 `diagnostic`（共 31 表），有界 GFM 路径返回 V14 输入 35 表加 `diagnostic`
（共 36 表）。`diagnostic` 只存档，不传给 `ds_network_dynamics`；不得硬编码截取 29 表。
输入列、事件种类、默认值和结果表见
[网络动态 V12/V13 及 V14 输入与结果](dataframe_schema_reference.md#网络动态-v12v13-输入与结果)。

原有电机兼容入口继续可用：

```text
[results...] = ds_motor_dynamics(
    network_1, ..., network_20,
    timeline, event, tcc_curve, fuse, recloser, relay, spec, para
);
```

固定 28 个参数，当前不接受非空独立 `storage` 表。默认结果为 `motor_state`；支持
`bus_voltage, motor_state, event`。新脚本需要 Storage、Generator、PV、保护连接审计或
完整动态结果时应使用 `ds_network_dynamics`。

`timeline/event/spec` 的条件列和默认值见
[电机网络动态输入](dataframe_schema_reference.md#电机网络动态)。三张结果的固定列见
[电机网络动态结果](dataframe_schema_reference.md#电机网络动态)。`event` 输入可为空；
`timeline` 必须至少能形成有效且严格递增的求解时间序列。

## 13. `para.result` 契约

带结果选择的入口统一遵循：

- `para` 有 `result` 列时必须恰好一行；
- `result` 必须是非 null 字符串；
- 多个结果以逗号分隔，按给定顺序返回；
- 名称匹配转为小写；
- 整个字符串为空或只有空白时选择默认结果；非空列表中的空项、未知名称和重复名称均报错；
- 左值数量必须与实际返回结果数量一致。

```text
para2 = with_columns(
    alias("bus_phase,summary", result),
    para
);
[voltage, summary] = ds_radial_pf(..., para2);
```

`para.base_frequency_hz` 若存在，必须可转换为 `Float64`、非 null、有限且大于零。

## 14. 空表、错误和后端边界

- 固定位置必须始终解析为 DataFrame，可引用变量或嵌套单表调用。可选设备没有数据时传零行表，不能删除参数；
- 解析失败、未知结果、返回数量不匹配、求解失败和不可用后端都通过 RSDss
  `OperationFailed` 或更具体的表达式错误返回，`tensoreval --df` 以非零状态退出；
- 完整网络中的非空可选表会被实际解析。若某分析明确拒绝该设备族，必须把对应位置改为
  零行表；不能传任意一行占位数据；
- Newton、状态估计和恢复重构在没有相应稀疏/优化后端时不会自动退化为 Radial；
- URL 导入遵守下载大小和超时边界，且 DSS URL 入口不递归获取远程相对 include；
- `import_dss*` 和 `import_dss_execution*` 的返回数量固定，左值必须完整绑定；分析函数的
  多结果左值数量必须与 `para.result` 解析后的名称数量完全一致。

## 2026-12-10 季节报告设置的Snapshot范围

DSS SeasonRating／SeasonSignal仅接纳无StorageController、无EnergyMeter的单步Snapshot，设置跨Clear保留。
活动信号必须绑定已存在XYCurve，原生季节过载CSV不生成；不改变现有DataFrame门面的season_shape／rating_seasons语义。
SeasonTarget年度涉及储能即时动作与调压延时动作的共同队列及取消语义，完整轨迹未通过门禁，继续拒绝。
基础案例发布和年度停止依据见[本轮证据](../rssbundle/docs/evidence/candidate-followup.md#season-base)。
