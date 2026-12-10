# 剩余60项入口：2026-12-10全量扫描

完成60项原样linked转换及60项严格Newton检查：6项仅转换成功且全部`circuit_bootstrap=false`，严格检查0通过，0超时。没有新增bundle，数量保持212已发布／60未发布／576片段。

下面按下一步工作方向归类；29项专项不代表每项必需大改，6项优先候选也尚未证实都能小改接入。20项会话／辅助／模板包含历史上被列为独立入口的片段，本轮保留发布清单，不直接改分类计数。

| 工作方向 | 数量 |
|---|---:|
| 优先验证：已有器件／运行时或调用环境 | 6 |
| 编排／器件／动态专项 | 29 |
| 依赖会话／辅助／模板入口 | 20 |
| 缺外部资产 | 2 |
| 原生参考／求解合同阻断 | 3 |

## 优先验证顺序

| 顺序 | 入口 | 依据与下一步 |
|---:|---|---|
| 1 | `EPRITestCircuits/ckt5/RunVplot_ckt5.dss` | 原引用Master.dss不存在；提供与官方Master_ckt5.dss同字节别名后，入口字节不变，CLI通过且原生完成、3437节点末态收敛。尚未做数值／计量门禁，别名是额外调用环境。 |
| 2 | `Examples/StoCtrl_SeasonTarget/IEEE13NodecktMOD.dss` | 拒绝SeasonRating／SeasonSignal；原生原样完成、41节点末态收敛。诊断删除季节全局设置后基础Snapshot通过；已有季节评级和储能目标运行时，仍需验证XYCurve到季节索引语义。 |
| 3 | `Examples/StoCtrl_SeasonTarget/Run_example.dss` | 同一季节设置缺口；原生三阶段Yearly原样完成、41节点末态收敛。删除季节设置后仍要求显式number；需原生默认8760步、重建时钟和完整季节控制／计量轨迹门禁。 |
| 4 | `Examples/Celso_Example/DSSFiles/IEEE123Master.dss` | 错误的IEEELineCodes路径、Windows DataPath及无Solve的模型入口；修两处路径并显式Snapshot后仍拒绝Loads.dss BatchEdit。原生仅Compile／CalcV初始化，尚非受控潮流参考。 |
| 5 | `Examples/InverterTechNote/ReactivePower/11_3_ReactivePowerViolation.dss` | Storage目标的InvControl DRC被PVSystem范围检查拒绝。原生执行完成且末态收敛；Storage器件已存在，但需扩展储能逆变控制及能力／SOC／轨迹合同。 |
| 6 | `Examples/InverterTechNote/kWRated/11_2_kWRatedViolation.dss` | Storage目标的VoltWatt被PVSystem范围检查拒绝，voltWattCH_curve仍未知。原生完成且末态收敛；充放电曲线和容量限制需要单独设计对标。 |

六项复用已有线路、储能等器件方向；储能InvControl仍需控制功能扩展，不能把已支持Storage当作已支持它的DRC／VoltWatt。RunVplot需要先明确额外主文件别名的来源／发布合同，再做exact数值与计量能力边界验证。SeasonTarget应先对基础Snapshot，再验证年度隐式默认步数、季节信号0／1与当前从1开始的评级索引，以及三段年度控制／计量轨迹；不能删除季节设置后发布。Celso需先明确模型入口的调用者Study，再处理BatchEdit与有控制的实际Solve。

## 补充原生与剥层证据

固定OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5。挑选16项原样入口、各用独立完整输入副本及新context：7项执行完成且末态收敛，2项完成但末态未收敛，7项执行失败。无算法／容差替换，只检查Compile完成及最后状态，未证明完整时序每步收敛，更未做PSA数值对标。

- NCIM Kundur原样在Export deltaf报错；仅去导出后的诊断副本仍33节点、200次未收敛。IEEE118原样354节点100次、IEEE9500原样9495节点1000次也未收敛。
- VCCS HWDyn与动态Kundur原生能执行、末态收敛，但去Monitor诊断后PSA分别明确拒绝VCCS与Generator.DynamicEq／DynOut；不能按Monitor适配小改估算。
- WindGen动态原生报unknown class WindGen。异常后的残留Converged=true不计成功，CLI去Monitor后仍拒绝WindGen对象。
- Celso修路径／删除Windows DataPath后原生Compile只完成CalcV初始化，无实际Solve，不能充当受控潮流参考。
- 另15次修改输入／补充调用环境的诊断调用全部单列，不并入原始120次结果。首次诊断驱动在第三case前置断言中止，前两case共4调用的完整日志保留，耗时记null；后续v2完成6调用、extra完成5调用。

## 全部60项

`C/B`表示linked是否成功及解析器报告的Circuit bootstrap；未取得bootstrap不根据本地源码猜测。所有原样严格检查均失败，详细代码、历史诊断、完整stdout及SHA见[JSON](remaining60_scan_20261210.json)，平面表见[CSV](remaining60_scan_20261210.csv)。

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

## 冻结、重现及验收范围

上游固定`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，归档SHA256 `d14f16aacf2fd47ae9b00b6ca0312e4634abb5b576db2a9a8944f124537e4d23`。从归档新解压1468文件，全树扫描前后逐文件SHA一致。CLI SHA256 `10fb609201a408ab2f541972a70d24a9665c1141c3856f077c67e04bd3ba07d3`，与已过DOC 2_2门禁的binary相同，本轮未重建。

linked限20秒，严格检查限30秒，最多3进程。120调用最长约0.565秒，无超时；输入只读，副本内生成输出。严格检查显式Newton；这只是导入／执行可行性扫描，没有作OpenDSS数值一致性断言。后续数值验收必须显式exact并保持既定1e-3门限。

JSON嵌入全部151次已完成调用的完整日志及SHA、原始清单文本、全树摘要和补充脚本原文；诊断副本的修改及其与原始输入的区别单独记录。逐项首代码可能是元数据warning，不能用首代码或诊断数量估算工作量。历史conversion_report诊断不在本轮批量覆盖。

重现主扫描：在新的隔离目录解压上述归档，使目录内有Distrib；放入匹配SHA的tensoreval，从JSON取raw_scan.baseline及catalog_snapshot_text分别写baseline.json和catalog-before.csv（清单用write_bytes(text.encode())保留原始混合换行）；然后运行仓库脚本：

```bash
python3 psa/docs/plans/2026-12-10-remaining60-scan.py --work-dir /tmp/remaining60-recheck-new
```

补充原生／诊断的实际脚本在JSON的recipes，运行前统一替换固定scratch路径并保留隔离副本。原生环境版本必须匹配。首次驱动的错误和后续纠正均保留；仅复现成功部分时，可只运行前两case，接续v2和extra。正式接入还需要完整数值、控制／计量、bundle独立搬移及消费端合同验收；本报告没有新增任何正式参考或发布结果。

## 最终验证

目录98项Python测试通过，212个bundle投影完整性零诊断；主仓、Sparrowzz与zjudss的diff检查通过。
再次核对60项唯一入口、151份完整日志SHA、1468份原始输入、冻结binary和清单字节均一致；报告链接有效。
本轮未改生产代码，不重建CLI，不把历史Rust门禁记成本轮新执行。
