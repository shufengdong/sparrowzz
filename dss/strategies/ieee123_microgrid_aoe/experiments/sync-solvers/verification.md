# 同步求解扩展与微网迁移验证记录

本轮将经济调度从运行器外部优化迁入真实 `SyncAoe` 的 MILP 动作，并按要求扩展线性方程、非线性方程、稠密 MILP 和 NLP。源码、命令、退出码和日志见 [核心检查](core-verification.json)、[案例构建与测试](example-verification.json) 和 [汇总](final-verification.json)。未提交代码。

## 实际运行的检查

| 配置或对象 | 通过数量 | 证据 |
|---|---:|---|
| 核心完整库，MUMPS/HiGHS/IPOPT | 219 | [日志](core-final.log) |
| 严格同步 AOE，数值后端启用 | 31 | [日志](core-final.log) |
| NLP 真实 CSV → sample → 后续设点 | 3 | [日志](ieee123-nonlinear-integration-green-003.log) |
| NLP 公共后端及 deadline | 10 | [日志](ieee123-nonlinear-integration-green-003.log) |
| 不启用数值后端的正式 Cargo 构建 | 22 | [日志](minimal-cargo-explicit-domain-tools.log) |
| 微网示例测试 | 21 | [日志](example-test-final.log) |
| 来源、预测隔离及 MILP 输入结构 | 4 | `test_case.py` |
| 完整日仿真 | 24 | [批次日志](full-suite.log)、[独立验收](../../results/v2/validation.json) |

不带数值后端的独立构建使用 `dispatch,tools,eig-domain/tools`，缺少领域工具特性的早期配置错误另保留在 [原日志](minimal-cargo-missing-domain-tools.log)，未把失败记录改为成功。正常发布组合使用 `--no-default-features --features aoe-strategy,tsa,mumps`，原本就包含领域工具能力。

## NLP 的真实数值链

[NLP CSV](sync-nlp.csv) 定义目标 $(x-3)^2+(y-5)^2$、约束 $0\le x+y\le4$ 及变量边界。初值仅引用测点 `seed`，变量上界仅引用测点 `cap`。真实 IPOPT 解满足 $x\approx1$、 $y\approx3$，随后 `SET_POINTS` 发布 $x+y\approx4$，误差小于 $10^{-5}$。测试读取的是实际动作输出，没有用伪造求解器替换后端。

省略 `seed` 时同步采样拒绝缺测点；NLP 时间预算为0时返回 `SolverTimeout`，并恢复时钟与量测时间戳。核心测试还覆盖非线性约束问题的 $x\approx2$、Newton 方程根和线性方程解，以及无界初值、累计工作量和无效参数。完整红绿过程见 [非线性验证清单](nonlinear-verification.json)。

## 微网计划与实际运行

12个优化场景各执行一次96段 MILP，1152个变量、961行约束、3456个稀疏系数。规则基线不执行优化。求解耗时为21.740—31.416 ms，仿真时钟仍为0 ms；每次计划均保留完整输入、动作和输出。

新旧同一完整预测的最优目标最大差为4.55e-13元，见 [独立迁移验收](../../results/v2/milp-migration.json)。24条日轨迹共34,560个接受工作点，逐相反送和储能容量越限样本均为0，关键负荷未失电。正常日和压力日的预检与正式批次四个CSV逐字节一致，见 [重复运行比较](preflight-replay.json)。

9个常规电价×负荷组合的库存校正费用合计下降2.38%，其中5个改善、4个退化。最低带电相电压为0.919137 pu；这些结果不表示经济性普遍占优或全天电压质量合格。详细时序、负荷切复、曲线和限制见 [第二版结果报告](../../docs/history/results-report-v2.md)。

独立复审确认先前的 AD 工作量、初值依赖、无界初值、参数白名单、deadline、预算失败锁存、模型身份和求解输出传播问题均已修复，见 [审查记录](independent-review.json)。NLP 的成功状态只表示局部最优；时间限制为协作式检查，不提供操作系统级硬实时抢占。
