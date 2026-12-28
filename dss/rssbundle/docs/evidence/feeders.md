# 馈线与微网发布证据

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

## 本页记录

- [CIM IEEE13 两阶段发布证据](#cim-ieee13)
- [北美低压网 Master／SecPar 发布证据](#lv-north-american)
- [Civanlar 显式调用方 Snapshot 发布证据](#civanlar-snapshot)
- [Civinlar 调压与十步电容 Snapshot 发布证据](#civinlar-regulator)
- [EPRI M1 无 PV Snapshot 发布证据](#epri-m1-no-pv)
- [EPRI K1 无 PV 发布证据](#epri-k1-no-pv)
- [IEEE30 Master Snapshot 发布证据](#ieee30-master-snapshot)
- [IEEE8500 Master-unbal Snapshot 发布证据](#ieee8500-master-unbalanced-snapshot)
- [ISource 微电网 Snapshot + Daily 发布证据](#isource-microgrid)

<a id="cim-ieee13"></a>

## CIM IEEE13 两阶段发布证据

原记录：`cim_ieee13_publication_evidence.md`。

2026-12-09 将固定上游提交 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的
`Examples/CIM/IEEE13_CDPSM.dss` 原样发布。使用显式 Newton 和 `line_model=exact`；
未删除命令或修改模型，未依据失败结果放宽门限。文件身份和搬移输出摘要见
[`cim_ieee13_publication_evidence.json`](../../evidence/publications/cim_ieee13_publication_evidence.json)。

<a id="cim-ieee13--独立数值门禁"></a>

### 独立数值门禁

原生参考由 `psa/tests/bmopf/opendss_inputs/cim_ieee13/generate_reference.py` 生成，
固定 OpenDSSDirect.py 0.9.4、DSS C-API 0.14.5，在隔离副本中执行完整 111 条命令。
全部三个源资产、生成器、五张参考 CSV 均锁定 SHA256；两个独立生成结果一致。
持久消费者为 `psa/tests/cim_ieee13_reference.rs`，登记到 `reference_manifest.json`。

| 原生命令阶段 | 节点数 | 最大归一化复电压误差 | 源复功率误差 | 复损耗误差 |
|---|---:|---:|---:|---:|
| 0 | 57 | 5.11593844693354e-4 | 1.1412030891106444e-5 | 1.623173500707649e-6 |
| 1 | 57 | 4.8180886116797186e-4 | 1.334535930498842e-5 | 6.875844052298039e-5 |

归一化复数量误差为 `abs(actual-reference)/max(abs(reference),1)`，门限固定 `1e-3`。
每阶段还比较全部 24 个绕组相端口、三台调压器、电容状态和三个储能的 P/Q/SOC/能量。
调压器档位和 SOC 绝对门限 `1e-12`，能量相对门限 `1e-12`，电容投入位精确相等。

<a id="cim-ieee13--端口时序和输出范围"></a>

### 端口、时序和输出范围

原生包含 56 个相节点及非零中性点 `650.4`。公开 `bus_phase` 只含前者；消费者使用
Sub3 第二绕组流入电流之和乘以原声明 `j0.4 Ω` 恢复中性点，再比较完整 57 节点集合。
中性点约 60 V，不能按接地零值处理。这里验证恢复关系，并未给公开表新增中性点行。

参考绕组表保留原生相地 V/I。消费者按现有输出坐标转换：三相多绕组 Wye 电压减去声明
中性点电压，单相 `House.0.2` 的 V/I 按有序端子方向反号；本例三相 Delta 端口仍是
相地电压和线电流。此约定不外推到其他普通两绕组 Delta 的线圈量接口。

两个 Snapshot 原生时钟均为零，按命令阶段对应 PSA 内部步骤，不把内部步号解释为
原生推进了一小时。Snapshot 不推进储能 SOC。原生生成器执行了后续 UUID 和 CIM100 导出；
PSA 电气执行器对这些辅助命令作明确的非电气处理，本证据不声称 XML 导出等价。

<a id="cim-ieee13--可搬移发布"></a>

### 可搬移发布

正式 bundle 的 manifest 所列源文件、脚本和输入资产均逐项校验摘要。
原位置及独立目录改名后的 bundle 各成功执行一次，`voltage.parquet` 均为 56 行、11 列，
SHA256 为 `958991d6f33916d2253e29c463396979d2893e86f41e7cfd7968f68e4475a711`。
该表是对外最终电压投影；完整两阶段及其他电气量由上述 Rust 消费者验收。

本次仅将 CIM 一行从 unsupported 提升到 converted，目录由 202/68 变为 203/67；
其余 578 个非独立入口与历史审计记录保持原有含义。

<a id="lv-north-american"></a>

## 北美低压网 Master／SecPar 发布证据

原记录：`lv_north_american_publication_evidence.md`。

2026-12-09 发布固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的
`IEEETestCases/LVTestCaseNorthAmerican/Master.dss` 和 `SecPar.dss`。两个原始入口与
`buscoords.dat` 均保持原始字节，bundle 冻结 `solver=newton, algorithm=newton, line_model=exact`。
文件、输入、二进制和搬移输出摘要见
[`lv_north_american_publication_evidence.json`](../../evidence/publications/lv_north_american_publication_evidence.json)。

<a id="lv-north-american--独立参考和数值门禁"></a>

### 独立参考和数值门禁

`psa/tests/bmopf/opendss_inputs/lv_north_american/generate_reference.py` 在临时副本中逐例
创建独立 OpenDSS context，Compile 完整入口，不改算法或容差。固定 OpenDSSDirect.py 0.9.4、
DSS C-API 0.14.5；全部复数量有限，参考端口功率还与原生 `Powers()` 独立核对。
两轮生成的八个参考文件逐字节一致。消费者为 `psa/tests/lv_north_american_reference.rs`，
两个 case 及六张 CSV 均已登记到 `reference_manifest.json`。

每例均要求全部 1170 个原生节点身份相等且唯一，并比较 70 台变压器的全部 420 个物理相端口。
归一化复数量误差为 `abs(actual-reference)/max(abs(reference),1)`，V、I、P/Q、源功率及
总损耗统一使用固定 `1e-3` 门限；绕组 tap 绝对门限为 `1e-12`。

| 入口 | 节点复电压最大误差 | 源复功率误差 | 总复损耗误差 | 端口V最大误差 | 端口I最大误差 | 端口P/Q最大误差 |
|---|---:|---:|---:|---:|---:|---:|
| Master | 7.361523078834508e-5 | 1.7888983067230277e-5 | 3.180126568630408e-4 | 2.1331195447077576e-5 | 7.225306304864577e-4 | 7.159322374016137e-4 |
| SecPar | 1.8720052899564989e-6 | 3.5161488260688646e-6 | 5.430732454435672e-6 | 1.832875221833325e-6 | 4.110626237352152e-5 | 3.989667801653394e-5 |

<a id="lv-north-american--物理端口与生命周期范围"></a>

### 物理端口与生命周期范围

本例 `transformer_winding_flow` 专用表为空；消费者从 `branch_flow` 按变压器名称、双端母线
和各端相标签匹配物理端口，并要求键唯一且与原生全集相等。支路第二端的电流和功率反号后
对应原生流入变压器的方向，电压保持相地坐标。物理端口不等同于 Delta 线圈量；
本证据不宣称专用线圈表已补齐，也不包含接地节点0的中性导体电流。

两例均无 RegControl、电容或储能对象，消费者明确要求相应结果为空，并比较所有声明绕组的
固定 tap。原生 Snapshot 时钟为0，按命令阶段对应 PSA 内部步骤，不把内部步号当成原生推进一小时。
本批只验证两个正常运行 Snapshot，不外推 DOCTechNote 故障保护、网状计量、年度轨迹或性能。

<a id="lv-north-american--有界修复与搬移"></a>

### 有界修复与搬移

初始 Open/Close 后继续声明无关对象不再错误地触发 Solve 屏障；真实屏障及同目标布局重写的
拒绝保留。另对无单位、纯序分量且无复制／几何历史的 LineCode 保留上游已解析线路快照，
避免转换开关时丢失快照关联。矩阵式、显式 LineCode 单位、Like/Kron 和复杂几何组合继续
走既有适配器或稳定拒绝，没有用最终 raw 数值替换历史快照。

正式 bundle 及独立目录改名副本各成功执行，最终电压输出均为 1170×11，分别逐字节一致：

- Master：`5f6c3add54b63c3e6ee34b9d3d3b8869c4312d6ceb4e2765fa7bba71f5dcf380`。
- SecPar：`885a1ff97a74f3ba1c8418c3ebbc1d526a867719a7a20bc369c84ada89998cc5`。

这两个入口在 CIM 提升后的 203/67 基础上更新为 205 个 converted、65 个 unsupported；
578 个非独立入口不变。IEEE9500 和四个 DOC 场景的当前阻断仍明确保留。

<a id="civanlar-snapshot"></a>

## Civanlar 显式调用方 Snapshot 发布证据

原记录：`civanlar_snapshot_publication_evidence.md`。

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的
`Examples/civinlar model/civanlar.dss` 原样发布，源SHA256为
`f0b4ea550a200f4a902b4929aad6680fb05fa9b52d78ac67d2617400c2ce88b3`。
坐标资产也保持原始字节。二进制、源、manifest、输入及搬移输出摘要见
[`civanlar_snapshot_publication_evidence.json`](../../evidence/publications/civanlar_snapshot_publication_evidence.json)。

<a id="civanlar-snapshot--调用方研究与原生时序"></a>

### 调用方研究与原生时序

原始文件没有Solve。CLI使用显式 `--study snapshot --solver newton-raphson`，在同一原始
Source解释会话返回后追加独立来源的裸Solve事件，既不写回DSS，也不增加 `Mode` 参数。
严格的普通 `import_dss_execution_plan` 仍要求源内已有Solve，不自动补研究。

普通线路SwtControl保留线路阻抗、并联导纳、端子状态及控制队列，不改成理想开关，不替换成
初始Open/Close。该新导入子集只接纳Snapshot；未知目标、非法端子、非法动作／属性、
构造写入之间交错模式切换及新的QSTS组合继续拒绝。

原生对照为固定OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5，在隔离副本、独立NewContext中：

| 调用方命令 | 联络线终态 | 原生控制迭代 |
|---|---|---:|
| 裸 `Solve` | `5_11`、`10_14`、`7_16` 第一端子断开 | 2 |
| `Solve mode=snapshot` | 全部闭合 | 1 |

真实Normal采用 `SwtControls.NormalState()` 状态API：三条联络线的Normal仍是首次Action对应的
Closed，裸Solve的State为Open。`? SwtControl.normal` 文本缓存会显示Open，不能据此修改Normal规则。
两个调用方式的状态和电气量均有正式原生参考；发布入口选择裸Solve对应的显式调用方研究。
原生Snapshot时钟不推进，PSA内部步骤标记不解释为原生推进一小时。

<a id="civanlar-snapshot--数值及控制门禁"></a>

### 数值及控制门禁

原生资产与生成器位于 `psa/tests/bmopf/opendss_inputs/civanlar`，两份独立生成结果逐字节一致。
持久消费者 `psa/tests/civanlar_reference.rs` 验证两个模式，并额外用正式调用方导入重验裸Solve参考。
每种模式比较全部51个唯一节点、19条线路114个物理相端口、源功率、总损耗及16控制器终态。
Normal、State、目标／端子、Action、Lock、默认120秒Delay精确比较，最终无待执行动作。

| 调用方式 | 最大复电压误差 | 源复功率误差 | 复损耗误差 | 最大线路电流误差 | 最大线路复功率误差 |
|---|---:|---:|---:|---:|---:|
| 裸Solve／正式调用方Snapshot | `6.7442e-7` | `6.9373e-6` | `2.0342e-5` | `1.5702e-5` | `1.7162e-4` |
| 显式模式反例 | `6.0941e-7` | `1.3435e-5` | `2.9222e-5` | `3.0102e-5` | `2.9870e-5` |

归一化分母为 `max(abs(reference),1)`，门限预先固定为 `1e-3`，未按失败结果放宽。
电流／功率采用流入线路为正，PSA第二端结果反号后比较。四张原生表共102行电压、228行端口、
32行控制和2行汇总，登记到manifest；当前参考清单为479 cases／816 outputs。

<a id="civanlar-snapshot--投影和搬移"></a>

### 投影和搬移

新 `project_dss_snapshot_execution_plan`／`dss_snapshot_execution` 只增加明确的调用方模型导入，
复用原有40表 `ds_execution_plan` 门面。profile的输入、输出、冻结参数、失败关闭合同与
`dss_execution` 相同；目录校验只允许这对执行profile具有同一来源研究族。
manifest中的 `source_function` 归属既有DSS执行研究族；原始复放脚本实际显式投影模型后调用
同一DataFrame门面。没有新增潮流算法或研究门面。

冻结参数为 `solver=newton, algorithm=newton, line_model=exact, result=bus_phase`。
严格检查、原子发布自执行、原位及独立目录改名执行均成功；两次51行 `voltage.parquet` 的SHA256均为
`10f170fbbf4fc91fcbc097d606564709217bfb5ea1f60b22151aa1a8ee0f54cf`。
额外CLI电压输出直接与51个原生节点比较，误差 `6.744196716107205e-7`。

CLI完整回归另发现既有显式辐射状路由留下外部Newton算法的问题，受管脚本现同时覆盖所选算法；
原执行门面对冲突参数的拒绝规则保持。112项CLI回归与新投影器集成测试通过。

PSA定向回归668项、目录测试98项均通过；全目录真实投影审计207启用、0禁用，
机器目录为33个DSA函数、20个研究门面、0个完整性诊断。独立只读审查无Critical／Important问题。
逐项数量及本轮日志摘要见对应JSON。

本入口仅从模型片段提升一次，不把显式模式反例或临时DataFrame诊断另算案例。
848行目录当前为207个发布入口、65个未支持独立入口及576个模型／依赖片段，独立入口分母272。
服务端重启、新snapshot真实ProcessEngine投影与LLM旅程仍须由消费端独立验收。

<a id="civinlar-regulator"></a>

## Civinlar 调压与十步电容 Snapshot 发布证据

原记录：`civinlar_regulator_publication_evidence.md`。

<a id="civinlar-regulator--发布范围"></a>

### 发布范围

- 固定上游：`dss-extensions/electricdss-tst` 提交
  `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`。
- 官方入口：`Examples/civinlar model/regulator.dss`，SHA-256
  `92e479ae6f4f4843a14431bed262117b54c88de80eae67272f1c7fa9ec894dea`。
- 数据资产 `ldc_2007.dat` SHA-256：
  `9994e93bf7024b05ec636ac03b460b61224b4841cfd72d999bf18cc191341690`。
- 发布物：[`Examples/civinlar model/regulator.rssbundle`](../../Examples/civinlar%20model/regulator.rssbundle)，
  schema v2、Radial execution plan、一个 Snapshot epoch。

本轮只补齐 OpenDSS 多步 Capacitor 在未显式书写 `states` 时的默认值：`numsteps=10` 会先形成
十个投入状态，再由 CapControl 按原生命令执行。显式 `states` 数量不足、内容非法或不连续的情况
继续使用既有稳定诊断失败关闭。未触碰或放宽任何 GFM 合同。

<a id="civinlar-regulator--构建严格检查和数值门禁"></a>

### 构建、严格检查和数值门禁

发布用 `tensoreval` 按仓库要求关闭默认 features 构建：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

最终二进制 SHA-256 为
`29a1060e1a3761c8a11b08aaae52097a14da6d576a3aec5b22ca20c342cc4b7f`。严格检查展开 25 条 DSS
语句，识别 Circuit bootstrap 和一个 Solve epoch，并以 Radial 求解成功。

OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 直接执行未修改的官方入口。PSA 门禁显式设置
`line_model="exact"`，比较全部 12 个母线相复电压、源端复功率、全网复损耗、调压器终态 tap
和十步电容器终态：

| 量 | 实测最大误差/终态 | 门限 |
|---|---:|---:|
| 归一化复电压 | `4.336207768984044e-7` | `1e-6` |
| 源端复功率 | `1.8861771742005504e-5` | `5e-5` |
| 全网复损耗 | `3.086740648099175e-5` | `5e-5` |
| `Transformer.sub` 二次侧 tap | `0.9925`，精确一致 | `1e-12` |
| `Capacitor.capbank` | `1/10` 步投入，精确一致 | 精确 |

锁定参考由 `psa/tests/bmopf/opendss_inputs/civinlar_regulator/generate_reference.py` 生成；metadata
绑定入口和生成器哈希，预期值不经过 PSA。

<a id="civinlar-regulator--bundle-身份和可搬移性"></a>

### Bundle 身份和可搬移性

- source tree SHA-256：`aed50fd5b1377ea037190cc623b879683c45a3e5f5289a839f0b76d352e420a5`
- `manifest.json`：`f830e2ec0be41e733917ec93beb52adabe49a9a0ac54037c83174b8c4bafd149`
- `main.rss`：`f278010917d17177651c5299a1d3a7b11abd9b748832949b4378608aca74a9f9`
- `managed.rss`：`a36d885a0c77198a0518b3e81955a336e04ff6b875a352b631eb2cce069c64f9`

原位置执行和复制到独立父目录并改名后的执行都输出 12 行、11 列的 `voltage.csv`；两份文件
逐字节一致，SHA-256 均为
`e38ce30b134f9a319c8fc30cd1a472537cfcded1d70ed9eb1c8e8baa04ab97d6`。bundle 中不含采集根、
`/tmp` 或工作树绝对路径。

<a id="civinlar-regulator--同批-cim-候选的边界"></a>

### 同批 CIM 候选的边界

2026-12-09 后续复核：下文保留当时的失败记录。当前 CIM 已通过完整两阶段原生数值门禁并发布，
最新结论见 [`cim_ieee13_publication_evidence.md`](#cim-ieee13)。

同批检查的 `Examples/CIM/IEEE13_CDPSM.dss` 已不再被两相 Storage 相数诊断拦截。导入器现在只对
GFL/PQ 两相 Wye Storage 开放，并以单元测试锁定两相 Delta 仍失败关闭；普通馈线上的两相 Wye
Storage 默认调度在 Radial 和 Newton 都通过。

官方 CIM 完整入口仍未发布：Newton 在 epoch 0 返回
`PSA.DSA.NUMERIC.NON_CONVERGED`。最小化探针分别定位到原文件的空载三次绕组、分相服务网络 PV
交互和该网络上的 Storage dispatch 控制闭环；它们不是本轮两相相数放行本身，继续处理会超过
“小修改可发布”的范围。因此 catalog 将该入口更新为当前真实的
`TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED`，没有修改官方源，也没有生成虚假 bundle。

<a id="epri-m1-no-pv"></a>

## EPRI M1 无 PV Snapshot 发布证据

原记录：`epri_m1_no_pv_publication_evidence.md`。

<a id="epri-m1-no-pv--身份与范围"></a>

### 身份与范围

- 官方入口：`EPRITestCircuits/epri_dpv/M1/Master_NoPV.dss`
- 固定上游仓库：`dss-extensions/electricdss-tst`
- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 入口 SHA-256：`ed1622057bbbb2bd25f3f86e0befeb6252ca3d17db7b301a0acf42ab8ff9d08a`
- 完整来源树 SHA-256：`3f38d2ebbefaab9058dea97f336aa6973b17bb730b271cbdbe7698390e76617b`
- 发布前父仓库锁定的 `sparrowzz` 提交：`9ee902e`
- bundle 首次发布提交：`f22018e`（`sparrowzz`）
- 父仓库实现与门禁提交：`84c84d04c`
- 发布位置：`EPRITestCircuits/epri_dpv/M1/Master_NoPV.rssbundle/`

发布合同是无 PV 官方入口的两个有序 Snapshot epoch，并只比较第二个 epoch 的最终电气状态。
不包含同目录 PV 入口、可靠性指标、Monitor 通道逐样本等价、QSTS 轨迹或 8,760 小时年度性能。

<a id="epri-m1-no-pv--构建bundle-与搬移证据"></a>

### 构建、bundle 与搬移证据

发布可执行文件按以下口径构建：

```text
cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

- `tensoreval` SHA-256：`3552ee2f31556d7e6f64ab47ab10d73ea8fd92c932080349dfe44368b9b3295c`
- schema：v2
- 严格检查：4,279 条 DSS 语句、2 个 solve epoch、`circuit_bootstrap=true`
- manifest 声明文件数：15
- 来源 closure SHA-256：`3f38d2ebbefaab9058dea97f336aa6973b17bb730b271cbdbe7698390e76617b`
- `manifest.json` SHA-256：`0cf85c5cd72cfc6e392c8d008f4dcc80e362e21b32f7711f51eadeb193b53bc2`
- 线路模型：公开 `main.rss` 和托管入口均显式使用 `exact`

原目录与复制到独立临时父目录并改名后的 bundle 都从公开 `main.rss` 自执行成功，各产生
6,356×11 的结果；两份结果均为 719,506 字节，SHA-256 都是
`fc4823a26c4a68567ee8bc2c0167c791b938ff657a3ee45ec406be0d38293ed8`。closure 扫描不含固定
上游临时目录、工作区绝对路径或 `.worktrees` 路径。

<a id="epri-m1-no-pv--opendss-与-psa-最终态门禁"></a>

### OpenDSS 与 PSA 最终态门禁

原生参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 对固定官方来源生成并收敛。原生 CSV
包含 3,153 个母线相电压，其 SHA-256 为
`12f2046abbcf9783e791325838668171f991ec7e78f3d62c5515c37273955228`。比较 JSON SHA-256 为
`c58f0f57352bdca786173915b7910952641ded562170d643e01e8605eeab21b3`，门禁 metadata SHA-256 为
`01c0069b92c2c5a30ded8132e18307002a152982a1ec47f706322660c5930929`。

| 指标 | 数量 | 最大绝对误差 | 最大归一化复误差 | RMS 归一化复误差 | 最差键 |
|---|---:|---:|---:|---:|---|
| 母线相电压 | 3,153 | `0.02045447826164971 V` | `9.141043688582145e-5` | `2.7928383278329492e-5` | `0x008e6fb0_drop-237-2 / 1` |
| 接口复功率 | 3 | `357.55199515845607 VA` | `6.054447326642671e-5` | `3.934058746697034e-5` | `line.temp2 / terminal-1` |
| 全网复损耗 | 1 | `381.6491567651887 VA` | `2.8505834749390895e-4` | `2.8505834749390895e-4` | `total` |

M1 调压 tap 的 OpenDSS 与 PSA 值均为 `1.01875`，绝对误差为零；电容器终态精确一致：
`Cap1=[0]`、`Cap2=[1]`、`Cap3=[1]`。

M1 substation transformer 参与求解并出现在 `branch_flow`，但不出现在 PSA 的
`transformer_winding_flow` 投影。门禁仍要求 winding 输出表存在，并按固定 SourceBus→temp
方向从 `branch_flow` 求和：绕组 1 使用 `sum(S_from)`，绕组 2 使用 `-sum(S_to)`。若相集合或
方向不匹配，门禁失败关闭。

OpenDSS 的 `AllBusNames` 不列出 25 个禁用开关端点，PSA 则显式保留它们且电压精确为零。门禁
固定这 25 个母线相键，要求每个键存在并精确为零；任何集合漂移、缺失或非零值均失败，活动节点
不会被该规则排除。

<a id="epri-m1-no-pv--目录变化"></a>

### 目录变化

`conversion_report.csv` 只将本入口由 `unsupported` 改为 `converted`。发布后状态为 180
`converted`、89 `unsupported`、579 `not_standalone_entry`，独立入口分母仍为 269。

<a id="epri-k1-no-pv"></a>

## EPRI K1 无 PV 发布证据

原记录：`epri_k1_no_pv_publication_evidence.md`。

<a id="epri-k1-no-pv--身份与范围"></a>

### 身份与范围

- 官方入口：`EPRITestCircuits/epri_dpv/K1/Master_NoPV.dss`
- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 入口 SHA-256：`c48080699ae641b45dc009e540072e77f97bd7623aedcc617a7c0249186cebb8`
- 来源 closure SHA-256：`afec90c9bc34b08d22e2842dd7a09e526b9d896d901b7fe375a62380836bdbc5`
- 发布位置：`EPRITestCircuits/epri_dpv/K1/Master_NoPV.rssbundle/`

合同保留官方单次 Snapshot ExecutionPlan、8 个 Monitor 和 1 个 EnergyMeter。线路模型为
`exact`。可靠性报表、年度轨迹和当前未实现的 T2 电压调节不在等价声明内。

<a id="epri-k1-no-pv--构建与-portable-bundle"></a>

### 构建与 portable bundle

发布可执行文件使用以下命令构建：

```text
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

- `tensoreval` SHA-256：`65dbf8e28c929c8a7fb5ce73597eff92477e3913ca6db8ac721686a8d18b3e9c`
- schema：v2
- 严格检查：2,021 条 DSS 语句、1 个 solve epoch、`circuit_bootstrap=true`
- manifest 声明文件数：16
- `manifest.json` SHA-256：`6b3082da94877bb97566944eb680cbc69a1de4c61ddf3c2fac87dd9375528dee`

原目录与复制到独立临时父目录并改名后的 bundle 都执行成功，各返回 1,750×11 的 `voltage`
结果。两份 CSV 均为 186,353 字节，SHA-256 均为
`165443c6a5360d056c903cf4c56bec18b43b54029086ac938e4f1f96ec696c45`。

<a id="epri-k1-no-pv--opendss-数值门禁"></a>

### OpenDSS 数值门禁

OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 对固定官方来源收敛：9 次潮流迭代、3 次控制迭代，
1,282 个母线、1,751 个节点。PSA 的 1,750 个键全部存在于原生结果；唯一原生专有键
`K_LSB.4` 是 T2 星形侧显式中性点，经 `Reactor.T2_neutral` 接地，在 PSA 全导体方程中作为
接地回路消元。

| 指标 | 结果 |
|---|---:|
| 公共母线相键 | 1,750 |
| 最大缩放复电压误差 | `0.00825964194813738` |
| RMS 缩放复电压误差 | `0.008081250648405888` |
| 最大幅值缩放误差 | `0.004808093037910661` |
| 最大绝对误差 | `64.28735929963639 V` |
| 最差键 | `K_LSB.1` |
| 发布门限 | `0.01` |

原生检查点同时锁定总功率 `(-12749.43432982602 kW, -2264.227690110947 kvar)`、总损耗
`(199362.4838737801 W, 1188252.1844684011 var)` 和 T2 tap `0.95625`。当前 PSA 诊断明确报告
`RegControl.T2` 电压调节未实现并保持书写 tap，因此本次发布只声明上述电压门限通过，不声明
tap、总功率或损耗与 OpenDSS 等价；该边界没有被静默忽略。

<a id="epri-k1-no-pv--通用实现范围"></a>

### 通用实现范围

本次没有 K1 专用分支。改动包括：恢复全导体提升电容器的原始 `kv`/`kvar` 与默认值；保留禁用
设备审计行但不为 disabled-only 母线分配数值未知量；从多端口变压器绕组结果生成 Monitor；
显式接地端 `0` 不作为电容器相导纳槽。聚焦回归覆盖默认额定值、共享端点、禁用端点、变压器
Monitor 和接地电容器。

<a id="ieee30-master-snapshot"></a>

## IEEE30 Master Snapshot 发布证据

原记录：`ieee30_master_snapshot_publication_evidence.md`。

<a id="ieee30-master-snapshot--身份与范围"></a>

### 身份与范围

- 官方入口：`IEEETestCases/IEEE 30 Bus/Master.dss`
- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 官方源文件 SHA-256：`bb0b864c3e63955cad3c6f289832421c24cc0d4dccaf9f66c3be51e8c22d1aba`
- 发布边界：显式 Snapshot、Newton-Raphson、`line_model=exact`；不改变模型定义文件的自动分类，
  不把 wrapper `Run_IEEE30.DSS` 或 ADiakoptics sibling 纳入本入口。

<a id="ieee30-master-snapshot--锁定原生数值证据"></a>

### 锁定原生数值证据

现有 IEEE30 fixture 中的 `Master.dss` 与官方入口字节完全相同。PSA 可执行投影只显式补齐导入
合同并移除不改变电气结果的电压基准命令；`projection_evidence.json` 固定了两者分别由原生
OpenDSS NCIM 执行后的输出比较，以下七个文件逐字节一致：对象清单、节点电压、端口电流、端口
功率、元件损耗、控制状态和汇总。

- projection evidence SHA-256：
  `0cec2f3ed95ecff5824ab8d2555142a2321ae43f14e330584386571b1ecf8c45`
- native metadata SHA-256：
  `6ba487b970bcf3191d0f579b4fa1d4f79bd2c2e6b15d627634d0c97ceb8a88d5`
- native reference checksum manifest SHA-256：
  `82bdf55fef92edcd59982e40441a9d1124c06a3e696e3cc066963b5c2b97d895`
- Consumer：`dss_import::ieee30_snapshot_matches_locked_native_reference`
- PSA 门禁：显式 `line_model="exact"` 和 `max_iter=100`；比较 90 个节点、264 个端口电流、
  264 个端口功率、65 个元件损耗/功率，以及汇总与控制状态。

<a id="ieee30-master-snapshot--release-与-portable-bundle-门禁"></a>

### release 与 portable bundle 门禁

本任务没有生产代码变更，因此复用按以下口径构建的现有 release：

```text
cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

`target/release/tensoreval` SHA-256：
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。

严格检查确认 101 条 DSS 语句、Snapshot、1 个 solve epoch 和 `circuit_bootstrap=true`。生成的
schema v2 bundle 使用 Newton-Raphson，`main.rss` 显式设置 `line_model=exact`；closure 只含 Master
与 `Lines.DSS`、`Transformers.DSS`、`Loads.DSS`、`Capacitors.DSS`、`Generators.DSS`，不含
`Run_IEEE30.DSS`。

bundle 复制到独立临时父目录后，从 bundle 根目录自执行成功；`voltage.csv` 含表头及全部 90 个
母线相结果。对 closure 搜索固定上游路径、工作区绝对路径和 `/tmp` 均无匹配。

发布位置：`IEEETestCases/IEEE 30 Bus/Master.rssbundle/`。

<a id="ieee30-master-snapshot--目录计数"></a>

### 目录计数

只将本入口的 catalog 行由 `not_standalone_entry` 改为 `converted`。发布后 CSV 状态为
155 `converted`、108 `unsupported`、585 `not_standalone_entry`。独立入口分母由 262 增至
263，尚未发布的独立入口仍为 108。

<a id="ieee8500-master-unbalanced-snapshot"></a>

## IEEE8500 Master-unbal Snapshot 发布证据

原记录：`ieee8500_master_unbalanced_snapshot_publication_evidence.md`。

<a id="ieee8500-master-unbalanced-snapshot--身份与范围"></a>

### 身份与范围

- 官方入口：`IEEETestCases/8500-Node/Master-unbal.dss`
- 固定上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`
- 官方入口与 PSA fixture SHA-256：
  `8cbb671b1e353b72d445f361547bd43ac8ed3c90878d7c8dced26ba3bc55f043`
- 发布边界：显式 Snapshot、Radial、`line_model=exact`；不包含
  `Run_8500Node_Unbal.dss` wrapper、GFM duplicate 或其他 IEEE8500 study。

<a id="ieee8500-master-unbalanced-snapshot--锁定原生数值证据"></a>

### 锁定原生数值证据

现有 `psa/tests/bmopf/opendss_inputs/ieee8500/native_reference/unbalanced/` 由
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 对字节相同的 fixture 生成并收敛：8,531 个节点电压、
24,195 个端口电流、24,195 个端口功率、7,275 个元件损耗、7,280 个对象、3,579 个控制状态和
11 个汇总值。

- native metadata SHA-256：
  `509da79a2559a9fff130c18b4e20acc23a9a490767ccee64dd22670ac47dcbc6`
- native reference checksum manifest SHA-256：
  `0223d4cd37c9be035a17306b74e28bc43bd53fc7adba441a718b0a9cda4071f1`
- Consumer：
  `dss_import::ieee8500_original_decks_lower_to_single_step_static_control_execution_profiles`
- PSA 门禁：显式 `line_model="exact"`、`max_iter=500`、`max_control_iter=100`；比较全部
  8,531 个原生节点，并比较 15,882 个可映射端口电流、15,882 个端口功率、7,244 个元件
  损耗/功率、源端汇总、复损耗、9 个启用电容器、12 个调压器与 1,190 个变压器 tap 组。
  电压相对复数门限为 2%；电流和功率使用绝对值加 5% 相对值门限；总复损耗门限为 5%。

<a id="ieee8500-master-unbalanced-snapshot--release-与-portable-bundle-门禁"></a>

### release 与 portable bundle 门禁

本任务没有生产代码变更，因此复用按以下口径构建的现有 release：

```text
cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

`target/release/tensoreval` SHA-256：
`876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`。

严格检查确认 7,590 条 DSS 语句、Snapshot、1 个 solve epoch 和 `circuit_bootstrap=true`。生成的
schema v2 bundle 使用 Radial，`main.rss` 显式设置 `line_model=exact`；manifest 的 14 个文件哈希
全部自洽，closure 包含 Master、11 个 Redirect/BusCoords 依赖、`main.rss` 和 `managed.rss`。

bundle 复制到独立临时父目录后，从 bundle 根目录自执行成功；`voltage.csv` 含表头及 11,038 行
完整 PSA `bus_phase` 结果。原生 consumer 将 8,531 个 OpenDSS 节点作为该结果的必含子集逐项
数值比较。closure 对固定上游路径、工作区绝对路径、`/tmp`、wrapper 和 GFM sibling 的扫描均无匹配。

发布位置：`IEEETestCases/8500-Node/Master-unbal.rssbundle/`。

<a id="ieee8500-master-unbalanced-snapshot--目录计数"></a>

### 目录计数

只将本入口的 catalog 行由 `not_standalone_entry` 改为 `converted`。发布后 CSV 状态为
156 `converted`、108 `unsupported`、584 `not_standalone_entry`。独立入口分母由 263 增至
264，尚未发布的独立入口仍为 108。

<a id="isource-microgrid"></a>

## ISource 微电网 Snapshot + Daily 发布证据

原记录：`isource_microgrid_publication_evidence.md`。

日期：2026-11-12

<a id="isource-microgrid--固定来源与范围"></a>

### 固定来源与范围

- 官方入口：`Examples/Microgrid/ISource/Master.DSS`。
- 上游：`electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，根目录
  `Version8/Distrib`。
- 入口 SHA-256：`5190965373a8b96877b327c27ff072da1f824dbd6c665225df4b7a3659d4c45d`。
- 发布位置：`Examples/Microgrid/ISource/Master.rssbundle/`。

入口保持原始执行顺序：一次 Snapshot 初始化，打开 `Line.671692` 的端口 2，声明
`Monitor.MVoltage`，切换到 Daily 后执行 24 步。三个单相 ISource 使用同一条
`pvloadshape`。本次不修改官方 DSS，也不声明 GFM、AmpLimit、Storage-target InvControl、
动态研究或 RegControl tap 等价。

<a id="isource-microgrid--构建严格检查和-artifact"></a>

### 构建、严格检查和 artifact

发布可执行文件使用以下显式 feature 边界构建：

```text
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

- release `tensoreval` SHA-256：
  `4aff54643307883db462fd73a975ec5f5b7414c057d966523bd491cc4a3f5c2d`。
- 严格检查识别 117 条 DSS 语句、2 个 solve epoch、`circuit_bootstrap=true`；运行时完成
  `[1, 24]` 共 25 次收敛 Newton 求解。
- bundle schema：v2；study：`execution_plan`；兼容性：`opendss-native`；求解器：
  `newton-raphson`。
- manifest 声明 17 个文件，source tree SHA-256：
  `a7dea85b9d92defb18d24296ddf413b0554fe2a0a031632d014d248735cfc3c5`。
- `manifest.json` SHA-256：
  `e8912f0a48c4586ffc74a29cfdad983772defd2b7d43030dee12a0b72a3befe9`。

原位置与复制到独立临时父目录并改名后的 bundle 均从各自根目录自执行成功，各输出
1,025×11 的 `voltage.csv`。两份文件均为 99,161 字节、1,026 行（含表头），SHA-256 均为
`4dea5dc7ecaf7e201a66388fce747189a6f9c8d40b7a2d25c9546b0f66076edf`。artifact 全量检索未发现
`/tmp`、工作树或上游采集根绝对路径。

<a id="isource-microgrid--opendss-原生数值门禁"></a>

### OpenDSS 原生数值门禁

锁定参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 直接执行未修改官方入口生成；PSA 不参与
期望值生成。测试显式设置 `line_model="exact"`，并验证两个 epoch、端口 2 开路、三台 ISource、
最终时刻 86,400 秒以及 72 行有限 Monitor 投影。

| 指标 | 结果 |
|---|---:|
| 最终公共母线相键 | 41 |
| 带电母线相键 | 35 |
| 带电键最大归一化复电压误差 | `7.851799552545358e-5` |
| 源自由孤岛相位 | 6 |
| OpenDSS 孤岛最大数值残差 | `6.529222945397018 V` |
| ISource 终端功率键 | 3 |
| OpenDSS ISource 最大数值残差 | `3.878383456657604 VA` |

打开 `Line.671692` 的端口 2 后，`692/675` 成为没有电压源的孤岛。PSA 明确将其六个相电压和
三个 ISource 终端功率置零；OpenDSS 的稳定化导纳留下数伏、数 VA 的非物理残差。因此门禁对
35 个带电键使用相对复数误差，对全部孤岛键同时要求 PSA 为零并限制 OpenDSS 绝对残差；没有
把残差相对于自身归一化，也没有从比较集合删除这些键。

原生参考 SHA-256：

- `final_bus_phase.csv`：
  `5b7f720224ba0f3ad61c528b2624f36c413911ec6344f0c11a29236a63801a63`；
- `final_isource_power.csv`：
  `74858ea424a958a3a956ff431ca6cd15bf33271193657468ec4634c1cf13a26e`。

<a id="isource-microgrid--有界实现合同"></a>

### 有界实现合同

- continuation epoch 的 `Open`/`Close` 是下一次 `Solve` 前的网络变更，不提前封闭回放窗口；
  真正的 `Solve` 后继续变更仍失败关闭。
- `Transformer.RdcOhms` 只有在每个写入绕组同时具备显式 AC `%R`（或完整等价 AC 电阻）且
  DC 值完整、有限、非负时才作为 provenance 保留；正常频率潮流仍只使用 AC 电阻。
- 负 ISource LoadShape 倍数通过幅值绝对值和相角加 180° 表达，正倍数恢复书写相角，避免负
  `i_magnitude` 进入 typed runtime。
- RegControl 仍保持书写 tap 并发出稳定 Warning；本发布不把调压控制声明为 OpenDSS 等价。

目录只把该入口一行从 `unsupported` 改为 `converted`。发布后为 189 `converted`、81
`unsupported`、578 `not_standalone_entry`。
