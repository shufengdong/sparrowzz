# 转换与发布历史：第 41—57 轮

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

<a id="第四十一轮-ckt7-8760-点-yearly-发布"></a>

## 第四十一轮 Ckt7 8760 点 Yearly 发布

2026-11-04 将未修改电气命令语义的官方入口 `EPRITestCircuits/ckt7/RunDSS_ckt7.dss` 发布为
schema v2 portable bundle。release `tensoreval`（SHA-256
`46edf137c06179c1984c2aae269bc260b514c29b39e1ed9769f277a7a17dc177`）以
`--no-default-features --features tensoreval-cli,with_dsa_mumps` 构建；严格执行完成两个 Snapshot
solve epoch 和全部 8,760 个 Yearly 时点。bundle 在仓库内和独立临时目录各自执行成功，两次运行
分别耗时约 957 秒和 967 秒，峰值 RSS 约 2.77 GiB 和 2.83 GiB；迁移前后原生参考与比较报告
SHA-256 完全相同。

OpenDSS 对标显式使用 `line_model=exact`，并按本入口发布合同只门禁最终结果，不声明中间轨迹等价。
在最终 epoch 2、`31536000 s`，2,452 个母线相复电压全部匹配：最大/RMS 相对误差分别为
`0.0005814825338454038` 和 `0.0003498953036292401`，最大绝对误差 `0.06685404009506069 V`。
10 个 Monitor 行键中的 14 个复数量全部匹配：最大/RMS 相对误差分别为
`0.0007173422750251094` 和 `0.0005788494690267307`，均通过 `1%` 门限。
`conversion_report.csv` 已由 `unsupported` 改为 `converted`，发布总数由 148 增至 149，尚未发布数
由 111 降至 110。

<a id="ckt7-发布后的候选扫描"></a>

## Ckt7 发布后的候选扫描

[`candidate_scan_2026-11-04.json`](../../evidence/scans/candidate_scan_2026-11-04.json) 使用按相同发布 feature 构建并增加
解析器证据输出的 release `tensoreval`（SHA-256
`382ce2670964ccb5df9d8f7c4c6106ec93dbef5d3892aa6d2f527ce6febffb57`）和固定上游提交，对其余 110 个
`unsupported` 独立入口逐一执行 30 秒 linked conversion；转换成功者
再执行 60 秒 `--check`。扫描无超时：103 个入口在转换阶段返回稳定诊断，7 个生成 linked RSS，
但这 7 个均在检查求解阶段返回诊断。本报告只排序候选，不发布案例，也未修改任何目录状态。

当前首选是
`Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMSnap-B.DSS`。它是 7 个
成功转换入口中唯一由依赖展开后的解析器事件流明确确认创建 `Circuit` 的完整官方入口：converter
展开 22 条本地命令和依赖闭包后报告 388 条 DSS 语句、2 个 solve epoch，其中 366 条来自依赖展开。
linked conversion 用时 `0.043737 s`，生成 RSS
SHA-256 为 `39f434fd5020a1d633aa356beb16c2459dcf1a860cb568023bb98f258b66b71c`。
`--check` 用时 `0.179204 s`，导入执行计划后在 epoch 1 返回
`TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED`：所选 QSTS 方法不支持该网络拓扑。因此下一步是闭合第二个
Snapshot（打开 `line.sw5` 后）的求解合同，再按 `line_model=exact` 对两个 Snapshot 的最终节点电压、
控制终态和 GFM/Storage/PV 相关结果做 OpenDSS 数值门禁，最后才可生成、搬移和发布 bundle。

原始排序的第二、三名分别为 `Examples/Paulo_Example/DSSFiles/solve_snapshot.dss` 和
`Examples/ExpControl/SolveAndExportMonitors.dss`；二者都能生成 linked RSS，但官方文件明确依赖调用者
事先建立的电路状态，不是可独立发布入口，故不作为正式备选。它们应先更正 catalog 分类或定义包含
主入口的复合执行合同，而不是直接发布当前脚本片段。

<a id="第四十二轮-gfmsnap-b-失电孤岛两快照发布"></a>

## 第四十二轮 GFMSnap-B 失电孤岛两快照发布

2026-11-05 将未修改命令语义的官方入口
`Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMSnap-B.DSS` 发布为 schema v2
portable bundle。入口共 388 条展开后 DSS 语句和 2 个 Snapshot epoch；第二次求解前打开
`Line.SW5`，形成无电压参考但仅含无源网络及保持 GFL/IDLING 状态设备的失电孤岛。PSA 现在显式
求解该拓扑：孤岛 32 个母线相电压以及 PVSystem、Storage 和支路终端输出均为精确零；含独立有源
电压参考的孤岛仍按原合同拒绝。

release `tensoreval` 使用
`--no-default-features --features tensoreval-cli,with_dsa_mumps` 构建，SHA-256 为
`1c6dd45ca03d2fb73214e7fb23f7ce3c064a7d6e9ca56a332bb71104755f3d50`。bundle 在仓库内和独立临时
目录均自执行成功，输出 2×284=568 行电压；迁移前后电压 CSV、OpenDSS 参考、元数据和比较结果
SHA-256 均逐字节相同，closure 不含来源树绝对路径。

