# HIL 结果参考

[主指南](tensoreval-hil.md) · [输入参考](hil-input-reference.md) · [案例资源](../hil/README.md)

`tensoreval-hil` 按所选执行路径发布结果：完整脚本沿用共享执行器，场景发布 CSV 和策略报告，
IEC104 文件试验记录物理输出与运行状态，服务研究发布带 manifest 的数据产物。
同名输出参数或状态不能跨入口解释；先确认运行命令，再读取对应文件、时间轴与判定。

## 输出入口与目录规则

| 路径 | 目录参数 | 主要内容 | 目录规则 |
|---|---|---|---|
| 完整 RSS/DSS/rssbundle | `--result-dir DIR` | 末层具名结果表 | 可已存在，同名结果文件覆盖 |
| 场景普通运行 | `--out DIR`，默认 `./out` | 每馈线 CSV 与 `report.md` | 创建所需目录，同名文件可能覆盖 |
| 场景策略报告 / 扫描 | 同上 | 根目录策略或扫描 JSON/Markdown | 不承诺逐拍表；旧目录可能残留上次文件 |
| IEC104 `controller` | 必填 `--out DIR` | `run.log`、`run.json` 和物理结果 | 必须不存在或为空 |
| 服务研究 `--study` / HTTP | `--data DIR` 或服务数据目录 | `runs/<run_id>/manifest.json` 及声明产物 | 由服务存储发布，按运行 ID 读取 |
| 环回 / 实时场景 | `--out DIR` | 波形、通道表、报告与相应诊断 | 按馈线目录读取 |

每次运行使用新的输出目录，避免把旧文件误认为本次产物。`--output-format` 只控制完整脚本的具名结果，
不用于把场景报告或 IEC104 物理 CSV 改成 Parquet；服务产物格式由其合同决定。

## 场景报告与逐拍表

### 报告模式

| 选项 | 文件与行为 |
|---|---|
| 普通 `--scenario` | 每馈线目录中的五张 CSV 与 `report.md`；不执行策略报告的断言判定 |
| `--report strategy`，不扫描 | 根目录 `strategy_report.json`、`strategy_report.md`；累计指标、判定断言，不保留普通逐拍 CSV |
| `--report strategy-trace` | 策略报告加每馈线逐拍 CSV；仅支持单馈线离线普通运行 |
| `--sweep`，可带 `--report strategy` | 根目录 `sweep_report.json`、`sweep_report.md`，包含已声明全部用例的指标与判定；不生成逐案例 CSV |
| `--audit` | 支持的离线运行或扫描额外写根目录 `terminal_state.json`、`channel_trace.json` |

