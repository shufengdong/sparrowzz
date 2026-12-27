# 标准动态模型

本目录保存 16 个自包含 DSS，供相邻的场景、保护与通信配置直接引用。运行不读取来源清单，
也不依赖原始 OpenDSS 目录；复制案例时保留本目录与配置目录的相对位置。

`standard_case_sources.json` 记录 15 个标准投影及 11 份原始输入的 SHA-256。
其中 `sources_sha256` 的路径相对开发仓库根目录，仅用于开发时追溯；
`projections_sha256` 的名称相对本目录。
额外的 `ieee4_coupled.dss` 是强耦合演示模型，不冒充 IEEE 官方标准输入。

来源、电气规模与覆盖层详见[标准案例说明](../docs/standard-cases.md)。
修改投影时使用开发仓库中的 `psa-hil/tests/fixtures/generate_standard_cases.py`；
生成与核验步骤见[模块测试说明](../../../../psa-hil/tests/README.md#标准案例资源维护)。
