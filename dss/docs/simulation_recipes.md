# tensoreval 仿真配方

本页提供单进程分析与本地策略的 RSS 配方，从[主指南](tensoreval.md)进入具体研究。
保护/外部控制与联邦协同分别见 [HIL](tensoreval-hil.md)和[HELICS](tensoreval-helics.md)，
工具选择见[总索引](README.md)。

配方以当前 `tensoreval --df` 和完整网络参数为准。先复制最接近需求的已验证案例，再替换
模型路径、研究表和结果选择。完整位置参数见 [DSA 函数参考](dsa_function_reference.md)，
列契约见 [DataFrame schema 参考](dataframe_schema_reference.md)。

如果输入是无 Solve 的完整 DSS 模型，先使用转换配方保留原始声明及控制：

```bash
tensoreval --dss-to-rss --study snapshot --check path/to/model.dss
tensoreval --dss-to-rss --study snapshot --mode bundle \
  --output /tmp/model.rssbundle path/to/model.dss
tensoreval --result-dir /tmp/model-results --output-format parquet /tmp/model.rssbundle
```

已有研究命令通常省略 `--study`；完整规则见[研究类型选择](dss_to_rss.md#study-selection)。
需要 AOE 规划、批量物理快照或接受后提交状态时，复用
[原生工作流与快照案例](native_workflow_reference.md#5-可运行案例与证据)，不要用逐行独立
潮流代替需要状态反馈的事务。

## 1. 固定辐射状静态潮流

```text
[
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage, para
] = import_dss("case/model.dss");

pf_para = with_columns(
    alias(exact, line_model),
    alias("bus_phase,branch_flow,summary", result),
    para
);

[voltage, branch, summary] = ds_radial_pf(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage, pf_para
);
```

使用 `bus_phase` 做 OpenDSS 对照；使用 `branch_flow` 查线路、变压器功率与损耗；只关心
收敛和系统总量时请求 `summary`。可运行版本见
[`../basic/ieee13_power_flow.rss`](../basic/ieee13_power_flow.rss)、
[`../basic/ieee34_power_flow.rss`](../basic/ieee34_power_flow.rss) 和
[`../basic/ieee123_power_flow.rss`](../basic/ieee123_power_flow.rss)。

## 2. Newton 潮流

保持上面的 21 个参数，使用固定完整 Newton 门面：

```text
[voltage, branch, summary] = ds_newton_raphson_pf(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage, pf_para
);
```

构建时启用 `with_dsa_mumps` 或 `with_dsa_mkl`。输入表和结果契约与 radial 版本相同，
因此同一份 RSS 数据准备可以复用。两种算法的迭代路径和收敛域不同，不应要求迭代次数完全
一致。

### Normal 与通用算法选择

复用上面的完整 21 参数调用，把函数名改为 `ds_pf` 即采用通用入口。省略 `algorithm` 时默认
Normal（电流注入法）；显式设置可使用 `with_columns(alias(normal, algorithm), pf_para)`。
`current_injection` 与 `normal` 同义，`radial` 选择辐射状前推回代，`newton` 选择完整 Newton；
四个值都会去除首尾空白并忽略 ASCII 大小写。Normal 与 Newton 需要 Native 稀疏后端
（MUMPS 或 MKL）。固定静态和固定 QSTS 门面忽略 `algorithm`。

保留 DSS 命令流时，execution/mixed sequence 的 `solver=normal` 固定 Normal，`solver=radial`
固定辐射状，并拒绝冲突算法；旧 `solver=newton` 为矩阵路由，可搭配 Normal/Newton。
无 `solver` 且 `algorithm=radial` 时走辐射状，其余按显式算法、源设置、Normal 默认值依次选择。
详见[函数参考](dsa_function_reference.md#dss-execution-plan)。本页示例可用于直接引擎调用，
目录驱动生成仍须遵循[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

## 3. Daily QSTS

直接调用时可将下面相同的 33 参数传给 `ds_qsts`，缺省 Normal，或通过
`para.algorithm=normal/current_injection/radial/newton` 选择算法；第 34 个策略表和结果投影规则
与固定入口相同。`ds_radial_qsts` / `ds_newton_raphson_qsts` 仍固定各自算法。

最小 QSTS 需要 `solution`、`load_shape` 和 `shape_assignment`；没有配置的其余研究表可用
任意已有零行表占位。以下模式取自可执行的
[`../basic/4bus_daily_qsts.rss`](../basic/4bus_daily_qsts.rss)：

```text
solution = select(
    alias("DAILY", mode),
    alias(3.0, number),
    alias(3600.0, step_size_s),
    alias("OFF", control_mode),
    para
);

s0 = select(alias("daily_load", name), alias(0.0, time_s),
            alias(0.5, p_multiplier), alias(0.5, q_multiplier), para);
s1 = select(alias("daily_load", name), alias(3600.0, time_s),
            alias(1.0, p_multiplier), alias(1.0, q_multiplier), para);
s2 = select(alias("daily_load", name), alias(7200.0, time_s),
            alias(1.5, p_multiplier), alias(1.5, q_multiplier), para);
load_shape = concat("vertical", s0, s1, s2);

shape_assignment = select(
    alias("LOAD", device_kind),
    alias("load1", device),
    alias("daily_load", daily),
    para
);

qsts_para = with_columns(alias(exact, line_model), alias(bus_phase, result), para);

[voltage] = ds_radial_qsts(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage,
    solution, load_shape, shape_assignment,
    spectrum, spectrum, spectrum, spectrum, spectrum, spectrum,
    spectrum, spectrum, spectrum, qsts_para
);
```

末尾九个 `spectrum` 都是零行占位，依次表示 `storage_controller, switch_control,
tcc_curve, fuse, recloser, relay, monitor, energy_meter, fault`。只在对应子系统缺省时复用空表；
一旦有配置，应把准确表放回其固定位置。QSTS 输出自动带 `time`, `load_multiplier`,
`generation_multiplier`。

将一条曲线绑定到模型中的所有负荷时，可以由 `load.name` 生成 assignment，而无需手工列出
对象名。完整案例见 [`../basic/ieee13_daily_qsts.rss`](../basic/ieee13_daily_qsts.rss)：

```text
shape_assignment = select(
    alias("LOAD", device_kind),
    alias(col(name), device),
    alias("daily_load", daily),
    load
);
```

## 4. 谐波

模型中没有可直接复用的频谱时，可以在 RSS 中建立长表，再聚合为列表：

```text
h1 = select(alias("src", name), alias(1, h), alias(100, mag_pct), alias(0, angle_deg), para);
h3 = select(alias("src", name), alias(3, h), alias(5, mag_pct), alias(30, angle_deg), para);
h5 = select(alias("src", name), alias(5, h), alias(3, mag_pct), alias(-20, angle_deg), para);
rows = concat("vertical", h1, h3, h5);
spectrum = aggregate(group_by(col(name)), col(h), col(mag_pct), col(angle_deg), rows);

voltage_source = with_columns(alias("src", spectrum), voltage_source);
harmonic_para = with_columns(
    alias(5, h_max),
    alias(exact, line_model),
    alias(bus_voltage, result),
    para
);

[harmonic_voltage] = ds_harmonic_study(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage,
    storage, harmonic_para
);
```

倒数第二个 `storage` 是空 `monitor` 占位。完整例子见
[`../basic/ieee13_harmonic.rss`](../basic/ieee13_harmonic.rss) 和
[`../basic/ieee34_harmonic.rss`](../basic/ieee34_harmonic.rss)。整网谐波应使用 release 构建。

## 5. 单相接地短路

从网络表取真实端子映射，避免硬编码不存在的相：

```text
selected = filter(
    cols(bus_to, terminal_map_to),
    cast(col(bus_to), i64) == 652,
    line
);

fault = select(
    alias("652", bus),
    alias(head(col(terminal_map_to), 1), terminal_map),
    alias(slg, kind),
    alias(0.1, zf),
    selected
);

fault_para = with_columns(alias(exact, line_model), alias("fault,branch_flow", result), para);
[fault_result, branch] = ds_fault_study(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage, fault, fault_para
);
```

可运行版本见 [`../basic/ieee13_short_circuit.rss`](../basic/ieee13_short_circuit.rss) 和
[`../basic/ieee34_short_circuit.rss`](../basic/ieee34_short_circuit.rss)。两相、两相接地和三相故障只
能在端子映射与 `kind` 一致时改写。

## 6. 储能与 StorageController QSTS

静态 `import_dss` 返回的第 20 位 storage 为空。储能研究的步骤是：

1. 从 CSV/数据库/上游 DataFrame 获得满足 storage schema 的表，或在 RSS 中构造；
2. 用该表替换完整网络第 20 位；
3. 构造 `storage_controller`，保持 `element_list` 和 `weights` 同长；
4. 在 QSTS 的第 24 位传入 controller；
5. 请求 `storage_state`, `branch_flow`, `summary` 或相关状态结果，检查 SOC 与功率限制。

StorageController 不能靠修改 `shape_assignment` 模拟。控制器会读取监视支路、目标带宽、
reserve 和 dispatch factor，并与储能状态共同决定实际功率。

## 7. 开关控制、保护与计量 QSTS

33 个研究参数中的表必须保持以下相对顺序：

```text
..., solution, load_shape, shape_assignment,
storage_controller, switch_control,
tcc_curve, fuse, recloser, relay,
monitor, energy_meter, fault, para
```

需要 AOE 自定义策略时，在 `para` 之后追加第 34 个 `strategy` 表；不能把策略表插到
`para` 之前，也不能用策略表替换任何研究表。启用策略时还必须满足
`solution.control_mode` 为 `TIME`、`STATIC` 或 `EVENT`。非空 `fault` 和
`execution_trace` 可与策略同时使用；故障期间保护优先，策略侧车记录取消/重咨询。
策略来源（本地目录、显式根或远程 URL）、
单一 manifest 和侧车结果见 [AOE 自定义控制策略](aoe_custom_strategy.md)。

`strategy_summary` 返回一行 `scan_count,skipped_count`；`strategy_step` 返回带
`row_kind=model|event|action` 的固定长表；`strategy_audit` 给出命令的请求、挂起、应用
和取消等生命周期。三者都必须在 `para.result` 中显式请求，且只在策略启用时可用。
需要核对包版本时另请求 `strategy_source`；无启用策略时该收据为空表。多来源的
`strategy_step` / `strategy_audit` 通过尾列 `strategy_id` 定位来源，不能仅按时步号去重。

带保护的研究建议同时请求：

```text
result = "bus_phase,branch_flow,monitor,energy_meter,reliability,summary"
```

保护曲线先独立检查 `npts/c_array/t_array`，再检查设备引用和 terminal，最后加入故障的
`on_time/off_time`。Recloser 的 `shots` 和 `reclose_intervals` 共同决定多次动作；其计数器
在连续 QSTS 时步间延续。

## 8. Monte Carlo replay

确定性回放用于复现实验和缩小随机故障：

```text
spec = select(
    alias(global_replay, mode),
    alias(radial, solver),
    para
);

mc_para = with_columns(alias("voltage_statistics,scenario_voltage,summary", result), para);
[stats, scenarios, summary] = ds_monte_carlo(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage,
    spec, multipliers, mc_para
);
```

`multipliers` 的精确 schema 取决于 `m1_replay` 或 `global_replay`。先从 PSA 对应测试复制
一组最小表，不要把 QSTS `load_shape` 直接当作 replay 输入。当前此入口拒绝非空独立
storage。

## 9. 网络暂态 V12/V13/V14

已有受支持的 OpenDSS Dynamic/Dynamics 入口时，先用严格转换检查，随后生成并运行 bundle：

```bash
tensoreval --dss-to-rss --check path/to/case.dss
tensoreval --dss-to-rss --mode bundle --output path/to/case.rssbundle path/to/case.dss
tensoreval --result-dir path/to/results path/to/case.rssbundle
```

只有模型定义、没有研究命令时，在前两条转换命令中增加 `--study dynamic`。`--check` 不写
输出；第三条命令运行后，目录中每个终端结果对应一个文件。默认 CSV 只适用于无嵌套列的结果；
有 List/Struct 列时给第三条命令增加 `--output-format parquet`。转换器默认请求 15 张基础结果；
有 V13 Monitor 定义时追加 `monitor`，有 V14 初始化交接时还追加 `gfm_state,island_status`，
分别为 16 和 18 张。RSS 函数调用省略 `result` 时只返回 `bus_voltage`。

显式 V13 DataFrame 入口可写成（`monitor` 是第 30 个位置）：

```text
dynamic_para = with_columns(
    alias("bus_voltage,solver_trace,event,protection_state,device_protection_connection", result),
    para
);

[voltage, trace, events, protection, connection] = ds_network_dynamics(
    bus, line, linecode, load, transformer, voltage_source,
    motor, transformer_winding, transformer_impedance, current_source,
    generator, ibr, switch, shunt, capacitor, reactor, spectrum,
    control_profile, xy_curve, storage,
    timeline, event, tcc_curve, fuse, recloser, relay, fault, spec, dynamic_para, monitor
);
```

前 20 张网络表和后 10 张研究表都不能省略；没有 Monitor 时该位置传零行表。旧 V12 的
29 参数形式仍兼容，不能请求 `monitor`。`timeline.time_s` 必须有限、非空并严格递增；没有配置的
`event/tcc_curve/fuse/recloser/relay/fault/spec/monitor` 传零行 DataFrame。故障或保护动作时同一
`time_s` 可能输出多个 `sequence`，结果连接键必须包含二者和设备身份列。

常用选择：电气稳定性用 `bus_voltage,branch_current,solver_trace`；保护动作加入
`event,fault_state,protection_state,device_protection_connection`；DER 和电机响应加入
`pvsystem_state,storage_state,motor_state,generator_state,frt_state,device_state`。

V13 `monitor` 接纳 PVSystem/Storage/VCCS terminal 1 的 mode 0/1/3 及 Fault terminal 1 的 mode 0，列类型与
[动态 schema](dataframe_schema_reference.md#网络动态-v12v13-输入与结果) 一致；
VCCS 和普通 Line/Transformer 的 VI mode 0/16/32/48 及 residual 也可物化为同一长表；
Transformer 中性回流与相残差分别输出。AutoTrans/Switch 的新增组合、Monitor action、显式采样、
指定缓冲区导出和运行期定义修改仍拒绝；不承诺原生缓冲区。`monitor` 输出使用
`time`（秒）与表计/设备/端子/相/通道键，没有 `sequence`；它在外部时点（排除初始点）
选同刻最小 `sequence` 的已接纳设备状态，不能替代完整动作边界轨迹。
DG_Prot_Fdr 的完整验收同时检查实际故障首次投入第 2001 拍（0.2001s）、Voltage Relay 首次开断第 3662 拍（0.3662s），
以及开断同拍零电流和六状态归零；不能以空事件日志或最终电压代替这些动作证据。

V14 使用 35 参数，在上述 30 项之后追加
`handoff_bus_phase,handoff_storage_state,handoff_control_state,prelude_island_status,dynamic_handoff`。
这些表须来自受支持且身份匹配的 Snapshot/GFM 前序，不能手工拼接无来源的初始化值。
当前 DSS GFM 动态入口要求恰好两个 Snapshot、其间一次已声明 `switch=yes` 的 Line terminal 1
开合、最终 Snapshot 后一次三相 owner 的 GFM 激活，再接一次 Dynamic；当前 V14 交接消费端
只接受 Storage owner，不能把导入器能识别 PVSystem 激活理解为完整动态求解已支持 PV owner。
其余生命周期继续失败关闭。电气模型标识为 `psa_gfm_approx_v1`，有界支持不等于完整 OpenDSS GFM 数值复现。
发布此类 bundle 还需 `--locked-source-revision`，值与失败条件见
[CLI 参考](tensoreval_cli_reference.md)。

可运行案例：

```bash
tensoreval --result-dir /tmp/distance-dynamic \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
```

该案例是 120 个 10 ms 外部时点的 Distance Relay 动态研究；TD21 案例使用 1,200 个 1 ms
外部时点。两者均按 OpenDSS 数值、事件顺序、动作次数和终态验证。完整输入、输出、单位和失败
边界见 [tensoreval 命令行与暂态仿真参考](tensoreval_cli_reference.md)。

## 10. 有序混合研究

保留 Snapshot 初始化后续 Direct、FaultStudy、Harmonic 的原始阶段和状态身份：

```text
[status, fault] = ds_dss_study_sequence(
    "case/snapshot_fault.dss", "study_status,1.fault_result"
);
```

上例要求第 0 阶段为 Snapshot、第 1 阶段为 FaultStudy。路径入口接受 2 或 3 个参数，
第三参数形式为 `path,source_root,selector_or_para`；传参数表时显式设置 `line_model=exact`。
selector 中的阶段索引必须非递减，初始化专用阶段不发布电气结果。未给 selector 时，
每个产生结果的阶段按源顺序只返回一个默认结果，`study_status` 必须显式请求。

已注册跨阶段组合为 Snapshot→Direct/FaultStudy/Harmonic 和 FaultStudy→Harmonic；
同一 native mode 的连续 Solve 合并在同一阶段。Daily/Yearly/Dynamic 等不能任意混入。
受管执行应使用 `project_dss_study_sequence` 的 48 张路径无关表和 `ds_study_sequence`，
以 `sequence_request(study_index:u64,result:str)` 每行选择一个不带阶段前缀的结果。
任一阶段失败时整个调用失败，不返回成功前缀。
完整合同见[有序研究参考](dsa_function_reference.md#有序-study-sequenceds_dss_study_sequence--ds_study_sequence)。

## 11. 外部数据与结果后处理

通过 `#include` 或 `#include_url` 读取脚本文本，通过 RSDss 的输入函数读取数据，再使用
`select/filter/join/aggregate/sort` 处理。组合多张表时显式写方向：

```text
all_rows = concat("vertical", first, second);
joined = join(voltage, limits, bus, bus, "left");
```

裸标识符在表达式位置通常是字符串字面量；要引用列使用 `col(name)`，要一次选多列使用
`cols(a, b)`。多返回函数必须用 `[a, b]` 解构，返回数量必须与 `para.result` 匹配。

## 12. 运行命令

```bash
tensoreval --df path/to/case.rss
tensoreval --df --result-dir path/to/results path/to/case.rss
tensoreval --result-dir path/to/results path/to/case.rssbundle
```

`--result-dir` 默认写 CSV；任一所选结果含 List/Struct 等嵌套列时必须显式加
`--output-format parquet`，不支持自动把嵌套值转字符串。

Normal（`current_injection`）、Newton 和状态估计需要安装包含 Native 稀疏后端（MUMPS 或 MKL）的版本。谐波和大模型使用发布版
`tensoreval`。构建发布 CLI 时显式关闭默认 features：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy --bin tensoreval
```
