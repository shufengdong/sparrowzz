# IEEE123 三微网故障恢复

当前案例按运行成功与有效输出验收，OpenDSS 独立对标工具及下述既有数值作为可选研究和历史记录；详见[案例验收规则](../../docs/example_acceptance.md)。

本例的一次 `tensoreval` CLI 运行在真实 AOE 中求解独立供电、互联协同两份恢复 MILP，并将实际发布的命令直接应用到原生 PSA 完整 IEEE123 非平衡交流潮流。优化与物理计算不调用 Python 或 OpenDSS；Python 薄启动器只记录执行前身份并 `exec` 一次原生 CLI，其他 Python 脚本用于离线生成与独立验收。

论文：[Wang 等，Coordinating Multiple Sources for Service Restoration to Enhance Resilience of Distribution Systems](https://arxiv.org/pdf/1810.06907)，DOI `10.1109/TSG.2019.2891515`。保留表 IV 的九台资源、三微网、五条故障和 `100/10/0.1` 权重；采用披露的逐母线 MILP 近似代替 MISDP，不声称复现论文的精确负荷列表、880.3/441.4 或 99.43% 增幅。输入补充及近似见 [来源与差异](SOURCES.md)。

从仓库根目录执行，使用已经包含 `import_df`、`aoe_workflow`、`ds_pf_batch`、`collect_frames` 的 `tensoreval`：

```bash
python3 sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts/run.py \
  --tensoreval-bin target/psa-full-regression-cache-20261204/release/tensoreval \
  --output sparrowzz/dss/strategies/ieee123_restoration_aoe/results_native_20261211
python3 sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts/verify_native.py \
  --output sparrowzz/dss/strategies/ieee123_restoration_aoe/results_native_20261211
```

薄启动器在 `os.execv` 前保存实际二进制、入口、CLI 参数、当前案例文件及公共离线生成器的 SHA256，并将源与输入复制到 `input_snapshot/`。`verify_native.py` 默认核对该启动前身份、快照完整性和当前源码，缺失身份的裸 CLI 结果不能标记为正式通过。原生数据仍可直接用 `tensoreval --df native/main.rss --result-dir DIR` 运行；诊断这类结果须显式给验收器 `--allow-probe`，产物记录 `formal=false`。

每次使用新的结果目录。也可用 [native/run.sh](native/run.sh) 调用同一个带身份冻结的薄启动器，它在结果目录非空时拒绝覆盖，接受可执行文件和结果目录两个位置参数。编译 CLI 必须遵守仓库特性约定：

```bash
cargo build -p mems --release --no-default-features \
  --target-dir target/psa-full-regression-cache-20261204 \
  --features tensoreval-cli,with_tsa,with_dsa,aoe-strategy --bin tensoreval
```

[native/main.rss](native/main.rss) 每种模式调用一次 `aoe_workflow(..., workflow=false)`，其 `commands` 直接进入 `ds_pf_batch`；`collect_frames` 保存命令表、原始 AOE 审计、最优 MILP 证据、原生潮流和逐端口读回。两个快照各从相同基准网络的独立副本开始。潮流使用 `normal` 算法、`line_model="exact"` 和 `tol=1e-10`；独立模式在同一次原生潮流中保留 dg1/dg4/dg8 三个参考源，协同模式只有 dg1，原上级电网源始终停用。

[verify_native.py](scripts/verify_native.py) 先核对启动前执行身份、源码快照、原生证据和端口读回，再执行原 MILP 全部约束、边界、整数性、完整发布合同及独立 OpenDSS 重算；随后对原生结果单独执行原有容量、能量、电压、电流、负荷受电、故障隔离、恢复可达和 P/Q 平衡门槛。它输出 `run.json`、`verification_native.json`，并保留原有 `verification.json` 和 `recomputed_physics.json` 作为独立 OpenDSS 验收。OpenDSS 重算结果不会作为原生物理输入。完整运行通过后，可执行证据篡改负例；各负例在独立副本中保留失败产物和拒绝原因：

```bash
python3 sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts/test_native.py \
  --results sparrowzz/dss/strategies/ieee123_restoration_aoe/results_native_20261211 \
  --output sparrowzz/dss/strategies/ieee123_restoration_aoe/results_native_negative_20261211 \
  --tensoreval-bin target/psa-full-regression-cache-20261204/release/tensoreval
```

每个证据副本都复制正式身份及源码快照，并先证明未篡改时仍正式通过，再按具体拒绝原因及指定失败门槛核对负例，避免缺少身份造成假绿。负例包括篡改命令、实际端口、量测缺失、不安全电压和超容量参考源；指定可执行文件时，再用真实原生快照将 dg2 无功增加 1 kvar，检查其实际功率同量变化，并确认覆盖真实 AOE 命令会被完整验收拒绝。

原安全门槛保持不变：电压 0.95–1.05 pu、线路 400 A、资源 P/Q/S 容量允许误差 1e-4、PV 固定功率误差 1e-3 kW、P/Q 平衡误差小于 0.001 kW/kvar、恢复负荷误差小于 0.01 kW，并要求协同恢复价值与一级负荷组数严格增加。另设跨引擎绝对误差预算：节点电压 1e-4 pu、线路电流 0.05 A、资源功率与网损 0.02 kW/kvar；这些是两个求解引擎之间的比较限值，不替代原安全门槛。

## 静态模型与命令执行

冻结的 [inputs/scenario.json](inputs/scenario.json)、[inputs/frozen.json](inputs/frozen.json)、`source/` 和 AOE 数学保持原样。[generate_native.py](scripts/generate_native.py) 仅离线生成 `native/`：按原顺序展开源 DSS、停用 regcontrol/capacitor、将原负荷设为 model=1、将 sw7 端点固定为 300，并添加冻结的 paper72 负荷。这些步骤与原 `network.initialize()` 一致。物理模型保留真实调压器母线和 4.16/0.48 kV 变压器，不把 MILP 的规范化母线名合并到 PSA 物理网络。

候选电压源和 PQ 发电机在基准表中保留，运行时资源启停与参考命令决定互斥启停。所有线路、变压器、负荷组、资源和上级源的实际端口均由发布命令绑定。非参考资源的 P/Q 由 kW/kvar 换算为各相 W/var。参考资源采用原来相同的有限小阻抗 Vsource，计划 P/Q 不强制写成固定注入；其实际平衡功率由原生潮流反算，并按原资源容量验收。`cmd_v*`、`cmd_f*`、`cmd_h*` 只保留为线性模型诊断。

离线重新生成需要 `OpenDSSDirect.py`，可使用环境中已有的 `/tmp/ieee123-oracle-deps`：

```bash
python3 sparrowzz/dss/strategies/ieee123_restoration_aoe/scripts/generate_native.py
```

生成器不运行优化或负荷潮流，不生成经济设点。`native/inventory.json` 保存逐设备负荷组和额定母线电压；`native/manifest.json` 保存生成物身份。原生结果中的逐相物理电压按冻结额定母线电压归一化，因此 480 V 侧与 4.16 kV 侧使用各自基准。

## 清理前正式原生验证记录

2026-12-11 使用冻结的 `target/tensoreval-native-migration-20261211` 完成验证，SHA256 为 `0fb33734e68339930babb42e513ffaf4ca130b59e8ef5cd6471ee9b2858776a7`；正常构建输出位置的默认可执行文件与该冻结文件 SHA256 相同。正式结果保存在 `results_native_validation_final_04/`，七项负例保存在 `results_native_negative_final_04/`。原生 CLI、完整独立验收、负例程序的实际退出码均为 0；薄启动器在正式运行前自动冻结了 36 个案例文件，验收确认内容不变。完整身份与运行前哈希见 `execution_identity.json` 和 `input_snapshot/`，实际退出码见 `validation_exit_codes.json`，日志见 `cli.log`、`verify.log`、`negatives.log`。较早的首版探测和正式目录保留，未覆盖旧证据。

| 原生 PSA 指标 | 独立供电 | 互联协同 |
|---|---:|---:|
| 加权恢复价值 | 631.0 | 860.7 |
| 恢复额定有功 | 690 kW | 770 kW |
| 交流有功损耗 | 1.036587784 kW | 2.811832339 kW |
| 最低/最高节点电压 | 0.992165224 / 1.001201810 pu | 0.978750279 / 1.002463496 pu |
| 最大线路电流 | 43.723977001 A | 77.427367903 A |
| 独立带电分量及参考源 | dg1 / dg4 / dg8 三分量 | dg1 单分量 |

全部 924 项原数学及独立 OpenDSS 检查、94 项原生安全及跨引擎检查和 260/258 条实际端口核对均通过。两模式合计最大的 OpenDSS 对标误差为电压 `5.15e-9 pu`、线路电流 `4.44e-7 A`、资源 P/Q `5.85e-6 kW/kvar`。真实设点负例将 dg2 无功增加 1 kvar，原生实际无功同量增加；完整验收随后按覆盖真实 AOE 命令拒绝该试验。

验证范围是本例两个冻结拓扑的准稳态恢复快照；未扩展故障集合、拓扑优化数学或动态频率/暂态模型，也未将逐母线 MILP 改为论文 MISDP。

## 历史结果

以下为迁移前 AOE/OpenDSS 运行记录，原结果目录及当时的冻结源码保留，不能据此声称本次原生运行通过：

| 指标 | 独立供电 | 互联协同 |
|---|---:|---:|
| 加权恢复价值 | 631.0 | 860.7 |
| 恢复一级/二级负荷组 | 6 / 3 | 8 / 6 |
| 恢复额定有功 | 690 kW | 770 kW |
| 交流有功损耗 | 1.0366 kW | 2.8118 kW |
| 最低/最高节点电压 | 0.99217 / 1.00120 pu | 0.97875 / 1.00246 pu |
| 最大线路电流 | 43.724 A | 77.427 A |

历史协同恢复价值增加 36.40%。旧桥接宿主和仅测试该宿主的命令测试已从当前源删除，Git 历史与原运行快照可追溯其原字节。当前入口为 `native/main.rss`，完整验收与负例分别使用 `scripts/verify_native.py` 和 `scripts/test_native.py`。离线 `scripts/build.py` 使用 [公共构造器](../../tools/aoe_build.py)，原 MILP CSV 与点表逐字保持不变。新运行会冻结当前源码集合；清理前的正式身份属于旧版本，不改写旧结果重新认证。
