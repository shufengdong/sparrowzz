# PV 控制与限流发布证据

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

## 本页记录

- [CurrentkvarLimite 固定 kvar 两入口 Snapshot 发布证据](#currentkvarlimite-fixed-kvar-snapshot)
- [PV current kvar limit 正 kvar 案例发布证据](#pv-current-kvar-limit)
- [PV current kvar limit 负 kvar 案例发布证据](#pv-negative-kvar-limit)
- [PV CurrentkvarLimite Volt-Var Snapshot 发布证据](#pv-current-kvar-voltvar)
- [单 PV Watt-Var 显式 Snapshot 发布证据](#wattvar-singleton)
- [ExpControl原始完整五段发布证据](#expcontrol)

<a id="currentkvarlimite-fixed-kvar-snapshot"></a>

## CurrentkvarLimite 固定 kvar 两入口 Snapshot 发布证据

原记录：`currentkvarlimite_fixed_kvar_snapshot_publication_evidence.md`。

<a id="currentkvarlimite-fixed-kvar-snapshot--身份与范围"></a>

### 身份与范围

- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 正常文件名入口：
  `Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_kvar.dss`，
  SHA-256 `9d6ad8c4671f4662459a0d6f5945ae884448b05fe3d14079acce58bb78318099`
- `NEG` 文件名入口：
  `Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_kvarNEG.dss`，
  SHA-256 `7ee44094d1a4fcbe4f01d0c076f9b69e2a07059572cbfd98e17826f95bded7ff`
- 发布边界：显式 Snapshot、Radial、`line_model=exact`。

`NEG` 只存在于文件名和 `casename`；该官方文件的电气内容仍写入 `kvar=500`，与正常文件名入口
完全相同。因此本发布不把它解释成负 kvar 案例，也不复用
`NewFeatures/varCapability/PV_currentkvarLimit_kvarNEG.dss` 的负 kvar 参考。

<a id="currentkvarlimite-fixed-kvar-snapshot--独立原生数值证据"></a>

### 独立原生数值证据

使用 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 分别从两个未修改官方文件生成参考。两次求解均
收敛，2 次迭代、1 次控制迭代；各有 1 个母线、3 个节点和 2 个电气元件。两个入口的全部七个
输出 CSV 逐字节相同：3 个复电压、10 个端口电流、10 个端口功率、2 个元件损耗、2 个对象、
0 个控制状态和 11 个汇总值。

原生三相 PV 输出均为每相约 `333333.333333 W + j66666.666667 var` 向网络注入，三相合计为
`1 MW + j200 kvar`，与源中的正向 `kvar=500` 受 `kvarMax=200` 限幅一致。

- 正常文件名 reference checksum manifest：
  `99456a6a846e83faff820ae791a069d2a20c15f97a6f0c6a865867d1c7a447e0`
- `NEG` 文件名 reference checksum manifest：
  `5e941a0cc0668950f42649f6d02eb02e6e63215bea064e20356eaf7c79c49f2d`
- Consumers：
  `pv_currentkvarlimite_fixed_kvar_snapshot_matches_exact_source_reference` 与
  `pv_currentkvarlimite_neg_filename_matches_its_positive_source_reference`
- 门限：全部 3 个节点复电压最大归一化误差 `1e-9`；全部 3 个 PV 相 P/Q 最大绝对误差
  `1e-6 W/var`。两个 consumer 均显式断言 `line_model=exact` 并通过。

<a id="currentkvarlimite-fixed-kvar-snapshot--release-与-portable-bundle-门禁"></a>

### release 与 portable bundle 门禁

本阶段使用既有 release `tensoreval`，SHA-256：
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。

两个官方入口均严格验证为 12 条 DSS 语句、Snapshot、1 个 solve epoch 和
`circuit_bootstrap=true`。两个 schema-v2 manifest 均指定 `radial`、`ds_radial_pf` 和
`line_model=exact`，且各自三个文件的 SHA-256 自洽：

- 正常文件名 manifest：
  `6cbf15d0bb6e3ad1f9001a4406b68b4d88b514151d58bc1bbcf6c0f144294146`
- `NEG` 文件名 manifest：
  `8a28fecbb18be23fa27736b7e438120ce9b4fc707496fac8be8f2db8d4bef5b2`

两个 bundle 分别复制到独立临时父目录后自执行成功，`voltage.csv` 均为表头加 3 行结果。
closure 对固定上游、工作树和 `/tmp` 绝对路径的扫描无匹配。

发布位置：

- `Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_kvar.rssbundle/`
- `Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_kvarNEG.rssbundle/`

catalog 状态在五案例批次全部通过后统一更新。

<a id="pv-current-kvar-limit"></a>

## PV current kvar limit 正 kvar 案例发布证据

原记录：`pv_current_kvar_limit_publication_evidence.md`。

<a id="pv-current-kvar-limit--身份与范围"></a>

### 身份与范围

- 官方入口：`Examples/InverterModels/PVSystem/NewFeatures/varCapability/PV_currentkvarLimit_kvar.dss`
- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 官方源文件 SHA-256：`9134bf1c0f17a06a9cd94781f625536d86ee76f29bc240904a1ff5078e4bd009`
- 发布边界：显式 Snapshot、`line_model=exact`、Radial；不覆盖负 kvar sibling 或其他生命周期。

<a id="pv-current-kvar-limit--原生数值证据"></a>

### 原生数值证据

- OpenDSSDirect.py：`0.9.4`
- DSS C-API：`0.14.5`
- 原生求解：收敛，2 次迭代。
- 比较范围：全部 3 个母线相复电压，以及全部 3 个非中性 PV 相的有功、无功输出。
- 门限：最大归一化复电压误差 `1e-9`；有功/无功最大绝对误差 `1e-6 W/var`。
- 消费测试：`dss_import::pv_kvar_limit_snapshot_matches_locked_native_reference`，通过。

<a id="pv-current-kvar-limit--release-与-portable-bundle-门禁"></a>

### release 与 portable bundle 门禁

release 构建命令：

```text
cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

`target/release/tensoreval` SHA-256：
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。

官方入口检查结果为 12 条 DSS 语句、Snapshot、1 个 solve epoch。生成的 schema v2 bundle 被移动到
第二个临时父目录后，从 bundle 根目录执行成功；`voltage.csv` 包含表头和 3 行母线相结果。对完整
bundle 搜索固定上游临时目录绝对路径无匹配，说明执行不依赖原始源树位置。

发布位置：
`Examples/InverterModels/PVSystem/NewFeatures/varCapability/PV_currentkvarLimit_kvar.rssbundle/`。

<a id="pv-current-kvar-limit--未发布边界"></a>

### 未发布边界

`PV_currentkvarLimit_kvarNEG.dss` 未包含在本次数值参考与 portable bundle 门禁中，目录状态保持
`not_standalone_entry`。后续必须独立锁定负 kvar 原生参考并重复相同门禁，才能发布。

<a id="pv-negative-kvar-limit"></a>

## PV current kvar limit 负 kvar 案例发布证据

原记录：`pv_negative_kvar_limit_publication_evidence.md`。

<a id="pv-negative-kvar-limit--身份与范围"></a>

### 身份与范围

- 官方入口：`Examples/InverterModels/PVSystem/NewFeatures/varCapability/PV_currentkvarLimit_kvarNEG.dss`
- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 官方源文件 SHA-256：`8f3e3389ded5a057984f3efbdfce1962508bda51fea52b6c5bdc7ea457d35a79`
- 发布边界：显式 Snapshot、`line_model=exact`、Radial；不外推到外部 Python sweep 或其他生命周期。

<a id="pv-negative-kvar-limit--独立原生数值证据"></a>

### 独立原生数值证据

- Case id：`pv_var_capability.current_kvar_limit_negative`
- OpenDSSDirect.py：`0.9.4`
- DSS C-API：`0.14.5`
- 原生求解：收敛，2 次迭代。
- 负向能力：写入 `kvar=-500`，按 `kvarmaxabs=300` 限制为每相约 `-100 kvar`、三相合计
  `-300 kvar`；正向 sibling 的三相合计为 `+200 kvar`，两个分支独立取证。
- 比较范围：全部 3 个母线相复电压，以及全部 3 个非中性 PV 相的有功、无功输出。
- 实际最大归一化复电压误差：`3.3801475356637357e-10`，门限 `1e-9`。
- 实际最大有功绝对误差：`5.820766091346741e-11 W`，门限 `1e-6 W`。
- 实际最大无功绝对误差：`1.4551915228366852e-11 var`，门限 `1e-6 var`。
- Consumer：`dss_import::pv_negative_kvar_limit_snapshot_matches_locked_native_reference`。

<a id="pv-negative-kvar-limit--release-与-portable-bundle-门禁"></a>

### release 与 portable bundle 门禁

本任务没有生产代码变更，因此复用已按以下命令构建的现有 release：

```text
cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

`target/release/tensoreval` SHA-256：
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。

官方入口检查结果为 12 条 DSS 语句、Snapshot、1 个 solve epoch。schema v2 bundle 被复制到第二个
临时父目录后执行成功；`voltage.csv` 包含表头和 3 行母线相结果。对完整 bundle closure 搜索固定上游
路径、`/tmp` 和工作区绝对路径均无匹配。

发布位置：
`Examples/InverterModels/PVSystem/NewFeatures/varCapability/PV_currentkvarLimit_kvarNEG.rssbundle/`。

<a id="pv-negative-kvar-limit--目录计数"></a>

### 目录计数

该入口原状态为 `not_standalone_entry`，因此发布后 CSV 状态为 153 `converted`、108 `unsupported`、
587 `not_standalone_entry`。独立入口分母从 260 增至 261，尚未发布的独立入口仍为 108。

<a id="pv-current-kvar-voltvar"></a>

## PV CurrentkvarLimite Volt-Var Snapshot 发布证据

原记录：`pv_current_kvar_voltvar_publication_evidence.md`。

<a id="pv-current-kvar-voltvar--身份与范围"></a>

### 身份与范围

- 官方入口：`Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_VV.dss`
- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 官方 CRLF 源文件 SHA-256：`ae05f52408aff3795dba85ffe655e16b4711f13aa9daff30b0d524cd3a5af353`
- 发布边界：显式 Snapshot、`line_model=exact`、Radial；不把模型定义文件自动归类为入口，
  不外推到 Daily、多 DER 或其他 InvControl 生命周期。

<a id="pv-current-kvar-voltvar--独立原生数值证据"></a>

### 独立原生数值证据

- Case id：`pv_var_capability.current_kvar_limit_voltvar`
- OpenDSSDirect.py：`0.9.4`
- DSS C-API：`0.14.5`
- 原生 reference metadata SHA-256：`3ab77a07ee3209373c9d554c62e689039c3b86c9c6626bb976f0b265101020a8`
- 原生求解收敛：56 次迭代、28 次控制迭代；对象清单包含一个启用的
  `InvControl.VoltVar`。
- 比较范围：全部 3 个母线相复电压，以及全部 3 个非中性 PV 相的有功、无功输出。
- 实际最大归一化复电压误差：`3.3801558328329703e-10`，门限 `1e-9`。
- 实际最大 P/Q 额定容量归一化误差：`3.6963573337257865e-6`，门限 `1e-5`，
  分母为 PV 的 `1,200,000 VA` 额定容量。原生每相 Q 约 `-0.806 var`，PSA 每相约
  `+3.630 var`；两者的停止尾差均处于源文件显式 `VarChangeTolerance=1e-5` 的量级。
  发布门限使用总额定容量基准，数值上与该容差对齐，但不等同于控制器的每相停止判据。
- Consumer：`dss_import::pv_current_kvar_voltvar_snapshot_matches_locked_native_reference`；
  同一 helper 中两个固定 kvar sibling 仍使用 `1e-6 W/var` 绝对门限。

<a id="pv-current-kvar-voltvar--release-与-portable-bundle-门禁"></a>

### release 与 portable bundle 门禁

本任务没有生产代码变更，因此复用按以下口径构建的现有 release：

```text
cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

`target/release/tensoreval` SHA-256：
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。

未修改官方入口的严格检查确认 15 条 DSS 语句、Snapshot、1 个 solve epoch 和
`circuit_bootstrap=true`。schema v2 bundle 被复制到第二个临时父目录后执行成功；
`voltage.csv` 恰含表头和 3 行母线相结果。对完整 bundle closure 搜索固定上游路径、
`/tmp` 和工作区绝对路径均无匹配。

发布位置：
`Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_VV.rssbundle/`。

<a id="pv-current-kvar-voltvar--模型定义入口扫描与-kundur-结论"></a>

### 模型定义入口扫描与 Kundur 结论

`model_only_snapshot_candidate_scan_2026-11-07.json` 固定了 42 个原 catalog
`not_standalone_entry`、且文件自身创建 Circuit 的入口；报告设置 `publishes_cases=false`，
路径使用 `<SOURCE_ROOT>` 与 `<SCAN_OUTPUT>` 占位符。使用同一 release 和显式
`--study snapshot` 后，7 个入口完成转换和严格检查。本轮只发布经过独立原生数值门禁的 VV
入口；其余 6 个保持原状态。规范化报告 SHA-256：
`e9d41f07a04945e3d63818685ccd3fd36b1e2477e65d53e44e731a44cf04b4f2`。

Kundur DynamicExp 的进一步探测证明 Monitor 导出只是首层阻断。移除输出命令后会暴露
`DynamicEq`/`DynOut` 外部 Generator 模型、Monitor `Term`/mode 语义；即使临时改用内置 H/D
模型，5 秒末原生与 PSA 转速分别约为 `0.6255 rad/s` 与 `3.8242 rad/s`。因此它不是下一项
小修改候选，未发布也未修改生产代码。

<a id="pv-current-kvar-voltvar--目录计数"></a>

### 目录计数

只将本入口的 catalog 行由 `not_standalone_entry` 改为 `converted`。发布后 CSV 状态为
154 `converted`、108 `unsupported`、586 `not_standalone_entry`。独立入口分母由 261 增至
262，尚未发布的独立入口仍为 108。

<a id="wattvar-singleton"></a>

## 单 PV Watt-Var 显式 Snapshot 发布证据

原记录：`wattvar_singleton_publication_evidence.md`。

固定上游提交 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，入口为
`Examples/InverterModels/PVSystem/InvControl/watt-pf_watt-var/dss/SnapShot_wattvar.dss`。
官方模型原始字节不变，SHA256为
`2489f2324dd0a7e27394721ce5d72d1b58026eaf26435e833e71aa3531afaa2c`。
文件没有 Solve，调用方显式选择 `--study snapshot --solver newton-raphson`；线路模型为 `exact`。
生成的 bundle、二进制、资产与搬移输出摘要见
[`wattvar_singleton_publication_evidence.json`](../../evidence/publications/wattvar_singleton_publication_evidence.json)。

<a id="wattvar-singleton--原生数值门禁"></a>

### 原生数值门禁

原生生成器为 `psa/tests/bmopf/opendss_inputs/wattvar_snapshot/generate_reference.py`，
固定 OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5，每个工作点使用隔离副本和独立 NewContext。
原始点只 Compile 后显式 Solve，不覆盖原生算法、容差或 PV 容量；十二个变体明确修改
VARMAX／irradiance，不能算成十二个额外官方案例。

持久消费者 `psa/tests/wattvar_singleton_reference.rs` 同时检查静态和执行计划入口。
十三个工作点各三个唯一原生相节点，全量比较复电压、PV 复功率、源复功率与总损耗。
归一化分母为 `max(abs(reference),1)`，预先固定门限 `1e-3`。

| 数量 | 十三个工作点、两条入口的最大归一化误差 |
|---|---:|
| 复电压 | `8.387039455522578e-8` |
| PV 复功率 | `1.7435610208306759e-6` |
| 源复功率 | `2.3041884213593107e-6` |
| 总损耗 | `0` |

原始点的复电压／PV／源功率误差分别为 `2.9168811676063043e-9`、
`7.640156333402628e-8`、`7.008446067082e-7`。本例无线路，损耗为零；不能将零损耗
误差解释成新增线路模型覆盖。额定容量500 kVA与Pmpp 1000 kW独立核查，原始点最终
PV 有功接近零、无功约50 kvar。原生迭代次数只记录，不要求不同算法迭代次数相等。

<a id="wattvar-singleton--修复和边界"></a>

### 修复和边界

此前导入仅接纳显式多 PV 的 VARAVAL。此次只扩展唯一启用 InvControl、唯一三相 PV、
无 Storage 的 VARMAX Snapshot；DERList 可显式给出或按唯一成员解析。
重复、未解析引用、歧义、单相、重叠、未知属性、未覆盖 DeltaQ_factor 与新 QSTS 仍拒绝。

初版仅保存被削减的有功，六个稀疏工作点通过后，追加0.33附近工作点发现误差约11%。
修复为曲线当前分段与容量圆求交，再查询完整曲线；精确断点0.375取右侧分段。
两个失败点均先复现后修复，未放宽门限。原生对应逻辑参见固定版本
[`InvControl.pas` 的 Calc_PQ_WV](https://github.com/dss-extensions/dss_capi/blob/0.14.5/src/Controls/InvControl.pas#L3063)。

五个单成员 VARAVAL 原生工作点单独保存在 `boundary_probes.json`，仅作为诊断输入，
不计为支持或消费的数值输出。既有多成员 VARAVAL、重叠、不平衡与 QSTS 保持既有合同。
两张参考 CSV（39行电压、117行汇总）登记到 manifest；整个参考清单为478 cases／812 outputs。

<a id="wattvar-singleton--发布与回归"></a>

### 发布与回归

严格CLI检查、bundle原子发布自执行、原位和独立目录改名搬移执行均成功。
两次 `voltage.parquet` 均为3行，SHA256同为
`606d5606123f23aa33178cb1887ff891769dfe96cd26ec8a5a2f8ea6975df308`。
额外CSV运行将CLI输出直接与原始点三个原生节点比较，最大复电压误差为
`2.9168811676063043e-9`。

本轮615项DSS导入、43项参考清单、2项新增回归及4项既有Watt-Var数值回归全部通过。
全目录运行时投影审计为 `enabled=206, disabled=0`；机器目录96项测试通过且完整性诊断为零。
这不替代zjudss服务重启后新snapshot的ProcessEngine或真实LLM验收。

仅将本入口从 `not_standalone_entry` 提升为 `converted`，848行目录变为
206个发布入口、65个未支持独立入口和577个模型／依赖片段，独立入口分母271。
五个VARAVAL边界探针和十二个辐照度变体均不增加发布案例数量。

<a id="wattvar-singleton--其他候选"></a>

### 其他候选

[`candidate_followup_2026-12-09.json`](../../evidence/scans/candidate_followup_2026-12-09.json)记录本轮32个
自身声明 Circuit 的模型入口扫描，以及 DOC 仅用于诊断的临时副本结果。
扫描时均有实际阻断；不把无父会话上下文的文件视作独立网络。DOC 临时越过
BatchEdit／DebugTrace 首层后，仍有网状计量区域归属、输出身份或未解析线路问题。
ExamplesMaster 的一次临时成功发生在保护与计量声明之前的求解，不增加为发布案例。

<a id="expcontrol"></a>

## ExpControl原始完整五段发布证据

原记录：`expcontrol_publication_evidence.md`。

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Examples/ExpControl/Master.dss` 原样接入。
Master、两个DSS依赖及四份CSV曲线共7份资产保持原始字节；不缩短86400步，不删除控制器，不改零动态参数。
二进制、源、manifest、输入和搬移输出摘要见[机器证据](../../evidence/publications/expcontrol_publication_evidence.json)。

<a id="expcontrol--控制语义与边界"></a>

### 控制语义与边界

复用已有 `dss_execution`／40表 `ds_execution_plan`，冻结 `solver=newton, algorithm=newton, line_model=exact, result=bus_phase`。
Clear结束当前电气声明作用域并重新初始化状态，普通Solve继续使用既有声明与状态。
新增单相动态只接纳单PV相对中性点、Daily／Static与固定续算步长；PreferQ、电流限幅、零Qmax和其他调度组合明确拒绝。
原生Static保留TResponse声明但不执行低通；每步首次动作、上次动作目标、未投影Q指令和停机历史分别保存。
先用设备已限幅P计算控制器Q余量，并应用原生对称kvarMax；首步使用原始Vreg，之后更新时再钳位。
既有零动态、多成员和线间控制不因公共INACTIVE列进入新路径。

<a id="expcontrol--原生数值证据"></a>

### 原生数值证据

固定OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5，完整原始Compile与顶层命令逐段重放的15份监测CSV逐字节一致。
持久消费者 `psa/tests/expcontrol_official_reference.rs` 完整运行五段各86400步，共432000时点，逐点核对V、I和PV复功率，
另比较25个最终节点及五段源功率／损耗。归一化分母 `max(abs(reference),1)`，门限预先固定 `1e-3`；
复功率按P/Q配成复数，不把零无功分量单独做相对误差。

最大V／I／复功率归一化误差为 `1.1189255e-05`／`9.7891349e-05`／`0.0001291163`。
五份12步合成轨迹覆盖突变／停机、低出力切入、设备先限幅、超界初始Vreg和小无功限额；另有21780步过零前缀。
后三份合成输入显式使用潮流容差1e-10消除原生停机线流残差，官方原始源仍使用原始算法和容差。
合成边界不另计官方案例。全部14份独立重生成资产逐字节一致。

正式轨迹为6912000字节little-endian float32，在参考manifest按带SHA数值输入资产登记，CSV输出另计。
本轮增加6个参考case，当前485 cases／823 CSV输出；完整轨迹的格式、长度和每行均由消费者验证。

<a id="expcontrol--发布搬移与审计"></a>

### 发布、搬移与审计

严格检查耗时 `148.93s`，发布前自执行 `139.98s`。
默认bus_phase按既有合同只保留最后epoch的最终时点，完整研究仍运行全部五段。
原位与独立目录改名执行均完成；两次 `5` 行 `voltage.parquet` 的SHA256相同：
`a8a3811e00d971f753d35be6065b6a9ce7d82c7e5ab9cd5604c7eee35ee4cb6b`。
数值检查直接读取实际执行生成的原位Parquet，按最后epoch的86400秒取5个最终节点，不重复运行另一研究；
最大归一化复电压误差 `3.3801466e-10`。

最终回归：官方及边界13项、导入615项、参考manifest43项、Clear1项、既有ExpControl22项、
Civanlar1项、Watt-Var2项、CLI151项、目录Python98项全部通过；全目录真实投影208启用、0禁用。
一次独立审查无Critical，6项Important及有限性小项已修复并完成回归。
目录为208个已发布、64个未支持独立入口及576个片段，独立入口分母272，未把合成参考或依赖算为新增入口。

DOC仍需单独闭合计量／保护，Transmission暂缓，年度片段不算独立入口。
zjudss文档同步不代表服务已重启，也不代表新snapshot的真实ProcessEngine或LLM旅程已验收。
