# HIL 输入参考

[主指南](tensoreval-hil.md) · [结果参考](hil-result-reference.md) · [案例资源](../hil/README.md)

本页集中说明 `tensoreval-hil` 各执行入口的参数、配置和资源路径。
完整 RSS/DSS/rssbundle 与 `tensoreval` 共用执行库；场景、IEC104 和服务研究分别按自己的合同装载。
案例的实际时间轴、端口和预期判定由对应案例说明维护，不能只按文件扩展名或同名参数互换配置。

## 入口与参数范围

| 输入 | 命令形态 | 输出参数 |
|---|---|---|
| 动态、保护或通信场景 | `tensoreval-hil --scenario FILE.toml` | `--out DIR` |
| 完整 RSS | `tensoreval-hil --df [--hil-config FILE] FILE.rss` | `--result-dir DIR` |
| 完整 DSS / rssbundle | `tensoreval-hil FILE.dss`、`tensoreval-hil FILE.rssbundle` | `--result-dir DIR` |
| IEC104 文件试验 | `tensoreval-hil controller --config FILE.toml` | 必填 `--out DIR` |
| 服务研究 JSON | `tensoreval-hil --study SPEC.json --data DIR` | 数据目录内的 `runs/` |
| HTTP/SSE 服务 | `tensoreval-hil serve --config SERVICE.toml` | 服务配置的数据目录 |

