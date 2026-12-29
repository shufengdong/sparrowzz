# RSPower 技术文档

[RSPower 目录与运行入口](../README.md) · [电力系统计算引擎产品](../../products/power-system-engine.md)

| 主题 | 参考资料 |
| --- | --- |
| 最优潮流与优化接口 | [OPF 算法、数学公式及实现范围](OPF.md) |
| 主网潮流、状态估计及函数库 | [算法函数和案例索引](../README.md#目录与技术入口) |
| 主网独立时序、算法包及 DataFrame 接口 | [PSA TSA 实现合同](../../../psa/docs/rspower_transmission_timeseries.md)，完整 eig-rs 工作区 |
| 主配微边界与联合研究 | [主配微仿真技术导航](../../docs/grid-simulation.md) |
| 性能与数学验证 | [潮流基准记录](../bench/PF_PERFORMANCE.md)、[数学求解案例](../../math/README.md) |

算法实现与数据脚本随 `lib/`、`data/`、`adapters/` 等目录维护，基准记录归 `bench/`，专门技术说明归本目录。入口和运行案例由上级 [README](../README.md) 统一导航。
