# 适应新能源接入的配电网演化仿真技术

面向电气工程同行与研究生，当前版 **30 页、45 分钟**。对外统一使用 ZJUDSS，智能体统一使用 AI Agent，重点介绍 AOE 自定义控制策略的生成、部署、评估与修订验证。

## 本轮节奏调整

- 第 2 页增加目录，形成“问题与方案—关键技术—案例验证—总结与展望”四段主线。
- 第 3、7、14、26 页为留白章节过渡，每页只保留标题与一句引导。
- 第 19 页增加“换一个工况，还能成立吗？”思考停顿，第 25 页用单句结论收束案例。
- 第 12 页 AOE 图解去掉重复条目与多层图例，集中说明一个事件—动作例子。
- 原两页重复的验证目标与命令时序说明合并到总体方案、时钟页，所省时间用于过渡和读图，保持总时长 45 分钟。

| 部分 | 页面 | 时间 |
|---|---|---:|
| 开场与目录 | 1—2 | 1.75 分钟 |
| 问题与浙大方案 | 3—6 | 6.25 分钟 |
| 关键技术 | 7—13 | 11.5 分钟 |
| 案例验证 | 14—25 | 20.5 分钟 |
| 扩展、展望与交流 | 26—30 | 5 分钟 |

讲述时不要在章节页补加新内容；第 19 页留出 5—8 秒安静思考。完整安排见 [speaker_pacing.md](speaker_pacing.md)。

## 交付文件

| 文件 | 用途 |
|---|---|
| [最终 PPTX](适应新能源接入的配电网演化仿真技术.pptx) | 30 页，含完整演讲者备注 |
| [PDF 预览](适应新能源接入的配电网演化仿真技术.pdf) | 从最终 PPTX 实际导出，保留网址跳转 |
| [全部页面总览](contact_sheet.png) | 查看整场的疏密与段落节奏 |
| [逐页思路](outline.md) | 每页目标、内容、视觉与讲述节奏 |
| [完整讲稿](speech.md) | 与 PPT 备注逐页一致 |
| [合并版思路与讲稿](适应新能源接入的配电网演化仿真技术-逐页思路与讲稿.md) | 在一份 Markdown 中查看各页设计与口述 |
| [时间安排](timing.json) | 合计 45 分钟，包含过渡、停顿和指图，不另计问答 |
| [来源与组装清单](assembly_manifest.json) | 素材、裁切范围、SHA256 与最终文件身份 |
| [核验记录](verification.json) | 页数、备注、原图、页序与网址关系核验 |

## 术语与内容定位

第 6 页首次定义 ZJUDSS 与 AOE：ZJUDSS 是配电网演化仿真平台，AOE 以事件节点和动作有向边表达、执行控制策略，AI Agent 在外层根据证据迭代策略。第 8 页介绍平台机制，第 12 页以简单例子解释 AOE，并保留用户提供的电子书引用。电子书正文当前未能读取，概念依据同作者公开论文交叉核对，详见 [sources.md](sources.md)。

第 27 页介绍 HELICS 联合仿真的已有接口与示例，第 28 页介绍 HIL 已有软件闭环及仍待验收的目标机、I/O 与实物链路。后续研究和“请批评指正”结束页位于第 29、30 页；来源与边界见 [extensions_sources.md](extensions_sources.md)。

封面保留报告标题、董树锋与 sgool.zju.edu.cn。第 30 页显示 https://sgool.zju.edu.cn/zjudss/，只有网址区域设置跳转，不影响普通翻页。

## 案例目录与验证范围

