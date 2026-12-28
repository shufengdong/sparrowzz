# tensoreval-hil 使用说明

`tensoreval-hil` 是 eig-rs 中 `psa-hil` crate 的命令行程序，支持标准动态与保护场景、
完整脚本、外部 PLCC 闭环和实时循环。完整 RSS、DSS、rssbundle 与 `tensoreval` 共用执行库，
保留原求解、AOE、内嵌程序、多研究与结果后处理。
案例输入、运行说明和预期结果统一放在 [`hil/`](../hil/README.md)。

## 选择输入入口

| 要运行的内容 | 命令形态 | 输出参数 |
|---|---|---|
| 标准动态、保护或通信案例 | `tensoreval-hil --scenario FILE.toml` | `--out DIR` |
| 完整 RSS 的本地或同步外部执行 | `tensoreval-hil --df [--hil-config FILE] FILE.rss` | `--result-dir DIR` |
| 已准备好的 DSS 或便携包 | `tensoreval-hil FILE.dss`、`tensoreval-hil FILE.rssbundle` | `--result-dir DIR` |
| IEC104 文件试验 | `tensoreval-hil controller --config FILE.toml` | `--out DIR` |
| 服务化研究与存储中的模型 | `tensoreval-hil --study SPEC.json --data DIR` | 服务数据目录内的 `runs/` |

显式的场景、服务与 `controller` 入口分别使用自己的参数合同。
`--dss-to-rss`、`--audit-dss-results` 等转换与审计工具继续使用普通 `tensoreval`。
普通工具的研究选择参数不能原样搬到 HIL：这里的 `--study` 专指 `hil-study-v1` JSON。

### 只运行一个案例

通过文件路径选择案例，不需要另一个案例名参数。以下命令从 `sparrowzz/dss/hil` 目录执行，
假定程序已加入 `PATH`：

```bash
# 双馈线强耦合场景。
tensoreval-hil --scenario scenarios/coupled_ieee4.toml --out /tmp/hil-coupled
# 一项 IEEE37 保护案例；保留策略判定及逐拍证据。
tensoreval-hil --scenario protection/ieee37_fa_isolate.toml --report strategy-trace --out /tmp/hil-protection
# 一项通信异常案例；同时保存终端与通道审计。
tensoreval-hil --scenario communication/ieee13_latency.toml --report strategy-trace --audit --out /tmp/hil-latency
```

当前没有通用 `--case` 参数。场景中的 `[[cases]]` 用 `--sweep` 扫描；该参数运行已声明的全部用例，
不能据此选择其中一个。需要另一个用例集合时，复制一份场景配置并明确保留所需声明，
不覆盖维护中的原始案例。独立保护和通信案例已经拆为单项 TOML，直接选文件即可。
IEC104 通过对应目录的 `controller --config hil.toml` 选择案例；`--max-steps N` 只限制运行步数，
提前结束记录为 `partial`，不表示完成整个案例。

## 配置职责与路径基准

| 配置或资源 | 保存内容 | 解析基准 |
|---|---|---|
| RSS、DSS、rssbundle | 网络、时间轴、曲线、模型、求解参数和后处理 | 普通脚本资源按启动工作目录；bundle 内资源按包自身布局 |
| 场景 TOML，使用 `--scenario` | 馈线、解算时序、事件、终端、断言和扫描用例 | `feeders[].dss` 相对 TOML 所在目录 |
| 完整脚本的可选 `--hil-config` | 控制器身份、连接地址、超时及研究/模型分配 | 命令行文件与普通脚本资源仍按启动工作目录；配置不切换工作目录 |
| IEC104 的 `controller --config` | 连接、部署、测点和 `simulation` 文件声明 | `case_dir` 相对配置；案例资源相对 `case_dir`；共享物理规范内资源相对规范文件 |

这些配置即使同名为 `hil.toml`，也分别由所选入口解析，不能互换；它们不是同一案例的新旧配置副本。
必要的独立 TOML 继续保留，不要求把控制器、通信或接线信息塞进 RSS 表。
完整脚本的物理研究只维护在原 RSS/bundle 及其资源中。

