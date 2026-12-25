# 主配案例的来源、历史验证与结果合同

本文提炼迁移前案例说明。数值审计表为 `expected/` 中的历史独立参考记录，不表示本次重新执行了所有外部参考求解器。当前运行命令见 [README](README.md)。

## 验收与限制

[验证摘要](expected/validation-summary.json)、[时序曲线](expected/comparison.svg)与 [CSV](expected/curves.csv)记录实际输入身份、构建身份、后端、版本、计数与误差。独立参考使用 PYPOWER 5.1.21；共同调度 PF 对比全部母线电压、REF 对齐相角、机组母线总出力及支路两端潮流。独立 OPF 比较目标与原约束可行性，另外从保存的原输入重算 KCL、支路电流、容量、电压、机组边界和多项式成本，不采用求解器缓存的 violation 作验收。

| 最终验收项 | 实测 |
|---|---:|
| 同进程／HELICS 每次 PF、OPF | 288、96 |
| 两路径原生主网、边界与配网结果最大数值差 | 0 |
| 共同调度独立 PF 最大母线 VM 差 | 2.00×10⁻¹⁵ pu |
| 独立 PF 最大支路两端 P/Q 差 | 2.17×10⁻¹¹ MVA |
| 独立 OPF 最大目标差 | 5.63×10⁻⁶ |
| 原输入重算 PF／OPF 最大物理残差 | 9.80×10⁻⁹／4.48×10⁻¹¹ pu |
| 官方电压相关系数／电压范围差 | 0.998669／0.005397 pu |
| 官方 PCC 负荷相对 RMSE | 3.4375% |

[逐步审计](expected/audit.json)保存全部 288 个时点的检查与 96 个独立优化目标。最终七张数据表逐列核对锁定的逐步投影，第八表的完整元数据与 `metadata.json` 对照；多馈线归属、PCC 映射、初始及跨步边界、原生 E/V/I/S 和 OPF 日程也独立核对。两路径的 14 张原生配网结果表逐步文件摘要相同。输入及输出身份分别归档于 [input-identity.json](expected/input-identity.json) 和 [output-identity.json](expected/output-identity.json)。归档身份不代替完整可运行案例，完整数据由下面的命令重建。

独立 OpenDSS 固定快照另通过四个工况，最大逐相功率差 0.005071 VA、最大复电压差 2.75×10⁻⁵ V。相关回归及构建组合见 [regression-summary.json](expected/regression-summary.json)。

官方归档来自 `GMLC-TDC/HELICS-Examples` 固定提交 `160409d079d5a95bc08d37e7eef76d4748f8e9a8`。趋势门槛为电压相关系数 ≥0.99、电压范围差 ≤0.01 pu、负荷相对 RMSE ≤5%。官方模型使用在线调节器和 ZIP 负荷，本例使用固定控制的派生馈线，线路为 `exact`。官方负荷 CSV 首行有原脚本视图覆盖现象；本例保留首行原样比较，不移动曲线。TSA 的 IPOPT 与 PYPOWER PIPS 具有不同优化路径，不要求最优点逐元素一致。

## 结果与错误

八张最终 Parquet 固定为 `ts_bus`、`ts_gen`、`ts_branch`、`ds_bus_phase`、`ds_branch_flow`、`pcc_exchange`、`step_summary`、`metadata`。全部共享一个 run_id，TSA 三表保留 `stage=opf/pf` 和实际输入／调度；配网两表保留原生符号和 W/var 单位。PCC 每相一行，保留输入／输出边界、实际端口电压电流、三相功率及接口损耗。

`steps/000000/…` 保存每步真实接受记录和 14 张原生配网结果表，`steps.jsonl` 锁定逐步文件身份。HELICS 的各角色证据另在 `actors/`。写入器记录 accepted/written 进度，数值接受后写失败不会回退数值状态或重算当前 tick。最终八表和摘要交付后才发布 `complete=true`；消费者以最终 metadata 的 complete 为准。它不提供断电恢复或跨进程续算。

原生主网步绑定案例和主侧研究摘要，馈线步另绑定逻辑模型和设备曲线执行摘要，拒绝把其他场景的结果赋予当前研究身份。帧解码前检查元素及解压字节预算；资产清单读写均限制 1 MiB，结果元数据限制 16 MiB 并在创建输出目录前预检。角色索引采用定长摘要链接、公共写入器采用增量索引 SHA；合并只保留当前步骤，不把数值历史或全部详细记录收进内存。

应用直接调用 `TdSession::prepare_step/commit/step`，或组合 `TdMasterSession` 和 `TdFeederSolver`；逐步会话不累积历史。错误包含 stage、code、tick、PCC／网络与来源错误；Rust 收集调用的运行错误还携带已接受前缀。八张 DataFrame 是应用结果的投影和落盘格式。

