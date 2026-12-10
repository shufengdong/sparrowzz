# Civanlar 显式调用方 Snapshot 发布证据

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的
`Examples/civinlar model/civanlar.dss` 原样发布，源SHA256为
`f0b4ea550a200f4a902b4929aad6680fb05fa9b52d78ac67d2617400c2ce88b3`。
坐标资产也保持原始字节。二进制、源、manifest、输入及搬移输出摘要见
[`civanlar_snapshot_publication_evidence.json`](civanlar_snapshot_publication_evidence.json)。

## 调用方研究与原生时序

原始文件没有Solve。CLI使用显式 `--study snapshot --solver newton-raphson`，在同一原始
Source解释会话返回后追加独立来源的裸Solve事件，既不写回DSS，也不增加 `Mode` 参数。
严格的普通 `import_dss_execution_plan` 仍要求源内已有Solve，不自动补研究。

普通线路SwtControl保留线路阻抗、并联导纳、端子状态及控制队列，不改成理想开关，不替换成
初始Open/Close。该新导入子集只接纳Snapshot；未知目标、非法端子、非法动作／属性、
构造写入之间交错模式切换及新的QSTS组合继续拒绝。

原生对照为固定OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5，在隔离副本、独立NewContext中：

| 调用方命令 | 联络线终态 | 原生控制迭代 |
|---|---|---:|
| 裸 `Solve` | `5_11`、`10_14`、`7_16` 第一端子断开 | 2 |
| `Solve mode=snapshot` | 全部闭合 | 1 |

真实Normal采用 `SwtControls.NormalState()` 状态API：三条联络线的Normal仍是首次Action对应的
Closed，裸Solve的State为Open。`? SwtControl.normal` 文本缓存会显示Open，不能据此修改Normal规则。
两个调用方式的状态和电气量均有正式原生参考；发布入口选择裸Solve对应的显式调用方研究。
原生Snapshot时钟不推进，PSA内部步骤标记不解释为原生推进一小时。

## 数值及控制门禁

原生资产与生成器位于 `psa/tests/bmopf/opendss_inputs/civanlar`，两份独立生成结果逐字节一致。
持久消费者 `psa/tests/civanlar_reference.rs` 验证两个模式，并额外用正式调用方导入重验裸Solve参考。
每种模式比较全部51个唯一节点、19条线路114个物理相端口、源功率、总损耗及16控制器终态。
Normal、State、目标／端子、Action、Lock、默认120秒Delay精确比较，最终无待执行动作。

| 调用方式 | 最大复电压误差 | 源复功率误差 | 复损耗误差 | 最大线路电流误差 | 最大线路复功率误差 |
|---|---:|---:|---:|---:|---:|
| 裸Solve／正式调用方Snapshot | `6.7442e-7` | `6.9373e-6` | `2.0342e-5` | `1.5702e-5` | `1.7162e-4` |
| 显式模式反例 | `6.0941e-7` | `1.3435e-5` | `2.9222e-5` | `3.0102e-5` | `2.9870e-5` |

归一化分母为 `max(abs(reference),1)`，门限预先固定为 `1e-3`，未按失败结果放宽。
电流／功率采用流入线路为正，PSA第二端结果反号后比较。四张原生表共102行电压、228行端口、
32行控制和2行汇总，登记到manifest；当前参考清单为479 cases／816 outputs。

## 投影和搬移

新 `project_dss_snapshot_execution_plan`／`dss_snapshot_execution` 只增加明确的调用方模型导入，
复用原有40表 `ds_execution_plan` 门面。profile的输入、输出、冻结参数、失败关闭合同与
`dss_execution` 相同；目录校验只允许这对执行profile具有同一来源研究族。
manifest中的 `source_function` 归属既有DSS执行研究族；原始复放脚本实际显式投影模型后调用
同一DataFrame门面。没有新增潮流算法或研究门面。

冻结参数为 `solver=newton, algorithm=newton, line_model=exact, result=bus_phase`。
严格检查、原子发布自执行、原位及独立目录改名执行均成功；两次51行 `voltage.parquet` 的SHA256均为
`10f170fbbf4fc91fcbc097d606564709217bfb5ea1f60b22151aa1a8ee0f54cf`。
额外CLI电压输出直接与51个原生节点比较，误差 `6.744196716107205e-7`。

CLI完整回归另发现既有显式辐射状路由留下外部Newton算法的问题，受管脚本现同时覆盖所选算法；
原执行门面对冲突参数的拒绝规则保持。112项CLI回归与新投影器集成测试通过。

PSA定向回归668项、目录测试98项均通过；全目录真实投影审计207启用、0禁用，
机器目录为33个DSA函数、20个研究门面、0个完整性诊断。独立只读审查无Critical／Important问题。
逐项数量及本轮日志摘要见对应JSON。

本入口仅从模型片段提升一次，不把显式模式反例或临时DataFrame诊断另算案例。
848行目录当前为207个发布入口、65个未支持独立入口及576个模型／依赖片段，独立入口分母272。
服务端重启、新snapshot真实ProcessEngine投影与LLM旅程仍须由消费端独立验收。
