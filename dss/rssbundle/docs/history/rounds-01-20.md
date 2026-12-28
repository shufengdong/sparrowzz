# 转换与发布历史：第 1—20 轮

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

<a id="首轮改造进展"></a>

## 首轮改造进展

2026-10-19 已按下文路线完成第一批编排层和 PSA 导入边界改造：

- 所有原生 `Solve`（包括单次 Snapshot）统一进入 PSA execution plan；`Snap` 已归一化，
  Snapshot 初始化后继续 Daily/Duty 不再被分类器预先拒绝。
- `tensoreval --study snapshot|execution|fault-study|harmonic|study-sequence|auto-add|relcalc|dynamic` 已对外开放；纯模型入口可用
  `--study snapshot` 明确要求单次静态研究。
- `EarthModel`、`Algorithm`、`MaxIter/MaxIterations`、`MaxControlIter/MaxControlI` 和
  `Tolerance` 由 PSA 统一校验。后三项按 epoch 写入实际潮流参数，生成 RSS 和转换期校验
  使用同一执行入口。
- dss2rss 只依据 PSA 诊断的 `severity` 判断是否阻断，不再解析诊断码或英文消息建立第二套
  放行白名单。
- execution epoch 会重新附加 `BusCoords/LatLongCoords` 与文件型参数资产；坐标路径统一使用
  DSS 参数扫描结果，支持引号、括号和行尾注释；坐标命令以稳定
  `PSA.DSS.EXECUTION.SIDE_EFFECT_IGNORED` Warning 说明其不影响电气结果。
- 补齐 EnergyMeter 标准位置参数、CapControl 唯一属性缩写、受控 Capacitor 的 OpenDSS
  默认相数和节点解析，以及电气研究中 `NumCust/RelWeight` 的可靠性专用语义。

本轮完整扫描发布了以下官方入口：

| 官方入口 | 当前结果 | 验证证据 |
|---|---|---|
| `EPRITestCircuits/epri_dpv/J1/Master_noPV.dss` | 已发布 | 4,982 条语句，ExecutionPlan，1 个 epoch |
| `EPRITestCircuits/epri_dpv/J1/Master_withPV.dss` | 已发布 | 4,996 条语句，ExecutionPlan，1 个 epoch |
| `Examples/VSConverter/SG2012.dss` | 已发布 | 110 条语句，ExecutionPlan，1 个 epoch |
| `Examples/WampServer/testcommandline.dss` | 已发布 | 18 条语句，ExecutionPlan，1 个 epoch |
| `IEEETestCases/13Bus/IEEE13Nodeckt.dss` | 已发布 | 201 条语句，ExecutionPlan，1 个 epoch；使用全局依赖根 |
| `IEEETestCases/37Bus/ieee37.dss` | 已发布 | 203 条语句；坐标资产复制、重写和 bundle 自执行均通过 |
| IEEE 4 Bus 的 DY、GrdYD、YD、YY 四个 balanced 入口 | 已发布 | 每个 22 条语句，ExecutionPlan，1 个 epoch |

<a id="第二轮改造进展"></a>

## 第二轮改造进展

2026-10-21 按能力审计的建议顺序完成 `Mode=F`、内置 `LoadShape.default` 和有界
RegControl `Like` 回放，并补齐 `Mode` 对时钟及默认控制队列的影响。IEEE34 Mod2 还暴露了
DSS 母线引用大小写问题：线路声明 `mid806`，负荷引用 `Mid806`；导入器现在按 OpenDSS
语义解析为同一母线。下面 6 个原始入口已完成严格转换、自执行、OpenDSS 数值比较并发布：

| 官方入口 | 执行规模 | OpenDSS 数值门禁 |
|---|---|---|
| `IEEETestCases/34Bus/Run_IEEE34Mod1.dss` | 649 条语句，2 个 Snapshot epoch | 电压最大误差 `9.06e-6`，调压器终态完全一致 |
| `IEEETestCases/34Bus/Run_IEEE34Mod2.dss` | 581 条语句，2 个 Snapshot epoch | 电压最大误差 `1.36e-5`，线路量最大误差 `5.83e-5`，调压器终态完全一致 |
| `IEEETestCases/123Bus/Run_IEEE123Bus.DSS` | 771 条语句，2 个 Snapshot epoch | 电压最大误差 `1.37e-5`，线路量最大误差 `1.79e-4`，7 组调压器终态完全一致 |
| `IEEETestCases/123Bus/P174_Run_VoltageProfile.DSS` | 379 条语句，2 个 Snapshot epoch | 电压最大误差 `1.37e-5`，线路量最大误差 `1.79e-4`，7 组调压器终态完全一致 |
| `IEEETestCases/123Bus/P174_Run_SolarRamp.DSS` | 380 条语句，3 个 epoch、300 个 Duty 时点 | 电压最大误差 `2.44e-5`；12 次 tap 状态变化、最终档位、Generator 输出和 300 个 Monitor 样本一致 |
| `IEEETestCases/ShortCircuitCases/ieee37_SC_Currents.dss` | 170 条语句，175 个 FaultStudy 场景 | 去共模电压最大误差 `1.61e-7`，故障电流缩放误差 `1.51e-4`，正负序阻抗误差 `8.46e-12` |

SolarRamp 的线路电流/功率最差缩放误差为 `7.4e-3`，出现在低潮流支路 L99；比较分别使用
`1 A` 和 `1 kVA` 分母下限，仍低于该类小量的 `1%` 门限。源端功率最大误差为 `1.57e-4`。

<a id="非整数频率扫描"></a>

## 非整数频率扫描

`Examples/FreqScan/Run_Scan.dss` 已按官方入口原样发布为
`Examples/FreqScan/Run_Scan.rssbundle`。它先以 Static 控制模式完成 IEEE 123 节点基波初始化，
再读取 `ScanSpectrum.csv`，执行 65–1000 Hz 的 188 个非整数频点，并输出 Line.l84 端子 1
三相 Monitor.Mscan，共 564 行。bundle 携带完整 DSS 依赖和数据资产，从原目录复制到独立临时目录后，
使用下列公开命令仍可运行并生成 7 张结果表：

```bash
tensoreval --result-dir /tmp/freqscan-results \
  sparrowzz/dss/rssbundle/Examples/FreqScan/Run_Scan.rssbundle
```

OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 的锁定参考覆盖全部 188×3 个键。电压幅值最大缩放误差
为 `9.3144e-6`，电流幅值在 1 A 分母下限下最大缩放误差为 `4.4922e-6`；电压相角最大误差
`0.000555966°`，电流不小于 1 A 时最大相角误差 `0.000199377°`。频率按 OpenDSS Monitor 的
Float32 发布表示比较。完整数据见 `numerical_comparison.csv`，逐点参考和哈希门禁位于 PSA
测试资产中。

<a id="数值对照"></a>

## 数值对照

2026-10-20 已用 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 直接运行每个 bundle 中保留的
原始 DSS 入口，并与 `tensoreval` 执行同一 bundle 后返回的最终 `voltage` 表比较。OpenDSS 和
PSA 的 10 个计算都收敛。修正三相 Δ→Y 变压器的 RegControl、次级 tap、嵌套 RPN 变量的
负荷额定电压，以及 J1 的 STATIC 队列、开关阻抗、单相调压器漏阻抗和径向暖启动后，10 个
案例全部通过既有 PSA 算例门限。
“已发布”表示严格转换和自执行成功；
各案例是否达到 OpenDSS 数值门限以本表为准。

| 官方入口 | 比较口径 | 最大相对误差 | 门限 | 结果 |
|---|---|---:|---:|---|
| `EPRITestCircuits/epri_dpv/J1/Master_noPV.dss` | 原始复电压 | 0.007131% | 1% | 通过 |
| `EPRITestCircuits/epri_dpv/J1/Master_withPV.dss` | 原始复电压 | 0.006013% | 1% | 通过 |
| `Examples/VSConverter/SG2012.dss` | 原始复电压 | 0.03344% | 1% | 通过 |
| `Examples/WampServer/testcommandline.dss` | 原始复电压 | 3.38×10⁻⁸% | 1% | 通过 |
| `IEEETestCases/13Bus/IEEE13Nodeckt.dss` | 原始复电压 | 0.007772% | 0.01% | 通过 |
| `IEEETestCases/37Bus/ieee37.dss` | 去母线共模复电压 | 0.03036% | 2% | 通过 |
| `IEEETestCases/4Bus-DY-Bal/4Bus-DY-Bal.dss` | 原始复电压 | 0.007800% | 0.03% | 通过 |
| `IEEETestCases/4Bus-GrdYD-Bal/4Bus-GrdYD-Bal.dss` | 去母线共模复电压 | 0.004489% | 0.03% | 通过 |
| `IEEETestCases/4Bus-YD-Bal/4Bus-YD-Bal.dss` | 去母线共模复电压 | 0.003934% | 0.3% | 通过 |
| `IEEETestCases/4Bus-YY-Bal/4Bus-YY-Bal.dss` | 原始复电压 | 0.01079% | 0.03% | 通过 |

逐案例节点数、RMS 误差、原始复电压误差、幅值误差、最大绝对差及最差节点见
[`numerical_comparison.csv`](../../numerical_comparison.csv)。计算公式为
`|V_PSA - V_OpenDSS| / max(|V_OpenDSS|, 1 V)`。IEEE37 和两个 Y-Delta 案例含没有确定对地
零序电位的三线制区域，按 PSA 既有测试口径先在每个母线减去共同复电压，再比较可观测的
相间电压；报告仍同时保留原始误差，不能用共模处理掩盖接地网络的偏差。

节点身份核对得到：IEEE13、IEEE37、SG2012、WampServer 和三个非浮动中性点 IEEE4 案例的
节点集合完全一致；4Bus-YD 只省略 OpenDSS 的浮动中性点 `n2.4`，与既有 PSA 合同一致；两个
J1 案例的 4,245 个 OpenDSS 节点全部存在，另外 2,791 个 PSA 行全部是失电母线的零电压行，
不参与数值误差。

复核结果为：

- J1 有/无 PV 案例的 4,245 个 OpenDSS 节点全部匹配，2,791 个 PSA 额外节点均为失电零电压。
  修正 STATIC 队列时间基准、Y/Y 次级 tap、开关默认闭合阻抗、单相调压器漏阻抗 tap 基准、
  径向控制循环暖启动和粗档距最小一档规则后，最大复电压相对误差分别为 0.007131% 和
  0.006013%，9 个 RegControl 终态也与 OpenDSS 一致。
- SG2012 原先缺失三相 RegControl 的 DataFrame 回读及运行支持，次级 tap 也未进入匝比和
  漏阻抗折算。修正后两个调压变压器与 OpenDSS 一样停在 1.08125，129 个节点的最大误差
  为 0.03344%。
- WampServer 的 `@loadkv="@syskv 3 sqrt /"` 之前在导入时丢失 RPN 引号语义，导致三个单相
  Model 2 负荷使用 12.47 kV 默认额定电压，而 OpenDSS 使用 7.9674337 kV。修正执行网络的
  额定电压后，6 个节点的最大复电压相对误差为 3.38×10⁻¹⁰。
- IEEE37 的原始对地复电压误差为 9.71%，去除未接地/open-delta 网络的母线共模后为 0.03036%；
  这属于参考电位差异，不能按原始对地相量判为潮流不一致。

`tensoreval --result-dir` 会把命名 DataFrame 完整写为 CSV，避免从终端截断表格取数：

```bash
tensoreval --result-dir /tmp/ieee13-psa \
  sparrowzz/dss/rssbundle/IEEETestCases/13Bus/IEEE13Nodeckt.rssbundle
```

IEEE8500 自动 EnergyMeter 区域现在保留电气求解并产生稳定的
`PSA.DSS.ENERGY_METER.AUTO_ZONE_APPROXIMATION` Warning；该路径不声明 meter-zone 寄存器与
OpenDSS 完全等价。

2026-10-21 对能力审计选出的 12 个优先入口做了定向复测：11 个完成 bundle 自执行并按官方
相对路径发布。`P174_Run_360kW_PV.DSS` 的 7,616 条语句可导入为 5 个 epoch，官方最终 epoch
与锁定 2,900 步数值投影的网络表、LoadShape 和分配表逐表等价；当时 release `--check` 和
staging 自执行分别运行 90 分钟和 30 分钟仍未完成，因此该轮没有取得完整数值结论。运行时间只作
批量扫描观察，不属于发布标准；后续复测已经把该入口定位为首次潮流求解失败。

2026-10-24 使用当前 release 重新检查时，导入及上述两项投影回归测试仍通过，但完整 `--check`
现在稳定在 epoch 0、`1 s` 的首次潮流求解失败，不再记录为长任务超时。该变化把下一步范围收敛为
执行求解回退排查；在恢复首个 Snapshot/QSTS 时刻并完成 2,900 步门禁前，发布状态保持不变。

