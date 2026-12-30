# 原案例专用示例入口归档

本文保留迁移前的第三版入口和历史结果口径。当前运行请见[案例入口](../../README.md)。

# IEEE123 光储微网双 AOE 协同控制案例

本案例面向电气工程同行和研究生，介绍两项内容：**怎样把三相不平衡网络、日前优化和真实 AOE 策略组成可审计仿真闭环；配电网与光储微网在并网和离网阶段怎样分配控制职责。**

完整理解两个模型可先读 [双AOE控制策略与流程图](../../docs/aoe-control-explained.md)，再读 [从场景理解运行效果](../../docs/scenario-control-effects.md)：前者说明MILP、三相纠偏、切复负荷和事务时序，后者结合正常日与扰动轨迹区分供电效果、经济收益及适用边界。

当前代码入口说明见 [第三版 AOE 与 PSA 通用事务驱动迁移](../../docs/aoe-driver-migration.md)：业务策略已迁入双CSV，执行分为初始化、提案、反馈、提交四阶段。**第三版12场景×2策略的24条完整日轨迹、电气验收及与第二版逐分钟等价性均已通过。** 证据见 第三版报告（本地生成文件 `dss/strategies/ieee123_microgrid_aoe/docs/results-report-v3.md`） 与 [迁移验收](../../results/v3/strategy-migration.json)。

一分钟真实控制解读（本地生成文件 `dss/strategies/ieee123_microgrid_aoe/docs/control-trace-walkthrough.md`） 逐轮展示08:30的14次试算，说明单相反送怎样触发纠偏，以及为什么SOC只提交一次。

电气背景可阅读 [详细技术介绍](../../docs/technical-guide.md)，日前数学可结合 [AOE 内 MILP 求解过程](../../docs/milp-walkthrough.md)，本轮过程和测试见 [迁移验证记录](../../experiments/aoe-migration/verification.md)。另有 [场景演化与失败记录](../../docs/history/scenario-evolution.md)、[原生物理点检](../../experiments/physics-probes.json) 与 [独立 OpenDSS 点检](../../experiments/native_spot_check.json)。

第三版 `results/v3` 共34,560个接受分钟工作点，逐相反送、储能逐相容量越限和关键负荷失电样本均为0；12次优化均由AOE的MILP动作完成，规则求解次数为0。与第二版相比，SOC、离散状态和尝试次数一致，功率最大差8e-8 kW。9个常规组合库存校正费用合计下降2.38%，其中5个改善、4个退化；最低带电相电压0.919137 pu，不作全天电压质量合格或经济性普遍占优的声明。既有 `results/v1`、`results/v2` 数值结果及 首版报告（本地生成文件 `dss/strategies/ieee123_microgrid_aoe/docs/history/results-report.md`）、第二版报告（本地生成文件 `dss/strategies/ieee123_microgrid_aoe/docs/history/results-report-v2.md`） 保留。

## 文件导航

