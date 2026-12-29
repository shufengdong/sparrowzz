# Embedded-Solver 数学求解案例

[技术导航](../docs/README.md) · [电力系统计算引擎产品](../products/power-system-engine.md) · [RustScript 手册](../rustscript/docs/RustScript手册.md) · [RSPower 最优潮流](../rspower/docs/OPF.md)

本目录按模型类型组织嵌入式高性能优化求解器（Embedded-Solver）的数学案例，涵盖方程求解、连续优化与混合整数优化。案例格式和外部求解器的实际调用方式见下文。

| 类型 | 说明 | 基础案例 |
|---|---|---|
| [leq](leq/README.md) | 线性方程组 | [examples/basic/](leq/examples/basic/) |
| [neq](neq/README.md) | 非线性方程组，包含交流潮流 | [examples/basic/](neq/examples/basic/) |
| [nlp](nlp/README.md) | 非线性规划，包含交流最优潮流 | [examples/basic/](nlp/examples/basic/) |
| [milp](milp/README.md) | 混合整数线性规划 | [examples/basic/](milp/examples/basic/) |

每个案例以同名 `.model` 与 `.solution` 配对。`.model` 是求解输入，`.solution` 保存已有求解结果或运行记录。
其中 `nlp/examples/opf_polar/case13659pegase_opf_polar.solution` 是计算图容量超限的失败记录，
`nlp/examples/opf_rectangular/case118_opf_rectangular.solution` 为空文件，二者不能用作成功求解的数值基准。
模型及结果文件保留原始内容。MILP 结果中的旧输入路径是历史日志。

## 外部求解器调用

原有 `solver_embedded` 接口约定支持 `--leq`、`--neq`、`--nlp`、`--milp` 四种模式，每次至多选择一种。
参数可以是模型文件路径，也可以是内联模型字符串。本目录只提供案例与格式说明，不提供该可执行文件；具体接口以使用的求解器为准。

已具备相应外部求解器时，可在 名为 `sparrowzz` 的资源目录的上一级运行：

```bash
solver_embedded --leq sparrowzz/math/leq/examples/basic/linear_2x2.model
solver_embedded --neq sparrowzz/math/neq/examples/basic/sqrt2.model
solver_embedded --nlp sparrowzz/math/nlp/examples/basic/quad_unconstrained.model
solver_embedded --milp sparrowzz/math/milp/examples/basic/knapsack_3.model
```

## 通用模型格式

模型是纯文本。如果输入包含 `;`，按分号分段；否则按行分段。变量声明必须位于最后一段。

### LEQ 与 NEQ

前面的各段为方程表达式，均解释为 `<expr> = 0`。LEQ 使用线性表达式，NEQ 可以使用非线性表达式。
最后一段是逗号分隔的变量列表，例如 `x,y`；也可以通过 `name:value` 指定初值，例如 `x:0,y:0`。

### NLP

第一段是目标函数，中间各段是约束，最后一段是变量界限与初值：

- 约束采用 `<expr>:[lower/upper]`。
- 变量采用 `xi:[lower/upper/init]`，多个变量以逗号分隔。

### MILP

第一段是目标函数，中间各段是约束，最后一段是变量类型声明：

- 目标函数可通过 `min(...)` 或 `max(...)` 指定优化方向，具体示例见模型文件。
- 约束采用 `<=`、`>=` 或 `==`。
- 变量声明形如 `x1:1,x2:2,x3:3`；`1` 为二元变量，`2` 为整数变量，`3` 为连续变量。

## 结果比对

成功求解的结果以 `Variable values:` 引出 `name: value` 变量值，优化案例还包含 `Objective value:`。
不同模型的变量顺序可能不同，应结合对应 `.model` 的变量声明比对；不要将整份 `.solution` 当作纯数值向量读取。
各类型 README 进一步说明模型含义与案例目录。
