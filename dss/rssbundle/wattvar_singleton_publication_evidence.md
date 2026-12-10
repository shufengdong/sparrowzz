# 单 PV Watt-Var 显式 Snapshot 发布证据

固定上游提交 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，入口为
`Examples/InverterModels/PVSystem/InvControl/watt-pf_watt-var/dss/SnapShot_wattvar.dss`。
官方模型原始字节不变，SHA256为
`2489f2324dd0a7e27394721ce5d72d1b58026eaf26435e833e71aa3531afaa2c`。
文件没有 Solve，调用方显式选择 `--study snapshot --solver newton-raphson`；线路模型为 `exact`。
生成的 bundle、二进制、资产与搬移输出摘要见
[`wattvar_singleton_publication_evidence.json`](wattvar_singleton_publication_evidence.json)。

## 原生数值门禁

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

## 修复和边界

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

## 发布与回归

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

## 其他候选

[`candidate_followup_2026-12-09.json`](candidate_followup_2026-12-09.json)记录本轮32个
自身声明 Circuit 的模型入口扫描，以及 DOC 仅用于诊断的临时副本结果。
扫描时均有实际阻断；不把无父会话上下文的文件视作独立网络。DOC 临时越过
BatchEdit／DebugTrace 首层后，仍有网状计量区域归属、输出身份或未解析线路问题。
ExamplesMaster 的一次临时成功发生在保护与计量声明之前的求解，不增加为发布案例。
