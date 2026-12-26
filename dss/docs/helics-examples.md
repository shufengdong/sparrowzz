# 案例运行示例

[//]: # (qsts-published-cases)
## 已发布 QSTS 案例

`SPARROWZZ_DIR` 指向 sparrowzz 根目录，每次执行使用独立的空输出目录。

```bash
CASE_DIR="${SPARROWZZ_DIR}/dss/helics/ieee34_one_microgrid"
tensoreval-helics capabilities --json
tensoreval-helics cosim contract --json
tensoreval-helics cosim project --case "$CASE_DIR" \
  --result-dir /data/projects/one --report-dir /data/projects/one-report --output-format parquet
tensoreval-helics cosim validate --case "$CASE_DIR"
tensoreval-helics cosim run --case "$CASE_DIR" \
  --result-dir /data/runs/one --report-dir /data/runs/one-report --output-format parquet
tensoreval-helics cosim replay --run-dir /data/runs/one-report
```

案例目录只读；结果、投影和报告目录均置于案例根之外。三微网案例目录为 `ieee34_three_microgrids`。

编辑时先由服务端建立私有输入树，保留网络命名空间；`one_mg` 的曲线只含 `mg1` 的完整 tick 网格。

若通过 CLI 覆盖曲线，先复制投影文件并保持列顺序和类型，校验与运行必须传入同一个文件；新运行使用新的空目录。

```bash
tensoreval-helics cosim validate --case "$CASE_DIR" \
  --input scenario.distribution_load_multiplier=/data/inputs/distribution.parquet
tensoreval-helics cosim run --case "$CASE_DIR" \
  --input scenario.distribution_load_multiplier=/data/inputs/distribution.parquet \
  --result-dir /data/runs/edited --report-dir /data/runs/edited-report --output-format parquet
```
[//]: # (native-cases)
## 全部原生案例

`dss/helics/examples.json` 登记九个变体。基础馈线、双馈线、EV 的 unmanaged/managed/voltage_dip 和上述两个 QSTS 案例使用 `cosim run`。

```bash
tensoreval-helics cosim run --case /data/helics/ev_grid_control/managed --result-dir /data/runs/ev
tensoreval-helics qsts td-run --case /data/helics/td_tsa_dsa --output /data/runs/td --deadline-s 600
tensoreval-helics qsts hierarchical-run --case /data/helics/transmission_distribution_microgrid --output /data/runs/tdm --deadline-s 600
```

工具自动启动 broker 与所有原生角色。主配／主配微需要 `native-helics,qsts-mumps,td-tsa`；案例内含模型和算法包，运行无需 Python、Cargo、RSS bundle 或源码。资源可移动和只读挂载，输出必须在案例外。运行时需要 Python/PYPOWER 的 `td_pypower` 按约定保留在 eig-rs 的 examples 中。
