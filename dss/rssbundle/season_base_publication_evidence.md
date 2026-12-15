# SeasonTarget基础Snapshot接入与年度停止

新增`Examples/StoCtrl_SeasonTarget/IEEE13NodecktMOD.dss`，当前214个发布入口、58个未发布入口、576个片段。
七份官方输入保持原字节，保留SeasonRating／SeasonSignal及XYCurve，没有删除设置或补写电气参数。

最终准入仅限无StorageController、无EnergyMeter的单步Snapshot；活动曲线须存在且合法，设置跨Clear保留。
原生季节过载CSV不生成，不将其筛选规则映射成计量积分评级；其他组合明确拒绝。
没有新增电气模型、DataFrame门面字段或年度默认步数。

Normal／Newton均显式exact、固定1e-3，全部41个原生节点、电源三相V/I/PQ、源／损耗及3个调压器终态通过。
正式原生参考4张CSV及元数据独立重新生成后逐字节一致。标准bundle冻结Newton／exact，
原位与独立改名搬移运行的Parquet逐字节一致；仅读回实际保存产物再次核对41节点，
最大归一化复电压误差`7.899636841883397e-5`，最大绝对差约0.193 V。
完整文件、binary、manifest、参数、日志和产物摘要见[JSON](season_base_publication_evidence.json)。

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
停止依据摘要见[PSA 导入与发布契约](../../../psa/docs/PSA_IMPORT_AND_RELEASE.md) §8.3，可重现队列诊断见[探针脚本](../../../psa/docs/plans/2026-12-10-season-target-queue-probe.py)。
