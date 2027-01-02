# OpenDSS 兼容矩阵

本页描述 PSA/OpenDSS 的对象与分析边界；各工具再按自己的执行入口和能力集准入。选择工具见[总索引](README.md)，具体命令分别见 [tensoreval](tensoreval.md)、[HIL](tensoreval-hil.md)和[HELICS](tensoreval-helics.md)。

本矩阵描述“DSS 文本 → PSA DataFrame → `ds_*` 分析”的当前公开路径。它不表示完整的
OpenDSS 语言兼容。状态含义如下：

- **直接**：`import_dss` 的 `StaticPowerFlow` profile 能生成对应网络表；
- **有界**：只支持代码中明确校验和转换的属性/模式，超出范围会 fail-closed；
- **显式表**：RSS/调用方必须构造额外 DataFrame；
- **未公开**：PSA 内部可能已有结构，但 RSDss 当前没有对应导入或执行入口。

## 1. 对象族

| OpenDSS 对象 | RSS/PSA 表 | 状态 | 当前边界 |
|---|---|---|---|
| `Circuit` / 隐式 `Vsource.source` | `voltage_source`, `para` | 直接/有界 | 基频和受支持的源参数会转换；不可表示的源阻抗或属性报错 |
| `Vsource` | `voltage_source` | 有界 | 电压、相角、连接和已建模的源阻抗语义；不能假定与 OpenDSS 所有短路容量模型等价 |
| `Isource` | `current_source` | 有界 | 支持幅值、相角、频率、scan type 和 spectrum 的已声明子集 |
| `VCCS` | `current_source.model=voltage_controlled` | 有界 | 稳态一相或三相额定换算及各相电压方向；可选 `rms_dynamics` 选择有界 RMS 动态，一相跟随本相、三相跟随正序，真实六状态与 Monitor 0/1/3；HWPLL/HWPLL3 原始完整轨迹固定 `1e-3` 通过并发布；三相整端单次 Voltage Relay 断开及 VI 16/32/48/residual 已由原样 DG_Prot_Fdr 完整9600步覆盖，用户授权的近零I0/I2复数验收边界见[发布记录](../rssbundle/docs/history/publication-2026-12.md#vccs-protection-publication)；互斥的`waveform_dynamics`支持已发布[HWDyn](../rssbundle/docs/history/publication-2026-12.md#vccs-waveform-publication)的单设备、单相、强外部参考；多设备/三相波形、波形保护、其他未验证保护/失电/孤岛/Independent混用、短路及谐波仍拒绝 |
| `Bus` | `bus` | 直接 | 从设备连接生成端子和接地信息 |
| `LineCode` | `linecode` | 直接/有界 | 相矩阵、单位和额定值；普通异基频 LineCode 在可证明取回历史的范围内消费网络基频矩阵并保留原基频大地回流语义，见[频率合同](../../../psa/docs/linecode_earth_return_closure.md)；DSS 几何未显式指定时统一默认 Deri，公开 typed 几何默认仍为 FullCarson；显式模型选择保留；仅由开关引用的无单位纯序分量模型保留已解析线路快照；无法解析的几何/引用 fail-closed |
| `Line` | `line` | 直接 | 显式线路、电缆参数和端子映射 |
| `Line switch=yes` | `switch` | 有界 | 导入器识别开关线路并恢复为显式开关身份 |
| `Transformer` | `transformer`, `transformer_winding`, `transformer_impedance` | 有界 | DSS 两绕组和受支持的多绕组约束；两相双绕组标量漏阻抗模型支持静态 Normal/Newton 和真实第三导体，短路、谐波和动态仍按[两相合同](../../../psa/docs/two_phase_transformer_contract.md)准入；PSA owned DataFrame 另支持完整三相主绕组加 grounded-Wye 非空相子集，DSS 没有逐绕组相数语义 |
| `Load` | `load` | 有界 | 支持已实现的负荷模型、电压边界、曲线和 spectrum 绑定 |
| `Generator` | `generator` | 有界 | 已实现 operating model、Model 3 和 GenDispatcher 子集；组合限制会显式报错 |
| `PVSystem` | `ibr`, `control_profile`, `xy_curve` | 有界 | DC operating point、曲线和 InvControl/ExpControl 的已声明子集；省略 `%CutIn/%CutOut` 时按 OpenDSS `20%/20%` 导入 |
| `Storage` | `storage` | 显式表/有界 | PSA/QSTS 有储能契约；执行型导入支持一相、三相及 GFL/PQ 模式的两相 Wye；GFM 仅接纳执行计划和 V14 动态各自明确支持的三相有界子集，其他两相接法继续 fail-closed；RSDss `import_dss` 的静态 21 返回值中该表当前固定为空 |
| `IndMach012` | `motor` | 有界 | 稳态和动态所需的已支持参数 |
| `Capacitor` | `capacitor` | 有界 | 固定/分级状态和已支持控制字段；省略多步 `states` 时按 OpenDSS 把全部 `numsteps` 初始为投入，显式长度或内容非法仍 fail-closed |
| `Reactor` | `reactor`, `xy_curve` | 有界 | 包括按频率曲线采样的已支持形式 |
| `Spectrum` | `spectrum` | 直接/有界 | `h`, `mag_pct`, `angle_deg` 及设备引用 |
| `XYCurve` | `xy_curve` | 直接 | 每曲线多行点表 |
| `RegControl`, `CapControl` | 设备表、`control_profile` | 有界 | 自动控制仍限已有等价状态/控制律；RegControl TapNum 在构造时按源顺序修改动作绕组并跨 Solve 传递，EventLog 仅保留严格布尔元数据，Reset 只接受 No |
| `InvControl`, `ExpControl` | `control_profile`, `ibr` 扩展列 | 有界 | Volt-Watt 支持四种 Y 轴基准、有限正 `DeltaP_factor`、单 PV 隐式成员、固定 PF 联动及停机归零；纯 Volt-Var 支持单 PV 隐式成员、原始 VVC 曲线、有限正 `DeltaQ_factor`、`VARMAX`/`VARAVAL`、OpenDSS 默认控制容差和视在功率受限后的 QSTS 控制记忆；远端监测、多 DER、Storage、DRC、AVR、Watt-PF/Watt-Var 等仍按各自受控子集 |
| `StorageController` | QSTS `storage_controller` | 显式表/有界 | PSA 执行型导入可生成；RSDss 静态导入不返回该表 |
| `GenDispatcher` | `generator` 扩展列 | 有界 | 监视线路、成员和功率约束必须能保持身份及顺序 |
| `SwtControl` | QSTS `switch_control` | 显式表/有界 | 支持动作、延时、锁定、复位和稳定源顺序 |
| `TCC_Curve` | QSTS `tcc_curve` | 显式表/有界 | `npts/c_array/t_array` 必须一致 |
| `Fuse` | QSTS `fuse` | 显式表/有界 | 曲线、额定电流、开断状态和 reset |
| `Recloser` | QSTS `recloser` | 显式表/有界 | fast/delayed 曲线和 multi-shot 延续状态 |
| `Relay` | QSTS `relay` | 显式表/有界 | Current、Voltage、ReversePower、46、47、Generic、DOC、Distance、TD21 按各自 schema 校验 |
| `Monitor` | QSTS/harmonic/动态 V13 `monitor` | 显式表/有界 | 目标类型必须与 mode 匹配；DSS Transformer mode 0/1 保留物理回流导体，三相序分量/均值/残差排除回流，单相序分量开关保留第二导体；动态 V13 对 PVSystem/Storage/VCCS terminal 1 的 mode 0/1/3 生成长表，VCCS 两个原生 NA 按公开号区分为 NA[5]/NA[6]；Fault terminal 1 mode 0 读取真实故障端口；VCCS 及普通 Line/Transformer 的 VI 0/16/32/48/residual 可物化，中性回流先扣除反浮置对地电流；AutoTrans/Switch 新增组合及缓冲区动作/采样/修改仍拒绝；远端 `MonBus` 按 InvControl 受控子集 |
| `EnergyMeter` | QSTS `energy_meter` | 显式表/有界 | 区域、累计量和可靠性输出使用 PSA 的计量契约 |
| `Fault` | `fault` | 显式表/有界 | 静态短路或带起止时间的 QSTS 故障；ExecutionStudy 支持接地故障及同母线不同非零节点的 `Phases=1` 相间故障 |

“显式表”不表示该对象无法由 PSA 的 `ExecutionStudy` 导入器降低。静态
`import_dss()` 只调用 `StaticPowerFlow` 并返回固定 21 项，因此这条路径要求 RSS 显式
传入第 21–32 位的研究表；`import_dss_execution()` 可从受支持的单 `Solve` 命令流返回
完整 33 项 QSTS bundle。V4 案例导入使用 `project_dss_execution_plan` 展开多 Solve 生命周期为
40 张注入表，并由 `ds_execution_plan` 执行；该路径通过 `para.solver` 保留显式求解器，
保留 epoch、continuation state、mutation、Monitor/保护/计量和诊断，不再读取 DSS 路径。

通用 `ds_pf` / `ds_qsts` 的 `para.algorithm=normal|current_injection|radial|newton` 去除首尾空白、
忽略 ASCII 大小写；固定静态和固定 QSTS 入口忽略该字段。execution/mixed sequence 的
`solver=normal` 固定 Normal，`solver=radial` 固定辐射状，冲突算法被拒绝；旧 `solver=newton`
仍为矩阵路由，可搭配 Normal/Newton。无 `solver` 且 `algorithm=radial` 时走辐射状，其余按
调用方算法、DSS 源算法、Normal 默认值依次选择。完整语义见
[函数参考](dsa_function_reference.md#dss-execution-plan)；下表描述直接引擎能力，受管生成限制见
[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

## 2. DSS 命令流

| DSS 语义 | 静态 `import_dss` | PSA 执行型导入 | RSS 等价方式 |
|---|---|---|---|
| `New` | 支持已知对象/属性 | 支持 | 保留在 `.dss` |
| `Edit` | 支持最终静态状态 | 支持 Solve 前有序变更 | 保留在 `.dss` |
| `More`, `~`, `m` | 支持当前活动对象 | 支持且记录顺序 | 保留在 `.dss` |
| 属性引用赋值 | 支持可解析形式 | 支持且记录顺序 | 保留在 `.dss` |
| `Redirect`, `Compile` | 本地入口支持相对 include 树 | 支持保留的 include | 使用本地 `import_dss` |
| `Set DefaultBaseFrequency` | 支持 | 支持 | 导入为 `para.base_frequency_hz` |
| 其他运行时 `Set` | fail-closed | 在执行契约内有界支持；`CaseName` 作为输出命名省略，`Maxi`/`MaxControli` 归一化为求解迭代参数 | 在 `solution`/`para` 中显式设置 |
| `Solve` | fail-closed | 单 Solve profile 和多 Solve execution plan 均有 PSA API | 单 Solve 可用 `import_dss_execution`；多 Solve 可投影到 `ds_execution_plan`，路径入口只负责首次导入 |
| `Open`, `Close` | 静态最终状态必须可表示 | 已支持目标的整设备动作及 epoch mutation 有界支持；初始动作后可声明无关对象和设置 | 修改显式开关表或使用 QSTS 控制表 |
| `Enable`, `Disable` | 已支持对象的最终静态状态必须可表示 | 单 execution profile 拒绝；execution plan 按源位置有界处理，并保留后写 enabled 覆盖 | 用执行计划保留生命周期，或显式构造设备表 |
| `CalcVoltageBases` | fail-closed | 在已声明执行契约中有界支持；独立无源普通负荷分量按原生零电压规则选择首项基准 | 降低为网络基准计算，不产生独立结果表 |
| `Show`, `Export`, `Plot`, bus-marker 命令 | fail-closed | 仅经审计的非电气副作用命令可作为 Warning 忽略 | 求解结果由 `tensoreval --result-dir` 导出 |
| 未知命令/属性/对象 | fail-closed | fail-closed | 查看稳定 diagnostic code 后改写或补充 adapter |

静态导入器会把留存在上游 typed model 中的运行命令视为错误，不会静默跳过。`Clear` 可作为
仓库已验证模型的入口重置语句使用；它不产生一张网络表，也不能用来表达 RSS 运行期间的
状态重置。

初始端子动作必须引用先前已声明的对象。动作后同目标的布局、Like等非 enabled 定义重写
返回 `PSA.DSS.EXECUTION.STATE_REPLAY_ORDER_UNREPRESENTABLE`；不允许把历史动作重新套在最终布局上。
无单位纯序分量 LineCode 的快照保留不包含复制、Kron或几何历史；矩阵式和显式 LineCode 单位仍
走既有适配器，不能据此推断所有开关组合已支持。

`tensoreval --dss-to-rss` 对不含执行敏感对象的普通单个 Snapshot 采用静态投影，
需要执行语义的单个 Snapshot 及多个普通 `Solve` 则交给有序 execution plan；
纯模型必须显式加 `--study snapshot`，先尝试静态投影；需要执行语义时，由严格调用方 Snapshot 计划复用 40 表执行；
`VoltageBases`、`CalcV` 和已审计布局命令按相应合同处理。
`tensoreval CASE.dss` 分类并计算；普通 linked `--dss-to-rss` 只做解析、分类和转换所需的
严格导入，不执行求解。`--check` 求解但不写产物，bundle 在暂存目录自执行后发布。
`--study` 不强制覆盖已有研究命令；无 Solve 模型的 `--study execution` 也不补求解，
具体优先级见[研究类型选择](dss_to_rss.md#study-selection)。
各生命周期的实际准入范围见[DSS到RSS转换](dss_to_rss.md)。

当前发布数量与来源分类见[发布清单](../rssbundle/docs/README.md)和
[`conversion_report.csv`](../rssbundle/conversion_report.csv)。CSV 的状态列随发布更新，
诊断列可能保留首次扫描的历史失败原因；当前阻塞以发布清单及后续复核证据为准。CIM IEEE13、北美低压网等
已发布入口均有各自的独立原生数值及搬移门禁。IEEE9500 的零导体额定值准入已补齐，
当前仍有既有 Generator kVA 属性的映射缺口；原始脚本在锁定原生版本的 Normal/Newton 严格配置下
均运行 1000 次仍未收敛。后者是参考后端阻塞，不能等同于新增设备模型需求。
DOCTechNote 的 1_1、1_2、2_1、2_2 已按各自有界 Snapshot 合同发布；ExamplesMaster 也已
按原始单 Solve 与末尾 Relay 日志元数据发布，不能沿用早期编排诊断。
2_1 保留被动矩阵 Snapshot、本地 DOC Relay 保护后开断计量区域及
关闭能量采样的 `native_snapshot` 合同；2_2 另覆盖单个永久相间故障的保护后重算。
这些验收不扩展为任意网状计量或动态保护，证据分别见
[DOC 2_1](../rssbundle/docs/evidence/protection.md#doc-2-1)和[DOC 2_2](../rssbundle/docs/evidence/protection.md#doc-2-2)。

无 Solve 的完整模型、公共定义和真正未支持的研究入口使用不同统计类别；
上一批 12 个发布中只有 Celso 1 个来自原未支持入口清单，另外 11 个来自模型入口。
各类数量、迁移及其他阻塞原因以[发布清单](../rssbundle/docs/README.md#结果)为准。

同日新增唯一三相 PV 的 WATTVAR／VARMAX Snapshot：允许唯一成员省略 DERList，
原始点及十二个变体通过静态／执行计划双入口数值门禁，见
[单 PV Watt-Var 证据](../rssbundle/docs/evidence/pv-controls.md#wattvar-singleton)。
单成员 VARAVAL 和新 QSTS 继续拒绝。DOC 原始源的后续发布边界见上面的逐入口证据，不能套用早期诊断副本的结论。

Civanlar显式调用方Snapshot已发布：普通线路SwtControl的Snapshot队列及 `c/o` 缩写有原生参考；
真实Normal取状态API，不采用文本缓存。51节点、114线路相端口、源／损耗及16控制终态均验收，
显式模式切换另作反例；不扩大普通线路初始Open/Close和QSTS范围。
见[Civanlar证据](../rssbundle/docs/evidence/feeders.md#civanlar-snapshot)。

## 3. 分析模式

| OpenDSS 工作 | RSS 函数 | 状态 | 说明 |
|---|---|---|---|
| Snapshot 辐射状潮流 | `ds_radial_pf` | 直接/有界 | 适合满足单电源、连通、无环等辐射状校验的网络，支持完整 20 表 |
| Snapshot Normal/通用潮流 | `ds_pf` | 直接 | 完整 21 参数；默认 Normal（`current_injection`），需要 Native 稀疏后端（MUMPS 或 MKL） |
| Snapshot Newton 潮流 | `ds_newton_raphson_pf` | 直接 | 需要 MUMPS 或 MKL 数值后端 |
| Daily/Yearly/Duty/PeakDay/LD1/LD2 | `ds_qsts`, `ds_radial_qsts`, `ds_newton_raphson_qsts` | 显式表 | 固定 33 个研究参数，可选第 34 个 AOE `strategy` 表；时间、曲线、控制和计量独立成表 |
| Harmonic / HarmonicT | `ds_harmonic_study`, `ds_dss_harmonic_plan`, `ds_harmonic_execution_plan` | 直接/有界 | 支持显式频谱、整数谐波和 Spectrum 驱动的非整数频率集合；DataFrame 执行计划保留基波初始化、逐 Solve 网络快照、跨 Solve mutation、Monitor 和 MonitorSave |
| FaultStudy / 单故障求解 | `ds_fault_study` | 显式表 | 故障位置、类型和阻抗放在 `fault` |
| 状态估计 | `ds_wls_se`, `ds_mnmr_se`, `ds_mce_se` | 显式表 | 需要 measurement；需要稀疏后端 |
| Monte Carlo | `ds_monte_carlo` | 显式表 | 随机或 replay；当前拒绝非空独立 storage |
| 恢复重构 | `ds_restore` | 显式表 | 需要 switch 与 fault；完整形式对未消费对象 fail-closed |
| 保护配合审计 | `ds_protection_coordination` | 显式表 | 消费故障电流和动作证据，不执行网络故障求解 |
| 故障定位 | `ds_fault_location` | 显式表 | measurement 与候选表；当前拒绝非空 storage |
| 电机网络动态 | `ds_motor_dynamics` | 显式表 | timeline/event/保护/spec；当前拒绝非空 storage |
| 完整网络动态 V12/V13/V14 | `ds_network_dynamics` | 显式表/有界 | 29/30/35 参数；V13 追加 Monitor，V14 追加匹配的 Snapshot/GFM 交接；结果分别允许 15/16/18 项 |
| Dynamic/Dynamics 命令流 | `ds_dss_dynamic_plan` → `ds_network_dynamics` | 直接/有界 | 固定正步长和连续时钟；V13 保留受支持的 DER Monitor，并支持内置三相 GFL 储能／独立 PV 的实际前奏接受包；V14 支持具有真实 Snapshot 接受点的三相 Storage／PVSystem 及混合构网所有者，按修订1／2／3校验身份；近似模型保持 numerical_parity=false；VCCS 有界 RMS 动态已接入 HWPLL/HWPLL3 和 DG_Prot_Fdr 原始完整研究，DG含真实Voltage保护及12个Monitor，完整门禁与授权近零序电流策略见[发布记录](../rssbundle/docs/history/publication-2026-12.md#vccs-protection-publication)；Generator有界Time域DynamicEq/DynOut与7Monitor已接入[原样Kundur](../rssbundle/docs/history/publication-2026-12.md#generator-dynamic-expression-publication)；单设备/单相/强参考的波形模型已接入[HWDyn](../rssbundle/docs/history/publication-2026-12.md#vccs-waveform-publication)；受支持的 PVSystem/Storage 动态表达式沿用显式合同，其他未映射表达式、生命周期、用户DLL与EMT仍拒绝 |
| 多个 `Solve` 连续命令流 | 路径导入 `ds_*_dss_plan` → DataFrame `ds_*_execution_plan` | 有界 | 保留 typed continuation state；结果按 epoch 合并并携带全局 trace；受管执行不读取路径 |
| Snapshot/Direct/FaultStudy/Harmonic 混合研究 | `ds_dss_study_sequence` → `ds_study_sequence` | 有界 | 48 张路径无关投影表；仅 Snapshot→Direct/FaultStudy/Harmonic、FaultStudy→Harmonic 续接，阶段结果按索引选择；Daily/Yearly/Dynamic 等不能任意拼入 |

AOE 自定义策略是 PSA/RSDss 扩展，不是 OpenDSS 标准对象，也没有对应的 DSS 导入属性。
它只能通过 QSTS 第 34 个 `strategy` DataFrame 启用；DSS 导入、`ds_*_dss_plan` 和
execution-plan 投影不会自动读取策略目录。

QSTS 可直接选择 PSA 当前的 typed continuation state：`storage_state`,
`storage_controller_state`, `switch_control_state`, `fuse_state`, `recloser_state`,
`relay_state`, `fault_state`。这些结果用于观察一个 `ds_*_qsts` 调用内部的跨时点状态；
多 `Solve` 案例必须使用独立的 execution-plan 投影表；不能只把一次 QSTS 调用的状态结果
反向当作完整 DSS 命令生命周期。

## 4. 数值语义差异

兼容对象并不自动保证逐位相同。对照前至少统一：

1. 线路模型：凡与 OpenDSS/native reference 做一致性断言，显式设 `line_model=exact`；
   默认 Modified 忽略线路两端并联导纳，会使无功、电压和损耗产生系统性差异；
2. 电源模型：短路容量产生的内部阻抗与理想源假设；
3. 负荷模型及 `Vminpu/Vmaxpu` 外行为；
4. 变压器 tap、相移、绕组方向和额定基准；
5. 开关阻抗、控制器模式和初始状态；
6. 单位和角度：详细功率为 W/var，PF 相角通常为 rad，谐波 `voltage_angle` 为 degree；
7. 方向：按稳定键连接结果，再按端口定义处理电流/功率符号。

V14 的 `psa_gfm_approx_v1` 是有界近似模型；GFM 准入、孤岛分类、限流或运行成功均不能
替代适用窗口内独立的 OpenDSS 数值门禁。

兼容性判断应以导入诊断和数值对照为准。对象名相同、脚本成功执行，只能证明 schema 和
拓扑被接受，不能证明 OpenDSS 的全部内部算法已被复现。
