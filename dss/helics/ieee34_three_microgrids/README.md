# ieee34_three_microgrids

IEEE34 配电网 + `three_mg` 微电网 QSTS 案例，共 61 个 tick，每 tick 60 s。

运行：

```bash
bin/psa-helics-federate cosim validate --case ieee34_three_microgrids
bin/psa-helics-federate cosim run --case ieee34_three_microgrids --result-dir /data/runs/ieee34_three_microgrids
bin/psa-helics-federate cosim replay --run-dir /data/runs/ieee34_three_microgrids
```

结果目录包含 `manifest.json`、`roles/`、`recorder/messages.ndjson`、`comparison.json`、`replay.json` 与 `report/` 下的 Snappy Parquet。
