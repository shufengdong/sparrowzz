# 通用动态场景

本目录的 11 个 TOML 使用相邻 `../models` 中的自包含 DSS。以下命令从 `hil` 目录执行，
`tensoreval-hil` 已加入 `PATH`；普通运行不需要 PLCC 或生成器。

```bash
# 单馈线故障与原始逐拍输出。
tensoreval-hil --scenario scenarios/ieee37_fault.toml --out /tmp/hil-fault
# 启用终端策略断言并保留原始表。
tensoreval-hil --scenario scenarios/ieee37_terminal.toml --report strategy-trace --out /tmp/hil-terminal
# 扫描必须显式使用 --sweep；本配置含未通过断言，退出 2。
tensoreval-hil --scenario scenarios/ieee37_sweep.toml --sweep --report strategy --out /tmp/hil-sweep
```

| 配置 | 用途 | 运行参数 | 当前退出码 |
| --- | --- | --- | --- |
| `ieee37_fault.toml` | IEEE37 故障投入、清除和拓扑事件 | 普通运行 | 0 |
| `ieee37_terminal.toml` | 虚拟终端隔离故障，父级保持闭合 | `--report strategy-trace` | 0 |
| `ieee37_sweep.toml` | 同网多种故障用例 | `--sweep --report strategy` | 2 |
| `ieee4_controls.toml` | PV 限功率、储能、电容器和开关控制 | 普通运行 | 0 |
| `three_ieee37_virtual.toml` | 三条独立 IEEE37 馈线与终端 | `--sweep --report strategy` | 2 |
| `three_ieee4_split.toml` | 三个独立 IEEE4 会话 | 普通运行 | 0 |
| `three_ieee4_merged.toml` | 三个无电气耦合副本的并集 | 普通运行 | 0 |
| `three_ieee4_leak.toml` | 事件只作用于指定馈线 | 普通运行 | 0 |
| `ten_ieee4.toml` | 十条独立 IEEE4 馈线 | 普通运行 | 0 |
| `coupled_ieee4.toml` | 双馈线同网强耦合，联络开关断开及重合 | 普通运行 | 0 |
| `coupled_ieee4_sweep.toml` | 强耦合同网的故障和联络操作扫描 | `--sweep --report strategy` | 0 |

普通运行按馈线输出 `bus_voltage.csv`、`branch_current.csv`、`switches.csv`、`events.csv`、
`devices.csv` 和 `report.md`。非扫描的 `--report strategy` 只输出 `strategy_report.json`、
`strategy_report.md`，不写逐拍表；`strategy-trace` 仅支持单馈线离线普通报告，同时保留原始逐拍表。
扫描使用 `--sweep --report strategy`，只在输出根目录写 `sweep_report.json`、`sweep_report.md`，
各用例的指标和判定包含在同一份对比报告中。
CLI 的保护断言全部通过时退出 0，断言失败时退出 2；应结合报告判读。
当前冻结配置下，`ieee37_sweep.toml` 与 `three_ieee37_virtual.toml` 的扫描会返回 2，
报告中包含未通过的断言；迁移前后结果一致，不能记为保护验收全部通过。
详细网络来源、覆盖层与物理边界见[标准案例说明](../docs/standard-cases.md)。
