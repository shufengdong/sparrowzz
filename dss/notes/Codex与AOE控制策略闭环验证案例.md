# Codex 与 AOE 控制策略闭环验证案例

本案例为《适应新能源接入的配电网演化仿真技术》报告准备。重点是 Codex 如何根据 PSA 的运行反馈修订策略，电压效果作为验证证据。案例已经实际运行，保存了初始错误、三个策略版本、全部时序输出、动作审计与重放结果。

最终 V3 已转存至 [dss/strategies/ieee13_pv_voltage_control](../strategies/ieee13_pv_voltage_control/README.md)，包含可加载策略包、结果摘要与对比图。该目录已实际加载复验，与本案例冻结结果数值及动作等价；本页保留完整生成过程。

最终独立场景中，V1 的过压加权采样时间为 800 s、实际动作 10 次；V3 分别为 20 s、2 次。三个控制版本均未限发；V3 网损高于 V1，最低电压也更接近研究下限。这里没有把“运行结束”或“指标改善”等同于全部安全目标达成。

## 1. 角色与闭环

- 人：提出研究目标、控制对象和评价口径。
- Codex：在本次会话中读取项目文档与接口，生成 AOE 策略包，调用运行器，读取 CSV/JSON，定位问题，再修改策略。没有另一个隐藏的 Agent 服务。
- AOE：按策略模型读取量测、判断事件、提交动作，并参与 PSA 的控制调度。
- PSA：推进运行时钟、更新负荷、计算三相网络状态、处理控制延时，输出实际设备响应与动作审计。
- 复现脚本：重放冻结版本并核对结果，不调用语言模型，不重新生成策略。

```mermaid
flowchart LR
    A[人给定目标与约束] --> B[Codex 生成 AOE 策略包]
    B --> C[部署到 PSA 仿真运行时]
    C --> D[AOE 与电网运行闭环]
    D --> E[电气轨迹、动作审计、评价指标]
    E --> F[Codex 定位问题并修订策略]
    F --> B
```

这里的部署是加载到数字孪生仿真环境。Codex 在仿真外完成版本迭代；外部时步内的控制由 AOE 与 PSA 执行。PSA 提供本研究所需的数字孪生仿真环境，本案例没有建立与现场在线同步的数据链路。

## 2. 电气对象与可控范围

基础输入为仓库已有的 `psa/tests/bmopf/ieee13.json`。该 IEEE13 模型物化后有 16 个母线记录，包含电源及调压器连接节点，不能将记录数直接称为标准算例节点数发生变化。另有 11 条线路、15 个负荷对象、7 个变压器对象、2 个电容器、1 个开关和 1 个电压源。

案例改造：

1. 在母线 675 接入通用三相三桥臂 GFL 光伏逆变器，可用有功固定为 3 MW，整机视在容量为 3.6 MVA。
2. 将原始上游源电压幅值乘以 1.025，模拟上游电压偏高的研究条件；保留原始相角。
3. 保留网络不平衡结构及原模型设备；负荷有功、无功同时按给定倍率变化。不新增调压器、电容器或储能的自定义控制。
4. AOE 只修改该逆变器的整机无功设定；有功保持可用出力。容量边界由原设备模型约束，评价读取实际输出。
5. 使用 `TIME` 模式、10 s 外部步长，每个场景 120 步，共 20 min；每个新研究从同样初始状态开始。AOE 命令延时为 20 s。
6. 显式使用 `line_model="exact"`。本次没有生成新的 OpenDSS 参考，不能将结果称为新增对标证明。

相电压基准：上游 `SourceBus` 使用 115 kV 线电压对应的相电压；634 使用 480 V；其余节点使用 4.16 kV。评价覆盖全部相端子 1/2/3，排除接地端子。0.95～1.05 pu 是本案例研究区间，不代表特定并网标准认证。

## 3. 真实发生的生成过程

机器记录见 [events.jsonl](../strategies/ieee13_pv_voltage_control/experiment_archive/events.jsonl)，设计与实施步骤见 [实施记录](../strategies/ieee13_pv_voltage_control/experiment_archive/实施记录.md)。以下为对实际工具操作、结果与修改依据的整理，不是未公开内部推理的逐字记录。

### 步骤一：读取接口并准备运行器

Codex 阅读 AOE 指南、Agent 快速指南、公开 IBR 写控制测试和 IEEE13 输入，新建独立 Rust 示例。运行器只负责模型构造、策略加载及输出；不在程序内部隐藏修订策略的分支，也不硬编码改善后的结果。

