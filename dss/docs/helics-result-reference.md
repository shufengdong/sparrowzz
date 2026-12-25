# 结果参考

结果文件为 Snappy Parquet，文件名为 `<dataset>.parquet`；列顺序即合同顺序。

只发布选择的结果；没有对应设备或事件时保留完整空 schema。分析或比较使用完整复合主键；RMS 还需保留 time_s/sequence，以区分段内边界与同刻动作。

QSTS 的 `event` 当前为空表，损耗摘要为空值；RMS 保留真实已接受事件、设备状态和原生 sequence。不同研究的同名 dataset 必须使用各自 schema。

`report-dir/result-manifest.json` 记录运行/案例身份、程序与案例哈希，以及每个结果文件的 schema、行数、字节数和 SHA-256；RMS 的可选 result_dir 只保存在私有报告中，供正式 Parquet 重放核验。失败或取消不提交部分 Parquet；报告目录可保留诊断。

## qsts 结果

状态：可用。

[//]: # (result-bus-voltage)
### 结果 bus_voltage

- schema：`psa-helics.result.bus_voltage/1`
- 主键：federate_id, tick, bus, phase
- 最小行数：1

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 网络/联邦成员身份 |
| tick | `u64` | - | 否 | 物理 tick |
| time_s | `f64` | s | 否 | tick 对应物理时间 |
| bus | `string` | - | 否 | 母线身份 |
| phase | `string` | - | 否 | 相别身份，例如 1/2/3 |
| v_re_v | `f64` | V | 否 | 电压实部 |
| v_im_v | `f64` | V | 否 | 电压虚部 |
| v_mag_v | `f64` | V | 否 | 电压幅值 |
| v_angle_deg | `f64` | deg | 否 | 电压相角 |

[//]: # (result-pcc-exchange)
### 结果 pcc_exchange

- schema：`psa-helics.result.pcc_exchange/1`
- 主键：tick, pcc_id, phase
- 最小行数：1

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| tick | `u64` | - | 否 | 物理 tick |
| time_s | `f64` | s | 否 | tick 对应物理时间 |
| pcc_id | `string` | - | 否 | PCC 稳定身份 |
| phase | `string` | - | 否 | 相别身份 |
| from_federate | `string` | - | 否 | 配网侧联邦成员 |
| to_federate | `string` | - | 否 | 微电网侧联邦成员 |
| v_re_v | `f64` | V | 否 | PCC 电压实部 |
| v_im_v | `f64` | V | 否 | PCC 电压虚部 |
| i_re_a | `f64` | A | 否 | PCC 电流实部 |
| i_im_a | `f64` | A | 否 | PCC 电流虚部 |
| p_import_w | `f64` | W | 否 | 流入 PCC 的有功，反送为负 |
| q_import_var | `f64` | var | 否 | 流入 PCC 的无功 |

[//]: # (result-coupling-status)
### 结果 coupling_status

- schema：`psa-helics.result.coupling_status/1`
- 主键：tick
- 最小行数：1

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| tick | `u64` | - | 否 | 物理 tick |
| time_s | `f64` | s | 否 | tick 对应物理时间 |
| accepted | `bool` | - | 否 | 该 tick 是否已接受 |
| outer_iterations | `u64` | - | 否 | 外层固定点轮次 |
| voltage_residual_pu | `f64` | pu | 否 | 电压边界残差 |
| power_residual | `f64` | - | 否 | 功率残差 |

[//]: # (result-event)
### 结果 event

- schema：`psa-helics.result.event/1`
- 主键：federate_id, event_id, sequence
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 作用联邦成员 |
| tick | `u64` | - | 否 | 事件接纳 tick |
| time_s | `f64` | s | 否 | 事件接纳时间 |
| event_id | `string` | - | 否 | 事件稳定身份 |
| sequence | `u64` | - | 否 | 同 tick 内序号 |
| action | `string` | - | 否 | 受控动作名 |

[//]: # (result-summary)
### 结果 summary

- schema：`psa-helics.result.summary/1`
- 主键：run_id
- 最小行数：1

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| run_id | `string` | - | 否 | 运行身份 |
| case_id | `string` | - | 否 | 案例身份 |
| study | `string` | - | 否 | 研究类型 |
| status | `string` | - | 否 | 终态状态 |
| last_accepted_tick | `i64` | - | 否 | 最后接受 tick；无接受时为 -1 |
| accepted_ticks | `u64` | - | 否 | 接受 tick 数 |
| tick_count | `u64` | - | 否 | 计划 tick 总数 |
| role_count | `u64` | - | 否 | 角色数 |
| bus_count | `u64` | - | 否 | 结果涉及母线数 |
| pcc_count | `u64` | - | 否 | PCC 数 |
| total_p_loss_w | `f64` | W | 是 | 汇总有功损耗 |
| total_q_loss_var | `f64` | var | 是 | 汇总无功损耗 |

## rms 结果

状态：可用。

[//]: # (result-bus-voltage)
### 结果 bus_voltage

- schema：`psa-helics.result.rms.bus_voltage/1`
- 主键：federate_id, time_s, sequence, bus, phase
- 最小行数：1

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| v_re | `f64` | V | 否 | 沿用 tensoreval 的 v_re 字段 |
| v_im | `f64` | V | 否 | 沿用 tensoreval 的 v_im 字段 |
| v_mag | `f64` | V | 否 | 沿用 tensoreval 的 v_mag 字段 |
| v_angle_deg | `f64` | deg | 否 | 沿用 tensoreval 的 v_angle_deg 字段 |

[//]: # (result-branch-current)
### 结果 branch_current

- schema：`psa-helics.result.rms.branch_current/1`
- 主键：federate_id, time_s, sequence, element, terminal, phase
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| element | `string` | - | 是 | 沿用 tensoreval 的 element 字段 |
| kind | `string` | - | 否 | 沿用 tensoreval 的 kind 字段 |
| terminal | `u32` | - | 否 | 沿用 tensoreval 的 terminal 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| i_re | `f64` | A | 否 | 沿用 tensoreval 的 i_re 字段 |
| i_im | `f64` | A | 否 | 沿用 tensoreval 的 i_im 字段 |
| i_mag | `f64` | A | 否 | 沿用 tensoreval 的 i_mag 字段 |
| i_angle_deg | `f64` | deg | 否 | 沿用 tensoreval 的 i_angle_deg 字段 |

[//]: # (result-source-flow)
### 结果 source_flow

- schema：`psa-helics.result.rms.source_flow/1`
- 主键：federate_id, time_s, sequence, source, terminal, phase
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| source | `string` | - | 是 | 沿用 tensoreval 的 source 字段 |
| terminal | `u32` | - | 否 | 沿用 tensoreval 的 terminal 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| v_re | `f64` | V | 否 | 沿用 tensoreval 的 v_re 字段 |
| v_im | `f64` | V | 否 | 沿用 tensoreval 的 v_im 字段 |
| i_re | `f64` | A | 否 | 沿用 tensoreval 的 i_re 字段 |
| i_im | `f64` | A | 否 | 沿用 tensoreval 的 i_im 字段 |
| p_w | `f64` | W | 否 | 沿用 tensoreval 的 p_w 字段 |
| q_var | `f64` | var | 否 | 沿用 tensoreval 的 q_var 字段 |

[//]: # (result-pvsystem-state)
### 结果 pvsystem_state

- schema：`psa-helics.result.rms.pvsystem_state/1`
- 主键：federate_id, time_s, sequence, pvsystem, phase
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| pvsystem | `string` | - | 否 | 沿用 tensoreval 的 pvsystem 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| voltage_re | `f64` | V | 否 | 沿用 tensoreval 的 voltage_re 字段 |
| voltage_im | `f64` | V | 否 | 沿用 tensoreval 的 voltage_im 字段 |
| current_re | `f64` | A | 否 | 沿用 tensoreval 的 current_re 字段 |
| current_im | `f64` | A | 否 | 沿用 tensoreval 的 current_im 字段 |
| p_w | `f64` | W | 否 | 沿用 tensoreval 的 p_w 字段 |
| q_var | `f64` | var | 否 | 沿用 tensoreval 的 q_var 字段 |
| modulation | `f64` | pu | 否 | 沿用 tensoreval 的 modulation 字段 |
| control_error | `f64` | pu | 否 | 沿用 tensoreval 的 control_error 字段 |
| safe_mode | `bool` | - | 否 | 沿用 tensoreval 的 safe_mode 字段 |

[//]: # (result-storage-state)
### 结果 storage_state

- schema：`psa-helics.result.rms.storage_state/1`
- 主键：federate_id, time_s, sequence, storage, phase
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| storage | `string` | - | 否 | 沿用 tensoreval 的 storage 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| voltage_re | `f64` | V | 否 | 沿用 tensoreval 的 voltage_re 字段 |
| voltage_im | `f64` | V | 否 | 沿用 tensoreval 的 voltage_im 字段 |
| current_re | `f64` | A | 否 | 沿用 tensoreval 的 current_re 字段 |
| current_im | `f64` | A | 否 | 沿用 tensoreval 的 current_im 字段 |
| p_w | `f64` | W | 否 | 沿用 tensoreval 的 p_w 字段 |
| q_var | `f64` | var | 否 | 沿用 tensoreval 的 q_var 字段 |
| modulation | `f64` | pu | 否 | 沿用 tensoreval 的 modulation 字段 |
| control_error | `f64` | pu | 否 | 沿用 tensoreval 的 control_error 字段 |
| command_state | `string` | - | 否 | 沿用 tensoreval 的 command_state 字段 |
| safe_mode | `bool` | - | 否 | 沿用 tensoreval 的 safe_mode 字段 |
| stored_kwh | `f64` | kWh | 否 | 沿用 tensoreval 的 stored_kwh 字段 |
| soc_pu | `f64` | pu | 否 | 沿用 tensoreval 的 soc_pu 字段 |

[//]: # (result-motor-state)
### 结果 motor_state

- schema：`psa-helics.result.rms.motor_state/1`
- 主键：federate_id, time_s, sequence, motor, phase
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| motor | `string` | - | 否 | 沿用 tensoreval 的 motor 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| voltage_re | `f64` | V | 否 | 沿用 tensoreval 的 voltage_re 字段 |
| voltage_im | `f64` | V | 否 | 沿用 tensoreval 的 voltage_im 字段 |
| current_re | `f64` | A | 否 | 沿用 tensoreval 的 current_re 字段 |
| current_im | `f64` | A | 否 | 沿用 tensoreval 的 current_im 字段 |
| current_mag | `f64` | A | 否 | 沿用 tensoreval 的 current_mag 字段 |
| current_angle_deg | `f64` | deg | 否 | 沿用 tensoreval 的 current_angle_deg 字段 |
| slip | `f64` | pu | 否 | 沿用 tensoreval 的 slip 字段 |
| speed_pu | `f64` | pu | 否 | 沿用 tensoreval 的 speed_pu 字段 |
| relative_speed_rad_s | `f64` | rad/s | 否 | 沿用 tensoreval 的 relative_speed_rad_s 字段 |
| rotor_angle_deg | `f64` | deg | 否 | 沿用 tensoreval 的 rotor_angle_deg 字段 |
| p_w | `f64` | W | 否 | 沿用 tensoreval 的 p_w 字段 |
| q_var | `f64` | var | 否 | 沿用 tensoreval 的 q_var 字段 |
| electromagnetic_torque_nm | `f64` | N*m | 否 | 沿用 tensoreval 的 electromagnetic_torque_nm 字段 |
| shaft_power_w | `f64` | W | 否 | 沿用 tensoreval 的 shaft_power_w 字段 |
| stalled | `bool` | - | 否 | 沿用 tensoreval 的 stalled 字段 |

[//]: # (result-event)
### 结果 event

- schema：`psa-helics.result.rms.event/1`
- 主键：federate_id, tick, row_id
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| event_id | `string` | - | 是 | 沿用 tensoreval 的 event_id 字段 |
| kind | `string` | - | 否 | 沿用 tensoreval 的 kind 字段 |
| target | `string` | - | 是 | 沿用 tensoreval 的 target 字段 |
| action | `string` | - | 否 | 沿用 tensoreval 的 action 字段 |
| applied | `bool` | - | 否 | 沿用 tensoreval 的 applied 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| source | `string` | - | 是 | 沿用 tensoreval 的 source 字段 |
| reason | `string` | - | 是 | 沿用 tensoreval 的 reason 字段 |
| row_id | `u64` | - | 否 | PSA 原生接受段内事件行号，区分同刻同 sequence 的多条动作 |

[//]: # (result-solver-trace)
### 结果 solver_trace

- schema：`psa-helics.result.rms.solver_trace/1`
- 主键：federate_id, time_s, sequence
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| predictor_iterations | `u32` | - | 否 | 沿用 tensoreval 的 predictor_iterations 字段 |
| corrector_iterations | `u32` | - | 否 | 沿用 tensoreval 的 corrector_iterations 字段 |
| voltage_residual | `f64` | V | 否 | 沿用 tensoreval 的 voltage_residual 字段 |
| current_residual | `f64` | A | 否 | 沿用 tensoreval 的 current_residual 字段 |
| kcl_residual | `f64` | - | 否 | 沿用 tensoreval 的 kcl_residual 字段 |
| converged | `bool` | - | 否 | 沿用 tensoreval 的 converged 字段 |

[//]: # (result-fault-state)
### 结果 fault_state

- schema：`psa-helics.result.rms.fault_state/1`
- 主键：federate_id, time_s, sequence, name
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| kind | `string` | - | 否 | 沿用 tensoreval 的 kind 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| active | `bool` | - | 否 | 沿用 tensoreval 的 active 字段 |
| cleared | `bool` | - | 否 | 沿用 tensoreval 的 cleared 字段 |
| current_a | `f64` | A | 否 | 沿用 tensoreval 的 current_a 字段 |
| transition_reason | `string` | - | 是 | 沿用 tensoreval 的 transition_reason 字段 |

[//]: # (result-protection-state)
### 结果 protection_state

- schema：`psa-helics.result.rms.protection_state/1`
- 主键：federate_id, time_s, sequence, name, channel
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| device_type | `string` | - | 否 | 沿用 tensoreval 的 device_type 字段 |
| monitored_obj | `string` | - | 否 | 沿用 tensoreval 的 monitored_obj 字段 |
| monitored_term | `u32` | - | 否 | 沿用 tensoreval 的 monitored_term 字段 |
| channel | `string` | - | 否 | 沿用 tensoreval 的 channel 字段 |
| current_a | `f64` | A | 是 | 沿用 tensoreval 的 current_a 字段 |
| pickup | `bool` | - | 否 | 沿用 tensoreval 的 pickup 字段 |
| timer_s | `f64` | s | 是 | 沿用 tensoreval 的 timer_s 字段 |
| operation | `u32` | - | 是 | 沿用 tensoreval 的 operation 字段 |
| state | `string` | - | 否 | 沿用 tensoreval 的 state 字段 |
| pending_action | `string` | - | 是 | 沿用 tensoreval 的 pending_action 字段 |
| next_due_s | `f64` | s | 是 | 沿用 tensoreval 的 next_due_s 字段 |
| relay_type | `string` | - | 是 | 沿用 tensoreval 的 relay_type 字段 |
| measurement_kind | `string` | - | 是 | 沿用 tensoreval 的 measurement_kind 字段 |
| min_voltage_pu | `f64` | pu | 是 | 沿用 tensoreval 的 min_voltage_pu 字段 |
| max_voltage_pu | `f64` | pu | 是 | 沿用 tensoreval 的 max_voltage_pu 字段 |
| trip_source | `string` | - | 是 | 沿用 tensoreval 的 trip_source 字段 |
| locked_out | `bool` | - | 否 | 沿用 tensoreval 的 locked_out 字段 |
| doc_control_power_w | `f64` | W | 是 | 沿用 tensoreval 的 doc_control_power_w 字段 |
| doc_current_a | `f64` | A | 是 | 沿用 tensoreval 的 doc_current_a 字段 |
| doc_current_angle_deg | `f64` | deg | 是 | 沿用 tensoreval 的 doc_current_angle_deg 字段 |
| directional_blocked | `bool` | - | 是 | 沿用 tensoreval 的 directional_blocked 字段 |
| doc_region | `string` | - | 是 | 沿用 tensoreval 的 doc_region 字段 |
| negative_sequence_current_a | `f64` | A | 是 | 沿用 tensoreval 的 negative_sequence_current_a 字段 |
| negative_sequence_voltage_v | `f64` | V | 是 | 沿用 tensoreval 的 negative_sequence_voltage_v 字段 |
| reverse_power_w | `f64` | W | 是 | 沿用 tensoreval 的 reverse_power_w 字段 |
| monitored_conductor | `u32` | - | 是 | 沿用 tensoreval 的 monitored_conductor 字段 |
| pickup_phase | `string` | - | 是 | 沿用 tensoreval 的 pickup_phase 字段 |
| switched_obj | `string` | - | 是 | 沿用 tensoreval 的 switched_obj 字段 |
| switched_term | `u32` | - | 是 | 沿用 tensoreval 的 switched_term 字段 |
| switched_conductor | `u32` | - | 是 | 沿用 tensoreval 的 switched_conductor 字段 |

[//]: # (result-frt-state)
### 结果 frt_state

- schema：`psa-helics.result.rms.frt_state/1`
- 主键：federate_id, time_s, sequence, name
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| voltage_pu | `f64` | pu | 否 | 沿用 tensoreval 的 voltage_pu 字段 |
| frequency_hz | `f64` | Hz | 否 | 沿用 tensoreval 的 frequency_hz 字段 |
| voltage_zone | `string` | V | 否 | 沿用 tensoreval 的 voltage_zone 字段 |
| frequency_zone | `string` | - | 否 | 沿用 tensoreval 的 frequency_zone 字段 |
| violation_time_s | `f64` | s | 否 | 沿用 tensoreval 的 violation_time_s 字段 |
| connection_state | `string` | - | 否 | 沿用 tensoreval 的 connection_state 字段 |
| recovery_fraction | `f64` | pu | 否 | 沿用 tensoreval 的 recovery_fraction 字段 |
| p_w | `f64` | W | 否 | 沿用 tensoreval 的 p_w 字段 |
| q_var | `f64` | var | 否 | 沿用 tensoreval 的 q_var 字段 |
| stored_kwh | `f64` | kWh | 是 | 沿用 tensoreval 的 stored_kwh 字段 |
| min_voltage_pu | `f64` | pu | 否 | 沿用 tensoreval 的 min_voltage_pu 字段 |
| max_voltage_pu | `f64` | pu | 否 | 沿用 tensoreval 的 max_voltage_pu 字段 |
| governing_voltage_side | `string` | V | 是 | 沿用 tensoreval 的 governing_voltage_side 字段 |
| operating_mode | `string` | - | 否 | 沿用 tensoreval 的 operating_mode 字段 |
| zone_response | `string` | - | 是 | 沿用 tensoreval 的 zone_response 字段 |
| policy | `string` | - | 否 | 沿用 tensoreval 的 policy 字段 |
| connection_kind | `string` | - | 否 | 沿用 tensoreval 的 connection_kind 字段 |
| measurement_phase_from | `string` | - | 是 | 沿用 tensoreval 的 measurement_phase_from 字段 |
| measurement_phase_to | `string` | - | 是 | 沿用 tensoreval 的 measurement_phase_to 字段 |
| device_voltage_pu | `f64` | pu | 否 | 沿用 tensoreval 的 device_voltage_pu 字段 |
| port_available | `bool` | - | 否 | 沿用 tensoreval 的 port_available 字段 |

[//]: # (result-control-state)
### 结果 control_state

- schema：`psa-helics.result.rms.control_state/1`
- 主键：federate_id, time_s, sequence, name
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| control_type | `string` | - | 否 | 沿用 tensoreval 的 control_type 字段 |
| monitored_obj | `string` | - | 否 | 沿用 tensoreval 的 monitored_obj 字段 |
| monitored_term | `u32` | - | 否 | 沿用 tensoreval 的 monitored_term 字段 |
| controlled_obj | `string` | - | 否 | 沿用 tensoreval 的 controlled_obj 字段 |
| mode | `string` | - | 否 | 沿用 tensoreval 的 mode 字段 |
| measurement_kind | `string` | - | 否 | 沿用 tensoreval 的 measurement_kind 字段 |
| measurement_value | `f64` | - | 是 | 沿用 tensoreval 的 measurement_value 字段 |
| setpoint_value | `f64` | - | 是 | 沿用 tensoreval 的 setpoint_value 字段 |
| deadband_value | `f64` | - | 是 | 沿用 tensoreval 的 deadband_value 字段 |
| state | `string` | - | 否 | 沿用 tensoreval 的 state 字段 |
| pending_action | `string` | - | 是 | 沿用 tensoreval 的 pending_action 字段 |
| next_due_s | `f64` | s | 是 | 沿用 tensoreval 的 next_due_s 字段 |
| source_ordinal | `u32` | - | 否 | 沿用 tensoreval 的 source_ordinal 字段 |
| tap_position | `i32` | - | 是 | 沿用 tensoreval 的 tap_position 字段 |
| tap_ratio | `f64` | - | 是 | 沿用 tensoreval 的 tap_ratio 字段 |
| regulator_direction | `string` | - | 是 | 沿用 tensoreval 的 regulator_direction 字段 |
| capacitor_step | `u32` | - | 是 | 沿用 tensoreval 的 capacitor_step 字段 |
| capacitor_steps | `u32` | - | 是 | 沿用 tensoreval 的 capacitor_steps 字段 |
| last_open_s | `f64` | - | 是 | 沿用 tensoreval 的 last_open_s 字段 |

[//]: # (result-device-state)
### 结果 device_state

- schema：`psa-helics.result.rms.device_state/1`
- 主键：federate_id, time_s, sequence, class, name
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| class | `string` | - | 否 | 沿用 tensoreval 的 class 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| p_w | `f64` | W | 否 | 沿用 tensoreval 的 p_w 字段 |
| q_var | `f64` | var | 否 | 沿用 tensoreval 的 q_var 字段 |
| protection_connected | `bool` | - | 否 | 沿用 tensoreval 的 protection_connected 字段 |
| protection_owner | `string` | - | 是 | 沿用 tensoreval 的 protection_owner 字段 |
| frt_connected | `bool` | - | 是 | 沿用 tensoreval 的 frt_connected 字段 |
| effective_connected | `bool` | - | 否 | 沿用 tensoreval 的 effective_connected 字段 |
| disconnect_reason | `string` | - | 是 | 沿用 tensoreval 的 disconnect_reason 字段 |
| protection_owner_count | `u32` | - | 否 | 沿用 tensoreval 的 protection_owner_count 字段 |
| protection_connected_phase_count | `u32` | - | 否 | 沿用 tensoreval 的 protection_connected_phase_count 字段 |
| protection_required_phase_count | `u32` | - | 否 | 沿用 tensoreval 的 protection_required_phase_count 字段 |

[//]: # (result-generator-state)
### 结果 generator_state

- schema：`psa-helics.result.rms.generator_state/1`
- 主键：federate_id, time_s, sequence, generator, phase
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| generator | `string` | - | 否 | 沿用 tensoreval 的 generator 字段 |
| bus | `string` | - | 是 | 沿用 tensoreval 的 bus 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| enabled | `bool` | - | 否 | 沿用 tensoreval 的 enabled 字段 |
| energized | `bool` | - | 否 | 沿用 tensoreval 的 energized 字段 |
| voltage_re | `f64` | V | 否 | 沿用 tensoreval 的 voltage_re 字段 |
| voltage_im | `f64` | V | 否 | 沿用 tensoreval 的 voltage_im 字段 |
| current_re | `f64` | A | 否 | 沿用 tensoreval 的 current_re 字段 |
| current_im | `f64` | A | 否 | 沿用 tensoreval 的 current_im 字段 |
| current_mag | `f64` | A | 否 | 沿用 tensoreval 的 current_mag 字段 |
| current_angle_deg | `f64` | deg | 否 | 沿用 tensoreval 的 current_angle_deg 字段 |
| p_w | `f64` | W | 否 | 沿用 tensoreval 的 p_w 字段 |
| q_var | `f64` | var | 否 | 沿用 tensoreval 的 q_var 字段 |
| e1_mag_v | `f64` | V | 否 | 沿用 tensoreval 的 e1_mag_v 字段 |
| rotor_angle_deg | `f64` | deg | 否 | 沿用 tensoreval 的 rotor_angle_deg 字段 |
| relative_speed_rad_s | `f64` | rad/s | 否 | 沿用 tensoreval 的 relative_speed_rad_s 字段 |
| speed_pu | `f64` | pu | 否 | 沿用 tensoreval 的 speed_pu 字段 |
| shaft_power_w | `f64` | W | 否 | 沿用 tensoreval 的 shaft_power_w 字段 |
| electrical_power_w | `f64` | W | 否 | 沿用 tensoreval 的 electrical_power_w 字段 |

[//]: # (result-device-protection-connection)
### 结果 device_protection_connection

- schema：`psa-helics.result.rms.device_protection_connection/1`
- 主键：federate_id, time_s, sequence, class, name, terminal, conductor, owner_type, owner
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | s | 否 | 沿用 tensoreval 的 time_s 字段 |
| sequence | `u64` | - | 否 | 沿用 tensoreval 的 sequence 字段 |
| class | `string` | - | 否 | 沿用 tensoreval 的 class 字段 |
| name | `string` | - | 否 | 沿用 tensoreval 的 name 字段 |
| terminal | `u32` | - | 否 | 沿用 tensoreval 的 terminal 字段 |
| conductor | `u32` | - | 否 | 沿用 tensoreval 的 conductor 字段 |
| phase | `string` | - | 否 | 沿用 tensoreval 的 phase 字段 |
| owner_type | `string` | - | 否 | 沿用 tensoreval 的 owner_type 字段 |
| owner | `string` | - | 否 | 沿用 tensoreval 的 owner 字段 |
| owner_connected | `bool` | - | 否 | 沿用 tensoreval 的 owner_connected 字段 |
| effective_conductor_connected | `bool` | - | 否 | 沿用 tensoreval 的 effective_conductor_connected 字段 |
| aggregate_device_connected | `bool` | - | 否 | 沿用 tensoreval 的 aggregate_device_connected 字段 |

[//]: # (result-switch-state)
### 结果 switch_state

- schema：`psa-helics.result.rms.switch_state/1`
- 主键：federate_id, time_s, sequence, element, terminal, phase
- 最小行数：0

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| federate_id | `string` | - | 否 | 联邦成员身份 |
| tick | `u64` | - | 否 | 接受该结果段的物理 tick |
| time_s | `f64` | - | 否 | 开断状态的time_s |
| sequence | `u64` | - | 否 | PSA Prepared 动态结果的sequence |
| element | `string` | - | 否 | 开断状态的element |
| terminal | `u32` | - | 否 | 开断状态的terminal |
| phase | `string` | - | 否 | 开断状态的phase |
| closed | `bool` | - | 否 | 开断状态的closed |
| energized | `bool` | - | 否 | 开断状态的energized |

[//]: # (result-summary)
### 结果 summary

- schema：`psa-helics.result.rms.summary/1`
- 主键：run_id
- 最小行数：1

| 列 | 类型 | 单位 | 可空 | 说明 |
|---|---|---|---|---|
| run_id | `string` | - | 否 | 运行摘要的run_id |
| case_id | `string` | - | 否 | 运行摘要的case_id |
| study | `string` | - | 否 | 运行摘要的study |
| status | `string` | - | 否 | 运行摘要的status |
| last_accepted_tick | `i64` | - | 否 | 运行摘要的last_accepted_tick |
| accepted_ticks | `u64` | - | 否 | 运行摘要的accepted_ticks |
| tick_count | `u64` | - | 否 | 运行摘要的tick_count |
| role_count | `u64` | - | 否 | 运行摘要的role_count |
| trials | `u64` | - | 否 | 运行摘要的trials |
| retrials | `u64` | - | 否 | 运行摘要的retrials |

