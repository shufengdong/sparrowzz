# 声明式快照输入

`main.rss` 只有一次通用 `ds_aoe_snapshot(inputs, spec)` 调用。`run.sh` 冻结输入、记录身份并将 `inputs`、单行 `spec.config_json` 注入；`run_suite.sh` 只调度12场景×2策略，不参与控制。批量入口先冻结一份只读可执行文件，各run保留各自路径和SHA并以硬链接共享同字节binary，避免重复复制耗尽配额；独立入口默认自行冻结副本。

每个 `cases/<scenario>/inputs.csv` 都有1440行，request_id为 `minute_0000` 至 `minute_1439`，时钟从0开始，每步60000毫秒。三相倍率展开成 `phase_factor_1/2/3`。`optimized.json` 和 `rule.json` 使用同一电气绑定；区别只在 `policy_optimized`、初始化求解次数与日前数学验收。

配置中的物理规则如下：

- `templates` 使用原 `gfl.dss`、`gfm.dss`；`template_expression=cmd_grid_connected` 将AOE实际命令选到对应模板。
- `patches` 冻结原调压器自动动作，保留tap和控制元数据；候选另断言 `control_actions==0`。
- `bindings` 按原负荷端子的真实相倍率同时缩放p_nom/q_nom，应用三条线路open_from、PV的p_avail/irradiance和Storage的SOC、并网P设点与dispatch枚举。GFM不强写电池P，保留网络真实残差。
- `reads` 从真实详细潮流结果和已应用表回读，不用命令替代模式、开合或功率。逐相支路、储能、PV均限制唯一行；PCC仅在离网时允许缺行表示零功率。
- `physical_expressions` 做单位换算和读数汇总。三个关键母线分别同时满足实际served_p>1e-6W且C相电压>1V，才计为带电。
- `candidate_expressions` 用真实电池端口P加8kW交流辅助消耗，按充放电效率计算候选SOC；没有钳制。
- `state_updates` 同时从本轮旧状态和候选值求值，驱动接受后才提交一次。初始化和重试都不会推进SOC或接受计数。
- `candidate_guards`、`final_guards` 检查逐相PCC、真实模式、关键负荷、逐相电池容量、SOC范围、完整1440步及终值。
- `initialization_guards` 对优化计划在发布前逐段检查功率平衡、充放电互斥、SOC与目标，包括完整目标中的固定弃光常数。规则模式不执行优化。

功率正号表示向网络注入，PCC正号表示97→197输入微网。读取以W/var为单位，测点与能量公式使用kW/kvar/kWh。Storage GFL回读导体端口P/Q，GFM沿用原生电气支路P/Q；两种Delta逐相口径保持原示例，不能混当一种分相物理量。`voltage_bases` 显式区分高压网络与610、PV、Storage低压母线。

配置由 [build_native_config.py](../scripts/build_native_config.py) 离线生成；该脚本不参与运行。原始场景、模板、点表和两个AOE CSV均继续作为独立原输入保存。完整运行与独立验收见 [案例入口](../README.md)。
