# 结果参考

结果文件为 Snappy Parquet，文件名为 `<dataset>.parquet`；列顺序即合同顺序。

只发布确认选择的结果；`event` 允许有 schema 而没有数据行。分析或比较须使用每类结果的完整复合主键，不能省略 `tick` 或 `phase` 造成多对多匹配。

当前应用导出中的 `event` 始终为空表；`summary.total_p_loss_w` 和 `summary.total_q_loss_var` 始终为空值，表示尚未导出损耗汇总，不能解释为零损耗。

`report-dir/result-manifest.json` 记录运行/案例身份、程序与案例哈希，以及每个结果文件的 schema、行数、字节数和 SHA-256。失败或取消不提交部分 Parquet；报告目录可保留诊断。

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