2026-11-03 使用现成 release 重新执行后，严格检查完成 7,616 条语句、5 个 epoch，官方路径 bundle
生成及搬移后独立自执行均通过。`line_model=Exact` 的径向执行计划输出 32,054,352 行电压；与锁定
OpenDSS 轨迹比较全部 2,900 个时点、9 个节点共 26,100 个值，最大相对误差为
`2.41171923822849e-5`，低于 `2%` 门限。该入口现已发布。

| 优先入口 | bundle 发布状态 | 验证状态 |
|---|---|---|
| `IEEETestCases/4Bus-OYOD-Bal/4Bus-OYOD-Bal.DSS` | 已发布 | 两项独立 study 自执行通过 |
| `IEEETestCases/4Bus-YYD/YYD-Master-step1.DSS` | 已发布 | Newton 自执行通过 |
| `IEEETestCases/IEEE 30 Bus/Master.dss` | 已发布 | 显式 Snapshot、Newton、锁定原生参考与搬移自执行通过 |
| `IEEETestCases/IEEE 30 Bus/Run_IEEE30.DSS` | 已发布 | 静态 Newton 自执行通过 |
| `IEEETestCases/8500-Node/Run_8500Node.dss` | 已发布 | Newton 自执行通过 |
| `IEEETestCases/8500-Node/Run_8500Node_Unbal.dss` | 已发布 | Newton 自执行通过 |
| `IEEETestCases/8500-Node/P174_Run_Voltage_Profile.DSS` | 已发布 | 7,598 条语句、2 个 epoch 自执行通过 |
| `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/Run_8500Node_Unbal.dss` | 已发布 | 与官方 unbalanced 入口同内容，自执行通过 |
| `IEEETestCases/ShortCircuitCases/IEEE123Master-SC.dss` | 已发布 | FaultStudy 414 个故障，自执行通过 |
| `IEEETestCases/ShortCircuitCases/ieee34Mod2_SC_Case_II.dss` | 已发布 | FaultStudy 148 个故障，自执行通过 |
| `Examples/HarmonicsTMode/IEEE_519.DSS` | 已发布 | HarmonicT 与跨 Solve 开关状态自执行通过 |
| `Examples/HarmonicsVariableLoad/IEEE_519.DSS` | 已发布 | HarmonicT 与跨 Solve Load 状态自执行通过 |
| `IEEETestCases/8500-Node/P174_Run_360kW_PV.DSS` | 已发布 | 7,616 条语句、5 个 epoch、2,900 步 Duty 自执行和全轨迹采样电压门禁通过 |

<a id="与-psa-当前能力的交叉评估"></a>

## 与 PSA 当前能力的交叉评估

对基线失败的 249 个独立入口所做的二次诊断和 PSA 能力证据交叉审计见
[`capability_coverage_audit.md`](capability-coverage-audit.md)。该审计不再把首诊断等同于根因：
它列出 12 个优先入口的最新定向复测状态、8 个需要继续闭合完整脚本语义的候选，并记录对
路径类失败做最小修正后暴露出的第二层诊断。

后续 8 个候选中，IEEE34 的两个入口、三个 IEEE123 入口和 IEEE37 已完成正式改造、数值门禁
和 bundle 发布。剩余的 YYD 完整入口继续暴露 Direct/BatchEdit/Fault continuation 的求解边界。
InductionMachine 的 `LoadShape Action=Normalize`、固定步长连续时钟、Snapshot 初始化、保护动作和
Monitor/报告副作用现已完成重新验证，发布结果见“第二十二轮”记录。

<a id="第三轮实施结果"></a>

### 第三轮实施结果

2026-10-22 完成前述三个范围，共发布 4 个新 bundle。所有入口均使用未修改的官方 `.dss`
源文件，生成后复制到独立临时目录再执行；数值门禁使用 OpenDSSDirect.py 0.9.4 / DSS C-API
0.14.5。

| 官方入口 | 执行规模 | OpenDSS 数值门禁 |
|---|---|---|
| `IEEETestCases/123Bus/SolarRamp.DSS` | 387 条语句，4 个 epoch、两个 300 点 Duty 段 | 电压最大相对误差 `2.44e-5`，Generator/Storage 功率最大相对误差 `8.22e-5`/`6.35e-5`，SOC 最大绝对误差 `3.04e-9`，7 组最终 tap 完全一致；低潮流 Monitor 最大缩放误差 `7.39e-3` |
| `Examples/Scripts/IEEE-TIA-LV Model/master_small_1phase.dss` | 21 条语句，1 个 Snapshot epoch | 6 个节点全部匹配；电压最大相对误差 `2.41e-6`，变压器绕组功率最大相对误差 `9.05e-5`，复损耗绝对误差 `0.106 VA` |
| `Examples/Scripts/IEEE-TIA-LV Model/master_large_1phase.dss` | 47 条语句，1 个 Snapshot epoch | 17 个节点全部匹配；电压最大相对误差 `2.85e-6`，变压器绕组功率最大相对误差 `2.62e-5`，复损耗绝对误差 `0.152 VA` |
| `IEEETestCases/8500-Node/Run_RecloserSiting.DSS` | 7,628 条语句，1 个 Newton epoch | MUMPS 发布构建自执行通过；8,531 个 OpenDSS 节点全部匹配，电压最大相对误差 `0.6052%`，源端功率误差 `0.387%`，复损耗误差 `1.49%`，均低于既有 IEEE8500 门限 |

SolarRamp 的修复覆盖 Storage 省略值、默认触发回滞、终端功率与 SOC，以及 `Mode` 对 Monitor
累计样本的重置。IEEE-TIA 修复覆盖单相两线 Delta/Wye 服务变压器的多端口建模、线圈 V/I、
损耗和 EnergyMeter 区域。RecloserSiting 要求安装包含 MUMPS 或 MKL 后端的 `tensoreval`；其
自动 EnergyMeter 区域继续按既有 approximation Warning 合同处理，不声明寄存器完全等价。

<a id="第四轮实施结果"></a>

### 第四轮实施结果

2026-10-22 又发布三个 IEEE-TIA 完整分相入口。多绕组归一化现在把单相 Delta 一次侧的两个正相
端子识别为同一线圈端口，并保留两个次级半绕组在单相铁芯轴上的互阻抗；`Dump` 作为只读报告命令
记录为省略副作用。

