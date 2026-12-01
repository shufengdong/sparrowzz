# AOE 自定义控制策略（PSA Rust API）

本页说明 `tensoreval` / RSDss 文档与 PSA AOE 自定义策略的当前边界。AOE 策略已在
PSA Rust API、示例和 `ds_radial_qsts` / `ds_newton_raphson_qsts` 的可选第 34 个
`strategy` DataFrame 中接入；不新增 `ds_*_aoe_strategy` 函数名。旧 33 参数调用保持
原行为。

## 当前可用入口

AOE 策略由 `psa` crate 的 `aoe-strategy` feature 提供，输入是独立的七列模型 CSV 与
点绑定 CSV，不修改原生 QSTS 输入表。

| 入口 | 用途 |
|---|---|
| `try_radial_pf_time_series_study_with_aoe_strategy_from_tables` | 辐射状 study + 策略报告 |
| `try_radial_pf_time_series_study_with_aoe_strategy_stream_from_tables` | 辐射状 stream + 组合 step 回调 |
| `try_newton_raphson_pf_time_series_study_with_aoe_strategy_from_tables` | Newton study |
| `try_newton_raphson_pf_time_series_study_with_aoe_strategy_stream_from_tables` | Newton stream |
| `try_*_with_aoe_strategy_bundle_stream_from_tables` | 多模型文件 bundle stream |
| `..._with_continuation` 同名入口 | 带 continuation 的续算 |

单文件输入为 `AoeStrategyInput { model_csv, points_csv }`；多模型文件使用
`AoeStrategyBundleInput { model_csvs, points_csv }`，`model_csvs` 顺序即 manifest
`models` 数组顺序。每个模型文件独立解析，AOE ID 跨文件必须唯一。

结果使用 feature-only 的 `AoeStrategyStudyResult` / `AoeStrategyStreamResult` /
`AoeStrategyStepResult`，不改变既有 `TimeSeriesPowerFlowResult` 或
`TimeSeriesStreamResult`。完整 API 合同见
[`../../../psa/docs/plans/2026-11-29-psa-aoe-strategy-public-api-design.md`](../../../psa/docs/plans/2026-11-29-psa-aoe-strategy-public-api-design.md)。

## 可执行示例

示例位于 PSA 目录：

```bash
cargo run -p psa --locked --no-default-features --features aoe-strategy \
  --example aoe_strategy_qsts
```

示例模型和点表在
[`../../../psa/examples/data/aoe_strategy`](../../../psa/examples/data/aoe_strategy)，包括
`model.csv`、`points.csv`、`case.json` 和 `manifest.json`。使用方式、七列 CSV、
单位/方向、动作生命周期和续算限制见
[`../../../psa/docs/aoe_custom_strategy.md`](../../../psa/docs/aoe_custom_strategy.md)。

## 与 tensoreval/RSDss 的关系

`ds_radial_qsts` / `ds_newton_raphson_qsts` 的完整 arity 为 34：

- 33 参数：原有 QSTS；
- 第 34 个 `strategy` DataFrame：可选策略输入，列为 `strategy_dir`、可选 `enabled`；
- 策略目录使用 `manifest.json`、`points.csv`、`case.json` 和 `models` 有序数组；
- `models` 数组顺序即模型文件加载顺序，一个目录可以包含多个 AOE 模型文件；
- 启用策略时必须显式 `control_mode=TIME`，首版不支持非空 `fault` 或
  `execution_trace`；
- `strategy_summary` / `strategy_step` 只在策略启用且 `para.result` 请求时出现。

不要把 `model_csv`/`points_csv` 拼进 `para`；不要假设存在新的 `ds_*aoe_strategy*`
函数名。目录、manifest、模型/点表和所有权冲突均 fail closed。完整接口设计见
[`../../../psa/docs/plans/2026-12-01-aoe-strategy-rsdss-facade-design.md`](../../../psa/docs/plans/2026-12-01-aoe-strategy-rsdss-facade-design.md)。

## 验证

```bash
cargo test -p psa --locked --no-default-features --features aoe-strategy \
  --test aoe_strategy
cargo test -p psa --locked --no-default-features --features aoe-strategy \
  --lib aoe_strategy::tests::
cargo run -p psa --locked --no-default-features --features aoe-strategy \
  --example aoe_strategy_qsts
```

Newton 策略入口需要可用的 MUMPS 或 MKL 后端；辐射状示例不需要原生线性代数后端。
