# 学习资源与案例接口核查草案

> 当前术语以[概念与工具说明](概念与工具说明.md)为准：RSS是我们创造的脚本语言，AOE是控制策略的结构化表达；ZJUDSS是系统，tensoreval是包含AOE运行引擎的工具。

> 仅用于规划新报告。用户已明确另一位agent正在修改案例和相关入口；本记录不接管其工作，也不将当前工作区视为最终交付。

## 工具体系与查阅顺序

| 层次 | 学习资源 | 阅读目的 | 对应页 |
|---|---|---|---|
| 完整系统 | [ZJUDSS说明](../../../../../zjudss/README.md)、[架构](../../../../../zjudss/docs/architecture.md) | 理解界面、Agent、实验资源、引擎调用和结果分析之间的关系 | 8、59 |
| 计算工具 | [tensoreval命令行参考](../../docs/tensoreval_cli_reference.md) | 执行模式、输入、功能构建、输出和错误语义 | 11、45、48、67 |
| 任务脚本 | [RSS语言参考](../../docs/rss_language_reference.md) | DataFrame声明图、输入别名、多结果解构和输出范围 | 47、49 |
| 电气函数 | [DSA函数参考](../../docs/dsa_function_reference.md) | 查找实际函数签名、参数顺序、默认结果与完整结果 | 13—26、48—50 |
| 数据处理 | [RSDss函数参考](../../docs/rsdss_function_reference.md) | 选择、筛选、关联、聚合、排序和列表达式 | 47、50、71 |
| 模型表结构 | [DataFrame字段参考](../../docs/dataframe_schema_reference.md) | 列类型、端子、单位、设备身份和输入约定 | 13—19、43、71 |
| 模型导入 | [DSS到RSS](../../docs/dss_to_rss.md) | 原始DSS、linked脚本与便携bundle的关系 | 9、46—49 |
| 控制机制 | [AOE自定义策略指南](../../docs/aoe_custom_strategy.md) | 通用QSTS策略包、点绑定、动作权限、执行审计及其边界 | 40—43、69 |
| 案例入口 | [案例README](../../strategies/ieee123_microgrid_aoe/README.md) | 当前复现方法、模型额定值、输出与范围 | 全篇 |
| 技术主线 | [案例技术介绍](../../strategies/ieee123_microgrid_aoe/docs/technical-guide.md) | 三相物理、优化、AOE、能量状态和结果解释 | 13—43 |
| 原始证据 | [已有结果报告](../../strategies/ieee123_microgrid_aoe/docs/history/results-report.md)、[审查与验证](../../strategies/ieee123_microgrid_aoe/docs/history/review-and-validation.md) | 理解验收层次、反例、低压样本与经济比较 | 26、51—58、73—74 |
| 实验演进 | [场景演化记录](../../strategies/ieee123_microgrid_aoe/docs/history/scenario-evolution.md) | 为什么修改压力场景、怎样保存失败及开发/验证身份 | 55、58、63 |

AOE电子书为用户指定的候选延伸资源：<https://sgool.zju.edu.cn/docs/lcc_in_action/>。正式列入学习页前核验可访问性与对应章节，机制定义和本案例实际执行能力分别注明来源。ZJUDSS网站用于结尾联系信息：<https://sgool.zju.edu.cn/zjudss/>。

## 当前核查与交付后对齐项

| 事项 | 规划时观察 | 制作前所需依据 |
|---|---|---|
| tensoreval身份 | ZJUDSS后端通过受控适配器调用计算内核 | 最终工具版本、功能和可分发入口 |
| 现有完整案例 | 现有README和冻结结果使用独立Rust示例运行器 | 另一位agent交付的tensoreval入口和完整调用 |
| 通用AOE入口 | 文档已有QSTS可选策略表及标准策略包合同 | 案例实际采用何种入口，不能直接假定专用points.json可当通用points.csv使用 |
| 完整日优化与协调 | 旧运行器包含优化器、两个AOE实例、实际物理反馈和能量账本 | 新入口实际公开能力、输入输出、错误和审计合同 |
| 优化位置 | 工作区存在将MILP动作置入AOE的修改资料，当前模型与既有清单并非全部一致 | 以最终代码、模型、说明与验收为准，不使用中间状态 |
| 恢复计时 | 已有说明记录五次合格分钟扫描，不等于首尾间隔精确300秒 | 最终实现的采样、计时、恢复和复位语义 |
| 状态续算 | 旧案例为独立快照加显式状态账本 | 新入口对SOC、PV投切、控制状态、模式切换的真实保存方式 |
| 输出 | 旧案例是CSV/JSON/NDJSON；ZJUDSS生产事实来源为Parquet | 新入口结果表、单位、键、格式与UI消费能力分别核验 |
| 界面教学 | ZJUDSS支持案例、资源、研究和结果工作台 | 本教学案例确实可导入、配置、执行和分析后才给操作成功截图 |
| 版本与发布 | 既有v1结果不能覆盖当前变动后的输入身份 | 最终输入与工具身份、发布位置、可访问资源和复验记录 |

