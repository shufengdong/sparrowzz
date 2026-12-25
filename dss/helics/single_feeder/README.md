# 单馈线 RMS 联合仿真

从包含本目录的父目录运行。工具须提供 `native_helics`、`rms` 和 `data_control` 角色，自动管理本地 broker。输出目录应位于案例外。

```bash
tensoreval-helics cosim validate --case single_feeder
tensoreval-helics cosim run --case single_feeder --result-dir ../results/single_feeder
tensoreval-helics cosim replay --run-dir ../results/single_feeder
```

保留原 12.47 kV 三相网络与 100 个 10 ms 步。原配置的可选连续输入由独立进程发布额定倍率，离散命令路由保持可选。原模型以 10 ms 单次积分会在第 10 拍失败，故显式声明 `time_mode = { fixed_substeps = 2 }`，每次通信间隔由两个 5 ms 数值子步推进，仍只提交一次。记录器检查边界电压、电流及光储功率。

`case.toml` 绑定进程身份与相对配置，`control.toml` 的 `[[timeline]]` 用完整发布键和按生效 tick 递增的点列描述分段常值。复数写成实部、虚部数组，标量写成浮点数。第 0 拍从模型初始化，第 1 拍起使用前一拍发布的值。修改文件后须同步更新 `manifest.json` 中的字节数与 SHA-256。

`run-report.json` 记录各进程和物理终点，`<角色名>.report.json` 提供各角色摘要，`recorder.recorder.json` 按发布 tick 保存带类型的通道值。控制器在 tick k 发布的电源倍率对应网侧 tick k+1。
