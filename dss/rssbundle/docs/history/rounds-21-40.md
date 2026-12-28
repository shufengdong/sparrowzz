# 转换与发布历史：第 21—40 轮

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

<a id="第二十一轮-release-全量复扫"></a>

## 第二十一轮 release 全量复扫

2026-10-27 使用重新构建的 release `tensoreval`（SHA-256
`aad0e573b2789e1a3cd9dc1bc940293261abf5be3854a74d2af6b6a75517089c`）重扫全部 141 个尚未发布的
独立入口；本轮没有编译程序。60 秒并行门禁得到 138 个明确失败、1 个严格转换通过和 2 个长任务超时。
唯一快速通过项仍是 `Mon_voltage_MAX_Mix_avg-2.dss`，其当时的 20 时点数值门禁为：电压误差
`6.33624e-4` 通过，但 PV 复功率/额定容量误差 `1.272597e-3` 超过 `1e-3`，因此当轮没有发布。
该历史结果已由第二十三轮当前 release 的重跑结果取代。
`SolarRamp-Mack.DSS` 是已知的 4,602 时点长任务；本轮批扫超时不表示能力回退。随后源码审计已将
既有数值失败定位到 LoadShape CSV 空记录语义并完成解析器修复，最终发布结论等待下一次 release
完整数值复验。

本轮有 5 个入口的诊断集合变化：`ADiakoptics/IEEE_123_Bus-G/Master.DSS`、
`Microgrid/ISource/Master.DSS` 和 `SecondaryTestCircuit_modified/Master.DSS` 去除了
`PSA.DSS.EXECUTION.COMMAND_UNSUPPORTED`，但仍分别受变压器/调压器、`Set` 或可靠性字段合同阻断；
`StoCtrl_Current_PeakShave/Add_Issues.dss` 去除了 `wait` 命令阻断，当前明确停在 22 个 Solve 后模型修改。
`StoCtrl_Current_PeakShave/master.dss` 清除了此前 66 条诊断并进入完整 8,760 时点 Yearly 执行；定向检查
持续运行 30 分钟、保持计算态且没有错误输出，随后为控制该轮批量扫描资源消耗而停止。该观察时限不是
发布标准；入口在严格转换、自执行和 OpenDSS 数值比较完成前不计入已发布案例。

因此发布总数仍为 118，尚未发布数仍为 141；本轮不新增 bundle，也不放宽任何数值门限。

<a id="第二十二轮-inductionmachine-dynamic-闭环"></a>

## 第二十二轮 InductionMachine Dynamic 闭环

2026-10-27 使用按 `--no-default-features --features with_dsa_mumps,tensoreval-cli` 构建的
release `tensoreval`（SHA-256
`bdc6901cf3b8063c932c51fc87eba1db24065558d1588b43aab04bb7ef4adddc`）重新验证未修改的官方入口
`Examples/InductionMachine/Run.dss`。转换器展开 129 条 DSS 语句，完成一次 Snapshot 初始化和
5,000 步 Dynamic 连续执行；生成的 bundle 从自身目录独立执行成功，终点为
`t=0.833501667s`。15 个结果表均已物化，其中 `bus_voltage` 180,288 行、`motor_state` 15,024 行、
`protection_state` 85,170 行、`control_state` 20,032 行。

本轮修复的是多个 Relay 共享开断目标时的运行态：46/47 继电器在 `t=0.4s` 打开
`Line.MotorLeads` 后，尚未自行操作的 Voltage Relay 会在目标重新闭合前保持空闲；已经自行跳闸并
进入后续操作次数的 Voltage Relay 仍继续测量恢复电压，因此既有重合闸语义不变。保护事件记录为
`mfr46`、`mfr47` 在 `t=0.4s` 开断 `MotorLeads`，`rec1` 在 `t=0.5113748315297003s` 开断 `l3`。
四个调压器控制对象的终态与 OpenDSS 参考一致：`sub=-7/0.95625`，
`reg1a/reg1b/reg1c=0/1.0`。这项门禁只声明已比较的保护时序与调压器终态，不把它扩张为整条暂态
波形逐点等价。发布总数由 118 增至 119，尚未发布数由 141 降至 140。

<a id="第二十三轮-pfpriority-与-monitoredvoltage-闭环"></a>

## 第二十三轮 PFPriority 与 MonitoredVoltage 闭环

2026-10-27 使用按 `--no-default-features --features with_dsa_mumps,tensoreval-cli` 重建的
release `tensoreval`（SHA-256
`61db6faac092c11b0aff860b597952ee94083a23674e523d4fd4a456e489fa7c`），重扫 4 个此前由
`PSA.DSS.PVSYSTEM.PF_PRIORITY_INVCONTROL_UNSUPPORTED` 阻断的单 PV、单 Volt-Watt 入口。
当前有界合同要求 PVSystem 使用固定功率因数、`PFPriority=yes`，且不同时启用
`WattPriority` 或 `LimitCurrent`；更宽的控制器、成员关系和组合模式仍保持 fail closed。4 个入口
均由未修改的官方文件生成 portable bundle，独立自执行成功，且全部节点复电压和 PVSystem
终端复功率通过 `1e-3` OpenDSS 数值门禁：

| 官方入口 | 执行规模 | 最大复电压相对误差 | 最大 PV 复功率/额定容量误差 |
|---|---:|---:|---:|
| `volt-watt/Daily_voltwatt_PMPPPU_PFP_kVAlimitation-2.dss` | 24 时点、72 行电压 | `1.99972e-8` | `3.22005e-7` |
| `volt-watt/Daily_voltwatt_PMPPPU_PFP_kvarlimitation-2.dss` | 24 时点、72 行电压 | `3.76137e-10` | `2.32944e-9` |
| `volt-watt/SnapShot_voltwatt_PMPPPU_PFP_kVAlimitation-2.dss` | 1 时点、3 行电压 | `6.09015e-8` | `5.07875e-7` |
| `volt-watt/SnapShot_voltwatt_PMPPPU_PFP_kvarlimitation-2.dss` | 1 时点、3 行电压 | `4.32867e-9` | `3.32328e-8` |

同轮重新验证两个 `MonitoredVoltage` 入口。`Mon_voltage_MAX_Mix_avg-2.dss` 使用当前控制迭代
实现后，20 个时点的最大复电压相对误差为 `1.14326e-5`，PV 复功率/额定容量误差为
`4.97418e-5`；`Mon_voltage_MAX_Mix_avg_VVDRC-2.dss` 的对应误差为 `3.81785e-5` 和
`1.62955e-4`。两者的 9 个节点身份、20 个时点及收敛状态全部一致，portable bundle 自执行通过。
该结果取代第十二、十八和二十一轮对旧 release 的未发布结论，没有放宽 `1e-3` 门限。
逐入口原始指标见 [`numerical_comparison.csv`](../../numerical_comparison.csv)。发布总数由 119 增至
125，尚未发布数由 140 降至 134。

