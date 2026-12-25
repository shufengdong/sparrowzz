# EV 充电协同 · voltage_dip

从包含本目录的父目录运行。工具须提供 `native_helics`、`rms` 和 `data_control` 角色，自动管理本地 broker。输出目录应位于案例外。

```bash
tensoreval-helics cosim validate --case voltage_dip
tensoreval-helics cosim run --case voltage_dip --result-dir ../results/ev_grid_control_voltage_dip
tensoreval-helics cosim replay --run-dir ../results/ev_grid_control_voltage_dip
```

三相 480 V、60 Hz 网络包含 20 kW/5 kvar 基荷、三台分别启停的 7.2 kW Load 和 IDLING Storage 动态锚点。原 1 kW 光伏锚点在该强源模型上长时间推进不收敛，空闲储能保留动态准入且不向车辆供电。

`[charging]` 将网侧、控制器和车辆模型绑定到对应角色，给出观测母线、线电压基准和逐车事件。事件区间含到达、不含离站，电量按网侧实测有功左端积分。可选 `capacity` 按生效拍限制同时充电数，`guard` 控制欠压停充与恢复。许可和命令各需一拍，控制进程在 1000 个 10 ms 物理步后再排空 3 拍。最终能量及峰值见 `ev-model.report.json`，最低标幺电压见 `ev-controller.report.json`。

`case.toml` 绑定进程身份与相对配置，`control.toml` 的 `[[timeline]]` 用完整发布键和按生效 tick 递增的点列描述分段常值。复数写成实部、虚部数组，标量写成浮点数。第 0 拍从模型初始化，第 1 拍起使用前一拍发布的值。修改文件后须同步更新 `manifest.json` 中的字节数与 SHA-256。

`run-report.json` 记录各进程和物理终点，`<角色名>.report.json` 提供各角色摘要，`recorder.recorder.json` 按发布 tick 保存带类型的通道值。控制器在 tick k 发布的电源倍率对应网侧 tick k+1。
