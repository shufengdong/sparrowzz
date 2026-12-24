# PSA HELICS 发布案例

本目录是 `tensoreval-helics` 发行包使用的 IEEE34 + ISource 微电网 QSTS 发布资源。
每个案例自包含 Parquet 资产、角色配置、来源说明、一体化对照 baseline 和文件闭包
`manifest.json`；运行不需要 Rust/Cargo、eig-rs 源码、sparrowzz 源码或 rssbundle。

## 目录

```text
dss/helics/
├─ catalog.json          # 案例能力/平台与发布状态
├─ ieee34_one_microgrid/
└─ ieee34_three_microgrids/
```

API、schema、错误码与文档索引统一位于 `dss/docs/helics.md` 等文件（`helics-` 前缀）。

| 案例 | 研究 | 说明 |
|---|---|---|
| `ieee34_one_microgrid` | QSTS | IEEE34 + 1 个 ISource 微电网，61 tick，60 s/tick |
| `ieee34_three_microgrids` | QSTS | IEEE34 + 3 个 ISource 微电网，61 tick，60 s/tick |

## 使用

使用与资源匹配的 `tensoreval-helics` 发行包（HELICS 3.7.1，
capabilities 含 `qsts`/`native_helics`/`parquet`）：

```bash
bin/tensoreval-helics capabilities --json
bin/tensoreval-helics cosim validate --case ieee34_one_microgrid
bin/tensoreval-helics cosim run --case ieee34_one_microgrid --result-dir /data/runs/one
bin/tensoreval-helics cosim replay --run-dir /data/runs/one
```

案例目录只读；结果只写入 `--result-dir`，且不得位于案例根内。运行输出
`run-report.json`、QSTS `manifest.json`、`roles/`、`recorder/messages.ndjson`、
`comparison.json`、`replay.json`、`performance.json` 与 `report/*.parquet`。

API、输入/结果 schema 与稳定错误码见 [../docs/helics.md](../docs/helics.md)；机器目录入口为
`../docs/catalog/helics-manifest.json`。

## 验收状态

两个案例均已通过发布门禁：只读/重定位检查、`cosim run` 与 `cosim replay`
一致、`comparison.json` 对照 monolithic Exact Newton 通过，并在 `env -i` 干净环境
（发行包 + 本目录资源）下完成 validate/run/replay。`catalog.json` 的状态为
`published`。

## 版本、平台与运行约定

本发布资源对应 engine contract `psa-helics-parquet-v1`、案例 schema
`psa-helics.case/1`，在 Linux x86_64 上使用 HELICS 3.7.1 与
`native-helics,qsts-mumps` 能力运行；QSTS 使用静态 MUMPS/Ipopt/OpenBLAS，
发行包随包提供 GCC 运行时共享库。

示例不锁定 `tensoreval-helics` 的版本，也不强制校验案例文件、资产、可执行文件或
发行包的 SHA-256：任何具备上述合同与能力的版本都可以直接运行和重放同一案例资源，
修改文档等资源后无需同步刷新哈希。`cosim replay` 按实际电气结果、角色报告、
recorder 接受样本与 QSTS 接受时间线判断是否一致，不要求与原运行使用相同二进制版本。

完整发布门禁结果：2/2 案例 validate/run/replay 通过，`publishable=true`；
重定位/只读检查与 `env -i` 干净环境验收通过。

已知限制：

- 仅声明 Linux x86_64；不提供实时（real-time）SLA，QSTS 角色采用协作式强制迭代，
  运行时间取决于机器负载。
- 运行目录会写入 `report/*.parquet`（Snappy）；案例目录必须保持只读。
- 发行包不包含 Rust 工具链、eig-rs 源码或 rssbundle，也不在运行期访问网络。

回退方式：更换任意满足上述合同与能力的 `tensoreval-helics` 版本即可运行同一
案例资源；启动前仍校验 `engine_contract`、`required_capabilities` 与平台兼容性，
不兼容直接失败，不会产生部分成功结果。本次只提交本地资源，未推送远端或
上传发行资产。

## 与统一示例目录的关系

本目录归为[真实协同集成实验](../docs/example_entrypoints.md)，保持 `tensoreval-helics` 原运行器。`cosim run` 在本机创建 HELICS broker，并启动独立的求解、协调和记录角色；无需手工启动外部 broker，不等于单进程单体仿真。源码路径为 `psa-helics/src/case/runner.rs` 和 `psa-helics/src/qsts/runner.rs`。

`tensoreval` 的一体化 Exact Newton 快照/QSTS 可以提供电气 baseline，无法据此验收联邦时间协调、强制迭代、消息重放、角色失联或回收合同。将本例改成单体求解会改变实验目标，不作为“全部由 tensoreval 独立仿真”的等价迁移。本轮仅核查案例资产与 catalog 状态，未重新启动联邦；上述发布运行验收保持前次证据身份。
