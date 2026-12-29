# 三个独立的配微协同AOE案例

[策略案例总览](../README.md) · [技术边界与验证契约](docs/technical-contract.md) · [控制器集成](../../../docs/controller-integration.md)

| 案例 | 复现的主要效果 | 历史研究验收工具（可选） |
|---|---|---|
| [IEEE123多源恢复](../ieee123_restoration_aoe/README.md) | 微网互联协同恢复更多重要负荷 | `ieee123_restoration_aoe/scripts/verify_native.py` |
| [DECC分布式调度](../decc_admm_aoe/README.md) | ADMM残差收敛，调度目标接近集中式 | `decc_admm_aoe/verify_native.py` |
| [IEEE33随机协调](../ieee33_stochastic_aoe/README.md) | 同一实际扰动下平均综合成本与偏差费用降低 | `ieee33_stochastic_aoe/verify_native.py` |

三个案例独立维护网络、设备、AOE及场景。当前入口均为各自`native/main.rss`，由一个tensoreval进程执行真实SyncAoe的MILP／NLP、PSA交流物理和结果输出。Python仅用于离线生成、运行前身份记录或独立OpenDSS验收，不参与运行期控制和物理计算。原论文与实现的差异在各目录单独说明；结果表示主要控制效果复现，不表示原文全部数值、算法和硬件实验的等价复现。

业务控制由AOE阶段图决定：DECC使用完整控制图，IEEE33使用训练/回放工作流，恢复案例发布全部电气拓扑与资源命令。`aoe_workflow`是同进程通用扫描接口，`ds_pf_batch`按声明式端口绑定执行原生物理，`collect_frames`保留各阶段结果。不使用外部桥接进程，见[全目录控制归属表](../README.md)。

这些案例验证准稳态恢复和能量调度，不计算频率、同步并网暂态或硬件在环过程。AOE审计中的`now_ms`是扫描顺序时钟；物理时段由各案例场景定义，求解耗时单独审计。

以下为历史独立研究结果，保留原运行身份，不作为当前案例运行门禁：

| 案例 | 结果 |
|---|---|
| IEEE123 | 加权恢复价值631.0→860.7，提高36.40%；一级重要负荷6→8 |
| DECC | 并网28步、离网19步；调度目标与集中式相差0.313%、0.033%；离网合计功率残差0.092kW |
| IEEE33 | 1500个共同实际扰动，随机协调平均综合成本降低6.47%，综合再调度及偏差费用降低52.25% |

清理前的本地[原生迁移验收总表](results/native-migration-verification.json)索引当前正式结果；[原始总表](results/verification.json)和[自主控制总表](results/aoe-autonomy-verification.json)保留历史索引。[全目录说明](../README.md)列出验证范围。IEEE33没有复现每个微网利润均增加，且MT移动费用单项上升；DECC比较的是同一近似数学问题的调度目标。详细边界见各案例说明。

2026-12-11 入口整理后的三例正式验收见[入口整理验收](entrypoint-cleanup-verification.md)，包含二进制身份、生成字节证明与原生负例结果。

## 运行

使用支持 AOE、所需稀疏数值后端及 MILP/NLP 优化的 TensorEval。从名为 `sparrowzz` 的资源目录的上一级执行单项案例：

```bash
tensoreval --df sparrowzz/dss/strategies/ieee123_restoration_aoe/native/main.rss --result-dir /tmp/ieee123-restoration
tensoreval --df sparrowzz/dss/strategies/decc_admm_aoe/native/main.rss --result-dir /tmp/decc-admm
tensoreval --df sparrowzz/dss/strategies/ieee33_stochastic_aoe/native/main.rss --result-dir /tmp/ieee33-stochastic
```

完整开发工作区中也可使用批量取证脚本检查 CSV 输出。

```bash
python3 sparrowzz/dss/strategies/paper_reproductions/run_all.py \
  --tensoreval-bin "$(command -v tensoreval)" \
  --output /tmp/three-native-paper-cases
```

输出目录必须为空或不存在。批量工具启动每例的一次 CLI，检查 CSV 表头、列数、非空结果与数值有限性；不调用独立 OpenDSS 验收工具。薄启动器执行前保存输入/源码/实际二进制身份，随后一次CLI交付真实调度、AOE审计、全部物理端口回读与原生结果。启动前身份记录供追溯，不限制候选二进制版本；裸 CLI 也可直接执行 RSS。旧 `verify_native.py` 保留为可选研究工具，其严格身份与参考要求只适用于该工具。已有静态输入与CSV可直接运行，修改输入时才重新离线生成。结果及运行副本不提交Git。

## 离线生成与回归

公共离线构造工具为 [aoe_build.py](../../tools/aoe_build.py)：统一提供单求解模型写出、局部变量命名空间、阶段展开和失败分支构造。它只生成 AOE CSV 与点表，不执行扫描、求解、控制或物理。DECC 的 `generate.py`、IEEE33 的 `build_models.py` / `build_workflows.py` 和恢复案例的 `scripts/build.py` 使用同一工具。各例旧研究工具仍保留原始数学与安全门槛，不纳入默认运行验收。

`common.py` 只提供独立 OpenDSS 验收与 SHA 身份辅助。旧 Python 桥接客户端、旧宿主与专属测试已从当前源删除，可从 Git 历史和历史结果冻结副本追溯；当前回归不再要求构建 JSON 行协议薄入口。公共离线合同可运行：

```bash
python3 -B -m unittest discover \
  -s sparrowzz/dss/strategies/paper_reproductions -p 'test_*.py' -v
```

通用扫描与请求事务由 eig-aoe 公共库执行，tensoreval 直接调用。`workflow.trace` 保存扫描、动作、命令与失败身份；失败请求不交付旧命令。NLP 审计报告局部最优，不据此宣称非凸问题全局最优。公共 Rust 模型/CSV 导出 API 目前没有等价的业务阶段构造器；此次归位保留必要的离线构造逻辑，没有增加另一套运行调度器。

本轮清理在临时目录从冻结输入重新生成三例，共 58 份 AOE CSV / points 文件；迁移前、迁移后与受控原文件逐字一致，逐文件 SHA 见 [再生成核验记录](aoe-build-regeneration-check.json)。历史正式结果对应旧源码身份；清理后的源与共享工具使用新运行目录和新身份清单，不能通过改写历史哈希声称重跑通过。
