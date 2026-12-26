# 双馈线松耦合 RMS 联合仿真

从包含本目录的父目录运行。工具须提供 `native_helics`、`rms` 和 `data_control` 角色，自动管理本地 broker。输出目录应位于案例外。

```bash
tensoreval-helics cosim validate --case two_feeders
tensoreval-helics cosim run --case two_feeders --result-dir ../results/two_feeders
tensoreval-helics cosim replay --run-dir ../results/two_feeders
```

两个完整网络独立求解，同名的母线与线路以各自 federate 为前缀。第二个网络交换光储设备名称。原阶跃基线在第 1 拍对 A、B 分别施加 0.98、1.02 电源倍率，保持 100 个 5 ms 步和同时间迭代。记录器订阅两路电压、电流及光伏有功、无功。

`case.toml` 绑定进程身份与相对配置，`control.toml` 的 `[[timeline]]` 用完整发布键和按生效 tick 递增的点列描述分段常值。复数写成实部、虚部数组，标量写成浮点数。本例 `[federate].same_time = true` 要求迭代求解器在本拍接收并重算。修改文件后须同步更新 `manifest.json` 中的字节数与 SHA-256。

`run-report.json` 记录各进程和物理终点，`<角色名>.report.json` 提供各角色摘要，`recorder.recorder.json` 按发布 tick 保存带类型的通道值。控制器在 tick k 发布的电源倍率对应网侧同一拍。
