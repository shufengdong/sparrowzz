# IEEE13 光伏电压控制策略

本目录保存 AI Agent 根据 ZJUDSS 仿真反馈生成并验证的最终 V3 AOE 策略及完整实验档案。`points.csv`、`model.csv` 与案例中冻结的 V3 逐字节一致；当前 `manifest.json` 的模型列表已统一改为 `control_models`。
字段更名会改变清单字节及其 SHA-256，已有复验记录的清单引用已同步更新；更名前后的文件身份见
本地 `dss/aoe_case_format_migration.json`。这次格式迁移没有重新执行历史数值仿真。

Git 保留维护的策略、场景、程序及说明；运行结果、迁移记录、验证图表和冻结证据只在本地保留，见[生成物约定](../../docs/generated_artifacts.md)。本文的验证数据来自历史实验；指向生成物的链接需要本地资料。干净检出可以运行新的仿真，完整历史对照另需历史结果与身份记录。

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

## 使用

从 eig-rs 工作区根目录，使用案例运行器加载本目录：

```bash
cargo +1.99.0 build -p psa --offline --release --no-default-features \
  --features aoe-strategy,tsa,mumps --example codex_aoe_voltage_case \
  --target-dir target/psa-full-regression-cache-20261204

target/psa-full-regression-cache-20261204/release/examples/codex_aoe_voltage_case \
  sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive/scenarios/validation_final.json \
  sparrowzz/dss/strategies/ieee13_pv_voltage_control \
  /tmp/ieee13-pv-voltage-control-result
```

输出目录必须不存在或为空。首次获取依赖时可去掉 `--offline`；更换构建目录时相应调整可执行文件路径。

通过 RSDss 使用时，策略来源目录同样指定本目录，并提供与本案例匹配的网络及运行配置；该策略包本身不包含整个网络。接口说明见 [AOE 自定义策略指南](../../docs/aoe_custom_strategy.md)。
