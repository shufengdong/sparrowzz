# 错误与诊断

错误分为案例/发布层（`case_*`）、QSTS 协议/数值层（`qsts_*`）和传输层。
程序应以稳定 `code()` 判断，不以 `Display` 文本为准。

## 案例与发布

| 错误码 | 场景 |
|---|---|
| `case_root_invalid` | 案例根/路径不可用或越界 |
| `case_manifest_invalid` / `case_schema_unsupported` | manifest 解析/schema 不匹配 |
| `case_file_missing` / `case_file_size_mismatch` / `case_file_set_mismatch` | 文件闭包、字节数或哈希不一致 |
| `case_config` | `case.toml` 字段、时间、角色或 `[qsts]` 配置非法 |
| `case_capability_mismatch` | 发行二进制缺少案例所需 capability/角色/平台 |
| `case_input` | 命名输入未声明、重复或路径非法 |
| `case_run_timeout` / `case_run_cancelled` | 运行期限/主动取消 |
| `case_run_failed` | 角色失败、broker 失联或运行后校验失败 |
| `case_replay_invalid` / `case_replay_mismatch` | 运行记录不可用或重放与记录不一致 |

## QSTS 协议与数值

| 错误码 | 场景 |
|---|---|
| `qsts_protocol_error` | 报文身份/tick/轮次/提前 NEXT_STEP/迭代期限错误 |
| `qsts_boundary_invalid` | PCC 报文逐相/有限值/单位非法 |
| `qsts_coupling_nonconverged` | 固定点或最终核验不收敛，tick 不接受 |
| `qsts_runner_role_failed` | 任一 QSTS 角色非零退出，运行器终止其余角色 |
| `qsts_runner_timeout` | 超过 `--run-timeout-s` |
| `qsts_runner_startup_timeout` | 角色未在启动期限内全部 ready |
| `qsts_runner_broker_lost` | broker 主动/意外失联 |
| `qsts_runner_cancelled` | CaseCancellationToken 取消 |
| `qsts_runner_compare_failed` | monolithic 对照超出容差 |
| `qsts_runner_replay_missing` / `qsts_runner_replay_identity` | 记录器报文缺失或身份不一致 |

## 失败报告与清理

- `cosim run` 失败时，`RUN_DIR/failure.json`（若已进入 QSTS 运行）记录
  `error_code`、`message`、最后接受 tick、已接受 tick 和角色错误身份。
- 角色报告在 `RUN_DIR/roles/*.json`，日志在 `RUN_DIR/roles/*.log`；
  recorder 报文在 `RUN_DIR/recorder/messages.ndjson`。
- 运行器在失败/期限/取消时终止并 `wait` 全部子进程；失败运行不写成功
  `run-report.json`/manifest，不把部分 tick 当作完整结果。
- 案例根只读；诊断只写入 `result-dir`，不会回写案例、输入或用户其他目录。
