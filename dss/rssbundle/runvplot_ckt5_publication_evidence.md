# RunVplot补充主文件别名的接入证据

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

完整输入、binary、manifest、日志和产物摘要见[JSON](runvplot_ckt5_publication_evidence.json)。
可用[发布检查脚本](../../../psa/ci/check_runvplot_publication.py)重现；脚本只生成和验证，不自动登记目录：

```bash
python3 psa/ci/check_runvplot_publication.py \
  --cli target/psa-full-regression-cache-20261204/release/tensoreval \
  --source-root /tmp/psa-remaining60-scan-20261210/Distrib \
  --work-dir /tmp/runvplot-reproduction-new \
  --native-python /tmp/psa-bundle-parity-20261209/venv/bin/python
```

工作目录必须尚不存在。Rust消费者为`runvplot_reference::official_runvplot_with_documented_master_alias_matches_native`，
正式参考登记在PSA清单中。本轮没有部署或重启zjudss，也未扩大既有服务端验收记录。