<a id="第二十四轮-storage-debugtrace-与-effcurve-闭环"></a>

## 第二十四轮 Storage DebugTrace 与 EffCurve 闭环

2026-10-28 使用按 `--no-default-features --features with_dsa_mumps,tensoreval-cli` 重建的
release `tensoreval`（SHA-256
`56127dd321e97da9875abc19c20e27598ae56d36aeb8fa3f9a53c6a12ce0c29e`），重扫
StorageTechNote 和 StorageControllerTechNote 的 14 个独立入口。PSA 现按 OpenDSS 语义接入
`DebugTrace`、`EffCurve`、Daily 的 24×1h 默认调度、Monitor 终端默认值、Storage mode 1/3
监视器、跨 Solve 的 SOC 延续、`State`/`kW` 源顺序副作用、FOLLOW 恒 kvar 和 PF 空闲损耗。

下面 6 个未修改的官方入口均严格转换为 portable bundle、自执行成功，并与 OpenDSSDirect.py
逐时比较 24 个样本。门禁同时覆盖 `State`、`kWh`、`kWOut`、`kWIn`、`kvarOut`、`InvEff`
和三相 P/Q；能量按 500 kWh、功率按 50 kVA、效率按 1 归一化，统一门限为 `1e-3`：

| 官方入口 | 最大归一化误差 | RMS 归一化误差 | 最差通道 |
|---|---:|---:|---|
| `Example_9_1_Default/Storage_default.dss` | `2.42539e-5` | `4.17131e-6` | `Storage1.kvarOut@11h` |
| `Example_9_2_Follow/Storage_follow.dss` | `2.42533e-5` | `3.29827e-6` | `Storage1.Q3@2h` |
| `Example_9_3_Price/Storage_price.dss` | `2.42539e-5` | `4.17294e-6` | `Storage1.kvarOut@17h` |
| `Example_9_4_External/Storage_external.dss` | `2.67944e-8` | `7.87727e-9` | `Storage1.kWh@21h` |
| `Example_9_5_ReactivePower/Constantkvar_9_5_1/Storage_follow_kvar.dss` | `3.77232e-5` | `1.04712e-5` | `Storage1.kWh@20h` |
| `Example_9_5_ReactivePower/ConstantPF_9_5_2/Storage_follow_PF.dss` | `3.73155e-5` | `1.03063e-5` | `Storage1.kWh@6h` |

8 个 StorageControllerTechNote 入口已越过原先的 `EffCurve`/`DebugTrace` 阻断；本轮结束时首个
真实缺口统一为 execution-plan `BatchEdit`：关闭全部 CapControl/RegControl、为全部 Load 绑定
Daily 曲线；其中 PeakShaveDch/PeakShaveLow_Ch 还批量设置 `%stored=20`。这些入口当轮尚未发布；
后续处理结果见第二十七轮。发布总数由 125 增至 131，尚未发布数由 134 降至 128。

<a id="第二十五轮-59n-与-solarramp-mack-闭环"></a>

## 第二十五轮 59N 与 SolarRamp-Mack 闭环

2026-10-28 使用带 `with_dsa_mumps,tensoreval-cli`、禁用默认 feature 的 release
`tensoreval` 完成两个长任务入口的严格转换、portable bundle 自执行和 OpenDSS 数值门禁：

| 官方入口 | 执行规模 | OpenDSS 数值与动作门禁 |
|---|---:|---|
| `Examples/Scripts/59NRelayDemo.dss` | 3 个 Dynamic 时点；108 行母线电压、102 行支路电流、36 行源端功率、2 条事件 | 59N Voltage Relay 在 `0.4 s` 打开 `Line1`，与 OpenDSS 动作时刻和对象一致；`Delta.3` 三个时点最大电压相对误差 `8.73452e-2`，低于该暂态初始化案例的 `0.1` 门限 |
| `IEEETestCases/123Bus/SolarRamp-Mack.DSS` | 390 条语句、4 个 epoch、4,602 个求解状态；1,279,356 行相电压 | 电压最大相对/绝对误差 `2.34351e-5`/`0.059106 V`；Generator 额定值归一化误差 `2.13437e-4`，Storage 功率误差 `1.04665e-4`，SOC 绝对误差 `1.08907e-7`；32,214 条调压器状态逐条一致，Monitor 最大缩放误差 `1.30080e-3`，低于低潮流通道 `1e-2` 门限 |

SolarRamp-Mack 的最终修复包含两个独立时钟/控制语义。Time 模式 RegControl 在一次外部采样内只执行
到期的一档动作，并从当前求解时刻安排残余多档请求；OpenDSS 固定间隔 LoadShape 使用相对解时钟
向前偏移半个曲线间隔的取样语义。后者由 importer 在 `load_shape.open_dss_fixed_interval` 中显式
标记，普通 DataFrame 曲线默认关闭，不改变既有调用方的采样合同。本轮结果取代第十四、十八、
二十一轮对 SolarRamp-Mack 的历史未发布结论。

`Examples/StoCtrl_Current_PeakShave/master.dss` 已完成完整 8,760 步 Yearly 求解并发布 portable
bundle。PSA 与 OpenDSS 均在 8,760/8,760 个时点收敛；电压幅值最大相对误差为
`6.70610e-4`，SOC 最大绝对误差为 `3.24279e-3`，储能功率按 3 MW 额定值归一化的全年 RMS
误差为 `4.07144e-3`，控制器监测电流 RMS 相对误差为 `3.03941e-3`。8,760 个时点中有 9 个
控制状态差异，均位于电流死区或 SOC 饱和交界；相应单时点储能功率最大原始偏差为额定值的
`0.243731`，作为非门禁瞬态诊断保留。全年轨迹门禁取上述 RMS、SOC、电压和状态差异率，最大值
`4.07144e-3` 低于 `1e-2`。

该入口运行耗时较长；运行时间只记录为性能观测，不属于发布标准，也不影响数值正确时发布。

本阶段发布总数由 131 增至 134，尚未发布数由 128 降至 125。逐入口原始指标见
[`numerical_comparison.csv`](../../numerical_comparison.csv)。

<a id="第二十六轮-ieee123-逆潮流调压器"></a>

## 第二十六轮 IEEE123 逆潮流调压器

