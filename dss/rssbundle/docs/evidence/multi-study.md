# 多研究序列与变压器发布证据

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

## 本页记录

- [Auto1bus / Auto3bus 八 epoch 发布证据](#autotrans-multi-epoch)
- [多研究序列批量发布证据](#multi-study-sequence-batch)

<a id="autotrans-multi-epoch"></a>

## Auto1bus / Auto3bus 八 epoch 发布证据

原记录：`autotrans_multi_epoch_publication_evidence.md`。

日期：2026-11-11

<a id="autotrans-multi-epoch--固定来源与-artifact"></a>

### 固定来源与 artifact

- 上游：`electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，根目录
  `Version8/Distrib`。
- `Examples/AutoTrans/Auto1bus.dss` 源 SHA-256：
  `64e98e52196bae0309ebbe17e36acc59d8315d4fa4f76a4ca13b4196982f18c1`。
- `Examples/AutoTrans/Auto3bus.dss` 源 SHA-256：
  `6dd3e0bee54d57363f8ff942f90eacb929d995fd438df12c385c1a412c357ef5`。
- release `tensoreval` SHA-256：
  `ee3365237a9e183973c522edd7d122679c7cae68d1dbe5cf3207078c6d8fc36f`；构建命令显式使用
  `--no-default-features --features tensoreval-cli,with_dsa_mumps`。
- 两个 artifact 均为 schema-v2 `execution_plan`、Newton、`opendss-native`，各包含原始 DSS、
  `main.rss`、`managed.rss` 和 manifest。manifest SHA-256 分别为
  `018f7e432f23e0c0e93e189b668e2b9d811809b4cf8fc6bd1546fe978ce012b1`、
  `7aaff9bc9c9291f7073512a117017a3c3e8a5d8b1f547aca228f10210059ff36`。

<a id="autotrans-multi-epoch--执行与搬移"></a>

### 执行与搬移

严格检查从未修改官方入口分别识别 52/50 条 DSS 语句和 8 个 Solve epoch。两个 bundle 在
仓库原位置和独立 `/tmp` 父目录均自执行成功：

| 入口 | DataFrame 行数 / 列数 | epoch_index | 原位置与搬移输出 SHA-256 |
|---|---:|---|---|
| Auto1bus | 120 / 11 | 0–7 | `125c8b79eb5ed6b8d9cb49d0f4257c9e06e300122ff7df8ba62c0f8604e49099` |
| Auto3bus | 96 / 11 | 0–7 | `31b11dcc9380056cd61ad70ce400d08a66c3eb20d0b46e646f5586a76e0c9fd6` |

两组原位置/搬移 CSV 均逐字节相同。artifact 文件未包含 `/tmp`、工作树或上游绝对路径；bundle
中的 DSS 文件与固定上游字节相同，manifest 声明哈希全部复算一致。

<a id="autotrans-multi-epoch--opendss-原生数值门禁"></a>

### OpenDSS 原生数值门禁

原生参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 从两份固定 fixture 生成，CSV SHA-256：

- Auto1bus：`7b45f81d230229da03b9d747eb54edfc7c501f8e54fd1b0e3e1e06b600b45b04`；
- Auto3bus：`a9576f25414b729ee52bd452be27003a7a385c9713a2d0ec94edf7c3d9e70fdc`。

`psa/tests/autotrans_multi_epoch_execution.rs` 显式设置 `line_model="exact"`，并锁定：

- 8/8 epoch，每个 epoch 一个 Snapshot 结果；
- epoch 1/3/5 的 Fault.test 电流；
- epoch 0/2/4/6/7 的全部公共母线复电压、三台单相三绕组变压器的绕组复电压/复电流及各变压器复损耗。

Auto1bus 共比较 183 个量，其中 75 个母线复电压的最大/RMS 归一化误差为
`5.5131230e-5` / `1.1310687e-5`，最大绝对误差 `5.124474639 V`；全部量最大归一化误差
`0.002178116360`。Auto3bus 共比较 168 个量，其中 60 个母线复电压的最大/RMS 归一化误差为
`5.5876318e-5` / `1.2805735e-5`，最大绝对误差 `5.193730833 V`；全部量最大归一化误差
`0.002179617589`。两者均低于 `0.005` 门槛。近零绕组电流使用 10 A 归一化下限，即 0.05 A
绝对门槛；加载绕组仍使用 0.5% 门槛。

<a id="autotrans-multi-epoch--发布范围"></a>

### 发布范围

本批确实新增两个 bundle 路径，而不是把既有 bundle 的 schema 升级计作新增。catalog 仅把这两个
入口从 `unsupported` 改为 `converted`，最终计数为 184 / 86 / 578。该合同不声称已支持带
Fuse/Recloser/Relay 的全导体故障支路量测、并发多故障或 `AutoAuto.dss` 的接法缩写边界。

<a id="autotrans-multi-epoch--2026-11-12-autoauto-后续发布"></a>

### 2026-11-12 AutoAuto 后续发布

`Examples/AutoTrans/AutoAuto.dss` 随后以未修改的官方 CRLF 字节发布为
[`AutoAuto.rssbundle`](../../Examples/AutoTrans/AutoAuto.rssbundle)。源 SHA-256 为
`d0a21b0dccd34b29a295926ef15c9578c17e01cef792f693bb13e771f5874050`；本次仅把原生
`s/w/d` 接法缩写映射到既有 `series/wye/delta`，错误绕组顺序和不支持拓扑继续失败关闭。

release `tensoreval` 使用 `--no-default-features --features tensoreval-cli,with_dsa_mumps`
构建，SHA-256 为 `020abb0dfe94ef06f1e58ff087ddcd49290231748172419458c835d93569a04e`。
严格检查识别 46 条语句和 8 个 epoch；Newton bundle manifest SHA-256 为
`9a625e4e99b056745ccefb858fe9e131f2a369fbb9cfe5a2ec52540ef251933a`。
原地执行与采集根临时不可见时的搬移执行都产生 96×11 电压表，epoch 0–7 各 12 行，输出
SHA-256 均为 `b620ea10d157d973f40f9ecc0925b2b9b2b6358f129958d950f13fc3aaae5761`；
artifact 不含 `/tmp`、工作树或采集根绝对路径。

OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 参考锁定 96 条电压、72 条三绕组端口功率和
3 条故障电流。PSA 显式设置 `line_model="exact"`；epoch 0/2/4/6/7 的 60 个复电压最大/RMS
归一化误差为 `5.028390533e-9` / `2.840536255e-9`，最大绝对误差 `0.000963288460 V`；
45 个绕组相复功率最大误差 `0.131 VA`；epoch 1/3/5 故障电流最大归一化误差
`1.026e-9`。参考 CSV SHA-256 分别为
`5705b2f91d29ebd6519585e1093c026e5c979766ccf88e90d56edc4a5071cb5e`、
`b59ec3b7fe47139dfb328f73e28c0305bf1081b5c99469abb4554cbc5332c716`、
`588336120ccdc48324ee62bfd4589bce0a0bdaf391a25ea4da94297ac74f0771`。

发布后 catalog 为 187 `converted`、83 `unsupported`、578 `not_standalone_entry`。历史扫描
JSON 保留当时的失败结果作为诊断来源，不回写成事后成功记录；当前状态以 conversion report、
数值表、bundle manifest 和本节发布证据为准。

<a id="multi-study-sequence-batch"></a>

## 多研究序列批量发布证据

原记录：`multi_study_sequence_batch_publication_evidence.md`。

本批固定上游为 `electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，发布构建命令显式使用
`--no-default-features --features tensoreval-cli,with_dsa_mumps`。release `tensoreval` SHA-256 为
`042a91a0e62dadbf27097c9de246e0c5f01d0205844ffcaaadaf9721fe64acdb`。

<a id="multi-study-sequence-batch--新增-bundle"></a>

### 新增 bundle

| 官方入口 | bundle | schema / study | 原路径与搬移路径 |
|---|---|---|---|
| `IEEETestCases/NEVTestCase/Run_NEV.dss` | `IEEETestCases/NEVTestCase/Run_NEV.rssbundle` | v3 / `study_sequence` | 九张 Parquet 结果逐文件字节一致 |
| `Examples/InverterModels/PVSystem/InvControl/watt-pf_watt-var/dss/SnapShot_wattpf.dss` | 同路径 `SnapShot_wattpf.rssbundle` | v2 / `static_power_flow` | `voltage.parquet` 字节一致 |

NEV manifest SHA-256 为 `196241f68a1a451b24bf0139d79fd7919aa309028bea485c8bda25d30dfbd04d`。
checker 验证了 12 个清单文件、48 个固定输入及其 SHA-256，阶段严格为
`Snapshot → FaultStudy → Harmonic`，公开结果顺序为：

1. `s0_bus_phase`：192 行；
2. `s1_fault_result`：285 行；
3. `s2_bus_voltage`：384 行；
4. `s2_branch_flow`：2098 行；
5. `s2_conductor_flow`：362 行；
6. `s2_bus_sequence`：300 行；
7. `s2_branch_sequence`：564 行；
8. `s2_monitor`：0 行稳定 schema；
9. `s2_monitor_save`：0 行稳定 schema。

NEV Snapshot 的 OpenDSSDirect/PSA 键集合均为完整 192 个 `(bus, phase)`，无缺失、重复或额外键；
最大归一化复电压误差 `2.21931e-5`，最大角度误差 `0.000707223°`，分别低于锁定的
`1e-3` 和 `0.01°` 门限。FaultStudy 与 Harmonic 阶段由同一 schema-v3 调用连续执行，独立输出和搬移输出
哈希完全相同；`psa/ci/check_nev_study_sequence.py` 对缺失 FaultStudy、阶段错序、非收敛、频率错误、
键集合错误、三类数值越界和 manifest/source 文件哈希错误均 fail-closed。

WATTPF manifest SHA-256 为 `a450266c29de0f948beda3540d36c5639b213892a5165ece6362d5ef56a733e7`，
输出 `voltage.parquet` SHA-256 为 `7ff55e67644a1f6c478a3ff034b882073f56ae77a32940e68a706b86bc8a04f4`。
官方模型省略 `kVA`、`DERList` 和 `DeltaQ_Factor`，并以重复 X 值表达 PF 符号阶跃；PSA 保留 OpenDSS 的
500 kVA、唯一 PVSystem 和 `DeltaQ_Factor=-1` 默认值，并在能力圆投影前用可用有功计算 WATTPF 无功目标。
OpenDSSDirect 与 PSA 三相键集合完全一致，最大复电压绝对误差 `0.00230571 V`、归一化误差
`2.95244e-7`、幅值误差 `0.00195421 V`、角度误差 `8.97758e-6°`。

<a id="multi-study-sequence-batch--六个既有-bundle-的-schema-v3-提升"></a>

### 六个既有 bundle 的 schema-v3 提升

六个原 schema-v2 bundle 已在原路径提升为 v3 / `study_sequence`，每个清单都包含 48 个固定
DataFrame 输入。Snapshot 初始化阶段仍在阶段清单中，但不泄漏新的公开结果；公开结果列表、顺序、
schema 和行数保持不变：

| bundle | 公开结果与行数 | 搬移比较 |
|---|---|---|
| `IEEETestCases/4Bus-YYD/YYD-Master.rssbundle` | `voltage` 36；`Snapshot → Direct` | Parquet 字节一致 |
| `IEEETestCases/ShortCircuitCases/IEEE123Master-SC.rssbundle` | `fault` 414；`Snapshot → FaultStudy` | Parquet 字节一致 |
| `IEEETestCases/ShortCircuitCases/ieee37_SC_Currents.rssbundle` | `fault` 175；`Snapshot → FaultStudy` | Parquet 字节一致 |
| `Examples/FreqScan/Run_Scan.rssbundle` | 7 张表；`bus_voltage` 52,264、`branch_flow` 103,400、`conductor_flow` 0、`bus_sequence` 40,044、`branch_sequence` 77,832、`monitor` 564、`monitor_save` 0 | 全部 Parquet 字节一致 |
| `Examples/HarmonicsTMode/IEEE_519.rssbundle` | 6 张表；`bus_voltage`/`bus_sequence` 各 1,080、`branch_flow`/`branch_sequence` 各 1,890、`conductor_flow` 0、`monitor` 135；`Snapshot → Harmonic` | 稳定键/schema/非浮点值一致；独立求解浮点差异小于 `1e-12` |
| `Examples/HarmonicsVariableLoad/IEEE_519.rssbundle` | 6 张表；`bus_voltage`/`bus_sequence` 各 720、`branch_flow`/`branch_sequence` 各 1,260、`conductor_flow` 0、`monitor` 90；`Snapshot → Harmonic` | 稳定键/schema/非浮点值一致；独立求解浮点差异小于 `1e-12` |

升级前后的 manifest SHA-256 如下：

| bundle | schema-v2 | schema-v3 |
|---|---|---|
| YYD | `897249e49583963ea7aba0f45f255484c0c5b141a6f9330c47994d10cc920f01` | `b55eadf28b1dad7f385d7930a9137c9872f3291a33b2dfd00b7e97a8a2632939` |
| IEEE123 SC | `356a7e5a144223c56bf05171a914ea3d55ceff728d545907ef95a97059f18c12` | `9f92ddad1c423252a47e39060fc1900fdb80a50c58ac1037659e3eaf0726bc13` |
| IEEE37 SC | `ee0665f9f834fb66982352fcfdc5701c79c599b5f9cf059568286d9aef2bedc0` | `b40441bc7ae1f4c6ee9fe7fc74138c5782953ee77af146e235e5e7736f4aaca6` |
| FreqScan | `f7dbb661c9506e426a26c5e1af42eb5ef1cf709f799af0dd102bd53c82d45e93` | `69a94b3456aa7dfbe3d0e8fd882e7fd6141b4d5001bd7d56a8060c3a8de230c0` |
| HarmonicsTMode | `e85ae1b2606e6333f316b2adcdaae05bd9e8576cc6e925f705a226fab75f0b4d` | `737283c5be6eed3fa8d7476ad41169ff7e3c388d9bcff3b01ddf52d488c65a21` |
| HarmonicsVariableLoad | `fa290ce1700ecc793aeaca8aa888c7c697d0363cc82d21c56c80b0a4e79b1c1e` | `524dff8bfcdeeef53b12e16cde9167603279fae3a8a059ddbf091d1517520ea6` |

六案例兼容矩阵分别执行旧/新 linked、新 managed 和搬迁副本，
并逐表校验上述公开合同。release 搬迁复跑中前四例输出逐文件字节一致；两个 HarmonicT 例仅
`bus_voltage`/`bus_sequence` Parquet 因独立浮点求解不同，其余文件字节一致。

兼容门禁还锁定了 ordinary grounded-Wye、未物化 synthetic return 和显式 neutral 三种 RegControl
量测语义，避免 full-conductor neutral 扩展使既有 IEEE123 基波控制失效。

六个升级 bundle 均扫描确认不包含 `/tmp`、仓库或 worktree 绝对路径。本次只提升既有 artifact，
目录计数保持 `182 converted / 88 unsupported / 578 not_standalone_entry` 不变。

<a id="multi-study-sequence-batch--候选替换说明"></a>

### 候选替换说明

原计划的 `EPRITestCircuits/epri_dpv/K1/Master_NoPV.dss` 已完成 `Kron`、neutral、SetKVBase 和变压器
BatchEdit 等浅层缺口，但完整导体网络只能使用 Newton，且 epoch 0 的 QSTS Newton 数值不收敛，因此没有
伪装成已发布案例。全量重扫当时 89 个 unsupported 入口后只有 NEV 通过；随后对 42 个 model-only 入口
显式施加 Snapshot，选择了可由小范围 native-default 修正闭合且具原生数值对标价值的 WATTPF 案例作为
第二个新增 bundle。
