# PSA HELICS 发布案例文档

本目录是 `sparrowzz/dss/helics` 发布资源的 API、输入/结果 schema 与错误说明入口。
资源由匹配的 `psa-helics-federate` 发行包使用；运行不需要 Rust、Cargo、Clang、
eig-rs 源码或 rssbundle。

## 目录

- [api.md](api.md)：`capabilities`、`cosim validate/run/replay` 合同与退出码。
- [schema.md](schema.md)：案例 manifest、`case.toml [qsts]`、catalog 与结果表。
- [errors.md](errors.md)：稳定错误码、失败报告与诊断位置。
- [catalog.json](catalog.json)：本文档文件哈希与章节索引。

## 案例

当前发布案例：

| 案例 ID | 研究 | 说明 |
|---|---|---|
| `ieee34_one_microgrid` | QSTS | IEEE34 + 1 个 ISource 微电网，61 tick，60 s/tick |
| `ieee34_three_microgrids` | QSTS | IEEE34 + 3 个 ISource 微电网，61 tick，60 s/tick |

每个案例目录自包含资产、配置、来源说明、baseline 与 `manifest.json`。
根目录 `catalog.json` 记录 manifest 哈希、所需能力、平台与发布状态；本目录
`catalog.json` 记录下列文档的 SHA-256 与章节索引。

## 快速开始

```bash
# 能力必须包含案例所需 capability
bin/psa-helics-federate capabilities --json

bin/psa-helics-federate cosim validate --case ieee34_one_microgrid
bin/psa-helics-federate cosim run --case ieee34_one_microgrid \
  --result-dir /data/runs/ieee34_one_microgrid
bin/psa-helics-federate cosim replay --run-dir /data/runs/ieee34_one_microgrid
```

案例目录只读；结果只写入 `--result-dir`，且不得位于案例根内。运行目录包含
`run-report.json`、QSTS `manifest.json`、`roles/`、`recorder/messages.ndjson`、
`comparison.json`、`replay.json`、`performance.json` 与 `report/` 下的 Snappy
Parquet 结果。

## 版本与身份

- HELICS 固定 3.7.1；发行包与案例 manifest 都必须匹配平台/能力。
- `capabilities --json`、案例 `manifest.json`、catalog 和运行报告共同记录
  二进制/模型/来源身份；版本不一致必须在启动求解前失败。
- 输入/结果单位与符号约定见 [schema.md](schema.md)。
