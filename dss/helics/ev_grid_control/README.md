# EV 充电协同

三个目录各自含完整网络、控制配置、记录器和文件清单。只需具备原生 HELICS、RMS 和 data_control 能力的 tensoreval-helics 发行工具及运行库。启动命令和各自的角色配置说明见 [unmanaged](unmanaged/README.md)、[managed](managed/README.md)、[voltage_dip](voltage_dip/README.md)。

| 变体 | 控制与核验 |
|---|---|
| unmanaged | 无并发上限，峰值 21.6 kW，逐车能量 0.018、0.012、0.010 kWh |
| managed | FIFO 分段限额，峰值至多 14.4 kW，第 300 至 599 拍至多 7.2 kW，逐车能量 0.018、0.006、0.002 kWh |
| voltage_dip | 与 managed 同策略，第 500 至 519 拍电源倍率为 0.85，最迟第 503 拍停充、第 523 拍恢复 |

[原充电事件](charge_events.csv)和[期望结果](expected.json)用于独立验收。正式运行只读取各变体自己的文件。每次仿真保留第 0 至 1000 拍，共 1001 个网侧观测。三相电压、线路电流、源端有功与无功、基荷状态、逐车实测功率与启停、控制器许可和车辆命令可从记录器逐拍复核。

案例借鉴 [Caldera Grid](https://github.com/idaholab/Caldera_Grid) 的角色分工，采用独立的合成网络和固定功率充电负荷。模型没有连续节点功率调节、电池温度或充电效率曲线。
