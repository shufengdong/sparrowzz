# IEEE13 光伏电压控制策略

当前案例按运行成功与有效输出验收，OpenDSS 独立对标工具及下述既有数值作为可选研究和历史记录；详见[案例验收规则](../../docs/example_acceptance.md)。

本目录保存 AI Agent 根据 ZJUDSS 仿真反馈生成并验证的最终 V3 AOE 策略及完整实验档案。`points.csv`、`model.csv` 与案例中冻结的 V3 逐字节一致；当前 `manifest.json` 的模型列表已统一改为 `control_models`。
字段更名会改变清单字节及其 SHA-256，已有复验记录的清单引用已同步更新。这次格式迁移没有重新执行历史数值仿真。

Git 保留维护的策略、场景、程序、说明及文档引用的 SVG；原始运行结果、迁移记录和冻结证据只在本地保留，见[生成物约定](../../docs/generated_artifacts.md)。本文的验证数据来自历史实验；原始结果及身份记录的链接需要本地资料。干净检出可以运行新的仿真，完整历史对照另需历史结果与身份记录。

生成、部署、评估及两次修订的完整记录见 [案例过程](experiment_archive/Codex与AOE控制策略闭环验证案例.md)。V1～V3、校准与失败记录、全部场景和原始验证结果已集中迁入 [完整实验档案](experiment_archive/README.md)。迁移文件身份与检查结果见 [档案迁移记录](archive_migration.json)。

## 控制对象与策略

- 唯一控制对象：母线 675 的通用三相 GFL 光伏逆变器 `Ibr.pv675`。
- 量测：675 三相相电压，以及逆变器实际总无功。
- 动作：整机无功设定 `ibr_q_cmd`；负值为吸收无功，不改写有功。
- 基础档：任一相电压高于 1.048 pu 时请求吸收 350 kvar。
- 第二档：已在吸收状态且任一相高于 1.049 pu 时，提升至 600 kvar。
- 保持与退出：依据实际无功保持已投入档位；任一相仍高于 1.025 pu 时保持吸收状态。
- 命令延时：20 s。

阈值在模型中转换为伏特，基准为 4.16 kV 线电压对应的相电压。适用于本案例的设备身份、端子和单位约定；改变网络、设备或电压等级后需要重新验证。

## 验证工况与结果

IEEE13 改造馈线，675 接入 3 MW 光伏，逆变器容量 3.6 MVA，原始上游源幅值乘以 1.025。光伏可用出力固定，负荷有功、无功按曲线变化。采用精确线路模型、`TIME` 模式、10 s 外部步长，共 120 步。

最终预登记保留工况的 V3 结果：

| 指标 | 数值 |
|---|---:|
| 最低 / 最高相电压 | 0.955931 / 1.050768 pu |
| 过压加权采样时间 | 20 s |
| 实际动作 | 2 次 |
| 光伏限发电量 | 0 kWh |
| 网损 | 16.590518 kWh |

20 s 是两个越限样本乘以 10 s，不是连续波形的精确越限时长。策略仍有响应期越限，网损较 V1 增加，最低电压也更接近研究下限。本案例不作全时段严格满足电压上限或最优控制的声明。

本目录转存后已实际重新加载策略，确认逐时数值、按物理键对齐的逐相电压与原冻结结果一致，动作审计精确相同。见 [迁移复验记录](validation_summary.json) 与 [最终对比图](validation.svg)。

## 文件

- [topology.svg](topology.svg)：原生矢量 IEEE13 馈线拓扑，标明调压器、变压器、闭合开关及 675 节点光伏；不含嵌入位图。
- [experiment_archive/](experiment_archive/README.md)：完整实验档案、复现脚本和历史证据。
- `archive_migration.json`：档案迁移前后文件身份及核验记录。
- `manifest.json`：AOE 包格式、政策版本、模型与点表 SHA-256。
- `model.csv`：最终 V3 的事件和动作表达式。
- `points.csv`：三相量测、实际无功和可写无功设定的绑定。
- `validation_summary.json`：本目录实际加载复验的结果与身份。
- `validation.svg`：最终保留工况下各策略的对比图。

