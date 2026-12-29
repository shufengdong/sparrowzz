# HIL 案例

[仿真工具文档](../docs/README.md) · [控制器集成技术](../../docs/controller-integration.md) · [参考平台产品](../../products/reference-platform.md) · [仿真验证产品](../../products/simulation-validation.md)

本目录集中保存 `tensoreval-hil` 的运行案例。准备好对应功能的 `tensoreval-hil` 和必要的
`plcc` 二进制后即可运行；不需要 Rust example、Python 生成器或旧 `psa-hil/examples` 目录。
建议把两个程序加入 `PATH`。IEC104 和 RSS 命令在各案例目录执行；标准动态场景的命令在本目录执行。输入路径按对应配置合同解析。

| 案例目录 | 执行方式 | 默认时域 |
|---|---|---|
| [scenarios](scenarios/README.md) | 11 个动态场景，含单馈线、独立多馈线、强耦合与扫描 | 配置内声明 |
| [protection](protection/README.md) | IEEE13/34/37/123 各六类保护策略，共 24 项 | 160 步，每步 1 ms |
| [communication](communication/README.md) | 四系统各六类通信异常，共 24 项，含预期失败 | 160 步，每步 1 ms |
| [plcc_ieee13_input_change](plcc_ieee13_input_change/README.md) | 原生部署/reset + IEC104 时序闭环 | 120 步，每步 10 秒，设备延时 20 秒 |
| [plcc_ieee123](plcc_ieee123/README.md) | 双 AOE、IEC104 阶段回执与声明式物理快照 | 1440 个一分钟步，保留原 12 场景输入 |
| [rss_controller](rss_controller/README.md) | 完整 RSS，可本地 AOE 或外部同步 PLCC | IEEE13 120 步；IEEE123 1440 步 |

## 标准动态场景

在本目录执行，只需要 `tensoreval-hil`：

```bash
tensoreval-hil --scenario scenarios/coupled_ieee4.toml --out /tmp/hil-coupled
tensoreval-hil --scenario protection/ieee37_fa_isolate.toml --report strategy-trace --out /tmp/hil-protection
tensoreval-hil --scenario communication/ieee13_latency.toml --report strategy-trace --audit --out /tmp/hil-communication
```

模型放在 [models](models/README.md)，由 TOML 通过 `../models/` 引用。复制标准案例时保留
`models` 与所需的 `scenarios`、`protection`、`communication` 子目录并列关系，即可在仓库外运行，
无须 Cargo、Python、原始标准系统目录或来源清单。各 README 说明扫描参数、预期退出码及结果文件。
[标准来源与覆盖层](docs/standard-cases.md)随资源维护；生成与开发回归见
[模块测试说明](../../../psa-hil/tests/README.md)。

## IEC104 案例

以 IEEE13 为例，终端一进入案例目录后执行：

```bash
tensoreval-hil controller --config hil.toml --out /tmp/hil-ieee13-run
```

终端二进入同一案例目录后执行：

```bash
EIG_CONFIG_PATH="$PWD/plcc.conf" plcc
```

IEEE123 使用其目录内相同的两个命令，并选择新的输出目录，例如 `/tmp/hil-ieee123-run`。
完整运行使用原配置时间轴；需要明确的短程试运行时可加 `--max-steps N`，结果记录为 `partial`。
HIL 等待控制器连接、部署和 reset 后开始求解；结束后 PLCC 进程由运行者停止。

## 完整 RSS 案例

进入 `rss_controller` 后，本地执行只需要一个程序：

```bash
tensoreval-hil --df ieee13.rss --result-dir /tmp/rss-ieee13
```

外部同步控制使用两终端：

```bash
# 终端一。
tensoreval-hil --df --hil-config ieee13.toml ieee13.rss --result-dir /tmp/rss-ieee13-remote

# 终端二。
plcc --sync-peer 127.0.0.1:24040 --bee-id plcc-pv-675
```

IEEE123 的入口为 `ieee123.rss`，配置为 `ieee123.toml`，具体命令见对应 README。
RSS 目录包含运行所需的冻结资源，复制该目录后不需要再取得原策略目录。

## 二进制能力与运行目录

| 用途 | `tensoreval-hil` 需要的功能 | `plcc` 需要的功能 |
|---|---|---|
| 标准动态、保护与通信场景 | 基础场景入口 | 不需要 |
| IEC104 文件案例 | `plcc-iec104`；IEEE123 额外需要原生稀疏后端 | `with_mqttd`；IEEE123 优化额外需要 HiGHS |
| 完整 RSS 本地执行 | `tensoreval-input`；IEEE123 需要原生稀疏与本地 HiGHS | 不需要 |
| 完整 RSS 外部同步 | `tensoreval-input,plcc-sync`；IEEE123 需要原生稀疏后端 | 同步模式；IEEE123 优化额外需要 HiGHS |

原生稀疏后端可选择 KLU 或 MUMPS。IEC104 配置中的 MQTT 由 PLCC 内置提供，不需要第三个
broker 进程。同步模式不启动 MQTT、数据库或 HTTP 服务。
HIL 输出目录按对应入口规则使用；IEC104 的 `--out` 须不存在或为空。
PLCC 在案例目录下创建其配置指定的独立运行目录，不应覆盖案例输入。
各组默认端口有重叠，同一时刻运行一组；并行实验应在各自复制的配置中调整地址和端口。

模型、曲线、物理时间轴和策略保持原案例语义。必要的独立 `hil.toml` 继续描述通信与控制器分配，
不要求把这些信息塞进 RSS 表。历史 `source.json`、`derivation.json` 和 `reference/` 仅用于追溯，
其中原来源路径与摘要保持原样，不参与正常启动。

工具选择和开发构建见[HIL 主指南](../docs/tensoreval-hil.md)，配置字段与路径见
[输入参考](../docs/hil-input-reference.md)，报告、退出码与复核见[结果参考](../docs/hil-result-reference.md)。

## 迁移验证

2026-12-27 将 11 个标准动态场景复制到仓库外，仅保留 TOML/DSS，通过正式 CLI 与迁移前配置
逐项对照。全部退出码一致：9 项退出 0，`ieee37_sweep` 与 `three_ieee37_virtual` 扫描退出 2，
保留原有未通过断言。59 份配置除模型相对路径外语义一致，16 个 DSS 与来源清单字节保持不变。

2026-12-25 将各案例复制到仓库外目录，使用 KLU 后端的 `tensoreval-hil` 与启用 HiGHS、
内置 MQTT 的 `plcc` 进行真实进程验证，运行时未调用 Cargo、Python 或原策略目录。

| 入口 | 已验证范围 | 结果 |
|---|---|---|
| IEEE13 完整 RSS，本地执行 | 120 步，仅使用 `tensoreval-hil` | 完整导出原生结果 |
| IEEE13 完整 RSS，外部同步 PLCC | 120 步 | 双方正常退出，导出十表 |
| IEEE13 IEC104 文件案例 | 120 步，含部署、reset 与实际无功响应 | `completed` |
| IEEE123 完整 RSS，外部同步 PLCC | 1440 步，最终提交计数 1440 | 双方正常退出，导出六表与真实优化记录 |
| IEEE123 IEC104 文件案例 | 初始化及 2 步短程运行 | `partial`，不代表全日验收 |

迁移相关 Rust 回归 67 项、开发工具测试 19 项通过。20 个 RSS 冻结资源与原来源的字节摘要一致；
IEC104 案例的原运行输入和历史参照保持原样。
