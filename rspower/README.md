# RSPower 电力系统分析算法与案例

[技术导航](../docs/README.md) · [电力系统计算引擎产品](../products/power-system-engine.md) · [主配微仿真产品](../products/simulation-validation.md)

RSPower 采用 MATPOWER 风格的电网数据结构，以 RustScript 表达交流潮流、最优潮流、状态估计及相关数学算法。PSA TSA 使用经过身份校验的算法包组织主网求解会话、独立时序及周期最优潮流研究。

## 目录与技术入口

| 目录或文档 | 内容 |
| --- | --- |
| [data/](data/) | 母线、发电机、支路、成本等网络数据脚本，含 IEEE 和较大规模电网案例 |
| [lib/](lib/) | 导纳、潮流、状态估计及最优潮流等算法函数 |
| [adapters/](adapters/) | PSA TSA 调用 RSPower 的算法包适配入口 |
| [examples/](examples/) | 独立算法调用例子，如 [IEEE30 潮流](examples/runpf_case30.txt) |
| [tests/](tests/) | 算法与端到端测试脚本及参考比较工具 |
| [bench/](bench/) | 性能比较及基准数据，见[潮流性能记录](bench/PF_PERFORMANCE.md) |
| [docs/](docs/README.md) | 技术文档索引，含[最优潮流算法说明](docs/OPF.md)、输电网时序与主配微技术入口 |

## 选择计算入口

TensorEval 数值脚本模式用于执行适用的 RSPower 脚本，语法见 [RustScript 手册](../rustscript/docs/RustScript手册.md)。需要版本化的主网会话、模型导入、单断面计算和时序结果时，使用 PSA TSA 或 TensorEval 的 `ts_import_case`、`ts_runpf`、`ts_runopf` 和 `ts_time_series` DataFrame 入口。

算法包构建、输入输出五表、时间规则与数值后端要求见[输电网独立时序技术文档](../../psa/docs/rspower_transmission_timeseries.md)，该链接需要完整 `eig-rs` 工作区。状态估计算法的独立入口见 [runse.txt](lib/runse.txt) 与[状态估计测试](tests/test_runse.txt)。

## 从主网扩展至主配微联合研究

RSPower 为主网计算提供算法基础，PSA DSA 提供配网及微网的三相设备模型和求解能力。各网络通过母线、PCC、变比与功率电压映射建立耦合关系，见[主配微仿真技术导航](../docs/grid-simulation.md)。

- [IEEE118／IEEE123 主配协同](../dss/helics/td_tsa_dsa/README.md)，观察主网周期 OPF 与配网反馈。
- [IEEE118／IEEE34／ISource 主配微协同](../dss/helics/transmission_distribution_microgrid/README.md)，观察三层联合潮流及 PCC 交换。
- [TensorEval-HELICS 指南](../dss/docs/tensoreval-helics.md)，了解运行方式、输入和结果。