| 官方入口 | 执行规模 | OpenDSS 数值门禁 |
|---|---|---|
| `Examples/Scripts/IEEE-TIA-LV Model/master_small.dss` | 23 条语句，1 个 Snapshot epoch | 9 个节点全部匹配；电压最大相对误差 `2.41e-6`，绕组功率最大相对误差 `9.05e-5`，复损耗相对误差 `1.82e-4` |
| `Examples/Scripts/IEEE-TIA-LV Model/master_large.dss` | 56 条语句，1 个 Snapshot epoch | 31 个节点全部匹配；电压最大相对误差 `2.85e-6`，绕组功率最大相对误差 `2.62e-5`，复损耗相对误差 `5.71e-5` |
| `Examples/Scripts/IEEE-TIA-LV Model/Split-Phase_IEEE_TIA.dss` | 22 条语句，1 个 Snapshot epoch | 7 个节点全部匹配；电压最大相对误差 `2.13e-6`，绕组功率最大相对误差 `3.96e-5`，复损耗相对误差 `7.34e-5` |

<a id="第五轮实施结果"></a>

### 第五轮实施结果

2026-10-22 修复 `BusCoords/LatLongCoords` 的括号、引号及行尾注释路径解析，并为
`LoadShape Action=Normalize` 增加有界导入语义：P、Q 序列分别按最大绝对值归一化，且
`Normalize` 必须是该 LoadShape 的最后一次修改；其他 Action 或 Normalize 后继续修改会明确失败。
重扫 224 个未发布入口后新增一个可发布案例：

| 官方入口 | 执行规模 | 验证证据 |
|---|---|---|
| `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/Run_RecloserSiting.DSS` | 7,631 条语句，1 个 Newton epoch | 独立 bundle 自执行得到 11,038 行电压结果；除新增三条曲线定义导致 `solve_event_sequence` 加 3 外，全部物理结果与已通过 OpenDSS 门禁的 `IEEETestCases/8500-Node/Run_RecloserSiting.DSS` 逐值一致 |

两个官方入口的主文件 SHA-256 相同；GFM 目录的 Master 额外载入 `LoadShapes.dss` 和
`LoadShape1.CSV`，其中 `pvshape` 未被该 Snapshot 引用。因此本入口复用已锁定的 8,531 个
OpenDSS 节点门禁：电压最大相对误差 `0.6052%`、源端功率误差 `0.387%`、复损耗误差
`1.49%`。

<a id="第六轮实施结果"></a>

### 第六轮实施结果

2026-10-22 为单步 Snapshot 增加两项有证据边界：`BatchEdit Load..* Daily=default` 在单步
Snapshot 中不改变负荷倍率；`InvControl mode=GFM` 在列出的 DER 都未进入 GFM 时只监测电流。
两项仅在整个执行计划均为单步 Snapshot、对象集合和属性均满足限定条件时省略，并返回稳定 Warning；
超出边界仍明确失败。另修正了低压侧作为绕组 1 的 Delta-Wye 升压变压器相位关系，ANSI/Euro
现在按额定高低压侧解释，不再依赖 DSS 绕组声明顺序。

| 官方入口 | 执行规模 | OpenDSS 数值门禁 |
|---|---|---|
| `Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMSnap-A.DSS` | 386 条语句，1 个 Newton Snapshot epoch | 284 个节点身份全部一致；浮置 Delta 母线按相间可观测量去共模后，复电压最大相对误差 `9.09e-7`、RMS `2.97e-7` |

`Run_IEEE123Bus_GFMSnap-B.DSS` 在第二次求解前断开 `Line.SW5`，形成没有电压参考的孤岛，当时
返回 `TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED`（现已在第四十二轮闭合并发布）；`Run_IEEE123Bus_GFMSnap-C.DSS` 随后把
`Storage.mystorage` 切换为真正的 `ControlMode=GFM`，仍由 `PSA.DSS.OBJECT.UNSUPPORTED` 阻断。
因此本轮只发布 A，未通过删除控制语句或静态化 B/C 来扩大成功数。

<a id="第七轮实施结果"></a>

### 第七轮实施结果

2026-10-22 接入官方 `Examples/InverterModels/PVSystem/InvControl/volt-watt` 下 14 个
Snapshot 入口。转换器把 `CaseName` 作为仅影响输出文件名的选项处理，并接受官方使用的
`Maxi`/`MaxControli` 迭代参数缩写；PSA 导入器在“一个启用的纯 Volt-Watt InvControl、
一个 PVSystem、没有 Storage”时按 OpenDSS 规则补全省略的 `DERList`，并保留三点 XYCurve、
`0 < DeltaP_factor <= 1`、`PAVAILABLEPU`/`PMPPPU`/`PCTPMPPPU`/`KVARATINGPU` 基准、
`%Pmpp` 限幅和 PV 固定功率因数。

| 官方入口组 | 数量 | OpenDSS 数值门禁 |
|---|---:|---|
| `SnapShot_voltwatt_KVARATINGPU-2.dss` | 1 | 通过 |
| `SnapShot_voltwatt_noOperation*-2.dss` | 2 | 通过 |
| `SnapShot_voltwatt_PAVAILABLEPU*-2.dss` | 3 | 通过 |
| `SnapShot_voltwatt_PCTPMPPPU*-2.dss` | 2 | 通过 |
| `SnapShot_voltwatt_pf-2.dss` | 1 | 通过 |
| `SnapShot_voltwatt_PMPPPU*-2.dss`（不含 `PFPriority`/`WattPriority` 限值变体） | 5 | 通过 |

14 个 bundle 均由未修改的官方入口生成，复制到独立临时目录后使用 `tensoreval` 自执行成功。
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 比较覆盖全部 3 个节点的复电压和 PVSystem 终端
复功率；最大复电压相对误差为 `2.09e-5`，最大 PV 复功率相对误差为 `3.49e-4`，均低于
`1e-3` 门限。逐入口数据见 [`numerical_comparison.csv`](../../numerical_comparison.csv)。

Daily Volt-Watt 在第九轮按完整 24 时点门禁发布其中 6 个入口；当时未通过的 3 个固定 PF
变体已在第十轮闭合停机状态 P/Q 联动并发布。固定 PF、没有 InvControl 的 `PFPriority` 与 kvar/kVA 限值组合已在第十三轮闭合并发布；
带 InvControl 的 `PFPriority` 组合在本轮仍需独立语义和数值门禁；第二十三轮已闭合其中 4 个
单 PV、单 Volt-Watt 官方入口。

<a id="第八轮实施结果"></a>

### 第八轮实施结果