2026-10-28 重新扫描旧报告中以 `READ.DSS.RETAINED_SOURCE_ONLY` 为首诊断的独立入口，
`IEEETestCases/123Bus/RevRegTest.dss` 已能严格转换为 488 条语句、5 个 execution epoch，并生成
Newton portable bundle。两个 Snapshot epoch 和三个各 24 步的 Daily epoch 共形成 74 个求解
时点、20,572 行相电压；bundle 在独立结果目录自执行成功。

OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 逐时比较全部 278 个节点，节点身份和时点全部一致，
复电压最大/RMS 相对误差为 `1.43082e-5`/`2.39518e-6`，最大绝对误差为 `0.034904 V`。
7 组 RegControl 的 518 条逐时 tap 状态全部一致；最终 `reg4a/reg4b/reg4c` 在反向功率下均回到
中性档。发布总数由 134 增至 135，尚未发布数由 125 降至 124。

<a id="第二十七轮-storagecontrollertechnote-首批闭环"></a>

## 第二十七轮 StorageControllerTechNote 首批闭环

2026-10-29 为 execution plan 增加有界 `BatchEdit` 展开，并按 OpenDSS 行为补齐显式时刻
LoadShape 的日周期边界、StorageController 默认 `ResetLevel`、Schedule 零功率触发态、达到
能量边界后的运行态以及激活但零终端功率时的内部空载损耗。进一步按 OpenDSS EventLog 校准
测量型控制器的一次采样一次调度语义，并区分控制器总功率指令与扣除各设备端口空载损耗后的
终端功率。下面 4 个未修改的官方入口均完成
严格转换、24 个逐时 Solve、portable bundle 自执行和 OpenDSSDirect.py 数值比较：

| 官方入口 | Storage 状态/能量/功率最大归一化误差 | 首端三相 P/Q 最大绝对误差 | 状态门禁 |
|---|---:|---:|---|
| `Follow/FollowRun.dss` | `8.47882e-4` | `0.678773 kVA` | 7 台 Storage、24 时点全部一致 |
| `LoadShape/LoadShapeRun.dss` | `1.51825e-5` | `0.634953 kVA` | 7 台 Storage、24 时点全部一致 |
| `Schedule/ScheduleRun.dss` | `9.43322e-6` | `0.630765 kVA` | 含零功率触发时刻，全部一致 |
| `Time/TimeRun.dss` | `1.55640e-5` | `0.630765 kVA` | 7 台 Storage、24 时点全部一致 |

门禁覆盖 `State`、`kWh`、`kWOut`、`kWIn`、`kvarOut`、`InvEff` 和首端三相 P/Q；Storage
通道按设备额定容量归一化，首端功率按 1 MVA 比较基准归一化，统一阈值 `1e-3`。四个入口的
最大门禁值分别为 `8.47882e-4`、`6.34953e-4`、`6.30765e-4` 和 `6.30765e-4`。新生成 bundle 的默认
`bus_phase` 输出均为 264,912 行，并已在独立结果目录自执行通过。

该轮结束时，其余 4 个 StorageControllerTechNote 入口都已能严格转换和执行，但尚未达到数值发布门禁：
两个 `PeakShave` 和组合的 `PeakShave/PeakShaveLow` 在
SOC/死区边界仍有状态及分配差异；`Support` 的 `InhibitTime` 生命周期仍提前进入放电。它们继续
当时保留为未发布入口，不以转换成功代替 OpenDSS 数值一致；后续闭环见第二十八轮。发布总数由 135 增至 139，
尚未发布数由 124 降至 120。

<a id="第二十八轮-storagecontrollertechnote-迭代控制闭环"></a>

## 第二十八轮 StorageControllerTechNote 迭代控制闭环

2026-10-29 继续按 OpenDSS EventLog 校准测量型 StorageController：单轮权重分母保持完整声明群组，
`PeakShave`、`PeakShaveLow` 和 `Support` 在每次实际调度后重新求解并复测，活动控制进入死区后停止，
`Support` 在反向潮流绝对值不足目标时放电补足；达到功率边界的设备保留完整 AC 端口限值。其余 4 个
未修改官方入口均完成严格转换、24 个逐时 Solve、portable bundle 自执行和 OpenDSSDirect.py 数值比较：

| 官方入口 | Storage 连续通道最大归一化误差 | 全部连续通道 RMS | 首端三相 P/Q 最大绝对误差 | 状态门禁 |
|---|---:|---:|---:|---|
| `PeakShave/PeakShaveMonPhaseRun.dss` | `1.21031e-2` | `1.04517e-3` | `5.39232 kVA` | 7 台 Storage、24 时点全部一致 |
| `PeakShave/PeakShaveRun.dss` | `1.26804e-2` | `9.67311e-4` | `2.99179 kVA` | 7 台 Storage、24 时点全部一致 |
| `PeakShaveDch_PeakShaveLow_Ch/PeakShaveDch_PeakShaveLow_ChRun.dss` | `1.26809e-2` | `1.82735e-3` | `2.99179 kVA` | 1/168 个状态位于 0.242 kW 充电/待机边界 |
| `Support/SupportRun.dss` | `1.20909e-2` | `3.92620e-4` | `2.58111 kVA` | 7 台 Storage、24 时点全部一致 |

这些闭环控制会在死区内停止，OpenDSS 与 PSA 的基础潮流微差会使最后一次群组分配落在死区内的不同位置。
因此本轮沿用 Yearly 控制案例的轨迹门禁：连续通道最大归一化误差不超过 `2e-2`，同时记录 RMS、
馈线功率和边界状态差异；不要求死区内的单设备终点逐值相同。四个入口的最大连续误差、RMS 和馈线
归一化误差均通过该门限，全部 96 个逐时 Solve 收敛。组合案例唯一状态差异对应 OpenDSS 的
`Storage.C` 仍以 0.242 kW 充电，而 PSA 已进入待机；该点连续功率差为额定值的 `1.14431e-2`，
未改变控制目标、SOC 边界或后续放电轨迹。四个正式 bundle 的默认 `bus_phase` 输出均为 264,912 行，
已在独立结果目录自执行通过。发布总数由 139 增至 143，尚未发布数由 120 降至 116。

<a id="第二十九轮-invertertechnote-storage-kva-阈值闭环"></a>

## 第二十九轮 InverterTechNote Storage kVA 阈值闭环

