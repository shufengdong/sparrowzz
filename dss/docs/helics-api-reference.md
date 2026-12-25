# CLI 接口参考

[//]: # (capabilities)
## capabilities

状态：可用。

输出引擎、案例 schema、角色与能力。

```bash
tensoreval-helics capabilities --json
```

[//]: # (cosim-validate)
## cosim validate

状态：可用。

校验案例文件闭包、能力、角色与 QSTS 时间合同，不启动联邦。

```bash
tensoreval-helics cosim validate --case CASE_DIR [--input NAME=FILE ...]
```

`--input` 可重复；QSTS 同时校验覆盖文件及跨表关系，未覆盖的输入沿用冻结案例，不必逐一传入标为必需的表。RMS 复用 tensoreval 的网络与 timeline/event/spec/para 输入；单 solver 接受无前缀表名，多 solver 使用网络前缀。模型和动态侧表通过同一 PSA profile 准入与初始化；结构只读与互斥约束见各输入合同。

[//]: # (cosim-project)
## cosim project

状态：可用。

把案例投影为每网络可编辑的命名 DataFrame。

```bash
tensoreval-helics cosim project --case CASE_DIR \
  --result-dir DATA_DIR --report-dir REPORT_DIR --output-format parquet
```

`--output-format` 默认 `parquet`，当前只支持该格式；数据目录写平铺 Parquet，报告目录写 `project-manifest.json` 和 `inputs.json`。两目录必须为空或不存在，位于案例根之外，且互不相同、互不包含。

[//]: # (cosim-run)
## cosim run

状态：可用。

启动内置角色运行案例并发布结果。

```bash
tensoreval-helics cosim run --case CASE_DIR [--input NAME=FILE ...] \
  --result-dir DATA_DIR --report-dir REPORT_DIR --output-format parquet \
  [--startup-timeout-s 60] [--run-timeout-s 600]
```

这是应用 Parquet 模式：`--report-dir` 与 `--output-format` 必须同时提供，`--input` 仅在该模式可用。结果目录只写选中的 Parquet，报告目录保存私有案例、角色日志和 `result-manifest.json`；目录约束同 `cosim project`。

两个超时参数默认分别为 60 秒和 600 秒；运行期限从 start-gate 放行后计时，并覆盖结果导出。不传 `--report-dir` 和 `--output-format` 时进入案例原始运行模式，`--result-dir` 保存原始报告，不能直接当作应用结果目录。

[//]: # (cosim-replay)
## cosim replay

状态：可用。

按冻结输入与记录时间线重放并核对结果。

```bash
tensoreval-helics cosim replay --run-dir RUN_DIR
```

应用模式的 `RUN_DIR` 应为原运行的 `--report-dir`；原始运行模式则为原 `--result-dir`。该目录必须保留 `run-report.json` 及其引用的冻结案例；重放要求案例 manifest 与原运行一致，不比较可执行文件或二进制版本的 SHA-256；结果写入 `replay/` 和 `replay-report.json`。

[//]: # (cosim-contract)
## cosim contract

状态：可用。

输出与当前程序相同注册表生成的机器输入/结果合同。

```bash
tensoreval-helics cosim contract --json
```

[//]: # (exit-codes-and-errors)
## 退出码与错误

成功退出码为 0；参数、合同、文件、运行或重放失败均非零。程序应使用稳定 `code`，不要依赖 `Display` 文本；常用稳定错误码见 `catalog/helics-errors.json`，协议边界等子码还以对应错误对象的 `code` 为准。