| 位置 | 内容 |
|---|---|
| `docs/` | 当前技术介绍、AOE迁移说明、逐轮控制解读和第三版报告 |
| `docs/history/` | 前两版生成报告、历史审查与场景演化；已完成设计计划见[归档决策](../aoe-driver-migration.md#historical-plan-archive) |
| [scripts/](../../scripts/README.md) | 输入生成、批量运行、验收、绘图和报告工具及Python依赖 |
| `aoes/`、`points.json` | 两个AOE模型与案例点表 |
| `source/`、`templates/`、`scenarios/` | 电气来源、运行模板及多场景输入 |
| `results/v1`—`v3` | 各版原始数值结果、冻结输入与身份记录 |
| `experiments/`、`figures/` | 开发验证证据与生成图表 |

## 电气模型与两个控制模型

- 完整 IEEE123 馈线，`sw5` 在 97—197 之间定义微网边界，网络为 4.16 kV。
- 光伏 800 kW / 800 kVA、储能 800 kW / 800 kVA / 6000 kWh，均在 0.48 kV 侧，分别经 1 MVA 变压器接入 108、101。
- 24 小时，10:00—16:00 离网。日前计划每15分钟一段，物理步为1分钟；AOE在每步的明确阶段扫描，必要时同分钟重试。
- 并网经济调度：`aoes/grid.csv` 的 MILP 动作在 SyncAoe 中调用 HiGHS 求解96段计划；计划校验后由同一模型的分钟分支执行，并根据真实逐相 PCC 量测纠偏；每相均不得反送。
- 离网功率平衡：`aoes/island.csv` 协调光储和分级负荷，普通 A 相组先切、重要 B 相组后切，优先保持关键 C 相组；按裕度及 300 s 保持时间逐组恢复。
- 两个真实 `SyncAoe` 实例在每阶段均扫描，CSV门控使物理命令权限按模式互斥；恢复并网时离网模型也执行历史清理。日前求解仅在初始化触发，分钟重试不重新求解；求解墙钟耗时单列审计，不推进仿真时钟。

SyncAoe 同时支持显式启用 `SOLVE`、`NLSOLVE`、`SIMPLEMILP`、`MILP`、`NLP`；NLP 使用真实 IPOPT 并报告局部最优，失败或超时整轮回滚。接口与资源限制见 [同步求解器说明](../../../../../../eig-aoe/docs/sync-solvers.md)，独立 [NLP CSV](../../experiments/sync-solvers/sync-nlp.csv) 和 [真实采样测试](../../experiments/sync-solvers/sync_nonlinear.rs) 可用于教学。验证记录见 [核心及案例检查](../../experiments/sync-solvers/verification.md)。

## 案例拓扑图

[topology.svg](../../topology.svg) 为原生矢量图，左侧展示完整馈线，右侧放大 `sw5` 下游微网，标明光储接入变压器、低压母线、三类负荷及 `L107` / `L104` 切负荷端口。线条、节点和文字均为 SVG 元素，没有嵌入位图。

![IEEE123 完整馈线与光储微网局部拓扑](../../topology.svg)

图中保留来源模型的辅助母线与新增低压母线，共 134 个实际母线；136 个两端元件按 133 组连接绘制，同端点多相调压器按组表示。IEEE123 是馈线名称，不意味着派生模型恰有 123 个母线记录。原模型中的 `300_OPEN`、`94_OPEN` 是独立端点，不与 `300`、`94` 合并。图示并网连接，离网时断开 `sw5`；三类负荷的重要性是本案例指定的。该图不展示任何时刻的潮流结果。

[draw_topology.py](../../scripts/draw_topology.py) 从本目录冻结的 DSS 声明、负荷及母线坐标生成 SVG，核对所有连接、微网分区、光储接入位置和分相负荷额定值，并将输入 SHA-256 与连接清单写入 [topology-check.json](../../topology-check.json)。从 eig-rs 工作区根目录运行以下命令即可重新生成，不会改写仿真模型、策略或场景：

```bash
python3 sparrowzz/dss/strategies/ieee123_microgrid_aoe/scripts/draw_topology.py
```

上述相对路径以 eig-rs 工作区根目录为起点；也可使用脚本绝对路径。

## 复现

从 eig-rs 工作区根目录构建独立示例，不会构建 tensoreval：

```bash
cargo +1.99.0 build -p psa --release --no-default-features \
  --features aoe-strategy,tsa,mumps --example ieee123_microgrid_aoe \
  --target-dir target/psa-full-regression-cache-20261204
```

当前命令使用第三版代码和扩展场景；结果应保存到新的目录。Git 保存生成器和完整运行输入，包括脚本生成的电气模板、双 AOE、点表和场景，以及 README 和已入库说明引用的 SVG；原始运行结果、冻结副本、其他图表和自动报告在本地保留，见[生成物约定](../../../../docs/documentation_maintenance.md#案例资源与生成物)。文档引用的 SVG 检出后即可阅读，原始结果及自动报告链接需要本地产物；历史数字不表示本次检出已重新验证。

首次检出使用仓库中的运行输入即可，无须先执行生成器。只有明确需要重新派生时才运行 `prepare_inputs.py`；已有本地冻结资料时，应先保存其身份。单独重建双 AOE 可运行 `build_aoe_control.py`，旧入口 `build_milp_model.py` 也委托该生成器，不修改负荷、电价或光伏曲线。

```bash
CASE=sparrowzz/dss/strategies/ieee123_microgrid_aoe
BIN=target/psa-full-regression-cache-20261204/release/examples/ieee123_microgrid_aoe

# 核查仓库内完整运行输入的来源和场景身份。
python3 "$CASE/scripts/test_case.py"

# 运行一条完整日轨迹；输出目录必须为空或不存在。
"$BIN" "$CASE" "$CASE/scenarios/tou__normal.json" optimized /tmp/ieee123-one-run

# 批量运行12场景、两种调度；先冻结完整模型、输入、运行器和二进制副本。
python3 "$CASE/scripts/run_suite.py" "$BIN" /tmp/ieee123-suite --workers 3
python3 "$CASE/scripts/analyze_results.py" /tmp/ieee123-suite
python3 "$CASE/scripts/verify_milp_migration.py" /tmp/ieee123-suite
python3 "$CASE/scripts/verify_strategy_migration.py" /tmp/ieee123-suite
```

优化策略与规则对照共用同一安全 AOE 和物理模型。`optimized` 使用日前计划，`rule` 采用低价充电、高价放电的固定规则。两者都受逐相不反送和 SOC 约束；末段采用实际 SOC 修正，仍可能因不可倒送而无法耗掉规则策略多余库存。因此报告同时列出原始购电费、期末电量和同口径库存价值校正费用，不把原始费用差全部叫作优化收益。

绘图仅需额外安装 [绘图依赖](../../scripts/requirements-plot.txt)，求解器本身不依赖 Python：

```bash
python3 -m pip install -r "$CASE/scripts/requirements-plot.txt"
python3 "$CASE/scripts/plot_results.py" /tmp/ieee123-suite
```

## 结果文件怎样阅读

| 文件 | 含义 |
|---|---|
| `optimization-model.csv` | 本次实际执行的完整并网 AOE，含 MILP 目标、约束和变量边界 |
| `optimization-inputs.json` | 注入 MILP 的预测、电价、SOC与设备参数 |
| `optimization-audit.json` | MILP 动作、完整1152个输出、求解状态/目标/耗时及计划校验发布记录；规则基线求解列表为空 |
| `optimization-failure.json` | 第二版的求解或计划校验失败记录；第三版失败统一见 `driver-failure.json` |
| `plan.json` | 优化策略的96段计划及状态；规则基线不生成优化计划；不是实际运行轨迹 |
| `measurements.csv` | 1440个接受工作点的指令、实际光储功率、PCC逐相功率、SOC、负荷及电压范围 |
| `devices.csv` | 储能逐相 P/Q、光伏逐相 P、实际逐相负荷，用于独立容量验收 |
| `voltages.csv.gz` | 全部母线相的分钟电压；失电母线0值仍保留 |
| `aoe-audit.ndjson` | 每次扫描的命令，包括未被最终接受的试探；结合 `control_iterations` 筛选最后一轮 |
| `control-passes.ndjson.gz` | 第三版各阶段的实际事件、动作、求解及局部状态写入记录；单次直接运行时为未压缩ndjson |
| `mode-transitions.ndjson` | 初始化、离网与恢复并网的模式交接 |
| `summary.json` | 场景费用、电量、供电、边界和容量指标 |
| `failure.json` | 非零退出记录；失败不会被改成成功摘要 |
| `driver-failure.json` | 第三版驱动失败及当时已提交步数、SOC |
| `_inputs/identity.json` | 本轮实际使用的二进制、模型、场景、点表和源码逐文件 SHA-256 |
| `validation.json`、`comparison.csv` | 独立读取原始轨迹后的约束验收和经济比较 |

首轮开发与正式结果分开保存。所有“通过”均应限定为明确列出的控制、能量和供电验收项；电压是否满足某项供电标准需要另按研究要求判断。本案例会披露低于 0.95 pu 的样本，不宣称全天电压质量合格。

`devices.csv` 中 `pv_a_kw/pv_b_kw/pv_c_kw` 对应三条Delta线间功率支路，不是PCC对地导体功率，不能逐项相减。切复负荷的保持门槛按合格分钟样本计量，300 s对应5次连续扫描，不是连续波形的精确延时；实际动作时刻在结果报告中逐条列出。

## 已知模型范围

GFM 沿用 `psa_gfm_approx_v1`、`numerical_parity=false`，不计算频率动态或同步并网瞬态。每分钟独立原生快照，调压器被冻结，能量账本在通用驱动接受区间后，由设备适配器按实际储能端口功率及辅助消耗提交一次；这与来源 DSS execution-plan 的完整状态续算不同。原生 PV 投入/退出门槛均为20%，800 kVA设备的低出力请求可能实际为0。

案例专用 [points.json](../../points.json) 不是通用 PSA 策略绑定表，不能直接当作 `ds_qsts` 第34参数策略目录加载。第三版接入公开的 `psa::dsa::pf::aoe_snapshot` 设备适配式事务驱动；`SyncAoe` 执行CSV业务策略，适配器应用原生设备并独立验收。该新入口与既有表绑定入口能力不同，不表示旧入口自动支持原生PV/GFM写入，详见 [迁移说明](../../docs/aoe-driver-migration.md)。