显式场景、服务、控制器入口各自解析参数，不共享一套通用选项。
`--study` 在 HIL 中指定 `hil-study-v1` JSON，不是普通 `tensoreval` 的研究选择器。
转换、DSS 审计等工具命令继续使用普通 `tensoreval`。`--help` 可查看当前程序的入口与选项，
实际可用能力还须与[构建功能](tensoreval-hil.md#二进制能力与开发构建)一致。

## 配置入口与路径基准

| 配置或资源 | 保存内容 | 解析基准 |
|---|---|---|
| `--scenario FILE.toml` | 馈线、时序、事件、终端、断言与扫描用例 | `feeders[].dss` 相对 TOML 所在目录 |
| 完整输入的可选 `--hil-config FILE` | 控制器身份、地址、超时与研究/模型分配 | 命令行文件与普通 RSS 资源按启动工作目录；配置不切换工作目录 |
| IEC104 的 `controller --config FILE` | 连接、部署、测点与 `simulation` 文件声明 | `case_dir` 相对配置文件；案例资源相对 `case_dir`；共享物理规范内资源相对规范文件 |
| `--study SPEC.json --data DIR` | 服务研究、模型 ID 与数据存储 | 按 `--data` 中已登记的模型与场景装载 |

这些配置即使都叫 `hil.toml`，也由所选入口解析，不能互换；它们不是同一案例的新旧配置副本。
必要的独立 TOML 继续保存通信、控制器和接线信息，不要求塞进 RSS 表。
完整脚本的物理研究只在原 RSS/bundle 及其资源中维护。bundle 内部资源遵循自身解析规则。

标准场景复制时保留 `models/` 与场景子目录的并列关系；IEC104 与完整 RSS 案例整体复制各自目录。
普通 RSS 的可搬移运行先进入案例目录，再按其 README 启动；不通过改写历史来源摘要修复路径。

## 场景 TOML

### 核心声明

| 声明 | 用途与约束 |
|---|---|
| `name` | 场景名，写入报告 |
| `mode` | 默认 `offline`；声明 `physical_dtu` 须使用 `realtime`，与 CLI 的墙钟循环选择分别定义 |
| `dt_io_s`、`dt_solve_s`、`duration_s` | 均为正有限秒数，`dt_io_s` 上限为 1 ms；求解周期是 I/O 周期的整数倍，时域必须足以完成至少一个求解拍 |
| `[[feeders]]` | `id`、`dss`；可声明 `source_scale`。独立馈线分会话推进 |
| `feeders[].coupled_session` | 相同会话合入同网求解；成员的 `buses`、`elements` 显式界定结果归属，事件保留组内完整流 |
| `tables` | 引擎结果表选择；省略时使用默认集合，显式选择必须包含 `BusVoltage`、`BranchCurrent`，动作确认与审计还需要 `Event`、`SwitchState` |
| `[[terminals]]` | `id`、`kind`、`feeder`、`owns` 与测量窗；按类型配置过流、重合闸或 FA 判据 |
| `[channel]` | 虚拟终端命令的延迟、抖动、丢包、超时与确定性抽样；必须有虚拟终端 |
| `[[profiles]]` | 时段负荷倍率；覆盖后仍须落在场景时域内 |
| `[[scripted_events]]` | 按仿真时刻声明故障、拓扑或设备事件及归属馈线 |
| `[[terminal_map]]`、`[[loopback_script]]` | DI 位到元件动作的绑定与环回位图时间线 |
| `[[assertions]]` | 判据、目标、时限和禁止动作；没有断言时仅输出指标 |
| `[[cases]]` | 扫描用例的故障、负荷、终端与通道覆盖项，只有加 `--sweep` 才逐用例运行 |
| `nominal_kv_ll`、`branch_ampacity_a`、`bus_load_kw` | 策略报告使用的电压基准、额定电流与失供估算参数；不应通过任意填值改变验收口径 |

字段详细类型与交叉约束由 `psa-hil/src/kernel/scenario.rs` 校验；
[通用场景](../hil/scenarios/README.md)、[保护](../hil/protection/README.md)、
[通信](../hil/communication/README.md)提供可运行输入。

TOML 的 `mode` 用于终端身份校验；CLI 的 `--realtime` 选择紧凑墙钟循环，不会改写该字段。
终端列表非空且 `mode = "realtime"` 时至少包含一个 `physical_dtu`，同一馈线元件只能由一个终端拥有，
DI 映射元件须由实物终端在 `owns` 中认领。纯虚拟终端场景使用 `offline`，需要墙钟环回时仍可加 `--realtime`。
未声明终端的场景保留原 DI 映射语义，不套用非空终端列表的认领要求。

### 运行选项与组合

| 参数 | 适用范围 |
|---|---|
| `--scenario FILE` | 选择一个场景文件；当前没有通用 `--case` 选择器 |
| `--out DIR` | 场景输出目录，默认 `./out` |
| `--report strategy` | 累计策略指标并判定断言，不保留普通逐拍 CSV |
| `--report strategy-trace` | 策略报告与逐拍 CSV；只支持单馈线离线普通运行 |
| `--sweep` | 执行该场景所有 `[[cases]]`；至少声明一个用例，不支持只选其中一个 |
| `--audit` | 单馈线离线普通运行或支持的离线扫描中导出终端与命令审计；不支持普通多馈线、环回或实时；强耦合会话扫描也不支持 |
| `--loopback` | 单馈线 I/O / 求解双层节拍与软件环回；不能与 `--sweep` 联用 |
| `--duration SECONDS` | 覆盖时长后重新校验事件、曲线等约束，不用于跳过未通过断言 |

扫描结果使用自身报告合同，普通运行不会自动执行 `[[cases]]`；输出区别见[场景结果](hil-result-reference.md#场景报告与逐拍表)。
需要另一个扫描集合时复制场景并保留需要的声明，不覆盖维护中的输入。
波形准备路径还有采样率下限：单馈线 `--loopback` / `--realtime` 以及多馈线非扫描运行要求
`round(1 / dt_io_s) >= 10000`，通常选 100 µs 或更小。不能只按 1 ms 的场景硬上限配置；
多馈线非扫描路径虽不写环回波形文件，其会话准备仍校验波形采样率。

## 完整 RSS、DSS 与 rssbundle

### 直接运行原输入

从 eig-rs 根目录执行，脚本的普通相对路径与 tensoreval 一样基于当前工作目录：

```bash
tensoreval-hil --df sparrowzz/dss/strategies/ieee13_pv_voltage_control/native/main.rss \
  --result-dir /tmp/ieee13-local

tensoreval-hil --df --input inputs=inputs.csv --input spec=spec.parquet \
  --result-dir /tmp/snapshot main.rss

tensoreval-hil --result-dir /tmp/bundle case.rssbundle
tensoreval-hil --result-dir /tmp/dss case.dss
```

`--df` 与 `--dataframe` 等价。多个 RSS 按命令行顺序拼接，保留原本的包含和末层具名结果规则。
`--input NAME=FILE` 共用 CSV、Parquet、Excel 读取器，重复名字在读取文件前报错。
DSS 和 bundle 都必须独占位置输入，且不能搭配 `--input`；bundle 的绑定由包内资源固定。
bundle 校验、重定位、输入 schema 和声明结果检查均调用 tensoreval 的同一个实现。

本地直接执行 DSS 保留共享执行器的原生计划能力，其中部分计划可以执行但不能导出为 RSS。
带 `--hil-config` 时必须先由转换器生成完整 RSS，再绑定具有 AOE 生命周期的研究；
无法转换或没有可绑定研究时直接报错，不回退为本地运行。已准备的 RSS/bundle 也须满足同样的研究绑定条件。

普通 Tensor/VM RSS 也共用原执行逻辑，不加 `--df`；该模式不支持具名 DataFrame 输入或结果目录。
完整参数与数据规则见 [tensoreval 参考](tensoreval_cli_reference.md)。

本入口兼容执行所需的基本参数，具体范围如下：

| 参数或入口 | 完整脚本模式 |
|---|---|
| `--df`、`--dataframe` | RSS DataFrame 模式；不加时执行普通 Tensor/VM |
| `--input NAME=FILE`、`--input=NAME=FILE` | RSS 命名表输入，可重复指定不同名称 |
| `--result-dir`、`--output-format` | 具名表导出，支持空格及等号写法 |
| `--verbose` | 具名表模式显示 schema；VM 模式打印执行统计，纯表达式图不使用此开关 |
| `--complex` | 接受原 CLI 的兼容参数，当前不改变数值类型选择 |
| `--` | 其后全部作为位置文件，允许以 `-` 开头的文件名 |
| `--hil-config` | HIL 专用的可选控制器配置，支持空格及等号写法 |
| `--dss-to-rss`、`--audit-dss-results` 等工具命令 | 继续使用普通 `tensoreval` |

具名结果的导出格式、目录覆盖与嵌套列限制见[完整脚本结果](hil-result-reference.md#完整脚本结果)。

### 外部同步配置

同一完整脚本接入外部同步 PLCC 时增加 `--hil-config`：

```bash
cd sparrowzz/dss/hil/rss_controller
tensoreval-hil --df --hil-config ieee13.toml ieee13.rss --result-dir /tmp/ieee13-remote
```

独立配置只声明 HIL 信息，也可以保存为同结构 JSON：

```toml
schema_version = 1
channel_listen = "127.0.0.1:24040"
startup_timeout_ms = 30000
request_timeout_ms = 5000

[[controllers]]
bee_id = "plcc-pv-675"
aoe_ids = [81003]
research = "native_summary"
```

| 字段 | 含义 |
|---|---|
| `schema_version` | 当前为 1 |
| `channel_listen` | HIL 等待控制器原生注册连接的地址 |
| `startup_timeout_ms` | 全部控制器注册和协议协商的总上限，默认 30000 ms |
| `request_timeout_ms` | 单次同步执行请求等待上限，默认 5000 ms |
| `controllers[].bee_id` | 与 PLCC 注册一致的身份 |
| `controllers[].aoe_ids` | 将脚本实际加载的哪些模型交给该控制器 |
| `controllers[].research` | 研究语句左侧任一输出变量名；仅一个可接入研究时可省略 |

模型、点绑定、时间轴、曲线、求解参数、候选事务和后处理仍来自原脚本及其资源。
可搬移案例位于[`sparrowzz/dss/hil`](../hil/README.md)，冻结资源已随案例提供，
从案例目录运行时不再依赖原策略目录或旧`psa-hil/examples`路径。
HIL 把该研究实际解析的模型、点元数据和同步策略发送给控制器；无需再维护模型文件路径副本。
旧文件中重复的物理声明应迁回 RSS/共享资源，不为新入口保留另一份完整物理配置。

同一程序包含多个研究时必须明确选择，不能按执行顺序猜测。一个研究的同一模型不能重复分配。
绑定语句的最外层调用须是下表列出的可控制函数；嵌套在其他表达式内的调用没有独立的研究绑定身份。
同一 `bee_id` 可分配给不同研究或不同模型，对应一条注册连接。
未委派的模型继续本地运行；PSA 原有模型、测点及写入所有权校验仍作用于完整策略集合。
被分配模型必须在远端真实扫描，否则本次执行失败，不用本地结果冒充外部控制成功。

### 可委派的研究与能力边界

| 脚本调用 | 外部同步 AOE |
|---|---|
| `ds_qsts`、`ds_radial_qsts`、`ds_newton_raphson_qsts` | 保留原算法、所有输入表、设备延时、结果选择及策略结果 |
| `ds_aoe_snapshot` | 保留初始化、提案、反馈、重试、物理校验和唯一状态提交 |
| `aoe_workflow` | 保留模型的多轮扫描、请求事务及真实求解器记录 |
| 静态、短路、谐波、数值处理等 | 继续普通执行；没有 AOE 生命周期的调用不能绑定为外部策略研究 |

原 DSS/bundle 不含 AOE 调用时仍能按原合同本地运行；`--hil-config` 不会凭空向物理研究插入另一套模型或控制逻辑。
bundle 中的 AOE 调用按同样的研究绑定和结果合同接入；资产可搬移性仍须符合原 bundle 合同。
Normal/Newton 的物理求解后端由 HIL 构建提供，模型的 MILP/NLP 后端由控制器构建提供。
本地未委派模型执行求解动作时，HIL 也须具备对应优化后端。

完整 RSS 模式用于普通仿真和同步闭环，不据此声明硬实时能力。紧凑实时循环仍走预分配接口，
其硬件与时序验收见 [实时消费者说明](../../../psa-hil/docs/realtime-compact-consumers.md)。

## IEC104 文件试验

`controller --config FILE --out DIR [--max-steps N]` 读取必要文件，不自动启动 PLCC。
输出目录必须不存在或为空；步数限制只截短运行，状态语义见[IEC104 结果](hil-result-reference.md#iec104-文件试验结果)。

所有输入路径相对`case_dir`解析；`case_dir`本身相对`hil.toml`所在目录解析。共享物理规范中的DSS模板、点目录等资源以物理规范文件所在目录为基准。修改文件声明即可改变案例，不需要Rust适配代码。

### 连接与控制器分配

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 连接配置版本，当前为1 |
| `case_dir` | 案例文件根目录 |
| `channel_listen` | HIL接受PLCC原生注册和配置请求响应的监听地址 |
| `output_dir` | 连接配置保留字段；正式入口实际输出以必填的`--out`为准 |
| `controllers[].bee_id` | 与PLCC注册身份一致，非空且唯一 |
| `controllers[].aoe_ids` | 从统一装载的AOE模型集合按ID选择，不指定文件名 |
| `controllers[].point_files` | PLCC原生测点CSV集合，同一控制器内合并点号与标签 |
| `controllers[].transport_file` | 原生`iec104c`通道CSV；PLCC作为客户端连接HIL监听端点 |
| `simulation.kind` | `time_series`或`snapshot`，必须且只能声明对应的物理配置段 |
| `simulation.aoe_files` | 从CSV解析的AOE文件集合；模型ID不能重复，分配的ID必须存在 |
| `simulation.wire_file` | 快照后端必需的逻辑点、三段传输、阶段token和模型回执映射 |

### 等待时间与容量

| 字段 | 单位与适用范围 |
| --- | --- |
| `timing.receive_window_ms` | 时序后端上送本步量测后的固定接收窗口，毫秒；快照后端不把它当阶段屏障 |
| `timing.startup_timeout_ms` | 配置部署/启动核对上限，毫秒；后续104就绪等待另以此值计算截止时间 |
| `timing.send_timeout_ms` | 单次104发送阶段上限，毫秒 |
| `timing.command_capacity` | 时序命令登记容量，1至65536；容量不足使运行失败，不静默丢弃指令 |

所有超时均使用本机单调时间，与物理仿真时间分开；增大窗口会增加运行耗时，不改变设备的仿真延时。共有`timing`字段在两种后端中均须合法，但快照推进使用下面的阶段超时。

### 时序物理输入

| `time_series`字段 | 含义 |
| --- | --- |
| `network_file` | BMOPF网络JSON |
| `study_file` | 时序研究参数JSON |
| `points_file` | PSA物理点目录CSV，与PLCC原生测点CSV分开 |
| `load_shape_file`、`shape_assignment_file` | 可选曲线及设备到曲线的绑定CSV |
| `ibr_columns` | 非空时只保留指定IBR列，避免导入器默认控制字段影响案例 |
| `ibr_initial_values` | 按列名指定所有IBR的有限数值初值 |

研究JSON包含`schema_version`、`mode`、`control_mode`、`steps`、`step_size_s`、`start_time_s`、`line_model`、`tol`、`max_iter`和`max_control_iter`。步长、起点及设备延时使用秒；求解模式由PSA支持范围决定。文件中的参数实际进入求解，不固定为IEEE13默认值。与OpenDSS参照对齐时显式使用`line_model="exact"`。

### 快照物理输入

| `snapshot`字段 | 含义 |
| --- | --- |
| `config_file` | 场景JSON或直接声明式物理规范；场景可引用`plant_file`和`constants_file` |
| `input_file` | 含`request_id`、`now_ms`、`dt_ms`及业务输入列的CSV |
| `study_end_ms` | 完整输入时域的结束时刻，毫秒 |
| `phase_timeout_ms` | 提案、反馈、提交阶段的本机等待上限，毫秒 |
| `initialization_timeout_ms` | 初始化阶段本机等待上限，毫秒 |
| `max_steps` | 默认最多执行的输入行数；CLI的`--max-steps`可覆盖，不改变完整时域 |
| `constants` | 覆盖场景和共享物理规范常量的键值表 |

输入请求ID非空且唯一，时钟为精确非负整数，步长为正且时间连续；第一行可以从非零时刻开始，最后一行必须恰好结束在`study_end_ms`。执行步数上限不得超过完整输入行数，提前结束记录为`partial`。

量测投影、控制器部署与阶段推进的详细语义见[IEC104 协议](../../../psa-hil/docs/plcc-iec104.md)。

时序后端使用辐射状潮流，快照后端沿用Newton。快照线路模型读取显式`para.line_model`，省略时默认`exact`。

## 服务研究与配置

`--study SPEC.json --data DIR` 按 `hil-study-v1` 的模型 ID、时域、终端、事件、用例、断言与输出选项运行。
先在数据目录中准备有效的模型资源，再提交 spec；它不直接读取完整 RSS，也不接受场景 TOML 的配置结构。
该入口与 `--scenario` 互斥，不支持场景的 `--loopback`、`--realtime`、`--sweep`、`--report`、`--audit`、`--duration`。
保留逐拍产物由 spec 的 `options.keep_timeseries` 控制。

`serve --config SERVICE.toml` 启动 HTTP/SSE 服务，配置监听、鉴权与数据目录。
HTTP 与 CLI 批量执行共用服务合同；完整 spec、模型登记、端点和版本规则见
[服务 API](../../../psa-hil/docs/hil_service_api.md)。服务运行的读取与复核见[服务结果](hil-result-reference.md#服务研究结果与复核)。

## 实时与 EtherCAT

| 参数或入口 | 行为与条件 |
|---|---|
| `--scenario FILE --realtime` | 紧凑实时循环，当前只支持单馈线；不能与扫描联用 |
| 不指定 `--ethercat-config` | 墙钟节拍与软件环回，用于功能回归，不作为目标机时序资格 |
| `--ethercat-config FILE` | 需 `ethercat` 功能；随 `--scenario --realtime` 启动真实主站，失败不回退 |
| `--cpu ID`、`--priority 1..99` | 需 `--realtime`；显式请求核绑定、`SCHED_FIFO` 与 `mlockall`，预置失败中止 |
| `--ethercat-config FILE --validate-config` | 只编译校验冻结配置，不打开网卡 |
| `--ethercat-config FILE --validate-hardware` | 打开主站完成启动核验后退出，失败不回退 |

两个校验入口互斥，不能与场景、服务或实时运行选项组合，可用 `--out` 指定核验输出。
冻结配置的 PDO、通道、DC 与启动约束见[EtherCAT 配置合同](../../../psa-hil/docs/ethercat_config_v1.md)，
目标机准备见[实时环境](../../../psa-hil/docs/rt_setup.md)。
完整 RSS 的同步 PLCC 闭环沿用完整脚本执行，不因配置了外部控制器就具有硬实时能力。

## 维护依据

本页是手写用户参考。参数变化须对照正式 CLI、`script::cli`、`kernel::scenario`、
`service::controller_study::simulation` 与服务 schema 同步更新；不从默认 feature 或案例名称推导能力。
执行库线程与远端状态协议见[模块合同](../../../psa-hil/docs/tensoreval-input.md)，
开发回归与资源维护见[测试说明](../../../psa-hil/tests/README.md)。
