# tensoreval-helics：多角色联合仿真

[//]: # (docs-overview)
<a id="docs-overview"></a>
## 文档总览

`tensoreval-helics` 把网络和控制角色组织为 HELICS 联邦，各角色作为联邦成员（federate），
按声明的量测、PCC、时间与迭代合同联合推进。独立分析与本地策略见 [tensoreval](tensoreval.md)，
外部 PLCC、保护与实时 I/O 见 [HIL](tensoreval-hil.md)。

本指南由生产注册表与说明模板统一生成，合并 CLI、案例命令、服务端工作流和兼容边界；
大型表合同独立保存在[输入参考](helics-input-reference.md)与[结果参考](helics-result-reference.md)。
章节索引和文件身份记录于 `catalog/helics-manifest.json`，机器目录描述合同，案例资源另行维护。

- 引擎：`psa_helics`
- 结果协议：`psa-helics-parquet-v1`
- 应用合同版本：1
- HELICS：3.7.1

## 选择场景

| 需求 | 案例目录 | 运行入口 |
|---|---|---|
| 单馈线或双馈线角色协同 | `single_feeder`、`two_feeders` | `cosim run --case` |
| EV 无管理、容量控制或低压响应 | `ev_grid_control/` 下对应变体 | `cosim run --case` |
| IEEE34 与一个或三个微网联合 QSTS | `ieee34_one_microgrid`、`ieee34_three_microgrids` | `cosim run --case` |
| 主网与配网联合研究 | `td_tsa_dsa` | `qsts td-run --case` |
| 主网、配网与微网分层联合 | `transmission_distribution_microgrid` | `qsts hierarchical-run --case` |

路径相对[案例资源目录](../helics/)，各案例说明其步长、终点、报告与数值范围。
`examples.json` 登记原生运行变体，`catalog.json` 登记已发布应用 QSTS 案例；两者的验证范围分别记录。

## 准备程序与资源

先用 `capabilities --json` 核对运行能力，再用 `cosim contract --json` 取得同一程序的输入与结果合同。
生成文档与目标程序使用一致功能集合；发布时与机器目录 `catalog/helics-engine.json` 对照。
原生 HELICS、数值后端、安装与构建要求见[版本与运行边界](tensoreval-helics.md#version-matching)。

工具自动启动 broker 和原生角色，正常运行消费案例内的模型、配置、曲线与算法包。
案例可以整体复制、改名或只读挂载；输出放在案例外的新目录。
原生运行不需要 Python、Cargo、源码或外部 broker 程序；运行期使用 Python/PYPOWER 的
`td_pypower` 仍属于主仓库开发案例，不混入这些自包含资源。

## 从一个案例开始

以下命令从 eig-rs 根目录执行，程序已加入 `PATH`。校验只检查资源、能力、角色和时间合同，
不启动联邦；成功后再运行相同案例：

```bash
CASE_DIR="$PWD/sparrowzz/dss/helics/ieee34_one_microgrid"
tensoreval-helics cosim validate --case "$CASE_DIR"
tensoreval-helics cosim run --case "$CASE_DIR" \
  --result-dir /tmp/helics-one-data --report-dir /tmp/helics-one-report --output-format parquet
```

示例使用应用 Parquet 模式，数据和报告分别保存。参数联用、目录约束与原始运行模式见
[cosim run](tensoreval-helics.md#cosim-run)，表名、类型及选择器见[结果参考](helics-result-reference.md)。

需要编辑输入时先用 `cosim project` 生成投影，让校验与运行使用同一份覆盖文件。
允许修改的字段和跨表约束见[输入参考](helics-input-reference.md)；`--input` 遵循专用合同。
通用 QSTS 变体还可使用 `qsts run --assets DIR --variant NAME --output-dir OUT`，
或 `qsts run --model-config FILE --variant NAME --output-dir OUT`；多变体必须显式选择。
仅准备模型使用 `qsts prepare --model-config FILE --out NEWDIR`，不会启动联邦。
主配与主配微用 `--output` 保存各自联邦报告，具体命令见下方原生案例章节。

## 验证与重放

检查报告、角色终态、时间推进、迭代收敛与实际物理结果，再按案例声明形成结论。
独立馈线潮流通过不代替整个联邦的协议与结果验收；RMS 原始运行与应用 Parquet 导出能力分别发布。

重放上面的应用模式运行时，使用其报告目录：

```bash
tensoreval-helics cosim replay --run-dir /tmp/helics-one-report
```

原始模式传原 `--result-dir`，应用模式传原 `--report-dir`。重放按冻结输入和记录时间线执行，
不会重读当前可变案例；完整身份与比较范围见 [cosim replay](tensoreval-helics.md#cosim-replay)。

## 参考与维护

- [CLI API](tensoreval-helics.md#capabilities)：校验、投影、运行、重放与稳定错误码。
- [输入参考](helics-input-reference.md)、[结果参考](helics-result-reference.md)：角色、PCC、曲线、schema 与结果选择。
- [版本与运行边界](tensoreval-helics.md#version-matching)：协议匹配、原生能力与构建条件。
- 下方服务端工作流程说明 REST/UI、revision、队列、CAS 与历史管理的集成边界，实际能力由服务端验收。

修改说明时同步 `psa-helics/src/app_contract/docs.rs` 或本模板，再生成暂存文档并核验后同步清单文件。
生成器保留同目录其他工具的文档；发布迁移时仅按旧清单清理已合并的五份 HELICS 短页。

```bash
tensoreval-helics api-docs --layout helics --out STAGING_DOCS
tensoreval-helics api-docs --layout helics --out STAGING_DOCS --verify
```

## CLI 接口参考

[//]: # (capabilities)
<a id="capabilities"></a>
### capabilities

状态：可用。

输出引擎、案例 schema、角色与能力。

```bash
tensoreval-helics capabilities --json
```

[//]: # (cosim-validate)
<a id="cosim-validate"></a>
### cosim validate

状态：可用。

校验案例文件闭包、能力、角色与 QSTS 时间合同，不启动联邦。

```bash
tensoreval-helics cosim validate --case CASE_DIR [--input NAME=FILE ...]
```

`--input` 可重复；QSTS 同时校验覆盖文件及跨表关系，未覆盖的输入沿用冻结案例，不必逐一传入标为必需的表。RMS 复用 tensoreval 的网络与 timeline/event/spec/para 输入；单 solver 接受无前缀表名，多 solver 使用网络前缀。模型和动态侧表通过同一 PSA profile 准入与初始化；结构只读与互斥约束见各输入合同。

[//]: # (cosim-project)
<a id="cosim-project"></a>
### cosim project

状态：可用。

把案例投影为每网络可编辑的命名 DataFrame。

```bash
tensoreval-helics cosim project --case CASE_DIR \
  --result-dir DATA_DIR --report-dir REPORT_DIR --output-format parquet
```

`--output-format` 默认 `parquet`，当前只支持该格式；数据目录写平铺 Parquet，报告目录写 `project-manifest.json` 和 `inputs.json`。两目录必须为空或不存在，位于案例根之外，且互不相同、互不包含。

[//]: # (cosim-run)
<a id="cosim-run"></a>
### cosim run

状态：可用。

启动内置角色运行案例并发布结果。

```bash
tensoreval-helics cosim run --case CASE_DIR [--input NAME=FILE ...] \
  --result-dir DATA_DIR --report-dir REPORT_DIR --output-format parquet \
  [--startup-timeout-s 60] [--run-timeout-s 600]
```

这是应用 Parquet 模式：`--report-dir` 与 `--output-format` 必须同时提供，`--input` 仅在该模式可用。结果目录只写选中的 Parquet，报告目录保存私有案例、角色日志和 `result-manifest.json`；目录约束同 `cosim project`。

两个超时参数默认分别为 60 秒和 600 秒；运行期限从 start-gate 放行后计时，并覆盖结果导出。不传 `--report-dir` 和 `--output-format` 时进入案例原始运行模式，`--result-dir` 保存原始报告，不能直接当作应用结果目录。

[//]: # (cosim-replay)
<a id="cosim-replay"></a>
### cosim replay

状态：可用。

按冻结输入与记录时间线重放并核对结果。

```bash
tensoreval-helics cosim replay --run-dir RUN_DIR
```

应用模式的 `RUN_DIR` 应为原运行的 `--report-dir`；原始运行模式则为原 `--result-dir`。该目录必须保留 `run-report.json` 及其引用的冻结案例；重放要求案例 manifest 与原运行一致，不比较可执行文件或二进制版本的 SHA-256；结果写入 `replay/` 和 `replay-report.json`。

[//]: # (cosim-contract)
<a id="cosim-contract"></a>
### cosim contract

状态：可用。

输出与当前程序相同注册表生成的机器输入/结果合同。

```bash
tensoreval-helics cosim contract --json
```

[//]: # (exit-codes-and-errors)
<a id="exit-codes-and-errors"></a>
### 退出码与错误

成功退出码为 0；参数、合同、文件、运行或重放失败均非零。程序应使用稳定 `code`，不要依赖 `Display` 文本；常用稳定错误码见 `catalog/helics-errors.json`，协议边界等子码还以对应错误对象的 `code` 为准。

## 工作流程

zjudss 的应用流程如下；CLI 仍以当前机器合同为准。

下述 REST/UI 确认、revision、队列、CAS、配额和历史管理属于 zjudss 集成约定，其实际可用性须由服务端验收；本仓库的 CLI 负责案例校验、投影、物化、运行和重放，不提供这些服务端接口。

[//]: # (select-template)
<a id="select-template"></a>
### 选择模板

从已发布案例模板开始，或按研究目标建立新案例；用户研究不直接修改公共案例。

[//]: # (edit-inputs)
<a id="edit-inputs"></a>
### 编辑输入

按网络选择模型版本、绑定曲线和编辑结果选择；QSTS 还可配置 PCC，每次保存产生 revision 与血缘。公共命名输入遵守 `mutation`：时间/PCC/角色保持模板值；QSTS 事件仅支持空覆盖，RMS 事件按动作条件字段校验并绑定 PSA 目标，执行范围以当前合同为准。

[//]: # (confirm)
<a id="confirm"></a>
### 确认与冻结

服务端校验模型、母线、曲线与选择，展示摘要，由用户通过 REST/UI 确认。Agent 不具有最终确认工具；运行工具还要求当前消息的明确执行授权，并限制当前会话。

[//]: # (run)
<a id="run"></a>
### 运行与发布

接受运行时冻结配置、快照、模型和数据 artifact 引用；排队后删除来源不改变已接受输入。运行共用队列和取消机制，取得许可后才记录 startedAt；adapter 在独占私有目录组合并执行联邦。选定结果、CAS 引用、配额和成功终态在同一事务发布，普通 datasetId 可用于分页、下载、分析、比较和图表。

[//]: # (cancel)
<a id="cancel"></a>
### 取消与历史

取消终止整个联邦进程组，失败或取消不发布部分结果，先提交的终态不可被覆盖。研究历史可找回旧运行；预览使用服务端 nextOffset。服务重启后遗留 queued/running 运行标为 service_restarted。删除运行或会话会释放引用，共享历史目录保留到最后持有者删除。

[//]: # (replay)
<a id="replay"></a>
### 重放

按冻结输入和实际接受时间线重放，不重新读取用户当前可变输入。


## 案例运行示例

[//]: # (qsts-published-cases)
<a id="qsts-published-cases"></a>
### 已发布 QSTS 案例

`SPARROWZZ_DIR` 指向 sparrowzz 根目录，每次执行使用独立的空输出目录。

```bash
CASE_DIR="${SPARROWZZ_DIR}/dss/helics/ieee34_one_microgrid"
tensoreval-helics capabilities --json
tensoreval-helics cosim contract --json
tensoreval-helics cosim project --case "$CASE_DIR" \
  --result-dir /data/projects/one --report-dir /data/projects/one-report --output-format parquet
tensoreval-helics cosim validate --case "$CASE_DIR"
tensoreval-helics cosim run --case "$CASE_DIR" \
  --result-dir /data/runs/one --report-dir /data/runs/one-report --output-format parquet
tensoreval-helics cosim replay --run-dir /data/runs/one-report
```

案例目录只读；结果、投影和报告目录均置于案例根之外。三微网案例目录为 `ieee34_three_microgrids`。

编辑时先由服务端建立私有输入树，保留网络命名空间；`one_mg` 的曲线只含 `mg1` 的完整 tick 网格。

若通过 CLI 覆盖曲线，先复制投影文件并保持列顺序和类型，校验与运行必须传入同一个文件；新运行使用新的空目录。

```bash
tensoreval-helics cosim validate --case "$CASE_DIR" \
  --input scenario.distribution_load_multiplier=/data/inputs/distribution.parquet
tensoreval-helics cosim run --case "$CASE_DIR" \
  --input scenario.distribution_load_multiplier=/data/inputs/distribution.parquet \
  --result-dir /data/runs/edited --report-dir /data/runs/edited-report --output-format parquet
```
[//]: # (native-cases)
<a id="native-cases"></a>
### 全部原生案例

`dss/helics/examples.json` 登记九个变体。基础馈线、双馈线、EV 的 unmanaged/managed/voltage_dip 和上述两个 QSTS 案例使用 `cosim run`。

```bash
tensoreval-helics cosim run --case /data/helics/ev_grid_control/managed --result-dir /data/runs/ev
tensoreval-helics qsts td-run --case /data/helics/td_tsa_dsa --output /data/runs/td --deadline-s 600
tensoreval-helics qsts hierarchical-run --case /data/helics/transmission_distribution_microgrid --output /data/runs/tdm --deadline-s 600
```

工具自动启动 broker 与所有原生角色。主配／主配微需要原生 HELICS 及 MUMPS 或 MKL 数值后端；案例内含模型和算法包，运行无需 Python、Cargo、RSS bundle 或源码。资源可移动和只读挂载，输出必须在案例外。运行时需要 Python/PYPOWER 的 `td_pypower` 按约定保留在 eig-rs 的 examples 中。

## 兼容性与验收边界

[//]: # (version-matching)
<a id="version-matching"></a>
### 版本与运行边界

- `engine_kind` 固定 `psa_helics`；
- `engine_contract` 固定 `psa-helics-parquet-v1`；
- 应用合同版本 `1`；
- 案例 schema `psa-helics.case/1`。

任意一项不匹配必须在启动求解前失败。tensoreval 的 `tensoreval-parquet-v3` 是独立协议，不得与 `psa-helics-parquet-v1` 混用或静默切换求解器。

运行能力由目标程序的 `capabilities --json` 确认，输入/结果语义由同一程序的 `cosim contract --json` 确认。QSTS 需要 HELICS 3.7.1 和 MUMPS 或 MKL 数值后端；其他研究按机器目录的真实可用状态处理。

本 crate 默认连接原生 HELICS，始终包含 TSA、DSA、主配耦合、Parquet 和 RSS 准备。构建时选择 `mumps` 或 `intel-mkl`（静态简写），也可选择对应动态后端；研究类型与角色由案例配置决定。离线库测试用 `--no-default-features` 关闭 HELICS 链接。

构建应用程序及文档生成器时使用一致 features，并把 `HELICS_ROOT` 指向包含头文件与共享库的 HELICS 安装前缀；数值研究使用所选的 MUMPS 或 MKL 后端。以下以 MUMPS 为例，从仓库根构建：

```bash
cargo build -p psa-helics --release --locked \
  --features mumps --bin tensoreval-helics
```

QSTS 运行器自动选择 broker 主端口并检查两个相邻端口，最多尝试 100 个候选。启动或连接失败时读取本次报告和角色日志，不把失败运行记成成功。

旧成功结果首次读取时校验路径、Parquet 和记录 hash，再计量迁入 CAS 并补齐普通数据集索引；已经迁入的旧记录由增量迁移补齐索引，不增加第二份引用。配额不足时保留原结果供调整配额后重试。

上述 CAS 迁移与配额行为属于 zjudss 服务端集成，不能用 CLI 文档校验代替服务端验收。

文档同步、案例技术验证、真实 LLM 旅程及正式包发布分别验收。文档生成不会设置 `publishable=true`，也不表示真实 LLM 旅程或 Z8 全量交付完成。
