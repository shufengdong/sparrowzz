# rssbundle 机器证据文件

[目录入口](README.md) · [发布与扫描规则](publication-reference.md) · [固定参考验收](../../docs/example_acceptance.md)

机器证据保存在 `rssbundle/evidence/`，与 Markdown 说明和可运行的 `.rssbundle` 分开。
各包内的 284 份 `manifest.json` 仍位于包内，用于运行、文件完整性和输入/研究合同检查，不能当作运行日志清理。

## 分类与读取基准

| 位置 | 份数 | 维护职责 |
|---|---:|---|
| `evidence/publications/` | 20 | 发布、独立数值参考、兼容验证和停止依据；含 CSIRO 原始数据与固定原生参考归档 |
| `evidence/scans/` | 7 | 候选扫描、补充复核与当时的分类记录，不作为当前候选集合 |
| `evidence/remaining_ordered_parity_2026-12-09.json` | 1 | 历史发布及排除记录与现行 `scan_inventory` 共存，不能整份标成过期报告 |

JSON 内的 `bundle` 等相对路径继续以 `rssbundle/` 为基准；归档位置不改变物理研究和冻结文件身份。
历史记录中的旧文件位置、旧 README 路径、构建命令及嵌入脚本按原时点保留，不批量改写其字节或哈希。
下表将旧根目录逻辑文件名映射到现行文件。CSV 与参考归档仍保留原位置，点击文档链接可直接找到资源。

## 文件索引

| 原根目录文件名 | 现行文件 | 类别 |
|---|---|---|
| `candidate_followup_2026-12-09.json` | [candidate_followup_2026-12-09.json](../evidence/scans/candidate_followup_2026-12-09.json) | 历史扫描 |
| `candidate_scan_2026-11-04.json` | [candidate_scan_2026-11-04.json](../evidence/scans/candidate_scan_2026-11-04.json) | 历史扫描 |
| `candidate_scan_2026-11-05.json` | [candidate_scan_2026-11-05.json](../evidence/scans/candidate_scan_2026-11-05.json) | 历史扫描 |
| `candidate_scan_2026-11-06-post-stevenson.json` | [candidate_scan_2026-11-06-post-stevenson.json](../evidence/scans/candidate_scan_2026-11-06-post-stevenson.json) | 历史扫描 |
| `candidate_scan_2026-11-08-final.json` | [candidate_scan_2026-11-08-final.json](../evidence/scans/candidate_scan_2026-11-08-final.json) | 历史扫描 |
| `celso_recheck_evidence.json` | [celso_recheck_evidence.json](../evidence/publications/celso_recheck_evidence.json) | 发布/兼容/数值证据 |
| `cim_ieee13_publication_evidence.json` | [cim_ieee13_publication_evidence.json](../evidence/publications/cim_ieee13_publication_evidence.json) | 发布/兼容/数值证据 |
| `civanlar_snapshot_publication_evidence.json` | [civanlar_snapshot_publication_evidence.json](../evidence/publications/civanlar_snapshot_publication_evidence.json) | 发布/兼容/数值证据 |
| `doc_1_1_publication_evidence.json` | [doc_1_1_publication_evidence.json](../evidence/publications/doc_1_1_publication_evidence.json) | 发布/兼容/数值证据 |
| `doc_1_2_publication_evidence.json` | [doc_1_2_publication_evidence.json](../evidence/publications/doc_1_2_publication_evidence.json) | 发布/兼容/数值证据 |
| `doc_2_1_publication_evidence.json` | [doc_2_1_publication_evidence.json](../evidence/publications/doc_2_1_publication_evidence.json) | 发布/兼容/数值证据 |
| `doc_2_2_publication_evidence.json` | [doc_2_2_publication_evidence.json](../evidence/publications/doc_2_2_publication_evidence.json) | 发布/兼容/数值证据 |
| `expcontrol_publication_evidence.json` | [expcontrol_publication_evidence.json](../evidence/publications/expcontrol_publication_evidence.json) | 发布/兼容/数值证据 |
| `lv_north_american_publication_evidence.json` | [lv_north_american_publication_evidence.json](../evidence/publications/lv_north_american_publication_evidence.json) | 发布/兼容/数值证据 |
| `model_only_snapshot_candidate_scan_2026-11-07.json` | [model_only_snapshot_candidate_scan_2026-11-07.json](../evidence/scans/model_only_snapshot_candidate_scan_2026-11-07.json) | 历史扫描 |
| `partial_phase_source_snapshot_publication_evidence.json` | [partial_phase_source_snapshot_publication_evidence.json.gz](../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz) | 发布/兼容/数值证据 |
| `remaining60_scan_20261210.json` | [remaining60_scan_20261210.json](../evidence/scans/remaining60_scan_20261210.json) | 历史扫描 |
| `remaining_ordered_parity_2026-12-09.json` | [remaining_ordered_parity_2026-12-09.json](../evidence/remaining_ordered_parity_2026-12-09.json) | 汇总与现行扫描清单 |
| `runvplot_ckt5_publication_evidence.json` | [runvplot_ckt5_publication_evidence.json](../evidence/publications/runvplot_ckt5_publication_evidence.json) | 发布/兼容/数值证据 |
| `season_base_publication_evidence.json` | [season_base_publication_evidence.json](../evidence/publications/season_base_publication_evidence.json) | 发布/兼容/数值证据 |
| `sequence_frozen_input_compatibility_evidence.json` | [sequence_frozen_input_compatibility_evidence.json](../evidence/publications/sequence_frozen_input_compatibility_evidence.json) | 发布/兼容/数值证据 |
| `storage_invcontrol_publication_evidence.json` | [storage_invcontrol_publication_evidence.json](../evidence/publications/storage_invcontrol_publication_evidence.json) | 发布/兼容/数值证据 |
| `transmission_recheck_evidence.json` | [transmission_recheck_evidence.json](../evidence/publications/transmission_recheck_evidence.json) | 发布/兼容/数值证据 |
| `wattvar_singleton_publication_evidence.json` | [wattvar_singleton_publication_evidence.json](../evidence/publications/wattvar_singleton_publication_evidence.json) | 发布/兼容/数值证据 |