拓扑图根据 [IEEE 官方试验馈线资料](https://ewh.ieee.org/soc/pes/dsacom/testfeeders/testfeeders.pdf) 第 3 页单线图绘制，连接关系与 `psa/tests/bmopf/ieee13.json` 核对。实际模型有 16 个母线记录，图中展示 13 个标准节点，省略上游 `SourceBus`，缩并调压器辅助母线 `RG60` 和分布负荷等效点 `670`；省略负荷和电容器符号。图中 671—692 开关按本案例的闭合状态绘制。新增光伏位于 675，3 MW 固定可用有功、3.6 MVA 逆变器容量，仅控制无功。

![IEEE13 光伏无功控制案例拓扑](topology.svg)

## 当前原生入口

同一完整研究可通过 `tensoreval-hil --df --hil-config psa-hil/examples/rss_controller/ieee13.toml sparrowzz/dss/strategies/ieee13_pv_voltage_control/native/main.rss`
在外部 PLCC 执行 AOE；物理求解与后处理继续沿用原 RSS。独立 HIL 配置只描述控制器与通信，
命令、后端和真实运行记录见 [HIL 使用说明](../../docs/hil.md)及 [完整 RSS 控制器案例](../../../../psa-hil/examples/rss_controller/README.md)。

当前入口为 [`native/main.rss`](native/main.rss)，从 eig-rs 根目录由 `tensoreval` 直接执行。网络来自原 Rust 案例的 `psa/tests/bmopf/ieee13.json`，离线只将源幅值乘以 1.025，并新增同参数的 675 三相通用 GFL 光伏。`native/load_shape.csv` 逐项投影原 `validation_final.json`；V3 模型、点表与 20 s 命令延时保持原样。运行使用精确线路模型、`DUTY` / `TIME`、10 s 外部步长、120 步，并通过 `result_steps="all"` 导出全部时步。

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy --bin tensoreval

target/release/tensoreval --dataframe \
  sparrowzz/dss/strategies/ieee13_pv_voltage_control/native/main.rss \
  --result-dir /tmp/ieee13-native-direct
```

检出后可直接运行，不需要先执行 Python。`import_bmopf` 会附加 PV 默认字段，RSS 显式选取原运行器使用的八列 IBR 数据，避免改变通用 PQ 模型。负荷扰动、AOE 扫描、候选值、队列延时、命令应用和交流潮流均在原生进程内执行；Python 只用于离线生成、运行身份检查及事后独立验收，不参与控制。

正式取证使用薄启动脚本，运行目录必须不存在。脚本在原生 CLI 前后检查实际二进制及输入 SHA-256，并保存输入副本；不会把历史仿真结果用作运行输入：

```bash
CASE=sparrowzz/dss/strategies/ieee13_pv_voltage_control
bash "$CASE/run_native.sh" target/release/tensoreval "$CASE/results_native_validation_final"
```

主要输出为 `native_bus_phase.csv`、`native_ibr_state.csv`、`native_load_state.csv`、`native_summary.csv` 及 `native_strategy_*.csv`，包括全部时步的母线相、逆变器逐相设备状态、负荷请求、求解与动作审计。运行清单 `native_run_manifest.json` 冻结实际可执行文件、输入和原生产物身份，`input_snapshot/` 保存本轮输入副本。所有 `results_native_*/` 都是本地忽略的生成物。

## 独立验收

编译当前 Rust 例程作为本轮独立对照，再运行验收。对照结果由当前原运行器重新计算，验收不读取历史运行数据：

```bash
cargo build -p psa --release --no-default-features \
  --features aoe-strategy,tsa,mumps --example codex_aoe_voltage_case

CASE=sparrowzz/dss/strategies/ieee13_pv_voltage_control
python3 "$CASE/scripts/verify_native.py" "$CASE/results_native_validation_final" \
  --runner target/release/examples/codex_aoe_voltage_case \
  --reference "$CASE/results_native_reference_validation_final"
python3 "$CASE/scripts/test_native.py" "$CASE/results_native_validation_final" \
  --reference "$CASE/results_native_reference_validation_final"
```

验收按物理身份核对120步全部有效母线相电压、逐相 IBR 有功和无功、总设备命令、损耗、控制动作计数、15个负荷请求回读、完整动作审计与两次20 s延时命令。负例包括错误策略哈希、非法测点相别、非空输出目录拒绝及逐时相电压篡改。验收报告记录原生二进制与本轮独立运行器的真实身份。

2026-12-11 的当前原生入口验收已实际完成120步：4920条母线相电压、360条逆变器逐相状态、1800条负荷状态、240条电容状态及124条动作审计。与本轮重新运行的 Rust 例程相比，最大电压差为 $9.10\times10^{-13}$ V，动作审计逐字段一致；两次无功动作分别在30 s与270 s执行，均经历20 s延时。四项负例均按预期拒绝。该记录对应二进制 SHA-256 `3fa8bcd032935e71f8902fd976d0ac2d133f48fb7ba3810e516e63423aa9729e`，完整身份与报告保存在本地 `results_native_validation_final_20261211/`。上方历史实验表格继续保留原历史口径；当前入口验收以本轮原运行器重新计算的数据为准。

[`native/input_manifest.json`](native/input_manifest.json) 登记源网络及输入哈希；[`scripts/prepare_native.py`](scripts/prepare_native.py) 只在有意更新派生静态输入时离线执行。原始场景、最终策略或源网络发生变化时，应重新生成输入、运行完整验收，并检查实际物理结果。

旧 Rust 运行器及历史实验重放说明仍保留在 [实验档案](experiment_archive/README.md)。接口说明见 [AOE 自定义策略指南](../../docs/aoe_custom_strategy.md)。
