# tensoreval-hil：保护、外部控制与实时

[三个工具总索引](README.md) · [输入参考](hil-input-reference.md) · [结果参考](hil-result-reference.md)

`tensoreval-hil` 是 eig-rs 中 `psa-hil` crate 的命令行程序，支持标准动态与保护场景、
完整脚本、外部 PLCC 闭环和实时循环。完整 RSS、DSS、rssbundle 与 `tensoreval` 共用执行库，
保留原求解、AOE、内嵌程序、多研究与结果后处理。
案例输入、运行说明和预期结果统一放在 [`hil/`](../hil/README.md)。

## 适用需求

- 在真实物理求解上验证虚拟终端、开关动作、保护断言与通信异常。
- 让外部 PLCC 通过原生同步协议或 IEC104 参与控制，观察量测、策略、命令与物理反馈。
- 将模型接入 I/O 节拍、软件环回或真实 EtherCAT 主站，按对应合同验证实时与硬件行为。
- 通过服务研究、模型存储和批量任务管理既有 HIL 场景。

完整 RSS 路径也可本地执行，便于同一研究切换本地与外部控制。
只需独立分析或本地 AOE 策略时从 [`tensoreval`](tensoreval.md) 开始；
研究需要多个 federate 协同推进时从 [`tensoreval-helics`](tensoreval-helics.md) 开始。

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

场景、完整 RSS 同步配置和 IEC104 配置分别保存所需声明，不能因都叫 `hil.toml` 就互换。
必要的独立 TOML 继续保留，物理研究只维护在原 RSS/bundle 及资源中。
参数、字段、路径解析和复制规则统一见[输入参考](hil-input-reference.md#配置入口与路径基准)。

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

完整 RSS 的 DataFrame 模式、具名表绑定与导出遵循共享执行器；
参数与分配配置见[完整输入](hil-input-reference.md#完整-rssdss-与-rssbundle)，
导出与覆盖规则见[完整脚本结果](hil-result-reference.md#完整脚本结果)。

多个研究通过输出变量名明确绑定。HIL 向选定控制器发送该研究实际加载的模型、测点和同步策略，
PLCC 回传真实扫描、动作及优化记录；物理引擎继续负责设备延时、候选回退和唯一状态提交。
未委派的模型继续本地运行，写入所有权仍统一校验。没有 AOE 生命周期的研究可正常本地执行，
不能通过配置凭空插入另一套控制逻辑。
可委派研究和分配规则见[同步配置](hil-input-reference.md#外部同步配置)，
开发线程与状态协议见[模块合同](../../../psa-hil/docs/tensoreval-input.md)。

| 完整研究 | 输入与配置 | 已记录的验证范围 |
|---|---|---|
| [IEEE13 光伏调压](../strategies/ieee13_pv_voltage_control/README.md) | `hil/rss_controller/ieee13.rss` + `ieee13.toml` | 120 步；辐射状、Normal、Newton 本地/远端对比及独立 PLCC 闭环 |
| [IEEE123 双 AOE 微网](../strategies/ieee123_microgrid_aoe/README.md) | `hil/rss_controller/ieee123.rss` + `ieee123.toml` | KLU 后端完整 1440 步快照、真实优化记录和已提交状态对比 |

具体启动与端口见[完整脚本案例](../hil/rss_controller/README.md)。同步模式不启动 MQTT 服务。
IEC104 的部署、reset 与阶段回执采用另一份合同，命令见
[IEEE13 IEC104 案例](../hil/plcc_ieee13_input_change/README.md)和
[IEEE123 IEC104 案例](../hil/plcc_ieee123/README.md)。

## 报告模式与退出码

普通场景保留逐拍 CSV；需要判定断言时选择 `--report strategy` 或扫描。
单馈线离线运行需要同时保留判定与原始证据时用 `--report strategy-trace`，需要终端/通信审计再加 `--audit`。
完整报告矩阵、退出码、预期失败、`partial` 与服务复核统一见[结果参考](hil-result-reference.md)。
运行完成、策略通过和数值对标分别记录；普通逐拍输出本身不执行策略断言判定。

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

实时入口使用 `--scenario FILE --realtime`，只支持单馈线；无 EtherCAT 配置时使用墙钟软件环回。
服务批量使用 `--study SPEC.json --data DIR`，HTTP/SSE 服务使用 `serve --config SERVICE.toml`。
选项组合与硬件校验见[输入参考](hil-input-reference.md#实时与-ethercat)，
诊断、波形与运行复核见[结果参考](hil-result-reference.md)。
完整 RSS 同步闭环与目标机硬实时验收分别按各自合同判断。

案例说明与模型来源随 [`hil/`](../hil/README.md) 保存；通用 API、服务及实现维护资料留在代码模块：

- [服务接口与任务产物](../../../psa-hil/docs/hil_service_api.md)
- [实时消费者接线](../../../psa-hil/docs/realtime-compact-consumers.md)
- [IEC104 文件仿真合同](../../../psa-hil/docs/plcc-iec104.md)
- [生成器与开发回归](../../../psa-hil/tests/README.md#标准案例资源维护)
- [保护试验包](../../../psa-hil/docs/trial-package.md)与[统一离线交付](../../../psa-hil/docs/offline-delivery.md)

输入和结果的常见错误见[验证与故障排查](validation_and_troubleshooting.md#hil-入口与结果排查)。