构建准备曾遇到工具链版本不满足仓库要求、共享目标目录被占用，以及示例对 Polars/策略审计 API 的调用不匹配。按编译诊断修正后使用 Rust 1.99.0 正式构建成功。等待构建期间曾用核对依赖身份的缓存快速链接；最终三种场景、四种版本均使用正式 Cargo 构建的运行器重新执行。旧快速链接结果保存在 `calibration/initial_linked_development`，两种构建的末位损耗存在约 $10^{-9}$ W 差异，没有宣称逐字节相同。

### 步骤二：用基线检查案例是否成立

原始电压条件下最高电压约为 1.030911 pu，没有过压。Codex 没有把它描述为“成功治理”，而是保留这个校准结果，再将上游源幅值乘以 1.025，建立需要控制的工况。开发和第一组验证曲线在策略效果评估前登记。

另一次实际失败是 V1 测点使用 `bus_vmag` 的 `max` 相选择，运行时明确拒绝：`phase max is not valid for kind bus_vmag`。保留错误策略包 `strategies/v1_binding_error`，随后把 V1 改为明确的相 3 测量。最终重放也检查这个错误仍会被拒绝。

### 步骤三：生成并部署 V1

V1：只读取 675 的相 3；超过 1.05 pu 时请求吸收 900 kvar，否则退出；命令延时 20 s。

开发场景的实际反馈：

- 最高电压在 120 个时步中的 96 步出现在相 2，V1 的单相观测存在盲点。
- 低负荷阶段，900 kvar 投入使电压下降，原单阈值规则随后又退出，形成反复切换。
- 动作审计记录了 12 次实际动作；过压加权采样时间仍为 1080 s。

这一步展示了两个不同问题：测量选择是否覆盖控制目标，以及控制规则与电气响应相互作用后是否稳定。

### 步骤四：根据反馈生成 V2

Codex 增加三相电压测点，并读取逆变器实际总无功，以实际设备状态保持控制档位。任一相超过 1.048 pu 时请求吸收 350 kvar；已在吸收状态时，保持到三相均不高于 1.035 pu 才退出，延时仍为 20 s。

350 kvar 依据开发场景中试投 900 kvar 带来的约 0.0265 pu 电压变化选取，属于解释性参数修订，不是优化器求得的最优解。V2 在开发场景中动作降为 1 次，过压加权采样时间降为 20 s。

随后冻结 V2，首次运行第一组验证曲线。更轻负荷下最高电压仍有 1.054274 pu，过压加权采样时间为 200 s。这个反例说明：解决了观测盲点和反复切换，仍不代表调节量对其他工况足够。

### 步骤五：生成 V3，并重新划定独立验证边界

第一组验证已经影响后续策略，故从这里起只作为回归场景，不能继续称为 V3 的独立验证。Codex 先登记新的 `validation_final` 曲线，再生成 V3：

- 常规吸收档为 350 kvar。
- 已在吸收状态且任一相超过 1.049 pu 时，提升到 600 kvar。
- 实际无功用于保持档位；任一相仍高于 1.025 pu 时保持已生效的吸收状态，以避免负荷恢复时切换。
- 命令延时仍为 20 s，有功策略不变。

V3 在开发与回归场景复验后冻结，身份见 [frozen_strategy.json](../strategies/ieee13_pv_voltage_control/experiment_archive/frozen_strategy.json)。然后首次运行新的独立场景，保留它的结果，没有再据此调参。

### 步骤六：重放、核对并生成图件

对 3 个场景 × 4 个版本共 12 组研究重新执行，按时间、母线和相别键核对电压，按时间核对样本，并精确比较动作审计。初次按行号比较失败后，检查发现母线行顺序跨进程会变化，遂改成物理键对齐；为此增加了“重排行仍相同”和“数值外观的节点 ID 不得合并”的检查。

首次完整的 12 组数值重放及错误测点拒绝检查通过。当次仅 1/12 组原始文件逐字节一致，因此本案例主张物理键对齐后的数值一致，不主张文件字节或行序确定性。比较绝对容差为 $10^{-6}$，相对容差为 $10^{-10}$；动作审计精确比较。

## 4. 实际结果

### 开发场景：用于最初策略修订

