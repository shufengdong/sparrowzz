# 混合整数线性规划案例（MILP）

[基础案例](examples/basic/) 包含二元指派、背包以及整数与连续变量混合的模型，用于验证 MILP 解析与求解。
通用接口约定见[数学求解案例说明](../README.md)。

## 输入与结果

`.model` 依次包含目标函数、约束和最后的变量类型声明。约束使用 `<=`、`>=` 或 `==`；
变量声明形如 `x:2,y:2,z:3`，其中 `1` 为二元变量、`2` 为整数变量、`3` 为连续变量。
目标函数示例包含 `min(...)` 与 `max(...)`。

`.solution` 保存求解器的完整文本输出，包括模型读取日志、求解状态、`Objective value:`、迭代次数和 `Variable values:` 下的 `name: value`。
比对时提取目标值与对应变量值，不要将日志逐行当作数值。日志里的 `milp/examples/...` 是生成结果时的旧路径，迁移时原样保留。

## 调用示例

具备支持该接口的外部求解器后，在 名为 `sparrowzz` 的资源目录的上一级运行：

```bash
solver_embedded --milp sparrowzz/math/milp/examples/basic/knapsack_3.model
```

将输出与同目录的 `knapsack_3.solution` 比较。