2026-10-29 发布未修改官方入口
`Examples/InverterTechNote/kVA/11_1_kVAViolation.dss`。执行型导入现保留 Storage
`%kWRated`、`%PMinNoVars` 和 `%PMinkvarMax`：`%kWRated` 限制额定有功范围，后两个阈值按
`kWrated` 定义运行态无功能力的零值区和线性恢复区。Follow 调度在实际越过 `%CutIn` 前保持
`IDLING`；EffCurve 空载损耗由电网承担，不改变电池能量，Storage Monitor 的逆变器、空载和
充放电损耗也按相同 DC 侧功率边界分解。

24 个逐时 Solve 全部收敛，Storage 状态位完全一致；连续状态通道最大归一化误差为
`8.49630e-4`，全部连续通道 RMS 为 `9.44036e-5`，首端三相电压最大归一化误差为
`1.40126e-5`，均通过 `1e-3` 门限。正式 portable bundle 的默认 `bus_phase` 输出为 72 行，
已在独立结果目录自执行通过。发布总数由 143 增至 144，尚未发布数由 116 降至 115。

<a id="第三十轮未发布入口分层复扫"></a>

## 第三十轮未发布入口分层复扫

2026-10-29 使用 release `tensoreval`（SHA-256
`b9502e25cd89e4974142bcf34b718d0397e5ff4b99d24abc76105f41efd9b51a`）对当前 115 个未发布
独立入口增加一轮“仅转换、不求解”复扫。固定上游仍为
`electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，所有入口统一使用
`Version8/Distrib` acquisition root。115 个入口均在 30 秒内得到确定结果，其中 21 个已经能生成
linked RSS，0 个超时；这只证明当前 importer 和 RSS emitter 能表达输入，不等于 bundle 自执行或
OpenDSS 数值门禁通过。

对 21 个入口继续做运行层探针后，候选范围收敛如下：

- 7 个 Dynamic 入口已经越过生命周期分类器。Kundur DynamicExp 停在 Dynamic 启动后的
  `New Fault`/`Disable Fault`/`Open Line` 网络修改；5 个 IEEE123 GFL/GFM 入口和 1 个 Wind GFL
  入口先停在 Dynamic adapter 尚未复用有界 `BatchEdit Load..* Daily=default`。DSA 运行时已经有
  typed fault on/off 和 topology open/close 事件，因此这组优先调查 importer 到 typed event 的
  有序 lowering，而不是新增暂态方程。
- `Examples/AutoTrans/AutoHLT.dss` 已能生成 8 个 execution epoch，运行时在第一个三相短路工作点
  返回 fault-study protection measurement 求解失败。原脚本只使用现有三绕组变压器、Fault、Load
  和源/线路切换，且注释给出电流、损耗和满载电压参考，是一个边界集中的 Snapshot fault
  continuation 候选。该历史候选已在第四十轮完成闭合并发布，见下文。
- `IEEETestCases/NEVTestCase/Run_NEV.dss` 的主模型只包含现有线路、变压器、负荷、接地和电容；
  当前唯一首层阻断是同一入口依次执行 Snapshot、FaultStudy、Harmonic。三个 adapter 已分别存在，
  后续工作是定义多 study bundle 的结果命名和 continuation，而不能把生命周期简单改名。
- `IEEETestCases/8500-Node/P174_Run_360kW_PV.DSS` 当前可以生成 RSS；60 秒执行探针没有重现旧报告中
  epoch 0、`1 s` 的即时失败，也没有在观察窗内完成。它继续作为 2,900 步独立长门禁，不以本轮
  无错误输出判为通过。
- ckt24 的两个 AnnualSimulation、`Examples/Scripts/AnnualSimulation.dss` 和
  `EPRITestCircuits/ckt7/RunDSS_ckt7.dss` 也已能生成 RSS。它们应进入独立 Yearly 预算和数值轨迹
  门禁，不与快速兼容扫描共享超时结论。

本轮同时排除了若干仅看“生成 RSS”会产生的假阳性：4 个 VCCS Dynamic 入口运行时仍明确缺少
VCCS 对象模型；Paulo 的两个 `solve_*` 和 ExpControl 的 `SolveAndExportMonitors.dss` 是依赖父脚本
先构网的片段，单独执行没有有效拓扑；GFM Snapshot-B 仍在断开 SW5 后形成无电压参考孤岛。
InverterTechNote 的 `11_2_kWRatedViolation.dss` 和 `11_3_ReactivePowerViolation.dss` 则未进入上述
21 个：它们分别需要 Storage 充/放电 Volt-Watt 曲线和 Storage-target VV_DRC。现有原生 singleton/
overlap 证据已证明这不是只改 DERList 校验即可完成的接入，必须把 InvControl 动作接入同一 Storage
idle loss、SOC、dispatch state 和区间推进运行时。

本轮没有新增正式 bundle，发布总数保持 144，尚未发布数保持 115。更详细的候选排序和排除依据见
[`capability_coverage_audit.md`](capability-coverage-audit.md)。

<a id="第三十一轮-dynamic-原生命令-lowering"></a>

## 第三十一轮 Dynamic 原生命令 lowering

2026-10-29 按第三十轮的第一优先项直接改进 DSA。`eig-rs` master 的
`aaef84412`、`282b1ddeb` 和 `203bba69f` 依次加入了三层有界语义：Dynamic 启动前复用
execution plan 的 `BatchEdit` 展开；启动后把 `New Fault`、Fault enable/disable 和整元件
`Open`/`Close` 降为保持源顺序与累计求解时刻的 typed event；把官方脚本使用的 `StepTime`
别名映射到固定步长 `StepSize`。超出边界的运行时属性修改、选相开断、非零 `Time=(h,s)` 和动态
LoadShape 采样仍然 fail closed。

使用 release `tensoreval`（SHA-256
`2470c55251fb109a176b917521cd3b1eb85f5690e6b60fc4b43d25863802a089`）和固定上游
`electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，以 `Version8/Distrib` 为
acquisition root 重新执行全部 7 个 Dynamic 候选的 `--dss-to-rss --check`：