| 版本 | 最低 / 最高电压（pu） | 过压加权采样时间（s） | 实际动作 | 限发（kWh） | 网损（kWh） |
|---|---:|---:|---:|---:|---:|
| 无自定义控制 | 0.980812 / 1.056601 | 1200 | 0 | 0.000 | 13.917901 |
| V1 | 0.980812 / 1.056601 | 1080 | 12 | 0.000 | 14.122176 |
| V2 | 0.970299 / 1.050019 | 20 | 1 | 0.000 | 14.998663 |
| V3 | 0.970299 / 1.050019 | 20 | 1 | 0.000 | 14.998663 |

![开发场景策略对比](../strategies/ieee13_pv_voltage_control/experiment_archive/figures/development.svg)

### 第一组验证：对 V2 独立，随后用于 V3 回归

| 版本 | 最低 / 最高电压（pu） | 过压加权采样时间（s） | 实际动作 | 限发（kWh） | 网损（kWh） |
|---|---:|---:|---:|---:|---:|
| 无自定义控制 | 0.987481 / 1.064715 | 1200 | 0 | 0.000 | 14.715421 |
| V1 | 0.987481 / 1.064715 | 1120 | 8 | 0.000 | 14.810184 |
| V2 | 0.979502 / 1.054274 | 200 | 1 | 0.000 | 15.469124 |
| V3 | 0.971920 / 1.054274 | 40 | 2 | 0.000 | 16.239049 |

![第一组验证与后续回归](../strategies/ieee13_pv_voltage_control/experiment_archive/figures/validation.svg)

### 最终独立验证：V3 冻结后首次运行

这里的独立指预登记工况在 V3 冻结后首次运行，没有用于本轮调参，不是第三方盲测。`run.json.role` 保留最初登记值，逐版本的实际评价角色以 [study_roles.json](../strategies/ieee13_pv_voltage_control/experiment_archive/evidence/study_roles.json) 为准：旧 validation 对 V2 为验证，对 V3 为回归。

| 版本 | 最低 / 最高电压（pu） | 过压加权采样时间（s） | 实际动作 | 限发（kWh） | 网损（kWh） |
|---|---:|---:|---:|---:|---:|
| 无自定义控制 | 0.974254 / 1.061247 | 900 | 0 | 0.000 | 14.567608 |
| V1 | 0.974254 / 1.061247 | 800 | 10 | 0.000 | 14.708036 |
| V2 | 0.963659 / 1.050768 | 220 | 1 | 0.000 | 15.604529 |
| V3 | 0.955931 / 1.050768 | 20 | 2 | 0.000 | 16.590518 |

![最终独立验证结果](../strategies/ieee13_pv_voltage_control/experiment_archive/figures/validation_final.svg)

最终独立场景里，V3 相比 V1 的过压加权采样时间由 800 s 降至 20 s，动作由 10 次降至 2 次；网损增加约 1.882 kWh。V3 最低电压为 0.955931 pu，距离研究下限已较近。它改善了过压和切换，但消耗更多无功支撑并增加损耗，不能称为经济性全面更优。

## 5. 指标口径与结论边界

- “过压加权采样时间”是全网最高相电压超过 1.05 pu 的外部样本数乘以 10 s。它是离散采样指标，不是连续波形的精确越限时长。20 s 表示两个越限样本，不证明物理过程只越限 20 s。
- 每步输出是控制后的已提交状态。曲线在区间起点采样，结果标记区间终点；网损、光伏电量采用每步结果乘步长的矩形积分，包含首区间。不同策略口径一致。
- 首次采样在 10 s，20 s 延时命令最早在 30 s 执行。最终策略也有响应期越限样本；不能宣称全时段严格满足上限。
- “实际动作”来自 PSA 的 `control_actions`；设定变化次数是相邻外部样本 P/Q 接受设定的变化次数，不等于模型扫描、表达式请求或挂起命令数。本案例没有其他自主控制动作参与。
- 限发按可用 3 MW 与实际有功的正差积分，所有版本均为零。无功吸收取实际 Q 的负值正部积分；它不是结算费用。
- 评价包含电压、容量自洽、光伏电量、网损与动作；未给线路热稳定、保护配合或经济结算作全面验收，也未作 EMT、现场实时控制或最优性证明。
- 每个研究恢复相同初始状态；Agent 的跨轮迭代与 AOE 的单次时序运行状态是两层不同生命周期。只有最后一组场景对 V3 保持独立，场景数量有限。

## 6. 文件与复现

主要入口：

