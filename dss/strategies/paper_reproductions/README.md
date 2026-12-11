# 三个独立的配微协同AOE案例

| 案例 | 复现的主要效果 | 验收入口 |
|---|---|---|
| [IEEE123多源恢复](../ieee123_restoration_aoe/README.md) | 微网互联协同恢复更多重要负荷 | `ieee123_restoration_aoe/scripts/verify_native.py` |
| [DECC分布式调度](../decc_admm_aoe/README.md) | ADMM残差收敛，调度目标接近集中式 | `decc_admm_aoe/verify_native.py` |
| [IEEE33随机协调](../ieee33_stochastic_aoe/README.md) | 同一实际扰动下平均综合成本与偏差费用降低 | `ieee33_stochastic_aoe/verify_native.py` |

三个案例独立维护网络、设备、AOE及场景。当前入口均为各自`native/main.rss`，由一个tensoreval进程执行真实SyncAoe的MILP／NLP、PSA交流物理和结果输出。Python仅用于离线生成、运行前身份记录或独立OpenDSS验收，不参与运行期控制和物理计算。原论文与实现的差异在各目录单独说明；结果表示主要控制效果复现，不表示原文全部数值、算法和硬件实验的等价复现。

业务控制由AOE阶段图决定：DECC使用完整控制图，IEEE33使用训练/回放工作流，恢复案例发布全部电气拓扑与资源命令。`aoe_workflow`是同进程通用扫描接口，`ds_pf_batch`按声明式端口绑定执行原生物理，`collect_frames`保留各阶段结果。不使用外部桥接进程，见[全目录控制归属表](../README.md)。

这些案例验证准稳态恢复和能量调度，不计算频率、同步并网暂态或硬件在环过程。AOE审计中的`now_ms`是扫描顺序时钟；物理时段由各案例场景定义，求解耗时单独审计。

本轮独立验收结果：

| 案例 | 结果 |
|---|---|
| IEEE123 | 加权恢复价值631.0→860.7，提高36.40%；一级重要负荷6→8 |
| DECC | 并网28步、离网19步；调度目标与集中式相差0.313%、0.033%；离网合计功率残差0.092kW |
| IEEE33 | 1500个共同实际扰动，随机协调平均综合成本降低6.47%，综合再调度及偏差费用降低52.25% |

本地[原生迁移验收总表](results/native-migration-verification.json)索引当前正式结果；[原始总表](results/verification.json)和[自主控制总表](results/aoe-autonomy-verification.json)保留历史索引。[全目录说明](../README.md)列出验证范围。IEEE33没有复现每个微网利润均增加，且MT移动费用单项上升；DECC比较的是同一近似数学问题的调度目标。详细边界见各案例说明。

## 运行

在eig-rs根目录构建tensoreval。独立验收需要OpenDSS依赖，原生仿真不需要运行OpenDSS：

```bash
cargo +1.99.0 build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy --bin tensoreval \
  --target-dir target/psa-full-regression-cache-20261204
python3 -m pip install -r sparrowzz/dss/strategies/paper_reproductions/requirements.txt
python3 sparrowzz/dss/strategies/paper_reproductions/run_all.py \
  --tensoreval-bin target/psa-full-regression-cache-20261204/release/tensoreval \
  --output /tmp/three-native-paper-cases
```

输出目录必须为空或不存在。批量工具只启动每例的一次CLI，再单独验收；不安排业务步骤。薄启动器执行前保存输入/源码/实际二进制身份，随后一次CLI交付真实调度、AOE审计、全部物理端口回读与原生结果。正式验收拒绝缺少运行前身份；裸CLI仍可直接执行RSS，未追踪数据须显式以探测方式验收。已有静态输入与CSV可直接运行，修改输入时才重新离线生成。结果及运行副本不提交Git。

历史薄入口兼容合同检查（不作为当前案例运行器）；仅检查历史协议时另行构建薄入口：

```bash
cargo +1.99.0 build -p eig-aoe --release --no-default-features \
  --features mumps-static,suitesparse-static,ipopt_quiet --example paper_aoe_bridge \
  --target-dir target/psa-full-regression-cache-20261204
```

```bash
python3 -m unittest discover \
  -s sparrowzz/dss/strategies/paper_reproductions -p 'test_*.py' -v
```

`workflow.py`是离线事件图生成器；通用扫描与请求事务已下沉至eig-aoe公共库，由tensoreval直接调用，旧JSON薄入口仅用于历史兼容。`workflow.trace`保存完整扫描、动作、命令及失败身份，失败请求不交付旧命令。NLP审计报告局部最优，不据此宣称非凸问题全局最优。
