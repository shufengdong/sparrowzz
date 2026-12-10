# 案例运行示例

[//]: # (qsts-published-cases)
## 已发布 QSTS 案例

`SPARROWZZ_DIR` 指向 sparrowzz 根目录，每次执行使用独立的空输出目录。

```bash
CASE_DIR="${SPARROWZZ_DIR}/dss/helics/ieee34_one_microgrid"
psa-helics-federate capabilities --json
psa-helics-federate cosim contract --json
psa-helics-federate cosim project --case "$CASE_DIR" \
  --result-dir /data/projects/one --report-dir /data/projects/one-report --output-format parquet
psa-helics-federate cosim validate --case "$CASE_DIR"
psa-helics-federate cosim run --case "$CASE_DIR" \
  --result-dir /data/runs/one --report-dir /data/runs/one-report --output-format parquet
psa-helics-federate cosim replay --run-dir /data/runs/one-report
```

案例目录只读；结果、投影和报告目录均置于案例根之外。三微网案例目录为 `ieee34_three_microgrids`。

编辑时先由服务端建立私有输入树，保留网络命名空间；`one_mg` 的曲线只含 `mg1` 的完整 tick 网格。

若通过 CLI 覆盖曲线，先复制投影文件并保持列顺序和类型，校验与运行必须传入同一个文件；新运行使用新的空目录。

```bash
psa-helics-federate cosim validate --case "$CASE_DIR" \
  --input scenario.distribution_load_multiplier=/data/inputs/distribution.parquet
psa-helics-federate cosim run --case "$CASE_DIR" \
  --input scenario.distribution_load_multiplier=/data/inputs/distribution.parquet \
  --result-dir /data/runs/edited --report-dir /data/runs/edited-report --output-format parquet
```
