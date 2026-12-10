# 含构网型逆变器的配微协同仿真实验

## 当前交付

75页可编辑教学PPT已对齐完整第三版案例：66页正文、9页附录。保留浙大蓝、教学密度版、可编辑文字/公式/命令与原生SVG，全部备注与逐页讲稿对应。原7张待对齐页面已补齐，正文与图表采用第三版真实结果。

- [最终PPT](含构网型逆变器的配微协同仿真实验.pptx)
- [PDF预览](含构网型逆变器的配微协同仿真实验.pdf)
- [逐页讲稿](speech.md)
- [逐页思路与讲稿](逐页思路与讲稿.md)
- [首次操作指南：下载、运行、结果与场景切换](首次操作指南.md)
- [实验手册](实验手册.md)
- [课堂练习与自检](课堂练习与自检.md)
- [大纲](outline.md)、[最终检查](verification.json)、[案例完成对齐记录](finalization_report.json)

旧生产稿保留在`drafts/before_case_v3_completion/`；此前风格及密度修订的备份也保留。

## 概念与工具

RSS是我们创造的脚本语言，AOE是控制策略的结构化表达；ZJUDSS是系统，tensoreval是包含AOE运行引擎的工具。第8页介绍概念，第9页介绍系统、工具与引擎的包含关系，详见[概念与工具说明](概念与工具说明.md)。

本课快照实验通过tensoreval执行RSS，输出Parquet；完整日当前通过案例示例调用公开AOE事务驱动，输出CSV/JSON/NDJSON。完整日控制业务已迁入双AOE CSV；案例示例加载输入、调用驱动并记录，不保留专用调度控制循环。两类真实入口的命令、工作目录和结果格式在手册中分别说明。

## 已核对与实际复跑

- 只读重验第三版全部24条完整日原始数据：34560个接受分钟、43815次候选潮流；电气、能量、阶段审计及与第二版逐分钟对照通过，见[重验记录](experiments/v3-handoff-checks/verification.json)。
- 另行实际复跑正常日1440分钟：量测与设备两表逐项一致，初始化MILP 1次、能量提交1440次，见[正常日复跑](experiments/aoe-v3-replay/verification.json)。
- 另行实际完成保持门槛300→180秒对照：两组各提前2分钟恢复，普通/重要合计少失供约7.195 kWh、购电多约2.34元，动作仍4次、关键失供0，独立电气与能量验收通过，见[对照实验](experiments/aoe-v3-variant/verification.json)。
- 当前第三版路径的tensoreval并/离网、100/300 kW、三结果最小脚本及错误请求均重新执行，见[快照检查](experiments/tensoreval-snapshot/script-replay-checks.json)和[出力及请求检查](experiments/tensoreval-snapshot/v3-path-checks.json)。

第30页展示08:30同一分钟14次真实候选。拒绝轮最低相功率从真实反馈写入反算，接受轮来自实际量测，来源区分见[原始说明](assets/case-v3/docs/control-trace-walkthrough.md)。

## 结果范围

第三版逐相反送、储能容量越限及关键失电样本均为0。常规9组合库存校正费合计改善2.38%，5个改善、4个退化；最低带电相电压0.919137 pu，存在低压样本。构网使用准稳态近似，不包含频率、惯性或同步切换暂态结论，不宣称全天电压质量或经济性普遍占优。

## 重建与材料身份

Git保存生成器、教学RSS/DSS及完整电气依赖；PPT/PDF、自动讲稿、图表、预览、资料快照和运行结果按[生成物约定](../../docs/generated_artifacts.md)在本地生成或另行准备。

1. `prepare_content.py`整理75页；`strategy_effect_integration.py`整合双AOE控制与场景效果并插入并网反馈页；`case_completion.py`加载第三版验收及两项课件实验，更新实际入口、四阶段机制与结果；`teaching_enrichment.py`同步教学展开、大纲、讲稿和练习。
2. `prepare_figures.py`从`assets/case-v3/results/v3`原始轨迹重绘科学图，`prepare_microgrid_svg.py`按核验连接生成微网教学图。
3. 系统Python运行`render_svgs.py`生成兼容预览，SVG原件不变。
4. codex-ppt运行环境的Python执行`build_presentation.py`；`dense_layouts.py`负责教学密度排版。
5. LibreOffice导出PDF；`verify_presentation.py`检查备注、公式、SVG身份、边界、概念关系及案例证据，另外检查实际渲染。

`source_snapshot.json`记录全部只读资料身份，当前完整日使用`assets/case-v3`，旧v2副本作为历史保留。教学复制件不回写正式案例。`workflow_exception.json`记录用户批准原生可编辑方式；风格样页保留内置图像生成来源，正式课件以原生对象、OfficeMath和SVG组装。

求是蓝`#003F88`依据[ZJUI官方VI](https://zjui.intl.zju.edu.cn/sites/default/files/2023-02/ZJUI%20VI.pdf)第2页；其他辅助色为设计搭配。正式案例仓库入口为[IEEE123双AOE案例](https://github.com/shufengdong/sparrowzz/tree/master/dss/strategies/ieee123_microgrid_aoe)，本地运行结果与自动报告不随干净检出携带。

## 首次操作补充

第46—51页补齐官网获取、保存/解压、终端启动、实际工作目录与结果查看，第60页及附录C明确场景和策略切换。工具只附[官网地址](https://sgool.zju.edu.cn/zh-CN/solutions/calculator/)，不附加工具版本包；两类入口的真实能力及构建要求分别说明。

## 双AOE策略与场景效果整合

新增第42页并网反馈决策流程，原42页起顺延一页。第40—44页对照最终CSV解释模型职责、门控与实际反馈；第52—57页按输入、动作、实际效果与边界读场景。已同步讲稿、手册、学习资源与全部页码。详细来源为案例[双AOE控制说明](../../strategies/ieee123_microgrid_aoe/docs/aoe-control-explained.md)和[场景运行解读](../../strategies/ieee123_microgrid_aoe/docs/scenario-control-effects.md)，只读副本纳入资料身份索引。之前74页版本见`drafts/before_strategy_effect_integration/`。
