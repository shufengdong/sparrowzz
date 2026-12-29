# 线性方程组案例（LEQ）

[基础案例](examples/basic/) 包含单变量、二元与三元线性方程组，用于验证模型解析和线性求解。
通用接口约定见[数学求解案例说明](../README.md)。

## 输入与结果

`.model` 的各方程表达式按 `<expr> = 0` 解释，通常以分号分隔。
最后一段为逗号分隔的变量列表，允许用 `name:value` 给出初值，例如 `x:0,y:0`。

对应 `.solution` 以 `Variable values:` 开头，随后每行以 `name: value` 记录一个变量。
比对时应结合模型中的变量声明识别变量，而非把整份结果直接解析为数值行。

## 调用示例

具备支持该接口的外部求解器后，在 名为 `sparrowzz` 的资源目录的上一级运行：

```bash
solver_embedded --leq sparrowzz/math/leq/examples/basic/linear_2x2.model
```

将输出与同目录的 `linear_2x2.solution` 比较。
