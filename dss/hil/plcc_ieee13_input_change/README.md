# IEEE13 输入变化触发的 IEC104 闭环

本案例目录包含全部网络、曲线、AOE、测点和通道输入，可以整体复制到任意目录。
运行只需要含 `plcc-iec104` 的 `tensoreval-hil` 和含内置 MQTT（`with_mqttd`）的 `plcc`。
无需 Cargo、Python、原仓库目录或输入生成步骤。

## 运行

终端一进入本目录执行：

```bash
tensoreval-hil controller --config hil.toml --out /tmp/hil-ieee13-run
```

终端二进入同一目录执行：

```bash
EIG_CONFIG_PATH="$PWD/plcc.conf" plcc
```

宿主等待身份 `plcc-pv-675`，下发 AOE 81003、原生测点及 IEC104 通道并 reset，再执行物理研究。
默认运行 120 步，每步 10 秒；需要显式短程检查时可加 `--max-steps N`，结果记为 `partial`。
输出目录须不存在或为空。HIL 退出后由运行者停止 PLCC；其运行数据位于本目录 `plcc-runtime/`。

## 输入与结果

`hil.toml` 描述连接、控制器分配及物理文件绑定；`native/study.json` 保留 DUTY/TIME、120 步、
10 秒步长、exact 线路模型和原求解参数。网络和曲线位于 `native/`，IBR 字段与初值由配置声明。
`model.csv` 保留输入变化触发模型；`physical_points.csv` 保留无功命令的 20 秒仿真延时。
`points.csv` 与 `transports/iec104c-pv675.csv` 是原生测点和通道输入，PLCC 内置 MQTT 不需要第三个服务进程。

运行生成 `run.log`、`run.json` 和物理 CSV。状态 `completed` 表示完成配置时域，结果正确性仍需
结合实际物理输出判断。`source.json`、`derivation.json`、`manifest.json` 和 `reference/` 保留历史追溯，
其中原路径和摘要没有改写，正常启动不读取这些记录或执行参照比较。

目录索引及二进制能力见 [HIL 案例总览](../README.md)。