2026-10-22 接入官方 `Examples/InverterModels/PVSystem/InvControl/volt-var` 下 6 个单 PV
Snapshot 入口。转换器只在“一个启用的纯 Volt-Var InvControl、一个 PVSystem、没有 Storage”
时按 OpenDSS 规则补全省略的 `DERList`，并保留五点 `VVC_Curve1`、`VARMAX`/`VARAVAL`、
`0 < DeltaQ_Factor <= 1`、`%Pmpp`、kvar 限值及 P/Q 优先级。DSS 未显式设置控制容差时，
导入结果会写入 OpenDSS 默认的 `VoltageChangeTolerance=1e-4`、
`VarChangeTolerance=0.025` 和 `ActivePChangeTolerance=0.01`，避免使用 PSA 通用容差改变终态。

| 官方入口组 | 数量 | OpenDSS 数值门禁 |
|---|---:|---|
| `SnapShot_voltvar_Standard*-2.dss` | 3 | 通过 |
| `SnapShot_voltvar_greater_kvA_*-2.dss` | 2 | 通过 |
| `SnapShot_voltvar_pctPmpp60-2.dss` | 1 | 通过 |

6 个 bundle 均由未修改的官方入口生成，复制到独立临时目录后使用 `tensoreval` 自执行成功。
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 比较覆盖全部 3 个节点的复电压和 PVSystem 终端
复功率；最大复电压相对误差为 `1.58135e-5`，最大 PV 复功率相对误差为
`2.15969e-4`，均低于 `1e-3` 门限。逐入口数据见
[`numerical_comparison.csv`](../../numerical_comparison.csv)。第九轮已发布 3 个 Daily Volt-Var、
1 个 Daily VV_VW 和 1 个本地最小电压监测入口；其余监测、Daily、多 DER、Storage 和组合控制
仍按各自数值门禁判定。

<a id="第九轮实施结果"></a>

### 第九轮实施结果

2026-10-22 接入 10 个完整 Daily InvControl 入口和 1 个本地监测电压入口。PSA 导入器现在把
OpenDSS 省略的 PVSystem `%CutIn/%CutOut` 明确降低为 `20%/20%`，并支持 PVSystem terminal 1
的 Monitor mode 0、1、3；`Export/Plot` 继续作为不改变电气状态的输出副作用处理。所有发布
bundle 都由未修改的官方 `.dss` 生成并完成自执行。

| 官方入口组 | 数量 | OpenDSS 数值门禁 |
|---|---:|---|
| `volt-var/Daily_voltvar_{kvarlimit,pctPmpp60,Standard}-2.dss` | 3 | 24/24 时点通过 |
| `volt-watt/Daily_voltwatt_noOperation-2.dss` | 1 | 24/24 时点通过 |
| `volt-watt/Daily_voltwatt_{PAVAILABLEPU,PAVAILABLEPU_pctPmpp60,PCTPMPPPU,PMPPPU,PMPPPU_pctPmpp60}-2.dss` | 5 | 24/24 时点通过 |
| `VV_VW/Daily_voltvar_pctPmpp60-2.dss` | 1 | 24/24 时点通过 |
| `MonitoredVoltage/Local_voltage_min-2.dss` | 1 | 单工作点通过 |

Daily 案例逐时点比较全部节点复电压和 PVSystem 复功率；由于夜间功率接近零，功率误差使用
`|S_PSA-S_OpenDSS|/kVA_rated`。10 个 Daily 入口的最大电压相对误差为 `6.68761e-5`，最大
功率/额定容量误差为 `9.61056e-4`；`Local_voltage_min` 两项误差分别为 `2.13958e-4` 和
`9.84486e-4`，均通过 `1e-3` 门限。

当时另有 13 个入口已能严格转换和自执行但没有发布；其中 5 个已在第十轮通过。第九轮结束时剩余
8 个数值门禁失败入口：2 个 Daily Volt-Var average/rolling-average、3 个本地监测电压和
3 个远端监测电压。远端监测入口仍需补齐 `MonBus` 的相别、线电压和多母线选择。三个
`Mon_voltage_MAX_Mix*` 入口在旧扫描树中缺少 `PV_irrad.csv`，当时不计入上述 8 个；当前固定来源树已补齐该资产，第十二轮重新验证。

<a id="第十轮实施结果"></a>

### 第十轮实施结果

2026-10-23 新增 5 个完整 Daily InvControl bundle。Volt-Var QSTS 现在只在设备曾触发视在功率
圆限制时保留该控制记忆；逆变器停机后的首个动作和同一时刻后续容差判断按 OpenDSS 顺序执行。
固定 PF Volt-Watt 在逆变器停机时将 Q 请求归零，避免低日照时继续输出固定功率因数无功。

| 官方入口组 | 数量 | OpenDSS 数值门禁 |
|---|---:|---|
| `volt-var/Daily_voltvar_greater_kVA_{ppriority,qpriority}-2.dss` | 2 | 24/24 时点通过；最大电压误差 `3.96518e-5`，最大 PV 复功率/额定容量误差 `5.28637e-4` |
| `volt-watt/Daily_voltwatt_noOperation_PF-2.dss` | 1 | 24/24 时点通过；最大电压误差 `1.73422e-8`，最大功率误差 `2.36657e-7` |
| `volt-watt/Daily_voltwatt_PMPPPU{,_pctPmpp60}_PF-2.dss` | 2 | 24/24 时点通过；最大电压误差 `1.45313e-5`，最大功率误差 `1.87305e-4` |

5 个 bundle 均由未修改的官方入口生成，复制到独立临时目录后使用发布版 `tensoreval`
自执行成功，每个输出 72 行逐时节点电压。17 个 Daily 候选重跑后，既有 10 个 Daily
通过项全部保持通过；`avg` 和 `ravg` 两个入口仍因平均/滚动监测电压语义偏差未发布。

<a id="第十一轮实施结果"></a>

### 第十一轮实施结果

2026-10-23 继续处理上一轮遗留的 8 个严格转换成功入口。PSA 现在保留
`Voltage_CurveX_Ref`、`AvgWindowLen`、`MonBus` 和 `MonBusesVBase`，远端监测列表可逐项选择
相地或相间电压及各自的额定电压。AVG/RAVG 滚动窗口只在下一 QSTS 时点开始时提交上一时点的
最终收敛电压，不再把同一时点的控制迭代重复计为样本；无功收敛判断使用 OpenDSS 的未松弛目标和
无功幅值差。

