# rssbundle 文档与证据索引

[当前清单与运行](../README.md) · [发布与扫描规则](publication-reference.md) · [固定参考验收](../../docs/example_acceptance.md)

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
| [批量入口发布](evidence/batches.md) | 5 | 五模型、三批五入口、最终小候选与终局扫描 |
| [候选复核与停止依据](evidence/candidate-followup.md) | 5 | Celso、Transmission、剩余 60 项、RunVplot 与 SeasonTarget |

主题合并不改变 37 份原记录的范围与结果。可点击资源链接仍指向 `rssbundle/` 根目录中的原始 JSON、CSV 和参考归档；
裸文件名按该根目录解释。归档和源文件字节不随 Markdown 合并重写。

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
