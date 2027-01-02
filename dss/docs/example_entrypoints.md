# 示例入口与证据目录

本文件由 `dss/tools/audit_example_entrypoints.py --write` 生成，机器清单见 [example_entrypoints.json](example_entrypoints.json)。从 eig-rs 根目录执行：

```bash
python3 sparrowzz/dss/tools/audit_example_entrypoints.py --check
```

工具不构建、不执行仿真。284 个 bundle 仅复用各来源报告与发布记录，不重新读取 manifest、核验哈希或投影。官方清单中的 46 个未支持入口和 545 个模型或片段仅分类，不自动运行或修复。

## 当前验收规则

只有 `rssbundle/` 要求固定 OpenDSS 参考数值对标；基础 RSS、策略等现有案例检查运行及有效结果。HELICS 继续检查联邦协议与结果交付。详见[案例验收规则](example_acceptance.md)。候选 tensoreval 的版本和 SHA 只记录，不作为准入条件；历史验收记录不随规则变更改写。

[HIL 案例](../hil/README.md)由独立索引维护，按声明检查退出码、动作与通信证据，不计入本 JSON 的基础 RSS 数量。预期保护失败与实际保护通过分别记录；重新生成本目录不会运行 HIL 案例。

## 如何判断“独立运行”

一个 tensoreval 进程须完成该案例的业务判断、求解、物理反馈和状态推进。Python 离线生成、身份冻结与独立验收分别登记；零 `dssprocess` 不能推导零 Python 业务宿主。真实 HELICS 实验单列协同集成，不能以单体潮流替代。

静态依赖检查、历史完整数值验收、已登记 CLI 运行及真实协同协议验收是不同证据。JSON 的 `execution_evidence` 保留原运行身份；重新生成目录不执行这些研究，不据 `/tmp` 是否仍在而伪造新验收。下文“已登记”均不表示本次按最新源码重新运行。

## 官方发行清单（此前已检查）

| 分类 | 数量 | 证据 |
|---|---:|---|
| 已发布 bundle | 261 | [既有转换报告](../rssbundle/conversion_report.csv) |
| 未支持入口 | 46 | [既有转换报告](../rssbundle/conversion_report.csv) |
| 模型或片段 | 545 | [既有转换报告](../rssbundle/conversion_report.csv) |

