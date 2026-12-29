# 控制器集成与工业通信技术导航

[技术导航](README.md) · [嵌入式控制运行时产品](../products/control-runtime.md) · [工业通信产品](../products/industrial-communication.md)

本页说明控制运行时、数学模型、通信组件及外部仿真环境的技术分工。具体接口和支持范围以对应实现文档及实验配置为准。

## 控制运行时

| 模块 | 技术职责 | 阅读入口 |
| --- | --- | --- |
| PLCC | 控制进程、模型装载、调度、量测服务、历史记录、告警及主备管理 | [PLCC 运行时说明](../../plcc/README.md) |
| DPU | 现场协议通道、测点值、设值命令与设备反馈 | [DPU 模块与配置](../../dpu/) |
| AOE | 控制表达式、策略模型、量测触发与数值优化 | [AOE 策略指南](../dss/docs/aoe_custom_strategy.md)、[数学模型案例](../math/README.md) |
| MEMS | DataFrame、张量、脚本求值、流程模型及调度 | [MEMS 实现文档](../../mems/README.md)、[RustScript 手册](../rustscript/docs/RustScript手册.md) |
| PSA / RSPower | 电网模型、物理计算及网络相关控制方案评估 | [主配微计算技术](grid-simulation.md)、[RSPower](../rspower/README.md) |

实际集成可通过独立 PLCC 进程及其外部接口进行，也可在完整开发环境中选择 Rust 组件。产品愿景中的跨语言 SDK 与标准发行方式以对应交付合同为准。

## 策略开发与闭环验证

| 任务 | 技术参考 | 推荐案例 |
| --- | --- | --- |
| 编写优化目标与约束 | [数学求解](../math/README.md)、[RustScript](../rustscript/docs/RustScript手册.md) | [NLP](../math/nlp/README.md)、[MILP](../math/milp/README.md) |
| 在电网模型中执行控制策略 | [AOE 策略](../dss/docs/aoe_custom_strategy.md)、[原生工作流](../dss/docs/native_workflow_reference.md) | [本地策略案例](../dss/strategies/README.md) |
| 将策略委派给外部 PLCC | [HIL 完整脚本与输入合同](../dss/docs/hil-input-reference.md) | [RSS 同步控制](../dss/hil/rss_controller/README.md) |
| 使用 IEC104 验证微网控制器 | [HIL 工具](../dss/docs/tensoreval-hil.md)、[HIL 结果](../dss/docs/hil-result-reference.md) | [IEEE13](../dss/hil/plcc_ieee13_input_change/README.md)、[IEEE123](../dss/hil/plcc_ieee123/README.md) |

## 工业通信与设备接入

| 协议或功能 | 实现模块 | 技术或实验入口 |
| --- | --- | --- |
| Modbus RTU/TCP | `nio-modbus`、`dpu` | [协议模块及示例](../../nio-modbus/) |
| IEC 60870-5-104 | `nio-iec104`、`dpu` | [协议模块](../../nio-iec104/)、[文件闭环合同](../../psa-hil/docs/plcc-iec104.md) |
| IEC 61850 MMS | `nio-iec61850`、`dpu` | [MMS 客户端传输约定](../../docs/iec61850c-transport.md)、[设备测试环境](../../nio-iec61850/docs/test-env.md) |
| MQTT | `nio-mqtt`、`plcc` | [协议模块](../../nio-mqtt/)、[PLCC 运行时](../../plcc/README.md) |
| OPC UA | `nio-opcua`、`dpu` | [协议模块及示例](../../nio-opcua/) |
| DL/T 645 | `nio-dlt645`、`dpu` | [协议模块及示例](../../nio-dlt645/) |
| EtherCAT | `nio-ethercat`、`psa-hil` | [冻结配置及 I/O 合同](../../psa-hil/docs/ethercat_config_v1.md)、[参考平台](reference-platform.md) |
| 串口及请求响应 | `nio-serial`、`nio-reqresp` | [串口模块](../../nio-serial/)、[请求响应传输](../../nio-reqresp/README.md) |

设备接入依据协议、设备角色和控制点定义冻结通道映射，核对量测单位、方向、数据类型、时间及命令反馈。真实网络协议闭环以案例中的 PLCC 配置、HIL 配置和点表为参照；通信异常与设备响应可使用[标准异常场景](../dss/hil/communication/README.md)验证。

含上级 `eig-rs` 模块路径的链接供完整工作区内的开发者查阅实现、构建参数及维护合同。独立 Sparrowzz 资源库内的策略模型、仿真输入参考、数学案例及 HIL 配置可直接阅读，并使用对应外部工具执行案例。