- [运行器](../../../psa/examples/codex_aoe_voltage_case.rs)。
- [开发场景](../strategies/ieee13_pv_voltage_control/experiment_archive/scenarios/development.json)、[第一组验证](../strategies/ieee13_pv_voltage_control/experiment_archive/scenarios/validation.json)、[最终独立验证](../strategies/ieee13_pv_voltage_control/experiment_archive/scenarios/validation_final.json)。
- [V1](../strategies/ieee13_pv_voltage_control/experiment_archive/strategies/v1/manifest.json)、[V2](../strategies/ieee13_pv_voltage_control/experiment_archive/strategies/v2/manifest.json)、[V3](../strategies/ieee13_pv_voltage_control/experiment_archive/strategies/v3/manifest.json)：每个包均有模型、点表与 SHA-256。
- [完整指标](../strategies/ieee13_pv_voltage_control/experiment_archive/evidence/comparison.json)、[重放验收](../strategies/ieee13_pv_voltage_control/experiment_archive/evidence/verification.json)、[构建环境](../strategies/ieee13_pv_voltage_control/experiment_archive/evidence/environment.json)、[构建日志](../strategies/ieee13_pv_voltage_control/experiment_archive/evidence/build.log)。
- [统计与重放脚本](../strategies/ieee13_pv_voltage_control/experiment_archive/reproduce.py)、[统计口径检查](../strategies/ieee13_pv_voltage_control/experiment_archive/test_analysis.py)、[Plotters 绘图程序](../strategies/ieee13_pv_voltage_control/experiment_archive/plots/src/main.rs)。

从 eig-rs 根目录，按本次实际 feature 集合构建：

```bash
cargo +1.99.0 build -p psa --offline --release --no-default-features \
  --features aoe-strategy,tsa,mumps --example codex_aoe_voltage_case \
  --target-dir target/psa-full-regression-cache-20261204
```

本次借用已有依赖缓存；其他环境可将 `--target-dir` 改为独立目录，并相应修改后面的运行器路径。首次获取依赖时需要去掉 `--offline`；本案例本身无需调用模型 API。

```bash
python3 sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive/reproduce.py \
  --runner target/psa-full-regression-cache-20261204/release/examples/codex_aoe_voltage_case \
  --output /tmp/codex-aoe-case-replay

python3 -m unittest discover \
  -s sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive -p test_analysis.py
```

重放目录需放在案例目录外，并且必须不存在或为空；重复运行请选择新目录，以免混合新旧证据。重放会核对冻结输入身份、按键对齐的轨迹、归档指标和运行元数据，运行全部 12 组研究、错误测点及非空目标拒绝反例，最后才输出 `verification.json`。普通重放只是执行冻结策略；若要展示新的 Codex 自主迭代，应另起研究、重新提出任务并保留新的版本与验证场景。

SVG 可直接插入 PPT；同目录还提供已渲染的 PNG。绘图程序使用独立 Cargo 包，重建命令如下；输入标签与 CSV 可按需要增加：

```bash
cargo +1.99.0 run --offline \
  --manifest-path sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive/plots/Cargo.toml \
  --target-dir target/codex-aoe-case-plots -- \
  /tmp/codex-aoe-final.svg \
  无自定义控制=sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive/results/validation_final/baseline/samples.csv \
  V1=sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive/results/validation_final/v1/samples.csv \
  V3=sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive/results/validation_final/v3/samples.csv
```

## 7. 独立审阅与补充验收

独立审阅者实际运行了 12 组重放和测点反例，并指出验收缺少冻结身份、归档指标核对及非空目录保护。随后补充相应检查，保留原始证据不重写，按版本另记场景评价角色。新增检查覆盖统计公式变化、场景身份变化及旧成功目录保护；最终 10 项统计与验收检查通过，12 组研究、测点拒绝和非空目标保护均通过；本次最终重放 0/12 组字节一致，按物理键比较通过。最终验收记录见 `evidence/verification.json`。初次重放的 1/12 字节一致是该次观察值，不是后续重放必须保持的比例。

## 8. 报告中的讲述重点

建议依次展示任务、V1 文件与部署、真实反馈、V2 修改、独立验证反例、V3 分级策略、最终结果及代价。先让听众看到 Codex 获得了哪些证据，再解释为什么要改策略，最后揭示结果。避免一开始就给最终优胜曲线，让关键的策略生成过程失去位置。

这个案例支持的结论是：PSA 与 AOE 提供了可执行、可观测、可反复检验的控制策略环境，Codex 能够在已有接口边界内完成基于证据的策略迭代。策略可靠程度取决于模型、目标和验证场景的覆盖，不能由 Agent 的解释文本代替运行证据。
