# Input Reference

输入按研究列出。模型表只冻结应用必须理解的列；案例投影给出完整列集合。

## qsts inputs

状态：计划中（当前不可用）。

[//]: # (input-network-bus)
### input <network>_bus

- schema：`psa-helics.input.network_bus/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：是
- 主键：id
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| id | `string` | - | 否 | 母线身份，网络内唯一 |
| terminals | `list<string>` | - | 否 | 可用端子 |
| grounded | `list<string>` | - | 否 | 接地端子列表 |
| voltage_base_v | `f64` | V | 否 | 相对中性点电压基值 |

[//]: # (input-network-current-source)
### input <network>_current_source

- schema：`psa-helics.input.network_current_source/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：否
- 主键：name
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 电流源身份 |
| bus | `string` | - | 否 | 接入母线 |
| i_magnitude | `list<f64>` | A | 否 | 逐相电流幅值 |
| i_angle | `list<f64>` | rad | 否 | 逐相电流相角 |

[//]: # (input-network-line)
### input <network>_line

- schema：`psa-helics.input.network_line/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：是
- 主键：name
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 线路身份 |
| bus_from | `string` | - | 否 | 起始母线 |
| bus_to | `string` | - | 否 | 终止母线 |
| linecode | `string` | - | 否 | 线路类型引用 |
| length | `f64` | - | 否 | 线路长度，沿用 DSS 输入单位 |

[//]: # (input-network-linecode)
### input <network>_linecode

- schema：`psa-helics.input.network_linecode/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：是
- 主键：name
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 线路类型身份 |
| n_conductors | `u64` | - | 否 | 导体数 |
| r_series | `list<f64>` | - | 否 | 串联电阻矩阵 |
| x_series | `list<f64>` | - | 否 | 串联电抗矩阵 |

[//]: # (input-network-load)
### input <network>_load

- schema：`psa-helics.input.network_load/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：是
- 主键：name
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 负荷身份 |
| bus | `string` | - | 否 | 接入母线 |
| p_nom | `list<f64>` | W | 否 | 逐相额定有功 |
| q_nom | `list<f64>` | var | 否 | 逐相额定无功 |

[//]: # (input-network-shunt)
### input <network>_shunt

- schema：`psa-helics.input.network_shunt/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：否
- 主键：name
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 并联设备身份 |
| bus | `string` | - | 否 | 接入母线 |
| g | `list<f64>` | - | 否 | 并联电导参数 |
| b | `list<f64>` | - | 否 | 并联电纳参数 |
| kvar | `f64` | var | 是 | 无功；矩阵导纳表可为空 |

[//]: # (input-network-transformer)
### input <network>_transformer

- schema：`psa-helics.input.network_transformer/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：是
- 主键：name
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 变压器身份 |
| bus_from | `string` | - | 否 | 一次侧母线 |
| bus_to | `string` | - | 否 | 二次侧母线 |
| s_rating | `f64` | VA | 否 | 额定容量 |

[//]: # (input-network-voltage-source)
### input <network>_voltage_source

- schema：`psa-helics.input.network_voltage_source/1`
- 类别：`"model"`
- 作用域：`"network"`
- 必需：是
- 主键：name
- 允许额外列：是

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| name | `string` | - | 否 | 电压源身份 |
| bus | `string` | - | 否 | 接入母线 |
| v_magnitude | `list<f64>` | V | 否 | 逐相电压幅值 |
| v_angle | `list<f64>` | rad | 否 | 逐相电压相角 |

[//]: # (input-scenario-distribution-load-multiplier)
### input scenario.distribution_load_multiplier

- schema：`psa-helics.input.distribution_load_multiplier/1`
- 类别：`"data"`
- 作用域：`"study"`
- 必需：是
- 主键：tick
- 允许额外列：否

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| tick | `u64` | - | 否 | 物理 tick，从 0 开始 |
| multiplier | `f64` | pu | 否 | 配网负荷倍率 |

[//]: # (input-scenario-events)
### input scenario.events

- schema：`psa-helics.input.events/1`
- 类别：`"data"`
- 作用域：`"study"`
- 必需：否
- 主键：federate_id, event_id
- 允许额外列：否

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
### input scenario.microgrid_load_multiplier

- schema：`psa-helics.input.microgrid_load_multiplier/1`
- 类别：`"data"`
- 作用域：`"study"`
- 必需：是
- 主键：microgrid, tick
- 允许额外列：否

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| microgrid | `string` | - | 否 | 微电网 federate 身份 |
| tick | `u64` | - | 否 | 物理 tick |
| multiplier | `f64` | pu | 否 | 微电网负荷倍率 |

[//]: # (input-study-pcc)
### input study.pcc

- schema：`psa-helics.input.study_pcc/1`
- 类别：`"struct"`
- 作用域：`"study"`
- 必需：是
- 主键：pcc_id
- 允许额外列：否

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| pcc_id | `string` | - | 否 | PCC 稳定身份 |
| from_federate | `string` | - | 否 | 配网侧联邦成员 |
| to_federate | `string` | - | 否 | 微电网侧联邦成员 |
| distribution_bus | `string` | - | 否 | 配网侧母线 |
| microgrid_bus | `string` | - | 否 | 微电网侧母线 |
| zb_r | `f64` | ohm | 否 | 接口阻抗电阻 |
| zb_x | `f64` | ohm | 否 | 接口阻抗电抗 |

[//]: # (input-study-result-selection)
### input study.result_selection

- schema：`psa-helics.input.result_selection/1`
- 类别：`"struct"`
- 作用域：`"study"`
- 必需：否
- 主键：dataset
- 允许额外列：否

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| dataset | `string` | - | 否 | 结果 dataset 名 |
| selected | `bool` | - | 否 | 是否发布到 result-dir |

[//]: # (input-study-roles)
### input study.roles

- schema：`psa-helics.input.study_roles/1`
- 类别：`"struct"`
- 作用域：`"study"`
- 必需：是
- 主键：federate_id
- 允许额外列：否

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| role | `string` | - | 否 | 受控角色名 |
| federate_id | `string` | - | 否 | 联邦内唯一身份 |
| config | `string` | - | 否 | 相对私有案例根的配置路径 |

[//]: # (input-study-time)
### input study.time

- schema：`psa-helics.input.study_time/1`
- 类别：`"struct"`
- 作用域：`"study"`
- 必需：是
- 主键：study
- 允许额外列：否

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| study | `string` | - | 否 | 研究身份 |
| step_s | `f64` | s | 否 | 固定步长 |
| end_s | `f64` | s | 否 | 最后 tick 时间 |

