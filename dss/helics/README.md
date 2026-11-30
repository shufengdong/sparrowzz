# PSA HELICS 发布案例

本目录是 `psa-helics-federate` 发行包使用的 IEEE34 + ISource 微电网 QSTS 发布资源。
每个案例自包含 Parquet 资产、角色配置、来源说明、一体化对照 baseline 和文件闭包
`manifest.json`；运行不需要 Rust/Cargo、eig-rs 源码、sparrowzz 源码或 rssbundle。

## 目录

```text
dss/helics/
├─ catalog.json          # 案例 manifest 哈希、能力/平台与发布状态
├─ docs/                 # API、schema、错误码与文档索引/哈希
├─ ieee34_one_microgrid/
└─ ieee34_three_microgrids/
```

| 案例 | 研究 | 说明 |
|---|---|---|
| `ieee34_one_microgrid` | QSTS | IEEE34 + 1 个 ISource 微电网，61 tick，60 s/tick |
| `ieee34_three_microgrids` | QSTS | IEEE34 + 3 个 ISource 微电网，61 tick，60 s/tick |

## 使用

使用与资源匹配的 `psa-helics-federate` 发行包（HELICS 3.7.1，
capabilities 含 `qsts`/`native_helics`/`parquet`）：

```bash
bin/psa-helics-federate capabilities --json
bin/psa-helics-federate cosim validate --case ieee34_one_microgrid
bin/psa-helics-federate cosim run --case ieee34_one_microgrid --result-dir /data/runs/one
bin/psa-helics-federate cosim replay --run-dir /data/runs/one
```

案例目录只读；结果只写入 `--result-dir`，且不得位于案例根内。运行输出
`run-report.json`、QSTS `manifest.json`、`roles/`、`recorder/messages.ndjson`、
`comparison.json`、`replay.json`、`performance.json` 与 `report/*.parquet`。

API、输入/结果 schema 与稳定错误码见 [docs/index.md](docs/index.md)。

## 验收状态

两个案例均已通过发布门禁：只读/重定位/篡改检查、`cosim run` 与 `cosim replay`
一致、`comparison.json` 对照 monolithic Exact Newton 通过，并在 `env -i` 干净环境
（发行包 + 本目录资源）下完成 validate/run/replay。`catalog.json` 的状态为
`published`。
