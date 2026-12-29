# 文档、案例资源与发布维护

[三个工具总索引](README.md) · [tensoreval](tensoreval.md) · [HIL](tensoreval-hil.md) · [HELICS](tensoreval-helics.md)

本页统一说明文档与机器合同、生成输入、运行产物和发布证据的维护规则。
仿真操作按各工具主指南执行；案例数量和发布状态由对应案例索引及原始证据维护。

## 共享执行合同

| 要维护的内容 | 权威参考 |
|---|---|
| RSS 参数、函数、输入表和结果条件 | [机器目录](catalog/README.md)、[DSA 函数](dsa_function_reference.md)、[DataFrame schema](dataframe_schema_reference.md) |
| 普通输入、转换、算法与导出参数 | [tensoreval CLI](tensoreval_cli_reference.md)、[严格转换](dss_to_rss.md) |
| HIL 场景、控制器配置与报告 | [HIL 主指南](tensoreval-hil.md)、[输入参考](hil-input-reference.md)、[结果参考](hil-result-reference.md)；实现协议见模块长期合同 |
| HELICS 角色、输入与交付协议 | [生成 API](tensoreval-helics.md#docs-overview)、[兼容合同](tensoreval-helics.md#version-matching)与 `catalog/helics-*` |
| 直接调用与受管目录的公开范围 | [门面边界](dsa_function_reference.md#直接调用与受管目录边界)、[目录格式](catalog/README.md) |

目录消费者联合读取函数、DataFrame、研究门面和案例投影合同；输入类别、版本条件与结果映射
按机器合同解释，不根据函数名或内部结构推断。直接执行可用与受管目录已发布分别记录。
具体 arity、列清单、协议版本和能力范围统一从相应参考与机器合同查阅。

## 可信来源

先识别目标工具，再沿对应实现判断行为：

| 工具 | 入口与合同来源 |
|---|---|
| `tensoreval` | `mems` 的 CLI 与共享执行库、RSDss/DSA 函数分派 |
| `tensoreval-hil` | `psa-hil/src/bin/tensoreval-hil.rs` 的分派、场景/服务/控制器解析；完整脚本再进入共享执行库 |
| `tensoreval-helics` | `psa-helics/src/bin/tensoreval-helics.rs`、当前 `capabilities`、`cosim contract` 与应用类型注册表 |

共享 RSS 与 PSA 分析路径内，按下列优先级判断实际行为：

1. `tensoreval` 当前发布版本中的 RSDss 整表和 DSA 函数分派实现；
2. `tensoreval` 当前发布版本中的 DataFrame 函数和表达式翻译实现；
3. `psa/src/dsa/parse/` 及各分析模块的表解析器：schema、默认值和校验；
4. 随发布版本执行的集成测试与 `psa/tests/`：可执行行为和数值边界；
5. 本目录文档。

HIL 和 HELICS 还须核对各模块自己的运行、协议与结果测试，不能只用普通 RSS 回归代替。
三种工具的功能集合、配置和结果格式分别描述，不从共享求解核推导另一入口已经开放同一能力。

## 文档维护与生成边界

基础案例统一放在 `dss/basic/`：该目录直接保存 RSS 和共用 TXT，子目录保存电气模型。
`dss` 根目录不再并行保存入口，原 `dss/models/` 已整体迁入；`bmopf/` JSON 和策略包保持各自归属。
RSS 的显式路径与递归 `#include` 仍按 eig-rs 工作区根目录解析，移动文件时须同步更新调用方、
回归测试、策略 `case.json` 和文档链接；`hil/models/` 等模块内独立模型目录保持原合同。
示例机器清单使用 `dss.example-entrypoints/2` 的 `basic_rss` 字段；扫描器只扫描 `basic/*.rss`，
不把模型文件或其他模块的 RSS 递归计入基础案例。旧根 RSS 的十八项运行记录完整保留在
[迁移前证据](history/basic_examples/execution-before-move.json)，其路径与源码哈希描述迁移前状态。
迁移后的运行须重新记录当前入口、哈希、命令和二进制身份，不能直接改写旧报告充当新验证。
[本次目录迁移点检](history/basic_examples/migration-runtime.json)记录已有二进制的十七项成功与一项
`aoe_strategy_unknown_target`，并附迁移前原文件复现；该拒绝不能算为迁移后通过，亦不能归因于目录变更。
后续开关案例按导入后的线路类别修正点表，并同步策略清单哈希；修复后的实际运行单独登记在
`example_entrypoints.json` 的 `execution_evidence.basic_rss`，保留旧失败记录。
真实 CLI 回归位于 [test_switch_control_runtime.py](../tests/test_switch_control_runtime.py)，须显式设置
`TENSOREVAL_BIN`；它检查真实 DSS 导入、30 s 延时命令、60 s 开断、支路电流和物理重求解，
不纳入上面不执行仿真的工具单元测试命令。

手写指南、机器合同与生成索引分别维护。修改入口或函数时，先核对实际分派、解析器与能力，
同步函数参考、schema、机器目录及相关案例；直接执行和受管目录的公开范围分别说明，
已有未支持边界继续保留。
HIL 用户文档按主指南、输入与结果三份组织：主指南维护工具选择、启动与构建；输入参考维护
CLI 参数、配置字段和资源路径；结果参考维护目录、表、状态与判定。短的运行、兼容与报告说明
并入相应页，不再新增并行用户说明。模块 `psa-hil/docs/` 保留执行库、同步协议、实时实现、
硬件接线和验收合同，案例目录保留实际命令、端口与预期结果；公共字段变化应更新用户参考，
避免在模块文档复制同一套参数表。HIL 三页为手写文档，不加入 HELICS 的生成清单。
发布计数取 `conversion_report.csv`，profile 分布取实际 manifest；历史日志中的数字不能
覆盖当前清单。`converted` 是各自验收范围内的发布状态，不保证原始研究流程和原始 API
比较全部等价。

从 eig-rs 根目录运行以下不求解仿真的检查：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/docs/catalog/validate_catalog.py
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/docs/catalog/test_validate_catalog.py
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/tools/test_audit_example_entrypoints.py
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/tools/audit_example_entrypoints.py --check
tensoreval-helics api-docs --layout helics --out sparrowzz/dss/docs --verify
```

`example_entrypoints.json/md` 必须用 `audit_example_entrypoints.py --write` 一起生成，保留
`execution_evidence` 原身份；`--write` 不执行报告中的命令，不能刷新历史运行结论。
HELICS 的主指南、输入/结果参考及机器目录由同版本、启用 `native-helics,mumps` 的
`tensoreval-helics api-docs --layout helics --out sparrowzz/dss/docs` 生成，再执行 `--verify`。
主指南正文模板位于 `psa-helics/src/app_contract/docs_guide.md`，CLI/工作流等章节由
`psa-helics/src/app_contract/docs.rs` 渲染。修改内容须同步模板或对应注册表，不能单改
Markdown 或手算清单哈希。所有检查通过后，还需按功能变更选择相应 Rust/CLI 和独立数值测试；
文档校验本身不重新执行全部 bundle 或启动 HELICS 联邦。
HELICS 布局仅保留主指南、输入与结果三份 Markdown；旧五份短页发布时按旧清单清理，
生成器只写自己的当前文件，不删除同目录其他工具的文档。章节 section ID 与稳定锚点继续保留，
合并主指南同时提供同名 HTML 锚点；输入、结果、错误和引擎机器合同不因页面合并而改写。

## 案例资源与生成物

`rssbundle/docs/README.md` 统一维护当前来源、状态、运行、范围决定和主题/历史索引；
`rssbundle/` 根目录不再保留 Markdown 入口。详细字段与筛选规则维护在
[`rssbundle/docs/publication-reference.md`](../rssbundle/docs/publication-reference.md)。
短发布记录按研究主题并入 `rssbundle/docs/evidence/`，每份原记录保留独立锚点、来源、参考、
容差和结果；不同研究与验收口径不能合为同一通过结论。历轮进展、旧路线和旧能力审计放入
`rssbundle/docs/history/`，其中“当前”只指各自记录时点，不继续维护为现行待办。
主题与历史从[文档索引](../rssbundle/docs/README.md)进入。原始 JSON、CSV、参考归档和已发布
bundle 保持自身身份；文档合并不重算历史摘要，不修改冻结证据里登记的构建或结果。
迁移文档时检查机器证据中已有的路径/锚点及开发回归，避免让旧引用失效或扩大审计范围。
机器 JSON 在 `rssbundle/evidence/` 按发布、历史扫描和汇总职责归档；各包内的 `manifest.json`
保留原位。旧逻辑文件名、现行位置及压缩身份见[机器证据索引](../rssbundle/docs/evidence-files.md)。
归档不改 JSON 内的相对资源基准；gzip 必须逐字节还原原 JSON，存储文件哈希与解压内容哈希分别记录。
参考、脚本和历史失败不能在迁移中删减或重算；读取工具和回归随目录/格式变化同步更新。

运行或文档所依赖的模型、RSS、策略、点表、场景、清单和已引用 SVG 随 Git 保存；
即使它们由脚本生成，干净检出后也应足以准备正常运行。生成器与说明一并维护。
运行结果、临时冻结副本、自动报告、未引用图表及 PNG 预览按目录忽略规则保存在本地，
不使用全局 `*.csv`、`*.json`、`*.svg` 规则代替用途核对；不强制加入被忽略的运行产物。

## HIL 案例资源

以下路径相对于 [`dss/hil/`](../hil/README.md)。正常运行只使用已维护的案例输入，不先执行生成器。

| 随 Git 保存 | 用途 |
|---|---|
| `scenarios/`、`protection/`、`communication/` 中的 TOML | 通用场景、标准保护与通信配置，以及各自使用说明 |
| `models/*.dss`、`models/standard_case_sources.json` | 自包含模型及其标准来源摘要；模型范围以来源清单为准 |
| 保护和通信目录中的 `generate_cases.py` | 修改场景定义时生成或核对配置，运行案例不调用 |
| IEC104 与 RSS 案例目录中的输入、通信配置和冻结资源 | 复制完整目录后仍可运行；不要删掉仍参与装载的 CSV、JSON 或策略模型 |
| 案例内既有 `source.json`、`derivation.json`、`reference/` | 按原身份保留的追溯资料，不作为普通启动的前置检查 |

标准模型生成器仍位于开发仓库 `psa-hil/tests/fixtures/generate_standard_cases.py`，读取锁定来源后
直接写入 `hil/models/`；`psa-hil/configs` 不再维护同一组案例。生成与开发回归命令统一见
[模块测试说明](../../../psa-hil/tests/README.md#标准案例资源维护)。

新产生的逐拍 CSV、波形、运行日志、审计和策略报告属于运行输出，建议保存在新的 `/tmp` 目录。
交付工具创建的 `inputs/` 冻结副本和 ZIP 也不作为另一套案例输入回填。
输入路径和 TOML 字节参与固定交付身份；来源摘要、交付版本和重跑命令须与实际资源同步。
历史验收资料保持原字节，不能通过重算摘要把新输出登记为旧证据。
按字节校验的标准模型和配置由 `hil/.gitattributes` 保留换行，更新时不要顺便格式化。

## IEEE123 光储微网

以下路径相对于 `dss/strategies/ieee123_microgrid_aoe/`。

该案例的工具和Python依赖统一位于 `scripts/`，当前说明位于 `docs/`，历史设计与报告位于 `docs/history/`；下表中的程序名均指 `scripts/` 内的对应文件。

| 随 Git 保存的生成输入 | 生成入口或用途 |
|---|---|
| `source/`、`IEEELineCodes.DSS` | `prepare_inputs.py` 从已维护的上游 DSS 模型复制 |
| `templates/`、`scenarios/`、`scenarios.json`、`source-lock.json` | `prepare_inputs.py` 派生电气模板、场景及来源哈希 |
| `aoes/grid.csv`、`aoes/island.csv`、`points.json` | `build_aoe_control.py` 生成；`prepare_inputs.py` 会调用它 |

上述输入在检出后应完整可用，无须先执行生成器。`source-lock.json` 保留用于输入身份检查；生成器更新输入时，应同时提交相应输入和身份记录。
按原始字节计算哈希的来源文件与策略 CSV 通过目录内的 `.gitattributes` 禁止换行转换，避免提交或检出后身份校验失败。

README 和技术说明引用的 `topology.svg`，以及 `figures/v3/` 中的输入曲线、经济比较、正常日轨迹、预测误差和切复负荷 SVG 均随 Git 保存，检出后即可阅读文档。新增文档引用时，应一并添加对应 SVG 并更新忽略规则。

| 仅在本地保留的生成输出 | 生成入口或用途 |
|---|---|
| `results/`、实验轮次目录 | 运行器及 `run_suite.py` 的逐分钟数据、日志、审计、计划和摘要 |
| 各运行目录的 `_inputs/` | 冻结的模型、场景、源码、二进制与身份记录，属于运行产物 |
| `voltages.csv.gz`、`control-passes.ndjson.gz` | `run_suite.py` 压缩逐相电压和控制轨迹；未压缩的 CSV/NDJSON 同样属于结果 |
| `validation.json`、`comparison.csv` | `analyze_results.py` 独立读取轨迹后生成 |
| `milp-migration.json`、`strategy-migration.json` | 两个 `verify_*_migration.py` 的检查结果 |
| `figures/` 中未被文档引用的图表及 PNG 预览 | `plot_results.py` 生成；文档引用的 SVG 单独提交 |
| `topology-check.json` | `draw_topology.py` 的连接核验与输入身份记录；同程序生成的 `topology.svg` 是文档依赖，提交到 Git |
| `docs/results-report*.md`、`docs/history/results-report*.md` | `write_report.py` 的自动结果报告 |
| `docs/control-trace-walkthrough.md`、运行目录中的 `control-trace-example.json` | `write_control_walkthrough.py` 从真实控制轨迹生成 |
| `manifest.json` | `package_manifest.py` 的完整结果交付清单，包含本地结果与冻结副本哈希，运行器不读取；与运行必需的 AOE/bundle 清单不同 |
| `experiments/` 中的 JSON、日志和结果 CSV | 点检、测试、构建及迁移检查输出 |

保留各生成器、测试、分析程序、手写说明及 `experiments/sync-solvers/sync-nlp.csv` 等维护的测试输入。不要将 `_inputs/` 中复制的 `.rs`、`Cargo.toml` 误当成新增源码。
`experiments/aoe-migration/aoe_snapshot-tests.rs`、`sync_aoe-tests.rs` 是正式测试的冻结副本，同样不提交；对应正式源码位于主仓库的 `psa/tests/aoe_snapshot.rs` 和 `eig-aoe/tests/sync_aoe.rs`。

首次检出后，从 eig-rs 根目录检查仓库内的输入，再按[案例说明](../strategies/ieee123_microgrid_aoe/README.md)构建和运行：

```bash
CASE=sparrowzz/dss/strategies/ieee123_microgrid_aoe
PYTHONDONTWRITEBYTECODE=1 python3 "$CASE/scripts/test_case.py"
```

只有需要更新派生输入时才运行 `prepare_inputs.py`；需要拓扑图时运行 `draw_topology.py`。结果建议写到新的 `/tmp/ieee123-suite` 等目录。完成 `run_suite.py` 后依次运行 `analyze_results.py`、迁移检查、`plot_results.py` 和 `write_report.py`，具体参数见各程序的 `--help`。只有需要制作本地交付包时才运行 `package_manifest.py`。

重新生成使用的是当前代码和当前上游模型。它不恢复历史二进制及历史运行身份，也不能替代对历史数值结果的复验。

## IEEE13 光伏电压控制

以下路径相对于 `dss/strategies/ieee13_pv_voltage_control/`。

- 保留最终策略 `model.csv`、`points.csv`、`manifest.json`，以及 `experiment_archive/strategies/`、`scenarios/` 中的运行输入；清单中的模型和点表路径及 SHA-256 必须与实际文件一致。
- 保留 `analyze.py`、`reproduce.py`、`test_analysis.py`、`plots/` 绘图源码、研究角色 `evidence/study_roles.json` 和人工撰写的过程说明。
- 排除 `validation_summary.json`、`archive_migration.json`，以及档案中的 `results/`、`calibration/`、未引用的图表与 PNG 预览、`frozen_*.json`、`events.jsonl` 和自动生成的证据记录。
- 保留 README 引用的 `topology.svg`、`validation.svg`，以及案例过程说明引用的 `experiment_archive/figures/development.svg`、`validation.svg`、`validation_final.svg`。

普通运行可以直接使用维护的策略与场景，输出写入新目录，命令见[案例说明](../strategies/ieee13_pv_voltage_control/README.md)。`analyze.py` 读取运行产生的 `samples.csv` 生成 `metrics.json`；图表由 `plots/` 中的程序绘制。

`reproduce.py` 是**历史结果对照程序**，还需要本地历史 `results/`、`evidence/input_identity.json`、`frozen_v2.json` 和 `frozen_strategy.json`。这些生成物不随 Git 分发；干净检出不能直接执行完整历史对照。缺少历史资料时，可以重新运行场景获取新结果，但不能把新结果登记为原历史证据。

## 课件与本地环境

重复的 `dss/examples/microgrid_snapshots/` 教学副本已移除；来源清单和八项旧运行记录分别保留在
[历史来源身份](history/teaching_snapshots/source_identity.json)与[历史运行记录](history/teaching_snapshots/execution.json)。
其中的原文件路径、哈希、命令和通过结果仅描述删除前状态；活动入口索引不再检查或发布这组快照。
原输入可从删除前的 `sparrowzz` 提交 `c7d7fcc` 查阅。完整日仍由策略目录的原生入口维护，
它与单工作点教学快照分别定义研究范围；历史报告不能当成完整日或当前源码的新验证。

`dss/notes/含构网型逆变器的配微协同仿真实验/` 中：

- `prepare_content.py` 与 `teaching_enrichment.py` 生成 `content.json`、`speech.md`、`outline.md`、课堂自检及逐页合并讲稿。
- `prepare_figures.py`、`prepare_microgrid_svg.py`、`render_svgs.py` 生成 `assets/figures/` 及 PNG 兼容预览。
- `build_presentation.py`、导出程序与 `verify_presentation.py` 生成 PPTX、PDF、组装清单、版式检查、预览和校验报告；`drafts/` 为生产备份。
- 保留教学 `teaching-*.dss`、`teaching-*.rss`，以及它们依赖的 `assets/case-v2/source/`、`templates/`、`IEEELineCodes.DSS`，即使这些文件从案例复制而来。其他复制资料、`assets/reference/`、`source_snapshot.json` 和运行快照结果只在本地保留。
- 保留构建与检查程序、草拟大纲、人工手册和风格源素材。重建课件前必须单独准备所需版本的案例结果与资料快照，单独检出课件源码不足以恢复历史图表。

主仓库还排除本地 `.venv-opendss/`、复制到 Embedded-Solver 测试目录的 `tensoreval` 可执行文件、OpenDSS 的 `c_SavedVoltages.dbl` 和 `IEEE13Nodeckt_CIM100x.xml`。精确匹配规则见主仓库的 [.gitignore](../../../.gitignore)。两个仓库均排除 Python 缓存；Rust 构建目录继续按原规则忽略。

## 提交前检查

分别检查主仓库和 `sparrowzz` 子模块；父仓库的忽略规则不能代替子模块自身的规则。

```bash
git status --short
git -C sparrowzz status --short
git -C sparrowzz check-ignore -v \
  dss/strategies/ieee123_microgrid_aoe/results/v3/tou__normal/optimized/voltages.csv.gz
git diff --cached --stat
git -C sparrowzz diff --cached --stat
```

`.gitignore` 不会让已跟踪文件自动退出版本管理。发现已跟踪的生成物，应先确认其用途，再用 `git rm --cached <路径>` 停止跟踪并保留本地文件。已有正式案例输入、测试基准和发布合同的调整需检查其消费者，不能只因文件由工具导出就批量移除。

## 已验证案例

[案例验收规则](example_acceptance.md)定义普通运行、数值参考、HIL 预期失败与 HELICS 协议的不同结论。
当前来源与状态分别查[发布清单](../rssbundle/docs/README.md#结果)、[生成入口索引](example_entrypoints.md)、
[HIL 案例](../hil/README.md)和[HELICS 案例](../helics/README.md)。
维护文档不另存案例长表或发布计数，也不把静态目录检查登记成重新求解或数值验收。

## 运行入口

运行与构建命令分别由 [tensoreval](tensoreval.md)、[HIL](tensoreval-hil.md)、[HELICS](tensoreval-helics.md)
主指南及其参数参考维护；本页只列维护与提交检查，不复制仿真命令。

## 历史复核记录

历史数值、停止原因和后续发布均保留在原证据中，当前发布状态以[发布清单](../rssbundle/docs/README.md#结果)为准：

- [剩余官方入口复扫](../rssbundle/docs/evidence/candidate-followup.md#remaining60-scan-20261210)：当时的入口分类与后续顺序。
- [RunVplot 发布依据](../rssbundle/docs/evidence/candidate-followup.md#runvplot-ckt5)：缺失主文件别名及搬移验证范围。
- [SeasonTarget 基础与年度停止](../rssbundle/docs/evidence/candidate-followup.md#season-base)：单步与年度研究的边界。
- [Celso 复核](../rssbundle/docs/evidence/candidate-followup.md#celso-recheck-evidence)：早期停止依据；后续状态从当前发布清单查阅。

不为更新说明重写原始记录、重采固定参考或把新结果登记为旧运行。
