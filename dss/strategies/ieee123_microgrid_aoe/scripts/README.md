# 案例工具

工具统一放在本目录，运行输入仍位于上一级案例根目录。各程序按自身位置定位案例，从任意工作目录调用都不会把 `scripts/` 误当作输入目录。

| 用途 | 程序 |
|---|---|
| 准备电气模型和多场景输入 | `prepare_inputs.py` |
| 生成双AOE及点表 | `build_aoe_control.py`；`build_milp_model.py` 提供日前数学组件并保留旧生成入口 |
| 检查来源、场景及生成幂等性 | `test_case.py` |
| 冻结输入并批量运行 | `run_suite.py` |
| 独立电气与能量验收 | `analyze_results.py` |
| 日前优化及逐分钟迁移验收 | `verify_milp_migration.py`、`verify_strategy_migration.py` |
| 绘制拓扑与结果图 | `draw_topology.py`、`plot_results.py` |
| 生成结果报告与逐轮控制解读 | `write_report.py`、`write_control_walkthrough.py` |
| 生成本地交付清单 | `package_manifest.py` |

绘图依赖见 `requirements-plot.txt`，独立原生点检依赖见 `requirements-oracle.txt`。运行和构建步骤见 [案例入口](../README.md)，不需要为目录整理重新构建Rust或重跑全天仿真。

报告生成器会按文档实际输出位置重算相对链接。第三版报告写入 `docs/results-report-v3.md`，逐轮解读写入 `docs/control-trace-walkthrough.md`；历史报告放在 `docs/history/`。原始数值输出与冻结身份保持原路径。
