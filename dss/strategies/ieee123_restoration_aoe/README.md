# IEEE123 三微网故障恢复

本例以真实 AOE `MILP` 决定逐母线整组负荷的恢复开关、柴油/PV/储能的有功与无功，再将设点送入完整 IEEE123 非平衡 OpenDSS 交流潮流。对照使用相同的冻结故障、负荷、设备和优先权，仅改变独立供电与互联协同的开关边界。

论文：[Wang 等，Coordinating Multiple Sources for Service Restoration to Enhance Resilience of Distribution Systems](https://arxiv.org/pdf/1810.06907)，DOI `10.1109/TSG.2019.2891515`。保留表 IV 的九台资源、三微网、五条故障和 `100/10/0.1` 权重；采用披露的逐母线 MILP 近似代替 MISDP，不声称复现论文的精确负荷列表、880.3/441.4 或 99.43% 增幅。输入补充及近似见 [来源与差异](SOURCES.md)。

运行需 Python、`numpy`、`OpenDSSDirect.py`，及共享 [桥接工具](../paper_reproductions/common.py)。普通环境可执行 `python3 -m pip install numpy OpenDSSDirect.py`；本工作区脚本也能读取已有的 `/tmp/ieee123-oracle-deps`。从仓库根目录运行：

```bash
python3 sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts/run.py \
  --aoe-bin target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge \
  --output sparrowzz/dss/strategies/ieee123_restoration_aoe/results
python3 sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts/verify.py \
  --output sparrowzz/dss/strategies/ieee123_restoration_aoe/results
```

运行拒绝覆盖非空结果目录；重复运行改用新的 `results_*` 目录。场景与源 DSS 在 [inputs/frozen.json](inputs/frozen.json) 中按哈希冻结，运行前输入变化会报错。`scripts/build.py` 从本例源模型生成维护于 `aoes/` 的 CSV；优化只在真实 AOE 中执行，Python 负责建模、物理计算与验收。

已完成运行：

| 指标 | 独立供电 | 互联协同 |
|---|---:|---:|
| 加权恢复价值 | 631.0 | 860.7 |
| 恢复一级/二级负荷组 | 6 / 3 | 8 / 6 |
| 恢复额定有功 | 690 kW | 770 kW |
| 交流有功损耗 | 1.0366 kW | 2.8118 kW |
| 最低/最高节点电压 | 0.99217 / 1.00120 pu | 0.97875 / 1.00246 pu |
| 最大线路电流 | 43.724 A | 77.427 A |

协同恢复价值增加 **36.40%**。两种策略均通过真实 AOE 最优状态、全部 MILP 约束、整数性和边界、设点一致性、故障隔离、交流收敛、负荷实际受电、功率平衡、电源实际 P/Q/S 容量、储能能量、电压和电流检查。电压参考代表相应柴油机，验收其实际平衡功率；上级电网电源停用且实际供电为零。

本地真实结果位于 `results/run.json`，含请求、AOE 完整返回、求解耗时和物理量；`results/aoes/` 冻结本次模型；`results/recomputed_physics.json` 是独立再次计算的交流结果；`results/verification.json` 列出每项验收。结果目录按约定忽略，不纳入版本控制。

## AOE 发布与物理执行边界

两个固定对照模式分别生成完整 CSV。逐母线恢复与资源 P/Q 仍由原 MILP 求解；冻结故障、独立边界和参考柴油机的既定选择在建模阶段编译为最终 `SET_POINTS` 的常量命令，不增加拓扑优化，也不改变原目标、约束或设备优先级。CSV 同时发布所有线路与变压器的启停、资源启停、参考源身份及电压幅值、上级电网隔离命令。模型旁车中的 `topology_commands` 保存这些常量，点表列出完整发布合同。

物理适配器只接受实际 `commands`，没有运行模式参数，不按模式重选开关或参考源，也不从 `values` 补设点。它逐一应用命令并读回设备端口，缺失命令、非有限值、非二进制开关、接通故障线路或参考源不唯一均拒绝执行。`applied_commands` 保存实际端口读回值。`values` 只用于独立核对 MILP 数学与发布一致性；线性电压、支路潮流等发布值是诊断量。参考电源继续采用原交流平衡节点模型，其计划 P/Q 不强制写成固定注入，实际 P/Q 由潮流求得并独立验收容量。

外部循环只枚举独立供电与互联协同两个完整实验，保持相同冻结场景。输入、来源锁及历史结果不修改；新运行记录额外保存脚本和来源锁身份。回归可使用新目录，避免覆盖历史证据：

```bash
python3 -m unittest discover \
  -s sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts -p 'test*.py' -v
python3 sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts/run.py \
  --output /tmp/ieee123-restoration-aoe-autonomy
```

测试通过真实 AOE 和交流潮流覆盖拓扑漏发、故障线路、参考源、变压器及负荷/资源命令篡改，并验证物理结果确实跟随发布的资源设点。