本轮只读快照见 [source-audit.draft.json](source-audit.draft.json)。当前`aoes/grid.csv`和`points.json`与当时的`manifest.json`清单不一致，这是并行案例修改需要在交付后重新冻结的状态；不判定为新版本失败，也不改写或回滚。

## 必需图源与逐页分配

| 页码 | 资源 | 角色与保真要求 |
|---|---|---|
| 6、7、19 | [topology.svg](../../strategies/ieee123_microgrid_aoe/topology.svg) | 完整馈线、微网局部和负荷分组；严格保持实际连接和设备位置 |
| 18 | [phase-counterexample.svg](../../strategies/ieee123_microgrid_aoe/figures/phase-counterexample.svg) | 逐相反送反例；保留数据、单位、零线和方向 |
| 28 | [input-curves.svg](../../strategies/ieee123_microgrid_aoe/figures/input-curves.svg) | 场景与时间尺度；若新场景变化，按实际输入更新 |
| 51、52 | [tou__normal.svg](../../strategies/ieee123_microgrid_aoe/figures/tou__normal.svg) | 正常日与切换时窗；当前只作为v1证据 |
| 53、73 | [economic-comparison.svg](../../strategies/ieee123_microgrid_aoe/figures/economic-comparison.svg) | 全部场景与退化反例；不能只保留改善组 |
| 53 | [flat__normal.svg](../../strategies/ieee123_microgrid_aoe/figures/flat__normal.svg) | 具体退化日的轨迹解释 |
| 55 | [load-shedding.svg](../../strategies/ieee123_microgrid_aoe/figures/load-shedding.svg) | 压力输入、切复动作与关键供电 |
| 56 | [grid_forecast_error.svg](../../strategies/ieee123_microgrid_aoe/figures/grid_forecast_error.svg) | 预测误差及执行偏差 |

已有7份PNG同名预览已只读检查，长纵向多面板图不能直接缩小塞满一页；制作时依据教学问题分面板展示，并保留坐标和图例。SVG是原始矢量资源，不以生成式重画替代真实科学数据。

需在最终交付后补充：云遮局部图、修改策略前后对照、最终RSS与CLI实跑片段、成功与失败的真实输出样例、本案例实际ZJUDSS界面流程。此阶段不生成这些最终材料。

## 源码学习索引

- [现有案例运行器](../../../../psa/examples/ieee123_microgrid_aoe.rs)：理解时步、候选工作点和接受后的提交顺序；代码将随另一位agent交付更新。
- [物理适配](../../../../psa/examples/ieee123_microgrid/physics.rs)：端子、模式模板、实际P/Q与PCC量测。
- [能量账本](../../../../psa/examples/ieee123_microgrid/energy.rs)：功率方向、辅助消耗、效率和SOC更新。
- [控制适配](../../../../psa/examples/ieee123_microgrid/aoe.rs)：量测注入、策略执行及动作解释。
- [优化模块](../../../../psa/examples/ieee123_microgrid/optimizer.rs)：当前实现仅作定位；最终优化调用位置以交付为准。
- [构网端口](../../../../psa/src/dsa/devices/gfm_port.rs)、[逆变器电气实现](../../../../psa/src/dsa/devices/ibr.rs)：稳态近似、元数据、端子映射和限幅处理。
- [tensoreval入口](../../../../mems/src/bin/tensoreval.rs)：CLI分支与结果落盘。

报告中的公开概念使用ZJUDSS。内部目录名和源码标识只出现在查阅链接中，不替换仓库原路径。