第 15 页附有具体 [GitHub 案例目录](https://github.com/shufengdong/sparrowzz/tree/master/dss/strategies/ieee13_pv_voltage_control)，网址区域可点击。核验时目录仍为本地未跟踪文件，远端返回 404；正式报告前需要同步，本轮没有提交或推送。见 [case_link.json](case_link.json)。

案例只控制母线 675 一台三相 GFL 光伏逆变器的无功，固定可用有功 3 MW、容量 3.6 MVA；未新增储能或风电。外部步长 10 s、命令延时 20 s，研究窗口为 0.95–1.05 pu。原验证工况影响 V3 设计后只作回归；最终保留工况在 V3 冻结后首次运行，不是第三方盲测。过压加权采样时间是超限采样点数乘以 10 s，不是连续越限时长。改善伴随网损与最低电压裕度的代价，不能据此宣称全工况安全或经济最优。

案例过程、冻结策略和原始证据见 [过程记录](../../strategies/ieee13_pv_voltage_control/experiment_archive/Codex与AOE控制策略闭环验证案例.md) 与 [最终策略包](../../strategies/ieee13_pv_voltage_control/)。代码和历史档案保留实际程序标识，对外报告采用 ZJUDSS。

## 制作与保真

使用 codex-ppt skill 和已确认的内置图像生成后端。第 1—16、19、21、24—30 页共 25 页为后端生成图像，全部有逐页工作智能体及 record_slide_result.py 记录，保存在 [origin_image/](origin_image/)。任务与来源见 [slide_jobs.json](slide_jobs.json)、[prompts/](prompts/) 和 [deck_spec.json](deck_spec.json)。

第 17、18、20、22、23 页继续使用用户批准的原始图表直接嵌入例外，图表像素、坐标、配色及数据保持不变；只重新安排页序和读图时间。授权与页码映射见 [workflow_exception.json](workflow_exception.json)。

| 页面 | 原始图表 | 用途 |
|---|---|---|
| 17、18 | development.png | V1 问题与 V2 开发结果 |
| 20 | validation.png | V2 新工况反例；图中 V3 只作回归 |
| 22 | validation_final.png | 最终保留工况电压、无功与指标 |
| 23 | validation_final.png | 运行代价与最低电压裕度 |

原始文件及无损裁切在 assets/figures/，组装清单记录哈希并核对 PPT 内嵌媒体。未通过保真检查的旧后端候选保留在 drafts/rejected_evidence/，不进入最终 PPT。透明网址热区只增加交互关系，不修改后端生成图像。

本轮改版前的图像、提示和文档保存在 drafts/before_pacing/，页码映射与取舍见 [pacing_revision.json](pacing_revision.json)。其余 drafts 与修订 JSON 保留相应历史阶段，不作为当前页码依据。

## 重建

使用 runtime `/home/dongshufeng/.codex-ppt-skill/.venv/bin/python` 执行 [build_presentation.py](build_presentation.py)，再用 LibreOffice 导出 PDF，运行 [verify_presentation.py](verify_presentation.py) 与 [record_native_acceptance.py](record_native_acceptance.py) 更新核验和验收状态。修改讲稿后应重建，以同步演讲者备注。

25 页为整页图像；5 页原生结果页的说明文字可编辑，科学曲线仍为原始位图。实际时长还需按 speaker_pacing.md 排练，不必把留白页的停顿填满。

第 15 页采用依据 IEEE 官方单线图重新生成的 IEEE13 拓扑，突出 675 节点光伏。标准十三个节点、十二条连接与本地模型缩并后的连接一致；图中调压器、变压器和闭合开关位置已核验。保留案例参数与 GitHub 点击区域，移除重复摘要。图源见 [source.json](assets/ieee13/source.json)，模型连接核验见 [model_topology_check.json](assets/ieee13/model_topology_check.json)。

已另存 [原生 SVG 拓扑](../../strategies/ieee13_pv_voltage_control/topology.svg) 到真实策略案例目录，图中无嵌入位图。SVG 的节点与边集、实际渲染及策略文件身份已核验，见 [svg_check.json](assets/ieee13/svg_check.json)。当前第15页仍以整页 PNG 嵌入。

第四章名称统一改为“总结与展望”，涉及第2页目录，第3、7、14页底部导航，以及第26页主标题和导航；讲稿与提纲同步。
