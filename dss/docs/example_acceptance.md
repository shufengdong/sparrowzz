# DSS 案例验收规则

三种工具的场景划分见[总索引](README.md)，运行入口分别见 [tensoreval](tensoreval.md)、[HIL](tensoreval-hil.md)和[HELICS](tensoreval-helics.md)。本页定义各类证据如何形成验收结论。

`sparrowzz/dss` 按目录确定当前验收要求。该规则不改变 `psa/tests` 中生产求解器的独立数值回归。

| 范围 | 验收要求 |
|---|---|
| `rssbundle/` | 按已冻结的 OpenDSS 参考、输入、比较量和容差验证数值 |
| `basic/` RSS、`strategies/`、`bmopf/` 等其他案例 | 入口运行成功，交付可读取的有效结果，不要求 OpenDSS 对标 |
| `helics/` | 运行成功并交付结果，继续验证时间推进、角色通信、重放等协议行为 |
| `hil/` | 按案例声明检查运行、物理输出、动作和通信证据；预期保护失败与实际保护通过分别记录，详见 [HIL 案例](../hil/README.md) |
| 预期拒绝案例 | 按声明拒绝非法输入，不能改记为成功求解 |
| 模型、定义片段、后处理工具 | 按入口合同提供依赖；不把缺少研究入口的模型强行计为独立案例 |

## 固定参考与候选引擎

固定的是 DSS 及关联输入、原生参考环境及采集口径、参考数据、比较量、误差公式与容差。
更新 `tensoreval` 时复用相同参考；不得从候选引擎输出生成期望结果，不得为通过新版本而
重采参考或放宽容差。参考本身确需修订时，须单独说明来源与理由，并保留旧值和变更记录。

候选 `tensoreval` 不绑定发行版本、构建日期、提交或二进制 SHA。任意版本均按同一数值标准
判定；版本变化既不构成失败理由，也不豁免结果偏差。候选程序仍需包含案例实际调用的功能
与数值后端。运行报告记录实际二进制身份，以便追溯。

历史发布记录中的构建命令和二进制 SHA 描述当时的验收，保留原值；对历史报告的身份核验
不应被用来限制当前候选引擎。输入、bundle、参考文件的完整性校验继续保留。

已有独立参考分布在 [`rssbundle` 主题证据索引](../rssbundle/docs/README.md)链接的 JSON 证据与
`*_reference_*.tar.gz`、`*.json.gz` 中。Snapshot 的 `native_reference`、
`native_reference_sha256` 和可选 `native_observations` 是固定基准；历史汇总的最大误差
不能替代这些实际参考数据。`numerical_parity=false` 的近似研究仍不能计为完整 OpenDSS
数值对标通过；其缺口须按原合同保留。

## Snapshot 固定参考重放

在 eig-rs 根目录执行，`CANDIDATE` 为任意待验收引擎，`PARQUET_READER` 接受单个 Parquet
路径并向标准输出交付 JSON 行数组。读取器源码和构建材料见证据的 `offline_parquet_reader`。

```bash
python3 psa/ci/replay_dss_reference_acceptance.py \
  --evidence sparrowzz/dss/rssbundle/evidence/publications/partial_phase_source_snapshot_publication_evidence.json.gz \
  --bundle-root sparrowzz/dss/rssbundle \
  --cli CANDIDATE --parquet-reader PARQUET_READER \
  --case-collection single_phase_port_model_snapshot_cases \
  --followup single_phase_port_model_snapshot_followup \
  --output /tmp/snapshot-fixed-reference
```

默认直接读取冻结值及观测状态，不安装或运行 OpenDSS。比较器、全部声明量测、补充端口、
线路开断状态和原 `1e-3` 门槛继续使用；求解参数显式为 `line_model=exact`。
输出目录必须为空。报告记录参考、比较器、证据和实际候选程序的 SHA，不比较候选 SHA
与历史发布 SHA，也不要求候选逐字节复现某次 tensoreval 的输出。

只有验证原生参考可再生成性时才追加 `--rebuild-reference`，需要对应原生环境。
该模式在独立目录重采，数值及已冻结观测必须完全一致，并复核历史 raw API 比较状态；不会更新基准。
默认模式不执行 raw API 重采，也不把历史 raw API 失败转述为本次通过。
此入口覆盖上述证据中支持的精修 Snapshot 集合，不代替动态、谐波等研究各自的比较器。

独立来源 CSIRO 低压馈线的冻结参考重放使用 `psa/ci/validate_csiro_snapshot_bundles.py verify`，
完整输入、原始与精确参考、固定门禁以及运行方式见[CSIRO 验收记录](../rssbundle/docs/evidence/csiro-lvft.md)。

## 普通案例运行检查

正向案例按 README 启动并确认退出成功；预期拒绝和 HIL 负向案例按各自声明判定。
普通 CSV 结果可用以下工具检查：

```bash
python3 sparrowzz/dss/tools/check_example_outputs.py --result-dir /tmp/case-results
python3 sparrowzz/dss/strategies/paper_reproductions/run_all.py \
  --tensoreval-bin CANDIDATE --output /tmp/three-native-paper-cases
```

CSV 检查读取指定目录的结果表，要求合法表头、列数一致、至少一张表有数据，并拒绝
`NaN`、`inf` 等非有限数值。按生产输出合同，未声明的 `q_min/q_max`，以及对应
`winding_1_phase/winding_2_phase` 为空时的不适用绕组量允许 NaN 占位；已存在绕组的
NaN 仍拒绝。允许可选事件表为空，不把输入快照当作结果，也不推断字符串列的数值类型。
Parquet 或 HELICS 结果继续由各自的类型和协议读取器验证，不强行改为 CSV。
输入依赖、schema、错误诊断、AOE 执行合同和预期拒绝检查继续有效。

标准通信矩阵的 24 项中，16 项保护断言通过，8 项按声明因丢包或超时导致保护断言失败。
`matched_expectation=true` 表示符合本项预期，不能替代 `protection_passed`；退出 2 不能一概当成
工具启动失败，也不能一概记成保护通过。通用 IEEE37 扫描当前未通过的断言按
[场景说明](../hil/scenarios/README.md)保留，不因运行器完成而升级为验收通过。
实时循环、物理接线和目标机时限按各自合同另行验收，离线软件动作确认不授予硬件资格。

非 `rssbundle` 目录原有 OpenDSS 工具与历史研究报告可供主动研究使用，不纳入默认案例
运行验收。重新生成[入口目录](example_entrypoints.md)只更新静态目录，不代表重跑研究。