标准场景目录包含 11 份通用场景、24 份保护配置和 24 份通信配置，共用相邻 `models/` 中的
16 个自包含 DSS。复制时保留配置目录与 `models/` 并列关系，即可在仓库外运行，
无需 Python、Cargo、原始标准模型目录或来源清单。来源清单和生成器供开发维护使用。
IEC104 和完整 RSS 的冻结案例应整体复制对应目录，并按其 README 指定的工作目录启动。

## 完整 RSS 与外部同步 PLCC

先进入完整脚本案例目录：

```bash
cd sparrowzz/dss/hil/rss_controller
# 本地执行只需要 tensoreval-hil。
tensoreval-hil --df ieee13.rss --result-dir /tmp/ieee13-local
```

需要外部同步控制时，在终端一执行：

```bash
tensoreval-hil --df --hil-config ieee13.toml ieee13.rss --result-dir /tmp/ieee13-remote
```

终端二执行：

```bash
plcc --sync-peer 127.0.0.1:24040 --bee-id plcc-pv-675
```

`--df` 与 `--dataframe` 等价；`--input NAME=FILE` 可绑定 CSV、Parquet、Excel 具名表，
不同名称可重复指定。DSS/bundle 独占位置输入；不能用 `--input` 覆盖 bundle 已冻结的输入。
`--output-format csv|parquet` 选择完整具名表导出；嵌套列使用 Parquet。
结果目录可已存在，同名结果会覆盖，建议每次选择新的目录。

多个研究通过输出变量名明确绑定。HIL 向选定控制器发送该研究实际加载的模型、测点和同步策略，
PLCC 回传真实扫描、动作及优化记录；物理引擎继续负责设备延时、候选回退和唯一状态提交。
未委派的模型继续本地运行，写入所有权仍统一校验。没有 AOE 生命周期的研究可正常本地执行，
不能通过配置凭空插入另一套控制逻辑。
完整参数、配置字段及线程约束见[完整输入合同](../../../psa-hil/docs/tensoreval-input.md)。

| 完整研究 | 输入与配置 | 已记录的验证范围 |
|---|---|---|
| [IEEE13 光伏调压](../strategies/ieee13_pv_voltage_control/README.md) | `hil/rss_controller/ieee13.rss` + `ieee13.toml` | 120 步；辐射状、Normal、Newton 本地/远端对比及独立 PLCC 闭环 |
| [IEEE123 双 AOE 微网](../strategies/ieee123_microgrid_aoe/README.md) | `hil/rss_controller/ieee123.rss` + `ieee123.toml` | KLU 后端完整 1440 步快照、真实优化记录和已提交状态对比 |

具体启动与端口见[完整脚本案例](../hil/rss_controller/README.md)。同步模式不启动 MQTT 服务。
IEC104 的部署、reset 与阶段回执采用另一份合同，命令见
[IEEE13 IEC104 案例](../hil/plcc_ieee13_input_change/README.md)和
[IEEE123 IEC104 案例](../hil/plcc_ieee123/README.md)。

## 报告模式与退出码

| 场景模式 | 结果 |
|---|---|
| 普通 `--scenario` | 各馈线目录中的逐拍 CSV 和 `report.md` |
| `--report strategy`，不扫描 | 输出根目录的 `strategy_report.json/.md`；不保留逐拍 CSV |
| `--report strategy-trace` | 策略报告和逐拍 CSV；仅限单馈线离线普通运行 |
| `--sweep --report strategy` | 输出根目录的 `sweep_report.json/.md`，包含各用例指标与判定 |
| `--audit` | 额外输出 `terminal_state.json`、`channel_trace.json`；支持单馈线离线普通运行或离线扫描 |
| `controller --config` | `run.log`、`run.json` 和后端实际物理结果；`--out` 必须不存在或为空 |

场景运行的退出码为：0 正常完成，1 配置或运行错误，2 保护断言未通过。
需要检查场景断言时，应选择策略报告或扫描入口；普通逐拍输出本身不执行策略报告的断言判定。
通信案例 `drop_open`、`drop_close` 预期退出 2；其他通信案例预期退出 0。
24 项通信矩阵中 16 项保护断言通过、8 项按声明失败；符合预期与保护通过必须分别记录。
通用 `ieee37_sweep`、`three_ieee37_virtual` 扫描当前也会退出 2，保留原有未通过断言，
不能因程序完成就记为保护验收通过。详细预期见[通用场景](../hil/scenarios/README.md)、
[保护案例](../hil/protection/README.md)和[通信案例](../hil/communication/README.md)。

