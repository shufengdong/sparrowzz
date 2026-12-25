# OpenDSS 官方发行文件转换清单

当前数值门禁固定 OpenDSS 参考结果、输入及容差，适用于任意版本的候选 `tensoreval`；
历史构建 SHA 仅用于追溯。默认 Snapshot 重放直接读取冻结参考，重采须显式指定
`--rebuild-reference`。规则、命令及近似研究边界见[案例验收规则](../docs/example_acceptance.md)。

本目录记录 `tensoreval` 对 OpenDSS 官方公开发行树的严格 DSS→RSS bundle 扫描与发布结果，
同时区分原有研究入口、调用方明确指定研究的完整模型入口，以及公共定义和会话片段。
扫描不会删除命令、补写设备参数或放宽诊断；只有适用的转换、数值验收、生成脚本验证和
bundle 自执行等门禁全部通过的案例才会发布。单纯定义片段不因能解析就计入可运行 bundle。

## 来源和范围

- 上游：[EPRI OpenDSS 示例与测试案例](https://opendss.epri.com/ExamplesDocsandTestCases.html)
  所述官方 SVN 公开发行内容的
  [`dss-extensions/electricdss-tst`](https://github.com/dss-extensions/electricdss-tst) 轻量镜像。
- 固定提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`；2026-10-19 核对时仍为镜像 `master`。
- 扫描根：`Version8/Distrib`。
- 单文件检查超时：30 秒；本次没有超时。
- 对依赖越过案例目录的入口，使用整个 `Version8/Distrib` 作为 `--source-root` 重试。
- 补充来源：官方 SVN `r4174` 的 `trunk/Test`，包括 `PVSystemTest-Duty.dss`、`LoadTest.DSS`、
  `TestDDRegulator.dss` 与 `ODRegTest.dss`，已核对固定修订的原文字节。
  这是原扫描根之外的四个来源，不表示重新扫描全部 `trunk/Test` 或培训目录。

## 结果

以下统计以 `conversion_report.csv` 的 852 条 DSS 来源记录为分母，三种 `status` 互斥；
其中 848 条来自原发行树，4 条为上述补充来源。来源记录数不是仍待发布的 bundle 数。
本节与机器证据的 `scan_inventory` 表示当前清单；后续带日期的发布、排除和复扫记录保留当时计数，
不会随新发布回写为当前值。字段及扫描策略含义见[逐文件结果](#逐文件结果)。

| `status` | 来源记录数 | 含义 |
|---|---:|---|
| `converted` | 261 | 已按各自参考口径验收并发布；最新加入三个官方模型与调压入口 |
| `unsupported` | 46 | 报告中仍未通过验收的入口，可能存在解析、编排、依赖、原生参考或设备能力阻塞 |
| `not_standalone_entry` | 545 | 无研究命令的模型、公共定义、模板或会话片段；其中完整模型可继续评估显式研究请求，不能把全部条目当作可发布案例 |
| 合计 | 852 | 与转换报告的来源条目集合一致；原发行树 848 条加补充来源 4 条 |

状态表示报告中的处理结果和入口分类，不保证每条 `unsupported` 都已自含完整的 Circuit、Solve 或依赖。

原生参考已确认不可用的来源在 `conversion_report.csv` 标注为
`native_status=nonconvergent/crash`、`scan_policy=skip_native_reference`，原有 `status` 保持不变。
目前固定 DSS C-API 0.14.5 后端下排除以下 5 条。叠加下述独立案例范围标记后，默认剩余
扫描范围为 **10 / 591**，其中 `unsupported` 为 **10 / 46**。缺必要输入单独按下文标记，
不与原生不收敛混淆；其他 OpenDSS 版本的能力也不由这份记录推断。

| 来源 | 原生参考状态 |
|---|---|
| `IEEETestCases/IEEE118Bus/master_file.dss` | 原始 Snapshot 不收敛 |
| `IEEETestCases/ieee9500dss/ieee9500_base.dss` | Normal/Newton 诊断均不收敛 |
| `Examples/ADiakoptics/TnDSystem/Transmission/Torn_Circuit/Master.DSS` | Normal/Newton 诊断均不收敛 |
| `Examples/ADiakoptics/TnDSystem/Transmission/Torn_Circuit/Master_Interconnected.dss` | Normal/Newton 诊断均不收敛 |
| `EPRITestCircuits/ckt5/Run_Master_ckt5.dss` | 当前原生后端崩溃，退出码 `-11` |

首批另有 **539 条来源**已逐项记录独立案例扫描的排除原因，原 `status` 和历史诊断继续保留：

| 来源类别 | 数量 | 排除原因 |
|---|---:|---|
| 设备、参数和曲线定义 | 460 | 只有对象声明或修改，没有 Circuit 或模型导入；仍作为主案例依赖 |
| 坐标数据 | 29 | 仅包含母线坐标 |
| 电压基准设置 | 16 | 对已有会话设置或计算基准 |
| 会话属性修改／公共定义转引 | 10 | 各 5 条，不构成独立模型 |
| 绘图、导出辅助脚本 | 6 | 依赖已有电路和计算结果 |
| 空文件或全注释文件 | 7 | 没有可执行内容 |
| 线路参数报告／仅电源子站片段 | 3 | 报告辅助 Circuit 2 条，Paulo 电源片段 1 条，不包装成独立潮流案例 |
| 曲线教学／未实例化模板／求解会话片段 | 4 | 各 1、1、2 条；模板包含 `@loadshape_script_dss` 占位符，Paulo 求解片段依赖已有模型 |
| 原生并行性能演示 | 1 | `PProcessing_scripting.dss` 的 actor、CPU／NUMA 和性能统计不作为电气案例兼容目标 |
| 外部 UserModel／DLL ABI | 3 | Kersting 三个入口显式要求 `Model=6 Usermodel=IndMach012a`；不加载原生 DLL 或替换模型后声称原样支持 |

上述首批前八类共 **535 条**使用 `scan_policy=skip_non_case`，后两类共 **4 条**使用
`scan_policy=skip_native_runtime`，两者的 `native_status` 留空，不误标为原生求解失败。
这些标记只影响独立案例选择，不删除文件、不屏蔽主案例的依赖，也不排除其他四线制网络。
GIC、VSConverter、UPFC 按[项目支持范围决定](#project-scope-exclusions)排除；WindGen 沿用[暂缓支持决定](#windgen-deferred)，同样不参与当前自动扫描。年度储能控制等其他未发布来源仍按各自合同评估。HWDyn、有界 Generator 及三相 PVSystem/Storage DynamicExp 已按下述合同发布。

2026-12-22 继续逐项核验后，新增 **29 条**不参与独立扫描的来源：

| 新增排除类别 | 数量 | 依据 |
|---|---:|---|
| 无完整电路的会话／运行／修改脚本 | 11 | 需要已有 Circuit、线路或机组会话；不补电路凑数 |
| 无 Circuit 的定义、转引、坐标及辅助数据 | 12 | 递归导入闭包没有 Circuit；仍作为主案例依赖或辅助数据保留 |
| 教学片段／未实例化模板 | 2 | 无供电电路，且包含重复教学对象或字面占位符 |
| 缺父入口曲线的子站模型 | 2 | ckt7 缺 `25609_A` 等 Yearly 曲线，J1 缺 `AggLoadProfile`；原生导入报曲线不存在 |
| 缺官方风电波形的完整入口 | 2 | 两个 WindRamp 都引用固定发行树中不存在的 `Windoutput.txt`；原生报 CSV 无法打开 |

其中前 **25 条**标记 `skip_non_case`，后 **4 条**标记 `skip_missing_inputs`，`native_status` 均留空。
缺必要输入不等同于后端不收敛，也不等同于缺设备模型；不合成曲线、不删除声明凑成可运行输入。
这 29 条不会因原生重试选项或求解器改进自动恢复；取得匹配的官方输入或完整父入口后，
须人工核实原样执行和数值门禁再解除标记。所有原始文件、主案例依赖、旧诊断及 `status` 保留。
当前五类排除计数为：`skip_non_case=560`、`skip_missing_inputs=4`、
`skip_native_runtime=4`、`skip_native_reference=5`、`skip_project_scope=8`。
2026-12-22 发布前，统一扫描入口已实际复扫当时剩余 20 条，29 条新增标记均在启动进程前排除；
24 项扫描器回归和 102 项目录回归通过，255 个既有 bundle 的投影目录校验无缺口。

后续在 eig-rs 根目录统一使用 `psa/ci/scan_rssbundle_candidates.py --scope remaining`，
或调用其 `load_scan_entries(..., scope="remaining")`，自动在启动进程前跳过这些来源并在回执中
保留 `excluded_entries`、跳过总数和按策略分类的计数。目前共排除 **581 条**，默认扫描剩余 **10 条**，
均为 `unsupported`；来源分类和已发布数量不因排除标记改变。
只有人工显式指定 `--retry-native-failures` 才重试此前 5 条原生失败来源；该选项不会恢复另外
576 条范围／输入排除项，此时扫描范围为 **15 条**（其中 `unsupported` 为 13 条），标记不会自动清除。
逐项原因、源文件哈希和证据见[机器证据](remaining_ordered_parity_2026-12-09.json)的
`native_reference_scan_exclusions`、`publication_scope_scan_exclusions` 和
`incomplete_source_scan_exclusions_20261222`、`project_scope_scan_exclusions_20261223`和`ncim_support_deferred_20261223`；历史扫描记录保留原来的范围，
不作为后续扫描输入策略。

当前扫描计数见同一机器证据的 `scan_inventory`；排除标记部分保留创建时的历史计数，后续发布不改写这些快照。

<a id="project-scope-exclusions"></a>

### 项目支持范围排除（2026-12-23）

按用户决定，**GIC、VSConverter、UPFC 及对应研究不作为本项目接入目标**，停止相关模型探索、
实现和 bundle 发布；WindGen 沿用既有暂缓决定。以下 7 个未发布来源统一标记
`scan_policy=skip_project_scope`，默认扫描和 `--retry-native-failures` 均跳过。

| 类别 | 入口 | 决定依据 |
|---|---|---|
| GIC | `Examples/GICExample/GIC_Example.dss` | 地磁感应准直流研究与当前配电网、微网及能源管理主线关联较弱，按产品范围不接入；原样来源已有可重复原生解 |
| VSConverter | `Examples/VSConverter/{vsc0test,vsc1test,vsctest}.dss` | 按用户决定不接入该换流器模型及相关研究 |
| UPFC | `Examples/UPFC_Test/UPFC_test_3.dss` | 按用户决定不接入 UPFC/UPFCControl 及相关研究 |
| WindGen | `Examples/WindGenerator/{WindGen_QSTS,WindGen_GFL_Dynamics}/Run_IEEE123Bus_GFLDaily.DSS` | 沿用暂缓决定；仍未建立合格独立原生参考 |

这些是明确的支持范围决定，`status=unsupported`、原有诊断及原始文件保留，`native_status` 留空。
不把完整案例标为非独立片段，也不借范围决定推断原生是否收敛。扫描器读取通用策略标记，
不根据元件名或目录名写死跳过逻辑；标记不影响主案例读取其依赖文件。
已发布的 `Examples/VSConverter/SG2012.rssbundle` 是不含该换流器的基础网络，继续保留。
恢复相应接入须用户明确调整支持范围并人工解除标记；WindGen 还须满足下述原生参考前提。
该范围决定只调整扫描标记，作出决定时的来源分类计数为 **257 / 46 / 545**；后续发布见当前统计。

<a id="ncim-deferred"></a>

### NCIM 算法与案例暂缓（2026-12-23）

按用户决定，暂不接入 NCIM 算法及 `Examples/NCIM/Xmission_System_Kundur2Area/Master.dss`。
该入口保留 `unsupported` 和原始诊断，新增 `skip_project_scope`，默认扫描及原生失败重试均跳过。
与上文七项合计，当前项目范围排除为 8 条；恢复须用户明确调整支持范围并人工解除标记。

本轮已取得较新官方 Linux EPRI C++ `10.1.0.1` 引擎的原样完整参考：实际读回 NCIM，
33 节点、20 元件、8 次迭代收敛，两次独立进程结果一致，全部端口 KCL 最大残差约
`3.45e-11 A`。这仅说明原生参考现已可用；PSA 没有通过该入口的数值验收。
现有 PSA Newton 已采用矩形坐标电流方程，独立 NCIM 合同还需处理停止判据、迭代、电源边界
和 PV 约束。本次不为新增一个包继续扩展算法体系，未完成的内核、参数、导入及 CLI 草稿均已撤回，
未提交、未发布；保留原生证据供以后评估。机器摘要见 `ncim_support_deferred_20261223`。

<a id="windgen-deferred"></a>

### WindGen 模型与 bundle 暂缓支持（2026-12-23）

本项目目前**不支持 WindGen 模型，不接入或发布以下两个 bundle**。用户决定在取得可信、可复现的
独立原生结果之前暂缓；本次没有新增设备实现、功能开关或已发布包。两个来源继续为 `unsupported`。

| 来源目录（入口均为 `Run_IEEE123Bus_GFLDaily.DSS`） | 原始研究要求 | 当前状态 |
|---|---|---|
| `Examples/WindGenerator/WindGen_QSTS` | Snapshot、24步Daily及4个Monitor | 暂缓，未取得完整原生参考 |
| `Examples/WindGenerator/WindGen_GFL_Dynamics` | Snapshot、200/70/2000段共2270步动态、故障及3个Monitor | 暂缓，未取得完整原生参考 |

已核实的参考工具链现状如下。DSS C-API 与 OpenDSSCmd 是不同产品，其版本号不能按大小比较，
也不是把库从 `0.14.5` 升级为 `1.7.7` 的关系。

| 工具或源码 | 核验结果 |
|---|---|
| DSS-Extensions DSS C-API `0.14.5`，当前开发期对标库 | 实际设备类列表没有WindGen；两个原始入口均报`Object Type "WindGen" not found`，没有完成编译。报错后的局部电网`Converged=true`不构成WindGen结果 |
| EPRI OpenDSS-C，提交`7943ceb1615300a9b0fde6d64691acf75774e966` | WindGen仍为旧属性实现，缺少`vwind/Lamda/PLoss/VV_Curve/QMode/SimMechFlg`等本例必要语义，不作为参考引擎 |
| 官方Linux OpenDSSCmd `1.7.7`，2023-09-20发布 | 未取得可运行引擎或案例结果；该发行早于完整WindGen的引入，不能仅凭发行说明宣称本例可运行 |
| 官方Pascal SVN `r4176`的Linux CMD构建探针 | 用户目录FPC `3.2.2`可执行，但原样编译在`DSSGlobals.pas(75,6)`因缺少`System.Generics.Collections`单元退出；源码获取亦未完成，未进入链接、案例求解或重复性验收 |

官方SVN日志在[r3726（2024-03-29）](https://sourceforge.net/p/electricdss/code/3726/)记录了完整WindGen的引入。
[官方WindGen文档](https://opendss.epri.com/WindGen.html)和[官方FPC构建说明](https://opendss.epri.com/OpenDSSFPCBuild.html)
均表明存在对应模型及跨平台构建路径。因此，当前结论是**本项目尚未建立合格原生参考并暂缓支持**，
不是OpenDSS没有WindGen，也不是已经证明它不能在Linux运行。当前没有这两例完整的数值、
Monitor或重复运行证据；不拿源码分析、替换成PV/Generator或只运行报错前的电网代替对标。

恢复评估前，须固定真正包含目标WindGen参数与方程的引擎版本，完成构建及依赖核验，
原样跑通上述完整研究、确认各步收敛和有限输出、全部Monitor通道及重复性，再冻结参考后设计PSA模型。
最初的暂缓说明没有改变扫描策略；后续[项目支持范围决定](#project-scope-exclusions)将这两个入口
标为 `skip_project_scope`，不把缺少参考误标成原生不收敛/崩溃。
两个WindRamp仍因缺官方`Windoutput.txt`保留原有`skip_missing_inputs`，与此决定分开记录。
作出暂缓决定时的分类计数为 **257 / 46 / 545**；当前计数见上文，最初决定保留为历史快照。

<a id="official-four-candidates"></a>
### 官方模型与调压补充案例（2026-12-23）

本轮四组候选中，发布以下三组，均保留官方 SVN `r4174` 原样模型：

| 入口 | 验收范围 | 严格参考最大归一化误差 |
|---|---|---:|
| [LoadTest](Test/LoadTest.rssbundle) | 原模型无 Solve，调用方明确请求单次 Snapshot；六类负荷、2 节点、8 元件及全部 16 端子位置 | `1.79872412e-07` |
| [TestDDRegulator](Test/TestDDRegulator.rssbundle) | 原样唯一 Solve；17 节点、7 元件及全部 40 端子位置，逐绕组容量往返及线圈量单独验收 | `5.80944023e-05` |
| [ODRegTest](Test/ODRegTest.rssbundle) | 原样研究及两个 RegControl；15 节点、12 元件、44 端子位置和 10 条物理绕组观测 | `1.11918698e-06` |

全部比较使用 `abs(actual-reference)/max(abs(reference),1) <= 1e-3`，近零不豁免，线路显式 `exact`。
参考为独立官方 EPRI C++ `10.1.0.1`；OD 严格口径采用双方收敛的 `tol=1e-9`，
原生 `1e-12` 不收敛及开发过程的失败收据单独保留，不混拼参考。负控逐项破坏实际数值、身份和行集合。
LoadTest 无需生产代码修改；其余修复均位于共享的参数转换、Delta 外部激励和端口观测层。
旧绕组兼容列保留，新增可空 `coil_*` 列明确物理线圈量，不以线圈功率代替端口损耗。
原位、改名搬移、受管表格输入及隐藏 DSS 后的离线运行均通过；业务仅需 `tensoreval`。
同一最终 CLI 在空 `PATH` 下实际复验全部 **261** 包及适用的结果审计，261 通过、0 失败。

第四组培训 PV `Ppriority/Qpriority` **未发布**：直交流顺序与五个运行点量测已修复，
完整控制仍需命名 XYCurve 的共享身份/游标及采样、动作目标的生命周期。
探索控制分支回归了既有正确三步原生参考，已整体暂缓，未改旧 golden 或降低门槛。
原生 Mode 3 的 12 个内部量仍明确未建模，5 个功能位也不宣称原生操作状态等价。

新来源在原 848 条之外追加，当前 **261 / 46 / 545，共 852 条**，默认剩余仍为 10 条。
原 258 个包和原清单行保持字节，失败、中间结果及未发布 PV 的原生证据见
[official_four_candidates_reference_2026-12-23.tar.gz](official_four_candidates_reference_2026-12-23.tar.gz)；机器记录为 `official_four_candidates_20261223`。

<a id="pv-duty-publication"></a>
### 官方光伏 Duty 补充案例（2026-12-23）

新增 [PVSystemTest-Duty](Test/PVSystemTest-Duty.rssbundle)，原样保留两次 Snapshot 与
288 个 5 秒 Duty 时步、日照／温度／效率曲线和两个 Monitor，不增加设备模型或求解算法。
来源为[官方 SVN r4174 原文](https://svn.code.sf.net/p/electricdss/code/!svn/bc/4174/trunk/Test/PVSystemTest-Duty.dss)，
SHA-256 为 `462e1e2004ecdf04fd310c1663ca9dfbdda9f7d761561efd17e591da782f8cde`。

本例以官方 Linux EPRI C++ `10.1.0.1` 为独立参考，默认精度与严格精度分别完整运行，
每份原样整段研究与逐步驱动的全部 Monitor／末态 7,663 个数值完全一致，290 次求解全部收敛。
数值门禁使用双方 `tol=1e-12`、精确线路模型，参考保持原有 15 次迭代预算；原始源文件不改。
18,238 项节点复电压、端子复电流、P/Q、线路／网络损耗和 Monitor 检查按固定 `1e-3` 全部通过，
最大归一化误差约 `1.04e-7`，没有近零量豁免，并验证数值及身份损坏均被拒绝。

DSS C-API `0.14.5`／FPC 在第 102、126、150、174、198、222 拍的半间隔取样与官方 C++ 不同；
其完整参考单独保留，不能声明本例同时符合两种后端或混拼其结果。同一门禁下，官方默认精度有
183 项残差失败，CAPI 默认参考有 465 项失败，均单列保留；本例验收只对应上述官方严格参考，
不把收紧精度写成修改设备参数。培训目录的光伏优先级候选仍有既有效率／Volt-Var 兼容差异，未发布。
半间隔差异属于曲线取样合同，不得通过放宽功率门槛或混合两套参考消除。

bundle 默认输出完整研究的最终电压；补充验证通过公共接口检查全部时步、35 项结果和 40 张输入表。
原位、改名搬移、受管及隐藏 DSS 来源后的离线运行一致，业务运行仅需 `tensoreval`，不依赖 Python 或原生引擎。
同一冻结 CLI 在 `PATH=/nonexistent` 下实跑全部 258 个已发布包，258 通过、0 失败；
既有包未修改，新增来源后的目录、历史发布审计及扫描策略回归也通过。
原生参考、生成器、门禁、完整结果及运行证据集中在
[`pv_duty_reference_2026-12-23.tar.gz`](pv_duty_reference_2026-12-23.tar.gz)，机器记录为
`pv_duty_publication_20261223`。本例发布只追加一行，之前的范围标记另记，既有 257 个包保持原字节；当次共 **258 / 46 / 545**，
排除 581 条，默认候选 10 条，显式原生重试 15 条（其中 `unsupported` 13 条）。
机器摘要见`remaining_ordered_parity_2026-12-09.json`的`windgen_support_deferred_20261223`及`project_scope_scan_exclusions_20261223`。

<a id="inverter-dynamic-expression-publication"></a>

2026-12-23 新增原样 [IEEE123 GFL Daily DynExp](Examples/IBRDynamics_Cases/GFL_IEEE123/Run_IEEE123Bus_GFLDaily_DynExp.rssbundle)：
保留 Snapshot、hour=10、1ms 步长和 200/70/200 段共470步，以及全部6个Monitor；故障首个受影响
时点为第201/271拍。通用能力为规范三相 PVSystem/Storage 的 Time 域单 DynOut 电流表达式、
逐相历史和 PI 调制器顺序、储能量/SOC边界、固定 Daily STEP 光伏驱动及 Snapshot 运行点交接。
代码不识别案例名或固定公式，30表输入和旧内置标签保持兼容；范围见[逆变器表达式合同](../../../psa/docs/opendss_electromechanical_transient.md#inverter-dynamic-expression)。

**2,155,220 项固定逐分量检查全部通过**，最大归一化误差 `0.000511358821648`；
门槛仍为 `abs(actual-reference)/max(abs(reference),1)<=1e-3`，相角采用周期差，没有新增近零相角或功率豁免。
对纯无源尾区，由独立原生 YPrim 与边界电压进行70位 Dirichlet 精修，覆盖6个最大互不重叠区域的
全部471帧，内部母线/端口/聚合同时更新；负荷、逆变器、故障、控制及未知模型均排除。
原生 API 的微小端流消减误差单独保留，本轮候选对原始 API 为 1350 项失败；
默认与严格原生参考相差 9101 项，也完整保留。冻结同一参考和规则时，修复前实现仍有
36项失败，通用 MNA/KCL 端流恢复后零失败；未以改参考单独放行。17项候选损坏负控制和10类精修排除负控制通过。

30输入、16结果在原位、搬移、全表受管和隐藏DSS离线四种方式逐字节一致，业务运行只需 `tensoreval`。
同一最终CLI实跑旧256包与新增正式目录，合计 **257通过、0失败**，16项孤岛语义审计通过。
PSA 4762项、表达式391项、
MEMS动态16项及CLI171项回归通过；
102项目录与24项扫描器回归通过。另修复预物化单端后的整线开合，区分整线退出与两个原生端子分别Open的EPS语义。
完整原始/精修参考、迁移重采脚本、冻结哈希、旧实现拒绝、构建及回归证据见
[`dynamic_expression_inverter_reference_2026-12-23.tar.gz`](dynamic_expression_inverter_reference_2026-12-23.tar.gz)，
机器记录为 `dynamic_expression_inverter_publication_20261223`。该批次结束时为 **257 / 46 / 545**，默认剩余18条，
显式原生重试23条（unsupported21条）；573条排除及历史发布快照不变。不声明完整DynamicExp、多输出逆变器或EMT。

<a id="generator-dynamic-expression-publication"></a>

2026-12-23 发布原样 [Dynamic_KundurDynExp](Examples/Dynamic_Expressions/Dynamic_KundurDynExp.rssbundle)：
保留 Snapshot 初值、完整 5000 步／1ms 时间网格、全部 7 个 Monitor，以及第1001拍故障投入、
第1087拍故障清除和线路首端三相开断。生产能力复用 `eig-expr` 受限求值、固定变量槽位和
每台设备独立的两阶段状态，不识别案例名或写死微分公式。冻结 `tol=1e-12,max_iter=1000`，
迭代预算经通用 DSS 动态 `spec` 构造器传递，原始 DSS 字节不变。

**1,720,242 项授权口径检查全部通过**，最大归一化误差 `6.7752530493e-5`，固定逐分量
门槛仍为 `1e-3`。用户明确授权本例：V0/V2 两侧幅值均≤`1e-3 V`，I0/I2 及中性 I4
两侧幅值均≤`1e-3 A` 时，以复数实部／虚部及幅值验收；其他角度和全部 P/Q 门槛不变。
原始严格门禁的 **24,996 项近零相角失败**完整保留，默认精度原生参考的偏差也单独保留，
不声称默认精度轨迹逐分量全部通过。1,560,242 项非角度物理量零失败；双精度真实端口
复算的近零序量及中性电流另外核验，不以公开幅角还原值冒充原生双精度序端口。
五项真实候选损坏负控制及六项授权范围边界检查通过。

30 张冻结输入与16张完整结果在原位、改名搬移、受管和隐藏 DSS 的离线运行中逐字节一致。
同一最终冻结 CLI 实跑旧255包及新增正式目录，合计 **256通过、0失败**，16份孤岛语义审计通过。
运行只需 `tensoreval`；Python/OpenDSS 用于开发期独立验收。PSA 3587项、表达式391项、
MEMS动态15项和CLI171项回归通过。该批次仅验收 Generator；PVSystem/Storage 的逐相电流、
PI调制器及单DynOut适配另见本轮独立发布记录，不声明完整 DynamicExp 或 EMT。
完整原生轨迹、严格失败及授权验收、双设备非线性参考、构建身份和独立运行证据见
[`dynamic_expression_generator_reference_2026-12-23.tar.gz`](dynamic_expression_generator_reference_2026-12-23.tar.gz)，
机器记录为[同一证据文件](remaining_ordered_parity_2026-12-09.json)的 `dynamic_expression_generator_publication_20261223`。

<a id="vccs-waveform-publication"></a>

2026-12-22 发布原样 [HWDyn](Examples/VCCS/HWDyn.rssbundle)：Snapshot 后完整运行 125 步，
外部步长 `0.002s`、内部采样 `10000Hz`，保留临时 Fault 和全部 4 个 Monitor。
通用波形模型包含两条 PWL、IIR 和单周波平方 RMS 窗口；显式 `waveform_dynamics` 与
`rms_dynamics` 互斥，当前波形执行边界为单设备、单相、强外部参考。
不含 Snapshot 的初始化另有独立原生反事实及公共接口回归；旧 RMS 表结构和默认语义保持兼容。

正式高精度参考的 **18,974 项检查全部通过**，最大归一化误差 `7.0263270667e-8`，
固定逐分量 `1e-3` 门槛不变；原生默认精度完整轨迹及原始批量运行参考也分别实际通过。
故障首个动态接受点为第 50 拍（原生累加时刻 `0.10000000000000007s`），没有移位或删除边界样本。
原始动态 Monitor 的 125 个自动样本与六状态全部验收；三项实际候选损坏负控制均被拒绝。
30 张输入及 16 张完整结果在原位、改名搬移、受管和隐藏 DSS 的离线运行中逐字节一致。

同一冻结 CLI 实跑旧 254 包及新增正式发布位置，合计 **255 通过、0 失败**，业务运行仅需
`tensoreval`；Python 和原生 OpenDSS 仅用于开发期独立验收。全量 PSA 回归 3535 项、
波形公共接口 4 项、Mems 动态 14 项与 CLI 170 项及 HELICS 合同 13 项均通过。
HELICS QSTS 只保留波形参数，本次不扩展其动态执行合同，也不声明 EMT。
完整原生轨迹、Monitor 原始数据、固定原生源码、数学及负控制证据见
[`vccs_waveform_reference_2026-12-22.tar.gz`](vccs_waveform_reference_2026-12-22.tar.gz)，
机器发布记录为[同一证据文件](remaining_ordered_parity_2026-12-09.json)的 `vccs_waveform_dynamic_publication_20261222`。

<a id="vccs-protection-publication"></a>

2026-12-22 原样 `Examples/VCCS/DG_Prot_Fdr.dss` 的完整 9600 步动态研究通过高精度原生验收，
保留整端单次 Voltage Relay、实际故障和全部 12 个 Monitor，不替换 VCCS 或删除保护。
7,307,391 项正式检查零失败，最大归一化误差 `4.219980826e-6`；故障首次投入第2001拍（0.2001s），
Relay首次开断第3662拍（0.3662s），同拍真实端流及六状态归零。
[正式发布包](Examples/VCCS/DG_Prot_Fdr.rssbundle)已在发布目录实跑，16张输出与候选逐字节相等；
同一冻结CLI的既有253包与新增1包合计 **254通过、0失败**，该次发布后计数为 **254 / 49 / 545**。

用户明确授权：仅当两侧 I0/I2 幅值均不超过 `1e-3 A` 时，以复数实部/虚部和幅值按原 `1e-3` 门槛验收，
保留原始相角和全部输出；原角度判据的5750项失败存入审计。其他角度、功率和近零Q门槛不放宽。
原生默认精度参考的975项失败另存，正式门禁采用 tight 参考，不宣称默认精度全部通过。

30张输入表及16张结果在原位、改名搬移、受管和隐藏DSS离线运行逐字节相等，业务执行仅需tensoreval。
通用修复包含DSS几何默认Deri（公开typed仍为FullCarson）、无Snapshot的CalcV SERIESONLY种子、
f64逐拍累加时钟、同拍保护清零及实际中性端反浮置接地投影；正式动态线路继续使用Exact。
完整原生、逐点角度/sequence和历史失败证据见
[`vccs_protection_reference_2026-12-22.tar.gz`](vccs_protection_reference_2026-12-22.tar.gz)，
机器发布记录为[同一证据文件](remaining_ordered_parity_2026-12-09.json)的 `vccs_protection_dynamic_publication_20261222`。

<!-- VCCS RMS 发布记录开始 -->
2026-12-21 新增通用 VCCS RMS 动态模型，完整重放原始 Snapshot→Dynamic、临时故障及全部 Monitor 0/1/3：
- `HWPLL.dss`：2500 步、步长 `0.0001s`，完整轨迹最大归一化误差 `0.000234107`，固定 `1e-3` 通过。
- `HWPLL3.dss`：250 步、步长 `0.001s`，完整轨迹最大归一化误差 `0.000516788`，固定 `1e-3` 通过。

电压低通、IIR历史及电流低通按原生预测/校正顺序推进；故障预测阶段接受后更新导纳，状态从下一拍响应。
单相按相端电压定向，三相按正序定向；真实端口及六状态均输出，两个原生NA通道保留公开号为NA[5]/NA[6]。
全部实虚分量独立验收；角度使用周期最短差，保留原始分支差诊断。默认原生Snapshot及故障首拍的数值残差单列保留，
正式门禁使用同一原始声明的高精度原生参考，不放宽近零Q门槛、不移动采样、不删除故障首拍。
30表受管和16张结果在原位、改名搬移、受管及隐藏DSS后的离线运行逐字节一致，业务运行仅需tensoreval。
受管bundle统一声明完整研究结果并冻结选择，修复旧V13投影漏Monitor及默认只选一表的问题；旧15表记录保持原历史合同。
已整理通用实现、接口注释与现有文档；原生参考位于`vccs_dynamic_reference_2026-12-21.json.gz`，所有门禁及脚本见
`remaining_ordered_parity_2026-12-09.json`的`vccs_rms_dynamic_publication_20261221`。
<!-- VCCS RMS 发布记录结束 -->

2026-12-21 在新增模型获授权后，发布原样 `Examples/VCCS/HWtest.dss` 的唯一 Snapshot，
总数为 **251 / 52 / 545**。公共 `current_source` 可选 `model=voltage_controlled`，
各相电流跟随本相实际端电压，恒幅值由 `Prated/Vrated/Ppct` 换算；三相还除以 `√3`。
缺列或空值仍为独立电流源；不将 VCCS 替换为固定 PQ、PVSystem 或 Storage，也不添加中性导体。
Normal、Newton 与辐射状采用同一本构；40 表投影、序列兼容、端口及 Monitor 0/1 保留模型身份。
受控源不能提供孤岛独立相角参考，非零电流遇零电压拒绝接受；零电流按零注入处理。

冻结 Normal/exact/tol=`1e-10`，原始 DSS 和依赖曲线逐字节保留。全部 3 节点、7 个实际源相端口、
接地回端推导、KCL 与损耗分别通过 96 项收紧精度原生参考及 96 项独立声明解析解检查；
最大归一化误差分别为 `7.04e-8`、`2.42e-8`。补充 VI/PQ 观测 144 项也通过固定 `1e-3`，
每个实虚分量分别验收，较大 P 不放宽近零 Q。原生默认精度的近零 Q 最大残差约 `0.00922 VAR`
未通过该门槛，失败原样保留，不能宣称默认精度全部一致。
原位、改名搬移、40 表受管与隐藏 DSS 来源的离线运行默认输出逐字节一致，业务运行仅需 tensoreval。

动态参数与曲线完整保留并校验：滤波器分母系数不误作插值横坐标，错误引用顺序和坏元数据仍拒绝。
本批稳态验收时尚不执行动态滤波/PLL；后续有界RMS动态见前述新增记录，短路/谐波仍拒绝。原始物理时刻 0s、PSA 标签 1s；
补充包装保留原始 Solve 并增加第二次求解，仅比较补充观测的最终 epoch，不声明原生自动采样或时间戳等价。
源身份、全部参考、四种运行回执及脚本见同一[机器证据](remaining_ordered_parity_2026-12-09.json)的
`vccs_steady_publication_20261221`。本次发布后先整理代码和现有文档，再用最终 CLI 重扫全部 53 条候选：5 条转换成功均为已有会话片段，
没有新的完整入口直接通过，也没有超时；544 条既有排除项继续跳过。当前复扫见同节 `post_publication_frontier`。

2026-12-21 新增原样 `Examples/Matlab/pst.dss` 完整模型，由调用方显式请求单次 Snapshot，
冻结 Normal/exact/tol=`1e-10`。源 DSS 没有 Solve，仍按原字节保留；官方波形仅补充同字节
`WindRmsV.csv` 大小写别名。复用既有 Isource 与恒阻抗 Load，通用补齐无电压源电流驱动分量、
电压基准和 Load 物理端口 Monitor；未新增设备模型、案例特例、虚拟电压源或数值接地。

全部 6 节点、电源／电流源／负荷实际端口、回流导体、KCL、损耗和补充 VI/PQ Monitor
共 90 项数值检查通过固定 `1e-3`，最大归一化误差 `3.73e-6`。原位、改名搬移、40 表受管和
隐藏 DSS 来源的离线运行均通过，默认电压逐字节一致，业务运行仅需 tensoreval。
同时按原生独立探针修复 `PPolar=no` 的功率聚合与有符号 P 输出，覆盖反向功率、相消和序分量编号；
极坐标原有求角行为保留。量测只保存被 Monitor 选中的 Load 身份，跨故障求解副本和重绑定保留真实端子值。

原始物理时刻为 0s，PSA 交付标签为 1s；原生 Snapshot 自动 Monitor 样本为 0，VI/PQ 参考来自
显式补充采样。本次不声明 Matlab 编排、原生自动采样、时间戳或闪变/Pst 时间序列等价。
源码身份、原生参考、数值比较及四种运行方式见同一[机器证据](remaining_ordered_parity_2026-12-09.json)的
`pst_snapshot_publication_20261221`。每个新包发布后同步整理通用实现与现有文档，再评估下一候选。

实施前使用 Kundur 冻结 CLI 复扫 55 条的历史记录保留在 `remaining_capability_frontier_20261221`；
PST 发布后以本次最终 CLI 重扫全部 54 条，继续跳过 544 条既有排除项：5 条转换成功均为已有会话片段，
没有依赖闭合且可继续发布的完整入口，也没有超时。复扫记录见 `pst_snapshot_publication_20261221.post_publication_frontier`。
以下保留核实并排除29条非独立／缺输入来源后、两批DynamicExp发布前的20条历史分类；
当前扫描范围以`scan_inventory`为准，GIC、VSConverter、UPFC和WindGen另按上文排除，不将历史数量当作当前实施清单。
HWDyn发布时的49条、此前DG保护的50条、RMS的51条、稳态53条及PST54条复扫也保留为历史证据。

| 剩余候选的主要阻塞 | 数量 | 处理边界 |
|---|---:|---|
| Actor／A-Diakoptics 编排 | 9 | 不以基础网络的单次 Snapshot 替代原始并行研究 |
| 新设备模型（现已排除） | 7 | GICLine/GICTransformer、VSConverter、WindGen、UPFC/UPFCControl；当前不作为接入目标 |
| 自定义动态方程执行 | 2 | 稳态元数据保留不等于动态解释、积分和量测支持 |
| NCIM（现已暂缓） | 1 | 旧固定后端不支持；新官方Linux引擎已有原样参考，按用户决定暂不扩展算法合同 |
| SeasonTarget 年度控制与参考 | 1 | 共同队列和原生旧电流缓存问题，保留原有未发布证据 |

HWDyn 发布并整理通用实现与现有文档后，同一最终 CLI 当时实际复扫 49 条，跳过
当时的 544 条排除项：5 条转换成功均为已有会话片段，没有新的完整 Circuit 入口直接通过，
没有超时。逐项分类及实际回执见 `vccs_waveform_dynamic_publication_20261222.post_publication_frontier`；
不能把剩余项全部归为缺新设备模型。

2026-12-21 新增原样 `Examples/Dynamic_Expressions/Dynamic_KundurDynExp-steady-state-only.dss`，
完整重放其唯一 Snapshot，冻结 Normal/exact/tol=`1e-10`；9 个节点、线路／变压器／电源／发电机物理端口、
接地回路、绕组 V/I/tap 和损耗均按固定 `1e-3` 验收。原位、改名搬移、40 表受管和隐藏 DSS 来源的
离线运行电压结果逐字节一致，仅需 tensoreval。DynamicExp 及变量绑定通过通用顺序、形状、引用与初值校验，
只在原始来源保留，不执行自定义动态方程；没有新增设备模型，也不声明原生动态轨迹或状态变量输出等价。
原始物理时刻为 0s，PSA 交付标签为 1s；无原生 Monitor，因此不声明采样或时间戳等价。
证据、参考生成器和比较／运行脚本位于同一机器证据的 `inert_dynamic_metadata_publication_20261221`。

上一批新增 12 个发布入口的来源如下，不能按 `56 - 12` 推算未支持研究入口的剩余数：

| 统计类别 | 本轮前 | 本轮后 | 变化 |
|---|---:|---:|---:|
| 已发布 `converted` | 232 | 244 | +12 |
| 未支持入口 `unsupported` | 56 | 55 | -1 |
| 模型/片段 `not_standalone_entry` | 560 | 549 | -11 |

其中 Celso 1 个入口来自 `unsupported`；ADiakoptics 11 个入口来自 `not_standalone_entry`。
后者保留原文件无 Solve 的声明，由调用方显式请求单次 Snapshot，不代表实现原作者的多 actor
或年度运行流程。完整模型须有唯一 Circuit、依赖闭合且研究语义可表示；会话片段和参数定义不能靠补一次 Solve 凑数。

255 个成功入口按官方发行树的相对路径保存在本目录；普通 execution-plan bundle 统一由
`ds_dss_execution_plan` 导入、profile `dss_execution` 投影并由 `ds_execution_plan` 执行。
求解选择冻结在 `inputs/para.parquet`；Normal 使用 `solver=newton` 与 `algorithm=current_injection`，
辐射状与 Newton 保留各自显式参数，调用方只有提供新的 `para` 才会覆盖；`source` 字符串自动识别本地路径、文件 URI 和 HTTPS。Radial 不提供的结果会以
`TENSOREVAL.DSS.EXECUTION.RESULT_UNAVAILABLE` 失败关闭，不会切换求解器或伪造输出。

单 study `.rssbundle` 使用 schema v2，`Run_NEV`
及本批 YYD、IEEE123/IEEE37 FaultStudy、FreqScan、两个 HarmonicT 有序多 study bundle 使用
schema v3；两者都包含 manifest、原始复放 `main.rss`、路径无关的 `managed.rss`、DSS 导入来源和数据资产，并在
原子发布前完成一次自执行。本次完整 catalog 运行时投影审计为 `enabled=255, disabled=0`。
同一最终冻结 CLI 在 `PATH=/nonexistent` 下完成既有 254 包及新增 HWDyn 发布目录包实跑，合计 **255 通过、0 失败**；
16 份带 `island_status` 的结果同时通过语义审计。运行复验与独立数值对标是不同验证。
2026-12-20 两例新增入口的详细量测重新按固定 `1e-3` 对标；原位、独立改名搬移、40 表受管和
隐藏 DSS 来源的默认电压输出逐字节一致。已经位于 `sparrowzz/dss/models` 的
静态化案例不计入这些官方原始入口。`conversion_report.csv` 的 `status` 已同步当前 255 个发布入口；
其余 48 个 `unsupported` 条目保留研究入口的阻塞诊断。CSV 诊断列可能保留首次扫描的历史失败原因，
后续复核发现的新阻塞见本节和相应证据；当前发布状态以 `status`、本节和实际 manifest 为准。

2026-12-20 同时重扫当时剩余 **601 条来源**，没有超时。5 个带 Circuit 且 PSA 可解的未发布入口中，
两项 TnD 的原生 Normal/Newton 快照不收敛，另三项只是电源或线路参数报告片段。
SeasonTarget 的全年诊断还发现 10 个原生缓存过渡小时点：储能已切空闲但仍交付旧放电功率；
同一时钟额外重算后电流误差由约 `8.97e-3` 降至 `1.39e-8`。年度扩展未进入生产代码，
案例保持未发布；不能把这类问题或缺数据统称为“缺新设备模型”。VCCS、VSConverter 与
Generator Model=6 外部模型三类真实模型边界已由最终 CLI 再次确认。详细记录追加在
[同一机器证据](remaining_ordered_parity_2026-12-09.json)的 `existing_model_frontier_20261220`。

2026-12-21 新增原样 `Examples/InductionMachine/Master.DSS`，由调用方显式请求一次
Snapshot，复用既有 IndMach012 模型，发布数变为 **248 / 54 / 546**，剩余 600 条来源。
全部 36 节点、线路/变压器/电源端口、绕组、负荷/电机功率、固定电容 KCL 端口、
损耗及补充 Monitor 数值通过固定 `1e-3`；22 个电机状态通道复用已接受的真实端子量。
原位、搬移、受管、隐藏 DSS 来源的 40 表离线结果逐字节一致，运行仅需 tensoreval。

本例物理时钟为原生初始 0s，ONtime=0.3s 的未来故障不激活，保护状态与原生一致。
PSA 既有交付标签仍为 1s；原生 Snapshot 自动 Monitor 样本为 0，补充数值来自显式
`SampleAll`，不声明自动采样或时间戳等价，也不新增动态模型或扩大动态监测合同。
证据追加到同一[剩余入口机器证据](remaining_ordered_parity_2026-12-09.json)。

同日维护将端子观测的内部身份字段命名并共用量测转换，保持求解和公开表合同不变。
维护后的全库／导入测试、catalog 校验、完整模型 `1e-3` 对标与四种运行方式，
另记在同一证据的 `post_publication_maintenance`；全目录 248 包运行的冻结构建与源码
快照以原发布记录为准。

2026-12-20 继续新增原样 `Examples/Manual/Example2.DSS`，显式 `--study execution` 请求一次 Snapshot，保留
全局 `LoadModel=Admittance` 与全部 6 个永久初始故障；计数变为 **247 / 54 / 547**。
全局导纳使用既有恒阻抗负荷方程，未增加设备模型。全部 42 节点、线路/变压器/源端口、
绕组 V/I/tap、负荷与故障电流、损耗及补充监测量均通过固定 `1e-3`；
原位、改名搬移、受管、无 DSS 来源的 40 表离线默认电压结果逐字节一致。

本例原生 Snapshot 不自动采样 Monitor；监测数值参考在裸 Solve 后显式 `SampleAll` 取得。
PSA 既有 Snapshot 采样时刻为 1s，原生为 0s，因此只声明完整电气快照及补充量测数值验收，
不声明原生自动采样、时间戳或 Monte Carlo 故障选择等价。通用准入继续拒绝时序、
其他 PC 设备、主动控制保护以及定时/临时 Fault 与全局导纳的组合，避免错误套用生命周期。
证据追加到同一[剩余入口机器证据](remaining_ordered_parity_2026-12-09.json)。

2026-12-20 新增原样 `Examples/Manual/Example1.DSS`，由调用方显式 `--study execution`
执行原有 `Duty/Time` 的 **2400 个一秒步长**，没有改成 Snapshot。该条从模型/片段分类转入发布，
因此数量为 **246 / 54 / 548**；未支持入口仍为 54，总记录仍为 848。

冻结 Newton/exact/tol=`1e-10`。全部 43200 个逐时节点值、线路与变压器外部端口 V/I/PQ、
接地回线、绕组 V/I/tap、源端口、负荷与发电机功率、损耗、电容电流/状态和原生 Monitor
均按固定 `1e-3` 验收。原生整批 2400 步与逐步采集的全部 Monitor 及最终物理量完全相等。
原位、搬移、受管和无 DSS 来源的 40 表离线默认电压结果逐字节一致，并等于完整电压轨迹的最后一步；
运行仅需 `tensoreval`。官方 CSV 的大小写差异使用有哈希记录的同字节别名，原 DSS 不改写。
实现只补通用位置参数、显式研究编排、母线身份及外部端口功率输出，没有增加设备模型。
完整重放代码和证据追加到既有[剩余入口机器证据](remaining_ordered_parity_2026-12-09.json)
的 `existing_model_frontier_20261220`。

2026-12-20 新增原样 `Examples/DOCTechNote/ExamplesMaster.dss`，从 `unsupported` 转为
`converted`，数量为 **245 / 54 / 549**，848 条来源记录总数不变。保留原始唯一 Solve，冻结
Newton/exact/tol=`1e-10`；仅补齐通用尾部 Relay DebugTrace 的日志元数据准入，没有增加设备模型。

原始 API 和独立声明 π 参考均按固定 `1e-3` 验收全部 1170 个节点、7470 个线路端口、
560 个变压器物理端口、6 个电源端口及 140 个绕组档位。完整脚本与包含真实 Solve 的
原样依赖入口逐项核对全部 1940 个物理元件的原型导纳和源/负荷声明参数完全一致；独立参考
KCL 小于 `3e-21 A`、功率平衡残差小于 `3e-17 VA`，不读取或拟合 PSA 输出。

原脚本在 Solve 后才声明 68 个 Relay 与 77 个 EnergyMeter，因此保留为尾部轨迹，
不倒灌到已完成研究，不追加 Solve，不声明后续保护动作、计量采样或原生时间戳等价。
5 份官方来源字节不变；原位、改名搬移、受管、40 表离线受管和完整量测电压逐字节一致，
运行仅需 `tensoreval`。完整证据与可重放参考追加到既有
[DOC 家族机器证据](doc_2_2_publication_evidence.json)的 `standalone_master_publication`。

2026-12-19 新增 Celso 光伏示例以及 ADiakoptics 的 IEEE13、IEEE123、EPRI Ckt5、Ckt7、Ckt24
及 IEEE123 的 zone_2 分区，共 12 个原样声明模型入口；其入口文件没有 Solve，由调用方显式要求单次 Snapshot，冻结
Newton/exact/tol=`1e-10`。完整独立参考按固定 `1e-3` 验收全部节点、线路/变压器/源物理端口、
绕组 V/I/物理 tap、光伏相端及回流端，并核对电容、开断、实际 Monitor 和 EnergyMeter。
原始 API 的近零量差异及原生 Newton 不收敛限制分别保留，不宣称这些原始门禁已全部通过。

本轮仅补齐已有设备能力的通用导入与输出：路径和 GIS 坐标资产、严格限定的非电气元数据、
零电流额定值、RegControl 初始 TapNum 的源顺序及跨 Solve 传递、变压器物理导体量测和分组绕组身份。
没有增加设备模型，没有改动潮流方程、案例专用规则或原始 DSS 字节；少量官方路径差异通过
逐一登记的同字节数据别名处理。12 例均完成 40 表原位、改名搬移、受管和离线受管输出字节一致验证，
运行仅需 `tensoreval`。完整参考和可重放验收追加到既有
[机器证据](partial_phase_source_snapshot_publication_evidence.json)的 `existing_model_frontier_snapshot_cases`
和 `existing_model_frontier_snapshot_followup`。

剩余诊断分开处理，不能由“本轮遇到新设备模型”推断其他入口都必须增加模型：

| 阻塞类别 | 已观察到的例子 | 后续判断依据 |
|---|---|---|
| 新设备或外部模型能力 | VCCS、AC/DC VSConverter、Generator Model=6 UserModel | 需要新的设备/外部模型映射及独立数值证据 |
| 已有模型的解析或执行编排 | SeasonTarget 季节曲线与跨控制器编排 | 已诊断原生储能转空闲后沿用旧放电缓存的过渡态；全年原样监测未通过，不发布，也不归类为缺设备模型 |
| 数据、模板或会话上下文 | WindRamp 的 `Windoutput.txt`、未解析的模板变量、依赖此前已加载电路的脚本 | 先取得真实声明和依赖，不能虚构数据或把片段当完整案例 |
| 原生参考后端不收敛 | IEEE9500、两项 TnD 模型 | 保留原生失败证据；IEEE9500 还叠加已有 Generator kVA 属性的映射缺口 |
| 单纯定义文件 | LineCode、Load、Vsource 等公共定义 | 作为依赖或模型资源使用，不单独增加发布数量 |

既往 Snapshot 验收不增加年度时序、ADiakoptics 多 actor 并行或原生时间戳等价声明；本次 Manual 仅声明已验收的 2400 步 Duty。
上述 InductionMachine 批次为 248 个已发布、54 个未支持入口、546 个模型或片段；以下数量保留为历史记录。

2026-12-19 新增原样 `IEEETestCases/4Bus-OYOD-UnBal/4bus-OYOD-UnBal.dss` 声明模型
的单次 Snapshot，冻结 Newton/exact/tol=`1e-8`。原始 API 与完整独立参考均通过固定 `1e-3`，
覆盖全部 12 个对地节点电压、12 个线路端口、8 个变压器物理端口、6 个源端口、4 行绕组 V/I/tap
和 12 个线路导体端子状态；没有减去公共电位来绕过电压门禁。

此前简化变压器组固定了三线侧公共电位，忽略其由不对称线路对地电容确定的物理约束。
现按通用接线与精确线路能力复用已有全导体模型，原先约 5%～7% 的电压差消除；
独立非对称电容夹具直接校验总对地充电电流 KCL，不新增模型、案例 feature 或固定节点规则。
另修复静态 bundle 导入覆盖冻结同名输入的问题，有效单步迭代预算不足以收敛时必须拒绝发布。

公开 `dss_static_newton_v1` 合同的 21 表原位、改名搬移、受管及离线受管电压结果逐字节一致，
运行仅需 `tensoreval`；离线重放同时支持该合同及既有 40 表 Snapshot 执行合同。
来源、完整参考、参数与通用修复回归材料追加到既有
[机器证据](partial_phase_source_snapshot_publication_evidence.json)的 `single_phase_port_model_snapshot_cases`
和 `single_phase_port_model_snapshot_followup`。本例无电容控制、调压器、Monitor、EnergyMeter；
不声明自动控制、计量、年度时序或原生时间戳等价。
当前为 232 个已发布、56 个未支持独立入口、560 个模型或片段；以下数量保留为历史记录。

2026-12-19 新增原样 `IEEETestCases/123Bus/IEEE123Switches.dss` 声明模型的显式单次
Snapshot，冻结 Newton/exact/tol=`1e-8`；DSS 字节、生产求解器和固定 `1e-3` 门槛未改。
覆盖全部 274 个节点、526 个线路端口、40 个变压器物理端口、6 个源端口、12 个固定电容端口
及 24 行绕组 tap，核对 7 个调压器终态。

本例保留 Sw7、Sw8 的实际终端开断及原母线连接，未改成另命名的空接母线。
原生 `IsOpen` 通过显式 `--capture-observations --capture-line-states` 导出，按节点顺序核对
公共投影的 126 个线路、526 个导体端子状态，其中 4 个为开断；另有端子重排、两端部分开断、
闭合和停用线路回归。PSA 常开支路电流/功率为零，原生微小正则电流保留在参考中并实际比较。

独立参考使用完整原生 YPrim 加声明源/负荷参数，不重组开断线路；全网 KCL 小于 `5e-23 A`、
功率平衡残差小于 `6e-19 VA`。原始 API 的两项近零线路功率失败独立保留，不声明其完整门禁通过；
原始 API 的固定电容端口及开断状态补充门禁通过。
原位、改名搬移、受管、40 表离线受管及全量测电压字节一致，运行仅需 `tensoreval`。
本例无 Monitor/EnergyMeter，仅验证单 Snapshot 电气、档位及开断终态，不声明动作时序、
年度轨迹或原生时间戳一致。完整来源、参考、失败记录及重放材料追加到既有
[机器证据](partial_phase_source_snapshot_publication_evidence.json)的 `open_switch_model_snapshot_cases`
与 `open_switch_model_snapshot_followup`。
本轮 29 项参考、165 项 CLI、99 项目录和 64 项 PSA 契约测试通过；231 个 bundle
实际运行生成 421 张结果表，16 项结果审计通过，231 个公开投影全部启用。
新包完整隔离重放通过；当前生成器在旧 Ckt24/Ckt5/Ckt7/IEEE123/IEEE34 Mod1/Mod2 六例中
逐值重现参考与默认观察量，原始 API 通过或失败状态保持。1468 份官方源文件集合与哈希不变。
当前为 231 个已发布、56 个未支持独立入口、561 个模型或片段；以下数量保留为历史记录。

2026-12-19 新增原样 `IEEETestCases/34Bus/ieee34Mod1.dss` 与 `ieee34Mod2.dss`
声明模型的显式单次 Snapshot，冻结 Newton/exact/tol=`1e-8`；源文件和生产求解器未改。
两例分别覆盖全部 95/138 个节点、160/246 个线路端口、各 40 个变压器物理端口、
6 个源端口及 12 个固定电容端口。每例 8 个变压器的 24 行绕组 tap 全部核对，
覆盖 6 个 RegControl 的终态；原始 API 与独立精修参考均通过固定 `1e-3` 门槛。

独立参考复用声明 π 线路与显式三角形负荷支持；全网 KCL 小于 `6e-23 A`，
功率平衡残差小于 `8e-19 VA`。离线重放按冻结证据核对原始 API 的通过或失败状态，
此前案例的原始失败仍保留；不再把“原始 API 必须失败”作为参考验收条件。
Mod1/Mod2 使用文件中原有的集中负荷与中点母线，不声明新增连续分布负荷模型。

原位、独立改名搬移、受管、40 表离线受管及完整量测电压输出逐字节一致；运行仅需
`tensoreval`。本批没有 Monitor 或 EnergyMeter，只验证单 Snapshot 电气及档位终态，
不声明年度轨迹、自动控制队列全过程或原生时间戳一致。完整参考、原始 API、来源和重放材料
追加到既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)的
`distributed_load_model_snapshot_cases` 与 `distributed_load_model_snapshot_followup`。
本轮 28 项参考、165 项 CLI、99 项目录和 64 项 PSA 契约测试通过；230 个 bundle
实际运行生成 420 张结果表，16 项结果审计通过，230 个公开投影全部启用。
两例完整隔离重放通过，原始 API 的固定电容端口也逐项重跑；旧 Ckt24/Ckt5/Ckt7/IEEE123
四例参考逐值重现，原始失败状态保留；两种反向篡改的冻结状态均被拒绝。
1468 份官方源文件哈希不变，严格源文件集合重建两包字节一致。
当前为 230 个已发布、56 个未支持独立入口、562 个模型或片段；以下数量保留为历史记录。

2026-12-19 新增原样 `IEEETestCases/123Bus/IEEE123Master.dss` 声明模型的一次显式 Snapshot，
冻结 Newton/exact/tol=`1e-8`。全部 278 个节点、526 个线路端口、40 个变压器物理端口、
6 个电源端口及 12 个固定电容端口通过固定 `1e-3` 门槛；8 个变压器的 24 行绕组 tap
全部核对，覆盖 7 个 RegControl 的最终档位。源文件和 PSA 生产求解器未改。

离线参考显式使用 `--line-precision declared_pi --allow-delta-loads`，以声明线电压、功率
和线圈关联关系表示单相线间/三相三角形负荷模型 1～5；默认参考合同仍拒绝三角形负荷。
本例有 7 个单相线间负荷，参考生成器同时通过非平衡三相、端子重排和低/中/高电压段的独立验证；
二相与开断负荷继续失败关闭。三角形绕组观测量按绕组位置及 Lead/Lag 对应相邻导体，
再还原成物理端子 V/I/PQ 核对，未把线圈标签直接等同于原生端子相号。
独立参考全网 KCL 小于 `7e-23 A`，功率平衡残差小于 `5e-19 VA`；
原始 API 的两个近零线路功率失败继续保留，不作为原始 API 门禁通过声明。

原位、独立改名搬移、受管及 40 表离线受管输出逐字节一致，运行只需 `tensoreval`。
本例没有 EnergyMeter 或 Monitor；只验证单 Snapshot 的电气与档位终态，不声明年度时序、
控制队列全过程或原生 hour/sec 时戳一致。可重跑参考、全部量测、控制和原始失败记录见既有
[机器证据](partial_phase_source_snapshot_publication_evidence.json)的 `delta_model_snapshot_cases`
与 `delta_model_snapshot_followup`。本轮 28 项离线参考、165 项 CLI、99 项目录及 64 项 PSA
契约测试通过；228 个 bundle 实际执行生成 418 张结果表，16 项结果审计通过，公开投影全部可用。
新包完整隔离重放通过；当前生成器对旧 Ckt24/Ckt5 默认参考及 Ckt7 声明 π 参考逐值重现，
1468 份锁定上游文件哈希不变。
当前为 228 个已发布、56 个未支持独立入口、564 个模型或片段；以下数量及未发布结论保留为历史快照。

2026-12-19 新增原样 `EPRITestCircuits/ckt7/Master_ckt7.dss` 声明模型的独立单 Snapshot，
冻结 Newton/exact/tol=`1e-8`，未修改生产求解器、官方 DSS 字节或固定 `1e-3` 门槛。
覆盖全部 2452 个节点、4456 个线路端口、776 个变压器物理端口、6 个电源端口及 12 个电容端口，
并逐项核对两个 CapControl 的电容终态。一个 EnergyMeter 仅验证未采样初态，
原生 10 个最大值寄存器的 `-1e50` 哨兵与 PSA 归零分开记录；不声称区域寄存器或年度轨迹等价。
本例没有 RegControl 或 Monitor，不据此增加相应功能声明。

离线独立参考显式选 `--line-precision declared_pi`：从原生 binary64 的线路 R/X/C、长度和
基频在 Decimal 中重组闭合 π 线路，保留未被双精度大串联导纳表达的微小并联电容；其他元件
沿用原生 YPrim 与声明源/负荷参数。原型系数另作舍入一致性校验，额外中性导体、非基频、
开断及 LongLineCorrection 分布参数模型拒绝。通用三相空载线路的解析充电功率回归
验证该参考，不以 PSA 结果拟合；旧默认 YPrim 精修保持原合同。
原始 API 及原 YPrim 精修各有 6 项近零线路功率失败，均继续保存，不宣称它们通过。
声明 π 参考的完整 KCL 小于 `3e-22 A`、功率平衡残差小于 `5e-18 VA`，
全部节点和端口仍按固定输出门槛比较；仅原生已接受控制终态被用于电气精修，PSA 控制终态另行核对。

原位、独立改名搬移、受管及 40 表离线受管的电压 Parquet 逐字节一致；搬移时隐藏实际转换输入
和原候选目录，离线执行时再隐藏全部 DSS 源。运行只需 `tensoreval`，不依赖 Python/OpenDSS。
来源、完整通过/失败结果、可重跑生成器、文件集合及哈希保存在既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)
的 `declared_pi_model_snapshot_cases` 和 `declared_pi_model_snapshot_followup`。
本轮 24 项离线参考、165 项 CLI、99 项目录和 64 项 PSA 契约测试通过；
227 个 bundle 全量实际执行通过，生成 417 张结果表，16 项结果审计通过；
公开投影为 227 个启用、0 个禁用。新版工具默认模式对旧 Ckt24/Ckt5 两例完整重跑，
冻结参考逐值一致；1468 份锁定上游文件哈希不变。
当前为 227 个已发布、56 个未支持独立入口、565 个模型或片段；以下数量保留为历史快照。

2026-12-18 新增原样 `EPRITestCircuits/ckt24/master_ckt24.dss` 与
`EPRITestCircuits/ckt5/Master_ckt5.dss` 声明模型的独立单 Snapshot，冻结 Newton/exact/tol=`1e-8`。
通用编译路由改按静态准入能力决定是否使用严格执行计划，保留所有曲线、监测与计量定义及源资产；
已有静态转换契约保持。另修复 Snapshot 忽略 CapControl FOLLOW 信号的问题，负荷时序倍率仍不参与静态计算。
两例覆盖全部 7522/3437 个原生节点、13022/5674 个线路端口、3712/2372 个变压器端口、
全部源、0/6 个电抗器端口及 18/24 个电容端口；Ckt5 额外 36 个声明节点仅关联停用设备，逐项证明为零。
原生 YPrim 加声明参数的完整高精度独立求解通过固定 `1e-3`，raw API 的近零功率失败继续保留。

Ckt24 的 35 个原生监测数值通道通过显式查询对比；自动监测缓冲区原为零样本，未声称样本数相同。
PSA 单 Snapshot 结果时标为 `time=1.0`，本轮不声明与原生 hour/sec 时间戳一致。
电表只验证未采样初态；原生最大值哨兵 `-1e50` 与 PSA 初态归零单独记录，不声称二者数值相等。
这两个包不代表年度曲线、自动监测缓冲区或动态计量轨迹已完整对标。
原始 21/13 项源资产逐字节保持，原位/改名搬移/受管/40 表离线受管输出一致，运行只依赖 `tensoreval`。
当前 226 个已发布、56 个未支持独立入口、566 个模型或片段。来源、完整端口、控制终态与重跑参数
记录在既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)的 `model_snapshot_cases`
及 `model_snapshot_followup`；以下各批结论为历史记录。
本轮 2716 项 PSA、165 项 CLI、99 项目录、20 项离线验证测试全部通过；226 个 bundle
运行生成 416 张结果表、16 项结果审计通过，226 个公开投影全部可用。新旧两批完整重跑通过，
原生求解在临时源根副本执行，并于验前验后核对完整文件集合，防止 DebugTrace 污染发布资产。

2026-12-18 新增 TnD Transmission 与 ckt24 的 `Torn_Circuit/zone_2/master.dss` 独立
Snapshot，冻结已有 Newton/exact 与 `tol=1e-8`，未改上游 DSS、门槛或生产求解逻辑。
分别覆盖 3440/4514 个节点、5680/7724 个线路端口、2372/2460 个变压器端口、
全部源端口及 24/12 个固定电容端口，均通过原有归一化 `1e-3` 门槛。
固定电容使用公开投影的 `shunt.g/b` 与实际 PSA 电压核对全部端口，不以空的电容状态表代替验收。

本批参考是原生 `YPrim` 加声明源/负荷参数的完整网络独立精修，未读取或拟合 PSA 结果。
原始 C-API 仍有 2/9 项近零功率比较失败；其电流与功率接口的缓存工作点不一致，另有
原生有限源约 `3.4e-10 rad` 的相位数值偏移。精修不是原始 API 门禁通过的证明，两套结果分开保留。
离线验证器见 [`refine_dss_reference.py`](../../../psa/ci/refine_dss_reference.py)：用 Decimal 60 位
工作向量检查全网 KCL 和功率平衡，输入原型及导出数值仍为 binary64，不宣称提高源参数精度。
原位、改名搬移、受管、40 表离线受管及完整测量的电压输出逐字节一致；运行只依赖 `tensoreval`。
当前 224 个已发布、56 个未支持独立入口、568 个模型或片段；仅为分区独立 Snapshot，
不代表 A-Diakoptics 并行或完整 ckt24 的年度曲线、监测与计量均已支持。
详细证书、raw 失败、覆盖和生成脚本保留在既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)
的 `refined_snapshot_followup` 与两个新增 `cases` 中；以下各批数量和未发布结论保留为历史记录。
本轮 11 项离线参考测试、163 项 CLI 测试、99 项目录测试及全部 224 个 bundle 运行通过，
生成 414 张结果表，完成 16 项结果审计；224 个公开投影全部可用。完整数值重跑入口见
[`replay_dss_reference_acceptance.py`](../../../psa/ci/replay_dss_reference_acceptance.py)，辅助读取器源码与构建材料保存在同一机器证据。

2026-12-18 精度跟进：既有 Ckt5 zone_2 的公共 `tol` 冻结为 `1e-8`，默认迭代上限保持 100。
2332 个节点、3830 个线路端口、1656 个变压器端口、源功率、损耗及全部电容终态通过原有
`1e-3` 门槛；原位、搬移、受管与 40 表离线受管输出逐字节一致，原始 DSS 和脚本保持原样。
通用导纳到传输矩阵换基已改为稳定恒等式，防止低阻抗线路产生伪并联项；输入 Y 自身的
舍入误差仍会保留。TnD 与 ckt24 zone_2 的原始 OpenDSS 近零功率对比仍独立记录，未晋级发布。
2715 个 PSA、163 个 CLI、99 个目录测试及全部 222 个包运行和公开投影审计通过。
最新证据见既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)的
`low_impedance_precision_followup`；历史默认容差异常继续保留，不当作新参数的验收结论。

2026-12-18 新增原样 `IEEETestCases/NEVTestCase/NEVMASTER.DSS` 的独立 Snapshot，明确冻结
Newton/exact。全部 378 个节点、1076 个线路/电抗器端口、68 个变压器端口、6 个电源端口和
24 个电容端口通过固定 `1e-3`；默认电压表有 192 个普通相节点，其余导体通过详细端口表核对。
PSA 摘要统计全部物理支路；OpenDSS `Circuit.Losses` 不计这 94 个并联接地电抗器，因此用
原生 Line+Transformer+Reactor 同范围求和对标，并另核对原生 Circuit.Losses 的统计关系。
原位、改名搬移、受管及 40 表离线受管的电压输出逐字节一致，运行只依赖 `tensoreval`。
负荷 `xfkVA=0` 的通用导入语义及跨命令属性结算已修复，无案例专用生产分支。ckt24 zone_2
仍未通过近零线路功率门槛；完整 ckt24/ckt5 的曲线、监测及计量语义未闭合，均未发布。
当前 222 个已发布、56 个未支持独立入口、570 个模型或片段。全导体对标及本轮边界记录在
既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)的 `full_conductor_snapshots`
及 `load_allocation_followup`。该包不代表既有 Normal 全导体详细输出问题已解决。

2026-12-18 本轮三个候选中，新增 Ckt7 `Torn_Circuit/zone_2`、`zone_3` 两个原始声明模型。
分别覆盖 1178/518 个节点、2090/930 个线路端口和 452/180 个变压器物理端口，源 V/I/PQ、
总功率、损耗及全部电容终态通过固定 `1e-3`。冻结公共 Normal/current_injection/exact；原位、
改名搬移、受管及四十表离线受管输出逐字节一致，运行仅需 `tensoreval`。
TnD Transmission zone_2 剩余约 0.038 VA 的近零线路功率比较未过门槛，未发布，未修改源文件或放宽阈值。
最终 2711 个 PSA、162 个 CLI 测试及 221 个包实际运行全部通过，公开 DataFrame 投影禁用数为 0。
单相调压器与旁路线的通用归并已补齐，两个旧 J1 包继续输出 4259 行；全目录运行子进程使用空 PATH。
当前为 221 个已发布、56 个未支持独立入口、571 个模型或片段。本轮源字节、执行哈希与未通过项
记录在既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)的 `publication_batch`。

2026-12-18 继续新增未修改的 `Examples/ADiakoptics/EPRI_Ckt5-G/Torn_Circuit/zone_2/master.dss`，
显式选择独立 Snapshot，冻结已有 Normal 算法和 `line_model=exact`。manifest 的 `solver=normal`
对应参数表的通用内核路由 `solver=newton` 与实际迭代算法 `algorithm=current_injection`。
全部 2332 节点、3830 线路端口、414 台变压器的 1656 个物理端口及源 V/I/PQ、总功率、损耗和
三组电容关闭终态均通过固定 `1e-3` 门禁。原位、改名搬移、受管和全部 DSS 不可见时的 40 表离线
受管输出逐字节一致，运行只依赖 `tensoreval`。未修改生产求解逻辑，也不代表并行 A-Diakoptics。
详见既有[机器证据](partial_phase_source_snapshot_publication_evidence.json)中 `epri-ckt5-zone2`。
以上为原引擎的历史验收。通用开关线路修复后，Ckt5 在默认容差下曾有四个近零功率比较
未过固定门槛；当前已冻结公开 `tol=1e-8` 并重新完成全端口门禁。各轮参数与证据分别保留。

2026-12-18 新增 `Examples/ADiakoptics/IEEE_13_Bus/Torn_Circuit/zone_2/master.dss` 与
`Examples/ADiakoptics/IEEE_123_Bus-G/Torn_Circuit/zone_3/master.dss`。两个原始声明模型均由调用方
显式请求独立 Snapshot，保留冻结的三路单相边界电源；不代表 A-Diakoptics 并行迭代。
修复潮流接地有限源向未连接相盖章的问题后，全部 19/52 节点、32/98 个线路端口及源 V/I/PQ、
总源功率和损耗通过固定 `1e-3` 门禁。统一冻结 Newton 与 `line_model=exact`，常规、受管、
改名搬移以及全部 DSS 不可见时的四十表离线受管输出逐字节一致，运行只依赖 `tensoreval`。
见[机器证据](partial_phase_source_snapshot_publication_evidence.json)。原有模型片段分类由 576 降为 574，
已发布数由 216 增为 218，尚未支持的独立入口仍为 56。

2026-12-18 新增未修改的 `Examples/InverterTechNote/kWRated/11_2_kWRatedViolation.dss` 和
`Examples/InverterTechNote/ReactivePower/11_3_ReactivePowerViolation.dss`，分别保留 10/15 个
Solve epoch 和 24 点轨迹，冻结 Normal、`line_model=exact` 与原生精度 `tol=1e-4`。
两例默认导出末态电压；验收通过同一投影和执行计划显式选择完整 Monitor、储能、源功率与汇总，
逐点比较实际落盘的 Parquet。固定归一化误差门槛 `1e-3`、能量误差门槛 `2 Wh`，
未放宽数值门禁。原位和隐藏采集根后的改名搬移输出逐字节一致。运行仅依赖 `tensoreval`；
Python 仅用于离线独立参考和验收。来源、哈希、逐项误差和边界见
[机器证据](storage_invcontrol_publication_evidence.json)。

2026-12-18 已修复 7 个旧 schema-v3 sequence bundle 的冻结输入兼容问题。五张表缺少
当前模板新增列，其他历史列值也存在导入版本差异，因此从未修改的包内原始 DSS 完整重建
48 张输入，保留研究阶段、状态衔接及公开结果列表。七例常规、受管及改名搬移执行均通过；
Parquet 按稳定键核对，非浮点值一致，归一化数值差异不超过 `1e-12`，微小相量的无定义相角
单独记录。新增回归直接执行发布包的冻结表，避免重新投影掩盖旧资产失配。
完整来源、逐表比较及重建摘要见[兼容修复证据](sequence_frozen_input_compatibility_evidence.json)。

2026-12-09 新增未修改的 `Examples/CIM/IEEE13_CDPSM.dss`，固定 Newton 与精确线路模型。
两个原生 Snapshot 各比较全部 57 个节点（包含通过绕组电流恢复的非零中性点）、
24 个绕组相端口、源功率、损耗和控制／储能终态，最大归一化复电压误差为 `5.12e-4`。
原位与改名搬移结果逐字节一致。边界和可复核证据见
[`cim_ieee13_publication_evidence.md`](cim_ieee13_publication_evidence.md)。

同日继续发布北美低压网 `Master.dss` 与 `SecPar.dss`，各比较全部 1170 个原生节点及
70 台变压器的 420 个物理相端口 V/I/PQ，源功率和损耗均通过固定 `1e-3` 门禁。
两个 bundle 均冻结显式 Newton 与精确线路模型，原位和改名搬移结果逐字节一致。
详见 [`lv_north_american_publication_evidence.md`](lv_north_american_publication_evidence.md)。

同日继续发布官方 `SnapShot_wattvar.dss` 的显式 Snapshot，保留无 Solve 模型原始字节，
使用 `ds_newton_raphson_pf` 和 `exact`。原始点及十二个 VARMAX 辐照度变体由静态和执行计划
双入口比较全节点、PV／源功率与损耗，覆盖容量圆交点和精确曲线断点。
原位与改名搬移输出逐字节一致；VARAVAL 单成员与新 QSTS 保持拒绝。
详见 [`wattvar_singleton_publication_evidence.md`](wattvar_singleton_publication_evidence.md)。

同日继续发布Civanlar原始无Solve模型：显式Snapshot通过新
`project_dss_snapshot_execution_plan`／`dss_snapshot_execution` 进入既有40表执行门面。
同会话裸Solve保留三条联络线断开；显式模式切换的全闭合结果另作反例。
全部51节点、114线路相端口及16控制器完成原生门禁，原位／改名搬移输出一致；
详见 [`civanlar_snapshot_publication_evidence.md`](civanlar_snapshot_publication_evidence.md)。

同日按序检查北美低压网、IEEE9500 和四个 DOCTechNote 入口的首轮证据见
[`remaining_ordered_parity_2026-12-09.json`](remaining_ordered_parity_2026-12-09.json)。
未通过的入口继续保留 unsupported；IEEE9500 原始脚本在固定原生版本中也未收敛。

本批新增 `Run_IEEE123Bus_GFMDaily` 和 `Run_IEEE123Bus_GFMWholeDaily` 两个 schema-v2
bundle。两者均保留官方 25 次求解，分别输出 31/49 条 typed `island_status`；当前状态分布为
31/49 条 `ENERGIZED_CONVERGED`，`DEENERGIZED_NO_REFERENCE` 和
`GFM_CAPACITY_INSUFFICIENT` 均为 0，未把 capacity 结果重标为普通收敛。原位置和改名搬移后的
`bus_phase`/`island_status` Parquet 输出逐字节一致，完整来源、适用 native 数值窗口、哈希、
范围边界和未实施项见
[`gfm_ieee123_qsts_publication_evidence.md`](gfm_ieee123_qsts_publication_evidence.md)。

本批继续发布两个 `Run_IEEE123Bus_GFMDailySwapRef` 和一个带 `AmpLimit=500` 的
`Run_IEEE123Bus_GFMDaily` schema-v2 bundle。两个 SwapRef 入口均锁定
Storage→PVSystem→Storage 的已完成求解边界所有权；AmpLimit Daily 至少出现一条 typed
`i_limited=true` 记录，最终状态分布为 29 条 `ENERGIZED_CONVERGED` 和 2 条
`GFM_CAPACITY_INSUFFICIENT`，没有把全支路限流重标为普通收敛。三个入口各完成 25 次求解、
原位置和改名搬移执行以及精确线路模型的有界
OpenDSS 数值门禁。完整源身份、release、manifest、结果哈希、限流证据和非目标范围见
[`gfm_ieee123_swapref_amplimit_publication_evidence.md`](gfm_ieee123_swapref_amplimit_publication_evidence.md)。

本批补齐 IEEE8500 `Run_8500Node_GFMSnap`、`Run_8500Node_GFMDaily` 与
`Run_8500Node_GFMDailySmallerPV` 三个 failure-aware schema-v2 bundle，统一冻结 Newton、
`line_model=exact` 和有序三结果 `bus_phase,island_status,solve_attempt`。Snapshot 保留
`SOLVED → CLASSIFIED_TERMINAL → SOLVED`；两个 Yearly 入口分别完整发布 25 与 97 次 attempt，
owner 序列均为 `null → null → Storage.mystorage → null`，没有 generic failure。Daily 输出
213,500/33/25 行，原位置执行 203.99 秒、最大 RSS 1,587,314,688 字节；SmallerPV 输出
828,380/129/97 行，执行 413.59 秒、最大 RSS 3,086,827,520 字节。两者的改名搬移结果均与
原位置 Parquet 逐字节一致，独立再生成的 19 个 bundle 文件也逐字节一致。完整来源、manifest、
审计、哈希和范围边界见
[`gfm_ieee8500_publication_evidence.md`](gfm_ieee8500_publication_evidence.md)。

本批新增 `Examples/IBRDynamics_Cases` 下三个 IEEE123 GFM Dynamic schema-v2 bundle，统一冻结
V14、Newton、`line_model=exact`、`psa_gfm_approx_v1`、`numerical_parity=false` 和上游提交
`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`。Daily 完成 201 个采样并输出
57,084/201/405 行 `bus_voltage/gfm_state/island_status`；CannotPickUpLoad 与 CurrentLimit
均在 Dynamic step 0 形成容量终止，输出 50,652/1/205 行，后者额外锁定 `i_limited=true`。
三个入口的 source、原位 bundle 和改名搬移 bundle 均通过 V14 语义审计且三张 Parquet 逐字节一致；
两次独立生成的 33 个文件也逐字节一致。固定 GFM 发布清单由此达到 15/15。

Item 11 又从同一固定源树统一重建十五例两轮，并完成 30 次原位执行、30 次改名搬移执行和
270/270 个编排阶段审计；目录保持 848 行、202 个已发布入口、68 个 unsupported 入口和
578 个非独立入口。独立仓库内同步的记录摘要、机器记录摘要和 `psa_gfm_approx_v1` 边界见
[`gfm_fifteen_final_audit_completion.md`](gfm_fifteen_final_audit_completion.md)。

上一批新增 [`DG_Prot_Fdr.rssbundle`](IEEETestCases/DG_Protection/DG_Prot_Fdr.rssbundle)，原样保留
官方 Snapshot、三相 Fault、`Transformer.Tg` 端子 2 开路和全部禁用保护对象。原位置与改名搬移
执行都输出 26×11 电压表且逐字节一致；显式 `line_model="exact"` 的 26 节点 OpenDSS 门禁最大
复电压相对误差为 `0.005259176861490091`，故障母线低电压最大绝对幅值为
`0.0765114979168519 V`。完整来源、端子/控制状态、哈希和搬移证据见
[`dg_protection_publication_evidence.md`](dg_protection_publication_evidence.md)。本发布不触碰或声明
GFM 能力。

上一批两个新案例的阶段、数值、哈希和搬移复跑记录见
[`multi_study_sequence_batch_publication_evidence.md`](multi_study_sequence_batch_publication_evidence.md)。NEV 首次以
schema v3 保存 `Snapshot → FaultStudy → Harmonic` 有序研究；WATTPF 是从 model-only 入口显式提升并完成
OpenDSSDirect 数值对标的 Snapshot bundle。

本批新增 [`Auto1bus.rssbundle`](Examples/AutoTrans/Auto1bus.rssbundle) 和
[`Auto3bus.rssbundle`](Examples/AutoTrans/Auto3bus.rssbundle)，两者均原样保留官方 8 个 Solve epoch。
故障 epoch 复用已收敛全导体状态计算 Fault.test 电流；非故障 epoch 对标公共母线复电压、三台
单相三绕组变压器的绕组 V/I 和复损耗。完整来源、误差、manifest、release 与搬移哈希见
[`autotrans_multi_epoch_publication_evidence.md`](autotrans_multi_epoch_publication_evidence.md)。

本批新增 [`AutoAuto.rssbundle`](Examples/AutoTrans/AutoAuto.rssbundle)，原样保留官方三相三绕组
AutoTrans 的 8 个 Solve epoch。改造只接受 OpenDSS 原生 `s/w/d` 作为既有
`series/wye/delta` 的等价拼写；错误绕组顺序及其他拓扑仍失败关闭。原地与采集根不可见时的
搬移执行均返回 96 行电压且逐字节一致，完整数值和哈希证据续记在同一 AutoTrans 证据文件。

本批新增 [`Master_NoPV.rssbundle`](EPRITestCircuits/epri_dpv/K1/Master_NoPV.rssbundle)，保留 EPRI
K1 官方单 epoch ExecutionPlan、8 个 Monitor 和 1 个 EnergyMeter。原地与改名搬移执行均返回
1,750 行电压且逐字节一致；全部公共节点相量的最大缩放误差为 `0.00825964194813738`，低于
`1%` 门限。T2 RegControl 仍以稳定 Warning 声明为未支持边界，详见
[`epri_k1_no_pv_publication_evidence.md`](epri_k1_no_pv_publication_evidence.md)。

本批新增 [`Master.rssbundle`](Examples/Microgrid/ISource/Master.rssbundle)，原样保留 ISource
微电网的 Snapshot 初始化、端口 2 开路、Monitor 声明和 24 步 Daily 求解。25 次 Newton 求解
全部收敛，原位与改名搬移执行都输出 1,025×11 的电压表且逐字节一致。带电节点最大归一化
复电压误差为 `7.851799552545358e-5`；开路后的 6 个孤岛相位和 3 个 ISource 按去电状态及
OpenDSS 数值残差上限锁定。完整范围、哈希和边界见
[`isource_microgrid_publication_evidence.md`](isource_microgrid_publication_evidence.md)。

本批新增两个 IEEE123 GFM 四 epoch bundle，覆盖开关动作、GFL/GFM 模式切换和恢复/重复求解。
两者在原目录与改名搬移目录的输出逐字节一致，并对全部 epoch 完成 OpenDSS 电压和 Storage
复功率门禁。完整范围边界、误差和哈希见
[`gfm_multi_epoch_publication_evidence.md`](gfm_multi_epoch_publication_evidence.md)。

最终 release 在原目录和搬移目录重跑这六个已提升的 schema-v3 bundle，公开结果列表和行数均
保持不变；每个 bundle 都冻结 48 个输入。YYD、IEEE123/IEEE37 FaultStudy 与 FreqScan 输出逐文件
字节一致；两个 HarmonicT bundle 的稳定键、schema 和非浮点值一致，独立浮点重算差异小于
`1e-12`。完整阶段和表形状见上述证据。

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
[`numerical_comparison.csv`](numerical_comparison.csv)。计算公式为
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

## 与 PSA 当前能力的交叉评估

对基线失败的 249 个独立入口所做的二次诊断和 PSA 能力证据交叉审计见
[`capability_coverage_audit.md`](capability_coverage_audit.md)。该审计不再把首诊断等同于根因：
它列出 12 个优先入口的最新定向复测状态、8 个需要继续闭合完整脚本语义的候选，并记录对
路径类失败做最小修正后暴露出的第二层诊断。

后续 8 个候选中，IEEE34 的两个入口、三个 IEEE123 入口和 IEEE37 已完成正式改造、数值门禁
和 bundle 发布。剩余的 YYD 完整入口继续暴露 Direct/BatchEdit/Fault continuation 的求解边界。
InductionMachine 的 `LoadShape Action=Normalize`、固定步长连续时钟、Snapshot 初始化、保护动作和
Monitor/报告副作用现已完成重新验证，发布结果见“第二十二轮”记录。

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

### 第四轮实施结果

2026-10-22 又发布三个 IEEE-TIA 完整分相入口。多绕组归一化现在把单相 Delta 一次侧的两个正相
端子识别为同一线圈端口，并保留两个次级半绕组在单相铁芯轴上的互阻抗；`Dump` 作为只读报告命令
记录为省略副作用。

| 官方入口 | 执行规模 | OpenDSS 数值门禁 |
|---|---|---|
| `Examples/Scripts/IEEE-TIA-LV Model/master_small.dss` | 23 条语句，1 个 Snapshot epoch | 9 个节点全部匹配；电压最大相对误差 `2.41e-6`，绕组功率最大相对误差 `9.05e-5`，复损耗相对误差 `1.82e-4` |
| `Examples/Scripts/IEEE-TIA-LV Model/master_large.dss` | 56 条语句，1 个 Snapshot epoch | 31 个节点全部匹配；电压最大相对误差 `2.85e-6`，绕组功率最大相对误差 `2.62e-5`，复损耗相对误差 `5.71e-5` |
| `Examples/Scripts/IEEE-TIA-LV Model/Split-Phase_IEEE_TIA.dss` | 22 条语句，1 个 Snapshot epoch | 7 个节点全部匹配；电压最大相对误差 `2.13e-6`，绕组功率最大相对误差 `3.96e-5`，复损耗相对误差 `7.34e-5` |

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
`1e-3` 门限。逐入口数据见 [`numerical_comparison.csv`](numerical_comparison.csv)。

Daily Volt-Watt 在第九轮按完整 24 时点门禁发布其中 6 个入口；当时未通过的 3 个固定 PF
变体已在第十轮闭合停机状态 P/Q 联动并发布。固定 PF、没有 InvControl 的 `PFPriority` 与 kvar/kVA 限值组合已在第十三轮闭合并发布；
带 InvControl 的 `PFPriority` 组合在本轮仍需独立语义和数值门禁；第二十三轮已闭合其中 4 个
单 PV、单 Volt-Watt 官方入口。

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
[`numerical_comparison.csv`](numerical_comparison.csv)。第九轮已发布 3 个 Daily Volt-Var、
1 个 Daily VV_VW 和 1 个本地最小电压监测入口；其余监测、Daily、多 DER、Storage 和组合控制
仍按各自数值门禁判定。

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
逐入口数据见 [`numerical_comparison.csv`](numerical_comparison.csv)。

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

### 第十五轮实施结果

2026-10-24 修复 InvControl 的 `ActivePChangeTolerance` 唯一属性前缀导入。官方入口使用
`activeP=0.00001`；RawDss 按 schema 将该前缀规范为 `activepchange_tolerance`，PSA 原先只读取
无下划线拼写，因而错误采用默认值 `0.01` 并提前结束 Volt-Watt 控制迭代。导入器现在同时识别
完整属性名和该规范化拼写，并用回归测试锁定执行计划中的控制容差。

`Examples/InverterModels/PVSystem/InvControl/volt-watt/Daily_voltwatt_PMPPPU_wattP_kVAlimitation-2.dss`
已从未修改的官方入口重新生成 bundle 并独立自执行，得到 24 个时点、72 行三相电压。与
OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 比较时，节点和时点全部匹配，复电压最大相对误差为
`1.02725e-6`，PV 复功率绝对误差/额定容量为 `1.46549e-5`，均低于 `1e-3` 门限，现已发布。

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
[`numerical_comparison.csv`](numerical_comparison.csv)。其中 AVG/RAVG 入口复用既有的
`Voltage_CurveX_Ref` 和 `AvgWindowLen` 运行合同，DRC 的动态无功电流窗口仍独立使用
`DynReacAvgWindowLen`。

### 第二十一轮 release 全量复扫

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

### 第二十二轮 InductionMachine Dynamic 闭环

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

### 第二十三轮 PFPriority 与 MonitoredVoltage 闭环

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
逐入口原始指标见 [`numerical_comparison.csv`](numerical_comparison.csv)。发布总数由 119 增至
125，尚未发布数由 140 降至 134。

### 第二十四轮 Storage DebugTrace 与 EffCurve 闭环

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

### 第二十五轮 59N 与 SolarRamp-Mack 闭环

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
[`numerical_comparison.csv`](numerical_comparison.csv)。

### 第二十六轮 IEEE123 逆潮流调压器

2026-10-28 重新扫描旧报告中以 `READ.DSS.RETAINED_SOURCE_ONLY` 为首诊断的独立入口，
`IEEETestCases/123Bus/RevRegTest.dss` 已能严格转换为 488 条语句、5 个 execution epoch，并生成
Newton portable bundle。两个 Snapshot epoch 和三个各 24 步的 Daily epoch 共形成 74 个求解
时点、20,572 行相电压；bundle 在独立结果目录自执行成功。

OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 逐时比较全部 278 个节点，节点身份和时点全部一致，
复电压最大/RMS 相对误差为 `1.43082e-5`/`2.39518e-6`，最大绝对误差为 `0.034904 V`。
7 组 RegControl 的 518 条逐时 tap 状态全部一致；最终 `reg4a/reg4b/reg4c` 在反向功率下均回到
中性档。发布总数由 134 增至 135，尚未发布数由 125 降至 124。

### 第二十七轮 StorageControllerTechNote 首批闭环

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

### 第二十八轮 StorageControllerTechNote 迭代控制闭环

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

### 第二十九轮 InverterTechNote Storage kVA 阈值闭环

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

### 第三十轮未发布入口分层复扫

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
[`capability_coverage_audit.md`](capability_coverage_audit.md)。

### 第三十一轮 Dynamic 原生命令 lowering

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

### 第三十二轮 Dynamic Daily 启动与绝对时钟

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

### 第三十三轮 Native `SafeVoltage=0` 合同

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

### 第三十四轮 Native 默认 GFL 与惰性 GFM monitor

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

### 第三十五轮 Snapshot 初始化后的惰性 PV Daily 证明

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

### 第三十六轮 Snapshot→Dynamics 中惰性的 EnergyMeter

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

### 第三十七轮 Dynamic V13 Monitor 与 IEEE123 GFL Daily 发布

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

### 第三十八轮 Stevenson Generator Model 3 Snapshot 发布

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

### 第三十九轮 IEEE8500 P174 360 kW PV Duty 发布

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

### 第四十轮 AutoHLT 8-epoch 三绕组变压器发布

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

### 第四十一轮 Ckt7 8760 点 Yearly 发布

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

### Ckt7 发布后的候选扫描

[`candidate_scan_2026-11-04.json`](candidate_scan_2026-11-04.json) 使用按相同发布 feature 构建并增加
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

### 第四十二轮 GFMSnap-B 失电孤岛两快照发布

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

### GFMSnap-B 发布后的候选扫描

[`candidate_scan_2026-11-05.json`](candidate_scan_2026-11-05.json) 使用同一发布 binary 和固定上游提交，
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

### 第四十三轮 Stevenson 正序 Snapshot 发布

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

### Stevenson 正序发布后的候选扫描

[`candidate_scan_2026-11-06-post-stevenson.json`](candidate_scan_2026-11-06-post-stevenson.json)
（SHA-256 `197a90ce76d670de6d68456038d3e5dda83c0280c954c41007776e2c12f6e0be`）使用同一
release binary 和固定上游提交扫描剩余 108 个 `unsupported` 入口。102 个入口在 linked conversion
阶段返回诊断；6 个转换成功者均在 `--check` 阶段返回诊断，并依赖预置会话状态，不能作为独立 bundle
发布。没有超时，也没有完整检查成功；报告设置 `publishes_cases=false`，未改变 catalog 状态。
排除会话片段后，下一完整工程候选仍是
`Examples/Dynamic_Expressions/Dynamic_KundurDynExp.dss`。

### 第四十四轮 PV 正 kvar 能力 Snapshot 发布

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
[`pv_current_kvar_limit_publication_evidence.md`](pv_current_kvar_limit_publication_evidence.md)。

### 第四十五轮 PV 负 kvar 能力 Snapshot 发布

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
[`pv_negative_kvar_limit_publication_evidence.md`](pv_negative_kvar_limit_publication_evidence.md)。

### 第四十六轮 CurrentkvarLimite Volt-Var Snapshot 发布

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
[`model_only_snapshot_candidate_scan_2026-11-07.json`](model_only_snapshot_candidate_scan_2026-11-07.json)：
7 条完成显式 Snapshot 转换与检查，报告本身设置 `publishes_cases=false`。本轮只发布具有独立数值
证据的 VV 入口，状态计数变为 154 `converted`、108 `unsupported`、586
`not_standalone_entry`；独立入口分母增至 262，尚未发布数仍为 108。

Kundur DynamicExp 不再列为“小修改”候选：移除 Monitor 输出阻断后依次暴露外部
`DynamicEq`/`DynOut` Generator 模型与 Monitor 端口/mode 语义；临时替换为内置 H/D 后，5 秒末
原生与 PSA 转速约为 `0.6255 rad/s` 和 `3.8242 rad/s`，尚无可发布的轨迹等价性。完整证据见
[`pv_current_kvar_voltvar_publication_evidence.md`](pv_current_kvar_voltvar_publication_evidence.md)。

### 第四十七轮 IEEE30 Master Snapshot 发布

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
[`ieee30_master_snapshot_publication_evidence.md`](ieee30_master_snapshot_publication_evidence.md)。

### 第四十八轮 IEEE8500 Master-unbal Snapshot 发布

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
[`ieee8500_master_unbalanced_snapshot_publication_evidence.md`](ieee8500_master_unbalanced_snapshot_publication_evidence.md)。

### 第四十九轮五个模型入口 Snapshot 批量发布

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
[`five_model_snapshot_publication_evidence.md`](five_model_snapshot_publication_evidence.md)。

### 第五十轮五个执行入口批量发布

2026-11-08 发布 `EPRITestCircuits/ckt5/Run_ckt5.dss`、Storage Quasi-Static Demo、
`IEEETestCases/123Bus/Run_YearlySim.dss`、`Examples/CIM/IEEE13_Assets.dss` 和 Ckt24。
五个未修改官方入口都使用 execution plan 与 `line_model=exact`，分别完成严格检查、schema-v2
closure 哈希验证、独立父目录搬移执行和 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 最终复电压门禁。

Ckt5 完整执行 Snapshot 加 8,760 个 Yearly 点并输出 34,588,428 行；Storage Demo 完成 192 个
7.5 分钟点；IEEE123 完成 720 小时；IEEE13 Assets 和 Ckt24 分别输出 86 行和 7,522 行。
全部原生节点均存在于 PSA 最终结果。五行从 `unsupported` 改为 `converted` 后，catalog 为
166 `converted`、103 `unsupported`、579 `not_standalone_entry`，独立入口分母仍为 269。
完整哈希、数值和搬移证据见
[`next_five_candidate_publication_evidence.md`](next_five_candidate_publication_evidence.md)。

### 第五十一轮五个执行入口批量发布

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
[`next_five_batch_2_publication_evidence.md`](next_five_batch_2_publication_evidence.md)。

### 第五十二轮五个执行入口批量发布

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
[`next_five_batch_3_publication_evidence.md`](next_five_batch_3_publication_evidence.md)。

### 第五十三轮最终小候选组与终局扫描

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
[`final_small_candidates_publication_evidence.md`](final_small_candidates_publication_evidence.md) 和
[`candidate_scan_2026-11-08-final.json`](candidate_scan_2026-11-08-final.json)。
最终 `dss_import` 全量为 546/546 通过、0 失败、0 忽略，耗时 496.77 秒。

### 第五十四轮 YYD Direct 故障 continuation 发布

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

### 第五十五轮 GFMSnap-C Storage GFM 三快照发布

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

### 第五十六轮 EPRI M1 无 PV 两快照终态发布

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
数值证据见 [`epri_m1_no_pv_publication_evidence.md`](epri_m1_no_pv_publication_evidence.md)。
本合同只覆盖无 PV 入口第二个 Snapshot 的最终电气状态；不声明 PV、可靠性、Monitor 通道等价、
QSTS 轨迹或 8,760 小时/年度性能。

### 第五十七轮 Civinlar 十步电容默认状态发布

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
[`civinlar_regulator_publication_evidence.md`](civinlar_regulator_publication_evidence.md)。本案例只有
一个 Snapshot，不声明 QSTS 轨迹或 8,760 小时/年度性能。

#### 三个同名 `IEEE_519.DSS` 的边界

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

## 改造路线和状态

本节及下节的路线、状态和诊断分布保留 ExpControl 发布阶段的历史口径，不是当前待办清单。
当前发布和扫描统计见[结果](#结果)，现行准入与拒绝边界以生产代码、可执行测试及各批次证据为准。

1. **已完成：所有带 `Solve` 的入口交给 PSA execution plan。** 单次 Snapshot、Snapshot 初始化后
   继续 Daily/Duty 均由同一有序执行合同处理；`StaticPowerFlow` 只用于显式指定的纯模型 Snapshot。
2. **首轮已完成：求解设置由 PSA 统一解释。** `EarthModel`、`Algorithm`、
   `maxiter/maxiterations`、`maxcontroliter/maxcontroli` 和 `tolerance` 已纳入执行合同；写在 `Set`
   或最终 `Solve` 上的迭代参数都会进入实际潮流参数。`miniterations` 尚无 PSA 等价语义，继续明确失败。
   旧 `snapshot_set` 代码只保留给静态投影兼容测试，原生 `Solve` 不再经过该白名单。
3. **已完成：暴露 `tensoreval --study`。** 支持 `snapshot`、`execution`、`harmonic`、`auto-add`、
   `relcalc` 和 `dynamic`；`--study snapshot` 可为纯模型入口指定单次静态研究。
4. **已完成：以 PSA 的机器可读诊断合同为准。** `dss2rss` 以 import profile 返回的 `severity`
   决定 Warning 放行、Error 阻断，不再解析诊断码或英文 message。
5. **部分完成：保留 Source 图和声明目录。** 未删改的纯模型直接沿用原始 `Source`；execution epoch
   会重新附加坐标文件和已识别的数据资产。跨目录 `../` 和 LoadShape 的文本/Sng/Dbl 资产已进入
   同一来源与 bundle 合同；其余 64 个尚未发布入口仍须逐项验证其他对象和执行语义。
6. **已完成分类层改造：让 PSA 判断连续执行是否可表达。** Snapshot+Daily/Duty 不再被分类器统一
   拒绝；具体状态转换仍由 execution plan fail closed。
7. **部分完成：为非电气副作用定义显式策略。** `BusCoords/LatLongCoords` 已保留资产并产生稳定
   Warning，`Plot/Show` 已作为不改变电气状态的输出副作用处理。`Export/CaseName/CPU/Parallel`
   的 calculation/exact 模式和 bundle manifest 清单仍待补齐。`Open/Close/Enable/Disable/BatchEdit`
   继续按电气状态修改处理。
8. **已完成三个优先入口的 FaultStudy 适配。** 已规定母线、故障类型、相别、0.1 Ω 默认故障电阻和结果
   长表主键，并通过 IEEE123、IEEE34 和 IEEE37 官方入口及对应数值参考。

对应代码落点如下：

| 位置 | 修改职责 |
|---|---|
| `mems/src/bin/dss2rss/classify.rs` | 归一化 `snap`；取消单 Snapshot 静态化和可表达 continuation 的预拒绝；分类只选择 PSA adapter，不重复验证对象语义。 |
| `mems/src/bin/dss2rss.rs` | 原生 `Solve` 绕过 `snapshot_set`；移除基于 message 的安全白名单；未删改纯模型保留原始 Source。 |
| `mems/src/bin/dss2rss/compiler.rs` | 所有原生 `Solve` 优先调用 `import_dss_execution_plan`；把 DSS 求解预算传入生成 RSS 的 `para`；保留 PSA Error 原样诊断。 |
| `mems/src/bin/tensoreval.rs` | 增加并记录 `--study`；帮助文本、错误提示、check 和 bundle 模式使用同一枚举。 |
| `psa/src/dsa/parse/dss_import.rs` | 统一区分网络全局设置、求解参数和研究调度；`execution_epoch_source` 保留 referrer directory；需要时增加稳定的诊断 disposition。 |
| `mems/src/bin/dss2rss/bundle.rs` | 在 calculation 模式的 manifest 中记录被省略的非电气命令及源位置，bundle 复跑时校验同一清单。 |

后续回归门禁应直接使用上述已识别官方入口，并把验证分成三层：转换和 bundle 自执行、PSA 与
OpenDSS 的 V/I/P/Q/loss/control 数值比较、被省略副作用的 manifest 精确比较。每修复一个首要阻断都要
复测当前 64 个尚未发布入口，因为当前报告只保证首个稳定诊断，不能据此推断该文件后面没有第二个缺口。

## 主要原因

`primary_diagnostic` 是报告所保存的首个阻断。本轮七个后续入口已按排序修复后的严格检查更新；
其余入口沿用此前的首诊断，均不能据此推断后面没有其他缺口。`all_diagnostic_codes` 保存该次检查的诊断集合。

| 数量 | 分类 | 诊断码 | 原因 |
|---:|---|---|---|
| 9 | `unsupported` | `PSA.DSS.EXECUTION.INCLUDE_LOAD_FAILED` | 展开后的 include 在 execution epoch 中无法便携重建。 |
| 9 | `unsupported` | `TENSOREVAL.DSS.CLASSIFY.NATIVE_LIFECYCLE_UNSUPPORTED` | 记录的完整入口请求尚未完成适配的生命周期；不从其他同名或初始化案例外推。 |
| 6 | `unsupported` | `READ.IO.OPEN` | 官方快照引用的数据文件确实缺失。 |
| 5 | `unsupported` | `PSA.DSS.SET.UNSUPPORTED` | PSA execution plan 不支持该 Set 选项。 |
| 4 | `unsupported` | `PSA.DSS.EXECUTION.COMMAND_UNSUPPORTED` | 本轮四个 DOC 入口的 Relay BatchEdit 无已准入的执行映射。 |
| 4 | `unsupported` | `PSA.DSS.LINE.GEOMETRY_INVALID` | 引用导线参数或几何无法形成当前合同下的有效线路；IEEE9500 含非正载流量。 |
| 4 | `unsupported` | `PSA.DSS.NODE.PHASE_LABEL_UNSUPPORTED` | 节点/相导体编号超出当前网络表约束。 |
| 3 | `unsupported` | `READ.DSS.RETAINED_SOURCE_ONLY` | 属性只保留在源信息中，当前计算合同不会消费。 |
| 3 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED` | 模型可导入，但所选求解器不支持该拓扑、后端不可用或未收敛。 |
| 2 | `unsupported` | `PSA.DSS.GENERATOR.MODEL3.EXECUTION_UNSUPPORTED` | Generator Model 3 尚无 execution plan 等价运行语义。 |
| 2 | `unsupported` | `PSA.DSS.OBJECT.UNSUPPORTED` | 使用了当前 importer 未覆盖的 DSS 对象。 |
| 2 | `unsupported` | `READ.DSS.PROPERTY_UNKNOWN` | 包含导入器未知的对象属性。 |
| 2 | `unsupported` | `READ.DSS.VALUE_UNSUPPORTED` | 对象值或控制行为被识别，但当前计算合同不能保持。 |
| 2 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.SET_UNSUPPORTED` | `Set` 选项尚无可验证的 RSS 执行语义。 |
| 1 | `unsupported` | `PSA.DSS.EXECUTION.ORDER_UNREPRESENTABLE` | 对象／设置的执行时序尚不能由当前入口合同表达。 |
| 1 | `unsupported` | `PSA.DSS.GENERATOR.USER_MODEL_UNSUPPORTED` | Generator 用户模型依赖外部实现，PSA 无法无损执行。 |
| 1 | `unsupported` | `PSA.DSS.PROPERTY.SEMANTIC_UNREPRESENTABLE` | Storage-target InvControl 不能由当前 PVSystem-only typed runtime 无损表达。 |
| 1 | `unsupported` | `PSA.DSS.REGCONTROL.PROPERTY_UNSUPPORTED` | RegControl 属性尚无 transformer/control 表语义。 |
| 1 | `unsupported` | `READINESS.SOURCE.DEFAULTED` | 关键源参数需要默认值，严格 profile 不能证明等价。 |
| 1 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.COMMAND_UNSUPPORTED` | 运行命令尚无可验证的 RSS 映射。 |
| 1 | `unsupported` | `TENSOREVAL.DSS.TRANSLATE.POST_SOLVE_MUTATION` | 独立入口在首次 Solve 后修改模型，尚无 execution-plan 映射。 |

## 逐文件结果

[`conversion_report.csv`](conversion_report.csv) 包含原发行树 848 条与补充官方 Test 来源 4 条，
三类状态的当前计数见[结果](#结果)。带扫描标记的现行报告为九列；历史七列发布快照继续保留：

- `source_path`：相对于该来源修订根的规范 POSIX 路径；原发行树相对于 `Version8/Distrib`，
  补充官方 Test 来源相对于对应 SVN `trunk`。两种来源不能共用同一上游提交身份；
- `status`：独立入口使用 `converted` 或 `unsupported`，模型片段和公共依赖使用
  `not_standalone_entry`；扫描失败、排除标记和参考后端状态不改写此分类；
- `primary_diagnostic`：阻止转换的首个稳定诊断码；
- `all_diagnostic_codes` 和 `diagnostic_count`：该文件返回的诊断集合及数量；
- `source_root`：报告登记的依赖范围；`.` 对原发行树表示整个 `Version8/Distrib`。
  补充来源结合其修订说明与冻结转换命令解释，不能直接拼接到原发行树；
- `reason`：具体失败、排除或发布依据；
- `native_status`：仅 `skip_native_reference` 填 `nonconvergent` 或 `crash`，其他策略留空；
- `scan_policy`：独立候选扫描的排除依据，见下表。已发布来源不能携带排除标记。

| `scan_policy` | 排除依据 | `--retry-native-failures` 是否恢复扫描 |
|---|---|---|
| 空 | 无额外排除标记；是否参与由 `status` 和 `scope` 决定 | 按所选 `scope` 正常参与 |
| `skip_native_reference` | 固定参考后端不收敛或崩溃 | 是；保留标记和失败记录 |
| `skip_non_case` | 不是独立案例，如定义、模板或会话片段 | 否 |
| `skip_native_runtime` | 不属于当前原生运行合同，如外部 DLL ABI 或并行性能演示 | 否 |
| `skip_missing_inputs` | 缺少匹配的官方曲线、波形或父入口输入 | 否 |
| `skip_project_scope` | 按明确的项目范围决定暂缓或不接入 | 否 |

非原生失败项须在支持范围、来源或必要输入发生变化后人工核实解除，不能靠更换求解器或原生重试自动恢复。
这些标记只筛选独立扫描，不屏蔽主案例导入依赖；扫描器从目录读取通用策略，不按案例名分派。

报告保留每个文件的首要失败原因；同一文件的全部诊断码保存在
`all_diagnostic_codes`。需要修复某个入口时，应对该文件重新运行命令以取得完整诊断：

```bash
tensoreval --dss-to-rss --check \
  --source-root /path/to/electricdss-tst/Version8/Distrib \
  /path/to/electricdss-tst/Version8/Distrib/path/to/case.dss
```

只有上述检查成功后才生成 bundle：

```bash
tensoreval --dss-to-rss --mode bundle \
  --source-root /path/to/electricdss-tst/Version8/Distrib \
  --output sparrowzz/dss/rssbundle/path/to/case.rssbundle \
  /path/to/electricdss-tst/Version8/Distrib/path/to/case.dss
```

## 2026-12-09 ExpControl完整五段

原始 `Examples/ExpControl/Master.dss` 已发布，复用 `dss_execution`／40表 `ds_execution_plan`，冻结Newton／exact。
五段各86400步，完整432000时点V/I/PQ、25最终节点及五段源／损耗通过固定1e-3原生门禁。
新增单相动态限单PV相对中性点、Daily／Static、固定续算步长、PreferQ=false和LimitCurrent=false；零Qmax及其他调度组合继续拒绝。
Clear重建声明和控制状态，普通Solve续算；原位和独立改名搬移的Parquet逐字节一致。
当前208个bundle全部可投影，0禁用；详见[发布证据](expcontrol_publication_evidence.md)。

## 2026-12-10 DOC 1_1原始两阶段接入

新增 `Examples/DOCTechNote/1_1.dss`，当前209个已发布、63个未支持独立入口、576个片段。
六份官方输入保持原始字节，保留68个Relay、77个EnergyMeter及SLG故障。Normal与Newton均以
精确线路模型通过两阶段1170节点、源／损耗、完整保护绑定／终态、1315支路与624负荷归属、
231边界相V/I/PQ和81个几何矩阵分量的原生门禁，固定门限1e-3。
复用 `dss_execution`／40表门面；发布冻结Newton／exact。原位及独立改名搬移的Parquet逐字节一致，
实际产物最终1170节点最大归一化复电压误差约1.12e-6。原生Snapshot未采样，不声明计量积分、
容量、EEN/UE、67寄存器映射或详细EventLog文本一致；新区域策略拒绝Take／Save／自动采样和负荷调整。
只提升1_1；1_2、2_1、2_2仍需独立验证。见[发布证据](doc_1_1_publication_evidence.md)。

## 2026-12-10 DOC 1_2接入与自动停止边界

原样新增 `Examples/DOCTechNote/1_2.dss`，当前210个发布入口、62个未支持独立入口、576个片段。
保留S203单相接地故障、68个Relay、77个EnergyMeter，复用现有模型与40表执行门面；
Normal／Newton两阶段完整原生门禁通过，冻结Newton／exact。原位／改名搬移实际Parquet一致，
最终1170节点最大归一化复电压误差4.42e-6。见[1_2发布证据](doc_1_2_publication_evidence.md)。
下一项2_1原始省略Open端子仍拒绝；显式端子2诊断副本在保护后的计量阶段失败，原生9个计量边界断开。
这要求扩展活动端子及开断计量区域合同，已按用户要求停止自动接入；2_2未提升。

## 2026-12-10 DOC 2_1原始馈线退出接入

原样新增 `Examples/DOCTechNote/2_1.dss`，当前211个发布入口、61个未支持独立入口、576个片段。
保留缺省端子Open、68保护器和77计量器；有界跟踪Line活动端子，在本例下放端子2，原始源和公开事件不改。
无故障、本地DOC保护的被动矩阵Snapshot在开断后继续求解，9个实际动作及终态与原生一致；
开断计量边界仍保留自身并按声明顺序认领另一侧区域，公开端口电压从原母线读取。
Normal／Newton完整原生门禁通过，发布冻结Newton／exact；原位／改名搬移实际Parquet一致，
最终1170节点最大归一化复电压误差1.35e-5。见[2_1发布证据](doc_2_1_publication_evidence.md)。
复用现有模型与40表门面，不替换powerio依赖。2_2未提升；未采样、Take／Save等限制保持。

## 2026-12-10 DOC 2_2原始相间故障接入

原样新增 `Examples/DOCTechNote/2_2.dss`，当前212个发布入口、60个未支持独立入口、576个片段。
保留p105相间故障、76保护器和77计量器，35个DOC／过流开断目标、端子与0／0.1秒执行时刻逐个通过原生门禁。
DSS故障引用按大小写不敏感绑定实际网络ID；被动矩阵Event Snapshot仅对单个从0投入、无退出的永久同母线LL故障，
以及本地全端子单次DOC／确定时限过流保护开放分闸后重算，复杂控制或其他故障组合保持既有路径。
Normal／Newton显式exact、固定1e-3门限通过；发布冻结Newton／exact，真实Parquet与独立改名搬移一致。
最终故障仍启用但已隔离，电流为零；未采样计量的积分、Take／Save等限制保留。
见[2_2发布证据](doc_2_2_publication_evidence.md)。没有新增电气模型、替换依赖或增加门面字段。

## 2026-12-10 Transmission后续候选复核

Master／Run_IEEE30仍未提升；原样事件顺序、规范路径后的Actor编排与原生收敛参考尚未闭合。
旧Model 3首诊断已在清单更正，发布数量保持212，未增加正式参考或数值通过记录。
详见[Transmission复核证据](transmission_recheck_evidence.md)。

## 2026-12-10 剩余60项全量复扫

原样120次探针完成：6项仅linked转换成功且全部缺Circuit bootstrap，严格Newton检查0通过，0超时。
逐项归类为6项优先验证、29项编排／器件／动态专项、20项会话依赖／辅助／模板、2项缺外部资产、3项原生参考／求解合同阻断。
专项不等于均需大改，优先项也尚未完成数值验收。建议先验证RunVplot的缺失主文件别名，再做SeasonTarget基础及年度映射；
Celso模型调用合同和两项Storage InvControl扩展随后评估。发布仍212／60／576，未改清单状态或批量覆盖历史诊断。
见[全量报告与60项表](remaining60_scan_20261210.md)、[CSV](remaining60_scan_20261210.csv)及[完整机器证据](remaining60_scan_20261210.json)。

## 2026-12-10 RunVplot补充主文件别名接入

新增`EPRITestCircuits/ckt5/RunVplot_ckt5.dss`，当前213／59／576。上游原归档缺Master.dss，
本例显式补同目录官方Master_ckt5.dss的同字节别名；官方入口和其他资产字节保留，不增加通用缺文件回退。
Normal／Newton显式exact、固定1e-3，3437原生节点、电源逐相V/I/PQ、损耗、4电容及2计量定义通过；36额外节点严格为零。
原位与改名搬移Parquet逐字节一致，实际产物最大归一化电压误差3.72e-6。未采样Snapshot不声明计量积分／区域／容量等价。
见[发布证据](runvplot_ckt5_publication_evidence.md)。前面的60项扫描是接入前历史快照，不改写其原始结果。

## 2026-12-10 SeasonTarget基础接入与年度停止

原样新增`Examples/StoCtrl_SeasonTarget/IEEE13NodecktMOD.dss`，当前214／58／576；
保留全局季节设置和XYCurve，仅在无StorageController／EnergyMeter的单步Snapshot有界准入，原生季节过载CSV不生成。
Normal／Newton exact固定1e-3，41节点、源V/I/PQ、损耗及3tap通过，实际Parquet搬移一致，最大归一化电压误差7.90e-5。
年度临时候选虽然约12秒执行完成，完整轨迹未过门禁；原生储能即时动作会重采样取消Reg2，PSA当前先完成调压。
需跨控制器共同队列专项改造，已按此前停止条件结束自动接入；年度下放撤回，后续Celso／InvControl未继续。
见[正式基础证据与停止依据](season_base_publication_evidence.md)。

本轮最终验证：664项相关Rust回归、43项更新后正式参考清单、98项目录Python测试与214启用／0禁用运行时投影通过；完整性零诊断。

## 2026-12-10 Celso后续候选复核

Celso未提升，当前仍214／58／576。补官方同字节线路定义别名并明确调用方Snapshot后，临时候选能够执行、节点与搬移通过，
但完整线路端口PQ在近零功率处失败：Normal约2.93mVA、Newton约1.57mVA，固定绝对门限为1mVA。
原生自身61s端口KCL约1.42mVA残差，需独立数值稳定性／参考精度专项；临时导入补齐已撤回，不删坏行或放宽门限。
完整证据与独立复现见[Celso复核](celso_recheck_evidence.md)。
