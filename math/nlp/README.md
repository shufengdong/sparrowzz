# 非线性规划案例（NLP）

本目录提供通用非线性规划与基于 IEEE/MATPOWER 网络的交流最优潮流（AC-OPF）案例：

- [examples/basic/](examples/basic/)：无约束二次优化、等式约束、变量边界与线性目标等小模型。
- [examples/opf_polar/](examples/opf_polar/)：极坐标 OPF，文件名为 `<case>_opf_polar.model` 与同名 `.solution`。
- [examples/opf_rectangular/](examples/opf_rectangular/)：直角坐标 OPF，文件名为 `<case>_opf_rectangular.model` 与同名 `.solution`。

已有模型可直接交给支持其格式的外部求解器；重新生成 OPF 案例时才需要原生成流程所用的 MATLAB、MATPOWER 与 IPOPT。
通用接口约定见[数学求解案例说明](../README.md)。

## 输入与变量

`.model` 第一段为目标函数，中间各段为约束，最后一段为变量界限与初值。
约束形式为 `<expr>:[lower/upper]`，变量形式为 `xi:[lower/upper/init]`。
OPF 目标通常为发电机有功功率的多项式成本。

- 极坐标变量包括 `PGk`、`QGk`、`Vi`、`THETAi`；`Vi` 为节点电压幅值，`THETAi` 为相角，单位为弧度。
- 直角坐标变量包括 `PGk`、`QGk`、`ei`、`fi`，其中 $e_i=V_i\cos\theta_i$、 $f_i=V_i\sin\theta_i$。

## 结果记录

成功求解的 `.solution` 通过 `Objective value:` 记录目标值，通过 `Variable values:` 引出每行一个的 `name: value`。
各模型的输出顺序可能不同，应结合变量名称和对应模型比对目标值与变量值。

以下两个文件尚不提供成功求解的数值结果，不能作为数值回归基准：

- [case13659pegase_opf_polar.solution](examples/opf_polar/case13659pegase_opf_polar.solution)：记录计算图容量超限错误。
- [case118_opf_rectangular.solution](examples/opf_rectangular/case118_opf_rectangular.solution)：空文件。

## 调用示例

具备支持该接口的外部求解器后，在 名为 `sparrowzz` 的资源目录的上一级运行：

```bash
solver_embedded --nlp sparrowzz/math/nlp/examples/basic/quad_unconstrained.model
```

将输出与同目录的 `quad_unconstrained.solution` 比较。