`controller` 的退出 0 可包含按 `--max-steps` 提前结束，需同时查看 `run.json` 中的状态与实际结果。
完整 RSS 本地/同步输出使用共享执行器的结果规则，运行成功同样不代表已经完成独立数值对标。

## 二进制能力与开发构建

准备好相应二进制后即可运行案例；用户正常运行不需要执行生成器或本地构建。
下列开发构建命令在 eig-rs 根目录执行：

```bash
# 标准动态、保护与通信场景；不编入完整 RSS 和外部控制器入口。
cargo build -p psa-hil --release --no-default-features \
  --features psa/suitesparse-static --bin tensoreval-hil
# 完整脚本、同步 PLCC 与 IEC104 文件入口，使用 KLU 物理后端。
cargo build -p psa-hil --release --no-default-features \
  --features tensoreval-input,plcc-iec104,psa/suitesparse-static --bin tensoreval-hil
```

| 功能 | 构建时需要 |
|---|---|
| 完整 RSS/DSS/rssbundle | `tensoreval-input` |
| 完整脚本的外部同步 | 再加 `plcc-sync`；`plcc-iec104` 已包含它 |
| IEC104 文件试验 | `plcc-iec104`；对应 PLCC 需要 `with_mqttd` 提供内置 MQTT |
| EtherCAT 配置与实物主站 | `ethercat`，并准备真实设备的冻结配置 |
| 物理稀疏求解 | 按案例选择 KLU `psa/suitesparse-static` 或 MUMPS `psa/mumps-static` |
| AOE 的 MILP 优化动作 | 在实际执行该动作的进程启用 HiGHS，如 `eig-aoe/milp_highs-static` |

完整 RSS 在本地执行 MILP 时，HIL 本身需要优化后端；委派给 PLCC 后则由 PLCC 执行优化。
普通 `tensoreval` 的构建要求和物理/优化后端区分见[命令行参考](tensoreval_cli_reference.md#1-构建能力)。
PLCC 按运行方式选择构建，例如：

```bash
# 同步模式，含 MILP；不要求 MQTT。
cargo build -p plcc --release --no-default-features \
  --features eig-aoe/milp_highs-static --bin plcc
# IEC104 案例，包含内置 MQTT 与 MILP。
cargo build -p plcc --release --no-default-features \
  --features with_mqttd,eig-aoe/milp_highs-static --bin plcc
```

## 实时、服务与开发维护

`--realtime` 当前只支持单馈线；不指定 `--ethercat-config` 时使用墙钟节拍与软件环回，
指定后按冻结配置启动真实主站，启动失败不回退。`--loopback` 与 `--sweep` 互斥；
实时模式也不能与扫描组合。`--duration` 以秒覆盖场景时长，覆盖后重新校验工况曲线等约束。
`--cpu` 或 `--priority` 会显式请求实时预置，可能需要目标机权限；普通离线案例不需要这些选项。
完整 RSS 同步闭环不据此声明硬实时能力，实物和目标机时序验收遵从对应合同。

案例说明与模型来源随 [`hil/`](../hil/README.md) 保存；通用 API、服务及实现维护资料留在代码模块：

- [服务接口与任务产物](../../../psa-hil/docs/hil_service_api.md)
- [实时消费者接线](../../../psa-hil/docs/realtime-compact-consumers.md)
- [IEC104 文件仿真合同](../../../psa-hil/docs/plcc-iec104.md)
- [生成器与开发回归](../../../psa-hil/tests/README.md#标准案例资源维护)
- [保护试验包](../../../psa-hil/docs/trial-package.md)与[统一离线交付](../../../psa-hil/docs/offline-delivery.md)

输入和结果的常见错误见[验证与故障排查](validation_and_troubleshooting.md#hil-入口与结果排查)。