| 官方入口组 | 数量 | OpenDSS 数值门禁 |
|---|---:|---|
| `volt-var/Daily_voltvar_{avg,ravg}-2.dss` | 2 | 24/24 时点通过；最大电压误差 `3.81697e-5`，最大 PV 复功率/额定容量误差 `4.28307e-4` |
| `MonitoredVoltage/Local_voltage_2-2.dss`、`Local_voltage_average-2.dss`、`Local_voltage_max-2.dss` | 3 | 单工作点通过；最大电压误差 `5.93426e-7`，最大功率误差 `2.93004e-6` |
| `MonitoredVoltage/Mon_voltage_average-2.dss`、`Mon_voltage_average_LL-2.dss`、`Mon_voltage_average_Mix-2.dss` | 3 | 单工作点通过；最大电压误差 `4.62023e-6`，最大功率误差 `1.47363e-5` |

上述 8 个 bundle 均由未修改的官方入口生成，完成独立自执行并按官方相对路径发布。
`Local_voltage_max-2.dss` 的初次门禁暴露了 `WireData.GMR` 别名未进入 geometry bridge：PSA 当时按
`0.7788 × radius` 推导 GMR，使线路自电抗从 OpenDSS 的 `0.8781366 Ω/km` 变为
`0.8813033 Ω/km`。补齐别名并增加导入层 R/X/C 矩阵回归后，该入口的最大电压相对误差为
`5.93426e-7`，PV 复功率/额定容量误差为 `2.93004e-6`，在未放宽 `1e-3` 门限的情况下通过。

<a id="第十二轮实施结果"></a>

### 第十二轮实施结果

2026-10-23 从定向重扫结果继续验证 `Mon_voltage_MAX_Mix*` 三个完整 Daily 入口。固定官方来源树
现已包含 `PV_irrad.csv`，因此三个入口都能严格转换并独立自执行；本轮继续使用未修改的官方
`.dss`、20 个一秒时点、全部 9 个节点复电压和 PVSystem 终端复功率执行数值门禁。

| 官方入口 | 发布状态 | OpenDSS 数值门禁 |
|---|---|---|
| `MonitoredVoltage/Mon_voltage_MAX_Mix-2.dss` | 已发布 | 电压最大相对误差 `5.07365e-6`，PV 复功率/额定容量误差 `1.94619e-5` |
| `MonitoredVoltage/Mon_voltage_MAX_Mix_ravg-2.dss` | 已发布 | 电压最大相对误差 `6.96078e-5`，PV 复功率/额定容量误差 `5.51640e-4` |
| `MonitoredVoltage/Mon_voltage_MAX_Mix_avg-2.dss` | 当轮未发布；第二十三轮已发布 | 当轮电压误差 `6.33624e-4` 通过；PV 复功率/额定容量误差 `1.27260e-3` 超过 `1e-3` |

AVG 入口在本轮使用的两样本滚动窗口、上一时点终态提交和 MAX 监测电压聚合已逐项与 OpenDSS
`TRollAvgWindow` 及 `Vreg` 对照，窗口语义一致。剩余偏差来自 AVG 比值控制对底层潮流微小电压差的
放大；本轮没有放宽门限，也没有修改官方输入，因此当时保留为未发布入口。第二十三轮使用
当前 release 重新执行后已通过同一门限，最新结论见后文。

<a id="第十三轮实施结果"></a>

### 第十三轮实施结果

2026-10-23 接入官方 `Examples/InverterModels/PVSystem/NewFeatures/ConstantPF` 下 4 个
`PFPriority=yes` Snapshot 入口。当前边界限定为固定功率因数 PVSystem 且没有 InvControl：当
`%Pmpp`、kVA 或 kvar 限值生效时，PSA 对 P/Q 使用同一缩放比例，保持原功率因数；与 InvControl
组合的 `PFPriority=yes` 在本轮会返回专用诊断
`PSA.DSS.PVSYSTEM.PF_PRIORITY_INVCONTROL_UNSUPPORTED`，不会静默降级；第二十三轮已放行
满足固定 PF、单 PV、单 Volt-Watt 且未启用 WattPriority/LimitCurrent 的有界子集。

| 官方入口 | OpenDSS 总 P/Q | 数值门禁 |
|---|---:|---|
| `SnapShot_PFP_Standard-PV2.dss` | `1000.0 kW / 484.322105 kvar` | 电压最大相对误差 `3.38014e-10`，PV 复功率相对误差 `2.22259e-16` |
| `SnapShot_PFP_kVAlimitation-PV2.dss` | `900.0 kW / 435.889894 kvar` | 电压最大相对误差 `3.38014e-10`，PV 复功率相对误差 `2.61934e-16` |
| `SnapShot_PFP_kvarlimitation-PV2.dss` | `619.422481 kW / 300.0 kvar` | 电压最大相对误差 `3.38014e-10`，PV 复功率相对误差 `3.85832e-16` |
| `SnapShot_PFP_pctPmpplimitation-PV2.dss` | `600.0 kW / 290.593263 kvar` | 电压最大相对误差 `3.38014e-10`，PV 复功率相对误差 `1.30967e-16` |

4 个 ConstantPF bundle 均由未修改的官方入口生成，独立自执行得到 3 行节点电压，并使用
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 比较全部三相复电压和 PVSystem 终端复功率；均低于
`1e-3` 门限。

定向重扫同时确认 3 个显式 `PFPriority=no` 的 InvControl 入口已经越过旧属性阻断。
`SnapShot_voltwatt_PMPPPU_varP_kVAlimitation-2.dss` 和
`SnapShot_voltwatt_PMPPPU_wattP_kVAlimitation-2.dss` 的电压最大相对误差分别为
`4.16453e-8`、`3.28444e-6`，PV 复功率/额定容量误差分别为 `3.65641e-7`、`4.69323e-5`，
因此一并发布。`Daily_voltwatt_PMPPPU_wattP_kVAlimitation-2.dss` 当时虽然严格转换和 24 时点
自执行成功，但 PV 复功率/额定容量误差为 `2.62710e-3`，超过 `1e-3` 门限，暂未发布；该问题已在
第十五轮修复并通过门禁。
逐入口数据见 [`numerical_comparison.csv`](../../numerical_comparison.csv)。

<a id="第十四轮实施结果"></a>

### 第十四轮实施结果

2026-10-24 处理 LVTestCase 和 SolarRamp-Mack 两个路径/编排候选。执行计划现在只在整个入口是
单步 Snapshot、命令位于首次 `Solve` 前、后续所有 Load 都是显式 `New`，且每个 Load 都声明
`kW` 及 `PF` 或 `kvar` 时，将 `BatchEdit LoadShape..* UseActual=no` 降为无电气影响的 Warning；
任一条件不满足仍返回不支持诊断。

