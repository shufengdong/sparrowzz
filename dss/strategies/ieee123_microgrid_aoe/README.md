# IEEE123 光储微网双 AOE 原生 RSDss 案例

当前案例按运行成功与有效输出验收，OpenDSS 独立对标工具及下述既有数值作为可选研究和历史记录；详见[案例验收规则](../../docs/example_acceptance.md)。

当前入口是 [`native/main.rss`](native/main.rss)：一次 `tensoreval` 进程调用通用 `ds_aoe_snapshot(inputs, spec)`，加载原来的 `aoes/grid.csv`、`aoes/island.csv`，继续使用 PSA 的 `AoeSnapshotDriver` 完成初始化、提案、反馈、提交。并离网、日前优化、规则对照和切复负荷均由原双 AOE 决定；Rust 公共函数不包含本案例设备名或策略分支。

[`native/cases/`](native/cases/) 保存12场景的分钟CSV和每场景两种策略的声明式配置。配置指定原电气模板、字段绑定、逐相物理读数、候选SOC、同时状态更新及最终硬约束。分钟求解沿用原生 Storage GFL/GFM 与 PV 门槛；SOC只在接受后提交一次。运行期间不调用案例专用 Rust 示例或 Python 业务计算。

本轮12场景×2策略的24条完整日轨迹已通过独立验收：34,560次唯一能量提交、43,815次真实物理试算，以及9,815,040个母线相电压样本均已与本次重新运行的原示例逐分钟核对。身份、数学、逐相安全与quota重试证据见[原生迁移验证](experiments/native-migration/verification.md)。

双模型与电气背景见[控制策略](docs/aoe-control-explained.md)、[技术说明](docs/technical-guide.md)、[日前数学](docs/milp-walkthrough.md)。此前专用示例入口、第三版数字和产物说明保存在[迁移前入口归档](docs/history/README-before-native.md)；旧 `results/v1`、`results/v2`、`results/v3` 保留原位。历史结果不代表本次检出已经通过原生迁移验证。

## 构建与运行

同一完整研究可通过 `tensoreval-hil --df --hil-config psa-hil/examples/rss_controller/ieee123.toml psa-hil/examples/rss_controller/ieee123.rss`
在外部 PLCC 执行 AOE；物理求解与后处理继续沿用原 RSS。独立 HIL 配置只描述控制器与通信，
命令、后端和真实运行记录见 [HIL 使用说明](../../docs/hil.md)及 [完整 RSS 控制器案例](../../../../psa-hil/examples/rss_controller/README.md)。

以下命令从 eig-rs 根目录执行。MUMPS用于不平衡完整网络的 Newton 求解：

```bash
cargo +1.99.0 build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy \
  --bin tensoreval --target-dir target/psa-full-regression-cache-20261204

CASE=sparrowzz/dss/strategies/ieee123_microgrid_aoe
BIN=target/psa-full-regression-cache-20261204/release/tensoreval

# 输出目录必须不存在。脚本冻结完整案例、核心源码、可执行文件及哈希，然后exec一次冻结的tensoreval。
"$CASE/native/run.sh" "$BIN" tou__normal optimized /tmp/ieee123-native-one

# 12场景×2策略，每次运行各自拥有独立的双AOE状态和能量事务。
"$CASE/native/run_suite.sh" "$BIN" /tmp/ieee123-native-suite 2
```

`run.sh` 不重建双AOE、不重新生成场景、不计算命令或SOC。直接使用仓库已展开的配置即可运行。只有修改离线配置映射时才运行 `python3 "$CASE/scripts/build_native_config.py"`；它读取原场景，展开与原 `optimizer::forecast_values` 一致的常量和96段初始化约束，不改写原模板、原CSV模型、点表或场景。

## 输出与独立验收

| 输出 | 内容 |
| --- | --- |
| `steps.csv` | 1440个接受步的输入与物理读数JSON、命令、提交前后状态、尝试次数 |
| `passes.csv` | 每个模型每个阶段的真实动作/事件/命令与模型、配置、点表哈希 |
| `solvers.csv` | 真实求解调用，优化只能初始化一次，规则必须为零 |
| `voltage.csv` | 每分钟全部母线相电压及按显式基准得到的标幺值 |
| `ports.csv` | 每轮候选字段绑定的请求与实际应用审计 |
| `initialization.csv` | 两模型初始化记录，保留MILP完整1152个变量供独立复算 |
| `_inputs/` | 本次冻结的完整案例、实际配置、输入、二进制与核心源码副本及哈希 |

每个候选都须满足真实模式/开合回读、关键母线逐个带电、PCC逐相不反送、储能逐相P/Q容量与SOC边界。初始化发布计划前同样由通用表达式独立检查96段功率平衡、充放电互斥、SOC递推、终值和完整目标；优化器状态为 optimal 不能替代这些校验。

迁移验收使用本次重新构建的原示例作为独立物理基准，并对完整12×2轨迹逐分钟检查。原示例只用于比较，当前运行入口不调用它：

