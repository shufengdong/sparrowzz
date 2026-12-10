# Transmission两入口复核结果

本轮继续DOC之后的既定顺序，复核固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的
`Examples/ADiakoptics/TnDSystem/Transmission/Master.dss` 与 `Run_IEEE30.DSS`。
结论：两项仍不接入，发布数量保持212，未支持独立入口60，片段576。达到此前“需要新增模型或大改才可接入则停止”的边界。

## 当前实测

| 范围 | 最新CLI | OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5 |
|---|---|---|
| 两份原始入口 | 均拒绝PSA.DSS.EXECUTION.EVENT_ORDER，各1条诊断 | Master的Distribution\\master.dss及Run的Master.DSS路径无法在当前Linux环境原样找到 |
| 仅规范化路径的完整诊断副本 | 均拒绝PSA.DSS.SET.UNSUPPORTED，目标activeactor | 均在Set ActiveActor=1报7002：Actor不存在；此前3530节点已达100次迭代，未收敛 |
| 规范路径并仅截取首次Snapshot | 单次Newton检查通过，说明历史Model 3首阻断已过时 | Compile执行完成，但3530节点、100次迭代、Converged=false，不具备数值对标参考资格 |

原始输入及隔离原样副本的81份文件摘要一致。规范路径副本只替换16处Redirect／Compile／Buscoords引用，
首次Snapshot副本另截到首个ActiveActor之前，均明确标为诊断，不作为原样官方入口通过或新增bundle。
完整探针共10次CLI／原生进程执行，未修改原生算法、容差、最大迭代设置或电气参数。
原生进程捕获异常后可退出0，因此同时记录execution_succeeded与converged，不将进程退出0当作研究通过。

## 为什么停止

Master注释要求先求解联网网络，再人工选择某个A-Diakoptics研究段，不应整份一次执行；
Run_IEEE30则先Compile整个Master，仍会进入相同Actor研究段。
PSA当前没有activeactor的无损ExecutionStudy映射；完整研究还涉及分区连边、独立Actor生命周期及调度，
不能以忽略Actor设置、串行替代或只保留首个Solve来声称原始完整研究通过。
固定原生环境也未形成完整研究可运行参考，首次Snapshot在官方设置下尚未收敛。

继续接入需要明确研究分段合同、可用的Actor／A-Diakoptics原生参考环境、收敛参考，
再设计分区编排与数值／控制／计量对标。这属于新的专项范围，本轮按原停止条件保存证据后结束，
没有修改生产解析器或求解器，没有新增正式参考case、bundle或数值对比通过记录，也未提交、推送或部署。

## 重现

运行[复核脚本](../../../psa/docs/plans/2026-12-10-transmission-probe.py)，显式指定固定上游、现有release CLI及安装OpenDSSDirect.py的Python。

```bash
python3 psa/docs/plans/2026-12-10-transmission-probe.py \
  --upstream-root /tmp/psa-bundle-candidates-20261209/Distrib \
  --cli target/psa-full-regression-cache-20261204/release/tensoreval \
  --native-python /tmp/psa-bundle-parity-20261209/venv/bin/python \
  --output-dir /tmp/transmission-recheck-new
```

输出目录必须尚不存在。完整机器记录见[同名JSON](transmission_recheck_evidence.json)，
冻结binary／脚本／81份输入／日志摘要、原生结果、16处路径变更与停止依据。
本轮复用已构建CLI，没有重建tensoreval或运行全局格式化。目录清单只更正这两个入口的过时首诊断，不改变发布数量。

复核脚本实际完成10次探针；目录98项测试通过，212个bundle完整性零诊断。核对本轮只更正两行诊断、其余清单字节保留，81份官方输入未变。