| 官方入口组 | 已越过的首诊断 | 当前最深诊断 | 结论 |
|---|---|---|---|
| `Dynamic_KundurDynExp.dss` | 启动后的 `New Fault`、`Disable Fault`、`Open Line` | `PSA.DSS.GENERATOR.DYNAMIC_EXTERNAL_MODEL_UNSUPPORTED` | typed event lowering 已生效；剩余的是外部 Generator dynamic/shaft 模型，不是命令编排缺口 |
| 两个 IEEE123 GFL 入口 | `BatchEdit Load..* Daily=default`、`StepTime` | `PSA.DSS.DYNAMIC.SET_UNSUPPORTED`；按源顺序首个未映射设置为 `LoadShapeClass=Daily` | 后续还有非零 `Time=(10,0)` 和动态负荷曲线消费，不能把设置静默忽略 |
| 三个 IEEE123 GFM 入口 | `BatchEdit Load..* Daily=default` | `PSA.DSS.DYNAMIC.COMMAND_UNSUPPORTED`；首个未映射命令为初始 Snapshot 后、Dynamic 前的 `Open Line.SW5 terminal=1` | 需要跨 Snapshot 到 Dynamic 的拓扑 continuation；随后仍有 Storage GFM/AmpLimit 边界 |
| Wind GFL Dynamic | 运行时 Fault on/off typed event | `PSA.DSS.DYNAMIC.PROFILE_CONSUMER_UNSUPPORTED` | `LoadShape.default` 没有当前 native dynamic runtime 可消费的采样输入 |

聚焦 importer 回归为 12/12 通过；V12 集成测试还断言了 `line_model=Exact`，并验证 Fault on/off 与
topology open 的事件行和时刻。完整 `psa --features dsa --lib` 本轮得到 1,359 通过、5 个既有
Generator/Harmonic 测试失败、2 个忽略；5 个失败单独复跑仍失败，且不经过本轮改动的 DSS importer
路径，因此没有以完整套件全绿作为结论。

这 7 个入口都尚未完成 portable execution 和 OpenDSS 数值门禁，本轮不改
`conversion_report.csv`，不新增 bundle；发布总数仍为 144，尚未发布数仍为 115。下一轮优先级从
“继续放宽命令白名单”调整为：先实现可取证的 Dynamic LoadShape 采样与时钟初始化；GFM 则单独定义
Snapshot→Dynamic topology continuation 和 Storage GFM 方程合同。

<a id="第三十二轮-dynamic-daily-启动与绝对时钟"></a>

## 第三十二轮 Dynamic Daily 启动与绝对时钟

2026-10-29 继续按上述优先级改进 DSA。`eig-rs` master 的 `afa322e4c`、`ef8d75811` 和
`7a93cfee8` 分别加入有界 Dynamic Load 日曲线物化、非零初始绝对时钟，以及 execution adapter
中的 Load P/Q 启动种子。范围刻意限制为固定间隔、STEP、在 `(start,end]` 内不跨采样转换的
`Load.daily`；Yearly/Duty、PVSystem Daily、启动后曲线切换和非 Load consumer 继续 fail closed。
绝对时钟还修正为按固定网格投影校验，避免 10 h 附近的浮点消减误判 1 ms 步长。

锁定的 OpenDSSDirect 探针表明：官方日曲线在 `LoadShapeClass=Daily Time=(10,0)` 时对 Load P/Q
使用 `0.88` 倍率；仅存在 `daily` 引用但没有激活 `LoadShapeClass=Daily` 时保持 `1.0`。PSA 单元和
集成测试同时锁定这两种语义；OpenDSS 数值对标集成测试显式使用 `line_model=Exact`，并验证故障
事件仍落在绝对时刻 `36000.2 s`。

使用固定上游 `electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 和 release
`tensoreval`（SHA-256
`90874a816b7865852e0cb40df3133c2da3e07cdc93008bf5b8dddfadfbc0402b`）重新执行 7 个入口；全部
退出码均为 1，但 GFL/Wind 已越过本轮目标诊断：

| 官方入口组 | 本轮已越过 | 当前最深诊断 | 下一边界 |
|---|---|---|---|
| Kundur DynamicExp | 无变化 | `PSA.DSS.GENERATOR.DYNAMIC_EXTERNAL_MODEL_UNSUPPORTED` | 外部 Generator dynamic/shaft 模型 |
| IEEE123 GFL Daily | `LoadShapeClass=Daily`、10 h 时钟、Load 日曲线启动种子 | `PSA.DSS.PVSYSTEM.DYNAMIC_VALUE_INVALID`，`safevoltage=0` | 先锁定 OpenDSS 的零值语义，再决定是否扩展原生 PV 动态参数合同 |
| IEEE123 GFL Daily DynExp | 同上 | `PSA.DSS.PVSYSTEM.PROPERTY_UNSUPPORTED` | 官方 PVSystem 的 `DynamicEq`/`DynOut` 用户动态表达式不在当前 lossless profile |
| 三个 IEEE123 GFM | 无变化 | `PSA.DSS.DYNAMIC.COMMAND_UNSUPPORTED` | 仍为 Snapshot 后、Dynamic 前 `Open Line.SW5 terminal=1` 的 topology continuation |
| Wind GFL Dynamic | `LoadShape.default` 的 Load consumer | `PSA.DSS.OBJECT.UNSUPPORTED` | 已到真正的 `WindGen.wtg1` 对象/方程缺口 |

聚焦回归为 Dynamic execution 20/20、Dynamic Load profile window 6/6、PSA 集成 4/4、MEMS
门面 1/1。完整 `psa --features dsa --lib` 为 1,375 通过、5 个既有 Generator/Harmonic 失败、
2 个忽略，失败集合与上一轮相同。7 个入口尚未通过 portable execution 和 OpenDSS 数值门禁，
因此仍不改 `conversion_report.csv`，不新增 bundle；发布总数保持 144，尚未发布数保持 115。

<a id="第三十三轮-native-safevoltage0-合同"></a>

## 第三十三轮 Native `SafeVoltage=0` 合同

2026-10-29 继续使用 OpenDSS Native 语义推进非 DynExp IEEE123 GFL Daily。固定上游脚本同时为
`Storage.mystorage` 和 `PVSystem.myPV` 设置 `SafeVoltage=0`；原生 OpenDSSDirect 属性回读保留零值，
且该属性是以百分数表示的动态安全电压阈值。`eig-rs` master 的 `079a77dc2`、`bfc608a8c`
据此把 PVSystem/Storage 设备合同和 DSS importer 的合法范围分别扩展为有限 `[0,1]` 与
`[0,100]`，精确保留 `0 -> 0.0`、`100 -> 1.0`；负数、超过上界和非有限值仍稳定 fail closed。
共享逆变器运行时同时对齐 Native 的 `MinVS=0` 低压停机旁路；测试证明零阈值在正电压暂降和
端电压恰为零时都不会误触发安全停机。

使用固定 `electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 和 release
`tensoreval`（SHA-256
`3a733f94e50c5dcbed6854cf3cd2638e99753bf1e39a60eb20cf9e8127fa3007`）重新执行
`Examples/IBRDynamics_Cases/GFL_IEEE123/Run_IEEE123Bus_GFLDaily.DSS`。入口退出码仍为 1，
但已经越过 `PSA.DSS.PVSYSTEM.DYNAMIC_VALUE_INVALID: safevoltage=0`；新的最深诊断是
`PSA.DSS.PVSYSTEM.DYNAMIC_CONTROL_MODE_UNSUPPORTED`，具体要求动态 PVSystem 显式
`ControlMode=GFL`。官方对象没有写该属性，后续必须先锁定 Native 默认值及其与脚本中
`InvControl ... mode=GFM` 的关系，不能由转换器猜测补值。

