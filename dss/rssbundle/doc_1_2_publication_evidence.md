# DOC 1_2原始两阶段发布证据

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，原样接入 `Examples/DOCTechNote/1_2.dss`。
六份官方输入保持原始字节；故障为S203单相接地，保留68个Relay和77个EnergyMeter。
复用1_1已经实现的模型、保护队列和未采样Snapshot计量合同，本轮没有生产代码改动。
[机器证据](doc_1_2_publication_evidence.json)冻结源、参考、引擎、binary、manifest和实际产物SHA。

## 独立原生门禁

OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5使用独立NewContext，分别执行原始Master前缀和完整1_2，
不覆盖原生算法或容差。9张CSV与元数据共10文件，在独立目录重生成后逐字节一致。
消费者 `psa/tests/doc_reference.rs::official_doc_1_2_matches_original_native_snapshot_and_meter_definitions`
对Normal和Newton均显式使用精确线路模型，归一化门限固定1e-3，核对：

- 两阶段各1170节点、源功率和损耗；
- 68个Relay完整被测／被控对象、端子、闭合终态；S203故障保持活动、启用且未清除；
- 77个计量定义、1315个支路成员、624个负荷归属及231边界相V/I/PQ；
- 1245条线路两阶段端点和三相输出身份。

几何与1_1公共源完全相同，沿用既有Deri模型与独立矩阵门禁，没有新增几何模型。
参考清单现为494个case／848张受管理CSV；本例增加1个case／9张CSV。

## 执行与搬移

复用 `dss_execution`／40表 `ds_execution_plan`，冻结
`solver=newton, algorithm=newton, line_model=exact, result=bus_phase`，无新门面或profile。
严格检查约1.159秒，bundle生成及自执行约1.381秒；
原位／改名搬移约1.142／1.075秒，实际Parquet逐字节一致，
SHA为 `6a185bc0bf953c9349e4c11b9bf49d314de43683e3060919b5aa07222ada03c7`。
直接读取已保存Parquet，最终1170节点最大归一化复电压误差 `4.4203184063e-06`，
RMS为 `2.34674357534e-06`；完整Rust消费者另行验证两阶段2340节点。

## 计量和输出范围

原生Snapshot时钟保持0，无自动能量采样。5159个原生寄存器初始化值为0或-1e50哨兵，
PSA对应采样输出为空；不声明67寄存器映射、积分、容量、EEN/UE或原生DFS顺序一致。
`zone_policy=native_snapshot`仍只开放闭合计量边界的未采样单步Snapshot；
Take／Save／自动采样／负荷调整继续拒绝。DebugTrace保留非电气诊断，不复制原生详细EventLog文本。

## 自动接入停止边界

当前210个发布入口、62个未支持独立入口、576个片段。按顺序检查下一项2_1：
原始 `Open Line.10_sw` 省略端子，被依赖导入器以 `READ.DSS.LINE_UNRESOLVED` 拒绝。
独立原生实际使用端子2；仅在诊断副本补 `term=2` 后，PSA又在epoch 1的保护后计量阶段失败。
原生有9个保护开断且9个计量边界断开，现有区域策略明确拒绝这一组合。
CLI通用计量错误尚不能给出PSA逐目标开断顺序；这里的9个目标仅指独立原生观测。
继续需要扩展活动端子上下文及保护后开断计量区域合同，按用户指定边界停止；2_1／2_2不提升。
详细原生状态与失败摘要见本页[机器证据](doc_1_2_publication_evidence.json)的stop字段。
消费端需匹配binary并重启生成新snapshot；本轮未部署或执行zjudss服务验收。

## 最终验证

DOC消费者15项、参考清单43项、Python目录98项全部通过；全目录运行时投影审计210启用、0禁用，
目录完整性诊断为零。生产文件与CLI SHA同1_1发布版本逐项相等；本轮重建DOC测试，
参考清单与投影审计复用现有测试程序读取当前资产。命令与日志SHA见机器证据verification字段。

独立整体审查确认1_2接入与2_1停止依据；发现的诊断元数据和函数定位均已更正。
2_1清单现按原始日志完整记录3种／85条诊断；修复后相关检查全部复验通过，无遗留审查项。
