# 兼容性与验收边界

[//]: # (version-matching)
## 版本与运行边界

- `engine_kind` 固定 `psa_helics`；
- `engine_contract` 固定 `psa-helics-parquet-v1`；
- 应用合同版本 `1`；
- 案例 schema `psa-helics.case/1`。

任意一项不匹配必须在启动求解前失败。tensoreval 的 `tensoreval-parquet-v3` 是独立协议，不得与 `psa-helics-parquet-v1` 混用或静默切换求解器。

运行能力由目标程序的 `capabilities --json` 确认，输入/结果语义由同一程序的 `cosim contract --json` 确认。QSTS 需要 `native-helics,qsts-mumps` 和 HELICS 3.7.1；其他研究按机器目录的真实可用状态处理。

本 crate 默认 features 为空。RMS 应用启用 `native-helics,parquet-io`；`parquet-io` 提供通用表读写，不要求 MUMPS。`qsts-mumps` 依赖 Parquet I/O 并提供 QSTS 模型与求解；QSTS 应用仍需同时启用 `native-helics`。`capabilities.rms` 表示底层动态能力，应用可用性还应核对 study.status 与 parquet 能力；`td-tsa` 为独立功能。

构建应用程序及文档生成器时使用一致 features，并把 `HELICS_ROOT` 指向包含头文件与共享库的 HELICS 安装前缀；QSTS 同时需要可用的 MUMPS 依赖。以下命令从仓库根运行：

```bash
cargo build -p psa-helics --release --no-default-features \
  --features native-helics,qsts-mumps --bin tensoreval-helics
```

QSTS 运行器自动选择 broker 主端口并检查两个相邻端口，最多尝试 100 个候选。启动或连接失败时读取本次报告和角色日志，不把失败运行记成成功。

旧成功结果首次读取时校验路径、Parquet 和记录 hash，再计量迁入 CAS 并补齐普通数据集索引；已经迁入的旧记录由增量迁移补齐索引，不增加第二份引用。配额不足时保留原结果供调整配额后重试。

上述 CAS 迁移与配额行为属于 zjudss 服务端集成，不能用 CLI 文档校验代替服务端验收。

文档同步、案例技术验证、真实 LLM 旅程及正式包发布分别验收。文档生成不会设置 `publishable=true`，也不表示真实 LLM 旅程或 Z8 全量交付完成。