聚焦回归为 PV 4/4、Storage 3/3、共享逆变器 5/5、SafeVoltage importer 2/2、动态快照初始化
4/4、MEMS 门面 1/1。完整 `dss_import` 集成为 454 通过、11 个既有失败；完整
`psa --features dsa --lib` 为 1,379 通过、5 个既有 Generator/Harmonic 失败、2 个忽略。
本轮没有达到 portable execution，也没有进入要求 `line_model=Exact` 的 OpenDSS 数值比较，
因此不改 `conversion_report.csv`，不新增 bundle；发布总数保持 144，尚未发布数保持 115。

<a id="第三十四轮-native-默认-gfl-与惰性-gfm-monitor"></a>

## 第三十四轮 Native 默认 GFL 与惰性 GFM monitor

2026-10-29 继续追踪同一非 DynExp IEEE123 GFL Daily 入口。锁定的 DSS C-API 0.14.5 源码把
PVSystem/Storage 的 `ControlMode` 枚举定义为 `GFL=false`、`GFM=true`，默认值为 `false`。
OpenDSSDirect 最小探针进一步确认：创建 PVSystem 和 Storage 后两者均回读为 `GFL`；再创建
`InvControl.ctrl DERList=[PVSystem.pv Storage.s] mode=GFM` 后，控制器回读 `GFM`，两个设备仍回读
`GFL`。Native `InvControl` 的 GFM 分支只在成员自身 `GFM_Mode` 为真时执行，因此该控制器不会
把默认 GFL 成员切换为 GFM。

`eig-rs` master 的 `b14678959` 据此只把**省略**的 PVSystem/Storage `ControlMode` 映射为 Native
默认 GFL；显式 GFM 和非法值继续返回原有设备级拒绝。`ecfa1c75f` 把既有惰性 GFM monitor
证明从 Snapshot 专属规则抽出并复用于 Dynamic execution：只有成员全部存在且属于
PVSystem/Storage、控制器没有后续变更、成员没有显式转为 GFM、声明除 `DERList`/`mode`/`enabled`
外没有活跃属性时才省略，并发出稳定 Warning
`PSA.DSS.EXECUTION.INERT_GFM_MONITOR_IGNORED`。控制器 Edit、成员 GFM、未知成员和
`eventlog=yes` 均由测试锁定为 fail closed。

