# IEEE118／IEEE34／ISource 主配微协同

本目录包含三个数值角色的完整模型、控制曲线和算法包，只需 `tensoreval-helics` 及其发行运行库。

```bash
tensoreval-helics qsts hierarchical-run \
  --case /data/transmission_distribution_microgrid \
  --output /data/runs/tdm --deadline-s 600
```

需要 `native-helics,qsts-mumps,td-tsa`。目录可移动或改名、可只读挂载，输出位于案例外且须尚不存在。工具自动创建 broker，分别启动主网、配网和微网三个 HELICS 进程，运行期不访问 Python、Cargo 或源码。

原案例有 61 个 60 秒样本，最后样本 3600 秒，授时终点 3660 秒。主配使用跨步显式边界，配微在同一步内迭代并独立核验最终边界；微网电流注入在第 15、45 拍改变。`case.json` 显式声明模型、母线/PCC、基准电压、变比/相角、初始边界、曲线和容差，运行器不内置这些案例常量。

输出三角色逐步 JSON、五张 Parquet、`curves.csv`、 `run-summary.json`。摘要保留真实角色 PID、实际求解次数和终点。`expected/` 保存迁移前历史对照；新运行的五表行数分别为 7198、9150、2318、366、61，残差与曲线变化仍按原门槛验证。

开发侧导出使用 eig-rs 的 `tests/tdm.rs` 中显式忽略的 `export_hierarchical_case`，要求同时提供 `TDM_TRANSMISSION`（原 PYPOWER case118 的中性矩阵）与 `TDM_EXPORT`（尚不存在的输出目录）。原准备和可选绘图工具保存在 `../tools/transmission_distribution_microgrid/`；普通运行不需要它们。

主配合成接入增加 138/69 kV 变压器，并通过理想变比与相角变换恢复 IEEE34 初始的 1.05 pu、A 相 30°供电参考；它用于三层贯通验证，不声明复现原 IEEE118／123 的数值。DSA 使用 exact 线路模型并冻结普通控制。微网功率包含于配网进口；主网保留母线 118 原背景负荷，再加配网进口，并将 W/var 显式换算为 MW/MVAr，接口损耗不重复计量。
