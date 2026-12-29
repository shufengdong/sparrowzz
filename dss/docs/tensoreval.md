# tensoreval：单进程分析与策略仿真

[三个工具总索引](README.md) · [HIL](tensoreval-hil.md) · [HELICS 联合仿真](tensoreval-helics.md)

[RSPower 主网算法与调用入口](../../rspower/README.md) · [电力系统计算引擎产品](../../products/power-system-engine.md)

`tensoreval` 在同一进程中执行网络分析、时序或事件推进、AOE 策略与结果后处理。
需要独立运行潮流、QSTS、短路、谐波、RMS 暂态，或比较本地策略时，从本页开始。

## 适用需求与入口

主网潮流、最优潮流与时序研究使用 RSPower 数值脚本或 TSA DataFrame 入口，具体见[RSPower 技术索引](../../rspower/README.md)。主配微联合研究见[主配微技术导航](../../docs/grid-simulation.md)。

| 需求 | 输入与入口 | 继续阅读 |
|---|---|---|
| 运行仓库已有分析或编写自己的研究 | `--df FILE.rss` | [RSS 语言](rss_language_reference.md)、[仿真配方](simulation_recipes.md) |
| 执行受支持的原始 OpenDSS 研究 | `FILE.dss` | [兼容矩阵](opendss_compatibility_matrix.md)、[CLI 参考](tensoreval_cli_reference.md) |
| 搬移已冻结的完整研究与资源 | `FILE.rssbundle` | [发布案例](../rssbundle/docs/README.md) |
| 编写或替换 AOE 控制与优化策略 | 完整 RSS，显式调用策略入口 | [AOE 策略](aoe_custom_strategy.md)、[工作流与物理快照](native_workflow_reference.md) |
| 将 DSS 转换为 RSS 或便携包 | `--dss-to-rss` | [严格转换](dss_to_rss.md) |
| 从 OpenDSS Python 业务循环迁移 | 先整理研究与状态，再编写 RSS | [迁移指南](opendss_to_rss.md) |

普通 Tensor/VM 脚本不加 `--df`，按相应语言路径执行；表格研究使用 DataFrame 模式。
完整命令行、支持的参数组合与失败条件见[CLI 参考](tensoreval_cli_reference.md)。

## 最小运行流程

以下命令在 名为 `sparrowzz` 的资源目录的上一级执行，假定 `tensoreval` 已在 `PATH` 中。
先运行 IEEE13 静态潮流并完整保存结果：

```bash
tensoreval --df --result-dir /tmp/ieee13-pf \
  sparrowzz/dss/basic/ieee13_power_flow.rss
```

需要便携暂态研究时，可直接运行已发布的 Distance 保护包：

```bash
tensoreval --result-dir /tmp/distance-dynamic --output-format parquet \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
```

普通 RSS 内的相对资源及本地 `#include` 按启动工作目录解析；只复制脚本不保证资源完整。
便携包需复制整个 `.rssbundle` 目录，执行器按包合同校验、重定位并装载资源。
不要只取出 `main.rss` 后把它当成可独立搬移的全部输入。

需要绑定外部表时，使用 `--input NAME=FILE`；多个不同名称可重复指定。
绑定名称与脚本变量一致，CSV、Parquet、Excel 的装载与类型规则见
[命令行 DataFrame 输入](tensoreval_cli_reference.md#21-命令行-dataframe-输入)。

## 选择分析与本地策略

同一份电气模型可以用于不同分析，具体研究由 RSS 函数、参数表或受支持的 DSS 命令流声明。
Normal/电流注入法、辐射状和 Newton 是算法选择；策略、短路与暂态是研究内容，不能相互替代。
独立 RMS 暂态可由本工具执行，不要求先进入 HIL 或 HELICS。

- 静态、QSTS、短路、谐波等按[仿真配方](simulation_recipes.md)与[DSA 函数](dsa_function_reference.md)组织。
- 直接保留 DSS 研究命令时，先核对[转换与执行合同](dss_to_rss.md)，不要给模型片段随意补造研究。
- 同进程 AOE 使用模型、点绑定和显式策略表；优化动作还需相应后端。
- 需要外部 PLCC 真正执行策略时，转到 [HIL 完整脚本](tensoreval-hil.md#完整-rss-与外部同步-plcc)，物理研究仍可沿用同一份 RSS。
- 需要拆为 federate 交换数据并协调时间时，使用 [HELICS 案例](tensoreval-helics.md)，按角色配置准备研究。

## 结果与验收

通过 `--result-dir` 保存脚本实际请求的具名结果，按表名、稳定键、时间轴和行覆盖检查输出。
文件格式、嵌套列、覆盖与失败规则统一见[输出协议](tensoreval_cli_reference.md#3-输出协议)。
普通运行、有效物理输出与固定 OpenDSS 对标按[案例验收规则](example_acceptance.md)分别判断；
具体数值范围以案例证据为准。

## 二进制能力

按案例选择分析功能、物理稀疏与优化后端，再准备相应程序。
常规、辐射状及优化后端的版本要求见[运行能力](tensoreval_cli_reference.md#1-运行能力)；
策略工作流的后端需求见[原生工作流](native_workflow_reference.md)。

## 下一步

- 按需求生成脚本：[智能体指南](agent_quickstart.md)。
- 核对表、单位与结果：[DataFrame schema](dataframe_schema_reference.md)和[机器目录](catalog/README.md)。
- 排查解析、求解与输出：[验证与故障排查](validation_and_troubleshooting.md)。
- 查看已维护资源：[根案例](../README.md#案例说明)、[策略案例](../strategies/README.md)、[便携包](../rssbundle/docs/README.md)。
