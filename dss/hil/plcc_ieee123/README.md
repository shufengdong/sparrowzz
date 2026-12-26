# IEEE123 双 AOE 的 IEC104 微网闭环

本目录已包含网络、模板、物理声明、12 场景分钟输入、AOE、测点及通道，可以整体复制运行。
只需要含 `plcc-iec104` 和原生稀疏后端（KLU 或 MUMPS）的 `tensoreval-hil`，以及含内置 MQTT
和 HiGHS 的 `plcc`；不需要 Rust example、Python 生成器或原策略目录。

## 运行

终端一进入本目录执行：

```bash
tensoreval-hil controller --config hil.toml --out /tmp/hil-ieee123-run
```

终端二进入同一目录执行：

```bash
EIG_CONFIG_PATH="$PWD/plcc.conf" plcc
```

HIL 等待身份 `plcc-ieee123`，部署两个 AOE 70001/70002、原生测点和 IEC104 通道，reset 后推进
初始化、提案、反馈和提交。PLCC 在 `plcc-ieee123-runtime/` 保存自身运行数据，MQTT 由其内置提供。
HIL 结束后由运行者停止 PLCC；输出目录须不存在或为空。

默认使用 `tou__normal/optimized.json` 的 1440 个一分钟步，完整日结束时刻为 86400000 毫秒。
`--max-steps N` 可进行显式短程试运行，不改变完整物理模型或终点，结果记录为 `partial`。
初始化含日前优化，使用配置中的 150000 毫秒等待上限；控制器必须具备 HiGHS。

## 输入与场景

`hil.toml` 绑定 AOE、`wire.json`、场景配置和输入 CSV。
`plant/study.json` 是共享物理规范，场景 JSON 引用各自常量及初始化守卫；模板、DSS 源文件和逻辑
测点相对物理规范目录解析。`models/` 保留 IEC104 三段 float32 精度适配和每模型阶段回执。
这些运行资产保持迁移前的原始字节和业务语义。

切换规则策略时，将 `snapshot.config_file` 改为同场景的 `rule.json`，并把
`snapshot.constants.policy_optimized` 改为 0；切换场景时同时调整配置和输入 CSV。
所有 12 场景均已在 `scenarios/`，运行不调用生成器。

`steps.csv` 保存物理步、命令和已提交状态，其他 CSV 保存原生物理表，`ports.ndjson` 保存实际绑定，
`run.log` 和 `run.json` 记录过程与终态。历史 `source.json`、`derivation.json` 和 `reference/` 保留原记录，
不作为运行条件，不把旧来源路径改成新的数值证据。

目录索引及二进制能力见 [HIL 案例总览](../README.md)。
