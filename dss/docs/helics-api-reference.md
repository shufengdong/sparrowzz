# CLI API

[//]: # (capabilities)
## capabilities

状态：可用。

输出引擎、案例 schema、角色与能力。

```bash
psa-helics-federate capabilities --json
```

[//]: # (cosim-validate)
## cosim validate

状态：可用。

校验案例文件闭包、能力、角色与 QSTS 时间合同，不启动联邦。

```bash
psa-helics-federate cosim validate --case CASE_DIR [--input NAME=FILE ...]
```

[//]: # (cosim-project)
## cosim project

状态：计划中（当前不可用）。

把案例投影为每网络可编辑的命名 DataFrame。

```bash
psa-helics-federate cosim project --case CASE_DIR \
  --result-dir DATA_DIR --report-dir REPORT_DIR --output-format parquet
```

[//]: # (cosim-run)
## cosim run

状态：计划中（当前不可用）。

需要 native-helics；当前构建不提供真实运行。

```bash
psa-helics-federate cosim run --case CASE_DIR [--input NAME=FILE ...] \
  --result-dir RUN_DIR [--report-dir REPORT_DIR] [--output-format parquet]
```

[//]: # (cosim-replay)
## cosim replay

状态：计划中（当前不可用）。

需要 native-helics；当前构建不提供真实重放。

```bash
psa-helics-federate cosim replay --run-dir RUN_DIR
```

[//]: # (cosim-contract)
## cosim contract

状态：可用。

输出与当前程序相同注册表生成的机器输入/结果合同。

[//]: # (exit-codes-and-errors)
## Exit Codes and Errors

成功退出码为 0；参数、合同、文件、运行或重放失败均非零。程序应使用稳定 `code`，不要依赖 `Display` 文本；完整列表见 `catalog/helics-errors.json`。
