# 原生 AOE 工作流与物理快照参考

本页属于同进程工作流与候选物理快照参考，使用入口见 [tensoreval](tensoreval.md)。同一完整 RSS 的外部同步执行见 [HIL](tensoreval-hil.md)，跨 federate 的联邦协同见 [HELICS](tensoreval-helics.md)。

本页记录当前 `tensoreval --df` 整表分派中的直接调用接口，用于已有策略案例的同进程业务计算、
物理验证与事务推进。`aoe_workflow`、`ds_pf_batch`、`ds_aoe_snapshot` 要求 `aoe-strategy`；
Normal/Newton 物理求解另需 Native 稀疏后端。构建命令见 [CLI 参考](tensoreval_cli_reference.md#1-构建能力)。

`aoe-strategy` 只启用接口，不自动提供所有优化后端。模型含 MILP 时还需
`eig-aoe/milp_highs-static`（或按部署选择 dynamic/CBC）；含 NLP 时需相应 Ipopt 后端。
例如同时包含配网 MUMPS 潮流与 HiGHS MILP 的构建为：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy,eig-aoe/milp_highs-static \
  --bin tensoreval
```

需要 Ipopt/MUMPS 的优化模型可启用 `eig-aoe/mumps-static`，其同时启用 HiGHS 和 NLP。
物理潮流的 MUMPS feature 与 AOE 优化后端分别配置；缺少后端时会报告
`SolverBackendUnavailable`，不能把接口已注册或一次纯算术模型成功解释为 MILP 已可运行。

这些接口与 `--study snapshot` 的 DSS 转换路由、QSTS 第 34 个 `strategy` 参数分别有自己的合同。
当前它们未登记为 `study_facades.json` 受管门面；不能仅凭直接调用可用就生成受管参数卡或
rssbundle profile。本文不扩展现有机器目录版本，也不把 CLI 静态检查记作独立数值验收。

同一完整 RSS 可以由 `tensoreval-hil --df` 执行。增加 `--hil-config` 后，指定研究中的同步 AOE 在 PLCC 运行，
工作流和快照函数仍返回原有命令、扫描与真实求解器结果，后处理无需改成 HIL 专用格式。
控制器和通信信息可保留在独立配置文件中，见 [HIL 使用说明](tensoreval-hil.md)。

## 1. 本地输入与多结果整理

```text
inputs = import_df("path/to/inputs.csv");
spec = import_df("path/to/spec.parquet");
[out_inputs, out_spec] = collect_frames(inputs, spec);
```

`import_df(path)` 固定一个参数，返回一张 DataFrame，复用 CLI 的本地文件读取器：
CSV、Parquet，以及可转换成单张表的 `.xls/.xlsx`。路径相对进程当前工作目录，不相对 RSS 文件；
失败时返回执行错误。解析出的 dtype 仍须满足消费者要求，CSV 不会自动补齐嵌套列或复杂 schema。

`collect_frames(frame...)` 按实参顺序返回各张表，不做 join、concat、求解或格式转换。
左侧绑定数量须与返回表数一致；通常用于把多条工作流的最终结果整理为同层终端输出。
这两个接口不要求 `aoe-strategy`。受管脚本应消费宿主注入的表，不能借本地文件导入绕过资源合同。

## 2. `aoe_workflow(inputs, spec)`

```text
[commands, audit, solvers] = aoe_workflow(inputs, spec);
```

固定两个 DataFrame 参数，固定返回三张表。每行 `inputs` 是一个请求；在同一次调用中复用
`WorkflowSession`。它执行 AOE 模型及其工作流扫描，本身不调用配电网潮流；需要电气验证时
将命令交给批量物理快照，或使用第 4 节的事务接口。

| 输入 | 列 | 要求 |
|---|---|---|
| `inputs` | `request_id` | 非空、唯一 String |
| `inputs` | 配置选中的输入列 | 有限数值或 Boolean；Boolean 转为 0/1 |
| 单行 `spec` | `model_csv` | String；模型 CSV 路径，相对进程工作目录；旁置同名 `.points.json` |
| 单行 `spec` | `input_columns` | 可省略或 null；逗号分隔输入列名，缺省为空列表 |
| 单行 `spec` | `max_scans` | 缺省 10000，整数，范围 1～100000 |
| 单行 `spec` | `workflow` | 缺省 1，Boolean 或精确 0/1 |

`.points.json` 的 `outputs` 决定输出命令名。输入列不得与声明命令同名；每个请求必须产生
完整、有限的命令集合。模型读取、扫描或输出校验失败时整次调用失败，不发布成功前缀。

| 返回表 | 内容 |
|---|---|
| `commands` | 原输入列加各个命令列，命令为 Float64 |
| `audit` | `request_id,model_csv,inputs_json,response_json,model_sha256,points_sha256` |
| `solvers` | `request_id,model_csv,scan_index,now_ms,action_index,status,objective,wall_time_ms,variables,constraints,nonzeros` |

`audit` 保存实际执行模型及点表身份；`solvers` 逐次记录真实优化求解，不用命令值代替优化证据。
该 `.points.json` 合同不同于 QSTS 策略包的点绑定 CSV，不能互换。

## 3. `ds_pf_batch`：命令绑定后的独立物理快照

```text
[summary, bus_phase, branch_flow, source_flow, load_state,
 generator_state, transformer_winding_flow, port_audit] = ds_pf_batch(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage,
    snapshots, bindings, para
);
```

固定 23 个参数：20 张网络表，加 `snapshots,bindings,para`。固定返回上列八张表，不通过
`para.result` 改变返回数量。每个请求从原网络独立 clone，再应用该行绑定并求解；
前一个请求的设备状态不会自动传给下一行。它不是 QSTS，也不替调用方推进储能或业务状态。

`snapshots` 非空，每行含非空且唯一的 String `request_id` 及绑定引用的数据列。
`bindings` 的列如下：

| 列 | 含义 |
|---|---|
| `table,element,column,source` | 必需 String；目标表、唯一设备、目标列及 snapshots 中的源列 |
| `request_id` | 可省略或 null；空值、空字符串、`*` 应用于所有请求，其余只匹配同名请求 |
| `index` | 缺省 -1；-1 写标量或广播数值列表，非负整数写数值列表的指定位置 |
| `scale,offset` | 缺省 1、0；数值映射为 `source * scale + offset`，String/Boolean 不允许非平凡缩放 |

母线以 `id`、其他表以 `name` 查目标，名称比较忽略 ASCII 大小写并允许匹配带类前缀的设备名。
同一请求内重复或重叠目标拒绝；列表索引、整数、Boolean、非有限值和转换后 null 均检查。
Boolean 接受布尔值或数值 0/1；String 不允许相索引；当前列表绑定只支持数值列表。
若 `enabled` 列缺失，可先建立全 true 列再写入目标。

`para.batch_method` 精确接受小写 `normal`、`radial`、`newton`，缺省 `normal`。
此列不是 CLI 的 `--solver`，不接受 `newton-raphson`；其余潮流参数按相应门面处理。
其中 `normal` 分支调用通用潮流，仍可读取 `para.algorithm`；`radial/newton` 分支调用
各自固定算法门面，不能只看 batch_method 名字推断通用分支的实际算法。
对标 OpenDSS 时显式设置 `line_model=exact`。`batch_voltage_base_v` 缺省 0；大于 0 才生成
非空的统一基准 `vmin_pu/vmax_pu`。多电压等级不能用这一标量替代逐母线基准。

七张电气表均追加 `request_id`。`summary` 另含 `hv_p_w,hv_q_var,vmin_v,vmax_v,vmin_pu,
vmax_pu,bus_count,line_count,network_sha256`；HV 功率按源端口功率总和取负号，电压范围统计
有限且大于零的相电压。`port_audit` 固定为
`request_id,table,element,column,source,index,requested_json,applied_json`。
`network_sha256` 标识原始网络表，逐请求施加值以端口审计为准。任一请求失败、不收敛或无带电电压时整次失败。

## 4. `ds_aoe_snapshot(inputs, spec)`：候选验证与状态提交

```text
[steps, passes, solvers, voltage, ports, initialization] = ds_aoe_snapshot(inputs, spec);
```

固定两个参数，返回六张表。`inputs` 非空：`request_id` 为非空唯一 String；`now_ms,dt_ms`
为有限、精确非负毫秒整数，最大为 `2^53-1`，时钟和步长另须满足驱动器的推进约束；
其他列为有限数值或 Boolean。`spec` 恰好一行，含 String `config_json`。
配置文件路径相对进程工作目录，配置内部文件引用相对 JSON 所在目录。

该接口按初始化、命令提议、真实物理候选、反馈、接受后提交的事务运行：候选重试不重复提交
跨步状态，失败不发布整次 RSDss 调用的成功前缀。它使用公共 `AoeSnapshotDriver` 与声明式
设备适配器，不按微网案例名编排业务。

配置 JSON 拒绝未知字段，主要字段为：

| 字段组 | 用途 |
|---|---|
| `templates,template_expression` | 以表达式整数结果选择 DSS 模板；模板含 `path` 和可选 `acquisition_root`，必须精确命中 |
| `points_json,models,commands,decision_alias` | 点表、AOE 模型文件、完整命令集合及提交决策别名 |
| `constants,initial_state,measurements` | 常量、初态及顺序计算的采样量 |
| `patches,bindings,reads` | 静态模型修改、候选设备绑定、真实物理结果读取 |
| `physical_expressions,candidate_expressions,state_updates` | 物理派生量、候选派生量，以及从同一旧状态计算并在 commit 时写入的新状态 |
| `candidate_guards,final_guards,initialization_guards` | 候选、结束和初始化校验；每个表达式必须得到精确 1 |
| `max_attempts,expected_initialization_solvers` | 候选尝试预算（缺省 20）与可选初始化求解次数要求 |
| `voltage_bases,para` | 显式逐母线电压基准和物理求解参数 |

每次物理候选独立复制模板、应用绑定，以 Newton 求解并读取真实端口和结果；线路模型缺省 exact，也接受显式 modified。
配置表达式不代替物理反馈。`bindings` 的 `expression/value` 恰好一个；`element="*"`
只用于静态 patches。`reads` 通过名称、过滤、相索引及 `one/sum/min/max/count` 聚合取值，
行数、缺失和条件不满足时的 `absent` 均按配置严格检查。完整字段、表达式顺序与适配细节见
[声明式快照接口](../../../mems/docs/aoe-snapshot.md)。

| 返回表 | 内容 |
|---|---|
| `steps` | 每个接受步一行；请求、时钟、尝试次数、命令、物理派生值、提交前后状态 |
| `passes` | 每模型每阶段的实际 `pass_json`，含模型、配置、点表身份 |
| `solvers` | 每次真实优化的状态、目标、时间、规模及模型/阶段/尝试身份 |
| `voltage` | 每个接受步的真实 `bus_phase`，追加 `request_id` |
| `ports` | 每次 trial 的实际设备绑定请求值与施加值，追加 `request_id,attempt` |
| `initialization` | 初始化阶段的模型扫描证据，是 passes 中初始化记录的独立输出 |

`steps/passes/solvers/ports/initialization` 由 JSON 行转表：数值列使用 Float64，结构化值
保留为 JSON String；无行时可能是零列空表，不能把它们当成既有 QSTS 固定结果 schema。
`voltage` 保留 PSA 列类型。文件导出仍遵循 [CLI 输出协议](tensoreval_cli_reference.md#3-输出协议)。

## 5. 可运行案例与证据

- [IEEE123 光储微网](../strategies/ieee123_microgrid_aoe/README.md)：薄启动器注入 inputs/spec，
  原生 RSS 用 `ds_aoe_snapshot` 完成候选、反馈和状态推进。
- [IEEE123 恢复重构](../strategies/ieee123_restoration_aoe/README.md)、
  [双层 ADMM](../strategies/decc_admm_aoe/README.md)、
  [IEEE33 随机优化](../strategies/ieee33_stochastic_aoe/README.md)：`aoe_workflow` 生成命令，
  `ds_pf_batch` 验证真实网络端口；以各案例的独立验收和状态管理边界为准。

根 RSS、策略案例、教学快照、HELICS 联邦及历史数值身份分别登记在
[示例入口目录](example_entrypoints.md)。重新生成入口索引不执行上述研究，也不刷新历史数值证据。