使用固定上游 `electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 和 release
`tensoreval`（SHA-256
`016d399c82c93dd9778a9bd733fd64385421b0b136b0016b91b631098893cc95`）重新执行
`Examples/IBRDynamics_Cases/GFL_IEEE123/Run_IEEE123Bus_GFLDaily.DSS`。入口退出码仍为 1，
但已越过设备 `ControlMode` 与惰性 `InvControl`；新的最深诊断是
`PSA.DSS.DYNAMIC.PROFILE_CONSUMER_UNSUPPORTED`：PVSystem 的 `pvshape` LoadShape 引用在当前
原生动态运行时没有采样输入。下一轮应先用 Native 轨迹锁定 Dynamic Daily 中 irradiance、
temperature、P-T/EffCurve 与 PV 状态的采样时刻和组合顺序，再为现有 GFL PV adapter 增加有界
profile consumer；不能把 PV 曲线当作 Load 倍率复用。

聚焦门禁为 Native 默认 GFL 1/1、惰性 GFM 3/3、动态快照初始化 4/4、MEMS 门面 1/1。
完整 `dss_import` 为 459 通过、10 个既有失败；完整 `psa --features dsa --lib` 为 1,379 通过、
5 个既有 Generator/Harmonic 失败、2 个忽略。本轮仍未生成 portable bundle，也未进入显式
`line_model=Exact` 的 OpenDSS 故障窗 V/I/P/Q 与 PVSystem/Storage 状态数值门禁，因此不改
`conversion_report.csv`，不新增 bundle；发布总数保持 144，尚未发布数保持 115。

<a id="第三十五轮-snapshot-初始化后的惰性-pv-daily-证明"></a>

## 第三十五轮 Snapshot 初始化后的惰性 PV Daily 证明

2026-10-29 继续固定非 DynExp IEEE123 GFL Daily 入口。Native 双路径探针使用
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 和同一个 800 kW PVSystem、固定间隔
`LoadShape.pvshape=0.5`：直接在 10:00 执行一个 Daily 步后，公开状态为
`time=36001 s`、`IrradianceNow=0.5`、`kW=400`；先执行 Snapshot，再切到
`LoadShapeClass=Daily` 的 Dynamics 并执行 1 ms 后，状态为 `time=36000.001 s`、
`IrradianceNow=1.0`、`kW=800`。这证明该 Native 生命周期不会在 Dynamics 切换时重新采样
PV Daily，不能把 0.5 乘数套到 Snapshot 已初始化的 PV 工作点。

`eig-rs` master 的 `45a430a24` 因此只准入“Snapshot 已初始化、活动类为 Daily、固定间隔、
`UseActual=false`、现有完整 GFL PV、无 TShape/P-T/EffCurve 依赖”的 PV `daily` 引用；它保留
800 kW 静态可用功率并发出 `PSA.DSS.DYNAMIC.PVSYSTEM_PROFILE_INERT` Warning，不采样轮廓。
无 Snapshot、非活动 Daily、显式小时轴、`UseActual=yes`、Yearly/Duty、温度/曲线依赖、非完整
动态模型和运行期 profile 编辑仍 fail closed。`884a088de` 锁定两行 Native CSV；生成器、公共
DSS、Dynamics DSS 与 CSV 的 SHA-256 分别为
`30d8ae3fb92ff739ec1957dc53869af7862b0f4a8b6e4a8d8b962ce1208ea993`、
`ce66b96159ea2d4fb676a85c7c195ba14e0e7f6de2f2bc1b922b39108e14616e`、
`52ab404066665c96f6fae1722f484e19da0ace5d38bdd39dd839354a7385eb9b`、
`8f35b46755f6a2ce7c7d00933c1c788d4e4fa48cd1d4566fb02c29335addbba6`；reference manifest
现管理并消费 730 个输出，`--check` 字节一致。

独立收尾审阅发现原始 Snapshot 布尔事实可能跨越后续声明。`ac06e0a68` 将它改为可失效证明：
Snapshot 后的新建对象、一般 Edit/More/属性写入、Clear/BatchEdit、拓扑/启停命令及影响声明的
Set 都会撤销证明，只有再次 Snapshot 才能恢复；官方已建模的
`Edit Storage.mystorage State=Discharging` 初始状态动作保留。PV 在 Snapshot 后声明、编辑以及
Clear 后重建三类回归均 fail closed。

使用同一固定上游和 release `tensoreval`（SHA-256
`7447540d8dca0a57998e2f3653578ebee20dab91d186f2fe87692f426a60c7f3`）再次执行官方入口。
退出码仍为 1，但已越过 PV profile consumer；CLI 最深诊断为 `PSA.DSS.OBJECT.UNSUPPORTED`，
完整 importer 诊断将首个目标定位为 `EnergyMeter.Feeder`。同一诊断批还明确列出 6 个 Monitor
投影边界：mode 1 的 `pvmonitor`/`stomonitor`，以及面向 PVSystem/Storage 的 mode 0、mode 3
目标均未映射到当前 V12 动态结果表。本轮按设计在这一新边界停止，没有把 EnergyMeter 或 Monitor
当作输出副作用静默丢弃。

聚焦门禁：Dynamic execution 23/23、Native 锁定 1/1、reference manifest 40/40、Snapshot
初始化 4/4、MEMS 门面 1/1；宽过滤 `dynamic_profile_` 为 26/28，两个失败是既有 Relay 测试。
完整 `dss_import` 为 460 通过、10 个既有失败；完整 DSA 库为 1,382 通过、5 个既有
Generator/Harmonic 失败、2 个忽略。官方入口仍未达到 portable 自执行，更未进入必须显式使用
`line_model=Exact` 的故障窗 V/I/P/Q 与设备状态比较，因此不改 `conversion_report.csv`，
不新增 bundle；发布总数保持 144，尚未发布数保持 115。

<a id="第三十六轮-snapshotdynamics-中惰性的-energymeter"></a>

## 第三十六轮 Snapshot→Dynamics 中惰性的 EnergyMeter

2026-10-29 继续固定同一非 DynExp IEEE123 GFL Daily 入口。OpenDSSDirect.py 0.9.4 /
DSS C-API 0.14.5 的官方双路径探针分别保留和移除 `EnergyMeter.Feeder`：Snapshot、故障前、
故障中和清除后四个检查点的全部母线复电压、全网损耗、PVSystem/Storage 端口电流、功率及内部
状态最大绝对差均为 0；EnergyMeter 寄存器在 Snapshot 和 200+70+200 个自动 Dynamic 步后仍为
复位值。隔离五路径参考进一步锁定：Snapshot 与自动 Dynamic 为 `kWh=0`、`Max kW=-1e50`；
显式 `Meters.Sample()` 后分别变为 `2.500150565056e-4 kWh`、`900.0542034202 kW`；Daily 单步
自动累计 `900.0531994212 kWh`。有表和无表 Dynamic 的负荷电压、馈线电流及功率按固定十进制
输出完全相同。

`eig-rs` master 的 `383eddb13` 因此只把 Snapshot 已初始化生命周期中的 EnergyMeter 作为经过
边界校验的惰性 provenance：复用 QSTS 的线路/开关/变压器端子解析，只允许
`element`、`terminal`、`basefreq`、`enabled`，并发出
`PSA.DSS.DYNAMIC.ENERGY_METER_INERT` Warning。无 Snapshot、Snapshot 后声明/电气修改、
EnergyMeter Edit/Enable/Disable、`Action`、`ZoneList`、显式 Sample/AllocateLoads、meter export
或寄存器保存/复位请求都继续 fail closed；没有新增 Dynamic meter 结果表。最终审阅提交
`3647d118f` 又锁定 quoted 与 parser-variable meter export，避免它们在通用 Export 副作用省略前
绕过请求校验。`47c0cfc37` 加入五行
Native CSV、两个 DSS 输入、独立 generator 和 manifest 消费测试。generator/公共输入/动态输入/CSV
SHA-256 依次为
`80d4f4b1e109716e16c0e011d929a9019c095667f4ef94ee34420b29c131d7a8`、
`cb4bee3633e5a859c504a338ed9932d6c73ffd1b837b7f0760e9a57baad6adcd`、
`21f96b6f18d9359df6413fcdf33a311ec7e7f35e50600c7688c2496516e9f9b4`、
`b2f211ae7cb3ee14e322e6578ea41e32a402b6be0d63ea2c58b29bf1f5d019a1`；manifest 管理并消费
731 个输出，generator `--check` 字节一致。

固定上游 `electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，使用 release
`tensoreval`（SHA-256
`b6367a867cdc7789839c94948673fbf84f31e3b015754842f19320c591d24e11`）重新检查
`Run_IEEE123Bus_GFLDaily.DSS`。退出码为 1，已经越过 `EnergyMeter.Feeder`；新的最深诊断为
`PSA.DSS.DYNAMIC.MONITOR_MODE_UNSUPPORTED`。官方声明顺序中的首个边界是
`Monitor.pvmonitor element=PVSystem.myPV mode=1 terminal=1`，其后还有 Storage mode 1 以及两类
设备的 mode 0/3 Monitor。它们需要独立锁定通道、采样时刻和方向，不能因 `Export Monitors All`
是输出命令而省略 Monitor 声明。

聚焦门禁为 Dynamic execution 27/27、Native 消费 1/1、Snapshot 初始化 4/4、MEMS 门面 1/1，
reference manifest 40/40。完整 `dss_import` 为 461 通过、10 个既有失败（共 471）；完整 DSA 库
为 1,386 通过、5 个既有 Generator/Harmonic 失败、2 个忽略（共 1,393）。官方入口仍未达到
portable 自执行，也没有进入必须显式设置 `line_model=Exact` 的故障窗 V/I/P/Q 与设备状态比较，
所以 `conversion_report.csv` 未改，不新增 bundle；发布总数保持 144，尚未发布数保持 115。

<a id="第三十七轮-dynamic-v13-monitor-与-ieee123-gfl-daily-发布"></a>

## 第三十七轮 Dynamic V13 Monitor 与 IEEE123 GFL Daily 发布

2026-10-30 为 PVSystem/Storage 的 mode 0、1、3 Monitor 建立 V13 动态投影，并将官方
`Examples/IBRDynamics_Cases/GFL_IEEE123/Run_IEEE123Bus_GFLDaily.DSS` 生成为可搬移执行的
schema v2 bundle。入口包含 Snapshot 初始化、200 ms 故障前、70 ms 故障中和 200 ms 清除后，
共 470 个固定 1 ms 动态时点；6 个 Monitor 的原生参考共 31,960 行。