## 独立来源证据

| 文件 | 职责 |
|---|---|
| [csiro_lvft_sources_2027-01-02.tar.gz](../evidence/publications/csiro_lvft_sources_2027-01-02.tar.gz) | 23 个网络的原始文件与许可证 |
| [csiro_lvft_native_reference_2027-01-02.json.gz](../evidence/publications/csiro_lvft_native_reference_2027-01-02.json.gz) | 23 个网络的原样及精确原生量测 |
| [csiro_lvft_publication_2027-01-02.json](../evidence/publications/csiro_lvft_publication_2027-01-02.json) | 双求解器验收摘要、失败诊断、发布包及冻结文件哈希 |
| [csiro_lvft_repair_acceptance_2027-01-02.json](../evidence/publications/csiro_lvft_repair_acceptance_2027-01-02.json) | 三类通用性修复后全 23 网络固定参考复测、8 个新增发布包及实际运行证据 |

复测方式与量测合同见 [CSIRO 低压馈线验收](evidence/csiro-lvft.md)。

## 压缩格式与身份

`partial_phase_source_snapshot_publication_evidence.json.gz` 保存原始 JSON 的完整字节，采用 gzip、
压缩级别 6、`mtime=0`、空原文件名头。JSON 不经过解析后重排、删字段或重新序列化。
同一工具链、固定参数下生成的压缩文件可复现；解压后的全部数值、参考、脚本和原始失败记录保持一致。

- 原始 JSON：`84567267` 字节（约 84.6 MB）。
- 压缩存储：`9824084` 字节（约 9.8 MB），减少约 88.4%。
- 解压内容 SHA-256：`09e5227c71ecb9e5b46696775a0e0d082199ec28f54dd282b7d356d84ece2f17`。
- 当前存储文件 SHA-256：`80afa399b7c22e9052829eb501e9d44575411efc2ea51aff270ebef21f15468c`。

历史记录引用原 JSON 哈希时，应核对解压字节；核对现行归档本身时使用存储文件哈希。
重放报告的 `evidence_sha256` 继续记录本次实际读取的存储字节哈希，新增 `evidence_content_sha256`
记录解压内容哈希。两种身份从同一次读取计算，执行期间文件替换不会造成身份错配。
普通 JSON 两者相同；gzip 两者分别反映封装与原始证据身份。

## 固定参考重放

`psa/ci/replay_dss_reference_acceptance.py` 支持普通 JSON 和 `.json.gz`，损坏的压缩数据直接报错。
不指定 `--bundle-root` 时，从证据文件的父目录逐级查找 `conversion_report.csv`，以其目录定位 bundle；
独立证据没有转换报告时仍使用证据所在目录。显式 `--bundle-root` 始终优先。

公开命令及候选引擎、读取器与输出目录的要求见[固定参考重放](../../docs/example_acceptance.md#snapshot-固定参考重放)。
工具不从候选结果生成期望值；迁移或压缩不改变参考内容、原生重采条件、比较量和容差。

## 更新与归档边界

- 当前发布数量和扫描选择仍由转换报告、汇总记录的相应字段和扫描器共同解释，不从历史报告倒推。
- 新发布证据按同类目录归档；需要修订参考时保留旧值、理由与变更身份，不以覆盖旧证据的方式刷新结果。
- JSON 内的旧源码路径、历史文件哈希和失败记录保留原值；消费者在外部解析现行资源位置。
- 大型证据是否压缩取决于实际读取者支持与身份核验；不批量压缩所有文件，也不在包内新增 gzip 运行依赖。
- 变更归档位置后同时核对代码、文档、命令、相对资源和回归，不能只搬目录。

开发读取回归、目录校验与真实数值回归分别执行；静态归档检查不登记为重新运行全部物理案例。
