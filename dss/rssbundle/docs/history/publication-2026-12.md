# 2026 年 12 月发布、范围决定与补充复核记录

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

<a id="opendss-官方发行文件转换清单"></a>

## OpenDSS 官方发行文件转换清单

当前数值门禁固定 OpenDSS 参考结果、输入及容差，适用于任意版本的候选 `tensoreval`；
历史构建 SHA 仅用于追溯。默认 Snapshot 重放直接读取冻结参考，重采须显式指定
`--rebuild-reference`。规则、命令及近似研究边界见[案例验收规则](../../../docs/example_acceptance.md)。

本目录记录 `tensoreval` 对 OpenDSS 官方公开发行树的严格 DSS→RSS bundle 扫描与发布结果，
同时区分原有研究入口、调用方明确指定研究的完整模型入口，以及公共定义和会话片段。
扫描不会删除命令、补写设备参数或放宽诊断；只有适用的转换、数值验收、生成脚本验证和
bundle 自执行等门禁全部通过的案例才会发布。单纯定义片段不因能解析就计入可运行 bundle。

<a id="来源和范围"></a>

### 来源和范围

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

<a id="结果"></a>

### 结果

以下统计以 `conversion_report.csv` 的 852 条 DSS 来源记录为分母，三种 `status` 互斥；
其中 848 条来自原发行树，4 条为上述补充来源。来源记录数不是仍待发布的 bundle 数。
本节与机器证据的 `scan_inventory` 表示当前清单；后续带日期的发布、排除和复扫记录保留当时计数，
不会随新发布回写为当前值。字段及扫描策略含义见[逐文件结果](../publication-reference.md#逐文件结果)。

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
GIC、VSConverter、UPFC 按[项目支持范围决定](../README.md#project-scope-exclusions)排除；WindGen 沿用[暂缓支持决定](../README.md#windgen-deferred)，同样不参与当前自动扫描。年度储能控制等其他未发布来源仍按各自合同评估。HWDyn、有界 Generator 及三相 PVSystem/Storage DynamicExp 已按下述合同发布。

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
逐项原因、源文件哈希和证据见[机器证据](../../evidence/remaining_ordered_parity_2026-12-09.json)的
`native_reference_scan_exclusions`、`publication_scope_scan_exclusions` 和
`incomplete_source_scan_exclusions_20261222`、`project_scope_scan_exclusions_20261223`和`ncim_support_deferred_20261223`；历史扫描记录保留原来的范围，
不作为后续扫描输入策略。

当前扫描计数见同一机器证据的 `scan_inventory`；排除标记部分保留创建时的历史计数，后续发布不改写这些快照。

<a id="project-scope-exclusions"></a>

<a id="项目支持范围排除2026-12-23"></a>

#### 项目支持范围排除（2026-12-23）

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

<a id="ncim-算法与案例暂缓2026-12-23"></a>

#### NCIM 算法与案例暂缓（2026-12-23）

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

<a id="windgen-模型与-bundle-暂缓支持2026-12-23"></a>

#### WindGen 模型与 bundle 暂缓支持（2026-12-23）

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
最初的暂缓说明没有改变扫描策略；后续[项目支持范围决定](../README.md#project-scope-exclusions)将这两个入口
标为 `skip_project_scope`，不把缺少参考误标成原生不收敛/崩溃。
两个WindRamp仍因缺官方`Windoutput.txt`保留原有`skip_missing_inputs`，与此决定分开记录。
作出暂缓决定时的分类计数为 **257 / 46 / 545**；当前计数见上文，最初决定保留为历史快照。

<a id="official-four-candidates"></a>
<a id="官方模型与调压补充案例2026-12-23"></a>

#### 官方模型与调压补充案例（2026-12-23）

本轮四组候选中，发布以下三组，均保留官方 SVN `r4174` 原样模型：

| 入口 | 验收范围 | 严格参考最大归一化误差 |
|---|---|---:|
| [LoadTest](../../Test/LoadTest.rssbundle) | 原模型无 Solve，调用方明确请求单次 Snapshot；六类负荷、2 节点、8 元件及全部 16 端子位置 | `1.79872412e-07` |
| [TestDDRegulator](../../Test/TestDDRegulator.rssbundle) | 原样唯一 Solve；17 节点、7 元件及全部 40 端子位置，逐绕组容量往返及线圈量单独验收 | `5.80944023e-05` |
| [ODRegTest](../../Test/ODRegTest.rssbundle) | 原样研究及两个 RegControl；15 节点、12 元件、44 端子位置和 10 条物理绕组观测 | `1.11918698e-06` |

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
[official_four_candidates_reference_2026-12-23.tar.gz](../../official_four_candidates_reference_2026-12-23.tar.gz)；机器记录为 `official_four_candidates_20261223`。

<a id="pv-duty-publication"></a>
<a id="官方光伏-duty-补充案例2026-12-23"></a>

#### 官方光伏 Duty 补充案例（2026-12-23）

新增 [PVSystemTest-Duty](../../Test/PVSystemTest-Duty.rssbundle)，原样保留两次 Snapshot 与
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
[`pv_duty_reference_2026-12-23.tar.gz`](../../pv_duty_reference_2026-12-23.tar.gz)，机器记录为
`pv_duty_publication_20261223`。本例发布只追加一行，之前的范围标记另记，既有 257 个包保持原字节；当次共 **258 / 46 / 545**，
排除 581 条，默认候选 10 条，显式原生重试 15 条（其中 `unsupported` 13 条）。
机器摘要见`remaining_ordered_parity_2026-12-09.json`的`windgen_support_deferred_20261223`及`project_scope_scan_exclusions_20261223`。

<a id="inverter-dynamic-expression-publication"></a>

2026-12-23 新增原样 [IEEE123 GFL Daily DynExp](../../Examples/IBRDynamics_Cases/GFL_IEEE123/Run_IEEE123Bus_GFLDaily_DynExp.rssbundle)：
保留 Snapshot、hour=10、1ms 步长和 200/70/200 段共470步，以及全部6个Monitor；故障首个受影响
时点为第201/271拍。通用能力为规范三相 PVSystem/Storage 的 Time 域单 DynOut 电流表达式、
逐相历史和 PI 调制器顺序、储能量/SOC边界、固定 Daily STEP 光伏驱动及 Snapshot 运行点交接。
代码不识别案例名或固定公式，30表输入和旧内置标签保持兼容；范围见[逆变器表达式合同](../../../../../psa/docs/opendss_electromechanical_transient.md#inverter-dynamic-expression)。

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
[`dynamic_expression_inverter_reference_2026-12-23.tar.gz`](../../dynamic_expression_inverter_reference_2026-12-23.tar.gz)，
机器记录为 `dynamic_expression_inverter_publication_20261223`。该批次结束时为 **257 / 46 / 545**，默认剩余18条，
显式原生重试23条（unsupported21条）；573条排除及历史发布快照不变。不声明完整DynamicExp、多输出逆变器或EMT。

<a id="generator-dynamic-expression-publication"></a>

2026-12-23 发布原样 [Dynamic_KundurDynExp](../../Examples/Dynamic_Expressions/Dynamic_KundurDynExp.rssbundle)：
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
[`dynamic_expression_generator_reference_2026-12-23.tar.gz`](../../dynamic_expression_generator_reference_2026-12-23.tar.gz)，
机器记录为[同一证据文件](../../evidence/remaining_ordered_parity_2026-12-09.json)的 `dynamic_expression_generator_publication_20261223`。

<a id="vccs-waveform-publication"></a>

2026-12-22 发布原样 [HWDyn](../../Examples/VCCS/HWDyn.rssbundle)：Snapshot 后完整运行 125 步，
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
[`vccs_waveform_reference_2026-12-22.tar.gz`](../../vccs_waveform_reference_2026-12-22.tar.gz)，
机器发布记录为[同一证据文件](../../evidence/remaining_ordered_parity_2026-12-09.json)的 `vccs_waveform_dynamic_publication_20261222`。

<a id="vccs-protection-publication"></a>

2026-12-22 原样 `Examples/VCCS/DG_Prot_Fdr.dss` 的完整 9600 步动态研究通过高精度原生验收，
保留整端单次 Voltage Relay、实际故障和全部 12 个 Monitor，不替换 VCCS 或删除保护。
7,307,391 项正式检查零失败，最大归一化误差 `4.219980826e-6`；故障首次投入第2001拍（0.2001s），
Relay首次开断第3662拍（0.3662s），同拍真实端流及六状态归零。
[正式发布包](../../Examples/VCCS/DG_Prot_Fdr.rssbundle)已在发布目录实跑，16张输出与候选逐字节相等；
同一冻结CLI的既有253包与新增1包合计 **254通过、0失败**，该次发布后计数为 **254 / 49 / 545**。

用户明确授权：仅当两侧 I0/I2 幅值均不超过 `1e-3 A` 时，以复数实部/虚部和幅值按原 `1e-3` 门槛验收，
保留原始相角和全部输出；原角度判据的5750项失败存入审计。其他角度、功率和近零Q门槛不放宽。
原生默认精度参考的975项失败另存，正式门禁采用 tight 参考，不宣称默认精度全部通过。

30张输入表及16张结果在原位、改名搬移、受管和隐藏DSS离线运行逐字节相等，业务执行仅需tensoreval。
通用修复包含DSS几何默认Deri（公开typed仍为FullCarson）、无Snapshot的CalcV SERIESONLY种子、
f64逐拍累加时钟、同拍保护清零及实际中性端反浮置接地投影；正式动态线路继续使用Exact。
完整原生、逐点角度/sequence和历史失败证据见
[`vccs_protection_reference_2026-12-22.tar.gz`](../../vccs_protection_reference_2026-12-22.tar.gz)，
机器发布记录为[同一证据文件](../../evidence/remaining_ordered_parity_2026-12-09.json)的 `vccs_protection_dynamic_publication_20261222`。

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
源身份、全部参考、四种运行回执及脚本见同一[机器证据](../../evidence/remaining_ordered_parity_2026-12-09.json)的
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
源码身份、原生参考、数值比较及四种运行方式见同一[机器证据](../../evidence/remaining_ordered_parity_2026-12-09.json)的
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
[同一机器证据](../../evidence/remaining_ordered_parity_2026-12-09.json)的 `existing_model_frontier_20261220`。

2026-12-21 新增原样 `Examples/InductionMachine/Master.DSS`，由调用方显式请求一次
Snapshot，复用既有 IndMach012 模型，发布数变为 **248 / 54 / 546**，剩余 600 条来源。
全部 36 节点、线路/变压器/电源端口、绕组、负荷/电机功率、固定电容 KCL 端口、
损耗及补充 Monitor 数值通过固定 `1e-3`；22 个电机状态通道复用已接受的真实端子量。
原位、搬移、受管、隐藏 DSS 来源的 40 表离线结果逐字节一致，运行仅需 tensoreval。

本例物理时钟为原生初始 0s，ONtime=0.3s 的未来故障不激活，保护状态与原生一致。
PSA 既有交付标签仍为 1s；原生 Snapshot 自动 Monitor 样本为 0，补充数值来自显式
`SampleAll`，不声明自动采样或时间戳等价，也不新增动态模型或扩大动态监测合同。
证据追加到同一[剩余入口机器证据](../../evidence/remaining_ordered_parity_2026-12-09.json)。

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
证据追加到同一[剩余入口机器证据](../../evidence/remaining_ordered_parity_2026-12-09.json)。

2026-12-20 新增原样 `Examples/Manual/Example1.DSS`，由调用方显式 `--study execution`
执行原有 `Duty/Time` 的 **2400 个一秒步长**，没有改成 Snapshot。该条从模型/片段分类转入发布，
因此数量为 **246 / 54 / 548**；未支持入口仍为 54，总记录仍为 848。

冻结 Newton/exact/tol=`1e-10`。全部 43200 个逐时节点值、线路与变压器外部端口 V/I/PQ、
接地回线、绕组 V/I/tap、源端口、负荷与发电机功率、损耗、电容电流/状态和原生 Monitor
均按固定 `1e-3` 验收。原生整批 2400 步与逐步采集的全部 Monitor 及最终物理量完全相等。
原位、搬移、受管和无 DSS 来源的 40 表离线默认电压结果逐字节一致，并等于完整电压轨迹的最后一步；
运行仅需 `tensoreval`。官方 CSV 的大小写差异使用有哈希记录的同字节别名，原 DSS 不改写。
实现只补通用位置参数、显式研究编排、母线身份及外部端口功率输出，没有增加设备模型。
完整重放代码和证据追加到既有[剩余入口机器证据](../../evidence/remaining_ordered_parity_2026-12-09.json)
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
[DOC 家族机器证据](../../evidence/publications/doc_2_2_publication_evidence.json)的 `standalone_master_publication`。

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
[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的 `existing_model_frontier_snapshot_cases`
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
[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的 `single_phase_port_model_snapshot_cases`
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
[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的 `open_switch_model_snapshot_cases`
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
追加到既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的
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
[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的 `delta_model_snapshot_cases`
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
来源、完整通过/失败结果、可重跑生成器、文件集合及哈希保存在既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)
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
记录在既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的 `model_snapshot_cases`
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
离线验证器见 [`refine_dss_reference.py`](../../../../../psa/ci/refine_dss_reference.py)：用 Decimal 60 位
工作向量检查全网 KCL 和功率平衡，输入原型及导出数值仍为 binary64，不宣称提高源参数精度。
原位、改名搬移、受管、40 表离线受管及完整测量的电压输出逐字节一致；运行只依赖 `tensoreval`。
当前 224 个已发布、56 个未支持独立入口、568 个模型或片段；仅为分区独立 Snapshot，
不代表 A-Diakoptics 并行或完整 ckt24 的年度曲线、监测与计量均已支持。
详细证书、raw 失败、覆盖和生成脚本保留在既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)
的 `refined_snapshot_followup` 与两个新增 `cases` 中；以下各批数量和未发布结论保留为历史记录。
本轮 11 项离线参考测试、163 项 CLI 测试、99 项目录测试及全部 224 个 bundle 运行通过，
生成 414 张结果表，完成 16 项结果审计；224 个公开投影全部可用。完整数值重跑入口见
[`replay_dss_reference_acceptance.py`](../../../../../psa/ci/replay_dss_reference_acceptance.py)，辅助读取器源码与构建材料保存在同一机器证据。

2026-12-18 精度跟进：既有 Ckt5 zone_2 的公共 `tol` 冻结为 `1e-8`，默认迭代上限保持 100。
2332 个节点、3830 个线路端口、1656 个变压器端口、源功率、损耗及全部电容终态通过原有
`1e-3` 门槛；原位、搬移、受管与 40 表离线受管输出逐字节一致，原始 DSS 和脚本保持原样。
通用导纳到传输矩阵换基已改为稳定恒等式，防止低阻抗线路产生伪并联项；输入 Y 自身的
舍入误差仍会保留。TnD 与 ckt24 zone_2 的原始 OpenDSS 近零功率对比仍独立记录，未晋级发布。
2715 个 PSA、163 个 CLI、99 个目录测试及全部 222 个包运行和公开投影审计通过。
最新证据见既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的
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
既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的 `full_conductor_snapshots`
及 `load_allocation_followup`。该包不代表既有 Normal 全导体详细输出问题已解决。

2026-12-18 本轮三个候选中，新增 Ckt7 `Torn_Circuit/zone_2`、`zone_3` 两个原始声明模型。
分别覆盖 1178/518 个节点、2090/930 个线路端口和 452/180 个变压器物理端口，源 V/I/PQ、
总功率、损耗及全部电容终态通过固定 `1e-3`。冻结公共 Normal/current_injection/exact；原位、
改名搬移、受管及四十表离线受管输出逐字节一致，运行仅需 `tensoreval`。
TnD Transmission zone_2 剩余约 0.038 VA 的近零线路功率比较未过门槛，未发布，未修改源文件或放宽阈值。
最终 2711 个 PSA、162 个 CLI 测试及 221 个包实际运行全部通过，公开 DataFrame 投影禁用数为 0。
单相调压器与旁路线的通用归并已补齐，两个旧 J1 包继续输出 4259 行；全目录运行子进程使用空 PATH。
当前为 221 个已发布、56 个未支持独立入口、571 个模型或片段。本轮源字节、执行哈希与未通过项
记录在既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)的 `publication_batch`。

2026-12-18 继续新增未修改的 `Examples/ADiakoptics/EPRI_Ckt5-G/Torn_Circuit/zone_2/master.dss`，
显式选择独立 Snapshot，冻结已有 Normal 算法和 `line_model=exact`。manifest 的 `solver=normal`
对应参数表的通用内核路由 `solver=newton` 与实际迭代算法 `algorithm=current_injection`。
全部 2332 节点、3830 线路端口、414 台变压器的 1656 个物理端口及源 V/I/PQ、总功率、损耗和
三组电容关闭终态均通过固定 `1e-3` 门禁。原位、改名搬移、受管和全部 DSS 不可见时的 40 表离线
受管输出逐字节一致，运行只依赖 `tensoreval`。未修改生产求解逻辑，也不代表并行 A-Diakoptics。
详见既有[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)中 `epri-ckt5-zone2`。
以上为原引擎的历史验收。通用开关线路修复后，Ckt5 在默认容差下曾有四个近零功率比较
未过固定门槛；当前已冻结公开 `tol=1e-8` 并重新完成全端口门禁。各轮参数与证据分别保留。

2026-12-18 新增 `Examples/ADiakoptics/IEEE_13_Bus/Torn_Circuit/zone_2/master.dss` 与
`Examples/ADiakoptics/IEEE_123_Bus-G/Torn_Circuit/zone_3/master.dss`。两个原始声明模型均由调用方
显式请求独立 Snapshot，保留冻结的三路单相边界电源；不代表 A-Diakoptics 并行迭代。
修复潮流接地有限源向未连接相盖章的问题后，全部 19/52 节点、32/98 个线路端口及源 V/I/PQ、
总源功率和损耗通过固定 `1e-3` 门禁。统一冻结 Newton 与 `line_model=exact`，常规、受管、
改名搬移以及全部 DSS 不可见时的四十表离线受管输出逐字节一致，运行只依赖 `tensoreval`。
见[机器证据](../../evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz)。原有模型片段分类由 576 降为 574，
已发布数由 216 增为 218，尚未支持的独立入口仍为 56。

2026-12-18 新增未修改的 `Examples/InverterTechNote/kWRated/11_2_kWRatedViolation.dss` 和
`Examples/InverterTechNote/ReactivePower/11_3_ReactivePowerViolation.dss`，分别保留 10/15 个
Solve epoch 和 24 点轨迹，冻结 Normal、`line_model=exact` 与原生精度 `tol=1e-4`。
两例默认导出末态电压；验收通过同一投影和执行计划显式选择完整 Monitor、储能、源功率与汇总，
逐点比较实际落盘的 Parquet。固定归一化误差门槛 `1e-3`、能量误差门槛 `2 Wh`，
未放宽数值门禁。原位和隐藏采集根后的改名搬移输出逐字节一致。运行仅依赖 `tensoreval`；
Python 仅用于离线独立参考和验收。来源、哈希、逐项误差和边界见
[机器证据](../../evidence/publications/storage_invcontrol_publication_evidence.json)。

2026-12-18 已修复 7 个旧 schema-v3 sequence bundle 的冻结输入兼容问题。五张表缺少
当前模板新增列，其他历史列值也存在导入版本差异，因此从未修改的包内原始 DSS 完整重建
48 张输入，保留研究阶段、状态衔接及公开结果列表。七例常规、受管及改名搬移执行均通过；
Parquet 按稳定键核对，非浮点值一致，归一化数值差异不超过 `1e-12`，微小相量的无定义相角
单独记录。新增回归直接执行发布包的冻结表，避免重新投影掩盖旧资产失配。
完整来源、逐表比较及重建摘要见[兼容修复证据](../../evidence/publications/sequence_frozen_input_compatibility_evidence.json)。

2026-12-09 新增未修改的 `Examples/CIM/IEEE13_CDPSM.dss`，固定 Newton 与精确线路模型。
两个原生 Snapshot 各比较全部 57 个节点（包含通过绕组电流恢复的非零中性点）、
24 个绕组相端口、源功率、损耗和控制／储能终态，最大归一化复电压误差为 `5.12e-4`。
原位与改名搬移结果逐字节一致。边界和可复核证据见
[`cim_ieee13_publication_evidence.md`](../evidence/feeders.md#cim-ieee13)。

同日继续发布北美低压网 `Master.dss` 与 `SecPar.dss`，各比较全部 1170 个原生节点及
70 台变压器的 420 个物理相端口 V/I/PQ，源功率和损耗均通过固定 `1e-3` 门禁。
两个 bundle 均冻结显式 Newton 与精确线路模型，原位和改名搬移结果逐字节一致。
详见 [`lv_north_american_publication_evidence.md`](../evidence/feeders.md#lv-north-american)。

同日继续发布官方 `SnapShot_wattvar.dss` 的显式 Snapshot，保留无 Solve 模型原始字节，
使用 `ds_newton_raphson_pf` 和 `exact`。原始点及十二个 VARMAX 辐照度变体由静态和执行计划
双入口比较全节点、PV／源功率与损耗，覆盖容量圆交点和精确曲线断点。
原位与改名搬移输出逐字节一致；VARAVAL 单成员与新 QSTS 保持拒绝。
详见 [`wattvar_singleton_publication_evidence.md`](../evidence/pv-controls.md#wattvar-singleton)。

同日继续发布Civanlar原始无Solve模型：显式Snapshot通过新
`project_dss_snapshot_execution_plan`／`dss_snapshot_execution` 进入既有40表执行门面。
同会话裸Solve保留三条联络线断开；显式模式切换的全闭合结果另作反例。
全部51节点、114线路相端口及16控制器完成原生门禁，原位／改名搬移输出一致；
详见 [`civanlar_snapshot_publication_evidence.md`](../evidence/feeders.md#civanlar-snapshot)。

同日按序检查北美低压网、IEEE9500 和四个 DOCTechNote 入口的首轮证据见
[`remaining_ordered_parity_2026-12-09.json`](../../evidence/remaining_ordered_parity_2026-12-09.json)。
未通过的入口继续保留 unsupported；IEEE9500 原始脚本在固定原生版本中也未收敛。

本批新增 `Run_IEEE123Bus_GFMDaily` 和 `Run_IEEE123Bus_GFMWholeDaily` 两个 schema-v2
bundle。两者均保留官方 25 次求解，分别输出 31/49 条 typed `island_status`；当前状态分布为
31/49 条 `ENERGIZED_CONVERGED`，`DEENERGIZED_NO_REFERENCE` 和
`GFM_CAPACITY_INSUFFICIENT` 均为 0，未把 capacity 结果重标为普通收敛。原位置和改名搬移后的
`bus_phase`/`island_status` Parquet 输出逐字节一致，完整来源、适用 native 数值窗口、哈希、
范围边界和未实施项见
[`gfm_ieee123_qsts_publication_evidence.md`](../evidence/gfm.md#gfm-ieee123-qsts)。

本批继续发布两个 `Run_IEEE123Bus_GFMDailySwapRef` 和一个带 `AmpLimit=500` 的
`Run_IEEE123Bus_GFMDaily` schema-v2 bundle。两个 SwapRef 入口均锁定
Storage→PVSystem→Storage 的已完成求解边界所有权；AmpLimit Daily 至少出现一条 typed
`i_limited=true` 记录，最终状态分布为 29 条 `ENERGIZED_CONVERGED` 和 2 条
`GFM_CAPACITY_INSUFFICIENT`，没有把全支路限流重标为普通收敛。三个入口各完成 25 次求解、
原位置和改名搬移执行以及精确线路模型的有界
OpenDSS 数值门禁。完整源身份、release、manifest、结果哈希、限流证据和非目标范围见
[`gfm_ieee123_swapref_amplimit_publication_evidence.md`](../evidence/gfm.md#gfm-ieee123-swapref-amplimit)。

本批补齐 IEEE8500 `Run_8500Node_GFMSnap`、`Run_8500Node_GFMDaily` 与
`Run_8500Node_GFMDailySmallerPV` 三个 failure-aware schema-v2 bundle，统一冻结 Newton、
`line_model=exact` 和有序三结果 `bus_phase,island_status,solve_attempt`。Snapshot 保留
`SOLVED → CLASSIFIED_TERMINAL → SOLVED`；两个 Yearly 入口分别完整发布 25 与 97 次 attempt，
owner 序列均为 `null → null → Storage.mystorage → null`，没有 generic failure。Daily 输出
213,500/33/25 行，原位置执行 203.99 秒、最大 RSS 1,587,314,688 字节；SmallerPV 输出
828,380/129/97 行，执行 413.59 秒、最大 RSS 3,086,827,520 字节。两者的改名搬移结果均与
原位置 Parquet 逐字节一致，独立再生成的 19 个 bundle 文件也逐字节一致。完整来源、manifest、
审计、哈希和范围边界见
[`gfm_ieee8500_publication_evidence.md`](../evidence/gfm.md#gfm-ieee8500)。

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
[`gfm_fifteen_final_audit_completion.md`](../evidence/gfm.md#gfm-fifteen-final-audit-completion)。

上一批新增 [`DG_Prot_Fdr.rssbundle`](../../IEEETestCases/DG_Protection/DG_Prot_Fdr.rssbundle)，原样保留
官方 Snapshot、三相 Fault、`Transformer.Tg` 端子 2 开路和全部禁用保护对象。原位置与改名搬移
执行都输出 26×11 电压表且逐字节一致；显式 `line_model="exact"` 的 26 节点 OpenDSS 门禁最大
复电压相对误差为 `0.005259176861490091`，故障母线低电压最大绝对幅值为
`0.0765114979168519 V`。完整来源、端子/控制状态、哈希和搬移证据见
[`dg_protection_publication_evidence.md`](../evidence/protection.md#dg-protection)。本发布不触碰或声明
GFM 能力。

上一批两个新案例的阶段、数值、哈希和搬移复跑记录见
[`multi_study_sequence_batch_publication_evidence.md`](../evidence/multi-study.md#multi-study-sequence-batch)。NEV 首次以
schema v3 保存 `Snapshot → FaultStudy → Harmonic` 有序研究；WATTPF 是从 model-only 入口显式提升并完成
OpenDSSDirect 数值对标的 Snapshot bundle。

本批新增 [`Auto1bus.rssbundle`](../../Examples/AutoTrans/Auto1bus.rssbundle) 和
[`Auto3bus.rssbundle`](../../Examples/AutoTrans/Auto3bus.rssbundle)，两者均原样保留官方 8 个 Solve epoch。
故障 epoch 复用已收敛全导体状态计算 Fault.test 电流；非故障 epoch 对标公共母线复电压、三台
单相三绕组变压器的绕组 V/I 和复损耗。完整来源、误差、manifest、release 与搬移哈希见
[`autotrans_multi_epoch_publication_evidence.md`](../evidence/multi-study.md#autotrans-multi-epoch)。

本批新增 [`AutoAuto.rssbundle`](../../Examples/AutoTrans/AutoAuto.rssbundle)，原样保留官方三相三绕组
AutoTrans 的 8 个 Solve epoch。改造只接受 OpenDSS 原生 `s/w/d` 作为既有
`series/wye/delta` 的等价拼写；错误绕组顺序及其他拓扑仍失败关闭。原地与采集根不可见时的
搬移执行均返回 96 行电压且逐字节一致，完整数值和哈希证据续记在同一 AutoTrans 证据文件。

本批新增 [`Master_NoPV.rssbundle`](../../EPRITestCircuits/epri_dpv/K1/Master_NoPV.rssbundle)，保留 EPRI
K1 官方单 epoch ExecutionPlan、8 个 Monitor 和 1 个 EnergyMeter。原地与改名搬移执行均返回
1,750 行电压且逐字节一致；全部公共节点相量的最大缩放误差为 `0.00825964194813738`，低于
`1%` 门限。T2 RegControl 仍以稳定 Warning 声明为未支持边界，详见
[`epri_k1_no_pv_publication_evidence.md`](../evidence/feeders.md#epri-k1-no-pv)。

本批新增 [`Master.rssbundle`](../../Examples/Microgrid/ISource/Master.rssbundle)，原样保留 ISource
微电网的 Snapshot 初始化、端口 2 开路、Monitor 声明和 24 步 Daily 求解。25 次 Newton 求解
全部收敛，原位与改名搬移执行都输出 1,025×11 的电压表且逐字节一致。带电节点最大归一化
复电压误差为 `7.851799552545358e-5`；开路后的 6 个孤岛相位和 3 个 ISource 按去电状态及
OpenDSS 数值残差上限锁定。完整范围、哈希和边界见
[`isource_microgrid_publication_evidence.md`](../evidence/feeders.md#isource-microgrid)。

本批新增两个 IEEE123 GFM 四 epoch bundle，覆盖开关动作、GFL/GFM 模式切换和恢复/重复求解。
两者在原目录与改名搬移目录的输出逐字节一致，并对全部 epoch 完成 OpenDSS 电压和 Storage
复功率门禁。完整范围边界、误差和哈希见
[`gfm_multi_epoch_publication_evidence.md`](../evidence/gfm.md#gfm-multi-epoch)。

最终 release 在原目录和搬移目录重跑这六个已提升的 schema-v3 bundle，公开结果列表和行数均
保持不变；每个 bundle 都冻结 48 个输入。YYD、IEEE123/IEEE37 FaultStudy 与 FreqScan 输出逐文件
字节一致；两个 HarmonicT bundle 的稳定键、schema 和非浮点值一致，独立浮点重算差异小于
`1e-12`。完整阶段和表形状见上述证据。


<a id="2026-12-09-expcontrol完整五段"></a>

### 2026-12-09 ExpControl完整五段

原始 `Examples/ExpControl/Master.dss` 已发布，复用 `dss_execution`／40表 `ds_execution_plan`，冻结Newton／exact。
五段各86400步，完整432000时点V/I/PQ、25最终节点及五段源／损耗通过固定1e-3原生门禁。
新增单相动态限单PV相对中性点、Daily／Static、固定续算步长、PreferQ=false和LimitCurrent=false；零Qmax及其他调度组合继续拒绝。
Clear重建声明和控制状态，普通Solve续算；原位和独立改名搬移的Parquet逐字节一致。
当前208个bundle全部可投影，0禁用；详见[发布证据](../evidence/pv-controls.md#expcontrol)。

<a id="2026-12-10-doc-1_1原始两阶段接入"></a>

### 2026-12-10 DOC 1_1原始两阶段接入

新增 `Examples/DOCTechNote/1_1.dss`，当前209个已发布、63个未支持独立入口、576个片段。
六份官方输入保持原始字节，保留68个Relay、77个EnergyMeter及SLG故障。Normal与Newton均以
精确线路模型通过两阶段1170节点、源／损耗、完整保护绑定／终态、1315支路与624负荷归属、
231边界相V/I/PQ和81个几何矩阵分量的原生门禁，固定门限1e-3。
复用 `dss_execution`／40表门面；发布冻结Newton／exact。原位及独立改名搬移的Parquet逐字节一致，
实际产物最终1170节点最大归一化复电压误差约1.12e-6。原生Snapshot未采样，不声明计量积分、
容量、EEN/UE、67寄存器映射或详细EventLog文本一致；新区域策略拒绝Take／Save／自动采样和负荷调整。
只提升1_1；1_2、2_1、2_2仍需独立验证。见[发布证据](../evidence/protection.md#doc-1-1)。

<a id="2026-12-10-doc-1_2接入与自动停止边界"></a>

### 2026-12-10 DOC 1_2接入与自动停止边界

原样新增 `Examples/DOCTechNote/1_2.dss`，当前210个发布入口、62个未支持独立入口、576个片段。
保留S203单相接地故障、68个Relay、77个EnergyMeter，复用现有模型与40表执行门面；
Normal／Newton两阶段完整原生门禁通过，冻结Newton／exact。原位／改名搬移实际Parquet一致，
最终1170节点最大归一化复电压误差4.42e-6。见[1_2发布证据](../evidence/protection.md#doc-1-2)。
下一项2_1原始省略Open端子仍拒绝；显式端子2诊断副本在保护后的计量阶段失败，原生9个计量边界断开。
这要求扩展活动端子及开断计量区域合同，已按用户要求停止自动接入；2_2未提升。

<a id="2026-12-10-doc-2_1原始馈线退出接入"></a>

### 2026-12-10 DOC 2_1原始馈线退出接入

原样新增 `Examples/DOCTechNote/2_1.dss`，当前211个发布入口、61个未支持独立入口、576个片段。
保留缺省端子Open、68保护器和77计量器；有界跟踪Line活动端子，在本例下放端子2，原始源和公开事件不改。
无故障、本地DOC保护的被动矩阵Snapshot在开断后继续求解，9个实际动作及终态与原生一致；
开断计量边界仍保留自身并按声明顺序认领另一侧区域，公开端口电压从原母线读取。
Normal／Newton完整原生门禁通过，发布冻结Newton／exact；原位／改名搬移实际Parquet一致，
最终1170节点最大归一化复电压误差1.35e-5。见[2_1发布证据](../evidence/protection.md#doc-2-1)。
复用现有模型与40表门面，不替换powerio依赖。2_2未提升；未采样、Take／Save等限制保持。

<a id="2026-12-10-doc-2_2原始相间故障接入"></a>

### 2026-12-10 DOC 2_2原始相间故障接入

原样新增 `Examples/DOCTechNote/2_2.dss`，当前212个发布入口、60个未支持独立入口、576个片段。
保留p105相间故障、76保护器和77计量器，35个DOC／过流开断目标、端子与0／0.1秒执行时刻逐个通过原生门禁。
DSS故障引用按大小写不敏感绑定实际网络ID；被动矩阵Event Snapshot仅对单个从0投入、无退出的永久同母线LL故障，
以及本地全端子单次DOC／确定时限过流保护开放分闸后重算，复杂控制或其他故障组合保持既有路径。
Normal／Newton显式exact、固定1e-3门限通过；发布冻结Newton／exact，真实Parquet与独立改名搬移一致。
最终故障仍启用但已隔离，电流为零；未采样计量的积分、Take／Save等限制保留。
见[2_2发布证据](../evidence/protection.md#doc-2-2)。没有新增电气模型、替换依赖或增加门面字段。

<a id="2026-12-10-transmission后续候选复核"></a>

### 2026-12-10 Transmission后续候选复核

Master／Run_IEEE30仍未提升；原样事件顺序、规范路径后的Actor编排与原生收敛参考尚未闭合。
旧Model 3首诊断已在清单更正，发布数量保持212，未增加正式参考或数值通过记录。
详见[Transmission复核证据](../evidence/candidate-followup.md#transmission-recheck-evidence)。

<a id="2026-12-10-剩余60项全量复扫"></a>

### 2026-12-10 剩余60项全量复扫

原样120次探针完成：6项仅linked转换成功且全部缺Circuit bootstrap，严格Newton检查0通过，0超时。
逐项归类为6项优先验证、29项编排／器件／动态专项、20项会话依赖／辅助／模板、2项缺外部资产、3项原生参考／求解合同阻断。
专项不等于均需大改，优先项也尚未完成数值验收。建议先验证RunVplot的缺失主文件别名，再做SeasonTarget基础及年度映射；
Celso模型调用合同和两项Storage InvControl扩展随后评估。发布仍212／60／576，未改清单状态或批量覆盖历史诊断。
见[全量报告与60项表](../evidence/candidate-followup.md#remaining60-scan-20261210)、[CSV](../../remaining60_scan_20261210.csv)及[完整机器证据](../../evidence/scans/remaining60_scan_20261210.json)。

<a id="2026-12-10-runvplot补充主文件别名接入"></a>

### 2026-12-10 RunVplot补充主文件别名接入

新增`EPRITestCircuits/ckt5/RunVplot_ckt5.dss`，当前213／59／576。上游原归档缺Master.dss，
本例显式补同目录官方Master_ckt5.dss的同字节别名；官方入口和其他资产字节保留，不增加通用缺文件回退。
Normal／Newton显式exact、固定1e-3，3437原生节点、电源逐相V/I/PQ、损耗、4电容及2计量定义通过；36额外节点严格为零。
原位与改名搬移Parquet逐字节一致，实际产物最大归一化电压误差3.72e-6。未采样Snapshot不声明计量积分／区域／容量等价。
见[发布证据](../evidence/candidate-followup.md#runvplot-ckt5)。前面的60项扫描是接入前历史快照，不改写其原始结果。

<a id="2026-12-10-seasontarget基础接入与年度停止"></a>

### 2026-12-10 SeasonTarget基础接入与年度停止

原样新增`Examples/StoCtrl_SeasonTarget/IEEE13NodecktMOD.dss`，当前214／58／576；
保留全局季节设置和XYCurve，仅在无StorageController／EnergyMeter的单步Snapshot有界准入，原生季节过载CSV不生成。
Normal／Newton exact固定1e-3，41节点、源V/I/PQ、损耗及3tap通过，实际Parquet搬移一致，最大归一化电压误差7.90e-5。
年度临时候选虽然约12秒执行完成，完整轨迹未过门禁；原生储能即时动作会重采样取消Reg2，PSA当前先完成调压。
需跨控制器共同队列专项改造，已按此前停止条件结束自动接入；年度下放撤回，后续Celso／InvControl未继续。
见[正式基础证据与停止依据](../evidence/candidate-followup.md#season-base)。

本轮最终验证：664项相关Rust回归、43项更新后正式参考清单、98项目录Python测试与214启用／0禁用运行时投影通过；完整性零诊断。

<a id="2026-12-10-celso后续候选复核"></a>

### 2026-12-10 Celso后续候选复核

Celso未提升，当前仍214／58／576。补官方同字节线路定义别名并明确调用方Snapshot后，临时候选能够执行、节点与搬移通过，
但完整线路端口PQ在近零功率处失败：Normal约2.93mVA、Newton约1.57mVA，固定绝对门限为1mVA。
原生自身61s端口KCL约1.42mVA残差，需独立数值稳定性／参考精度专项；临时导入补齐已撤回，不删坏行或放宽门限。
完整证据与独立复现见[Celso复核](../evidence/candidate-followup.md#celso-recheck-evidence)。
