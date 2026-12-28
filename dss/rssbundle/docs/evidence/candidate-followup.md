# 候选复核、补充发布与停止依据

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

## 本页记录

- [Celso IEEE123候选复核与停止依据](#celso-recheck-evidence)
- [Transmission两入口复核结果](#transmission-recheck-evidence)
- [剩余60项入口：2026-12-10全量扫描](#remaining60-scan-20261210)
- [RunVplot补充主文件别名的接入证据](#runvplot-ckt5)
- [SeasonTarget基础Snapshot接入与年度停止](#season-base)

<a id="celso-recheck-evidence"></a>

## Celso IEEE123候选复核与停止依据

原记录：`celso_recheck_evidence.md`。

本轮未发布Celso，目录维持214个bundle／58个未发布入口／576个片段；正式参考保持502个case／882张CSV。
路径、显式调用方研究和PV诊断开关的小型候选已验证能够执行，但完整线路端口数值门禁未通过。
候选生产补齐及其测试、参考资产均已撤回并归档，不留下失败测试、ignored测试或未证实的正式能力。

<a id="celso-recheck-evidence--已排除的导入障碍"></a>

### 已排除的导入障碍

官方主文件的DataPath写死为Windows路径，IEEELineCodes包装器少一级相对目录，且模型只有CalcVoltageBases、无Solve。
13份官方依赖可全部保持原字节，只补Examples/IEEETestCases/IEEELineCodes.DSS同字节官方别名；
固定OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5，在新进程NewContext之后进入入口目录，
设置AllowChangeDir=False，再Compile和裸Solve，281个节点收敛，控制迭代5次。
原生多个context共享目录状态，因此正式诊断的每次原生运行均使用独立子进程。

PSA已有Load daily的BatchEdit允许表；实际缺口是无Solve模型未走调用方执行投影，以及PVSystem.debugtrace被两层审计拒绝。
临时候选仅三处生产文件局部补齐，没有新电气模型、门面或schema：
含BatchEdit的显式Snapshot复用已有执行投影；ExecutionStudy校验PV debugtrace布尔并声明不生成原生逐迭代CSV；
派生DER extras审计同步消费已校验字段。Clear前DataPath由既有语义消除，活动DataPath及静态导入仍拒绝。

原生DebugTrace开／关后六张诊断CSV电气逐值一致；候选CLI的152项测试通过。
但这不构成案例数值通过，以下完整消费者失败才是最终准入结论。

<a id="celso-recheck-evidence--完整对标发现的数值边界"></a>

### 完整对标发现的数值边界

Normal／Newton均显式exact，门限维持1e-3，复数量指标为abs(actual-native)/max(abs(native),1)。
全281节点、526个线路相端口、电源V/I/PQ、总源／损耗、PV逐相出力之和、7个调压tap都纳入核对。
节点、电源、损耗、PV与tap检查通过；线路电压和电流也通过，但近零线路端口PQ失败：

| 算法 | 全节点最大误差 | 线路电流最大误差 | 线路PQ最大误差 | 结论 |
|---|---:|---:|---:|---|
| Normal | 5.99599648e-6 | 3.28566362e-4 | 2.92796939e-3 | 未通过 |
| Newton | 6.01516488e-6 | 3.29979841e-4 | 1.56621883e-3 | 未通过 |

这些失败集中在L51、L60、Sw6、Sw7的近零功率端口，绝对差约1–3毫瓦／毫乏，不能解释为全系统功率有0.29%偏差。
例如Sw6第一端第三相，原生0.001079302+j0.034253812 VA，PSA Newton约-0.000412226+j0.033775914 VA。
将PSA的tol从1e-6收紧为1e-10，Normal仍为2.56798115e-3，Newton仍为1.56621883e-3，不能靠收敛容差关闭。
原生算法、容差和所有电气参数均未改变。

独立原生探针进一步确认，Sw6阻抗为1e-6欧姆，同一原生电压用普通double YV与70位计算／先做电压差再计算，
端口功率已有约0.381毫伏安差。原生同次Solve在61s节点的Sw6与空载XFM1端口KCL功率残差约1.4213毫伏安，
已大于当前近零功率绝对门限1毫伏安；61节点最大残差约1.1922毫伏安。
这说明原生参考自身也存在同量级残差，不能据此认定PSA全部正确，更不能删除失败端口、改变分母下限或放宽门限。
后续需要独立处理极低阻抗支路的数值稳定性和近零功率参考精度，超出本轮路径／属性接入的小修范围。

<a id="celso-recheck-evidence--产物和正式能力的区别"></a>

### 产物和正式能力的区别

临时候选已通过原始模型的显式Snapshot严格检查、bundle自执行、281节点实际Parquet读回及独立改名搬移；
搬移时原bundle和转换输入的旧位置均隐藏，防止绝对路径残留造成假通过。
候选实际Parquet最大复电压误差6.01516488e-6、最大绝对差约0.007305 V。
这些证据只说明能够执行、节点对标及搬移成立，不能替代完整端口门禁，因此没有复制到发布目录或新增数值通过行。

最终生产代码保持任务基线；无需新增发布引擎。小修补丁、测试、候选CLI、六CSV、生成器和搬移门禁均归档至
/tmp/psa-celso-followup-20261210/withdrawn-candidate，摘要和完整失败记录见[机器证据](../../evidence/publications/celso_recheck_evidence.json)。
归档的152项CLI通过、PSA诊断4通过／1失败均属临时候选，不记作最终受支持案例通过。
正式清单和所有既有bundle字节保持，未修改并行课件暂存、提交、推送、部署或重启服务。

<a id="celso-recheck-evidence--重现"></a>

### 重现

以下脚本在新的隔离目录复制锁定官方资产，用未修改的基线CLI复现两算法失败，并输出原生61／61s节点KCL。
PSA诊断副本明确删除前置DataPath、补裸Solve、删除PV debugtrace、把线路定义包装器指向本地官方同字节文件；
三份修改前后摘要均记录在结果中。这些副本不作为原始案例发布输入。

```bash
/tmp/psa-bundle-parity-20261209/venv/bin/python \
  psa/docs/plans/2026-12-10-celso-probe.py \
  --source-root /tmp/psa-remaining60-scan-20261210/Distrib \
  --cli /tmp/psa-celso-followup-20261210/tensoreval \
  --output /tmp/celso-reproduction-new
```

脚本退出0表示诊断完成，数值结论必须读取probe.json的comparison.*.numerical_pass；本轮两项均为false。
该脚本不是发布门禁，不登记正式参考，也不执行官方Python多场景Daily／储能应用。
后续两项Storage InvControl候选未继续实施。

最终校验：目录98项、正式参考清单43项通过；214个运行时投影启用／0禁用，完整性零诊断。
1468份上游源文件字节保持；目录仅更新Celso一条说明，正式数值通过表与全部既有bundle字节不变。
通用缓存CLI已恢复为任务开始时的基线，临时新CLI仅保留在诊断归档中。

<a id="transmission-recheck-evidence"></a>

## Transmission两入口复核结果

原记录：`transmission_recheck_evidence.md`。

本轮继续DOC之后的既定顺序，复核固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的
`Examples/ADiakoptics/TnDSystem/Transmission/Master.dss` 与 `Run_IEEE30.DSS`。
结论：两项仍不接入，发布数量保持212，未支持独立入口60，片段576。达到此前“需要新增模型或大改才可接入则停止”的边界。

<a id="transmission-recheck-evidence--当前实测"></a>

### 当前实测

| 范围 | 最新CLI | OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5 |
|---|---|---|
| 两份原始入口 | 均拒绝PSA.DSS.EXECUTION.EVENT_ORDER，各1条诊断 | Master的Distribution\\master.dss及Run的Master.DSS路径无法在当前Linux环境原样找到 |
| 仅规范化路径的完整诊断副本 | 均拒绝PSA.DSS.SET.UNSUPPORTED，目标activeactor | 均在Set ActiveActor=1报7002：Actor不存在；此前3530节点已达100次迭代，未收敛 |
| 规范路径并仅截取首次Snapshot | 单次Newton检查通过，说明历史Model 3首阻断已过时 | Compile执行完成，但3530节点、100次迭代、Converged=false，不具备数值对标参考资格 |

原始输入及隔离原样副本的81份文件摘要一致。规范路径副本只替换16处Redirect／Compile／Buscoords引用，
首次Snapshot副本另截到首个ActiveActor之前，均明确标为诊断，不作为原样官方入口通过或新增bundle。
完整探针共10次CLI／原生进程执行，未修改原生算法、容差、最大迭代设置或电气参数。
原生进程捕获异常后可退出0，因此同时记录execution_succeeded与converged，不将进程退出0当作研究通过。

<a id="transmission-recheck-evidence--为什么停止"></a>

### 为什么停止

Master注释要求先求解联网网络，再人工选择某个A-Diakoptics研究段，不应整份一次执行；
Run_IEEE30则先Compile整个Master，仍会进入相同Actor研究段。
PSA当前没有activeactor的无损ExecutionStudy映射；完整研究还涉及分区连边、独立Actor生命周期及调度，
不能以忽略Actor设置、串行替代或只保留首个Solve来声称原始完整研究通过。
固定原生环境也未形成完整研究可运行参考，首次Snapshot在官方设置下尚未收敛。

继续接入需要明确研究分段合同、可用的Actor／A-Diakoptics原生参考环境、收敛参考，
再设计分区编排与数值／控制／计量对标。这属于新的专项范围，本轮按原停止条件保存证据后结束，
没有修改生产解析器或求解器，没有新增正式参考case、bundle或数值对比通过记录，也未提交、推送或部署。

<a id="transmission-recheck-evidence--重现"></a>

### 重现

运行[复核脚本](../../../../../psa/docs/plans/2026-12-10-transmission-probe.py)，显式指定固定上游、现有release CLI及安装OpenDSSDirect.py的Python。

```bash
python3 psa/docs/plans/2026-12-10-transmission-probe.py \
  --upstream-root /tmp/psa-bundle-candidates-20261209/Distrib \
  --cli target/psa-full-regression-cache-20261204/release/tensoreval \
  --native-python /tmp/psa-bundle-parity-20261209/venv/bin/python \
  --output-dir /tmp/transmission-recheck-new
```

输出目录必须尚不存在。完整机器记录见[同名JSON](../../evidence/publications/transmission_recheck_evidence.json)，
冻结binary／脚本／81份输入／日志摘要、原生结果、16处路径变更与停止依据。
本轮复用已构建CLI，没有重建tensoreval或运行全局格式化。目录清单只更正这两个入口的过时首诊断，不改变发布数量。

复核脚本实际完成10次探针；目录98项测试通过，212个bundle完整性零诊断。核对本轮只更正两行诊断、其余清单字节保留，81份官方输入未变。

<a id="remaining60-scan-20261210"></a>

## 剩余60项入口：2026-12-10全量扫描

原记录：`remaining60_scan_20261210.md`。

完成60项原样linked转换及60项严格Newton检查：6项仅转换成功且全部`circuit_bootstrap=false`，严格检查0通过，0超时。没有新增bundle，数量保持212已发布／60未发布／576片段。

下面按下一步工作方向归类；29项专项不代表每项必需大改，6项优先候选也尚未证实都能小改接入。20项会话／辅助／模板包含历史上被列为独立入口的片段，本轮保留发布清单，不直接改分类计数。

| 工作方向 | 数量 |
|---|---:|
| 优先验证：已有器件／运行时或调用环境 | 6 |
| 编排／器件／动态专项 | 29 |
| 依赖会话／辅助／模板入口 | 20 |
| 缺外部资产 | 2 |
| 原生参考／求解合同阻断 | 3 |

<a id="remaining60-scan-20261210--优先验证顺序"></a>

### 优先验证顺序

| 顺序 | 入口 | 依据与下一步 |
|---:|---|---|
| 1 | `EPRITestCircuits/ckt5/RunVplot_ckt5.dss` | 原引用Master.dss不存在；提供与官方Master_ckt5.dss同字节别名后，入口字节不变，CLI通过且原生完成、3437节点末态收敛。尚未做数值／计量门禁，别名是额外调用环境。 |
| 2 | `Examples/StoCtrl_SeasonTarget/IEEE13NodecktMOD.dss` | 拒绝SeasonRating／SeasonSignal；原生原样完成、41节点末态收敛。诊断删除季节全局设置后基础Snapshot通过；已有季节评级和储能目标运行时，仍需验证XYCurve到季节索引语义。 |
| 3 | `Examples/StoCtrl_SeasonTarget/Run_example.dss` | 同一季节设置缺口；原生三阶段Yearly原样完成、41节点末态收敛。删除季节设置后仍要求显式number；需原生默认8760步、重建时钟和完整季节控制／计量轨迹门禁。 |
| 4 | `Examples/Celso_Example/DSSFiles/IEEE123Master.dss` | 错误的IEEELineCodes路径、Windows DataPath及无Solve的模型入口；修两处路径并显式Snapshot后仍拒绝Loads.dss BatchEdit。原生仅Compile／CalcV初始化，尚非受控潮流参考。 |
| 5 | `Examples/InverterTechNote/ReactivePower/11_3_ReactivePowerViolation.dss` | Storage目标的InvControl DRC被PVSystem范围检查拒绝。原生执行完成且末态收敛；Storage器件已存在，但需扩展储能逆变控制及能力／SOC／轨迹合同。 |
| 6 | `Examples/InverterTechNote/kWRated/11_2_kWRatedViolation.dss` | Storage目标的VoltWatt被PVSystem范围检查拒绝，voltWattCH_curve仍未知。原生完成且末态收敛；充放电曲线和容量限制需要单独设计对标。 |

六项复用已有线路、储能等器件方向；储能InvControl仍需控制功能扩展，不能把已支持Storage当作已支持它的DRC／VoltWatt。RunVplot需要先明确额外主文件别名的来源／发布合同，再做exact数值与计量能力边界验证。SeasonTarget应先对基础Snapshot，再验证年度隐式默认步数、季节信号0／1与当前从1开始的评级索引，以及三段年度控制／计量轨迹；不能删除季节设置后发布。Celso需先明确模型入口的调用者Study，再处理BatchEdit与有控制的实际Solve。

<a id="remaining60-scan-20261210--补充原生与剥层证据"></a>

### 补充原生与剥层证据

固定OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5。挑选16项原样入口、各用独立完整输入副本及新context：7项执行完成且末态收敛，2项完成但末态未收敛，7项执行失败。无算法／容差替换，只检查Compile完成及最后状态，未证明完整时序每步收敛，更未做PSA数值对标。

- NCIM Kundur原样在Export deltaf报错；仅去导出后的诊断副本仍33节点、200次未收敛。IEEE118原样354节点100次、IEEE9500原样9495节点1000次也未收敛。
- VCCS HWDyn与动态Kundur原生能执行、末态收敛，但去Monitor诊断后PSA分别明确拒绝VCCS与Generator.DynamicEq／DynOut；不能按Monitor适配小改估算。
- WindGen动态原生报unknown class WindGen。异常后的残留Converged=true不计成功，CLI去Monitor后仍拒绝WindGen对象。
- Celso修路径／删除Windows DataPath后原生Compile只完成CalcV初始化，无实际Solve，不能充当受控潮流参考。
- 另15次修改输入／补充调用环境的诊断调用全部单列，不并入原始120次结果。首次诊断驱动在第三case前置断言中止，前两case共4调用的完整日志保留，耗时记null；后续v2完成6调用、extra完成5调用。

<a id="remaining60-scan-20261210--全部60项"></a>

### 全部60项

`C/B`表示linked是否成功及解析器报告的Circuit bootstrap；未取得bootstrap不根据本地源码猜测。所有原样严格检查均失败，详细代码、历史诊断、完整stdout及SHA见[JSON](../../evidence/scans/remaining60_scan_20261210.json)，平面表见[CSV](../../remaining60_scan_20261210.csv)。

| ID | 入口 | 工作方向 | C/B | 当前实际缺口及证据范围 |
|---:|---|---|---|---|
| 1 | `EPRITestCircuits/ckt24/AnnualSimulation.dss` | 依赖会话／辅助／模板入口 | success/false | linked成功但circuit_bootstrap=false；独立QSTS无网络，需调用者预载ckt24，不是年度网络本身不支持。 |
| 2 | `EPRITestCircuits/ckt5/RunVplot_ckt5.dss` | 优先验证：已有器件／运行时或调用环境 | failure/未取得 | 原引用Master.dss不存在；提供与官方Master_ckt5.dss同字节别名后，入口字节不变，CLI通过且原生完成、3437节点末态收敛。尚未做数值／计量门禁，别名是额外调用环境。 |
| 3 | `EPRITestCircuits/ckt5/Run_Master_ckt5-7proc-V2.dss` | 编排／器件／动态专项 | failure/未取得 | 当前首阻断为Set cpu，源码有NewActor／ActiveActor；旧几何诊断不能代表现状。需Actor生命周期及并行研究合同。 |
| 4 | `EPRITestCircuits/ckt5/Run_Master_ckt5-7proc.dss` | 编排／器件／动态专项 | failure/未取得 | 当前首阻断为Set cpu，源码有NewActor／ActiveActor；旧几何诊断不能代表现状。需Actor生命周期及并行研究合同。 |
| 5 | `EPRITestCircuits/ckt5/Run_Master_ckt5.dss` | 编排／器件／动态专项 | failure/未取得 | 当前拒绝native lifecycle time，源码同时有Actor／CPU指令；不能只删除计时命令即视为完整研究通过。 |
| 6 | `Examples/ADiakoptics/EPRI_Ckt5-G/Master.DSS` | 编排／器件／动态专项 | failure/未取得 | 当前EVENT_ORDER；源码后续有A-Diakoptics／Actor。路径和事件顺序只是首层，完整研究仍需编排。 |
| 7 | `Examples/ADiakoptics/EPRI_Ckt7-G/Master_ckt7.dss` | 编排／器件／动态专项 | failure/未取得 | 当前EVENT_ORDER；源码后续有A-Diakoptics／Actor。路径和事件顺序只是首层，完整研究仍需编排。 |
| 8 | `Examples/ADiakoptics/IEEE_123_Bus-G/Master.DSS` | 编排／器件／动态专项 | failure/未取得 | 当前EVENT_ORDER；源码后续有A-Diakoptics／Actor。路径和事件顺序只是首层，完整研究仍需编排。 |
| 9 | `Examples/ADiakoptics/IEEE_13_Bus/IEEE13Nodeckt.dss` | 编排／器件／动态专项 | failure/未取得 | IEEELineCodes包装器相对路径错误，正文后续有Actor／A-Diakoptics；不能只按路径小改估算。 |
| 10 | `Examples/ADiakoptics/IEEE_13_Bus/IEEELineCodes.DSS` | 依赖会话／辅助／模板入口 | failure/未取得 | 仅Redirect的IEEELineCodes包装器，引用错误；修引用后也只是公共定义，无独立研究。 |
| 11 | `Examples/ADiakoptics/TnDSystem/Transmission/Master.dss` | 编排／器件／动态专项 | failure/未取得 | 原样EVENT_ORDER；此前定向复核规范路径后遇activeactor、原生Actor不存在且首Snapshot未收敛。保留完整研究边界。 |
| 12 | `Examples/ADiakoptics/TnDSystem/Transmission/Run_IEEE30.DSS` | 编排／器件／动态专项 | failure/未取得 | Compile Transmission Master后继承Actor研究；原样EVENT_ORDER，规范路径后仍有Actor和原生参考问题。 |
| 13 | `Examples/ADiakoptics/ckt24/AnnualSimulation.dss` | 依赖会话／辅助／模板入口 | success/false | linked成功但circuit_bootstrap=false；年度求解片段需预载ckt24，不代表已独立通过。 |
| 14 | `Examples/ADiakoptics/ckt24/master_ckt24.dss` | 编排／器件／动态专项 | failure/未取得 | 当前EVENT_ORDER；正文含NewActor／ActiveActor／A-Diakoptics，需分区研究编排合同。 |
| 15 | `Examples/Celso_Example/DSSFiles/IEEE123Master.dss` | 优先验证：已有器件／运行时或调用环境 | failure/未取得 | 错误的IEEELineCodes路径、Windows DataPath及无Solve的模型入口；修两处路径并显式Snapshot后仍拒绝Loads.dss BatchEdit。原生仅Compile／CalcV初始化，尚非受控潮流参考。 |
| 16 | `Examples/Celso_Example/DSSFiles/IEEELineCodes.DSS` | 依赖会话／辅助／模板入口 | failure/未取得 | 仅Redirect的IEEELineCodes包装器，相对路径错误；不构成独立研究。 |
| 17 | `Examples/DOCTechNote/ExamplesMaster.dss` | 依赖会话／辅助／模板入口 | failure/未取得 | 四个DOC案例共用setup；初次Solve后再定义Relay／Meter且BatchEdit后无Solve。原生Compile完成只说明初始Snapshot，无新定义保护的后续研究。 |
| 18 | `Examples/Dynamic_Expressions/Dynamic_KundurDynExp-steady-state-only.dss` | 编排／器件／动态专项 | failure/未取得 | 虽然文件名steady-state-only，Generator仍含Damp、DynamicEq／DynOut、Mass、Xd等未支持属性；需区分静态参数和外部动态模型合同。 |
| 19 | `Examples/Dynamic_Expressions/Dynamic_KundurDynExp.dss` | 编排／器件／动态专项 | failure/未取得 | 原样先拒绝Monitor请求；诊断副本删Monitor／输出后明确拒绝Generator.DynamicEq／DynOut外部模型。原生完整执行末态收敛不能弥补PSA模型缺口。 |
| 20 | `Examples/ExpControl/SolveAndExportMonitors.dss` | 依赖会话／辅助／模板入口 | success/false | linked成功但circuit_bootstrap=false；仅求解及导出已存在Monitor，需调用者建立网络／控制。 |
| 21 | `Examples/GICExample/GIC_Example.dss` | 编排／器件／动态专项 | failure/未取得 | GICLine／GICTransformer及0.1Hz专门研究；当前先拒绝frequency／latlongcoords，需核查低频等值及器件映射，不能据两条首诊断承诺小改。 |
| 22 | `Examples/HarmonicsTMode/Default_Profile.DSS` | 依赖会话／辅助／模板入口 | failure/未取得 | 只声明LoadShape、无Circuit；本目录缺LoadShape1.CSV。同名其他目录文件未证实等价，不替代原资产。 |
| 23 | `Examples/HarmonicsVariableLoad/Default_Profile.DSS` | 依赖会话／辅助／模板入口 | failure/未取得 | 只声明LoadShape、无Circuit；本目录缺LoadShape1.CSV。同名其他目录文件未证实等价，不替代原资产。 |
| 24 | `Examples/IBRDynamics_Cases/GFL_IEEE123/Run_IEEE123Bus_GFLDaily_DynExp.DSS` | 编排／器件／动态专项 | failure/未取得 | PVSystem／Storage.DynamicEq、DynOut无现有无损映射；涉及用户动态表达式及状态输出，不能只接脚本。 |
| 25 | `Examples/InverterTechNote/ReactivePower/11_3_ReactivePowerViolation.dss` | 优先验证：已有器件／运行时或调用环境 | failure/未取得 | Storage目标的InvControl DRC被PVSystem范围检查拒绝。原生执行完成且末态收敛；Storage器件已存在，但需扩展储能逆变控制及能力／SOC／轨迹合同。 |
| 26 | `Examples/InverterTechNote/kWRated/11_2_kWRatedViolation.dss` | 优先验证：已有器件／运行时或调用环境 | failure/未取得 | Storage目标的VoltWatt被PVSystem范围检查拒绝，voltWattCH_curve仍未知。原生完成且末态收敛；充放电曲线和容量限制需要单独设计对标。 |
| 27 | `Examples/Loadshapes/LoadShape_How_To.DSS` | 依赖会话／辅助／模板入口 | failure/未取得 | LoadShape教学脚本有占位Circuit和多种资产示范，缺Loadshape5a.DSS等；原生先遇LoadShape1.csv大小写。修首文件也不变成完整独立案例。 |
| 28 | `Examples/MemoryMappingLoadShapes/ckt24/main_template.dss` | 依赖会话／辅助／模板入口 | failure/未取得 | main_template依赖调用者变量@loadshape_script_dss；需先定义模板实例及资产合同，不将未展开模板视为独立研究。 |
| 29 | `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/CloudTransient.dss` | 依赖会话／辅助／模板入口 | failure/未取得 | 无Circuit的CloudTransient片段，局部solarramp.csv缺失；其他目录SolarRamp.csv不自动替代，需预载网络及明确曲线来源。 |
| 30 | `Examples/NCIM/Xmission_System_Kundur2Area/Master.dss` | 原生参考／求解合同阻断 | failure/未取得 | 原样拒绝deltaF／deltaZ／Jacobian／summary导出，原生在deltaf报错；删输出后仍缺NCIM／miniterations映射，原生完成但33节点200次未收敛。先建立可用参考。 |
| 31 | `Examples/Parallel_Processing/PProcessing_scripting.dss` | 编排／器件／动态专项 | failure/未取得 | Compile路径不存在且后续有NewActor；需并行编排合同，不只是路径修复。 |
| 32 | `Examples/Paulo_Example/DSSFiles/solve_daily.dss` | 依赖会话／辅助／模板入口 | success/false | linked成功但circuit_bootstrap=false；独立Daily无网络，需Paulo模型／会话。 |
| 33 | `Examples/Paulo_Example/DSSFiles/solve_snapshot.dss` | 依赖会话／辅助／模板入口 | success/false | linked成功但circuit_bootstrap=false；独立Snapshot无网络，需Paulo模型／会话。 |
| 34 | `Examples/Scripts/1-Phase Transformer.DSS` | 依赖会话／辅助／模板入口 | failure/未取得 | 无Circuit的单相变压器教学片段，重复New；原生报必须先创建Circuit。不能只放宽重复声明就计新增bundle。 |
| 35 | `Examples/Scripts/AnnualSimulation.dss` | 依赖会话／辅助／模板入口 | success/false | linked成功但circuit_bootstrap=false；年度求解通用片段，需调用者预载网络。 |
| 36 | `Examples/Scripts/MultstepDG.DSS` | 依赖会话／辅助／模板入口 | failure/未取得 | 预载网络的多步DG教学模板；DisableUnit1..5／EnableUnit等调用者文件未提供，需先明确实例。 |
| 37 | `Examples/Scripts/OneWeekScript.dss` | 依赖会话／辅助／模板入口 | failure/未取得 | 无Circuit，EnergyMeter引用预先存在的Line.ln5710794-3；需已有馈线会话。 |
| 38 | `Examples/Scripts/PiecewiseAnnualScript.dss` | 依赖会话／辅助／模板入口 | failure/未取得 | 无Circuit且电容母线为.....占位；属于分段年度教学模板，需实例化而非放宽节点校验。 |
| 39 | `Examples/StoCtrl_Current_PeakShave/Add_Issues.dss` | 依赖会话／辅助／模板入口 | failure/未取得 | 先Solve再改线路ampacity的辅助片段，无Circuit；当前另拒绝求解后模型修改，需绑定既有PeakShave研究。 |
| 40 | `Examples/StoCtrl_SeasonTarget/IEEE13NodecktMOD.dss` | 优先验证：已有器件／运行时或调用环境 | failure/未取得 | 拒绝SeasonRating／SeasonSignal；原生原样完成、41节点末态收敛。诊断删除季节全局设置后基础Snapshot通过；已有季节评级和储能目标运行时，仍需验证XYCurve到季节索引语义。 |
| 41 | `Examples/StoCtrl_SeasonTarget/Run_example.dss` | 优先验证：已有器件／运行时或调用环境 | failure/未取得 | 同一季节设置缺口；原生三阶段Yearly原样完成、41节点末态收敛。删除季节设置后仍要求显式number；需原生默认8760步、重建时钟和完整季节控制／计量轨迹门禁。 |
| 42 | `Examples/UPFC_Test/UPFC_test_3.dss` | 编排／器件／动态专项 | failure/未取得 | 当前明确拒绝UPFC和UPFCControl对象，已越过历史元数据诊断；需专门器件和控制模型。 |
| 43 | `Examples/VCCS/DG_Prot_Fdr.dss` | 编排／器件／动态专项 | failure/未取得 | Monitor mode加项／residual为首阻断；源码含VCCS及9600动态步。PSA未找到VCCS映射，需VCCS模型、滤波／保护与通道合同。 |
| 44 | `Examples/VCCS/HWDyn.dss` | 编排／器件／动态专项 | failure/未取得 | Monitor的VCCS状态／故障目标不支持；删除Monitor的诊断副本进一步明确拒绝VCCS对象。原生完成、末态收敛不代表PSA已有VCCS。 |
| 45 | `Examples/VCCS/HWPLL.dss` | 编排／器件／动态专项 | failure/未取得 | VCCS状态／故障Monitor目标不支持；结合源码器件和同组HWDyn剥层结果，需VCCS／PLL动态与通道合同。未单独执行剥层或原生。 |
| 46 | `Examples/VCCS/HWPLL3.dss` | 编排／器件／动态专项 | failure/未取得 | VCCS状态／故障Monitor目标不支持；结合源码器件和同组HWDyn剥层结果，需三相VCCS／PLL动态与通道合同。未单独执行剥层或原生。 |
| 47 | `Examples/VCCS/HWtest.dss` | 编排／器件／动态专项 | failure/未取得 | 当前明确拒绝VCCS.PV1和PV3，需器件映射／方程及多目标对标。 |
| 48 | `Examples/VSConverter/vsc0test.dss` | 编排／器件／动态专项 | failure/未取得 | 当前明确拒绝VSConverter对象，需交直流换流器模型和研究合同。 |
| 49 | `Examples/VSConverter/vsc1test.dss` | 编排／器件／动态专项 | failure/未取得 | 除RegControl.eventlog外，仍明确拒绝VSConverter；不能按元数据字段小改估算。 |
| 50 | `Examples/VSConverter/vsctest.dss` | 编排／器件／动态专项 | failure/未取得 | 当前明确拒绝VSConverter对象，不能继续用历史四导体首诊断解释。 |
| 51 | `Examples/WindGenerator/WindGen_GFL_Dynamics/Run_IEEE123Bus_GFLDaily.DSS` | 编排／器件／动态专项 | failure/未取得 | Monitor为首阻断；删除Monitor后明确拒绝WindGen。固定原生环境也报unknown class WindGen；报错后残留Converged=true不计原生成功。 |
| 52 | `Examples/WindGenerator/WindGen_QSTS/Run_IEEE123Bus_GFLDaily.DSS` | 编排／器件／动态专项 | failure/未取得 | 明确拒绝WindGen对象；需要风机模型和支持该类的可用原生版本。 |
| 53 | `IEEETestCases/123Bus/WindRamp.DSS` | 缺外部资产 | failure/未取得 | Windoutput.txt在整个1468文件归档中不存在，先补权威资产／来源；不能凭同名或合成曲线声称原案例通过。 |
| 54 | `IEEETestCases/123Bus/WindRampRevRegTest.DSS` | 缺外部资产 | failure/未取得 | 与WindRamp相同，缺Windoutput.txt，先补权威资产；后续控制语义仍需复核。 |
| 55 | `IEEETestCases/4wire-Delta/Kersting4wireIndMotor.dss` | 编排／器件／动态专项 | failure/未取得 | 四导体首层已越过；当前Generator Model 6要求外部用户模型，不能用已有IndMach012或普通负荷无证替代。 |
| 56 | `IEEETestCases/4wire-Delta/Kersting4wire_Lagging.dss` | 编排／器件／动态专项 | failure/未取得 | 当前Generator Model 6外部模型缺口，历史节点映射诊断已过时。需外部用户模型／参考专项。 |
| 57 | `IEEETestCases/4wire-Delta/Kersting4wire_Leading.dss` | 编排／器件／动态专项 | failure/未取得 | 当前Generator Model 6外部模型缺口，历史节点映射诊断已过时。需外部用户模型／参考专项。 |
| 58 | `IEEETestCases/8500-Node/CloudTransient.dss` | 依赖会话／辅助／模板入口 | failure/未取得 | 无Circuit的CloudTransient片段且局部solarramp.csv缺失；不能直接复用IEEE123曲线宣称原始8500独立入口通过。 |
| 59 | `IEEETestCases/IEEE118Bus/master_file.dss` | 原生参考／求解合同阻断 | failure/未取得 | SetKVbase、NCIM／miniterations、Solve参数及summary映射待补；原生原样执行完成但354节点100次未收敛。先获得官方设置下可信收敛参考。 |
| 60 | `IEEETestCases/ieee9500dss/ieee9500_base.dss` | 原生参考／求解合同阻断 | failure/未取得 | 111条导线ampacity／几何诊断；原生原样完成但9495节点1000次未收敛。不能将去掉载流量正值校验视为数值接入完成。 |

<a id="remaining60-scan-20261210--冻结重现及验收范围"></a>

### 冻结、重现及验收范围

上游固定`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，归档SHA256 `d14f16aacf2fd47ae9b00b6ca0312e4634abb5b576db2a9a8944f124537e4d23`。从归档新解压1468文件，全树扫描前后逐文件SHA一致。CLI SHA256 `10fb609201a408ab2f541972a70d24a9665c1141c3856f077c67e04bd3ba07d3`，与已过DOC 2_2门禁的binary相同，本轮未重建。

linked限20秒，严格检查限30秒，最多3进程。120调用最长约0.565秒，无超时；输入只读，副本内生成输出。严格检查显式Newton；这只是导入／执行可行性扫描，没有作OpenDSS数值一致性断言。后续数值验收必须显式exact并保持既定1e-3门限。

JSON嵌入全部151次已完成调用的完整日志及SHA、原始清单文本、全树摘要和补充脚本原文；诊断副本的修改及其与原始输入的区别单独记录。逐项首代码可能是元数据warning，不能用首代码或诊断数量估算工作量。历史conversion_report诊断不在本轮批量覆盖。

重现主扫描：在新的隔离目录解压上述归档，使目录内有Distrib；放入匹配SHA的tensoreval，从JSON取raw_scan.baseline及catalog_snapshot_text分别写baseline.json和catalog-before.csv（清单用write_bytes(text.encode())保留原始混合换行）；然后运行仓库脚本：

```bash
python3 psa/docs/plans/2026-12-10-remaining60-scan.py --work-dir /tmp/remaining60-recheck-new
```

补充原生／诊断的实际脚本在JSON的recipes，运行前统一替换固定scratch路径并保留隔离副本。原生环境版本必须匹配。首次驱动的错误和后续纠正均保留；仅复现成功部分时，可只运行前两case，接续v2和extra。正式接入还需要完整数值、控制／计量、bundle独立搬移及消费端合同验收；本报告没有新增任何正式参考或发布结果。

<a id="remaining60-scan-20261210--最终验证"></a>

### 最终验证

目录98项Python测试通过，212个bundle投影完整性零诊断；主仓、Sparrowzz与zjudss的diff检查通过。
再次核对60项唯一入口、151份完整日志SHA、1468份原始输入、冻结binary和清单字节均一致；报告链接有效。
本轮未改生产代码，不重建CLI，不把历史Rust门禁记成本轮新执行。

<a id="runvplot-ckt5"></a>

## RunVplot补充主文件别名的接入证据

原记录：`runvplot_ckt5_publication_evidence.md`。

`EPRITestCircuits/ckt5/RunVplot_ckt5.dss`已接入，当前213个发布入口、59个未发布入口及576个片段。
上游固定3b208397160213cae4a9e2d0a7d1aa3528ce26e1；原归档没有脚本所引用的Master.dss。
本例输入包显式补充Master.dss，字节等于同目录官方Master_ckt5.dss，SHA256为
`db5702950f036250cc00a9b6ad1ae7af3c05b6b1a2568747375af134be3f2bf5`。
原始入口及所有被引用官方资产保持原字节；没有修改求解器、通用解析器或添加缺文件猜测。
原归档仍会报INCLUDE_LOAD_FAILED；发布结论明确依赖这份有来源的补充资产。

Normal及Newton均显式exact、固定1e-3：3437个原生节点全部覆盖，PSA额外36个内部节点精确为零。
最大归一化复电压误差分别为3.69e-6和3.72e-6，电源三相V/I/PQ、全网损耗、4个电容终态及2个计量器绑定均通过。
原生没有RegControl；未采样Snapshot的计量积分寄存器、区域认领与容量不在等价声明内。

使用OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5独立生成5张参考CSV，重新生成的CSV与元数据逐字节一致。
标准bundle复用dss_execution／40表与Newton／exact，无新schema字段；原位与独立改名搬移运行保存的Parquet逐字节一致。
另用CLI只读回实际Parquet而不重新运行研究，确认3437原生节点及36额外零节点，误差3.717422217739541e-6。

完整输入、binary、manifest、日志和产物摘要见[JSON](../../evidence/publications/runvplot_ckt5_publication_evidence.json)。
可用[发布检查脚本](../../../../../psa/ci/check_runvplot_publication.py)重现；脚本只生成和验证，不自动登记目录：

```bash
python3 psa/ci/check_runvplot_publication.py \
  --cli target/psa-full-regression-cache-20261204/release/tensoreval \
  --source-root /tmp/psa-remaining60-scan-20261210/Distrib \
  --work-dir /tmp/runvplot-reproduction-new \
  --native-python /tmp/psa-bundle-parity-20261209/venv/bin/python
```

工作目录必须尚不存在。Rust消费者为`runvplot_reference::official_runvplot_with_documented_master_alias_matches_native`，
正式参考登记在PSA清单中。本轮没有部署或重启zjudss，也未扩大既有服务端验收记录。

<a id="season-base"></a>

## SeasonTarget基础Snapshot接入与年度停止

原记录：`season_base_publication_evidence.md`。

新增`Examples/StoCtrl_SeasonTarget/IEEE13NodecktMOD.dss`，当前214个发布入口、58个未发布入口、576个片段。
七份官方输入保持原字节，保留SeasonRating／SeasonSignal及XYCurve，没有删除设置或补写电气参数。

最终准入仅限无StorageController、无EnergyMeter的单步Snapshot；活动曲线须存在且合法，设置跨Clear保留。
原生季节过载CSV不生成，不将其筛选规则映射成计量积分评级；其他组合明确拒绝。
没有新增电气模型、DataFrame门面字段或年度默认步数。

Normal／Newton均显式exact、固定1e-3，全部41个原生节点、电源三相V/I/PQ、源／损耗及3个调压器终态通过。
正式原生参考4张CSV及元数据独立重新生成后逐字节一致。标准bundle冻结Newton／exact，
原位与独立改名搬移运行的Parquet逐字节一致；仅读回实际保存产物再次核对41节点，
最大归一化复电压误差`7.899636841883397e-5`，最大绝对差约0.193 V。
完整文件、binary、manifest、参数、日志和产物摘要见[JSON](../../evidence/publications/season_base_publication_evidence.json)。

```bash
python3 psa/ci/check_season_base_publication.py \
  --cli target/psa-full-regression-cache-20261204/release/tensoreval \
  --source-root /tmp/psa-remaining60-scan-20261210/Distrib \
  --native-python /tmp/psa-bundle-parity-20261209/venv/bin/python \
  --work-dir /tmp/season-base-reproduction-new
```

输出目录必须尚不存在。脚本生成并验证，不自动更新发布清单。
正式消费者为`season_target_reference::official_season_base_snapshot_matches_native_with_original_settings`。
静态电容沿用既有并联导纳表示，不声明独立电容状态表等价。

年度`Run_example.dss`不发布：临时候选虽然完整运行约12秒，完整监测VI及储能轨迹仍不一致。
原生第114小时先执行储能即时动作，重采样取消Reg2的延时升档；PSA当前先完成调压再采样储能，漏掉本时点放电。
需要跨控制器共同队列、重新采样与取消动作的专项改造，已按此前停止条件结束自动接入。
临时年度步数、季节数组及内部曲线下放均撤回，没有把失败探针留作已支持功能。
停止依据摘要见[PSA 导入与发布契约](../../../../../psa/docs/PSA_IMPORT_AND_RELEASE.md) §8.3，可重现队列诊断见[探针脚本](../../../../../psa/docs/plans/2026-12-10-season-target-queue-probe.py)。
