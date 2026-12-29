# 主配微一体化仿真技术导航

[技术导航](README.md) · [电网仿真产品](../products/simulation-validation.md) · [电力计算引擎产品](../products/power-system-engine.md)

主网平衡交流模型与配电网、微电网三相模型采用各自适合的计算方法。仿真工具通过明确的接口物理量、时间轴和运行配置组织独立研究及联合仿真。

## 模型、算法与执行入口

| 研究类型 | 计算核心 | 数据入口及技术资料 |
| --- | --- | --- |
| 输电网 PF、OPF、状态估计算法 | RSPower | [RSPower 算法及运行入口](../rspower/README.md)，TSA 公开会话提供 PF、OPF 与时序研究；状态估计另见算法脚本 |
| 输电网时序及周期 OPF | PSA TSA、RSPower | [输电网时序与 DataFrame 合同](../../psa/docs/rspower_transmission_timeseries.md) |
| 独立配微网、三相设备与控制 | PSA DSA、AOE | [DSA 函数](../dss/docs/dsa_function_reference.md)、[TensorEval](../dss/docs/tensoreval.md) |
| 主配协同 | PSA TD、TSA、DSA | [主配机器合同](../../psa/schemas/td/v1/README.md)、[IEEE118／123 案例](../dss/helics/td_tsa_dsa/README.md) |
| 配微与主配微联合 QSTS | TensorEval-HELICS | [HELICS 指南](../dss/docs/tensoreval-helics.md)、[输入](../dss/docs/helics-input-reference.md)、[结果](../dss/docs/helics-result-reference.md) |
| 外部控制器及策略闭环 | TensorEval-HIL | [HIL 指南](../dss/docs/tensoreval-hil.md)、[控制器集成](controller-integration.md)、[参考平台](reference-platform.md) |

## 主配微边界与时间组织

在主配接口中，主网使用平衡交流电压作为配网边界的来源，经声明的变比和相角处理生成三相电压。馈线功率转换为主网接口负荷，按照案例规范组合背景负荷。配微接口使用 PCC 三相电压与有功、无功进行耦合，基准电压、功率方向、单位、接口损耗和连接母线由模型与案例显式定义。

现有主配案例使用跨步显式交换，主配微层级案例在主配边界使用跨步交换、在配微边界使用同一时点固定点迭代。主网周期 OPF、配微 QSTS、RMS 事件推进及设备控制分别遵循对应工具声明的时间合同。

输入格式、接口相量、固定点收敛、结果主键、时间同步与失败条件由[主配协同合同](../../psa/schemas/td/v1/README.md)、[层级 QSTS 合同](../../psa-helics/docs/hierarchical-qsts.md)及[HELICS 输入参考](../dss/docs/helics-input-reference.md)维护。上级 `eig-rs` 模块链接用于完整工作区的开发集成。

## 参考案例路线

| 案例 | 研究重点 | 运行入口 |
| --- | --- | --- |
| [IEEE30 主网](../rspower/examples/runpf_case30.txt) | RSPower 交流潮流 | TensorEval 数值脚本模式 |
| [IEEE13 配网](../dss/basic/ieee13_power_flow.rss) | 三相潮流 | `tensoreval --df` |
| [IEEE34 加一个微网](../dss/helics/ieee34_one_microgrid/README.md) | 配微 PCC 耦合 | `tensoreval-helics cosim run` |
| [IEEE34 加三个微网](../dss/helics/ieee34_three_microgrids/README.md) | 多微网协同 | `tensoreval-helics cosim run` |
| [IEEE118／IEEE123](../dss/helics/td_tsa_dsa/README.md) | 主网周期 OPF、配网时序与跨步协同 | `tensoreval-helics qsts td-run` |
| [IEEE118／IEEE34／ISource](../dss/helics/transmission_distribution_microgrid/README.md) | 三层模型及联合 QSTS | `tensoreval-helics qsts hierarchical-run` |
| [IEEE123 微网双 AOE](../dss/hil/plcc_ieee123/README.md) | 外部控制器通信与策略比较 | `tensoreval-hil controller` 和 `plcc` |

各案例说明、[HELICS 原生清单](../dss/helics/examples.json)与[仿真案例验收规则](../dss/docs/example_acceptance.md)定义实际运行命令、适用范围、参考数据和验收要求。外部实物依据实际协议和实验接口接入。