OpenDSS 对标显式使用 `line_model=exact`，并按本入口合同只门禁最终 epoch 1、`2 s`，不声明中间
轨迹等价。252 个带电节点的最大/RMS 归一化复电压误差分别为 `4.112314026489773e-6` 和
`2.3217050758919202e-6`，低于 `1e-5` 门限；32 个失电节点的 PSA 电压均为精确零，OpenDSS 数值
残差最大 `0.005418309046707934 V`，低于 `0.01 V` 失电判据。`conversion_report.csv` 已由
`unsupported` 改为 `converted`，发布总数由 149 增至 150，尚未发布数由 110 降至 109。

<a id="gfmsnap-b-发布后的候选扫描"></a>

## GFMSnap-B 发布后的候选扫描

[`candidate_scan_2026-11-05.json`](../../evidence/scans/candidate_scan_2026-11-05.json) 使用同一发布 binary 和固定上游提交，
对剩余 109 个 `unsupported` 入口重新执行 30 秒 linked conversion，并只对 6 个转换成功者追加
60 秒 `--check`。103 个入口在转换阶段返回诊断，6 个转换成功者均在检查阶段返回诊断；没有超时，
也没有可直接发布的新入口。报告设置 `publishes_cases=false`，没有改变任何目录状态。

形式排名最前的 6 个入口都依赖预置 OpenDSS 会话状态，不是独立发布案例。排除这些片段后，当前最小的
完整工程候选是 `Examples/Dynamic_Expressions/Dynamic_KundurDynExp.dss`：它显式创建 Circuit，当前
fresh 阻断只有 `PSA.DSS.DYNAMIC.MONITOR_REQUEST_UNSUPPORTED`，下一步需要把运行期 Monitor 的显式
采样、指定缓冲区 Export/Show/Plot 映射到已发布的 Dynamic Monitor 结果合同，再做完整 5 秒动态轨迹
与 OpenDSS 数值门禁。`Run_IEEE123Bus_GFMSnap-C.DSS` 是 GFM 系列的下一入口，但仍同时受
`PSA.DSS.EXECUTION.ORDER_UNREPRESENTABLE` 和 `PSA.DSS.STORAGE.PROPERTY_UNSUPPORTED` 阻断；它要求
在执行开始后有序切换 Storage `ControlMode=GFM`，不能沿用 GFMSnap-B 的失电零输出语义。

<a id="第四十三轮-stevenson-正序-snapshot-发布"></a>

## 第四十三轮 Stevenson 正序 Snapshot 发布

2026-11-07 将未修改的官方入口 `Examples/Stevenson/StevensonPflow.dss` 发布为 schema v2 bundle。
该入口使用 `Set cktmodel=pos`、单相正序网络和 Generator Model 3；准入范围严格限定为单个全新
Snapshot epoch、Newton 求解与 `line_model=exact`，不外推到 time-series 或 multi-epoch continuation。
现成 release `tensoreval`（SHA-256
`3355a4ae97767be49bfc5a7e32186d93b34131810d98f48dacc10f63da18f4ca`）完成 25 条语句、1 个
solve epoch 的严格检查。bundle 搬移到独立临时目录后，从 bundle 根目录自执行成功并输出 5 行电压；
closure 不含来源树或工作区绝对路径。

OpenDSS 对标显式使用 `line_model=exact`。电压、端子电流、端子功率、Generator 聚合功率、元件损耗
和全网复损耗的最大归一化复数误差依次为 `4.706012215396644e-5`、
`5.060234324821709e-4`、`5.134890000010807e-4`、`2.6197402537890573e-4`、
`9.737775970918348e-4` 和 `9.558586294051992e-5`，均低于 `1e-3` 门限。
`conversion_report.csv` 已由 `unsupported` 改为 `converted`，发布总数由 150 增至 151，尚未发布数
由 109 降至 108。既有 `StevensonPflow-3ph.rssbundle` 未修改。

<a id="stevenson-正序发布后的候选扫描"></a>

## Stevenson 正序发布后的候选扫描

[`candidate_scan_2026-11-06-post-stevenson.json`](../../evidence/scans/candidate_scan_2026-11-06-post-stevenson.json)
（SHA-256 `197a90ce76d670de6d68456038d3e5dda83c0280c954c41007776e2c12f6e0be`）使用同一
release binary 和固定上游提交扫描剩余 108 个 `unsupported` 入口。102 个入口在 linked conversion
阶段返回诊断；6 个转换成功者均在 `--check` 阶段返回诊断，并依赖预置会话状态，不能作为独立 bundle
发布。没有超时，也没有完整检查成功；报告设置 `publishes_cases=false`，未改变 catalog 状态。
排除会话片段后，下一完整工程候选仍是
`Examples/Dynamic_Expressions/Dynamic_KundurDynExp.dss`。

<a id="第四十四轮-pv-正-kvar-能力-snapshot-发布"></a>

## 第四十四轮 PV 正 kvar 能力 Snapshot 发布

2026-11-07 将未修改的官方入口
`Examples/InverterModels/PVSystem/NewFeatures/varCapability/PV_currentkvarLimit_kvar.dss` 发布为
schema v2 portable bundle。入口按显式 Snapshot 投影，使用 `line_model=exact` 与 Radial 求解；
准入范围只覆盖该正 kvar 能力案例，不外推到相邻的 `PV_currentkvarLimit_kvarNEG.dss`。

