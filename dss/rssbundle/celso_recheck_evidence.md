# Celso IEEE123候选复核与停止依据

本轮未发布Celso，目录维持214个bundle／58个未发布入口／576个片段；正式参考保持502个case／882张CSV。
路径、显式调用方研究和PV诊断开关的小型候选已验证能够执行，但完整线路端口数值门禁未通过。
候选生产补齐及其测试、参考资产均已撤回并归档，不留下失败测试、ignored测试或未证实的正式能力。

## 已排除的导入障碍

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

## 完整对标发现的数值边界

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

## 产物和正式能力的区别

临时候选已通过原始模型的显式Snapshot严格检查、bundle自执行、281节点实际Parquet读回及独立改名搬移；
搬移时原bundle和转换输入的旧位置均隐藏，防止绝对路径残留造成假通过。
候选实际Parquet最大复电压误差6.01516488e-6、最大绝对差约0.007305 V。
这些证据只说明能够执行、节点对标及搬移成立，不能替代完整端口门禁，因此没有复制到发布目录或新增数值通过行。

最终生产代码保持任务基线；无需新增发布引擎。小修补丁、测试、候选CLI、六CSV、生成器和搬移门禁均归档至
/tmp/psa-celso-followup-20261210/withdrawn-candidate，摘要和完整失败记录见[机器证据](celso_recheck_evidence.json)。
归档的152项CLI通过、PSA诊断4通过／1失败均属临时候选，不记作最终受支持案例通过。
正式清单和所有既有bundle字节保持，未修改并行课件暂存、提交、推送、部署或重启服务。

## 重现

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
