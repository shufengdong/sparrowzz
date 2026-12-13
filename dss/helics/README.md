# PSA HELICS 发布案例

本目录是 `psa-helics-federate` 发行包使用的 IEEE34 + ISource 微电网 QSTS 发布资源。
每个案例自包含 Parquet 资产、角色配置、来源说明、一体化对照 baseline 和文件闭包
`manifest.json`；运行不需要 Rust/Cargo、eig-rs 源码、sparrowzz 源码或 rssbundle。

## 目录

```text
dss/helics/
├─ catalog.json          # 案例 manifest 哈希、能力/平台与发布状态
├─ ieee34_one_microgrid/
└─ ieee34_three_microgrids/
```

API、schema、错误码与文档索引统一位于 `dss/docs/helics.md` 等文件（`helics-` 前缀）。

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

API、输入/结果 schema 与稳定错误码见 [../docs/helics.md](../docs/helics.md)；机器目录入口为
`../docs/catalog/helics-manifest.json`。

## 验收状态

两个案例均已通过发布门禁：只读/重定位/篡改检查、`cosim run` 与 `cosim replay`
一致、`comparison.json` 对照 monolithic Exact Newton 通过，并在 `env -i` 干净环境
（发行包 + 本目录资源）下完成 validate/run/replay。`catalog.json` 的状态为
`published`。

## 版本、平台与回退

本发布资源对应 `psa-helics` 0.1.0，engine contract `psa-helics-parquet-v1`，
案例 schema `psa-helics.case/1`。发布包在 Linux x86_64 上构建，最低 glibc
`2.43`，内置 HELICS 3.7.1 与 `native-helics,qsts-mumps` 能力；QSTS 使用静态
MUMPS/Ipopt/OpenBLAS，并随包提供 GCC 运行时共享库。

| 身份 | SHA-256 |
|---|---|
| 发行包 `psa-helics-0.1.0-linux-x86_64.tar.gz` | `a689c9ca91764fd3952bf6bdb75513e458cada0de1a178aac431a304e0d9bb21` |
| `bin/psa-helics-federate` | `599e040a874515df2ef0a8276e117d4f4c301c435483ecd5680631ec698c1bd0` |
| `ieee34_one_microgrid/manifest.json` | `d862d9f4457fdccf242328032d71caec4b9a6f93a3c9ae79685590afcd3673cf` |
| `ieee34_three_microgrids/manifest.json` | `d46f319a1caedd46db60543f0faec3e34dd6f67ae6c30b8c481bd4a09377d055` |

完整发布门禁结果：2/2 案例 validate/run/replay 通过，`publishable=true`；
重定位/只读/篡改检查与 `env -i` 干净环境验收通过。

已知限制：

- 仅声明 Linux x86_64；不提供实时（real-time）SLA，QSTS 角色采用协作式强制迭代，
  运行时间取决于机器负载。
- 运行目录会写入 `report/*.parquet`（Snappy）；案例目录必须保持只读。
- 发行包不包含 Rust 工具链、eig-rs 源码或 rssbundle，也不在运行期访问网络。

回退方式：使用上一版本发行包及其匹配的案例资源；案例 manifest 的
`engine_contract`、`required_capabilities` 与 catalog 哈希会在启动求解前校验，
版本不匹配直接失败，不会产生部分成功结果。本次只提交本地资源，未推送远端或
上传发行资产。

## 与统一示例目录的关系

本目录归为[真实协同集成实验](../docs/example_entrypoints.md)，保持 `psa-helics-federate` 原运行器。`cosim run` 在本机创建 HELICS broker，并启动独立的求解、协调和记录角色；无需手工启动外部 broker，不等于单进程单体仿真。源码路径为 `psa-helics/src/case/runner.rs` 和 `psa-helics/src/qsts/runner.rs`。

`tensoreval` 的一体化 Exact Newton 快照/QSTS 可以提供电气 baseline，无法据此验收联邦时间协调、强制迭代、消息重放、角色失联或回收合同。将本例改成单体求解会改变实验目标，不作为“全部由 tensoreval 独立仿真”的等价迁移。本轮仅核查案例资产及 catalog 哈希，未重新启动联邦；上述发布运行验收保持前次证据身份。
