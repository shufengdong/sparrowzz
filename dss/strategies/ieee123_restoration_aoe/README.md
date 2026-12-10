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
