# 非线性方程组案例（NEQ）

本目录同时提供通用非线性方程组与基于 IEEE/MATPOWER 网络的交流潮流案例：

- [examples/basic/](examples/basic/)：平方根、圆与直线交点、三角方程等基础案例。
- [examples/pf_polar/](examples/pf_polar/)：极坐标交流潮流，文件名为 `<case>_pf_polar.model` 与同名 `.solution`。

通用接口约定见[数学求解案例说明](../README.md)。

## 输入与变量

`.model` 中每个表达式解释为 $F(x)=0$，通常以分号分隔，最后一段是逗号分隔的变量列表。
变量可用 `name:value` 指定初值；不带初值的变量只写名称。

极坐标潮流变量包括电压幅值 `Vi`、电压相角 `THETAi`、无功功率 `QGk` 与平衡节点有功功率 `PG_balancenode`。
具体变量及其顺序以模型最后一段为准。

## 结果与调用

`.solution` 以 `Variable values:` 开头，随后每行记录 `name: value`，比对时对应模型中的变量声明。

具备支持该接口的外部求解器后，在 名为 `sparrowzz` 的资源目录的上一级运行：

```bash
solver_embedded --neq sparrowzz/math/neq/examples/pf_polar/case5_pf_polar.model
```

将输出与同目录的 `case5_pf_polar.solution` 比较。
