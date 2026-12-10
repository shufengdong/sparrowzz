# 含构网型逆变器的配微协同仿真实验

## 当前状态

用户已授权生产并确认D版浙大蓝风格、原生可编辑文字/公式/命令与SVG。已组装74页生产稿（65页正文、9页附录），全部备注与讲稿对应。当前仍等待另一位agent交付去掉专用调度器、由AOE实现完整协调的tensoreval入口，因此不标为最终完成。

相关页：41、43、49、50、57、59、69；最终接口变化还可能需要同步时序、状态与资源说明。正文图表明确标明已验收v2身份，不用旧轨迹冒充新入口复验。

## 概念与工具口径

RSS是我们创造的脚本语言，AOE是控制策略的结构化表达；ZJUDSS是系统，tensoreval是包含AOE运行引擎的工具。第8页介绍概念，第9页介绍工具和包含关系，详见[概念与工具说明](概念与工具说明.md)。

## 教学密度修订

根据用户教学用途增加64张正文与附录页的信息量，概念与流程页补充模型机制、案例参数和验收依据，公式/代码页增加变量单位和操作判据，结果页增加定量读图说明。封面、目录、章节过渡与结束页保留留白。文字、公式、命令与SVG继续可编辑。

新增[课堂练习与自检](课堂练习与自检.md)，手算题附参考结果。旧版备份在drafts/before_teaching_density/，密度与版式记录见teaching_density_report.json和teaching_layout_checks.json。

## 主要文件

- [可编辑PPT生产稿](含构网型逆变器的配微协同仿真实验.production.draft.pptx)
- [PDF生产稿](含构网型逆变器的配微协同仿真实验.production.draft.pdf)
- [逐页讲稿](speech.md)
- [逐页思路与讲稿合并稿](逐页思路与讲稿.production.draft.md)
- [实验手册生产稿](实验手册.production.draft.md)
- [当前生产大纲](outline.md)
- [版式与嵌入清单](assembly_manifest.json)
- [最终检查报告](verification.json)

## 已实际验证的实验

- tensoreval并网、离网两个稳态快照，均返回284个母线相电压；构网状态分别0行与3行。
- RSS显式选择六张结果表，Parquet落盘，再由tensoreval提取标量CSV。
- 光伏100 kW时实际输出0；300 kW时总购电正但A相反送。
- 独立复现脚本重新运行成功；错误结果名实际返回非零且不发布成功结果。

入口为`experiments/run_snapshots.sh`，完整操作见实验手册。上述检查不代表全天AOE实验已执行。

## 生产方式与复建

Git 保存构建程序、教学 RSS/DSS 及其完整电气依赖，即使输入由脚本生成或复制而来；PPT/PDF、自动讲稿、图表、预览、其他资料快照和运行结果只在本地保留，见[生成物约定](../../docs/generated_artifacts.md)。以下文件链接可能指向本地产物；重建课件前须单独准备所需版本的案例结果与资料快照，干净检出不自带历史 v2 运行数据。

`workflow_exception.json`记录用户同意原生可编辑方式；不使用整页图像替代命令、公式或科学数据。风格预览使用内置图像工具生成，正式幻灯片用原生对象排版，SVG以矢量媒体直接嵌入并附兼容PNG预览。

1. `prepare_content.py`整理正文和讲稿。
2. `prepare_figures.py`从已冻结真实轨迹绘制科学子图。
3. `prepare_microgrid_svg.py`依据核验连接制作宽屏微网图。
4. 系统Python运行`render_svgs.py`生成兼容预览。
5. 使用codex-ppt运行环境Python运行`build_presentation.py`。
6. `teaching_enrichment.py`提供64页教学展开和练习，`dense_layouts.py`负责密集版排版；内容准备时自动同步大纲、讲稿和自检。
7. LibreOffice导出PDF，`verify_presentation.py`检查备注、媒体与编辑性；实际渲染另行目视检查。

完整日最终AOE交付后，先冻结并复验新入口，再统一更新内容、讲稿、图表和手册，清除待对齐标记，才导出最终文件名。

## 资料身份

`source_snapshot.json`记录从案例只读复制的v2资料。`assets/case-v2`是教学副本，不回写真实案例目录；`assets/reference`是查阅快照，原文中的跨目录链接仍以上游仓库位置为准。

求是蓝`#003F88`依据[ZJUI官方VI](https://zjui.intl.zju.edu.cn/sites/default/files/2023-02/ZJUI%20VI.pdf)第2页；其他课件辅助色为设计搭配。真实科学图表保留其原数据及必要图例。
