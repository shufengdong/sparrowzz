# IEEE13 光伏电压控制完整实验档案

本目录由原 `dss/notes/codex_aoe_voltage_case` 整体迁入，保存 AI Agent 生成、部署、评估与迭代控制策略的完整资料。正式使用的最终 V3 策略包位于 [案例目录](../README.md)。

## 资料索引

- [案例过程说明](Codex与AOE控制策略闭环验证案例.md)：实验设计、反馈及迭代依据。
- [原始任务](request.md)、[实施记录](实施记录.md)、[事件记录](events.jsonl)。
- `strategies/`：V1～V3 与错误测点绑定版本。
- `scenarios/`：开发、回归及最终独立验证场景。
- `calibration/`：初始校准与失败记录。
- `results/`：三种场景、四种策略，共12组原始结果。
- `evidence/`：输入身份、研究角色、指标、构建与复验记录。
- `figures/`：SVG与PNG图表；`plots/`：Plotters绘图源码。
- [统计程序](analyze.py)、[复现程序](reproduce.py)、[统计口径检查](test_analysis.py)。

## 迁移与复现

Git 仅保存本目录维护的策略、场景、程序与说明。以下提及的历史结果、校准、冻结身份、图表和自动证据只在本地保留，不随 Git 分发，见[生成物约定](../../../docs/documentation_maintenance.md#案例资源与生成物)。干净检出可按案例使用说明运行新场景；执行下面的完整历史对照命令前，必须另外准备历史 `results/`、`evidence/input_identity.json`、`frozen_v2.json` 和 `frozen_strategy.json`。

[档案迁移记录](../archive_migration.json)列出全部原始文件的迁移前后SHA-256。原始结果、日志和冻结记录保留原字节；其中旧路径表示历史运行位置，不作为当前运行入口。原实施记录中的“上级目录”也指迁移前位置，现请使用上面的案例过程说明链接。复现脚本仅调整工作区定位。

从eig-rs工作区根目录执行统计口径检查：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive \
  -p test_analysis.py
```

按 [案例使用说明](../README.md#当前原生入口)构建当前格式的运行器，再重放全部12组研究：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 \
  sparrowzz/dss/strategies/ieee13_pv_voltage_control/experiment_archive/reproduce.py \
  --runner target/psa-full-regression-cache-20261204/release/examples/codex_aoe_voltage_case \
  --output /tmp/ieee13-archive-replay
```

输出目录必须不存在或为空，且应位于档案目录以外。清单已采用`control_models`字段，需要重新构建支持该字段的运行器；历史二进制身份与历史数值结果仍按原记录保留。
