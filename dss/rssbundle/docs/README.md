# OpenDSS 便携研究发布清单

父目录 `rssbundle/` 保存 `tensoreval` 严格转换并按各自合同验收的便携 `rssbundle`、来源清单与固定参考证据。
正常运行使用已发布包；转换、参考采集与发布扫描属于开发维护。

[主题证据](#按主题查证据) · [历史记录](#按阶段查历史) · [发布与扫描参考](publication-reference.md) · [案例验收规则](../../docs/example_acceptance.md)

## 来源和范围

- 原发行树固定为 `dss-extensions/electricdss-tst` 的提交 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，扫描根为 `Version8/Distrib`。
- 补充来源为官方 SVN `r4174` 的 `trunk/Test` 四个入口：`PVSystemTest-Duty.dss`、`LoadTest.DSS`、`TestDDRegulator.dss` 与 `ODRegTest.dss`。
- 原发行树和补充来源分别保留自己的修订、源文件字节与依赖；补充来源不表示重扫全部 `trunk/Test`。
- 独立来源 CSIRO RepresentativeLVNetworks 的固定提交、原始数据、许可证和结果见[低压馈线验收](evidence/csiro-lvft.md)。
- 发布包可按原目录结构或整体复制后运行，不需要取得上游源树或安装 Python/OpenDSS；仍须使用具备相应功能和数值后端的 `tensoreval`。

## 结果

当前状态取自 [`conversion_report.csv`](../conversion_report.csv)，852 条来源记录的三类状态互斥：

| `status` | 来源记录数 | 含义 |
|---|---:|---|
| `converted` | 261 | 已按各自研究、固定参考和适用门禁验收并发布 |
| `unsupported` | 46 | 尚未通过该入口的完整验收，可能有输入、编排、参考或设备能力阻塞 |
| `not_standalone_entry` | 545 | 无研究命令的完整模型、公共定义、模板或会话片段；不能全部当作可发布案例 |
| 合计 | 852 | 原发行树 848 条，加补充官方来源 4 条 |

来源条目数不等于待发布包数；`unsupported` 不保证已具备完整 Circuit、Solve 与全部依赖。
完整模型只有在调用方明确研究、依赖闭合且语义可表达时才能继续评估，不能给任意片段补 Solve 凑数。
详细字段、首诊断解释和筛选规则见[发布与扫描参考](publication-reference.md)。

## 独立来源

| 来源 | 已发布 | 未发布 | 来源清单 |
|---|---:|---:|---|
| CSIRO 澳大利亚低压馈线 | 23 | 0 | [23 个独立入口](../CSIRO/LVFT/conversion_report.csv) |

全部来源共发布 284 个 bundle；官方 852 条来源记录及其扫描策略保持各自的统计口径。
CSIRO 的固定参考、门禁、23 个 Snapshot 的修复验收及其他研究的准入边界见[独立验收记录](evidence/csiro-lvft.md)。

## 运行一个包

以下命令从 名为 `sparrowzz` 的资源目录的上一级执行，程序已加入 `PATH`：

```bash
tensoreval --result-dir /tmp/ieee13-bundle --output-format parquet   sparrowzz/dss/rssbundle/IEEETestCases/13Bus/IEEE13Nodeckt.rssbundle
```

选择其他案例时，替换为相应 `.rssbundle` 目录。复制时保留整包，不能只取其中的 RSS 或输入表。
包内 manifest 决定入口、冻结绑定与声明结果，不能用 `--input` 覆盖已固定的绑定。
输出、后端和构建说明见 [tensoreval 主指南](../../docs/tensoreval.md)与[命令行参考](../../docs/tensoreval_cli_reference.md)。

## 验证与研究边界

- 数值验收固定原始来源、关联输入、独立原生参考、比较量和容差；历史二进制 SHA 用于追溯，不限制当前候选版本。
- 执行成功、搬移成功和数值对标分别记录。Snapshot、QSTS、短路、谐波、动态、多研究及近似研究按各自声明验收。
- `numerical_parity=false` 的 GFM 有界近似不计为完整 OpenDSS 原生数值通过，也不据此声明 EMT、完整内部控制器或认证能力。
- 固定参考重放、重采条件与普通案例的不同要求统一见[案例验收规则](../../docs/example_acceptance.md)，不在各发布记录复制一套新规则。

[GFM 十五例最终审计](evidence/gfm.md#gfm-fifteen-final-audit-completion)保留当时固定身份、两轮执行与 `psa_gfm_approx_v1` 边界；
其他记录按[主题索引](#按主题查证据)查阅。历史记录中的“当前”、候选顺序和数量只代表各自记录时点，最新数量以本页清单为准。

## 支持范围与扫描

默认候选扫描读取 `scan_policy`，不根据案例名跳过，不改发布状态，也不屏蔽主案例导入其依赖。
按 `--scope remaining` 统计，筛选后剩余 10 条，排除 581 条；加 `--retry-native-failures` 后为 15 条，其中 `unsupported` 为 13 条。
CLI 省略 `--scope` 时只检查 `unsupported`，重试时选中 13 条，不包含另外两条模型/片段来源。
范围含义、排除类别、重试条件和维护命令见[扫描规则](publication-reference.md#独立候选扫描)。
以下稳定锚点继续维护范围决定。冻结 CSV/JSON 中的 `README.md#...` 是记录时的旧位置，
现对应本页 `docs/README.md#...`；原始字段与历史哈希不因文档迁移而改写。

<a id="project-scope-exclusions"></a>

### 项目支持范围排除

按已确认的项目决定，GIC、VSConverter、UPFC 不接入；WindGen 研究与 NCIM 算法暂缓。
合计 8 个未发布来源标记 `skip_project_scope`，默认扫描与 `--retry-native-failures` 均跳过。
已发布且不含相应换流器的 SG2012 基础网络继续保留。恢复须明确调整支持范围并人工解除标记。
详细分类见[支持范围](publication-reference.md#支持范围与恢复条件)，原始决定与工具链探针见[历史记录](history/publication-2026-12.md#project-scope-exclusions)。

<a id="ncim-deferred"></a>

### NCIM 暂缓

`Examples/NCIM/Xmission_System_Kundur2Area/Master.dss` 继续保留 `unsupported` 与范围排除标记。
已取得原样官方参考不等于 PSA 已通过该入口验收；当前不扩展独立 NCIM 执行合同。
范围变化后仍需独立实现与数值验收，历史原生参考及停止依据见[NCIM 记录](history/publication-2026-12.md#ncim-deferred)。

<a id="windgen-deferred"></a>

### WindGen 暂缓

本项目当前不支持 WindGen 模型及两个完整研究入口，尚未建立包含目标参数和方程的合格独立原生参考。
这不等于 OpenDSS 没有该模型或已证明其不能在 Linux 运行。
恢复前须固定适用原生引擎，原样完成完整研究、Monitor、有限输出和重复性验证，再评估 PSA 接入。
两个 WindRamp 缺少官方波形属于 `skip_missing_inputs`，与模型暂缓分别记录。详情见[历史核验与恢复条件](history/publication-2026-12.md#windgen-deferred)。

## 文档与证据维护

- [发布与扫描参考](publication-reference.md)：清单字段、筛选、研究范围与维护入口。
- [主题证据和历史进展索引](#按主题查证据)：按研究主题查发布记录，按轮次查过程与旧审计。
- [转换参考](../../docs/dss_to_rss.md)、[兼容矩阵](../../docs/opendss_compatibility_matrix.md)：长期可用的转换合同和能力边界。
- [资源与发布维护](../../docs/documentation_maintenance.md)：输入、生成物、证据与 Git 边界。

机器证据集中于 `rssbundle/evidence/`；分类、旧文件名映射和 gzip 身份见[机器证据索引](evidence-files.md)。
JSON 解压内容、CSV、参考归档与 bundle 内容分别保留原身份，不改写旧数值或发布结论。

## 文档与证据索引

当前状态和统计只从现行清单读取。以下证据记录保留当时的研究范围、来源、参考、失败、容差、
二进制身份与结果摘要；其中的“当前”和下一步建议均属于该记录时点。
同一主题页内每份原记录保留独立标题和稳定锚点，不能把不同研究、原生后端或门槛合成一项通过结论。

## 按主题查证据

| 主题 | 原记录数 | 内容 |
|---|---:|---|
| [DOC 与配网保护](evidence/protection.md) | 5 | DOC 四个原始入口、保护/计量边界与 DG 保护 Snapshot |
| [PV 控制与限流](evidence/pv-controls.md) | 6 | 固定 kvar、正/负 kvar、Volt-Var、Watt-Var 与 ExpControl |
| [GFM 与统一审计](evidence/gfm.md) | 5 | IEEE123/IEEE8500、多 epoch、限流与十五例审计；保留有界近似标记 |
| [多研究与变压器](evidence/multi-study.md) | 2 | 自耦变压器八 epoch、多研究序列与既有包 schema-v3 提升 |
| [馈线与微网](evidence/feeders.md) | 9 | CIM、北美低压、Civanlar/Civinlar、EPRI、IEEE30/8500 与 ISource |
| [CSIRO 低压馈线](evidence/csiro-lvft.md) | 2 | 原样 Snapshot、固定原生参考及异基频/未供电分量/两相变压器边界 |
| [批量入口发布](evidence/batches.md) | 5 | 五模型、三批五入口、最终小候选与终局扫描 |
| [候选复核与停止依据](evidence/candidate-followup.md) | 5 | Celso、Transmission、剩余 60 项、RunVplot 与 SeasonTarget |

主题合并不改变 37 份历史记录的范围与结果，CSIRO 独立来源新增 2 份验收记录。JSON 的现行位置见[机器证据索引](evidence-files.md)，
CSV 与参考归档仍保留在 `rssbundle/` 根目录；裸文件名与嵌入脚本按历史身份和索引解释。
归档内容和源文件字节不随 Markdown 合并重写。

## 按阶段查历史

| 历史页 | 范围与读取方式 |
|---|---|
| [第 1—20 轮](history/rounds-01-20.md) | 初期编排、严格导入、保护与生命周期接入；状态按当轮解释 |
| [第 21—40 轮](history/rounds-21-40.md) | release 复扫、Dynamic、存储控制、Monitor 与多 epoch |
| [第 41—57 轮](history/rounds-41-57.md) | 年度、GFM、Snapshot、批量发布及后续候选 |
| [2026 年 12 月发布与范围决定](history/publication-2026-12.md) | 原总览快照、补充官方来源、动态表达式、范围决定与 DOC 等补充记录 |
| [早期路线与首诊断分布](history/early-roadmap.md) | 旧路线及旧诊断统计，不能据此推断当前缺口 |
| [历史能力覆盖审计](history/capability-coverage-audit.md) | 原 249 个基线独立入口的分层复核与后续补充；其中旧“当前结果”不作为现行数量 |

历史归档保留原有分析和过程证据；仍有效的运行、选择与验收规则从[发布参考](publication-reference.md)进入长期合同。
历史数值和二进制 SHA 不作为当前候选的版本锁定要求，当前候选仍须使用相同固定参考与容差。

## 维护约定

新增证据并入相应主题，保留独立记录锚点、研究范围和原始资源链接；主题发生实质分化时再新增页面。
当前数量更新清单和目录入口，不逐页回填历史发布计数。长期规则维护在发布参考及共享转换/验收合同，
历史报告不继续充当现行待办。操作、生成物和提交检查见[资源维护](../../docs/documentation_maintenance.md)。
