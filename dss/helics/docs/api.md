# 发行程序 API

`psa-helics-federate` 是发布包中的唯一用户入口。所有命令都在启动求解前检查案例、
能力、平台、时间和输入闭包；失败时非零退出，不把部分结果当作成功。

## capabilities

```bash
bin/psa-helics-federate capabilities --json
```

输出 `EngineCapabilities` JSON：

- `engine_kind` / `engine_contract`：固定 `psa_helics` / `psa-helics-parquet-v1`。
- `case_schema`：`psa-helics.case/1`。
- `helics_version`：固定 `3.7.1`。
- `roles`：`psa_rms_solver`、`psa_qsts_solver`、`coordinator`、`recorder` 等。
- `capabilities`：`rms`、`qsts`、`native_helics`、`parquet`。
- `output_formats`：`parquet`。
- `platforms`：当前平台，例如 `linux-x86_64`。

案例 manifest 的 `required_capabilities` 与 `platforms` 必须被该输出覆盖。

## cosim validate

```bash
bin/psa-helics-federate cosim validate --case CASE_DIR [--input NAME=FILE ...]
```

不启动 broker/求解器，校验：

- `manifest.json` schema、文件闭包、字节数与 SHA-256；
- `case.toml` 与 manifest 的 case_id/study/engine_contract/time；
- 角色、能力、平台和配置文件的 purpose；
- QSTS 案例的 `[qsts]` assets/variant、资产时间与案例时间一致；
- 命名输入的声明与路径（当前仅冻结名称/必需性）。

成功输出 case 身份与 manifest 哈希；失败返回 `case_*` 错误码。

## cosim run

```bash
bin/psa-helics-federate cosim run --case CASE_DIR --result-dir RUN_DIR [--startup-timeout-s N] [--run-timeout-s N]
```

运行器在自身进程创建 broker，并以同一二进制启动案例声明的角色；内部使用
ready/start-gate 握手和统一期限/回收。QSTS 案例还会在角色注册完成后通过文件
启动门放行，确保全部 federate 注册完毕再进入 HELICS 初始化。

- `result-dir` 不得位于案例根内；必须不存在或为空（由运行器检查/创建）。
- 成功时写 `run-report.json`、案例/QSTS 清单、角色报告、记录器报文、
  `comparison.json`、`replay.json`、`performance.json` 和 `report/*.parquet`。
- 任一角色失败、broker 失联、超出期限或未收敛 → 非零退出，终止并 wait
  全部子进程；失败诊断写 `failure.json`（若已进入 QSTS 运行）。

## cosim replay

```bash
bin/psa-helics-federate cosim replay --run-dir RUN_DIR
```

按运行记录的 manifest/二进制哈希重新运行同一案例，并比较：

- 最后接受 tick 和角色集合/成功状态；
- RMS：recorder 时间线与 solver 报告；
- QSTS：`replay.json` 的接受 tick/轮次/PCC 与 `comparison.json`。

QSTS 重放目录为 `RUN_DIR/replay/`，核对结果写 `RUN_DIR/replay-report.json`；
不一致返回 `case_replay_mismatch`。

## 退出码

成功 0；参数/配置/能力/文件/运行/重放失败均非零。稳定错误码见
[errors.md](errors.md)，不要依赖 `Display` 文本做程序判断。