release `tensoreval` 以 `--no-default-features --features tensoreval-cli,with_dsa_mumps` 构建，
SHA-256 为 `876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。官方入口严格检查
12 条 DSS 语句和 1 个 solve epoch；bundle 搬移到独立临时父目录后自执行成功，输出
`voltage.csv` 的 3 行母线相电压，closure 不含来源树绝对路径。

锁定的 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 参考在 2 次迭代内收敛。PSA 对全部 3 个
母线相电压使用 `1e-9` 最大归一化复数误差门限，并对 3 个 PV 相的有功、无功输出使用
`1e-6 W/var` 最大绝对误差门限，全部通过。`conversion_report.csv` 已由
`not_standalone_entry` 改为 `converted`，发布总数由 151 增至 152。该入口原先不在 259 个独立入口
统计内；本轮确认其可独立执行后，独立入口总数增至 260，尚未发布数仍为 108。
完整发布证据见
[`pv_current_kvar_limit_publication_evidence.md`](../evidence/pv-controls.md#pv-current-kvar-limit)。

<a id="第四十五轮-pv-负-kvar-能力-snapshot-发布"></a>

## 第四十五轮 PV 负 kvar 能力 Snapshot 发布

2026-11-07 将未修改的官方入口
`Examples/InverterModels/PVSystem/NewFeatures/varCapability/PV_currentkvarLimit_kvarNEG.dss` 发布为
schema v2 portable bundle。它与正向 sibling 共享 Snapshot、`line_model=exact` 和 Radial 合同，
但使用独立 OpenDSS reference 门禁 `kvarmaxabs=300`：写入的 `kvar=-500` 被限制为三相合计
`-300 kvar`，不能从正向 `kvarmax=200` 结果外推。

源文件 SHA-256 为 `8f3e3389ded5a057984f3efbdfce1962508bda51fea52b6c5bdc7ea457d35a79`。
现有 release `tensoreval` SHA-256 为
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`；严格检查确认 12 条 DSS
语句和 1 个 solve epoch。bundle 搬迁后独立自执行，`voltage.csv` 输出 3 行，closure 不含来源树、
`/tmp` 或工作区绝对路径。

OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 在 2 次迭代内收敛。3 个母线相电压的实际最大归一化
复数误差为 `3.3801475356637357e-10`；3 个 PV 相的实际最大有功/无功绝对误差分别为
`5.820766091346741e-11 W` 和 `1.4551915228366852e-11 var`，通过 `1e-9` 与 `1e-6 W/var`
门限。发布数由 152 增至 153；该入口原先不在独立入口统计内，因此分母由 260 增至 261，尚未发布
数仍为 108。完整证据见
[`pv_negative_kvar_limit_publication_evidence.md`](../evidence/pv-controls.md#pv-negative-kvar-limit)。

<a id="第四十六轮-currentkvarlimite-volt-var-snapshot-发布"></a>

## 第四十六轮 CurrentkvarLimite Volt-Var Snapshot 发布

2026-11-07 将未修改的官方模型入口
`Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_VV.dss` 按显式
Snapshot、`line_model=exact` 和 Radial 合同发布。源文件 SHA-256 为
`ae05f52408aff3795dba85ffe655e16b4711f13aa9daff30b0d524cd3a5af353`；release
`tensoreval` SHA-256 为
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。严格检查确认 15 条
DSS 语句、1 个 solve epoch 和 Circuit bootstrap；bundle 搬迁后独立自执行并输出 3 行母线相
电压，closure 不含来源树、`/tmp` 或工作区绝对路径。

独立 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 reference 在 56 次迭代、28 次控制迭代后收敛。
3 个母线相电压最大归一化复数误差为 `3.3801558328329703e-10`；PV 相 P/Q 在 1.2 MVA
额定容量上的最大归一化误差为 `3.6963573337257865e-6`，分别通过 `1e-9` 与 `1e-5`
门限。测试显式验证一个 Volt-Var 控制器和 `max_control_iter=2000`，没有放宽两个固定 kvar
sibling 的 `1e-6 W/var` 绝对门限。

42 条“自身创建 Circuit 但历史标为 `not_standalone_entry`”的模型入口扫描固定在
[`model_only_snapshot_candidate_scan_2026-11-07.json`](../../evidence/scans/model_only_snapshot_candidate_scan_2026-11-07.json)：
7 条完成显式 Snapshot 转换与检查，报告本身设置 `publishes_cases=false`。本轮只发布具有独立数值
证据的 VV 入口，状态计数变为 154 `converted`、108 `unsupported`、586
`not_standalone_entry`；独立入口分母增至 262，尚未发布数仍为 108。

Kundur DynamicExp 不再列为“小修改”候选：移除 Monitor 输出阻断后依次暴露外部
`DynamicEq`/`DynOut` Generator 模型与 Monitor 端口/mode 语义；临时替换为内置 H/D 后，5 秒末
原生与 PSA 转速约为 `0.6255 rad/s` 和 `3.8242 rad/s`，尚无可发布的轨迹等价性。完整证据见
[`pv_current_kvar_voltvar_publication_evidence.md`](../evidence/pv-controls.md#pv-current-kvar-voltvar)。

<a id="第四十七轮-ieee30-master-snapshot-发布"></a>

## 第四十七轮 IEEE30 Master Snapshot 发布

2026-11-07 将未修改的官方模型入口 `IEEETestCases/IEEE 30 Bus/Master.dss` 按显式 Snapshot、
Newton-Raphson 与 `line_model=exact` 合同发布。源文件 SHA-256 为
`bb0b864c3e63955cad3c6f289832421c24cc0d4dccaf9f66c3be51e8c22d1aba`；release
`tensoreval` SHA-256 为
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。严格检查确认 101 条
DSS 语句、1 个 solve epoch 和 Circuit bootstrap。portable closure 只含 Master 与五个 Redirect
依赖，不含 wrapper `Run_IEEE30.DSS`。

本入口复用已锁定的 IEEE30 原生 OpenDSS NCIM 参考：`projection_evidence.json` 证明官方 Master
与 PSA 可执行投影的对象清单、节点电压、端口电流/功率、元件损耗、控制状态和汇总输出逐文件
字节一致；PSA consumer 显式使用 `line_model="exact"`。catalog 只修改 Master 行，当前计数为
155 `converted`、108 `unsupported`、585 `not_standalone_entry`；独立入口分母增至 263，尚未发布
数仍为 108。完整证据见
[`ieee30_master_snapshot_publication_evidence.md`](../evidence/feeders.md#ieee30-master-snapshot)。

<a id="第四十八轮-ieee8500-master-unbal-snapshot-发布"></a>

## 第四十八轮 IEEE8500 Master-unbal Snapshot 发布

2026-11-07 将未修改的官方模型入口 `IEEETestCases/8500-Node/Master-unbal.dss` 按显式
Snapshot、Radial 与 `line_model=exact` 合同发布。官方入口和既有 PSA fixture 的 SHA-256 均为
`8cbb671b1e353b72d445f361547bd43ac8ed3c90878d7c8dced26ba3bc55f043`；release
`tensoreval` SHA-256 为
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。严格检查确认 7,590 条
DSS 语句、1 个 solve epoch 和 Circuit bootstrap。schema v2 closure 包含 Master、11 个
Redirect/BusCoords 依赖和两个 RSS 入口，不含 wrapper 或 GFM sibling，也不含绝对路径。

已有 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 原生参考锁定 8,531 个节点电压、24,195 个端口
电流/功率、7,275 个元件损耗、7,280 个对象、3,579 个控制状态和 11 个汇总值；PSA consumer
显式使用 `line_model="exact"`。搬移后的 bundle 从根目录自执行成功，完整 PSA `bus_phase` 输出
11,038 行，其中原生门禁要求并比较全部 8,531 个 OpenDSS 节点。catalog 只修改 Master-unbal 行，
当前计数为 156 `converted`、108 `unsupported`、584 `not_standalone_entry`；独立入口分母增至
264，尚未发布数仍为 108。完整证据见
[`ieee8500_master_unbalanced_snapshot_publication_evidence.md`](../evidence/feeders.md#ieee8500-master-unbalanced-snapshot)。

<a id="第四十九轮五个模型入口-snapshot-批量发布"></a>

## 第四十九轮五个模型入口 Snapshot 批量发布

2026-11-07 在前述单入口门禁之后，统一发布两个 CurrentkvarLimite 固定 kvar 模型入口、GFM
IEEE8500 unbalanced Master、官方 IEEE8500 balanced Master 和带未引用 LoadShape 资产的 GFM
balanced Master。五个入口都使用显式 Snapshot、Radial 和 `line_model=exact`，并分别完成严格检查、
schema-v2 manifest/哈希验证与搬移自执行。

CurrentkvarLimite 两入口分别锁定 3 个复电压和 3 个 PV 相 P/Q；官方 `kvarNEG` 文件实际仍写入
正向 `kvar=500`，因此不把它误报成负 kvar。三个 IEEE8500 bundle 均输出 11,038 行电压；GFM
balanced 只比官方 balanced Master 多 `Redirect LoadShapes.dss`，实际闭包没有曲线消费者。按
`bus + phase` 对齐的 11,038 个复电压最大归一化误差为 `1.2399434592283917e-16`，最大绝对误差
`9.094947017729282e-13 V`。它的 closure 仍完整携带 `LoadShapes.dss` 和 `LoadShape1.CSV`。

catalog 只修改这五行，当前为 161 `converted`、108 `unsupported`、579
`not_standalone_entry`；独立入口分母为 269，尚未发布数仍为 108。完整源哈希、release 哈希、
manifest 哈希与数值 consumer 见
[`five_model_snapshot_publication_evidence.md`](../evidence/batches.md#five-model-snapshot)。

<a id="第五十轮五个执行入口批量发布"></a>

## 第五十轮五个执行入口批量发布

2026-11-08 发布 `EPRITestCircuits/ckt5/Run_ckt5.dss`、Storage Quasi-Static Demo、
`IEEETestCases/123Bus/Run_YearlySim.dss`、`Examples/CIM/IEEE13_Assets.dss` 和 Ckt24。
五个未修改官方入口都使用 execution plan 与 `line_model=exact`，分别完成严格检查、schema-v2
closure 哈希验证、独立父目录搬移执行和 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 最终复电压门禁。

Ckt5 完整执行 Snapshot 加 8,760 个 Yearly 点并输出 34,588,428 行；Storage Demo 完成 192 个
7.5 分钟点；IEEE123 完成 720 小时；IEEE13 Assets 和 Ckt24 分别输出 86 行和 7,522 行。
全部原生节点均存在于 PSA 最终结果。五行从 `unsupported` 改为 `converted` 后，catalog 为
166 `converted`、103 `unsupported`、579 `not_standalone_entry`，独立入口分母仍为 269。
完整哈希、数值和搬移证据见
[`next_five_candidate_publication_evidence.md`](../evidence/batches.md#next-five-candidate)。

<a id="第五十一轮五个执行入口批量发布"></a>

## 第五十一轮五个执行入口批量发布

2026-11-08 发布 Ckt24 MemoryMapping 示例的 non-MM、CSV-P、CSV-PQ 三个 100 步 Daily 入口、
Paulo IEEE13 的 Snapshot 加 24 步 Daily 入口，以及 Matlab 目录下 IEEE 519 文件自身的初始化
Snapshot。所有 PSA/OpenDSS 比较均显式使用 `line_model=exact`，并覆盖最终母线复电压和三相源端
P/Q；Matlab 文件的结论不外推到由 `Main_Script.m` 驱动的谐波循环。

三个 Ckt24 bundle 各输出 752,200 行电压，最终 7,522 个原生节点的最大/RMS 归一化误差为
`1.92567e-2` / `2.08902e-3`，源端功率最大误差为 `1.20918e-2`。Paulo 两个 epoch 均锁定
41 个节点和源端功率；Matlab IEEE 519 初始化的 24 个节点最大误差为 `1.5376e-7`。五个 schema-v2
closure 均在独立父目录搬移执行成功，Git 索引内 103 个声明文件与 manifest 哈希全部一致。

catalog 只修改这五行，当前为 171 `converted`、98 `unsupported`、579
`not_standalone_entry`，独立入口分母仍为 269。完整源、manifest、数值和搬移证据见
[`next_five_batch_2_publication_evidence.md`](../evidence/batches.md#next-five-batch-2)。

<a id="第五十二轮五个执行入口批量发布"></a>

## 第五十二轮五个执行入口批量发布

2026-11-08 发布 Ckt24 MemoryMapping 示例剩余的 TXT-P、TXT-PQ、DBL-P、SNG-P 和旧式直接
SNG 五个 100 步 Yearly 入口。通用导入改造只扩展 LoadShape 的小端 IEEE-754 float32/float64
文件物化与 bundle 依赖收集；空文件、错误字节宽度、非有限值、缺失文件和超过 10,000,000 点
均以稳定诊断失败关闭，未扩展到其他 Shape 类。

五个 bundle 各输出 752,200 行电压。显式 `line_model=exact` 的原生门禁各覆盖最终 7,522 个
母线相和三相源端 P/Q；最大复电压相对误差为 `1.92567e-2`，RMS 为 `2.08902e-3`，源端
复功率最大误差为 `1.20918e-2`。五个 schema-v2 closure 均在独立父目录改名后执行成功，
123 个声明文件从 Git blob 复算 SHA-256 零不匹配，DBL/SNG 资产与官方源逐字节一致。

catalog 只修改这五行，当前为 176 `converted`、93 `unsupported`、579
`not_standalone_entry`，独立入口分母仍为 269。该证据只覆盖 100 小时终点，不声明 8,760 小时
性能。完整源、manifest、数值和搬移证据见
[`next_five_batch_3_publication_evidence.md`](../evidence/batches.md#next-five-batch-3)。

<a id="第五十三轮最终小候选组与终局扫描"></a>

## 第五十三轮最终小候选组与终局扫描

2026-11-08 发布未修改官方入口
`IEEETestCases/SecondaryTestCircuit_modified/Master.DSS`。schema-v2 bundle 含 82 个 manifest
声明文件，在独立父目录改名后执行成功并返回相同的 118 行集合。显式 `line_model=exact` 的
OpenDSSDirect 门禁比较全部 118 个 native bus-phase 复电压和三相源端 P/Q：最大/RMS 电压误差
为 `2.97686e-2` / `8.55878e-3`，源端复功率最大误差为 `7.97605e-2`，均通过锁定门限。

catalog 更新为 177 `converted`、92 `unsupported`、579 `not_standalone_entry`。随后用同一个
release 工具重扫全部 92 个未发布入口：85 个转换失败，7 个 linked conversion 成功但 strict
check 全部失败。其中唯一 scope 已确认的完整入口 M1 是 QSTS 拓扑求解器拒绝；其余 6 个是
`circuit_bootstrap=false` 的会话片段。其他入口需要新的生命周期、拓扑/设备语义或原生数值 oracle。
因此严格发布口径下已无可通过小修改发布的剩余案例。本轮只证明一个 Snapshot 终态，不声明
8,760 小时性能。完整证据见
[`final_small_candidates_publication_evidence.md`](../evidence/batches.md#final-small-candidates) 和
[`candidate_scan_2026-11-08-final.json`](../../evidence/scans/candidate_scan_2026-11-08-final.json)。
最终 `dss_import` 全量为 546/546 通过、0 失败、0 忽略，耗时 496.77 秒。

<a id="第五十四轮-yyd-direct-故障-continuation-发布"></a>

## 第五十四轮 YYD Direct 故障 continuation 发布

2026-11-08 发布未修改官方入口 `IEEETestCases/4Bus-YYD/YYD-Master.DSS`。转换器保留
Snapshot 初始化、负荷禁用、单个启用的单相接地 Fault 和后续 `Solve Mode=Direct` 的有序
两 epoch 生命周期，并将 Direct epoch 降为 PSA 的有界 `DirectFault` 执行合同，而不是把它
改名为 Snapshot 或 FaultStudy。

schema-v2 portable bundle 在原目录和独立父目录改名后均执行成功，各输出 36 行 `bus_phase`；
规范化 `voltage.csv` 的 SHA-256 均为
`9dbd2d7f5f742e13b7de4492b3a6202f92a1597a7f6a35dab117b5e1a671853a`。最终故障 epoch
相对 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 锁定参考的最大去共模复电压误差为
`5.258653887720258e-9`，故障电流误差为 `3.763079292555971e-8`，实际故障电流为
`3582.083395714918 A`。重建 release `tensoreval` SHA-256 为
`ca2f21190e54fcda966cb10edcb01ab403c37a96881537bdbccd948ee9aaceff`；bundle 的
manifest/main/managed/source SHA-256 分别为 `897249e49583963ea7aba0f45f255484c0c5b141a6f9330c47994d10cc920f01`、
`0609a88d273e414a8ee64a1c35d5a54196b3d2d88ad66466404539da4578a431`、
`57a5f46d534568742cd79622f2dbc3cd4e8379605bb169883f15060644157a5b` 和
`abc8500b3ed42b87521756ce050fc20c46e8be508cafd67cd86ad65369d75bec`。

该发布只声明 `bus_voltage`/`bus_phase`、`branch_flow`、`fault_state`、执行 trace/diagnostics/events
等具有故障后投影的输出；不把 Snapshot 的 source、transformer、conductor、loss、violation 或
summary 表混作故障后结果。catalog 只修改这一行，当前为 178 `converted`、91 `unsupported`、
579 `not_standalone_entry`，独立入口分母仍为 269。本案例只有两个有界 epoch，不声明 8,760
小时性能。

<a id="第五十五轮-gfmsnap-c-storage-gfm-三快照发布"></a>

## 第五十五轮 GFMSnap-C Storage GFM 三快照发布

本轮发布官方入口
`Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMSnap-C.DSS`。
未修改的源文件 SHA-256 为
`015d819e5aae5e10dc7b2ff73e9c2404c30f2233ce7c0e0fdb65f87e3ffb3dd1`；390 条 DSS
语句降为三个有序 Snapshot epoch：并网 GFL/Idling、打开 `Line.SW5` 后的无源失电孤岛，
以及 `Storage.mystorage` 原子切换为 `State=Discharging ControlMode=GFM` 后的孤岛恢复。
最终时点仍由 Storage sidecar 持有 SOC、额定值和派发状态，电气端口只由同名 Battery GFM IBR
提供，不重复叠加 PQ Storage 注入；该专用端口要求 FourLeg、三支路、无控制 profile，并必须与唯一
同名同母线的 GFM Storage 配对，其他形态继续 fail closed。

`line_model=exact` 的 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 门禁逐项比较三个 epoch
各 284 个母线相。820 个带电值的最大/RMS 归一化复电压误差分别为
`4.112314026398848e-6` / `1.3059573532909089e-6`，低于 `1e-5`；中间 epoch 的 32 个
失电节点集合一致，最终 epoch 全部恢复。最终 Storage 复功率误差为
`1.8875642641941777 VA`，低于 `2 VA`。full、stream、projected-stream、trace-stream 和
retained-trace API 均保留三个 epoch；公开 `bus_phase` 投影不会泄漏内部 `gfm_state`，但会在运行时
保留它以完成 Storage 派发记录。

按 `--no-default-features --features tensoreval-cli,with_dsa_mumps` 重建的 release
`tensoreval` SHA-256 为
`6cf0f10fead0698bb8f96febbbe17b3eaf206cd907c9987774b6391b8ff5eb59`。schema-v2 bundle
的 manifest/main/managed SHA-256 分别为
`37751b23c8a1e7be0727e0a9ea419d2fe129777e68f49a5469764cd4b81582d1`、
`a9f174abefa90dc0485989e01db17bc742679db0bfc489f3efe6bce026cf9b88` 和
`57a5f46d534568742cd79622f2dbc3cd4e8379605bb169883f15060644157a5b`。bundle 搬到改名的
独立父目录后执行成功，输出 852 行 `voltage.csv`，SHA-256 为
`e2c5a105b7e51682082e64ffbb075c3764af7c0085b046e09dd6ff6a277e51b3`。
catalog 只修改这一行，当前为 179 `converted`、90 `unsupported`、579
`not_standalone_entry`，独立入口分母仍为 269。本案例只有三个有界 Snapshot，不声明 8,760
小时性能。

<a id="第五十六轮-epri-m1-无-pv-两快照终态发布"></a>

## 第五十六轮 EPRI M1 无 PV 两快照终态发布

本轮发布官方入口 `EPRITestCircuits/epri_dpv/M1/Master_NoPV.dss`。未修改的固定上游入口生成
schema-v2 bundle，严格检查覆盖 4,279 条 DSS 语句、两个有序 Snapshot epoch 和 Circuit
bootstrap。公开 `main.rss` 与托管入口都显式使用 `line_model=exact`；原目录及搬移改名后的
bundle 各输出 6,356 行，结果逐字节相同。

最终 epoch 的 OpenDSS 门禁比较 3,153 个母线相复电压、`Line.temp2` 端口和 M1 变压器两侧的
三组复功率、全网复损耗、调压器 tap 与三个电容器状态。电压最大/RMS 归一化复误差为
`9.141043688582145e-5` / `2.7928383278329492e-5`，接口功率为
`6.054447326642671e-5` / `3.934058746697034e-5`，总损耗最大归一化误差为
`2.8505834749390895e-4`；tap 精确一致，电容状态为 `Cap1=[0]`、`Cap2=[1]`、`Cap3=[1]`。
25 个禁用开关端点由 PSA 显式保留为精确零电压，而 OpenDSS 不把它们列入 `AllBusNames`；门禁只
允许这组固定键，且要求每个键存在并精确为零。M1 变压器不出现在 PSA 的
`transformer_winding_flow` 投影中，因此其两侧功率从具有固定 SourceBus→temp 方向的
`branch_flow` 求和，并继续要求 transformer winding 输出表存在。

catalog 只将该入口一行由 `unsupported` 改为 `converted`，当前为 180 `converted`、89
`unsupported`、579 `not_standalone_entry`，独立入口分母仍为 269。完整身份、哈希、搬移和
数值证据见 [`epri_m1_no_pv_publication_evidence.md`](../evidence/feeders.md#epri-m1-no-pv)。
本合同只覆盖无 PV 入口第二个 Snapshot 的最终电气状态；不声明 PV、可靠性、Monitor 通道等价、
QSTS 轨迹或 8,760 小时/年度性能。

<a id="第五十七轮-civinlar-十步电容默认状态发布"></a>

## 第五十七轮 Civinlar 十步电容默认状态发布

本轮发布官方入口 `Examples/civinlar model/regulator.dss`。有界改造只补齐省略多步
Capacitor `states` 时的 OpenDSS 默认值：`numsteps=10` 先形成十个投入状态，再由原有 CapControl
运行时执行；显式状态数量不足或内容非法继续失败关闭。未修改官方源，也未触碰 GFM 合同。

严格检查展开 25 条 DSS 语句和一个 Snapshot epoch。显式 `line_model=exact` 的原生门禁比较
全部 12 个母线相复电压、源端复功率、全网复损耗、调压器 tap 与十步电容终态；最大归一化误差
依次为 `4.336207768984044e-7`、`1.8861771742005504e-5` 和
`3.086740648099175e-5`，tap 为 `0.9925`、电容终态为 `1/10` 步投入，均与 OpenDSS 一致。
原位置和改名搬移后的 bundle 都输出 12×11 电压表且逐字节一致，SHA-256 为
`e38ce30b134f9a319c8fc30cd1a472537cfcded1d70ed9eb1c8e8baa04ab97d6`。

catalog 当前为 190 `converted`、80 `unsupported`、578 `not_standalone_entry`。同批 CIM
`IEEE13_CDPSM.dss` 的两相 Wye Storage 导入已解锁，但完整官方入口仍因既有空载三次绕组及
分相 PV/Storage 数值交互不收敛，保持未发布。完整身份、哈希、搬移和阻塞证据见
[`civinlar_regulator_publication_evidence.md`](../evidence/feeders.md#civinlar-regulator)。本案例只有
一个 Snapshot，不声明 QSTS 轨迹或 8,760 小时/年度性能。

<a id="三个同名-ieee_519dss-的边界"></a>

### 三个同名 `IEEE_519.DSS` 的边界

三个文件名称相同，但入口合同和发布结论不同：

| 官方入口 | `.dss` 自身执行内容 | 当前结论 |
|---|---|---|
| `Examples/HarmonicsTMode/IEEE_519.DSS` | 进入 HarmonicT，跨多次 `Solve` 依次打开两个开关 | 完整 HarmonicT 入口，bundle 已发布 |
| `Examples/HarmonicsVariableLoad/IEEE_519.DSS` | 进入 HarmonicT，跨 `Solve` 修改负荷状态 | 完整 HarmonicT 入口，bundle 已发布 |
| `Examples/Matlab/HarmonicT_MATLAB/IEEE_519.DSS` | 只构造网络并执行初始化 `Solve` | 初始化 Snapshot bundle 已发布；时间循环仍由同目录 `Main_Script.m` 通过 COM API 驱动 |

因此不能用 Matlab 目录下文件的转换结果声明完整 Matlab HarmonicT 工作流等价，也不应把它作为
第三个完整 HarmonicT 工作流增加算法覆盖数。若以后接入该工作流，需要先定义 Matlab 外部命令序列
到 RSS study 的独立转换合同和数值门禁。

基线失败不能解释为 PSA 没有覆盖这些网络和算法。当时的转换链在 PSA 前后又维护了
命令分类、Snapshot `Set` 白名单和诊断白名单；这些规则已经落后于 PSA 的 DSS importer 与执行计划。
按“同一网络/算法或 PSA execution projection 已有数值证据、改造前首要失败点位于转换/编排层”
这一口径，基线扫描中的下面 19 个入口曾被确定为**底层功能有覆盖，但基线转换没有成功**。
表中的阻断原因是改造前证据，不表示当前定向复测结果；已经复测的入口以上文“首轮改造进展”为准：

| 已有 PSA 覆盖 | 基线未成功的官方入口 | 基线首要阻断 | 判断 |
|---|---|---|---|
| IEEE 4 八种接线的 V/I/P/Q/loss 与状态 | `IEEETestCases/4Bus-DY-Bal/4Bus-DY-Bal.DSS`、`IEEETestCases/4Bus-GrdYD-Bal/4Bus-GrdYD-Bal.DSS`、`IEEETestCases/4Bus-YD-Bal/4Bus-YD-Bal.DSS`、`IEEETestCases/4Bus-YY-Bal/4Bus-YY-Bal.DSS`、`IEEETestCases/4Bus-YYD/YYD-Master-step1.DSS` | `Set EarthModel=Carson` 被 `dss2rss` 的 Snapshot 白名单拒绝 | PSA importer 已处理相同设置；属于重复白名单造成的转换缺口。 |
| IEEE 4 open-Y/open-delta 数值案例 | `IEEETestCases/4Bus-OYOD-Bal/4Bus-OYOD-Bal.DSS` | `Solve` 的位置参数被执行计划拒绝 | 网络和求解已有数值覆盖；还需补 OpenDSS `Solve` 位置参数规范化。 |
| IEEE 13 原始模型、控制、潮流、短路和谐波 | `IEEETestCases/13Bus/IEEE13Nodeckt.dss` | Snapshot 投影后找不到 `IEEELineCodes.DSS` | 原始 `Source` 能取得依赖；转换器重建内存 `Source` 后丢失了相对路径上下文。 |
| IEEE 34 原始调压网络 | `IEEETestCases/34Bus/Run_IEEE34Mod1.dss`、`IEEETestCases/34Bus/Run_IEEE34Mod2.dss` | 单个 Snapshot `Solve` 被送入静态 importer，RegControl 被判为未执行 | 应走 PSA 的有序执行计划与控制求解，而不是静态投影。 |
| IEEE 37 active open-delta RegControl | `IEEETestCases/37Bus/ieee37.dss` | `Set maxiterations=100` 被 Snapshot 白名单拒绝 | PSA 已闭合终态电气量和 tap；迭代预算需要映射到 PSA 参数。 |
| IEEE 123 调压与组合控制 | `IEEETestCases/123Bus/Run_IEEE123Bus.DSS`、`IEEETestCases/123Bus/P174_Run_VoltageProfile.DSS` | 与 IEEE 34 相同，错误选择静态 importer | 底层网络和控制已有数值覆盖；入口仍需在修复后完整复测后续报告命令。 |
| EPRI J1 静态、三时段 QSTS 与 RelCalc | `EPRITestCircuits/epri_dpv/J1/Master_noPV.dss`、`EPRITestCircuits/epri_dpv/J1/Master_withPV.dss` | `Set maxiter=100` 被 Snapshot 白名单拒绝 | PSA 已有相同原始入口的数值证据；迭代预算未从 DSS 映射到 PSA 参数。 |
| IEEE 8500 原始 balanced/unbalanced 网络 | `IEEETestCases/8500-Node/Run_8500Node.dss`、`IEEETestCases/8500-Node/Run_8500Node_Unbal.dss` | `Set maxiterations=20` 被 Snapshot 白名单拒绝 | PSA 已直接导入原始 master 并闭合单步数值。 |
| IEEE 8500 两工作点与 2,900 步 duty | `IEEETestCases/8500-Node/P174_Run_Voltage_Profile.DSS`、`IEEETestCases/8500-Node/P174_Run_360kW_PV.DSS` | retained reliability warning 被当成错误；Snapshot→Duty 被分类器一概判成 mixed study | 前者是诊断严重性使用错误，后者已由 PSA 多 epoch/continuation 合同覆盖。 |
| IEEE 118 Generator 网络 | `IEEETestCases/IEEE118Bus/master_file.dss` | `Mode=Snap` 未归一化为 Snapshot | `snap` 是解析别名缺口。PSA 已覆盖模型和独立 PYPOWER 数值链；原生 OpenDSS 53-Generator deck 本身仍是不收敛边界，不能据此声明原脚本结果一致。 |

下面几组只能判定为“底层原语存在、入口尚未闭环”，不能计入上述 19 个确定案例：

- 三个 `Mode=FaultStudy` 官方入口均已由确定性故障枚举和 typed 结果主键接入；IEEE37 新增
  175 个全母线场景的独立 OpenDSS 数值参考。
- IEEE 519 两个优先入口已经通过；其他谐波入口仍需逐条核对脚本命令、频率集合和输出语义。
- 26 个 mixed-study 入口多数是 Snapshot 初始化后转 Daily/Duty。PSA 支持多 epoch 和跨时点状态，
  但其中还包含 GFM、Storage、UPFC 等不同对象，取消分类器的统一拒绝后仍需逐文件复测。
- 27 个 `REQUEST.SOURCE.ESCAPES_ROOT` 入口的首要问题是 epoch/内存 `Source` 没有保留声明文件的
  目录身份。路径修复只消除第一个阻断；本轮已闭合 LoadShape 的 MemoryMapping 与二进制
  Sng/Dbl 合同，其他 Storage 行为仍可能落在 PSA 的明确边界外。
- DynamicEq/DynOut、VCCS、用户 DLL、EMT、V12 未覆盖的 IBR 暂态、AutoTrans 未支持接法、
  特殊节点编号和两个求解器都拒绝的拓扑属于当前真实能力边界。普通 Dynamic/Dynamics 已有
  有界 adapter，仍须逐入口通过转换、自执行和数值门禁后才能列为已发布案例。
