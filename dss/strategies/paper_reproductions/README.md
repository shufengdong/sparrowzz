# 三个独立的配微协同AOE案例

| 案例 | 复现的主要效果 | 验收入口 |
|---|---|---|
| [IEEE123多源恢复](../ieee123_restoration_aoe/README.md) | 微网互联协同恢复更多重要负荷 | `ieee123_restoration_aoe/scripts/verify.py` |
| [DECC分布式调度](../decc_admm_aoe/README.md) | ADMM残差收敛，调度目标接近集中式 | `decc_admm_aoe/acceptance.py` |
| [IEEE33随机协调](../ieee33_stochastic_aoe/README.md) | 同一实际扰动下平均综合成本与偏差费用降低 | `ieee33_stochastic_aoe/verify.py` |

三个案例独立维护网络、设备、AOE及场景。求解由真实 `SyncAoe` 的MILP／NLP动作执行，OpenDSS核查交流工作点。原论文与实现的差异在各目录单独说明；结果表示主要控制效果复现，不表示原文全部数值、算法和硬件实验的等价复现。

这些案例验证准稳态恢复和能量调度，不计算频率、同步并网暂态或硬件在环过程。桥接返回的`now_ms`是扫描顺序时钟；物理时段由各案例场景定义，求解耗时单独审计。

本轮独立验收结果：

| 案例 | 结果 |
|---|---|
| IEEE123 | 加权恢复价值631.0→860.7，提高36.40%；一级重要负荷6→8 |
| DECC | 并网28步、离网19步；调度目标与集中式相差0.313%、0.033%；离网合计功率残差0.092kW |
| IEEE33 | 1500个共同实际扰动，随机协调平均综合成本降低6.47%，综合再调度及偏差费用降低52.25% |

本地[验收总表](results/verification.json)索引各案例原始结果。IEEE33没有复现每个微网利润均增加，且MT移动费用单项上升；DECC比较的是同一近似数学问题的调度目标。详细边界见各案例说明。

## 运行

在eig-rs根目录构建共享AOE桥接示例，并安装物理仿真依赖：

```bash
cargo +1.99.0 build -p eig-aoe --release --no-default-features \
  --features mumps-static,ipopt_quiet --example paper_aoe_bridge \
  --target-dir target/psa-full-regression-cache-20261204
python3 -m pip install -r sparrowzz/dss/strategies/paper_reproductions/requirements.txt
python3 sparrowzz/dss/strategies/paper_reproductions/run_all.py \
  --output /tmp/three-paper-cases
```

输出目录必须为空或不存在。总目录保存各案例日志和汇总；每个案例保存真实调度、AOE审计及独立验收结果。已有输入和AOE CSV可直接运行；只有修改输入时才调用各自生成器。结果及运行副本不提交Git。

共享桥接合同检查：

```bash
python3 -m unittest discover \
  -s sparrowzz/dss/strategies/paper_reproductions -p test_bridge.py -v
```

`common.py`只负责CSV生成、进程通信和依赖加载，不包含优化器或案例控制逻辑。`paper_aoe_bridge`采用有界的显式求解策略；NLP审计报告局部最优，不据此宣称非凸问题全局最优。输入、模型和二进制身份随运行记录保留。
