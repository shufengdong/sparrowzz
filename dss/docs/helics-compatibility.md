# Compatibility

[//]: # (version-matching)
## Version Matching

- `engine_kind` 固定 `psa_helics`；
- `engine_contract` 固定 `psa-helics-parquet-v1`；
- 应用合同版本 `1`；
- 案例 schema `psa-helics.case/1`。

任意一项不匹配必须在启动求解前失败。tensoreval 的 `tensoreval-parquet-v3` 是独立协议，不得与 `psa-helics-parquet-v1` 混用或静默切换求解器。
