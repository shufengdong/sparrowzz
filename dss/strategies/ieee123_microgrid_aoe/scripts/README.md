# 案例工具

离线生成、独立验收和历史工具放在本目录，当前原生薄入口位于 `../native/`，运行输入仍位于上一级案例根目录。各程序按自身位置定位案例，从任意工作目录调用都不会把 `scripts/` 误当作输入目录。

| 用途 | 程序 |
|---|---|
| 准备电气模型和多场景输入 | `prepare_inputs.py` |
| 生成双AOE及点表 | `build_aoe_control.py`；`build_milp_model.py` 提供日前数学组件并保留旧生成入口 |
| 检查来源、场景及生成幂等性 | `test_case.py` |
| 当前原生入口与批量运行 | `../native/run.sh`、`../native/run_suite.sh`；Shell只冻结身份并启动tensoreval |
| 离线展开通用配置与CSV输入 | `build_native_config.py` |
| 原生RSDss迁移独立验收 | `verify_native_migration.py`；`test_native_verifier.py` 用缺失/篡改验证身份与输入链接拒绝 |
| 历史专用示例基准批量运行 | `run_suite.py`，仅为历史重现和迁移对比保留 |
| 独立电气与能量验收 | `analyze_results.py` |
| 日前优化及逐分钟迁移验收 | `verify_milp_migration.py`、`verify_strategy_migration.py` |
| 绘制拓扑与结果图 | `draw_topology.py`、`plot_results.py` |
| 生成结果报告与逐轮控制解读 | `write_report.py`、`write_control_walkthrough.py` |
| 生成本地交付清单 | `package_manifest.py` |

绘图依赖见 `requirements-plot.txt`，独立原生点检依赖见 `requirements-oracle.txt`。当前运行和构建步骤见 [案例入口](../README.md)。运行期不依赖Python；这里的Python程序只用于离线配置展开、独立验收及历史结果分析。

报告生成器会按文档实际输出位置重算相对链接。第三版报告写入 `docs/results-report-v3.md`，逐轮解读写入 `docs/control-trace-walkthrough.md`；历史报告放在 `docs/history/`。原始数值输出与冻结身份保持原路径。
