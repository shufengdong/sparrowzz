# 输入参考

输入按研究列出。模型表只冻结应用必须理解的列；案例投影给出完整列集合。

`<network>` 替换为投影中的网络身份，例如 `dn`、`mg1`。命名覆盖通过 `--input NAME=FILE` 传入普通 Parquet 文件，同一名称不能重复；未覆盖的表沿用案例值。

QSTS 模型覆盖要求保留模板列、类型及设备身份；`xy_curve` 可编辑已有曲线横坐标，并校验外键与 PCC。RMS 模型沿用 PSA/tensoreval 的原生解析与准入，完整保留动态元数据和保护侧表；新增或删除对象同样必须通过准备检查。

QSTS 投影按案例实际非空表输出，最多涉及 `bus`、`line`、`linecode`、`load`、`motor`、`transformer`、`transformer_winding`、`transformer_impedance`、`voltage_source`、`current_source`、`generator`、`ibr`、`switch`、`shunt`、`capacitor`、`reactor`、`spectrum`、`control_profile`、`xy_curve` 共 19 类模型表；具体名称、完整列、主键和哈希以 `project-manifest.json`/`inputs.json` 为准。

## qsts 输入

状态：可用。

[//]: # (input-network-bus)
### 输入 <network>_bus

- schema：`psa-helics.input.network_bus/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：id
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| id | `string` | - | 否 | 母线身份，网络内唯一 |
| terminals | `list<string>` | - | 否 | 可用端子 |
| grounded | `list<string>` | - | 否 | 接地端子列表 |
| voltage_base_v | `f64` | V | 否 | 相对中性点电压基值 |

[//]: # (input-network-current-source)
### 输入 <network>_current_source

- schema：`psa-helics.input.network_current_source/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 电流源身份 |
| bus | `string` | - | 否 | 接入母线 |
| i_magnitude | `list<f64>` | A | 否 | 逐相电流幅值 |
| i_angle | `list<f64>` | rad | 否 | 逐相网络注入相角，单位为弧度；voltage_controlled 必须全为 0 |
| model | `string` | - | 是 | 可选电流源模型，缺列或 null 为 independent；严格接受 independent 或 voltage_controlled，后者覆盖一相或三相电压控制电流，PSA 动态须显式提供互斥的 rms_dynamics 或 waveform_dynamics；HELICS QSTS 只保留这些参数，不提供孤岛相角参考 |
| rms_dynamics | `string` | - | 是 | 可选 VoltageControlledRmsDynamics 严格 JSON；缺列或 null 不改变旧独立源/稳态行为，仅允许 voltage_controlled。必填 rated_current_a、base_voltage_v、sample_frequency_hz、max_current_pu、voltage_tau_s、current_tau_s、denominator、numerator；有限正基值/频率/时间常数，限流可为 0，非空等长有限系数且 denominator[0]=1；None 不序列化 |
| waveform_dynamics | `string` | - | 是 | 可选 VoltageControlledWaveformDynamics 严格 JSON；仅允许 voltage_controlled，与 rms_dynamics 互斥。必填 base_voltage_v、sample_frequency_hz、input_x、input_y、output_x、output_y、denominator、numerator；有限正电压基值和采样频率，PWL 数组非空有限等长且横坐标严格递增，输出纵坐标严格单调或为单点常量，IIR 非空有限等长且 denominator[0]=1。缺列或 null 保留旧稳态/RMS 合同，None 不序列化；该元数据不开放 HELICS QSTS 的波形动态执行 |

[//]: # (input-network-line)
### 输入 <network>_line

- schema：`psa-helics.input.network_line/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 线路身份 |
| bus_from | `string` | - | 否 | 起始母线 |
| bus_to | `string` | - | 否 | 终止母线 |
| linecode | `string` | - | 否 | 线路类型引用 |
| length | `f64` | - | 否 | 线路长度，沿用 DSS 输入单位 |

[//]: # (input-network-linecode)
### 输入 <network>_linecode

- schema：`psa-helics.input.network_linecode/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 线路类型身份 |
| n_conductors | `u64` | - | 否 | 导体数 |
| r_series | `list<f64>` | - | 否 | 串联电阻矩阵 |
| x_series | `list<f64>` | - | 否 | 串联电抗矩阵 |

[//]: # (input-network-load)
### 输入 <network>_load

- schema：`psa-helics.input.network_load/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 负荷身份 |
| bus | `string` | - | 否 | 接入母线 |
| p_nom | `list<f64>` | W | 否 | 逐相额定有功 |
| q_nom | `list<f64>` | var | 否 | 逐相额定无功 |

[//]: # (input-network-shunt)
### 输入 <network>_shunt

- schema：`psa-helics.input.network_shunt/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 并联设备身份 |
| bus | `string` | - | 否 | 接入母线 |
| g | `list<f64>` | - | 否 | 并联电导参数 |
| b | `list<f64>` | - | 否 | 并联电纳参数 |
| kvar | `f64` | var | 是 | 无功；矩阵导纳表可为空 |

[//]: # (input-network-transformer)
### 输入 <network>_transformer

- schema：`psa-helics.input.network_transformer/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 变压器身份 |
| bus_from | `string` | - | 否 | 一次侧母线 |
| bus_to | `string` | - | 否 | 二次侧母线 |
| s_rating | `f64` | VA | 否 | 额定容量 |

[//]: # (input-network-voltage-source)
### 输入 <network>_voltage_source

- schema：`psa-helics.input.network_voltage_source/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 电压源身份 |
| bus | `string` | - | 否 | 接入母线 |
| v_magnitude | `list<f64>` | V | 否 | 逐相电压幅值 |
| v_angle | `list<f64>` | rad | 否 | 逐相电压相角 |

[//]: # (input-scenario-distribution-load-multiplier)
### 输入 scenario.distribution_load_multiplier

- schema：`psa-helics.input.distribution_load_multiplier/1`
- 类别：`data`
- 作用域：`study`
- 必需：是
- 主键：tick
- 允许额外列：否

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| tick | `u64` | - | 否 | 物理 tick，从 0 开始 |
| multiplier | `f64` | pu | 否 | 配网负荷倍率 |

覆盖表列顺序必须为 `tick,multiplier`，tick 使用 `u64`，倍率使用 `f64`；行数等于 `tick_count`，按行从 tick 0 连续递增至 `tick_count-1`，倍率为非负有限值且无空值。

[//]: # (input-scenario-events)
### 输入 scenario.events

- schema：`psa-helics.input.events/1`
- 类别：`data`
- 作用域：`study`
- 必需：否
- 主键：federate_id, event_id
- 允许额外列：否

- 变更范围：`empty_only`：当前仅接受带完整 schema 的空表。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 作用联邦成员 |
| event_id | `string` | - | 否 | 事件稳定身份 |
| tick | `u64` | - | 否 | 事件接纳 tick |
| element | `string` | - | 是 | 作用设备；空表示成员级事件 |
| phase | `string` | - | 是 | 作用相别 |
| action | `string` | - | 否 | 受控动作名 |
| value | `f64` | - | 是 | 动作数值 |

[//]: # (input-scenario-microgrid-load-multiplier)
### 输入 scenario.microgrid_load_multiplier

- schema：`psa-helics.input.microgrid_load_multiplier/1`
- 类别：`data`
- 作用域：`study`
- 必需：是
- 主键：microgrid, tick
- 允许额外列：否

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| microgrid | `string` | - | 否 | 微电网 federate 身份 |
| tick | `u64` | - | 否 | 物理 tick |
| multiplier | `f64` | pu | 否 | 微电网负荷倍率 |

只包含所选变体的微网；`one_mg` 只需要 `mg1`。每个已选微网必须恰好覆盖 `0..tick_count-1`，
不接受未知微网、重复/缺失/越界 tick、空值或错误类型；倍率须为非负有限值。默认 61 点案例对应 tick 0 至 60。

[//]: # (input-study-pcc)
### 输入 study.pcc

- schema：`psa-helics.input.study_pcc/1`
- 类别：`struct`
- 作用域：`study`
- 必需：是
- 主键：pcc_id
- 允许额外列：否

- 变更范围：`template_only`：公共命名输入仅接受与冻结模板相同的值。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| pcc_id | `string` | - | 否 | PCC 稳定身份，必须等于 to_federate |
| from_federate | `string` | - | 否 | 配网侧联邦成员 |
| to_federate | `string` | - | 否 | 微电网侧联邦成员 |
| distribution_bus | `string` | - | 否 | 配网侧母线 |
| microgrid_bus | `string` | - | 否 | 微电网侧母线 |
| zb_r | `f64` | ohm | 否 | 接口阻抗电阻 |
| zb_x | `f64` | ohm | 否 | 接口阻抗电抗 |

`pcc_id` 必须等于 `to_federate`；两端母线须属于各自模型，并包含未接地的三相端子 1/2/3。
微网还须有属于母线端子集合的独立接地参考；`zb_r`/`zb_x` 为非负有限欧姆值，不能同时为零。
在 zjudss 中通过研究配置编辑并由用户确认 PCC，服务端据此组合私有案例；不通过 `--input study.pcc=...` 改写模板接线。

[//]: # (input-study-result-selection)
### 输入 study.result_selection

- schema：`psa-helics.input.result_selection/1`
- 类别：`struct`
- 作用域：`study`
- 必需：否
- 主键：dataset
- 允许额外列：否

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| dataset | `string` | - | 否 | 结果 dataset 名 |
| selected | `bool` | - | 否 | 是否发布到 result-dir |

列顺序必须为 `dataset,selected`。必须选择 `bus_voltage`、`pcc_exchange`、`coupling_status`、`summary` 四类核心结果；`event` 可不选。不提供覆盖时默认发布全部五类；未知或重复的结果选择会失败，未选择的表不会自动补发。

[//]: # (input-study-roles)
### 输入 study.roles

- schema：`psa-helics.input.study_roles/1`
- 类别：`struct`
- 作用域：`study`
- 必需：是
- 主键：federate_id
- 允许额外列：否

- 变更范围：`template_only`：公共命名输入仅接受与冻结模板相同的值。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| role | `string` | - | 否 | 受控角色名 |
| federate_id | `string` | - | 否 | 联邦内唯一身份 |
| config | `string` | - | 否 | 相对私有案例根的配置路径 |

[//]: # (input-study-time)
### 输入 study.time

- schema：`psa-helics.input.study_time/1`
- 类别：`struct`
- 作用域：`study`
- 必需：是
- 主键：study
- 允许额外列：否

- 变更范围：`template_only`：公共命名输入仅接受与冻结模板相同的值。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| study | `string` | - | 否 | 研究身份 |
| step_s | `f64` | s | 否 | 固定步长 |
| end_s | `f64` | s | 否 | 最后 tick 时间 |

`end_s` 是最后一个 tick 的时间，时间序列包含 tick 0；`end_s = (tick_count - 1) * step_s`。时间覆盖必须与冻结模板逐列逐行相同，不能通过命名输入延长运行。

## rms 输入

状态：可用。

[//]: # (input-network-bus)
### 输入 <network>_bus

- schema：`psa-helics.input.rms.bus/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：id
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| id | `string` | - | 否 | 沿用 tensoreval 的 id 字段 |
| terminals | `list<string>` | - | 否 | 沿用 tensoreval 的 terminals 字段 |
| grounded | `list<string>` | - | 是 | 沿用 tensoreval 的 grounded 字段 |
| v_min | `f64` | V | 是 | 沿用 tensoreval 的 v_min 字段 |
| v_max | `f64` | V | 是 | 沿用 tensoreval 的 v_max 字段 |
| v_min_phase | `f64_or_list` | V | 是 | 沿用 tensoreval 的 v_min_phase 字段 |
| v_max_phase | `f64_or_list` | V | 是 | 沿用 tensoreval 的 v_max_phase 字段 |
| voltage_base_v | `f64` | V | 是 | 沿用 tensoreval 的 voltage_base_v 字段 |

[//]: # (input-network-line)
### 输入 <network>_line

- schema：`psa-helics.input.rms.line/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus_from | `string` | - | 否 | 沿用 tensoreval 的 bus_from 字段 |
| bus_to | `string` | - | 否 | 沿用 tensoreval 的 bus_to 字段 |
| terminal_map_from | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map_from 字段 |
| terminal_map_to | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map_to 字段 |
| length | `f64` | m | 否 | 沿用 tensoreval 的 length 字段 |
| linecode | `string` | - | 是 | 沿用 tensoreval 的 linecode 字段 |
| geometry | `string` | - | 是 | 沿用 tensoreval 的 geometry 字段 |
| open_from | `list<bool>` | - | 是 | 沿用 tensoreval 的 open_from 字段 |
| open_to | `list<bool>` | - | 是 | 沿用 tensoreval 的 open_to 字段 |
| i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_max 字段 |
| s_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_max 字段 |
| i_normal | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_normal 字段 |
| i_emergency | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_emergency 字段 |
| s_normal | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_normal 字段 |
| s_emergency | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_emergency 字段 |
| i_seasonal | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_seasonal 字段 |
| r_neutral_from | `f64` | - | 是 | 沿用 tensoreval 的 r_neutral_from 字段 |
| x_neutral_from | `f64` | - | 是 | 沿用 tensoreval 的 x_neutral_from 字段 |
| r_neutral_to | `f64` | - | 是 | 沿用 tensoreval 的 r_neutral_to 字段 |
| x_neutral_to | `f64` | - | 是 | 沿用 tensoreval 的 x_neutral_to 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |

[//]: # (input-network-linecode)
### 输入 <network>_linecode

- schema：`psa-helics.input.rms.linecode/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| n_conductors | `u32` | - | 否 | 沿用 tensoreval 的 n_conductors 字段 |
| r_series | `matrix<f64>` | ohm | 否 | 沿用 tensoreval 的 r_series 字段 |
| x_series | `matrix<f64>` | ohm | 否 | 沿用 tensoreval 的 x_series 字段 |
| g_from | `matrix<f64>` | - | 是 | 沿用 tensoreval 的 g_from 字段 |
| b_from | `matrix<f64>` | - | 是 | 沿用 tensoreval 的 b_from 字段 |
| g_to | `matrix<f64>` | - | 是 | 沿用 tensoreval 的 g_to 字段 |
| b_to | `matrix<f64>` | - | 是 | 沿用 tensoreval 的 b_to 字段 |
| i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_max 字段 |
| s_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_max 字段 |
| i_normal | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_normal 字段 |
| i_emergency | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_emergency 字段 |
| s_normal | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_normal 字段 |
| s_emergency | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_emergency 字段 |
| i_seasonal | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_seasonal 字段 |
| line_geometry | `string` | - | 是 | 沿用 tensoreval 的 line_geometry 字段 |
| open_dss_rg_ohm_per_m | `f64` | ohm/m | 是 | 沿用 tensoreval 的 open_dss_rg_ohm_per_m 字段 |
| open_dss_xg_ohm_per_m | `f64` | ohm/m | 是 | 沿用 tensoreval 的 open_dss_xg_ohm_per_m 字段 |
| open_dss_rho_ohm_m | `f64` | ohm*m | 是 | 沿用 tensoreval 的 open_dss_rho_ohm_m 字段 |
| open_dss_earth_base_frequency_hz | `f64` | Hz | 是 | 沿用 tensoreval 的 open_dss_earth_base_frequency_hz 字段 |

[//]: # (input-network-load)
### 输入 <network>_load

- schema：`psa-helics.input.rms.load/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| configuration | `string` | - | 否 | 沿用 tensoreval 的 configuration 字段 |
| p_nom | `list<f64>` | - | 否 | 沿用 tensoreval 的 p_nom 字段 |
| q_nom | `list<f64>` | - | 否 | 沿用 tensoreval 的 q_nom 字段 |
| model | `string` | - | 是 | 沿用 tensoreval 的 model 字段 |
| v_nom | `list<f64>` | V | 是 | 沿用 tensoreval 的 v_nom 字段 |
| alpha_z | `list<f64>` | - | 是 | 沿用 tensoreval 的 alpha_z 字段 |
| alpha_i | `list<f64>` | - | 是 | 沿用 tensoreval 的 alpha_i 字段 |
| alpha_p | `list<f64>` | - | 是 | 沿用 tensoreval 的 alpha_p 字段 |
| beta_z | `list<f64>` | - | 是 | 沿用 tensoreval 的 beta_z 字段 |
| beta_i | `list<f64>` | - | 是 | 沿用 tensoreval 的 beta_i 字段 |
| beta_p | `list<f64>` | - | 是 | 沿用 tensoreval 的 beta_p 字段 |
| gamma_p | `list<f64>` | - | 是 | 沿用 tensoreval 的 gamma_p 字段 |
| gamma_q | `list<f64>` | - | 是 | 沿用 tensoreval 的 gamma_q 字段 |
| v_min_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_min_pu 字段 |
| v_max_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_max_pu 字段 |
| v_low_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_low_pu 字段 |
| v_min_normal_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_min_normal_pu 字段 |
| v_min_emergency_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_min_emergency_pu 字段 |
| zip_v_cutoff | `f64` | - | 是 | 沿用 tensoreval 的 zip_v_cutoff 字段 |
| spectrum | `string` | - | 是 | 沿用 tensoreval 的 spectrum 字段 |
| pct_series_rl | `f64` | % | 是 | 沿用 tensoreval 的 pct_series_rl 字段 |
| pu_x_harm | `f64` | - | 是 | 沿用 tensoreval 的 pu_x_harm 字段 |
| xr_harm | `f64` | - | 是 | 沿用 tensoreval 的 xr_harm 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| open_dss_status | `string` | - | 否 | 沿用 tensoreval 的 open_dss_status 字段 |
| cvr_watts | `f64` | - | 是 | 沿用 tensoreval 的 cvr_watts 字段 |
| cvr_vars | `f64` | - | 是 | 沿用 tensoreval 的 cvr_vars 字段 |
| dynamic_snapshot_operating_point | `string` | - | 是 | 沿用 tensoreval 的 dynamic_snapshot_operating_point 字段 |

[//]: # (input-network-transformer)
### 输入 <network>_transformer

- schema：`psa-helics.input.rms.transformer/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| subtype | `string` | - | 否 | 沿用 tensoreval 的 subtype 字段 |
| bus_from | `string` | - | 是 | 沿用 tensoreval 的 bus_from 字段 |
| bus_to | `string` | - | 是 | 沿用 tensoreval 的 bus_to 字段 |
| terminal_map_from | `list<string>` | - | 是 | 沿用 tensoreval 的 terminal_map_from 字段 |
| terminal_map_to | `list<string>` | - | 是 | 沿用 tensoreval 的 terminal_map_to 字段 |
| v_nom_from | `f64` | V | 是 | 沿用 tensoreval 的 v_nom_from 字段 |
| v_nom_to | `f64` | V | 是 | 沿用 tensoreval 的 v_nom_to 字段 |
| s_rating | `f64` | VA | 是 | 沿用 tensoreval 的 s_rating 字段 |
| tap | `f64` | - | 是 | 沿用 tensoreval 的 tap 字段 |
| tap_ratio | `f64` | - | 是 | 沿用 tensoreval 的 tap_ratio 字段 |
| r_series | `f64` | ohm | 是 | 沿用 tensoreval 的 r_series 字段 |
| x_series | `f64` | ohm | 是 | 沿用 tensoreval 的 x_series 字段 |
| r_series_from | `f64` | ohm | 是 | 沿用 tensoreval 的 r_series_from 字段 |
| r_series_to | `f64` | ohm | 是 | 沿用 tensoreval 的 r_series_to 字段 |
| x_series_from | `f64` | ohm | 是 | 沿用 tensoreval 的 x_series_from 字段 |
| x_series_to | `f64` | ohm | 是 | 沿用 tensoreval 的 x_series_to 字段 |
| r_neutral_from | `f64` | ohm | 是 | 沿用 tensoreval 的 r_neutral_from 字段 |
| x_neutral_from | `f64` | ohm | 是 | 沿用 tensoreval 的 x_neutral_from 字段 |
| r_neutral_to | `f64` | ohm | 是 | 沿用 tensoreval 的 r_neutral_to 字段 |
| x_neutral_to | `f64` | ohm | 是 | 沿用 tensoreval 的 x_neutral_to 字段 |
| phases | `u32_semantics` | - | 是 | 沿用 tensoreval 的 phases 字段 |
| xsc_pct | `list<f64>` | % | 是 | 沿用 tensoreval 的 xsc_pct 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| xr_const | `bool` | - | 是 | 沿用 tensoreval 的 xr_const 字段 |
| lead_lag | `string` | - | 是 | 沿用 tensoreval 的 lead_lag 字段 |
| dss_class | `string` | - | 是 | 沿用 tensoreval 的 dss_class 字段 |
| autotrans_base_ratio | `f64` | - | 是 | 沿用 tensoreval 的 autotrans_base_ratio 字段 |
| autotrans_common_tap | `f64` | - | 是 | 沿用 tensoreval 的 autotrans_common_tap 字段 |
| i_normal | `f64` | A | 是 | 沿用 tensoreval 的 i_normal 字段 |
| i_emergency | `f64` | A | 是 | 沿用 tensoreval 的 i_emergency 字段 |
| s_normal | `f64` | VA | 是 | 沿用 tensoreval 的 s_normal 字段 |
| s_emergency | `f64` | VA | 是 | 沿用 tensoreval 的 s_emergency 字段 |
| s_seasonal | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_seasonal 字段 |
| no_load_loss_pct | `f64` | % | 是 | 沿用 tensoreval 的 no_load_loss_pct 字段 |
| imag_pct | `f64` | % | 是 | 沿用 tensoreval 的 imag_pct 字段 |
| g_no_load | `f64` | S | 是 | 沿用 tensoreval 的 g_no_load 字段 |
| b_no_load | `f64` | S | 是 | 沿用 tensoreval 的 b_no_load 字段 |
| no_load_primary_tap | `f64` | - | 是 | 沿用 tensoreval 的 no_load_primary_tap 字段 |
| ppm_antifloat | `f64` | - | 是 | 沿用 tensoreval 的 ppm_antifloat 字段 |
| control_name | `string` | - | 是 | 沿用 tensoreval 的 control_name 字段 |
| source_order | `u32_semantics` | - | 是 | 沿用 tensoreval 的 source_order 字段 |
| regulator_group | `string` | - | 是 | 沿用 tensoreval 的 regulator_group 字段 |
| monitored_bus | `string` | - | 是 | 沿用 tensoreval 的 monitored_bus 字段 |
| monitored_phase | `string` | - | 是 | 沿用 tensoreval 的 monitored_phase 字段 |
| reversible | `bool` | - | 是 | 沿用 tensoreval 的 reversible 字段 |
| inverse_time | `bool` | - | 是 | 沿用 tensoreval 的 inverse_time 字段 |
| rev_neutral | `bool` | - | 是 | 沿用 tensoreval 的 rev_neutral 字段 |
| cogen | `bool` | - | 是 | 沿用 tensoreval 的 cogen 字段 |
| vreg | `f64` | - | 是 | 沿用 tensoreval 的 vreg 字段 |
| ptratio | `f64` | - | 是 | 沿用 tensoreval 的 ptratio 字段 |
| remote_ptratio | `f64` | - | 是 | 沿用 tensoreval 的 remote_ptratio 字段 |
| ctprim | `f64` | A | 是 | 沿用 tensoreval 的 ctprim 字段 |
| rev_vreg | `f64` | - | 是 | 沿用 tensoreval 的 rev_vreg 字段 |
| tap_step | `f64` | - | 是 | 沿用 tensoreval 的 tap_step 字段 |
| band | `f64` | - | 是 | 沿用 tensoreval 的 band 字段 |
| rev_band | `f64` | - | 是 | 沿用 tensoreval 的 rev_band 字段 |
| rev_threshold | `f64` | - | 是 | 沿用 tensoreval 的 rev_threshold 字段 |
| delay | `f64` | s | 是 | 沿用 tensoreval 的 delay 字段 |
| tap_delay | `f64` | s | 是 | 沿用 tensoreval 的 tap_delay 字段 |
| rev_delay | `f64` | s | 是 | 沿用 tensoreval 的 rev_delay 字段 |
| r | `f64` | - | 是 | 沿用 tensoreval 的 r 字段 |
| x | `f64` | - | 是 | 沿用 tensoreval 的 x 字段 |
| rev_r | `f64` | - | 是 | 沿用 tensoreval 的 rev_r 字段 |
| rev_x | `f64` | - | 是 | 沿用 tensoreval 的 rev_x 字段 |
| ldc_z | `f64` | - | 是 | 沿用 tensoreval 的 ldc_z 字段 |
| rev_z | `f64` | - | 是 | 沿用 tensoreval 的 rev_z 字段 |
| v_limit | `f64` | - | 是 | 沿用 tensoreval 的 v_limit 字段 |
| max_tap_change | `u32_semantics` | - | 是 | 沿用 tensoreval 的 max_tap_change 字段 |
| monitored_winding | `u32_semantics` | - | 是 | 沿用 tensoreval 的 monitored_winding 字段 |
| tap_winding | `u32_semantics` | - | 是 | 沿用 tensoreval 的 tap_winding 字段 |
| tap_ratio_min | `f64` | - | 是 | 沿用 tensoreval 的 tap_ratio_min 字段 |
| tap_ratio_max | `f64` | - | 是 | 沿用 tensoreval 的 tap_ratio_max 字段 |
| tap_min | `f64` | - | 是 | 沿用 tensoreval 的 tap_min 字段 |
| tap_max | `f64` | - | 是 | 沿用 tensoreval 的 tap_max 字段 |
| open_from | `list<bool>` | - | 是 | 沿用 tensoreval 的 open_from 字段 |
| open_to | `list<bool>` | - | 是 | 沿用 tensoreval 的 open_to 字段 |
| dss_rdc_ohms | `list<f64>` | ohm | 是 | 沿用 tensoreval 的 dss_rdc_ohms 字段 |

[//]: # (input-network-voltage-source)
### 输入 <network>_voltage_source

- schema：`psa-helics.input.rms.voltage_source/1`
- 类别：`model`
- 作用域：`network`
- 必需：是
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| v_magnitude | `list<f64>` | V | 否 | 沿用 tensoreval 的 v_magnitude 字段 |
| v_angle | `list<f64>` | deg | 否 | 沿用 tensoreval 的 v_angle 字段 |
| bus2 | `string` | - | 是 | 沿用 tensoreval 的 bus2 字段 |
| terminal_map2 | `list<string>` | - | 是 | 沿用 tensoreval 的 terminal_map2 字段 |
| sc_va | `f64` | - | 是 | 沿用 tensoreval 的 sc_va 字段 |
| x_r | `f64` | - | 是 | 沿用 tensoreval 的 x_r 字段 |
| z1_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_r 字段 |
| z1_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_x 字段 |
| z2_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z2_r 字段 |
| z2_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z2_x 字段 |
| z0_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_r 字段 |
| z0_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_x 字段 |
| scan_type | `string` | - | 是 | 沿用 tensoreval 的 scan_type 字段 |
| v_profile_base | `list<f64>` | V | 是 | 沿用 tensoreval 的 v_profile_base 字段 |
| pf_z_r | `f64` | - | 是 | 沿用 tensoreval 的 pf_z_r 字段 |
| pf_z_x | `f64` | - | 是 | 沿用 tensoreval 的 pf_z_x 字段 |
| spectrum | `string` | - | 是 | 沿用 tensoreval 的 spectrum 字段 |

[//]: # (input-network-motor)
### 输入 <network>_motor

- schema：`psa-helics.input.rms.motor/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| kv | `f64` | kV | 否 | 沿用 tensoreval 的 kv 字段 |
| kw | `f64` | - | 否 | 沿用 tensoreval 的 kw 字段 |
| configuration | `string` | - | 是 | 沿用 tensoreval 的 configuration 字段 |
| kva | `f64` | - | 是 | 沿用 tensoreval 的 kva 字段 |
| spectrum | `string` | - | 是 | 沿用 tensoreval 的 spectrum 字段 |

[//]: # (input-network-transformer-winding)
### 输入 <network>_transformer_winding

- schema：`psa-helics.input.rms.transformer_winding/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：transformer, winding
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| transformer | `string` | - | 否 | 沿用 tensoreval 的 transformer 字段 |
| winding | `u32_semantics` | - | 否 | 沿用 tensoreval 的 winding 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| connection | `string` | - | 否 | 沿用 tensoreval 的 connection 字段 |
| v_nom | `f64` | V | 否 | 沿用 tensoreval 的 v_nom 字段 |
| s_rating | `f64` | - | 否 | 沿用 tensoreval 的 s_rating 字段 |
| r_pct | `f64` | - | 否 | 沿用 tensoreval 的 r_pct 字段 |
| tap | `f64` | - | 是 | 沿用 tensoreval 的 tap 字段 |
| r_neutral | `f64` | ohm | 是 | 沿用 tensoreval 的 r_neutral 字段 |
| x_neutral | `f64` | ohm | 是 | 沿用 tensoreval 的 x_neutral 字段 |

[//]: # (input-network-transformer-impedance)
### 输入 <network>_transformer_impedance

- schema：`psa-helics.input.rms.transformer_impedance/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：transformer, row_winding, row_phase, column_winding, column_phase
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| transformer | `string` | - | 否 | 沿用 tensoreval 的 transformer 字段 |
| row_winding | `u32_semantics` | - | 否 | 沿用 tensoreval 的 row_winding 字段 |
| row_phase | `string` | - | 否 | 沿用 tensoreval 的 row_phase 字段 |
| column_winding | `u32_semantics` | - | 否 | 沿用 tensoreval 的 column_winding 字段 |
| column_phase | `string` | - | 否 | 沿用 tensoreval 的 column_phase 字段 |
| r_ohm | `f64` | ohm | 否 | 沿用 tensoreval 的 r_ohm 字段 |
| x_ohm | `f64` | ohm | 否 | 沿用 tensoreval 的 x_ohm 字段 |

[//]: # (input-network-current-source)
### 输入 <network>_current_source

- schema：`psa-helics.input.rms.current_source/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| i_magnitude | `list<f64>` | A | 否 | 沿用 tensoreval 的 i_magnitude 字段 |
| i_angle | `list<f64>` | rad | 否 | 沿用 tensoreval 的 i_angle 字段 |
| model | `string` | - | 是 | 沿用 tensoreval 的 model 字段 |
| rms_dynamics | `string` | - | 是 | 沿用 tensoreval 的 rms_dynamics 字段 |
| waveform_dynamics | `string` | - | 是 | 沿用 tensoreval 的 waveform_dynamics 字段 |
| frequency_hz | `f64` | Hz | 是 | 沿用 tensoreval 的 frequency_hz 字段 |
| scan_type | `string` | - | 是 | 沿用 tensoreval 的 scan_type 字段 |
| spectrum | `string` | - | 是 | 沿用 tensoreval 的 spectrum 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| bus2 | `string` | - | 是 | 沿用 tensoreval 的 bus2 字段 |
| terminal_map2 | `list<string>` | - | 是 | 沿用 tensoreval 的 terminal_map2 字段 |

[//]: # (input-network-generator)
### 输入 <network>_generator

- schema：`psa-helics.input.rms.generator/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| configuration | `string` | - | 否 | 沿用 tensoreval 的 configuration 字段 |
| p_nom | `list<f64>` | - | 否 | 沿用 tensoreval 的 p_nom 字段 |
| q_nom | `list<f64>` | - | 否 | 沿用 tensoreval 的 q_nom 字段 |
| execution_mode | `string` | - | 是 | 沿用 tensoreval 的 execution_mode 字段 |
| v_ref | `list<f64>` | V | 是 | 沿用 tensoreval 的 v_ref 字段 |
| kvar_limit | `f64` | - | 是 | 沿用 tensoreval 的 kvar_limit 字段 |
| v_min_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_min_pu 字段 |
| v_max_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_max_pu 字段 |
| p_min | `list<f64>` | - | 是 | 沿用 tensoreval 的 p_min 字段 |
| p_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 p_max 字段 |
| q_min | `list<f64>` | - | 是 | 沿用 tensoreval 的 q_min 字段 |
| q_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 q_max 字段 |
| z_r | `f64` | - | 是 | 沿用 tensoreval 的 z_r 字段 |
| z_x | `f64` | - | 是 | 沿用 tensoreval 的 z_x 字段 |
| z1_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_r 字段 |
| z1_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_x 字段 |
| z0_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_r 字段 |
| z0_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_x 字段 |
| r_neutral | `f64` | ohm | 是 | 沿用 tensoreval 的 r_neutral 字段 |
| x_neutral | `f64` | ohm | 是 | 沿用 tensoreval 的 x_neutral 字段 |
| xdpp | `f64` | - | 是 | 沿用 tensoreval 的 xdpp 字段 |
| xdp | `f64` | - | 是 | 沿用 tensoreval 的 xdp 字段 |
| s_rating | `f64` | - | 是 | 沿用 tensoreval 的 s_rating 字段 |
| v_nom | `f64` | V | 是 | 沿用 tensoreval 的 v_nom 字段 |
| x_r | `f64` | - | 是 | 沿用 tensoreval 的 x_r 字段 |
| cost | `list<f64>` | - | 是 | 沿用 tensoreval 的 cost 字段 |
| s_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_max 字段 |
| i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_max 字段 |
| spectrum | `string` | - | 是 | 沿用 tensoreval 的 spectrum 字段 |
| dispatcher | `string` | - | 是 | 沿用 tensoreval 的 dispatcher 字段 |
| dispatch_bus_from | `string` | - | 是 | 沿用 tensoreval 的 dispatch_bus_from 字段 |
| dispatch_bus_to | `string` | - | 是 | 沿用 tensoreval 的 dispatch_bus_to 字段 |
| dispatch_terminal | `u32` | - | 是 | 沿用 tensoreval 的 dispatch_terminal 字段 |
| dispatch_kw_limit | `f64` | - | 是 | 沿用 tensoreval 的 dispatch_kw_limit 字段 |
| dispatch_kvar_limit | `f64` | - | 是 | 沿用 tensoreval 的 dispatch_kvar_limit 字段 |
| dispatch_kw_band | `f64` | - | 是 | 沿用 tensoreval 的 dispatch_kw_band 字段 |
| dispatch_weight | `f64` | - | 是 | 沿用 tensoreval 的 dispatch_weight 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| open_dss_model | `u32` | - | 是 | 沿用 tensoreval 的 open_dss_model 字段 |
| open_dss_v_nom | `list<f64>` | V | 是 | 沿用 tensoreval 的 open_dss_v_nom 字段 |
| open_dss_v_min_pu | `f64` | pu | 是 | 沿用 tensoreval 的 open_dss_v_min_pu 字段 |
| open_dss_v_max_pu | `f64` | pu | 是 | 沿用 tensoreval 的 open_dss_v_max_pu 字段 |
| open_dss_status_fixed | `bool` | - | 是 | 沿用 tensoreval 的 open_dss_status_fixed 字段 |
| open_dss_q_fixed | `bool` | - | 是 | 沿用 tensoreval 的 open_dss_q_fixed 字段 |
| open_dss_balanced | `bool` | - | 是 | 沿用 tensoreval 的 open_dss_balanced 字段 |
| dynamic_model | `string` | - | 是 | 沿用 tensoreval 的 dynamic_model 字段 |
| dynamic_expression | `string` | - | 是 | 沿用 tensoreval 的 dynamic_expression 字段 |

[//]: # (input-network-ibr)
### 输入 <network>_ibr

- schema：`psa-helics.input.rms.ibr/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| topology | `string` | - | 否 | 沿用 tensoreval 的 topology 字段 |
| prime_mover | `string` | - | 否 | 沿用 tensoreval 的 prime_mover 字段 |
| s_max | `list<f64>` | - | 否 | 沿用 tensoreval 的 s_max 字段 |
| port_model | `string` | - | 是 | 沿用 tensoreval 的 port_model 字段 |
| i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_max 字段 |
| p_avail | `f64` | - | 是 | 沿用 tensoreval 的 p_avail 字段 |
| p_rated | `f64` | - | 是 | 沿用 tensoreval 的 p_rated 字段 |
| pct_p_rated | `f64` | % | 是 | 沿用 tensoreval 的 pct_p_rated 字段 |
| q_setpoint | `f64` | - | 是 | 沿用 tensoreval 的 q_setpoint 字段 |
| watt_priority | `bool` | - | 是 | 沿用 tensoreval 的 watt_priority 字段 |
| pf_priority | `bool` | - | 是 | 沿用 tensoreval 的 pf_priority 字段 |
| sc_model | `string` | - | 是 | 沿用 tensoreval 的 sc_model 字段 |
| v_nom | `f64` | V | 是 | 沿用 tensoreval 的 v_nom 字段 |
| sc_r_pct | `f64` | - | 是 | 沿用 tensoreval 的 sc_r_pct 字段 |
| sc_x_pct | `f64` | - | 是 | 沿用 tensoreval 的 sc_x_pct 字段 |
| p_min | `list<f64>` | - | 是 | 沿用 tensoreval 的 p_min 字段 |
| p_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 p_max 字段 |
| q_min | `list<f64>` | - | 是 | 沿用 tensoreval 的 q_min 字段 |
| q_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 q_max 字段 |
| e_mag_pu | `f64` | pu | 是 | 沿用 tensoreval 的 e_mag_pu 字段 |
| e_angle_deg | `f64` | deg | 是 | 沿用 tensoreval 的 e_angle_deg 字段 |
| gfm_angle_source | `string` | deg | 是 | 沿用 tensoreval 的 gfm_angle_source 字段 |
| r_ohm | `f64` | ohm | 是 | 沿用 tensoreval 的 r_ohm 字段 |
| x_ohm | `f64` | ohm | 是 | 沿用 tensoreval 的 x_ohm 字段 |
| droop_p | `f64` | - | 是 | 沿用 tensoreval 的 droop_p 字段 |
| droop_q | `f64` | - | 是 | 沿用 tensoreval 的 droop_q 字段 |
| control_profile | `string` | - | 是 | 沿用 tensoreval 的 control_profile 字段 |
| invcontrol_member_order | `u32` | - | 是 | 沿用 tensoreval 的 invcontrol_member_order 字段 |
| expcontrol_member_order | `u32` | - | 是 | 沿用 tensoreval 的 expcontrol_member_order 字段 |
| voltage_aggregation | `string` | V | 是 | 沿用 tensoreval 的 voltage_aggregation 字段 |
| pmpp | `f64` | - | 是 | 沿用 tensoreval 的 pmpp 字段 |
| irradiance | `f64` | - | 是 | 沿用 tensoreval 的 irradiance 字段 |
| pct_pmpp | `f64` | % | 是 | 沿用 tensoreval 的 pct_pmpp 字段 |
| temperature | `f64` | - | 是 | 沿用 tensoreval 的 temperature 字段 |
| temperature_reference | `f64` | - | 是 | 沿用 tensoreval 的 temperature_reference 字段 |
| temperature_coefficient | `f64` | - | 是 | 沿用 tensoreval 的 temperature_coefficient 字段 |
| temperature_factor | `f64` | - | 是 | 沿用 tensoreval 的 temperature_factor 字段 |
| pv_pt_curve | `string` | - | 是 | 沿用 tensoreval 的 pv_pt_curve 字段 |
| pv_eff_curve | `string` | - | 是 | 沿用 tensoreval 的 pv_eff_curve 字段 |
| pv_pt_curve_x | `list<f64>` | - | 是 | 沿用 tensoreval 的 pv_pt_curve_x 字段 |
| pv_pt_curve_y | `list<f64>` | - | 是 | 沿用 tensoreval 的 pv_pt_curve_y 字段 |
| pv_eff_curve_x | `list<f64>` | - | 是 | 沿用 tensoreval 的 pv_eff_curve_x 字段 |
| pv_eff_curve_y | `list<f64>` | - | 是 | 沿用 tensoreval 的 pv_eff_curve_y 字段 |
| inverter_efficiency | `f64` | - | 是 | 沿用 tensoreval 的 inverter_efficiency 字段 |
| cut_in | `f64` | - | 是 | 沿用 tensoreval 的 cut_in 字段 |
| cut_out | `f64` | - | 是 | 沿用 tensoreval 的 cut_out 字段 |
| var_follow_inverter | `bool` | - | 是 | 沿用 tensoreval 的 var_follow_inverter 字段 |
| spectrum | `string` | - | 是 | 沿用 tensoreval 的 spectrum 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| open_dss_p_available_reference | `f64` | W | 是 | 沿用 tensoreval 的 open_dss_p_available_reference 字段 |
| open_dss_voltage_model | `u32` | - | 是 | 沿用 tensoreval 的 open_dss_voltage_model 字段 |
| open_dss_v_min_pu | `f64` | pu | 是 | 沿用 tensoreval 的 open_dss_v_min_pu 字段 |
| open_dss_v_max_pu | `f64` | pu | 是 | 沿用 tensoreval 的 open_dss_v_max_pu 字段 |
| open_dss_limit_current | `bool` | - | 是 | 沿用 tensoreval 的 open_dss_limit_current 字段 |
| open_dss_balanced | `bool` | - | 是 | 沿用 tensoreval 的 open_dss_balanced 字段 |
| gfm_owner_class | `string` | - | 是 | 沿用 tensoreval 的 gfm_owner_class 字段 |
| gfm_owner_name | `string` | - | 是 | 沿用 tensoreval 的 gfm_owner_name 字段 |
| gfm_approximation | `string` | - | 是 | 沿用 tensoreval 的 gfm_approximation 字段 |
| gfm_electrical_model | `string` | - | 是 | 沿用 tensoreval 的 gfm_electrical_model 字段 |
| gfm_source_model | `string` | - | 是 | 沿用 tensoreval 的 gfm_source_model 字段 |
| gfm_numerical_parity | `bool` | - | 是 | 沿用 tensoreval 的 gfm_numerical_parity 字段 |
| gfm_locked_source_revision | `string` | - | 是 | 沿用 tensoreval 的 gfm_locked_source_revision 字段 |
| gfm_retained_native_fields | `list<string>` | - | 是 | 沿用 tensoreval 的 gfm_retained_native_fields 字段 |
| gfm_i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 gfm_i_max 字段 |
| gfm_amp_limit_gain | `f64` | - | 是 | 沿用 tensoreval 的 gfm_amp_limit_gain 字段 |
| open_dss_single_phase_delta | `bool` | - | 是 | 沿用 tensoreval 的 open_dss_single_phase_delta 字段 |
| dynamic_expression | `string` | - | 是 | 沿用 tensoreval 的 dynamic_expression 字段 |
| dynamic_panel_profile | `string` | - | 是 | 沿用 tensoreval 的 dynamic_panel_profile 字段 |

[//]: # (input-network-switch)
### 输入 <network>_switch

- schema：`psa-helics.input.rms.switch/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus_from | `string` | - | 否 | 沿用 tensoreval 的 bus_from 字段 |
| bus_to | `string` | - | 否 | 沿用 tensoreval 的 bus_to 字段 |
| terminal_map_from | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map_from 字段 |
| terminal_map_to | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map_to 字段 |
| open | `bool` | - | 是 | 沿用 tensoreval 的 open 字段 |
| i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_max 字段 |
| i_normal | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_normal 字段 |
| i_emergency | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_emergency 字段 |
| s_normal | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_normal 字段 |
| s_emergency | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_emergency 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| r_closed | `f64` | ohm | 是 | 沿用 tensoreval 的 r_closed 字段 |
| x_closed | `f64` | ohm | 是 | 沿用 tensoreval 的 x_closed 字段 |

[//]: # (input-network-shunt)
### 输入 <network>_shunt

- schema：`psa-helics.input.rms.shunt/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| g | `f64_or_matrix` | - | 否 | 沿用 tensoreval 的 g 字段 |
| b | `f64_or_matrix` | - | 否 | 沿用 tensoreval 的 b 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| i_normal | `f64` | A | 是 | 沿用 tensoreval 的 i_normal 字段 |
| i_emergency | `f64` | A | 是 | 沿用 tensoreval 的 i_emergency 字段 |
| dss_reactor_kind | `string` | - | 是 | 沿用 tensoreval 的 dss_reactor_kind 字段 |
| reactor_enabled | `bool` | - | 是 | 沿用 tensoreval 的 reactor_enabled 字段 |
| kv | `f64` | kV | 是 | 沿用 tensoreval 的 kv 字段 |
| kvar | `f64` | kvar | 是 | 沿用 tensoreval 的 kvar 字段 |

[//]: # (input-network-capacitor)
### 输入 <network>_capacitor

- schema：`psa-helics.input.rms.capacitor/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| configuration | `string` | - | 否 | 沿用 tensoreval 的 configuration 字段 |
| q_rated | `f64` | var | 否 | 沿用 tensoreval 的 q_rated 字段 |
| v_nom | `f64` | V | 否 | 沿用 tensoreval 的 v_nom 字段 |
| steps | `u32` | - | 是 | 沿用 tensoreval 的 steps 字段 |
| states | `u32_or_list_bool` | - | 是 | 沿用 tensoreval 的 states 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| i_normal | `f64` | A | 是 | 沿用 tensoreval 的 i_normal 字段 |
| i_emergency | `f64` | A | 是 | 沿用 tensoreval 的 i_emergency 字段 |
| source_order | `u32` | - | 是 | 沿用 tensoreval 的 source_order 字段 |
| control_name | `string` | - | 是 | 沿用 tensoreval 的 control_name 字段 |
| control_mode | `string` | - | 是 | 沿用 tensoreval 的 control_mode 字段 |
| on_setting | `f64` | - | 是 | 沿用 tensoreval 的 on_setting 字段 |
| off_setting | `f64` | - | 是 | 沿用 tensoreval 的 off_setting 字段 |
| delay | `f64` | s | 是 | 沿用 tensoreval 的 delay 字段 |
| delay_off | `f64` | s | 是 | 沿用 tensoreval 的 delay_off 字段 |
| dead_time | `f64` | s | 是 | 沿用 tensoreval 的 dead_time 字段 |
| ptratio | `f64` | - | 是 | 沿用 tensoreval 的 ptratio 字段 |
| ctratio | `f64` | - | 是 | 沿用 tensoreval 的 ctratio 字段 |
| pct_min_kvar | `f64` | % | 是 | 沿用 tensoreval 的 pct_min_kvar 字段 |
| voltage_override | `bool` | - | 是 | 沿用 tensoreval 的 voltage_override 字段 |
| v_min | `f64` | V | 是 | 沿用 tensoreval 的 v_min 字段 |
| v_max | `f64` | V | 是 | 沿用 tensoreval 的 v_max 字段 |
| v_bus | `string` | - | 是 | 沿用 tensoreval 的 v_bus 字段 |
| monitored_bus | `string` | - | 是 | 沿用 tensoreval 的 monitored_bus 字段 |
| monitored_bus_from | `string` | - | 是 | 沿用 tensoreval 的 monitored_bus_from 字段 |
| monitored_bus_to | `string` | - | 是 | 沿用 tensoreval 的 monitored_bus_to 字段 |
| monitored_terminal | `u32` | - | 是 | 沿用 tensoreval 的 monitored_terminal 字段 |
| monitored_phase | `string` | - | 是 | 沿用 tensoreval 的 monitored_phase 字段 |
| monitored_phase_count | `u32` | - | 是 | 沿用 tensoreval 的 monitored_phase_count 字段 |
| monitored_phase_to | `string` | - | 是 | 沿用 tensoreval 的 monitored_phase_to 字段 |
| monitored_element | `string` | - | 是 | 沿用 tensoreval 的 monitored_element 字段 |

[//]: # (input-network-reactor)
### 输入 <network>_reactor

- schema：`psa-helics.input.rms.reactor/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| phases | `list<string>` | - | 否 | 沿用 tensoreval 的 phases 字段 |
| configuration | `string` | - | 否 | 沿用 tensoreval 的 configuration 字段 |
| kv | `f64` | kV | 否 | 沿用 tensoreval 的 kv 字段 |
| bus_to | `string` | - | 是 | 沿用 tensoreval 的 bus_to 字段 |
| terminal_map_to | `list<string>` | - | 是 | 沿用 tensoreval 的 terminal_map_to 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| open | `bool` | - | 是 | 沿用 tensoreval 的 open 字段 |
| r_ohm | `f64` | ohm | 是 | 沿用 tensoreval 的 r_ohm 字段 |
| x_ohm | `f64` | ohm | 是 | 沿用 tensoreval 的 x_ohm 字段 |
| kvar | `f64` | - | 是 | 沿用 tensoreval 的 kvar 字段 |
| r_matrix | `matrix<f64>` | - | 是 | 沿用 tensoreval 的 r_matrix 字段 |
| x_matrix | `matrix<f64>` | - | 是 | 沿用 tensoreval 的 x_matrix 字段 |
| z1_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_r 字段 |
| z1_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_x 字段 |
| z2_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z2_r 字段 |
| z2_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z2_x 字段 |
| z0_r | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_r 字段 |
| z0_x | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_x 字段 |
| r_curve | `string` | - | 是 | 沿用 tensoreval 的 r_curve 字段 |
| l_curve | `string` | - | 是 | 沿用 tensoreval 的 l_curve 字段 |
| rp_ohm | `f64` | ohm | 是 | 沿用 tensoreval 的 rp_ohm 字段 |
| parallel | `bool` | - | 是 | 沿用 tensoreval 的 parallel 字段 |
| i_normal | `f64` | A | 是 | 沿用 tensoreval 的 i_normal 字段 |
| i_emergency | `f64` | A | 是 | 沿用 tensoreval 的 i_emergency 字段 |

[//]: # (input-network-spectrum)
### 输入 <network>_spectrum

- schema：`psa-helics.input.rms.spectrum/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| h | `list<f64>` | - | 否 | 沿用 tensoreval 的 h 字段 |
| mag_pct | `list<f64>` | - | 否 | 沿用 tensoreval 的 mag_pct 字段 |
| angle_deg | `list<f64>` | deg | 否 | 沿用 tensoreval 的 angle_deg 字段 |

[//]: # (input-network-control-profile)
### 输入 <network>_control_profile

- schema：`psa-helics.input.rms.control_profile/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| storage_invcontrol_member | `string` | - | 是 | 沿用 tensoreval 的 storage_invcontrol_member 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| mode | `string` | - | 是 | 沿用 tensoreval 的 mode 字段 |
| combi_mode | `string` | - | 是 | 沿用 tensoreval 的 combi_mode 字段 |
| frequency_deviation_pu | `f64` | pu | 是 | 沿用 tensoreval 的 frequency_deviation_pu 字段 |
| pf | `f64` | - | 是 | 沿用 tensoreval 的 pf 字段 |
| voltage_reference | `string` | V | 是 | 沿用 tensoreval 的 voltage_reference 字段 |
| volt_var_curve | `string` | - | 是 | 沿用 tensoreval 的 volt_var_curve 字段 |
| volt_watt_curve | `string` | - | 是 | 沿用 tensoreval 的 volt_watt_curve 字段 |
| volt_watt_charge_curve | `string` | - | 是 | 沿用 tensoreval 的 volt_watt_charge_curve 字段 |
| watt_pf_curve | `string` | - | 是 | 沿用 tensoreval 的 watt_pf_curve 字段 |
| watt_var_curve | `string` | - | 是 | 沿用 tensoreval 的 watt_var_curve 字段 |
| volt_var_breakpoints | `list<f64>` | - | 是 | 沿用 tensoreval 的 volt_var_breakpoints 字段 |
| volt_var_q_limits | `list<f64>` | - | 是 | 沿用 tensoreval 的 volt_var_q_limits 字段 |
| volt_var_q_unit | `string` | - | 是 | 沿用 tensoreval 的 volt_var_q_unit 字段 |
| volt_var_q_ref | `string` | - | 是 | 沿用 tensoreval 的 volt_var_q_ref 字段 |
| volt_var_p_min_for_q | `f64` | - | 是 | 沿用 tensoreval 的 volt_var_p_min_for_q 字段 |
| volt_var_p_min_for_q_max | `f64` | - | 是 | 沿用 tensoreval 的 volt_var_p_min_for_q_max 字段 |
| volt_watt_breakpoints | `list<f64>` | - | 是 | 沿用 tensoreval 的 volt_watt_breakpoints 字段 |
| volt_watt_p_limits | `list<f64>` | - | 是 | 沿用 tensoreval 的 volt_watt_p_limits 字段 |
| volt_watt_charge_breakpoints | `list<f64>` | - | 是 | 沿用 tensoreval 的 volt_watt_charge_breakpoints 字段 |
| volt_watt_charge_p_limits | `list<f64>` | - | 是 | 沿用 tensoreval 的 volt_watt_charge_p_limits 字段 |
| volt_watt_p_unit | `string` | - | 是 | 沿用 tensoreval 的 volt_watt_p_unit 字段 |
| volt_watt_p_ref | `string` | - | 是 | 沿用 tensoreval 的 volt_watt_p_ref 字段 |
| volt_watt_y_axis | `string` | - | 是 | 沿用 tensoreval 的 volt_watt_y_axis 字段 |
| watt_pf_breakpoints | `list<f64>` | - | 是 | 沿用 tensoreval 的 watt_pf_breakpoints 字段 |
| watt_pf_pf | `list<f64>` | - | 是 | 沿用 tensoreval 的 watt_pf_pf 字段 |
| watt_var_breakpoints | `list<f64>` | - | 是 | 沿用 tensoreval 的 watt_var_breakpoints 字段 |
| watt_var_q_limits | `list<f64>` | - | 是 | 沿用 tensoreval 的 watt_var_q_limits 字段 |
| drc_deadband_min | `f64` | - | 是 | 沿用 tensoreval 的 drc_deadband_min 字段 |
| drc_deadband_max | `f64` | - | 是 | 沿用 tensoreval 的 drc_deadband_max 字段 |
| drc_gain_low | `f64` | - | 是 | 沿用 tensoreval 的 drc_gain_low 字段 |
| drc_gain_high | `f64` | - | 是 | 沿用 tensoreval 的 drc_gain_high 字段 |
| drc_avg_window_sec | `f64` | - | 是 | 沿用 tensoreval 的 drc_avg_window_sec 字段 |
| hysteresis_offset | `f64` | - | 是 | 沿用 tensoreval 的 hysteresis_offset 字段 |
| voltage_curve_x_ref | `string` | V | 是 | 沿用 tensoreval 的 voltage_curve_x_ref 字段 |
| avg_window_sec | `f64` | - | 是 | 沿用 tensoreval 的 avg_window_sec 字段 |
| reactive_power_reference | `string` | - | 是 | 沿用 tensoreval 的 reactive_power_reference 字段 |
| delta_p_factor | `f64` | - | 是 | 沿用 tensoreval 的 delta_p_factor 字段 |
| delta_q_factor | `f64` | - | 是 | 沿用 tensoreval 的 delta_q_factor 字段 |
| voltage_change_tolerance | `f64` | V | 是 | 沿用 tensoreval 的 voltage_change_tolerance 字段 |
| var_change_tolerance | `f64` | - | 是 | 沿用 tensoreval 的 var_change_tolerance 字段 |
| active_p_change_tolerance | `f64` | - | 是 | 沿用 tensoreval 的 active_p_change_tolerance 字段 |
| rate_of_change_mode | `string` | - | 是 | 沿用 tensoreval 的 rate_of_change_mode 字段 |
| lpf_tau | `f64` | - | 是 | 沿用 tensoreval 的 lpf_tau 字段 |
| rise_fall_limit | `f64` | - | 是 | 沿用 tensoreval 的 rise_fall_limit 字段 |
| control_model | `string` | - | 是 | 沿用 tensoreval 的 control_model 字段 |
| mon_voltage_calc | `string` | V | 是 | 沿用 tensoreval 的 mon_voltage_calc 字段 |
| monitored_bus | `string` | - | 是 | 沿用 tensoreval 的 monitored_bus 字段 |
| monitored_phases | `list<string>` | - | 是 | 沿用 tensoreval 的 monitored_phases 字段 |
| monitored_v_base | `f64` | - | 是 | 沿用 tensoreval 的 monitored_v_base 字段 |
| v_setpoint | `f64` | V | 是 | 沿用 tensoreval 的 v_setpoint 字段 |
| avr_gain | `f64` | - | 是 | 沿用 tensoreval 的 avr_gain 字段 |
| exp_vreg | `f64` | - | 是 | 沿用 tensoreval 的 exp_vreg 字段 |
| exp_slope | `f64` | - | 是 | 沿用 tensoreval 的 exp_slope 字段 |
| exp_vreg_tau | `f64` | - | 是 | 沿用 tensoreval 的 exp_vreg_tau 字段 |
| exp_q_bias | `f64` | - | 是 | 沿用 tensoreval 的 exp_q_bias 字段 |
| exp_vreg_min | `f64` | - | 是 | 沿用 tensoreval 的 exp_vreg_min 字段 |
| exp_vreg_max | `f64` | - | 是 | 沿用 tensoreval 的 exp_vreg_max 字段 |
| exp_q_max_lead | `f64` | - | 是 | 沿用 tensoreval 的 exp_q_max_lead 字段 |
| exp_q_max_lag | `f64` | - | 是 | 沿用 tensoreval 的 exp_q_max_lag 字段 |
| exp_t_response | `f64` | - | 是 | 沿用 tensoreval 的 exp_t_response 字段 |
| prefer_q | `bool` | - | 是 | 沿用 tensoreval 的 prefer_q 字段 |
| drc_average_method | `string` | - | 是 | 沿用 tensoreval 的 drc_average_method 字段 |
| monitored_nodes | `list<string>` | - | 是 | 沿用 tensoreval 的 monitored_nodes 字段 |
| monitored_v_bases | `list<f64>` | V | 是 | 沿用 tensoreval 的 monitored_v_bases 字段 |

[//]: # (input-network-xy-curve)
### 输入 <network>_xy_curve

- schema：`psa-helics.input.rms.xy_curve/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| x | `f64` | - | 否 | 沿用 tensoreval 的 x 字段 |
| y | `f64` | - | 否 | 沿用 tensoreval 的 y 字段 |

[//]: # (input-network-storage)
### 输入 <network>_storage

- schema：`psa-helics.input.rms.storage/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 否 | 沿用 tensoreval 的 bus 字段 |
| terminal_map | `list<string>` | - | 否 | 沿用 tensoreval 的 terminal_map 字段 |
| configuration | `string` | - | 否 | 沿用 tensoreval 的 configuration 字段 |
| p_nom | `list<f64>` | - | 否 | 沿用 tensoreval 的 p_nom 字段 |
| q_nom | `list<f64>` | - | 否 | 沿用 tensoreval 的 q_nom 字段 |
| energy_rated | `f64` | - | 否 | 沿用 tensoreval 的 energy_rated 字段 |
| soc_initial | `f64` | - | 否 | 沿用 tensoreval 的 soc_initial 字段 |
| soc_min | `f64` | - | 否 | 沿用 tensoreval 的 soc_min 字段 |
| soc_max | `f64` | - | 否 | 沿用 tensoreval 的 soc_max 字段 |
| charge_efficiency | `f64` | - | 否 | 沿用 tensoreval 的 charge_efficiency 字段 |
| discharge_efficiency | `f64` | - | 否 | 沿用 tensoreval 的 discharge_efficiency 字段 |
| p_rated | `list<f64>` | - | 是 | 沿用 tensoreval 的 p_rated 字段 |
| i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 i_max 字段 |
| s_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 s_max 字段 |
| inverter_efficiency_curve_x | `list<f64>` | pu_active_power_per_rated_va | 是 | 沿用 tensoreval 的 inverter_efficiency_curve_x 字段 |
| inverter_efficiency_curve_y | `list<f64>` | pu_efficiency | 是 | 沿用 tensoreval 的 inverter_efficiency_curve_y 字段 |
| v_nom | `f64` | V | 是 | 沿用 tensoreval 的 v_nom 字段 |
| sc_r_pct | `f64` | - | 是 | 沿用 tensoreval 的 sc_r_pct 字段 |
| sc_x_pct | `f64` | - | 是 | 沿用 tensoreval 的 sc_x_pct 字段 |
| spectrum | `string` | - | 是 | 沿用 tensoreval 的 spectrum 字段 |
| watt_priority | `bool` | - | 是 | 沿用 tensoreval 的 watt_priority 字段 |
| p_min | `list<f64>` | - | 是 | 沿用 tensoreval 的 p_min 字段 |
| p_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 p_max 字段 |
| q_min | `list<f64>` | - | 是 | 沿用 tensoreval 的 q_min 字段 |
| q_max | `list<f64>` | - | 是 | 沿用 tensoreval 的 q_max 字段 |
| p_min_no_vars | `f64` | pu_rated_active_power | 是 | 沿用 tensoreval 的 p_min_no_vars 字段 |
| p_min_kvar_max | `f64` | pu_rated_active_power | 是 | 沿用 tensoreval 的 p_min_kvar_max 字段 |
| idling_loss | `f64` | - | 是 | 沿用 tensoreval 的 idling_loss 字段 |
| cut_in | `f64` | - | 是 | 沿用 tensoreval 的 cut_in 字段 |
| cut_out | `f64` | - | 是 | 沿用 tensoreval 的 cut_out 字段 |
| var_follow_inverter | `bool` | - | 是 | 沿用 tensoreval 的 var_follow_inverter 字段 |
| voltage_model | `u32` | V | 是 | 沿用 tensoreval 的 voltage_model 字段 |
| v_min_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_min_pu 字段 |
| v_max_pu | `f64` | pu | 是 | 沿用 tensoreval 的 v_max_pu 字段 |
| limit_current | `bool` | A | 是 | 沿用 tensoreval 的 limit_current 字段 |
| dispatch_mode | `string` | - | 是 | 沿用 tensoreval 的 dispatch_mode 字段 |
| dispatch_state | `string` | - | 是 | 沿用 tensoreval 的 dispatch_state 字段 |
| charge_rate | `f64` | - | 是 | 沿用 tensoreval 的 charge_rate 字段 |
| discharge_rate | `f64` | - | 是 | 沿用 tensoreval 的 discharge_rate 字段 |
| charge_trigger | `f64` | - | 是 | 沿用 tensoreval 的 charge_trigger 字段 |
| discharge_trigger | `f64` | - | 是 | 沿用 tensoreval 的 discharge_trigger 字段 |
| time_charge_trigger | `f64` | - | 是 | 沿用 tensoreval 的 time_charge_trigger 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| dss_initial_state | `string` | - | 否 | 沿用 tensoreval 的 dss_initial_state 字段 |
| dss_initial_p_w | `f64` | W | 否 | 沿用 tensoreval 的 dss_initial_p_w 字段 |
| power_factor | `f64` | - | 是 | 沿用 tensoreval 的 power_factor 字段 |
| gfm_approximation | `string` | - | 是 | 沿用 tensoreval 的 gfm_approximation 字段 |
| gfm_electrical_model | `string` | - | 是 | 沿用 tensoreval 的 gfm_electrical_model 字段 |
| gfm_source_model | `string` | - | 是 | 沿用 tensoreval 的 gfm_source_model 字段 |
| gfm_numerical_parity | `bool` | - | 是 | 沿用 tensoreval 的 gfm_numerical_parity 字段 |
| gfm_locked_source_revision | `string` | - | 是 | 沿用 tensoreval 的 gfm_locked_source_revision 字段 |
| gfm_retained_native_fields | `list<string>` | - | 是 | 沿用 tensoreval 的 gfm_retained_native_fields 字段 |
| gfm_i_max | `list<f64>` | A | 是 | 沿用 tensoreval 的 gfm_i_max 字段 |
| gfm_amp_limit_gain | `f64` | - | 是 | 沿用 tensoreval 的 gfm_amp_limit_gain 字段 |
| dynamic_expression | `string` | - | 是 | 沿用 tensoreval 的 dynamic_expression 字段 |
| dynamic_snapshot_operating_point | `string` | - | 是 | 沿用 tensoreval 的 dynamic_snapshot_operating_point 字段 |

[//]: # (input-network-tcc-curve)
### 输入 <network>_tcc_curve

- schema：`psa-helics.input.rms.tcc_curve/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| npts | `u32_semantics` | - | 否 | 沿用 tensoreval 的 npts 字段 |
| c_array | `list<f64>` | - | 否 | 沿用 tensoreval 的 c_array 字段 |
| t_array | `list<f64>` | - | 否 | 沿用 tensoreval 的 t_array 字段 |
| source_order | `u32_semantics` | - | 是 | 沿用 tensoreval 的 source_order 字段 |

[//]: # (input-network-fuse)
### 输入 <network>_fuse

- schema：`psa-helics.input.rms.fuse/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| source_order | `u32_semantics` | - | 是 | 沿用 tensoreval 的 source_order 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| monitored_obj | `string` | - | 否 | 沿用 tensoreval 的 monitored_obj 字段 |
| monitored_term | `u32_semantics` | - | 是 | 沿用 tensoreval 的 monitored_term 字段 |
| monitored_conductor | `u32_semantics` | - | 是 | 沿用 tensoreval 的 monitored_conductor 字段 |
| switched_obj | `string` | - | 是 | 沿用 tensoreval 的 switched_obj 字段 |
| switched_term | `u32_semantics` | - | 是 | 沿用 tensoreval 的 switched_term 字段 |
| switched_conductor | `u32_semantics` | - | 是 | 沿用 tensoreval 的 switched_conductor 字段 |
| fuse_curve | `string` | - | 是 | 沿用 tensoreval 的 fuse_curve 字段 |
| rated_current | `f64` | A | 是 | 沿用 tensoreval 的 rated_current 字段 |
| delay | `f64` | s | 是 | 沿用 tensoreval 的 delay 字段 |
| normal | `str_or_list` | - | 是 | 沿用 tensoreval 的 normal 字段 |
| state | `str_or_list` | - | 是 | 沿用 tensoreval 的 state 字段 |
| reset | `bool` | s | 是 | 沿用 tensoreval 的 reset 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |

[//]: # (input-network-recloser)
### 输入 <network>_recloser

- schema：`psa-helics.input.rms.recloser/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| source_order | `u32_semantics` | - | 是 | 沿用 tensoreval 的 source_order 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| monitored_obj | `string` | - | 否 | 沿用 tensoreval 的 monitored_obj 字段 |
| monitored_term | `u32_semantics` | - | 是 | 沿用 tensoreval 的 monitored_term 字段 |
| monitored_conductor | `u32_semantics` | - | 是 | 沿用 tensoreval 的 monitored_conductor 字段 |
| switched_obj | `string` | - | 是 | 沿用 tensoreval 的 switched_obj 字段 |
| switched_term | `u32_semantics` | - | 是 | 沿用 tensoreval 的 switched_term 字段 |
| switched_conductor | `u32_semantics` | - | 是 | 沿用 tensoreval 的 switched_conductor 字段 |
| num_fast | `u32_semantics` | - | 是 | 沿用 tensoreval 的 num_fast 字段 |
| phase_fast | `string` | - | 是 | 沿用 tensoreval 的 phase_fast 字段 |
| phase_delayed | `string` | - | 是 | 沿用 tensoreval 的 phase_delayed 字段 |
| ground_fast | `string` | - | 是 | 沿用 tensoreval 的 ground_fast 字段 |
| ground_delayed | `string` | - | 是 | 沿用 tensoreval 的 ground_delayed 字段 |
| phase_trip | `f64` | A | 是 | 沿用 tensoreval 的 phase_trip 字段 |
| ground_trip | `f64` | A | 是 | 沿用 tensoreval 的 ground_trip 字段 |
| phase_inst | `f64` | A | 是 | 沿用 tensoreval 的 phase_inst 字段 |
| ground_inst | `f64` | A | 是 | 沿用 tensoreval 的 ground_inst 字段 |
| reset | `f64` | s | 是 | 沿用 tensoreval 的 reset 字段 |
| shots | `u32_semantics` | - | 是 | 沿用 tensoreval 的 shots 字段 |
| reclose_intervals | `list<f64>` | - | 是 | 沿用 tensoreval 的 reclose_intervals 字段 |
| delay | `f64` | s | 是 | 沿用 tensoreval 的 delay 字段 |
| td_phase_fast | `f64` | - | 是 | 沿用 tensoreval 的 td_phase_fast 字段 |
| td_ground_fast | `f64` | - | 是 | 沿用 tensoreval 的 td_ground_fast 字段 |
| td_phase_delayed | `f64` | - | 是 | 沿用 tensoreval 的 td_phase_delayed 字段 |
| td_ground_delayed | `f64` | - | 是 | 沿用 tensoreval 的 td_ground_delayed 字段 |
| normal | `string` | - | 是 | 沿用 tensoreval 的 normal 字段 |
| state | `string` | - | 是 | 沿用 tensoreval 的 state 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |

[//]: # (input-network-relay)
### 输入 <network>_relay

- schema：`psa-helics.input.rms.relay/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| source_order | `u32_semantics` | - | 是 | 沿用 tensoreval 的 source_order 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| monitored_obj | `string` | - | 否 | 沿用 tensoreval 的 monitored_obj 字段 |
| monitored_term | `u32_semantics` | - | 是 | 沿用 tensoreval 的 monitored_term 字段 |
| monitored_conductor | `u32_semantics` | - | 是 | 沿用 tensoreval 的 monitored_conductor 字段 |
| switched_obj | `string` | - | 是 | 沿用 tensoreval 的 switched_obj 字段 |
| switched_term | `u32_semantics` | - | 是 | 沿用 tensoreval 的 switched_term 字段 |
| switched_conductor | `u32_semantics` | - | 是 | 沿用 tensoreval 的 switched_conductor 字段 |
| type | `string` | - | 是 | 沿用 tensoreval 的 type 字段 |
| phase_trip | `f64` | A | 是 | 沿用 tensoreval 的 phase_trip 字段 |
| ground_trip | `f64` | A | 是 | 沿用 tensoreval 的 ground_trip 字段 |
| td_phase | `f64` | - | 是 | 沿用 tensoreval 的 td_phase 字段 |
| td_ground | `f64` | - | 是 | 沿用 tensoreval 的 td_ground 字段 |
| phase_inst | `f64` | A | 是 | 沿用 tensoreval 的 phase_inst 字段 |
| ground_inst | `f64` | A | 是 | 沿用 tensoreval 的 ground_inst 字段 |
| kv_base | `f64` | kV | 是 | 沿用 tensoreval 的 kv_base 字段 |
| pct_pickup_46 | `f64` | % | 是 | 沿用 tensoreval 的 pct_pickup_46 字段 |
| base_amps_46 | `f64` | A | 是 | 沿用 tensoreval 的 base_amps_46 字段 |
| isqt_46 | `f64` | - | 是 | 沿用 tensoreval 的 isqt_46 字段 |
| pct_pickup_47 | `f64` | % | 是 | 沿用 tensoreval 的 pct_pickup_47 字段 |
| over_trip | `f64` | - | 是 | 沿用 tensoreval 的 over_trip 字段 |
| under_trip | `f64` | - | 是 | 沿用 tensoreval 的 under_trip 字段 |
| doc_tilt_angle_low | `f64` | deg | 是 | 沿用 tensoreval 的 doc_tilt_angle_low 字段 |
| doc_tilt_angle_high | `f64` | deg | 是 | 沿用 tensoreval 的 doc_tilt_angle_high 字段 |
| doc_trip_setting_low | `f64` | A | 是 | 沿用 tensoreval 的 doc_trip_setting_low 字段 |
| doc_trip_setting_high | `f64` | A | 是 | 沿用 tensoreval 的 doc_trip_setting_high 字段 |
| doc_trip_setting_mag | `f64` | A | 是 | 沿用 tensoreval 的 doc_trip_setting_mag 字段 |
| doc_delay_inner | `f64` | - | 是 | 沿用 tensoreval 的 doc_delay_inner 字段 |
| doc_phase_trip_inner | `f64` | - | 是 | 沿用 tensoreval 的 doc_phase_trip_inner 字段 |
| doc_td_phase_inner | `f64` | - | 是 | 沿用 tensoreval 的 doc_td_phase_inner 字段 |
| doc_p1_blocking | `bool` | - | 是 | 沿用 tensoreval 的 doc_p1_blocking 字段 |
| z1_mag | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_mag 字段 |
| z1_ang | `f64` | ohm | 是 | 沿用 tensoreval 的 z1_ang 字段 |
| z0_mag | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_mag 字段 |
| z0_ang | `f64` | ohm | 是 | 沿用 tensoreval 的 z0_ang 字段 |
| m_phase | `f64` | - | 是 | 沿用 tensoreval 的 m_phase 字段 |
| m_ground | `f64` | - | 是 | 沿用 tensoreval 的 m_ground 字段 |
| dist_reverse | `bool` | - | 是 | 沿用 tensoreval 的 dist_reverse 字段 |
| reset | `f64` | s | 是 | 沿用 tensoreval 的 reset 字段 |
| shots | `u32_semantics` | - | 是 | 沿用 tensoreval 的 shots 字段 |
| reclose_intervals | `list<f64>` | - | 是 | 沿用 tensoreval 的 reclose_intervals 字段 |
| delay | `f64` | s | 是 | 沿用 tensoreval 的 delay 字段 |
| breaker_time | `f64` | s | 是 | 沿用 tensoreval 的 breaker_time 字段 |
| normal | `string` | - | 是 | 沿用 tensoreval 的 normal 字段 |
| state | `string` | - | 是 | 沿用 tensoreval 的 state 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| phase_curve | `string` | - | 是 | 沿用 tensoreval 的 phase_curve 字段 |
| ground_curve | `string` | - | 是 | 沿用 tensoreval 的 ground_curve 字段 |
| overvolt_curve | `string` | - | 是 | 沿用 tensoreval 的 overvolt_curve 字段 |
| undervolt_curve | `string` | - | 是 | 沿用 tensoreval 的 undervolt_curve 字段 |
| variable | `string` | - | 是 | 沿用 tensoreval 的 variable 字段 |
| doc_phase_curve_inner | `string` | - | 是 | 沿用 tensoreval 的 doc_phase_curve_inner 字段 |

[//]: # (input-network-fault)
### 输入 <network>_fault

- schema：`psa-helics.input.rms.fault/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |

[//]: # (input-network-monitor)
### 输入 <network>_monitor

- schema：`psa-helics.input.rms.monitor/1`
- 类别：`model`
- 作用域：`network`
- 必需：否
- 主键：name
- 允许额外列：是

- 变更范围：`empty_only`：当前仅接受带完整 schema 的空表。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| element | `string` | - | 否 | 沿用 tensoreval 的 element 字段 |
| source_order | `u32` | - | 是 | 沿用 tensoreval 的 source_order 字段 |
| terminal | `u32` | - | 是 | 沿用 tensoreval 的 terminal 字段 |
| mode | `u32` | - | 是 | 沿用 tensoreval 的 mode 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| v_base | `f64` | V | 是 | 沿用 tensoreval 的 v_base 字段 |
| residual | `bool` | - | 是 | 沿用 tensoreval 的 residual 字段 |
| vi_polar | `bool` | - | 是 | 沿用 tensoreval 的 vi_polar 字段 |
| p_polar | `bool` | - | 是 | 沿用 tensoreval 的 p_polar 字段 |
| action | `string` | - | 是 | 沿用 tensoreval 的 action 字段 |
| on_time | `f64` | s | 是 | 沿用 tensoreval 的 on_time 字段 |

[//]: # (input-network-timeline)
### 输入 <network>_timeline

- schema：`psa-helics.input.rms.timeline/1`
- 类别：`data`
- 作用域：`network`
- 必需：是
- 主键：time_s
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| source_scale_re | `f64` | pu | 是 | 沿用 tensoreval 的 source_scale_re 字段 |
| source_scale_im | `f64` | pu | 是 | 沿用 tensoreval 的 source_scale_im 字段 |
| load_scale | `f64` | pu | 是 | 可选 HELICS 负荷倍率扩展；默认 1，与外部负荷通道互斥 |

[//]: # (input-network-event)
### 输入 <network>_event

- schema：`psa-helics.input.rms.event/1`
- 类别：`data`
- 作用域：`network`
- 必需：否
- 主键：
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| kind | `string` | - | 否 | 沿用 tensoreval 的 kind 字段 |
| event_id | `string` | - | 是 | 沿用 tensoreval 的 event_id 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| bus2 | `string` | - | 是 | 沿用 tensoreval 的 bus2 字段 |
| phases | `list<string>` | - | 是 | 沿用 tensoreval 的 phases 字段 |
| fault_kind | `string` | - | 是 | 沿用 tensoreval 的 fault_kind 字段 |
| percent | `f64` | % | 是 | 沿用 tensoreval 的 percent 字段 |
| zf_re | `f64` | - | 是 | 沿用 tensoreval 的 zf_re 字段 |
| zf_im | `f64` | - | 是 | 沿用 tensoreval 的 zf_im 字段 |
| g_matrix | `list<f64>` | - | 是 | 沿用 tensoreval 的 g_matrix 字段 |
| element | `string` | - | 是 | 沿用 tensoreval 的 element 字段 |
| device | `string` | - | 是 | 沿用 tensoreval 的 device 字段 |
| device_class | `string` | - | 是 | 沿用 tensoreval 的 device_class 字段 |
| enabled | `bool` | - | 是 | 沿用 tensoreval 的 enabled 字段 |
| terminal | `u32` | - | 是 | 沿用 tensoreval 的 terminal 字段 |
| conductor | `u64` | - | 是 | 沿用 tensoreval 的 conductor 字段 |
| action | `string` | - | 是 | 沿用 tensoreval 的 action 字段 |
| p_w | `f64` | W | 是 | HELICS 扩展：PV/Storage 有功设定 |
| steps | `u64` | - | 是 | HELICS 扩展：电容档位 |

[//]: # (input-network-spec)
### 输入 <network>_spec

- schema：`psa-helics.input.rms.spec/1`
- 类别：`struct`
- 作用域：`network`
- 必需：否
- 主键：
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| frequency_hz | `f64` | Hz | 是 | 沿用 tensoreval 的 frequency_hz 字段 |
| initial_slip | `f64` | - | 是 | 沿用 tensoreval 的 initial_slip 字段 |
| shaft_power_w | `f64` | W | 是 | 沿用 tensoreval 的 shaft_power_w 字段 |
| mechanical_load | `string` | - | 是 | 沿用 tensoreval 的 mechanical_load 字段 |
| torque_exponent | `f64` | - | 是 | 沿用 tensoreval 的 torque_exponent 字段 |
| voltage_exponent | `f64` | - | 是 | 沿用 tensoreval 的 voltage_exponent 字段 |
| speed_exponent | `f64` | - | 是 | 沿用 tensoreval 的 speed_exponent 字段 |
| locked_rotor | `bool` | - | 是 | 沿用 tensoreval 的 locked_rotor 字段 |
| stall_slip_threshold | `f64` | - | 是 | 沿用 tensoreval 的 stall_slip_threshold 字段 |
| max_corrector_iterations | `u64` | - | 是 | 沿用 tensoreval 的 max_corrector_iterations 字段 |
| tolerance | `f64` | - | 是 | 沿用 tensoreval 的 tolerance 字段 |
| max_network_iterations | `u32` | - | 是 | 沿用 tensoreval 的 max_network_iterations 字段 |
| voltage_tolerance | `f64` | V | 是 | 沿用 tensoreval 的 voltage_tolerance 字段 |
| relaxation | `f64` | - | 是 | 沿用 tensoreval 的 relaxation 字段 |
| max_same_time_action_rounds | `u64` | - | 是 | 沿用 tensoreval 的 max_same_time_action_rounds 字段 |
| initial_snapshot_solve | `bool` | - | 是 | 沿用 tensoreval 字段；当前联邦 Prepared 路径只接受 false 或缺省 |
| execution_contract | `string` | - | 是 | 沿用 tensoreval 的 execution_contract 字段 |

[//]: # (input-network-para)
### 输入 <network>_para

- schema：`psa-helics.input.rms.para/1`
- 类别：`struct`
- 作用域：`network`
- 必需：否
- 主键：
- 允许额外列：是

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| base_frequency_hz | `f64` | Hz | 是 | 沿用 tensoreval 的 base_frequency_hz 字段 |
| max_iter | `u32_semantics` | - | 是 | 沿用 tensoreval 的 max_iter 字段 |
| max_control_iter | `u32_semantics` | - | 是 | 沿用 tensoreval 的 max_control_iter 字段 |
| tol | `f64` | - | 是 | 沿用 tensoreval 的 tol 字段 |
| line_model | `string` | - | 是 | 沿用 tensoreval 的 line_model 字段 |
| result | `string` | - | 是 | 沿用 tensoreval 的 result 字段 |
| algorithm | `string` | - | 是 | 沿用 tensoreval 的 algorithm 字段 |

[//]: # (input-network-load-scale)
### 输入 <network>_load_scale

- schema：`psa-helics.input.rms.load_scale/1`
- 类别：`data`
- 作用域：`network`
- 必需：否
- 主键：time_s
- 允许额外列：否

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| time_s | `f64` | s | 否 | 完整固定时间网格 |
| multiplier | `f64` | pu | 否 | 有限非负负荷倍率，t0 为 1 |

[//]: # (input-study-result-selection)
### 输入 study.result_selection

- schema：`psa-helics.input.rms.study_result_selection/1`
- 类别：`struct`
- 作用域：`study`
- 必需：否
- 主键：dataset
- 允许额外列：否

- 变更范围：`editable`：允许按 schema 和跨表约束编辑。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| dataset | `string` | - | 否 | 结果 dataset 名 |
| selected | `bool` | - | 否 | 是否发布到 result-dir |

列顺序必须为 `dataset,selected`，选择必须非空且属于当前 RMS 结果注册表。与显式 `para.result` 冲突时拒绝；默认投影选择全部 17 类结果，空 para 或空白 result 沿用 tensoreval 的 bus_voltage 默认值。选择冻结后，发布和重放均须保持同一集合。

[//]: # (input-study-roles)
### 输入 study.roles

- schema：`psa-helics.input.rms.study_roles/1`
- 类别：`struct`
- 作用域：`study`
- 必需：是
- 主键：federate_id
- 允许额外列：否

- 变更范围：`template_only`：公共命名输入仅接受与冻结模板相同的值。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| role | `string` | - | 否 | 受控角色名 |
| federate_id | `string` | - | 否 | 联邦内唯一身份 |
| config | `string` | - | 否 | 相对私有案例根的配置路径 |

[//]: # (input-study-time)
### 输入 study.time

- schema：`psa-helics.input.rms.study_time/1`
- 类别：`struct`
- 作用域：`study`
- 必需：是
- 主键：study
- 允许额外列：否

- 变更范围：`template_only`：公共命名输入仅接受与冻结模板相同的值。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| study | `string` | - | 否 | 研究身份 |
| step_s | `f64` | s | 否 | 固定步长 |
| end_s | `f64` | s | 否 | 最后 tick 时间 |

`end_s` 是最后一个 tick 的时间，时间序列包含 tick 0；`end_s = (tick_count - 1) * step_s`。时间覆盖必须与冻结模板逐列逐行相同，不能通过命名输入延长运行。

[//]: # (input-network-federate)
### 输入 <network>_federate

- schema：`psa-helics.input.rms.federate/1`
- 类别：`struct`
- 作用域：`network`
- 必需：是
- 主键：federate_id
- 允许额外列：否

- 变更范围：`template_only`：公共命名输入仅接受与冻结模板相同的值。

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 冻结的联邦配置 federate_id |
| step_s | `f64` | s | 否 | 冻结的联邦配置 step_s |
| end_s | `f64` | s | 否 | 冻结的联邦配置 end_s |
| iterative | `bool` | - | 否 | 冻结的联邦配置 iterative |
| max_iterations | `u32` | - | 否 | 冻结的联邦配置 max_iterations |
| abs_tol | `f64` | - | 否 | 冻结的联邦配置 abs_tol |
| rel_tol | `f64` | - | 否 | 冻结的联邦配置 rel_tol |
| source_scale_re | `f64` | - | 否 | 冻结的联邦配置 source_scale_re |
| source_scale_im | `f64` | - | 否 | 冻结的联邦配置 source_scale_im |
| source_scale_target | `string` | - | 是 | 冻结的联邦配置 source_scale_target |
| load_scale_target | `string` | - | 是 | 冻结的联邦配置 load_scale_target |
| inputs_required | `bool` | - | 否 | 冻结的联邦配置 inputs_required |
| fault_ids | `list<string>` | - | 否 | 冻结的联邦配置 fault_ids |
| command_producers | `list<string>` | - | 否 | 冻结的联邦配置 command_producers |
| command_targets | `list<string>` | - | 否 | 冻结的联邦配置 command_targets |
| result_tables | `list<string>` | - | 否 | 冻结的联邦配置 result_tables |

