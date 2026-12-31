# SparrowZz 软件产品、技术文档与仿真案例

SparrowZz 是[杭州极简物控科技有限公司](https://www.easiestiot.com/)的软件产品与技术品牌，面向微电网控制器、电力自动化及能源管理软件厂商，提供嵌入式控制运行时、电力系统计算引擎、工业通信及主配微一体化仿真验证的产品与技术资源。

[SparrowZz 网站](https://shufengdong.github.io/sparrowzz/) · [网站结构与维护](index/README.md)

## 选择阅读路径

| 您希望了解什么 | 阅读入口 |
| --- | --- |
| 产品功能、优势、客户价值及合作方式 | [软件产品总览](products/README.md) |
| 软件集成、模型、接口与工具选择 | [技术文档与案例导航](docs/README.md) |
| 主网、配网与微电网仿真 | [RSPower 输电网分析](rspower/README.md)、[仿真工具文档](dss/docs/README.md) |
| 控制策略验证、真实控制器接入 | [HIL 案例](dss/hil/README.md)、[HELICS 案例](dss/helics/README.md) |
| 数值程序及数学优化模型 | [RustScript 手册](rustscript/docs/RustScript手册.md)、[数学求解案例](math/README.md) |

## 产品体系

- [嵌入式控制运行时](products/control-runtime.md)
- [电力系统计算引擎](products/power-system-engine.md)
- [工业通信与数据接入组件](products/industrial-communication.md)
- [主配微一体化电网仿真与验证平台](products/simulation-validation.md)
- [核心板参考与半实物验证平台](products/reference-platform.md)

产品介绍描述面向客户的最终产品形态。实际工具、数据格式、执行条件、算法范围、案例结果及支持状态由技术文档与案例说明维护。

## 技术资源目录

| 目录 | 内容与职责 |
| --- | --- |
| [products/](products/README.md) | 产品功能、优势、客户价值、典型应用与交付方式 |
| [docs/](docs/README.md) | 跨模块技术导航、控制器集成、主配微仿真与参考平台技术配置 |
| [rspower/](rspower/README.md) | 输电网数据模型、潮流、状态估计、最优潮流算法、测试与性能基准 |
| [dss/](dss/README.md) | 配微网模型、RSS、仿真工具接口、AOE 策略及单网、HIL、HELICS 案例 |
| [math/](math/README.md) | LEQ、NEQ、NLP、MILP 数学模型与求解结果案例 |
| [rustscript/](rustscript/README.md) | 数值脚本语言、张量、稀疏矩阵与求值执行参考 |
| [data/](data/README.md) | 专项数据与报告资源 |
| [index/](index/README.md) | 网站展示与静态资源 |

## 从案例开始

以下命令在 `eig-rs` 仓库根目录运行，要求相应工具已安装。每次实验使用新的结果目录，各案例运行要求见其说明。

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_power_flow.rss
tensoreval --result-dir /tmp/dynamic-results \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
tensoreval-helics qsts hierarchical-run \
  --case sparrowzz/dss/helics/transmission_distribution_microgrid \
  --output /tmp/tdm-run
```

更多案例按需求和技术领域组织在[技术文档与案例导航](docs/README.md)。