JSON 的兼容字段 `standalone_count` 为 converted 与 unsupported 桶之和（307），不证明这些来源都具备独立 Circuit、Solve 或完整依赖。not_standalone_entry 同时包含可显式研究的完整模型和不能独立运行的片段；选择规则见 [研究类型选择](dss_to_rss.md#study-selection)。最新发布依据见 [rssbundle 发布清单](../rssbundle/docs/README.md)。

既有审计记录 16 份 gfm_provenance.numerical_parity=false：固定十五例 GFM 集及 Microgrid/ISource/Master；psa_gfm_approx_v1 不代表 OpenDSS 全动态数值等价。本轮不重新核查。

## 独立来源清单

| 来源 | 已发布 | 未发布 | 模型或片段 |
|---|---:|---:|---:|
| [CSIRO/LVFT](../rssbundle/CSIRO/LVFT/conversion_report.csv) | 23 | 0 | 0 |

独立来源的身份、参考及发布依据见 [rssbundle 发布清单](../rssbundle/docs/README.md)。

## basic 基础案例

命令均从 eig-rs 根目录运行；运行前准备显式列出的资产和所需数值后端。

| 入口 | 类型 | CLI | 证据/边界 |
|---|---|---|---|
| [4bus_daily_qsts.rss](../basic/4bus_daily_qsts.rss) | QSTS | `tensoreval --df sparrowzz/dss/basic/4bus_daily_qsts.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；原生 QSTS 默认导出末态；全部时步须显式 result_steps="all"，策略累计审计按各表合同 |
| [4bus_dy_run.rss](../basic/4bus_dy_run.rss) | QSTS | `tensoreval --df sparrowzz/dss/basic/4bus_dy_run.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；原生 QSTS 默认导出末态；全部时步须显式 result_steps="all"，策略累计审计按各表合同 |
| [IEEE13Nodeckt_harmonic_run.rss](../basic/IEEE13Nodeckt_harmonic_run.rss) | 谐波 | `tensoreval --df sparrowzz/dss/basic/IEEE13Nodeckt_harmonic_run.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [aoe_low_voltage_cap_qsts.rss](../basic/aoe_low_voltage_cap_qsts.rss) | QSTS | `tensoreval --df sparrowzz/dss/basic/aoe_low_voltage_cap_qsts.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；原生 QSTS 默认导出末态；全部时步须显式 result_steps="all"，策略累计审计按各表合同 |
| [aoe_switch_control_qsts.rss](../basic/aoe_switch_control_qsts.rss) | QSTS | `tensoreval --df sparrowzz/dss/basic/aoe_switch_control_qsts.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；原生 QSTS 默认导出末态；全部时步须显式 result_steps="all"，策略累计审计按各表合同 |
| [bmopf_4bus_power_flow.rss](../basic/bmopf_4bus_power_flow.rss) | 静态潮流 | `tensoreval --df sparrowzz/dss/basic/bmopf_4bus_power_flow.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [bmopf_ieee13_power_flow.rss](../basic/bmopf_ieee13_power_flow.rss) | 静态潮流 | `tensoreval --df sparrowzz/dss/basic/bmopf_ieee13_power_flow.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [bmopf_ieee34_power_flow.rss](../basic/bmopf_ieee34_power_flow.rss) | 静态潮流 | `tensoreval --df sparrowzz/dss/basic/bmopf_ieee34_power_flow.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [case14_4bus_master_slave_pf.rss](../basic/case14_4bus_master_slave_pf.rss) | 主从分裂 | `tensoreval --df sparrowzz/dss/basic/case14_4bus_master_slave_pf.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；显式三轮数据交换，不保证第三轮收敛；不是 HELICS 联邦 |
| [ieee123_power_flow.rss](../basic/ieee123_power_flow.rss) | 静态潮流 | `tensoreval --df sparrowzz/dss/basic/ieee123_power_flow.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [ieee13_daily_qsts.rss](../basic/ieee13_daily_qsts.rss) | QSTS | `tensoreval --df sparrowzz/dss/basic/ieee13_daily_qsts.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；原生 QSTS 默认导出末态；全部时步须显式 result_steps="all"，策略累计审计按各表合同 |
| [ieee13_harmonic.rss](../basic/ieee13_harmonic.rss) | 谐波 | `tensoreval --df sparrowzz/dss/basic/ieee13_harmonic.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [ieee13_power_flow.rss](../basic/ieee13_power_flow.rss) | 静态潮流 | `tensoreval --df sparrowzz/dss/basic/ieee13_power_flow.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [ieee13_short_circuit.rss](../basic/ieee13_short_circuit.rss) | 短路 | `tensoreval --df sparrowzz/dss/basic/ieee13_short_circuit.rss --result-dir /tmp/NEW_RESULT_DIR --output-format parquet` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [ieee34Mod1_harmonic_run.rss](../basic/ieee34Mod1_harmonic_run.rss) | 谐波 | `tensoreval --df sparrowzz/dss/basic/ieee34Mod1_harmonic_run.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [ieee34_harmonic.rss](../basic/ieee34_harmonic.rss) | 谐波 | `tensoreval --df sparrowzz/dss/basic/ieee34_harmonic.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [ieee34_power_flow.rss](../basic/ieee34_power_flow.rss) | 静态潮流 | `tensoreval --df sparrowzz/dss/basic/ieee34_power_flow.rss --result-dir /tmp/NEW_RESULT_DIR --output-format csv` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |
| [ieee34_short_circuit.rss](../basic/ieee34_short_circuit.rss) | 短路 | `tensoreval --df sparrowzz/dss/basic/ieee34_short_circuit.rss --result-dir /tmp/NEW_RESULT_DIR --output-format parquet` | 已登记CLI成功（原运行身份与独立数值证据另列）；仅脚本声明的研究/输出 |

原生 QSTS 的常规电气表默认仅导出末态。若要全部时步，在脚本参数表显式设置 `result_steps="all"`；这不是命令行全局开关，也不改变原时间轴或策略门槛。DSS 执行计划门面遵循其独立输出合同。

## 七个当前策略案例

| 案例 | 当前入口 | 证据 |
|---|---|---|
| [low_voltage_cap](../strategies/low_voltage_cap/model.csv) | `tensoreval --df sparrowzz/dss/basic/aoe_low_voltage_cap_qsts.rss --result-dir /tmp/NEW_RESULT_DIR` | 当前验收仅要求运行与有效输出；本轮检查入口 |
| [switch_control](../strategies/switch_control/model.csv) | `tensoreval --df sparrowzz/dss/basic/aoe_switch_control_qsts.rss --result-dir /tmp/NEW_RESULT_DIR` | 当前验收仅要求运行与有效输出；本轮检查入口 |
| [ieee13_pv_voltage_control](../strategies/ieee13_pv_voltage_control/README.md) | `tensoreval --df sparrowzz/dss/strategies/ieee13_pv_voltage_control/native/main.rss --result-dir /tmp/NEW_RESULT_DIR` | 当前验收仅要求运行与有效输出；本轮检查入口 |
| [ieee123_microgrid_aoe](../strategies/ieee123_microgrid_aoe/README.md) | `bash sparrowzz/dss/strategies/ieee123_microgrid_aoe/native/run.sh TENSOREVAL tou__normal optimized /tmp/NEW_RESULT_DIR` | 当前验收仅要求运行与有效输出；本轮检查入口 |
| [ieee123_restoration_aoe](../strategies/ieee123_restoration_aoe/README.md) | `tensoreval --df sparrowzz/dss/strategies/ieee123_restoration_aoe/native/main.rss --result-dir /tmp/NEW_RESULT_DIR` | 当前验收仅要求运行与有效输出；历史OpenDSS验收保留原身份 |
| [decc_admm_aoe](../strategies/decc_admm_aoe/README.md) | `tensoreval --df sparrowzz/dss/strategies/decc_admm_aoe/native/main.rss --result-dir /tmp/NEW_RESULT_DIR` | 当前验收仅要求运行与有效输出；历史OpenDSS验收保留原身份 |
| [ieee33_stochastic_aoe](../strategies/ieee33_stochastic_aoe/README.md) | `tensoreval --df sparrowzz/dss/strategies/ieee33_stochastic_aoe/native/main.rss --result-dir /tmp/NEW_RESULT_DIR` | 当前验收仅要求运行与有效输出；历史OpenDSS验收保留原身份 |

低电压观察与开关分别复用基础 RSS；其余由各自 `native/main.rss` 进入同进程 AOE/原生物理。IEEE123 双 AOE 的薄启动器仅冻结身份并注入 `inputs/spec`，无 Python 业务宿主。当前只要求运行成功并产出有效结果；运行身份继续记录，独立参考为历史研究证据。历史登记的独立验收：ieee123_restoration_aoe、decc_admm_aoe、ieee33_stochastic_aoe，原运行身份及报告见JSON。IEEE13和双AOE完整轨迹保留前次数值证据身份。具体范围与二进制 SHA-256 见 JSON。

## HELICS 协同集成

| 案例 | 原目标入口 | 单体替代 |
|---|---|---|
| [ieee34_one_microgrid](../helics/README.md) | `tensoreval-helics cosim run --case ieee34_one_microgrid --result-dir /tmp/NEW_RESULT_DIR` | 不等价；保留 broker/federates |
| [ieee34_three_microgrids](../helics/README.md) | `tensoreval-helics cosim run --case ieee34_three_microgrids --result-dir /tmp/NEW_RESULT_DIR` | 不等价；保留 broker/federates |

本轮检查案例文件闭包及 catalog 哈希；既有发布 validate/run/replay 是前次协议证据。本轮未重新启动联邦。

## PSA Rust Cargo 示例与输入

[PSA 示例索引](../../../psa/examples/README.md)维护原生 RSS、API/流式回调和独立参考的具体边界。下表动态读取 Cargo 与根 `.rs` 入口，不将离线工具或历史对照计入“全部仿真案例通过”。

| Cargo 入口 | 类别 | required-features |
|---|---|---|
| `aoe_strategy_qsts` | 库 API 示例；原生 RSS 见 PSA 索引 | `aoe-strategy` |
| `build_rspower_package` | 离线软件包生成工具 | `tsa` |
| `codex_aoe_voltage_case` | 库 API 示例及 IEEE13 独立参考 | `aoe-strategy` |
| `dss_to_bmopf` | 离线模型转换工具 | `dsa` |
| `ieee123_microgrid_aoe` | 库 API 示例及双 AOE 独立参考 | `aoe-strategy,mumps` |
| `transmission_timeseries` | 库 API/流式回调示例；原生 RSS 边界见 PSA 索引 | `tsa` |

## 历史课件与已移除教学快照

notes教学副本属于本地历史资料；重复的受控教学快照目录已移除，完整日使用策略案例的原生入口。原 ignored 文件不改写。

旧教学快照的[来源身份](history/teaching_snapshots/source_identity.json)和[八项实际运行记录](history/teaching_snapshots/execution.json)已归档；其中的文件路径、哈希、命令和结果属于删除前的历史身份，不作为当前可运行入口或本轮验证。原案例可从删除前的 sparrowzz 提交 `c7d7fcc` 查阅。

当前完整日使用[IEEE123 双 AOE 原生入口](../strategies/ieee123_microgrid_aoe/README.md)；它与旧单工作点快照的研究范围不同。课件第三版数值与实验保留原身份，重新生成此索引不重建 PPTX，也不重跑课件实验。

## 已登记的实际验证记录

基础案例迁移前的十八项[旧运行记录](history/basic_examples/execution-before-move.json)保留原路径、哈希和结果；它们不作为新目录的运行证据。机器清单格式为 `dss.example-entrypoints/2`，基础入口使用 `basic_rss` 字段。

目录迁移时的[旧二进制点检](history/basic_examples/migration-runtime.json)共运行十八项：十七项成功，开关控制一项报告 `aoe_strategy_unknown_target`。同一二进制在隔离目录运行迁移前原文件复现相同拒绝；这份历史报告保留失败原貌，与后续修复验收分别登记。

基础案例 CLI 运行登记在 `execution_evidence.basic_rss`：18 个基础 RSS 运行成功并通过输出检查。另有 2 项真实 CLI 回归验证末态交付和延时开断、支路电流与重求解。具体二进制、输入身份及验证范围见 JSON；CLI 成功不扩张为新增 OpenDSS 数值对标。

JSON 的 `execution_evidence` 还登记PSA新RSS与重建Rust例程对照、论文案例正式验收及拒绝性测试；已移除教学快照的旧运行记录单独归档。已登记的历史回归：MEMS库236项及dss_script 39项通过，跳过 `audit_all_rssbundle_dataframe_projections`；不代表本次更新重新执行。入口的CLI成功不扩张为新增OpenDSS逐点对标。

## 更新目录

```bash
python3 sparrowzz/dss/tools/audit_example_entrypoints.py --write
python3 sparrowzz/dss/tools/audit_example_entrypoints.py --check
```

仅在已有实际运行报告时用 `--execution-report FILE` 登记其 JSON 元数据，再执行 `--write`。工具不运行该报告中的命令，不将报告登记解释为重新数值验证。
