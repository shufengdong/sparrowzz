# 标准网络通信异常案例

IEEE13、IEEE34、IEEE37、IEEE123 各六类共24项，网络继承已验收保护案例的标准动态投影。由 generate_cases.py 从 protection 配置派生；与24项保护试验包共享同一批标准输入，不引入合成电气系统。所有动作确认均为软件确认。

| 后缀 | 通道条件 | 预期软件结果 |
| --- | --- | --- |
| latency | 固定4.5 ms延迟，量化到下一解算边界 | FA隔离确认通过，上游保持闭合 |
| jitter | 4 ms延迟、2 ms确定性抖动；draws=[0.9,0.9] | 当前命令实际模型延迟5.6 ms，隔离确认通过 |
| late_delivery | 延迟50 ms，大于5 ms丢包检测超时 | 未丢包的迟到命令仍注入，隔离确认通过 |
| drop_open | 全丢包，10 ms后检测超时 | 隔离确认失败，目标和上游保持闭合；CLI退出2 |
| drop_close | 跳闸投递成功，合闸丢失并超时 | 跳闸确认通过、恢复确认失败，目标保持分位；CLI退出2 |
| recovery | 跳/合命令均延迟4.5 ms，故障在60 ms清除 | 按原一次重合策略恢复，两次动作均获软件确认 |

丢包没有新增重试或自动重发。“恢复”指故障清除后已有重合闸策略恢复供电，不表示通信丢包后自愈。

在本目录执行，只需要已加入 `PATH` 的 `tensoreval-hil` 与相邻的 `../models`：

```bash
tensoreval-hil --scenario ieee13_latency.toml --report strategy-trace --audit --out /tmp/hil-latency
# 负向案例预期退出 2，表示检测到了隔离确认失败。
tensoreval-hil --scenario ieee13_drop_open.toml --report strategy-trace --audit --out /tmp/hil-drop-open
```

单项运行无须 Cargo 或 Python。结果根目录包含 `strategy_report.json/.md`、`terminal_state.json`、
`channel_trace.json`；`standard/` 保存逐拍物理表。批量运行及配置核验见
[模块测试说明](../../../../psa-hil/tests/README.md#标准案例资源维护)。


结果目录必须不存在。运行器冻结24份配置和4份DSS输入，执行私有二进制副本，记录源提交、脏状态、运行环境、二进制和全部输入摘要。结束后核对冻结输入及二进制是否变化；中途失败保留日志和已生成证据。

summary.json 的 matched_expectation 表示符合场景的正向或负向预期；protection_passed 单独表示实际保护断言是否全部通过。正常结果是24项符合预期，其中16项保护断言全通过、8项包含预期失败，不能表述为24项保护通过。

独立校验器核对：完整160拍标准采样键和有限数值、故障身份、发送/排期/到达时刻、丢包/超时标志、逐命令唯一事件关联、已应用动作、全网开关位置和变位时刻、终端快照归属与完整性、完整操作序列与原始事件逐行对照、快照必需字段/状态/定值、报告确认行号与正负判定。测试还重复四系统抖动案例并逐字节对照证据，故意篡改事件、开关、审计及报告以验证拒绝。

完整字段、API保留策略、旧判据兼容与边界见[动作确认说明](../../../../psa-hil/docs/command-evidence.md)。此矩阵不承担性能或硬件门禁。