```bash
# REFERENCE为本次从最新原示例生成的新目录；不要拿旧历史数字冒充本次基准。
python3 "$CASE/scripts/verify_native_migration.py" /tmp/ieee123-native-suite "$REFERENCE"
```

验收器先检查三份冻结清单、基准identity/execution、实际输入CSV与原场景/接受值的链接、每次扫描的模型/配置/点表哈希，再独立读取六张原生输出表，对比原示例的全部分钟功率、逐相P/Q、SOC、离散状态、尝试次数和全部母线相电压；另行复算每轮真实端口的候选能量、日前数学、双AOE阶段与唯一提交。输出 `native-migration.json`；少于24条轨迹时只属于局部点检。

## 电气模型与两个控制模型

- 完整 IEEE123 馈线，`sw5` 在 97—197 之间定义微网边界，网络为 4.16 kV。
- 光伏 800 kW / 800 kVA、储能 800 kW / 800 kVA / 6000 kWh，均在 0.48 kV 侧，分别经 1 MVA 变压器接入 108、101。
- 24 小时，10:00—16:00 离网。日前计划每15分钟一段，物理步为1分钟；AOE在每步的明确阶段扫描，必要时同分钟重试。
- 并网经济调度：`aoes/grid.csv` 的 MILP 动作在 SyncAoe 中调用 HiGHS 求解96段计划；计划校验后由同一模型的分钟分支执行，并根据真实逐相 PCC 量测纠偏；每相均不得反送。
- 离网功率平衡：`aoes/island.csv` 协调光储和分级负荷，普通 A 相组先切、重要 B 相组后切，优先保持关键 C 相组；按裕度及 300 s 保持时间逐组恢复。
- 两个真实 `SyncAoe` 实例在每阶段均扫描，CSV门控使物理命令权限按模式互斥；恢复并网时离网模型也执行历史清理。日前求解仅在初始化触发，分钟重试不重新求解；求解墙钟耗时单列审计，不推进仿真时钟。

SyncAoe 同时支持显式启用 `SOLVE`、`NLSOLVE`、`SIMPLEMILP`、`MILP`、`NLP`；NLP 使用真实 IPOPT 并报告局部最优，失败或超时整轮回滚。接口与资源限制见 [同步求解器说明](../../../../eig-aoe/docs/sync-solvers.md)，独立 [NLP CSV](experiments/sync-solvers/sync-nlp.csv) 和 [真实采样测试](experiments/sync-solvers/sync_nonlinear.rs) 可用于教学。验证记录见 [核心及案例检查](experiments/sync-solvers/verification.md)。

## 案例拓扑图

[topology.svg](topology.svg) 为原生矢量图，左侧展示完整馈线，右侧放大 `sw5` 下游微网，标明光储接入变压器、低压母线、三类负荷及 `L107` / `L104` 切负荷端口。线条、节点和文字均为 SVG 元素，没有嵌入位图。

![IEEE123 完整馈线与光储微网局部拓扑](topology.svg)

图中保留来源模型的辅助母线与新增低压母线，共 134 个实际母线；136 个两端元件按 133 组连接绘制，同端点多相调压器按组表示。IEEE123 是馈线名称，不意味着派生模型恰有 123 个母线记录。原模型中的 `300_OPEN`、`94_OPEN` 是独立端点，不与 `300`、`94` 合并。图示并网连接，离网时断开 `sw5`；三类负荷的重要性是本案例指定的。该图不展示任何时刻的潮流结果。

[draw_topology.py](scripts/draw_topology.py) 从本目录冻结的 DSS 声明、负荷及母线坐标生成 SVG，核对所有连接、微网分区、光储接入位置和分相负荷额定值，并将输入 SHA-256 与连接清单写入 [topology-check.json](topology-check.json)。从 eig-rs 工作区根目录运行以下命令即可重新生成，不会改写仿真模型、策略或场景：

```bash
python3 sparrowzz/dss/strategies/ieee123_microgrid_aoe/scripts/draw_topology.py
```

上述相对路径以 eig-rs 工作区根目录为起点；也可使用脚本绝对路径。

## 模型边界

每分钟是独立的原生快照，调压器保留原物理tap与元数据并由配置冻结自动动作。GFM采用 `psa_gfm_approx_v1`、`numerical_parity=false`，不计算频率动态或同步并网瞬态。原生PV投入/退出门槛为20%，800kVA设备的低出力请求可能实际为0；不能用请求功率替换实际功率。

储能GFL逐相P/Q沿用原示例的导体端口回算，GFM沿用原生逐电气支路结果；Delta接线下两者的逐相口径不同。PV逐相功率也是Delta线间支路量，不能与PCC对地导体功率逐项相减。边界损耗使用微网PCC、实际光储端口及实际负荷核算，不混入上游完整馈线损耗。电压质量、动态稳定性与经济优势需另按研究要求判断，不由上述安全验收推断。

切复负荷的300秒保持门槛按五个连续合格分钟样本计量。原生配置点表由当前快照函数解析，不是 `ds_qsts` 传统策略目录；两个入口不能互换。