`strategy-trace` 和 `audit` 的组合限制见[运行选项](hil-input-reference.md#运行选项与组合)。
JSON 用于读取结构化指标与 verdict，Markdown 用于浏览同一份判定。
没有断言或缺少逐拍证据时，不能仅凭报告生成就记为保护验证通过。
多馈线、强耦合会话按场景声明组织；普通逐拍输出按馈线 ID 存放，成员归属与事件范围不靠目录名推断。

### 逐拍 CSV

普通报告写入 `OUT/<feeder_id>/`；实际列由 `psa-hil/src/kernel/report.rs` 维护。

| 文件 | 列与含义 |
|---|---|
| `bus_voltage.csv` | `time_s,bus,phase,v_mag_v,v_angle_deg`；电压幅值单位 V，相角单位度 |
| `branch_current.csv` | `time_s,element,terminal,phase,i_mag_a,i_angle_deg`；电流单位 A，相角单位度 |
| `devices.csv` | `time_s,class,name,p_w,q_var`；PVSystem 与 Storage 的实际有功 W、无功 var |
| `events.csv` | `time_s,kind,target,action,source,origin,terminal_id,applied`；原始事件及其应用结果 |
| `switches.csv` | `time_s,element,terminal,closed,energized,changed_at_s`；开关位置、带电与变位时刻，未知可为空 |
| `report.md` | 馈线、节拍、覆盖范围与末拍摘要；仿真时刻不等于墙钟性能 |

这些 CSV 不是服务的 Parquet schema：例如这里的电压为 V，服务 `bus_voltage` 使用 `vm_pu`。
跨入口比较时按列名、单位、馈线/用例、元件、端子、相位与仿真时刻对齐。

### 审计与动作确认

审计 JSON 带 `schema_version = psa-hil-command-evidence-v1`、`hardware_in_loop = false` 与 `rows`。
单场景 `case_id` 为 `default`，扫描为实际用例 ID；命令用 `(case_id, feeder, sequence)` 定位。

- `terminal_state.json`：终端观测、测量窗、门槛、计时、待执行动作与重合闸状态。
- `channel_trace.json`：发送、计划到达、实际注入、丢包、超时、事件应用和同拍位置确认。

命令到达只证明注入，事件存在也不自动证明动作已生效。需要软件确认时用
`trip_confirmed_v1` / `restore_confirmed_v1`，核对 `Event.applied` 与同拍权威 `SwitchState` 的二端子位置。
原 `trip_within` 等事件判据继续使用原口径；逐步确认、审计空值与关联规则见
[动作确认合同](../../../psa-hil/docs/command-evidence.md)。
失败 verdict 的可选 `diagnostic` 标记原判定分支，不重新推断故障根因；字段、证据行号和读取兼容见
[失败诊断](../../../psa-hil/docs/failure-diagnostics.md)。

## 完整脚本结果

RSS DataFrame、DSS 和 rssbundle 使用 `mems::evaluation` 的同一具名结果导出协议。
`--result-dir DIR` 导出脚本最终公开的表；多研究与后处理结果保留原命名和选择语义。
普通 Tensor/VM RSS 不使用 `--df`，也不支持具名 DataFrame 输入或结果目录。

| 选项或条件 | 规则 |
|---|---|
| `--output-format csv` | 默认格式；不支持的 List/Struct 等嵌套列会报错，不静默舍弃 |
| `--output-format parquet` | 适合数组、结构等嵌套列，实际类型仍由结果 schema 决定 |
| 显式 `--output-format` | 须同时给出 `--result-dir` |
| 已存在的目录 | 同名文件覆盖；未写出的旧文件不会因此自动删除 |
| 写出失败 | 逐文件写入，不提供跨文件原子发布；不能将目录中已有文件当作整轮成功 |

外部同步 PLCC 回传真实扫描、动作、命令与求解记录，原 RSS 的审计与后处理继续消费这些结果。
无外部委派的研究和模型仍按本地路径执行，不另建 HIL 专用的物理结果副本。
完整格式、末层具名结果与 bundle 声明结果检查见[共享输出协议](tensoreval_cli_reference.md#3-输出协议)。
物理表字段按[DataFrame schema](dataframe_schema_reference.md)与实际研究函数读取。

## IEC104 文件试验结果

输出包含`run.log`、`run.json`以及物理CSV。运行状态摘要字段为：

| 字段 | 含义 |
| --- | --- |
| `status` | `completed`完成完整时域，`partial`按步数上限提前正常结束，`failed`运行失败 |
| `committed_steps` | 宿主已确认提交的仿真步数 |
| `total_steps` | 完整输入时域的步数，保持不变 |
| `elapsed_s` | 本机运行耗时，秒，不是仿真时长 |
| `error` | 正常结束为`null`，失败时为具体说明 |

`completed`不表示自动比较通过。CLI正常完成或提前结束退出0，参数/运行错误退出1。配置或运行失败时，已取得输出目录且记录器可写才会生成失败日志和`run.json`；CLI参数解析错误、已有非空目录或记录器自身创建失败不保证产生状态文件。步数上限为0或超过完整输入步数时，会在装载后的范围校验中失败并记录运行状态。

时序模式输出`bus_phase.csv`、`branch_flow.csv`、`generator_state.csv`、`source_flow.csv`、`ibr_state.csv`、`load_state.csv`、`regulator_state.csv`、`capacitor_state.csv`和`summary.csv`。控制器运行目录可用[统一离线交付工具](../../../psa-hil/docs/offline-delivery.md)打包并由接收方离线核对`run.json`、`run.log`、`summary.csv`和清单摘要；该核验只确认运行记录自洽，不判定控制策略正确性。快照模式逐步输出物理结果表、`steps.csv`和物理绑定值`ports.ndjson`。数组列以完整JSON单元格保存；列顺序变化按表头对齐，列集合变化时写入`表名_part2.csv`等后续分片并在日志说明。每步结果写出并flush，后续失败保留已有部分。输出占用标记只用于防止覆盖前次运行；不承诺磁盘满或进程硬终止时多个CSV文件的原子持久化。

Agent可直接读取日志、用现有CSV/JSON工具查看时间轴、控制值、电压和功率，结合案例说明或保留的参照文件判断。程序不生成来源快照、哈希清单、原始104取证、审计链或比较通过标签。旧自动启动/比较脚本已撤下，历史验收目录保存的工具和证据保持原样。

## 服务研究结果与复核

成功完成产物发布的服务运行位于 `DATA/runs/<run_id>/`。先读 `manifest.json`，
确认状态、输入身份、产物清单和 `artifact_sha256`，再按清单读取文件；失败或取消不能按完整运行解释。

| 文件或产物 | 发布条件与用途 |
|---|---|
| `coverage.json`、`report_facts.json` | 正常产物发布时均写出；覆盖范围、运行输入、指标、verdict 与证据 |
| `operation_sequence.parquet`、`verdict.parquet` | 正常产物发布时写出，不依赖是否保留逐拍表；断言失败可仍正常发布 |
| `bus_voltage.parquet`、`branch_current.parquet`、`protection_state.parquet`、`switch_state.parquet`、`event.parquet` | `options.keep_timeseries = true` 时保留，默认为 true |
| `terminal_state.parquet`、`channel_trace.parquet` | 保留时序且存在虚拟终端时发布；无命令时通信表可为空但保留列类型 |

`report_facts` 中的 verdict、内联诊断与证据不依赖未发布的逐拍表。
Parquet 的列名、类型、单位、JSON schema 与产物白名单见[服务 API](../../../psa-hil/docs/hil_service_api.md#6-产物-schema)，
不把场景 CSV 的列顺序或表头套到服务产物上。

终态服务运行可用以下命令只读复核：

```bash
tensoreval-hil verify-run --data DATA_DIR --run RUN_ID
```

输出 `psa-hil-run-verification-v1` JSON，问题存在或命令失败时退出 1。
HTTP 对应 `GET /v1/runs/{id}/verify`。该接口检查 manifest、摘要、存在性及报告交叉一致性，
不重新求解，不判定策略正确，也不直接接收普通场景目录或 IEC104 的 `run.json`。
完整资源状态机、恢复与确定性要求由[服务 API](../../../psa-hil/docs/hil_service_api.md)维护。

## 环回、实时与硬件诊断

单馈线 `--loopback` 额外写 `OUT/<feeder_id>/waveform.bin` 与 `waveform_channels.csv`。
波形是无表头、按采样交错排列的 little-endian `f32`，通道表用 `channel,bus,phase` 定位；
采样周期取该次运行的 `dt_io_s`。波形由母线相电压幅值和相角按固定 50 Hz 合成，
当前不从场景额定频率自动改频。采样率约束见[运行选项](hil-input-reference.md#运行选项与组合)。
多馈线离线路径不生成这份环回波形。

`--realtime` 使用紧凑循环，除波形和相应报告外还写馈线目录的 `realtime_run.json`。
实时路径的 `waveform.bin` 在退出实时阶段后由逐拍物理帧重建，属于软件合成输出，不能当作硬件实测采样。
运行出错后可能只有诊断，没有完整物理表或波形；冷阶段失败也不保证产生运行诊断。
真实 EtherCAT 启动与校验还记录主站核验清单，其字段和资格边界见
[EtherCAT 配置](../../../psa-hil/docs/ethercat_config_v1.md)与[实时消费者](../../../psa-hil/docs/realtime-compact-consumers.md)。
墙钟环回、单步性能、整循环截止和真实 I/O 台架的证据分别记录，不能仅凭波形文件声明硬实时通过。

## 退出码与结论

| 入口 | 0 | 1 | 2 |
|---|---|---|---|
| 场景 / 扫描 / `--study` | 正常完成当前入口且没有失败断言 | 配置或运行错误 | 保护策略断言未通过 |
| 完整 RSS/DSS/rssbundle | 共享执行正常结束 | 解析、配置、运行或写出错误 | 不使用场景断言退出码 |
| IEC104 `controller` | 完整完成，或按步数限制正常提前结束 | 参数、配置或运行错误 | 不自动执行策略断言 |
| `verify-run` | 交付记录复核通过 | 复核不通过或参数/读取错误 | 不使用 |

普通场景没有执行策略判定时，退出 0 不说明断言通过；完整脚本没有数值比较时，
退出 0 不说明与外部参考一致。IEC104 还须检查 `status`、`committed_steps` 与 `total_steps`，
`partial` 不能写成完整时域验收；服务的运行终态与 verdict 也须分别读取。

标准通信 `drop_open`、`drop_close` 预期退出 2，其他通信案例预期退出 0。
24 项矩阵的 16 项保护通过与 8 项按声明失败分别保留，`matched_expectation` 与 `protection_passed` 不能混用。
通用 `ieee37_sweep`、`three_ieee37_virtual` 仍保留原有失败断言、退出 2；
详细预期从[通用场景](../hil/scenarios/README.md)、[保护](../hil/protection/README.md)、[通信](../hil/communication/README.md)查阅。

## 交付与验收边界

原始采样、命令记录、动作应用、断言与独立物理对标是不同层次的结论。
保护试验包与强耦合/通信/控制器的离线交付按各自固定清单复核，开发工具和身份规则见
[保护试验包](../../../psa-hil/docs/trial-package.md)与[统一离线交付](../../../psa-hil/docs/offline-delivery.md)。
交付 ZIP、冻结输入、结果和摘要属于运行产物，不回填为第二套案例输入，也不重算旧摘要冒充历史结果。

实际验证按[案例验收规则](example_acceptance.md)与各案例 README 执行，
常见错误见[HIL 排查](validation_and_troubleshooting.md#hil-入口与结果排查)。
