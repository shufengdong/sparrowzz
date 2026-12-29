# PSA HELICS 自包含案例

[仿真工具文档](../docs/README.md) · [主配微仿真技术](../../docs/grid-simulation.md) · [主配微一体化仿真产品](../../products/simulation-validation.md)

本目录是 `tensoreval-helics` 的案例资源根，含完整模型、角色配置、控制曲线与算法包。使用具备相应能力的工具及其发行运行库即可运行，无需 Python、PYPOWER、Cargo、源码或外部 broker 程序。

`examples.json` 是全部原生运行变体的清单，`catalog.json` 继续记录已通过原发布门禁的两个 QSTS 案例；新增运行案例不借用其 published 声明。开发配方在 `distribution_microgrids/`，离线准备与参考审计在 `tools/`。

| 案例目录 | 运行入口 | 特征 |
|---|---|---|
| [single_feeder](single_feeder/README.md) | `cosim run` | 单馈线、声明式连续输入 |
| [two_feeders](two_feeders/README.md) | `cosim run` | 双馈线、同拍迭代控制 |
| [ev_grid_control/unmanaged](ev_grid_control/unmanaged/) | `cosim run` | 三车无管理充电 |
| [ev_grid_control/managed](ev_grid_control/managed/) | `cosim run` | FIFO 容量控制 |
| [ev_grid_control/voltage_dip](ev_grid_control/voltage_dip/) | `cosim run` | 低压停充与恢复 |
| [ieee34_one_microgrid](ieee34_one_microgrid/README.md) | `cosim run` | IEEE34＋一个 ISource 微网 |
| [ieee34_three_microgrids](ieee34_three_microgrids/README.md) | `cosim run` | IEEE34＋三个 ISource 微网 |
| [td_tsa_dsa](td_tsa_dsa/README.md) | `qsts td-run` | IEEE118／123，288 PF、96 OPF |
| [transmission_distribution_microgrid](transmission_distribution_microgrid/README.md) | `qsts hierarchical-run` | IEEE118／34／ISource，三个数值进程 |

```bash
tensoreval-helics capabilities --json
tensoreval-helics cosim run --case /data/helics/single_feeder --result-dir /data/runs/single
tensoreval-helics cosim run --case /data/helics/ev_grid_control/managed --result-dir /data/runs/ev
tensoreval-helics qsts td-run --case /data/helics/td_tsa_dsa --output /data/runs/td --deadline-s 600
tensoreval-helics qsts hierarchical-run --case /data/helics/transmission_distribution_microgrid --output /data/runs/tdm --deadline-s 600
```

通用 QSTS 也可使用 `qsts run --assets DIR --variant NAME --output-dir OUT`，或 `qsts run --model-config FILE --variant NAME --output-dir OUT`。单变体可省略 `--variant`，多变体必须显式选择；名称及微网数量由清单决定。仅准备模型时使用 `qsts prepare --model-config FILE --out NEWDIR [--cache-dir DIR]`，不会启动联邦。

所有案例可整体移动或改名、只读挂载；每次使用案例外的新输出目录。每个案例 README 给出步长、终点、报告和数值含义。`cosim` 还支持 `validate` 与 `replay`。

基础 RMS 需要 `native-helics`；QSTS 另需 数值求解后端；主配和主配微另需 主配研究能力。完整发行默认组合为 `native-helics,mumps`，HELICS 版本为 3.7.1，当前验收平台为 Linux x86_64。

`td_pypower` 运行时使用 Python/PYPOWER 求解主网，按约定保留在 eig-rs 的 `psa-helics/examples/td_pypower`，不纳入本次迁移。原生 TSA 案例仅开发准备／独立参考可能使用 PYPOWER，正常运行消费已随附资产。

生产运行保存联邦结果、全部 PCC／时点的反送电证据和通用逐负荷曲线记录；一体化参考对照与故障注入由开发测试／CI 显式执行，维持原验收门槛。资产与模型配置使用第 2 版，层级 `case.json` 使用第 2 版；RMS、`cosim` 外层案例和 TD 共同案例仍为第 1 版。

API 与表合同见 [应用 API](../docs/tensoreval-helics.md#docs-overview)，完整运行清单见 [examples.json](examples.json)。真实隔离验收由 eig-rs 的 `psa-helics/ci/accept-clean-env.sh` 执行：只挂工具、运行库、本次只读案例和输出，隐藏源码、Python、Cargo及其他案例。`env -i` 仅为环境预检，不替代文件系统隔离。
