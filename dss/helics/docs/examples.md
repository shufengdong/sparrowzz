# Examples

[//]: # (qsts-published-cases)
## QSTS Published Cases

```bash
psa-helics-federate capabilities --json
psa-helics-federate cosim validate --case ieee34_one_microgrid
psa-helics-federate cosim run --case ieee34_one_microgrid \
  --result-dir /data/runs/one --report-dir /data/runs/one-report --output-format parquet
psa-helics-federate cosim replay --run-dir /data/runs/one-report
```

案例目录只读；`--result-dir` 不得位于案例根内。