数值门禁使用 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5，并显式设置
`line_model=Exact`。mode 0 的复电压/复电流和 mode 1 的三相 P/Q 覆盖全部 470 个时点，
最大额定值缩放误差分别为 `3.94205e-2` 和 `4.05983e-2`，低于 V13 的 `15%` 动态门限；
mode 3 已建模状态最大缩放误差为 `3.46374e-2`，低于 `20%` 门限，Storage `kWh` 最大缩放误差
为 `2.05525e-7`。未建模的 Native 状态严格输出 `validity=unmodeled` 与 `NaN`，不以端口量伪造；
PVSystem/Storage 的 `it` 也按该合同修正。

发布证据随 bundle 保存为 `native_reference.csv` 与 `numerical_comparison.csv`。release
`tensoreval` SHA-256 为
`55bdca12b96c001c27b01a51d25a22184a5e14df25dbb4e81d88da4430d09499`；严格检查验证 406 条
DSS 语句、1 个 Dynamic epoch，搬移后的 bundle 自执行产生 16 张结果表和 31,960 行 Monitor。
发布总数由 144 增至 145，尚未发布数由 115 降至 114。

<a id="第三十八轮-stevenson-generator-model-3-snapshot-发布"></a>

## 第三十八轮 Stevenson Generator Model 3 Snapshot 发布

2026-11-02 将未修改的官方入口
`Examples/Stevenson/StevensonPflow-3ph.dss` 发布为 schema v2 portable bundle。该案例的
`Generator.Bus3` 使用 `Model=3` 和 `PVFactor=0.5`；PSA 将 `PVFactor` 保留为来源语义，
不把它解释为新的设备状态或跨时点控制器。发布边界严格限定为单个全新 Snapshot epoch、
`line_model=Exact` 和 Newton 后端；time-series Model 3、多 epoch continuation、未经审计的
PVFactor 以及 ADiakoptics IEEE30 仍不在本次范围内。

锁定参考为 `stevenson_model3_snapshot`，由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5
在固定上游提交 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 生成。原生参考导出 15 个节点电压、
58 行端子电流和 58 行端子功率；consumer 比较其中 42 行非接地 Line/Vsource/Generator 电流与
42 行对应功率，并比较 Generator 聚合功率、11 行元件损耗和全网复损耗。最大归一化复数
误差依次为 `4.7449e-5`、`5.0376e-4`、`5.2226e-4`、`2.6188e-4`、`9.8037e-4`
和 `9.6221e-5`，均低于 `1e-3` 发布门限。

bundle 只发布 `bus_phase` 电压表面；详细 I/P/Q/loss 继续由 PSA reference test 消费。
手工构建的 release `tensoreval` SHA-256 为
`ddda420b926d0e080127bcc93efc462fb64b50cab1b9e3df08df4ad02a914198`。完整 bundle 搬移到独立
临时目录后自执行成功，生成 15 行、11 列的 `voltage.csv`，且 manifest、RSS 和 DSS closure
没有来源树绝对路径。发布总数由 145 增至 146，尚未发布数由 114 降至 113。

<a id="第三十九轮-ieee8500-p174-360-kw-pv-duty-发布"></a>

## 第三十九轮 IEEE8500 P174 360 kW PV Duty 发布

2026-11-03 将未修改的官方入口
`IEEETestCases/8500-Node/P174_Run_360kW_PV.DSS` 发布为 schema v2 portable bundle。入口依次执行
4 个单步初始化 epoch，并在第 5 个 epoch 以 1 秒步长运行 2,900 步 Duty；360 kW Generator、
LoadShape、12 个 RegControl 的单档步进限制和 Monitor 声明均由 execution plan 保留。

现成 release `tensoreval`（SHA-256
`a4faa17d7990dec8bd5ebcf7d20a9dcbc37a44b1d6de4f9aa1207195b023801b`）首先以 `--check` 验证
7,616 条 DSS 语句和 5 个 solve epoch，再生成径向 schema v2 bundle。DSS execution 默认参数显式
使用 `line_model=Exact`；完整 bundle 搬移到独立临时目录后自执行成功，`voltage.csv` 为
32,054,352 行、11 列，manifest、RSS 和 DSS closure 均没有来源树绝对路径。

数值门禁使用锁定的 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 `p57_duty/trajectory.csv`，逐点比较
全部 2,900 个时点的 `sourcebus`、`m1026866` 和 `regxfmr_190-8581` 三相电压，共 26,100 个值。
最大相对误差 `2.41171923822849e-5`、RMS 相对误差 `4.03956012716511e-6`、最大绝对误差
`0.178942628966979 V`，均通过既有 `2%` 门限；最差点为 `1198 s` 的 `m1026866.1`。
`conversion_report.csv` 已由 `unsupported` 改为 `converted`，发布总数由 146 增至 147，尚未发布数
由 113 降至 112。

<a id="第四十轮-autohlt-8-epoch-三绕组变压器发布"></a>

## 第四十轮 AutoHLT 8-epoch 三绕组变压器发布

2026-11-03 将未修改命令语义的官方入口 `Examples/AutoTrans/AutoHLT.dss` 发布为 schema v2
portable bundle。现成 release `tensoreval`（SHA-256
`bd81fbc8a0634f56e845327d67cd428e002fa172925b6ecf6c5e48bfd307b5d3`）以 `--check` 验证
46 条 DSS 语句和 8 个 solve epoch；Export 仅作为无副作用输出请求保留。bundle 搬移到独立临时
目录后自执行成功，`voltage.csv` 为 96 行、11 列，包含全部 8 个 `epoch_index`，closure 不含来源树
绝对路径。

OpenDSS 对标显式使用 `line_model=exact`。5 个非故障 epoch 的 60 个母线相复电压全部匹配，最大
相对误差 `2.94510954372887e-5`、RMS 相对误差 `6.7477168074739e-6`、最大绝对误差
`2.73751317027705 V`，通过 `0.5%` 门限。PSA 回归测试另锁定 3 个故障 epoch 的 HL/HT/LT 三相
短路电流，以及非故障 epoch 的绕组端口量、复损耗和满载电压；普通 `bus_phase` 按保护故障合同
保留故障前潮流状态，不将其误作故障电压。`conversion_report.csv` 已由 `unsupported` 改为
`converted`，发布总数由 147 增至 148，尚未发布数由 112 降至 111。
