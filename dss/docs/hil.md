# tensoreval-hil 使用说明

`tensoreval-hil` 是 eig-rs 中 `psa-hil` crate 的命令行程序。它与 `tensoreval` 共用完整
RSS、DSS 和 rssbundle 执行库，保留原求解、AOE、内嵌程序、多研究与结果后处理。

## 输入和独立配置

| 内容 | 保存位置 |
|---|---|
| 网络、时间轴、曲线、模型、求解参数和后处理 | 原 RSS/rssbundle 及其引用资源 |
| 外部控制器身份、连接地址、超时及研究/模型绑定 | 必要的独立 `hil.toml`，通过 `--hil-config` 指定 |

不强制把 HIL 通信配置改为 RSS 表；同一物理研究只维护一份。
`--df` 与 `--dataframe` 等价，`--input NAME=FILE` 共用 CSV、Parquet、Excel 读取器，
`--result-dir` 和 `--output-format csv|parquet` 保留具名结果导出规则。
DSS/bundle 独占位置输入；bundle 固定输入、摘要校验和重定位沿用普通 tensoreval 合同。
`--dss-to-rss`、`--audit-dss-results` 等工具命令继续由普通 `tensoreval` 提供；
完整脚本参数范围及库调用线程约束见 [输入合同](../../../psa-hil/docs/tensoreval-input.md)。

案例统一位于 [`hil/`](../hil/README.md)，包含运行所需的文件，可整体复制运行。
以下命令先进入完整 RSS 案例目录：

```bash
cd sparrowzz/dss/hil/rss_controller

# 本地原生执行。
tensoreval-hil --df ieee13.rss --result-dir /tmp/ieee13-local

# 外部同步执行；在另一终端运行对应 PLCC 命令。
tensoreval-hil --df --hil-config ieee13.toml ieee13.rss --result-dir /tmp/ieee13-remote
plcc --sync-peer 127.0.0.1:24040 --bee-id plcc-pv-675
```

多个研究通过输出变量名明确绑定；选中的 AOE 使用原脚本实际加载的模型、测点和策略。
控制器回传本次真实扫描与优化记录，原物理引擎负责设备延时、候选回退和唯一状态提交，
脚本后处理消费原生结果表。未委派模型继续本地执行，写入所有权仍统一校验。
没有 AOE 生命周期的研究可正常本地运行，不能通过配置凭空插入另一套控制逻辑。

## 标准动态场景与保护测试

标准动态场景、保护策略、通信异常及其模型分别放在 `hil/scenarios`、`hil/protection`、
`hil/communication`、`hil/models`，运行说明、预期行为和结果解读随案例保存。
在 `sparrowzz/dss/hil` 目录执行：

```bash
tensoreval-hil --scenario scenarios/coupled_ieee4.toml --out /tmp/hil-coupled
tensoreval-hil --scenario protection/ieee37_fa_isolate.toml --report strategy-trace --out /tmp/hil-protection
```

这些场景只需要 `tensoreval-hil`。复制时保留模型与配置目录并列关系，配置中的 `../models/`
相对 TOML 所在目录解析。无需运行生成器或读取原始标准系统目录。
场景选择、扫描参数与预期退出码见[案例索引](../hil/README.md)，开发者 Cargo 回归和生成器维护见
[模块测试说明](../../../psa-hil/tests/README.md)。

## 二进制能力与开发构建

用户准备好相应二进制后即可运行，不需要本地构建。IEC104 案例还要求 PLCC 包含内置 MQTT，见 [案例总览](../hil/README.md)。

```bash
cargo build -p psa-hil --release --no-default-features \
  --features tensoreval-input,plcc-sync --bin tensoreval-hil

# IEEE123 的 Newton 物理求解可使用 KLU，也可选择 psa/mumps-static。
cargo build -p psa-hil --release --no-default-features \
  --features tensoreval-input,plcc-sync,psa/suitesparse-static --bin tensoreval-hil

# 含优化动作的控制器需提供 HiGHS。
cargo build -p plcc --release --no-default-features \
  --features eig-aoe/milp_highs-static --bin plcc
```

| 完整研究 | 原生入口与 HIL 配置 | 验证范围 |
|---|---|---|
| [IEEE13 光伏调压](../strategies/ieee13_pv_voltage_control/README.md) | `hil/rss_controller/ieee13.rss` + `ieee13.toml`，含闭合运行资源 | 120 步；辐射状、Normal、Newton 本地/远端对比及独立 PLCC 进程闭环 |
| [IEEE123 双 AOE 微网](../strategies/ieee123_microgrid_aoe/README.md) | `hil/rss_controller/ieee123.rss` + `ieee123.toml`，含原 CSV/声明式配置/主脚本的冻结副本 | KLU 后端完整 1440 步快照、真实优化记录和已提交状态对比 |

配置字段、协议边界与验证条件见 [完整输入合同](../../../psa-hil/docs/tensoreval-input.md)，
两个案例的启动命令见 [共享脚本案例](../hil/rss_controller/README.md)。

## 其他运行入口

保护场景 `--scenario`、服务研究 `--study`/`serve` 和紧凑实时循环继续使用各自的合同，
见 [PSA-HIL 总览](../../../psa-hil/README.md)、[服务接口](../../../psa-hil/docs/hil_service_api.md)
和 [实时消费者接线](../../../psa-hil/docs/realtime-compact-consumers.md)。
`controller --config` 提供独立的 IEC104 文件试验，其测点部署与阶段约定见
[IEC104 运行说明](../../../psa-hil/docs/plcc-iec104.md)。
完整 RSS 同步闭环不据此声明硬实时能力；硬件与时序验收遵从原实时入口合同。
