# 北美低压网 Master／SecPar 发布证据

2026-12-09 发布固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的
`IEEETestCases/LVTestCaseNorthAmerican/Master.dss` 和 `SecPar.dss`。两个原始入口与
`buscoords.dat` 均保持原始字节，bundle 冻结 `solver=newton, algorithm=newton, line_model=exact`。
文件、输入、二进制和搬移输出摘要见
[`lv_north_american_publication_evidence.json`](lv_north_american_publication_evidence.json)。

## 独立参考和数值门禁

`psa/tests/bmopf/opendss_inputs/lv_north_american/generate_reference.py` 在临时副本中逐例
创建独立 OpenDSS context，Compile 完整入口，不改算法或容差。固定 OpenDSSDirect.py 0.9.4、
DSS C-API 0.14.5；全部复数量有限，参考端口功率还与原生 `Powers()` 独立核对。
两轮生成的八个参考文件逐字节一致。消费者为 `psa/tests/lv_north_american_reference.rs`，
两个 case 及六张 CSV 均已登记到 `reference_manifest.json`。

每例均要求全部 1170 个原生节点身份相等且唯一，并比较 70 台变压器的全部 420 个物理相端口。
归一化复数量误差为 `abs(actual-reference)/max(abs(reference),1)`，V、I、P/Q、源功率及
总损耗统一使用固定 `1e-3` 门限；绕组 tap 绝对门限为 `1e-12`。

| 入口 | 节点复电压最大误差 | 源复功率误差 | 总复损耗误差 | 端口V最大误差 | 端口I最大误差 | 端口P/Q最大误差 |
|---|---:|---:|---:|---:|---:|---:|
| Master | 7.361523078834508e-5 | 1.7888983067230277e-5 | 3.180126568630408e-4 | 2.1331195447077576e-5 | 7.225306304864577e-4 | 7.159322374016137e-4 |
| SecPar | 1.8720052899564989e-6 | 3.5161488260688646e-6 | 5.430732454435672e-6 | 1.832875221833325e-6 | 4.110626237352152e-5 | 3.989667801653394e-5 |

## 物理端口与生命周期范围

本例 `transformer_winding_flow` 专用表为空；消费者从 `branch_flow` 按变压器名称、双端母线
和各端相标签匹配物理端口，并要求键唯一且与原生全集相等。支路第二端的电流和功率反号后
对应原生流入变压器的方向，电压保持相地坐标。物理端口不等同于 Delta 线圈量；
本证据不宣称专用线圈表已补齐，也不包含接地节点0的中性导体电流。

两例均无 RegControl、电容或储能对象，消费者明确要求相应结果为空，并比较所有声明绕组的
固定 tap。原生 Snapshot 时钟为0，按命令阶段对应 PSA 内部步骤，不把内部步号当成原生推进一小时。
本批只验证两个正常运行 Snapshot，不外推 DOCTechNote 故障保护、网状计量、年度轨迹或性能。

## 有界修复与搬移

初始 Open/Close 后继续声明无关对象不再错误地触发 Solve 屏障；真实屏障及同目标布局重写的
拒绝保留。另对无单位、纯序分量且无复制／几何历史的 LineCode 保留上游已解析线路快照，
避免转换开关时丢失快照关联。矩阵式、显式 LineCode 单位、Like/Kron 和复杂几何组合继续
走既有适配器或稳定拒绝，没有用最终 raw 数值替换历史快照。

正式 bundle 及独立目录改名副本各成功执行，最终电压输出均为 1170×11，分别逐字节一致：

- Master：`5f6c3add54b63c3e6ee34b9d3d3b8869c4312d6ceb4e2765fa7bba71f5dcf380`。
- SecPar：`885a1ff97a74f3ba1c8418c3ebbc1d526a867719a7a20bc369c84ada89998cc5`。

这两个入口在 CIM 提升后的 203/67 基础上更新为 205 个 converted、65 个 unsupported；
578 个非独立入口不变。IEEE9500 和四个 DOC 场景的当前阻断仍明确保留。