历史 Windows 绝对 `Redirect`/`Compile` 只有在调用者给出显式 `--source-root`，并且路径至少以
父目录和文件名形成唯一的、不区分大小写的最长后缀匹配时，才会重定位到根内依赖。扫描不跟随
符号链接，未找到、歧义或超出扫描上限都会明确失败。bundle 会把原绝对路径改写为已复制依赖的
相对路径，不保留生成主机路径。

| 官方入口 | 当前结果 | 验证证据 |
|---|---|---|
| `IEEETestCases/LVTestCase/Master.dss` | 已发布 | 1,044 条语句、1 个 Snapshot epoch；2,721 个节点全部匹配，复电压最大相对误差 `1.90437e-8`，源端复功率最大相对误差 `2.97820e-7`；bundle 自执行通过 |
| `IEEETestCases/123Bus/SolarRamp-Mack.DSS` | 当时未发布；当前已发布，见第二十五轮 | 390 条语句、4 个 epoch 和 4,602 个求解状态均可转换并自执行；当时的数值差异已定位为 `pv5sdata1.csv` 中间空记录的解析语义：OpenDSS 将空记录保留为零值采样点，旧解析器将其跳过并使后续曲线错位 |

SolarRamp-Mack 的两个 Snapshot epoch 均通过，Storage 功率和 SOC 也分别达到
`1.04665e-4` 和 `1.08907e-7` 的误差水平；首次调压档位差出现在 Duty 的 `9475 s`，Generator
曲线差异在 `12170 s` 首次出现并改变后续控制终态。后续复核发现官方 `pv5sdata1.csv` 第 2434
个物理记录为空：OpenDSS 将该记录读成 `0` 并保留其序号，旧解析器跳过该行，因此从此处开始
错位一个采样点。解析器现对 LoadShape `CSVFile`/`PQCSVFile` 的空白和纯注释记录生成零值采样点；
该轮修复没有改变时钟规则或数值门限；完整重跑和当前发布结论见第二十五轮。

<a id="第十五轮实施结果"></a>

### 第十五轮实施结果

2026-10-24 修复 InvControl 的 `ActivePChangeTolerance` 唯一属性前缀导入。官方入口使用
`activeP=0.00001`；RawDss 按 schema 将该前缀规范为 `activepchange_tolerance`，PSA 原先只读取
无下划线拼写，因而错误采用默认值 `0.01` 并提前结束 Volt-Watt 控制迭代。导入器现在同时识别
完整属性名和该规范化拼写，并用回归测试锁定执行计划中的控制容差。

`Examples/InverterModels/PVSystem/InvControl/volt-watt/Daily_voltwatt_PMPPPU_wattP_kVAlimitation-2.dss`
已从未修改的官方入口重新生成 bundle 并独立自执行，得到 24 个时点、72 行三相电压。与
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 比较时，节点和时点全部匹配，复电压最大相对误差为
`1.02725e-6`，PV 复功率绝对误差/额定容量为 `1.46549e-5`，均低于 `1e-3` 门限，现已发布。

<a id="第十六轮实施结果"></a>

### 第十六轮实施结果

2026-10-24 接入官方 `Examples/InverterModels/PVSystem/InvControl/VV_VW` 下 6 个单 PV
Snapshot 入口。OpenDSS 在这些文件中省略 `DERList`，并使用 `DeltaP_factor=0.45`、
`DeltaQ_factor=0.2`；导入器现在只在恰有一个启用的 InvControl、一个 PVSystem 且没有 Storage
时，把省略的成员表绑定到该 PV。单成员 VV_VW 接受运行时已有的有限正 `(0, 1]` 松弛因子，
多成员控制仍要求因子为 1。原始 Volt-Var 和 Volt-Watt XYCurve 向量会同时越过 DataFrame
边界，避免上游 typed profile 丢失末尾零值后破坏横纵坐标配对。

6 个 bundle 均由未修改的官方入口生成并独立自执行，每个得到 3 行节点电压。使用
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 比较全部三相复电压和 PVSystem 终端复功率：最大
复电压相对误差为 `1.05458e-5`，最大 PV 复功率绝对误差/额定容量为 `1.43711e-4`，6/6
均通过 `1e-3` 门限。Stevenson 三相 Model 3 没有随本轮放行；原始 `PVFactor=0.5` 和审计值
`0.005` 在 OpenDSS 默认 15 次迭代内都未收敛，且终态电压最大相差约 `1.2%`。

<a id="第十七轮实施结果"></a>

### 第十七轮实施结果

2026-10-24 接入与第十六轮同组的 6 个单 PV Daily VV_VW 入口。转换仍使用未修改的官方
`.dss`，每个 bundle 独立自执行得到 24 个时点、72 行三相电压。组合控制白天触及 inverter
kVA 圆时，OpenDSS 会把上一时点 Q 指令带入后续样本，并按 `DeltaQ_factor` 衰减到
`VarChangeTolerance` 门限；PSA 现把已有的 Volt-Var 跨时点触限记忆同样用于 VV_VW，避免在
日落样本边界直接把 Q 清零。

| 官方入口组 | 数量 | OpenDSS 数值门禁 |
|---|---:|---|
| `Daily_VVVW_{varAval_PMPPPU_kvarlimit,varMax_PMPPPU,varMax_PMPPPU_pctPmpp60,VWnooperation}-2.dss` | 4 | 24/24 时点通过；最大复电压相对误差 `3.81697e-5`，最大 PV 复功率/额定容量误差 `4.28307e-4` |
| `Daily_VVVW_varMax_PMPPPU_kVAlimitation_{Ppriority,Qpriority}-2.dss` | 2 | 24/24 时点通过；最大复电压相对误差 `3.96908e-5`，最大 PV 复功率/额定容量误差 `5.31789e-4` |

同轮把 `New EnergyMeter ... Action=C` 按 OpenDSS 的 Clear 初始化别名处理，不再误报为混合的
Solve 后计量动作。5 个 DOCTechNote 入口随后稳定暴露
`PSA.DSS.EXECUTION.ORDER_UNREPRESENTABLE`：它们在首次 `Solve` 后新增约 80 个 EnergyMeter
及其他网络对象，当前不可降为一个不可变 NetworkTables epoch，因此没有发布 bundle。

<a id="第十八轮复扫结果"></a>

### 第十八轮复扫结果

