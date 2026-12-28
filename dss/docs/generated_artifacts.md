# 案例生成物与 Git 提交约定

以是否为运行或文档依赖决定是否提交：tensoreval 与案例运行器必需的电气模型、RSS、策略、点表、场景及运行清单，以及 README 和已入库说明文档引用的 SVG，即使由脚本生成，也必须随 Git 保存。生成脚本和说明文档同时保留。原始运行结果、冻结副本、未被文档引用的图表、PNG 预览和自动报告只保存在本地，通过目录内的 `.gitignore` 排除；不要用 `git add -f` 加入这些输出。忽略规则不会删除本地文件。

本页说明 HIL 案例、IEEE123 微网、IEEE13 光伏控制、相关课件和本地运行环境的生成物边界。
按路径及生成入口判断文件用途，不能用全局 `*.csv`、`*.json`、`*.svg` 规则代替盘点：
同一扩展名也用于维护的策略、场景、机器接口合同和测试输入。

## HIL 案例资源

以下路径相对于 [`dss/hil/`](../hil/README.md)。正常运行只使用已维护的案例输入，不先执行生成器。

| 随 Git 保存 | 用途 |
|---|---|
| `scenarios/`、`protection/`、`communication/` 中的 TOML | 11 个通用场景、24 个保护案例、24 个通信案例及各自使用说明 |
| `models/*.dss`、`models/standard_case_sources.json` | 16 个自包含模型，以及 15 个标准投影与 11 份原始输入的来源摘要 |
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

`dss/notes/含构网型逆变器的配微协同仿真实验/` 中：

- `prepare_content.py` 与 `teaching_enrichment.py` 生成 `content.json`、`speech.md`、`outline.md`、课堂自检及逐页合并讲稿。
- `prepare_figures.py`、`prepare_microgrid_svg.py`、`render_svgs.py` 生成 `assets/figures/` 及 PNG 兼容预览。
- `build_presentation.py`、导出程序与 `verify_presentation.py` 生成 PPTX、PDF、组装清单、版式检查、预览和校验报告；`drafts/` 为生产备份。
- 保留教学 `teaching-*.dss`、`teaching-*.rss`，以及它们依赖的 `assets/case-v2/source/`、`templates/`、`IEEELineCodes.DSS`，即使这些文件从案例复制而来。其他复制资料、`assets/reference/`、`source_snapshot.json` 和运行快照结果只在本地保留。
- 保留构建与检查程序、草拟大纲、人工手册和风格源素材。重建课件前必须单独准备所需版本的案例结果与资料快照，单独检出课件源码不足以恢复历史图表。

主仓库还排除本地 `.venv-opendss/`、复制到 `eig-expr/tests/tensoreval` 的可执行文件、OpenDSS 的 `c_SavedVoltages.dbl` 和 `IEEE13Nodeckt_CIM100x.xml`。两个仓库均排除 Python 缓存；Rust 构建目录继续按原规则忽略。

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
