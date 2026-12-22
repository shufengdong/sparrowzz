# 输入参考

输入按研究列出。模型表只冻结应用必须理解的列；案例投影给出完整列集合。

`<network>` 替换为投影中的网络身份，例如 `dn`、`mg1`。命名覆盖通过 `--input NAME=FILE` 传入普通 Parquet 文件，同一名称不能重复；未覆盖的表沿用案例值。

模型表的“允许额外列”表示注册表只列出公共必需列；覆盖时仍必须保留该案例投影的完整列名、列顺序与类型。只能编辑模板已有设备身份，不能新增或重命名设备；`xy_curve` 可编辑已有曲线的横坐标。合并覆盖后还会校验母线、端子、外键与 PCC。

投影按案例实际非空表输出，最多涉及 `bus`、`line`、`linecode`、`load`、`motor`、`transformer`、`transformer_winding`、`transformer_impedance`、`voltage_source`、`current_source`、`generator`、`ibr`、`switch`、`shunt`、`capacitor`、`reactor`、`spectrum`、`control_profile`、`xy_curve` 共 19 类模型表；具体名称、完整列、主键和哈希以 `project-manifest.json`/`inputs.json` 为准。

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