2026-10-24 使用当前代码构建的 `tensoreval`，按 `conversion_report.csv` 保存的 `source_root`
重新检查全部 156 个未发布独立入口，没有新增通过数值门禁的案例。严格转换层只有
`Mon_voltage_MAX_Mix_avg-2.dss` 返回成功，但它原本就是“转换和自执行成功、数值门禁失败”：
重新完整比较 20 个时刻后，最大复电压相对误差仍为 `6.33624e-4`，PV 复功率/额定容量误差仍为
`1.272597e-3`，与上轮完全相同并继续超过 `1e-3` 门限。该历史结果已由第二十三轮当前 release
的重跑结果取代。

`SolarRamp-Mack.DSS` 也用当时程序重建并执行全部 4,602 个时刻。主 Duty 段的最大复电压相对误差
为 `0.06133667`，Generator 功率/额定容量误差为 `0.72335763`，首次调压器档位差出现在
`9475 s`。后续已确认这些历史误差源于空 CSV 记录被跳过；修复后的完整数值门禁已在第二十五轮
通过。三个 `AnnualSimulation.dss` 的 `CaseName` 已不再构成阻断，每个剩余
`Set` 诊断从 5 条降到 4 条，当前首要缺口是 `overloadreport`；GFM IEEE123 入口减少一条
`COMMAND_UNSUPPORTED`，但仍有对象、属性和执行能力边界。

`P174_Run_360kW_PV.DSS` 的当前状态发生了反向变化：导入和官方入口到锁定投影的两项测试仍通过，
但 debug 与新构建的 release 都在 epoch 0、`1 s` 的首次潮流求解失败；10 月 23 日旧 release
在同一输入上不会立即失败。报告现以 `TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED` 记录当前可复现结果，
后续应单独定位执行求解回退。发布总数保持 103，未发布数保持 156。

<a id="第十九轮暂态保护结果"></a>

### 第十九轮暂态保护结果

2026-10-25 接入 `Examples/DistanceRelays` 的 4 个固定步长 Dynamic 入口。转换器现在接受
`ControlMode=Time`、零时钟 `Time=(0,0)`、Fault 的 OpenDSS 缺省值、Relay `Like` 链、
`RecloseIntervals=None`、`DebugTrace=No` 和只读 `Monitor Mode=32`。DataFrame V12 门面从固定
timeline 配置 TD21 外部采样时钟；TD21 在开断期间继续记录零电流历史，并区分被监测元件自身重合闸
的静默窗口。因此永久故障能够完成 4 次分闸、3 次重合并最终锁定。

| 官方入口 | 执行规模 | OpenDSS 数值与动作门禁 |
|---|---|---|
| `Examples/DistanceRelays/DistanceRelayTest.DSS` | 42 条 DSS 语句、120 个 10 ms Dynamic 时点 | 29 个故障/保护事件及 9 组 Relay 终态一致；事件时刻最大差 1 个采样；稳态区间电压/电流最大缩放误差 `3.33e-8` / `2.88e-8` |
| `Examples/DistanceRelays/ReverseDistanceRelayTest.DSS` | 42 条 DSS 语句、120 个 10 ms Dynamic 时点 | 与正向入口相同，反向监测 Relay 保持闭合；电压/电流最大缩放误差 `3.33e-8` / `2.88e-8` |
| `Examples/DistanceRelays/TD21RelayTest.DSS` | 41 条 DSS 语句、1,200 个 1 ms Dynamic 时点 | 29 个事件、动作顺序、动作次数和 9 组终态一致；永久故障重复动作的累计时钟差最大 4 ms；稳态区间电压/电流最大缩放误差 `3.33e-8` / `5.66e-8` |
| `Examples/DistanceRelays/ReverseTD21RelayTest.DSS` | 42 条 DSS 语句、1,200 个 1 ms Dynamic 时点 | 与正向入口相同，反向监测 Relay 不误动；电压/电流最大缩放误差 `3.33e-8` / `5.66e-8` |

数值比较使用 OpenDSS `Monitor.thev Mode=32` 与 V12 `bus_voltage`/`branch_current`。为避免把两个
求解器在离散事件边界上的先后顺序误记为电气误差，Distance 在 OpenDSS/PSA 任一事件前后 1 个
外部步长、TD21 在任一事件前后 5 ms 不进入稳态数值统计；其余分别比较 66/120 和 935/1,200 个
时点。四个 bundle 都从仓库复制到独立临时目录后完成自执行。

<a id="第二十轮实施结果"></a>

### 第二十轮实施结果

2026-10-26 接入官方 `Examples/InverterModels/PVSystem/InvControl/DRC` 和 `VV_DRC` 下 11 个
单 PV、20 时点 Daily 入口。OpenDSS 在这些入口中省略 `DERList`；导入器现在只在恰有一个
启用的 InvControl、一个 PVSystem 且没有 Storage 时推断唯一成员，多设备或多控制器场景仍要求
显式成员关系。DRC/VV_DRC 同时保留 `VARMAX`/`VARAVAL` 和运行时支持的
`0 < DeltaQ_Factor <= 1`。执行计划在展平 epoch 时会按声明文件取得父目录中的 CSV 资产，使用
稳定的内部名称重新附加，避免把 `../MonitoredVoltage/PV_irrad.csv` 错误解释为逃逸 bundle 根。

| 官方入口组 | 数量 | OpenDSS 数值门禁 |
|---|---:|---|
| `DRC/Daily_DRC{,_avg}-2.dss`、`Daily_DRC_kVAlimitation_{P,Q}-2.dss`、`Daily_DRC_kvarlimitation-2.dss` | 5 | 20/20 时点通过；最大复电压相对误差 `1.13169e-6`，最大 PV 复功率/额定容量误差 `1.58591e-5` |
| `VV_DRC/Daily_VVDRC{,_avg,_ravg}-2.dss`、`Daily_VVDRC_kVAlimitation_{P,Q}-2.dss`、`Daily_VVDRC_kvarlimitation-2.dss` | 6 | 20/20 时点通过；最大复电压相对误差 `5.91863e-6`，最大 PV 复功率/额定容量误差 `8.08173e-5` |

11 个 bundle 均由未修改的官方入口生成，包含跨目录引用的 `PV_irrad.csv`，复制到独立临时目录后
使用发布构建的 `tensoreval` 自执行成功；每个输出 20 个时点、60 行三相电压。数值比较使用
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5，覆盖全部节点复电压和 PVSystem 终端复功率，节点及
时点身份全部一致，均通过 `1e-3` 门限。逐入口数据见
[`numerical_comparison.csv`](../../numerical_comparison.csv)。其中 AVG/RAVG 入口复用既有的
`Voltage_CurveX_Ref` 和 `AvgWindowLen` 运行合同，DRC 的动态无功电流窗口仍独立使用
`DynReacAvgWindowLen`。
