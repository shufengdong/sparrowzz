# DECC六节点：原生AOE集中式与分布式调度

当前案例按运行成功与有效输出验收，OpenDSS 独立对标工具及下述既有数值作为可选研究和历史记录；详见[案例验收规则](../../docs/example_acceptance.md)。

对应Liu等2023年论文《Distributed Energy Management for Networked Microgrids with Hardware-in-the-Loop Validation》的第5节DECC案例，论文入口和差异见 [sources.md](sources.md)。三个微网分别位于3、4、5节点，1节点为变电站，2、6节点由配电网直接控制。采用24个1小时时段，保留储能、双向交换、发电成本、减载、线性网络约束、损耗与电压惩罚；不声称复现原文MIQCP启停、表5绝对金额或硬件在环实验。

## 原生运行

业务执行由一次 `tensoreval` CLI 完成：`aoe_workflow` 依次执行并网、离网两个完整请求，`ds_pf_batch` 消费本次实际发布命令，完成集中式与ADMM各24小时、共96个原生PSA交流快照。运行过程中不启动外部桥接或OpenDSS，不由Python选择业务阶段、展开设备计划或计算物理。

在仓库根目录运行。构建必须关闭默认 features，并显式列出所需功能：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy \
  --bin tensoreval
python3 sparrowzz/dss/strategies/decc_admm_aoe/generate_native.py
sparrowzz/dss/strategies/decc_admm_aoe/run_native.sh \
  target/release/tensoreval \
  sparrowzz/dss/strategies/decc_admm_aoe/results_native_01
```

`generate_native.py` 仅离线生成静态适配，不求解计划或潮流；它先核对原 `validation-lock.json`。`run_native.sh` 要求结果目录不存在，保存输入、原AOE、原生适配、当前代码、共享离线构造/验收支持源及二进制身份，再且仅再执行一次CLI。兼容入口 `run.py --tensoreval-bin BIN --output DIR` 只替换进程启动同一shell。也可直接执行：

```bash
target/release/tensoreval --df \
  sparrowzz/dss/strategies/decc_admm_aoe/native/main.rss \
  --result-dir /tmp/decc-native-frames
```

直接CLI输出全部原始表；使用 `run_native.sh` 才同时生成独立验收所需的冻结快照和身份记录。`frames/out_commands.csv` 是每场景唯一最终发布，`out_audit.csv` 包含完整逐扫描JSON，`out_solvers.csv` 保存真实求解器审计。`out_snapshots.csv` 是本次发布与96行静态布局的联接；电压、线路、电源、负荷、汇总和逐字段端口回读分别保存为其余 `out_*.csv`。

## 数学与控制身份

原 `input.json`、`decc.dss`、`validation-lock.json` 和 `aoes/` 全部保留。离线 `generate.py` 使用 [公共 AOE 构造器](../../tools/aoe_build.py)，原 CSV 与点表在临时目录再生成后逐字一致；构造器只生成事件图，运行期仍由原生 AOE 决定阶段。原12个NLP动作的目标、约束、边界、初值、变量顺序、冷热命名空间与控制阶段不变。`native/control.csv` 只在原最后一个发布动作追加净P与参考母线诊断命令；验收逐行核对该唯一差异。净注入命令由实际设备变量和原预测常量计算，不接收中央答案或预先生成计划。

每场景从零共识副本与对偶开始；同一 `aoe_workflow` 调用保持MC自身跨场景热启缓存。CSV自行选择中央、三个MC、DMS、对偶、同问题一次冷启及停止分支。三个MC只收到PCC共识与对偶；DMS只使用MC的PCC消息。宿主只扫描生命周期并反馈结构化失败，不决定收敛。最多600轮；停止仍要求原始残差不超过0.1kW、标准对偶残差不超过0.005，离网聚合失配另须不超过0.1kW。

节点净注入为 $p=g+d-c+P_{RE}-P_L+s$。储能保持 $e_t=e_{t-1}+0.95c_t-d_t/0.95$，功率100kW、能量50至190kWh，初末均100kWh；独立验收拒绝同时充放电。微网PCC容量150kW、减载最多80%、并网容量300kW、线路规划容量250kW。规划电压0.96至1.04pu，交流验收0.95至1.05pu。

统一目标包括发电二次成本、储能退化、减载、电价、0.1倍近似损耗及10倍电压平方偏差。独立验收从设备计划重算目标，ADMM与中央目标相对差仍不得超过1%。

## 原生物理绑定

`native/network.dss` 只去掉原DSS末尾的三个运行设置 `controlmode=off`、`maxiterations=100`、`tolerance=1e-10`，设备与参数逐行不变；原冻结DSS字节不变。原因是静态导入器不接收 `controlmode=off`。网络本身没有控制设备，两个数值设置在 `pf_para` 显式恢复为100和 `1e-10`，线路模型显式使用 `exact`。

`layout.csv` 只有场景、方法、小时及快照标识，不含计划或物理结果。RSDss将其与本次 `commands` 联接，`bindings.csv` 按快照选择相应小时的实际净P命令。恒PQ负荷每相写入总注入的 $-1000/3$ 倍，单位W，净无功为零；不再次积分储能SOC。

源位置也由CSV实际发布：`cmd_reference_bus=1+island_mode` 经静态标识表映射到 `b1`、`b2`，再由原生端口绑定写入唯一源。离网保留线路l1和无负荷b1，唯一源移到b2；没有同时保留外部电源。源原阻抗不变，内部参考仅承担实际线路损耗与ADMM容差，备用不得超过10kW或节点2燃料电池剩余容量，容差保持0.1001kW。

线路电抗和实际无功损耗保留。原负荷无功由理想本地补偿抵消，内部参考源无功仍采用原未设限假设。损耗备用不计入无损线性调度计划或经济目标；本例不声称验证参考机完整P/Q/S容量、频率稳定性或完全交流离网优化。

## 独立验收

Python只在离线验收阶段调用独立OpenDSS，读取本次原生输出，不参与运行输入：

```bash
python3 sparrowzz/dss/strategies/decc_admm_aoe/verify_native.py \
  sparrowzz/dss/strategies/decc_admm_aoe/results_native_01
python3 -m unittest discover \
  -s sparrowzz/dss/strategies/decc_admm_aoe -p 'test_*.py' -v
```

验收环境需 `opendssdirect.py`。已有临时依赖时可仅给验收进程设置 `PYTHONPATH=/tmp/ieee123-oracle-deps`，业务执行不需要此依赖。

`verify_native.py` 核对冻结身份、原生投影和唯一exports差异；从真实trace独立重建MC/DMS消息、冷热求解身份、对偶、三类残差、停止判断及最终计划，复用原 `check_workflow_audit` 和 `check_dispatch`。逐快照回读实际应用的三相负荷和参考源位置，核对原生负荷供电功率，从逐相电压、两端线路电流、电源功率和线路损耗重新聚合统计。96小时均须满足原有电压、电流、功率守恒及离网备用门槛。

随后使用原冻结DSS和最终计划独立OpenDSS重算。两引擎汇总的固定绝对容差为：电压 `1e-5pu`、加载率 `1e-4`、有功/无功/损耗/备用 `0.001kW/kvar`。这是跨引擎数值容差；原来同引擎重复计算的 `1e-6` 一致性门槛仍用于原生原始表与汇总的核对，不能用跨引擎容差放宽电气安全要求。通过后另存 `result-native.json` 与 `acceptance-native.json`。

## 清理前验证状态与历史证据

正式验证位于 `results_native_validation_final_02/`。使用冻结二进制 `target/tensoreval-native-migration-20261211`，SHA256为 `0fb33734e68339930babb42e513ffaf4ca130b59e8ef5cd6471ee9b2858776a7`。单次CLI退出0、独立验收退出0，96个原生PSA快照全部满足原调度、电气、离网备用与独立OpenDSS对标；本次真实trace的13项检查全部通过，无跳过。

| 模式 | 集中式目标 | ADMM目标 | 相对差 | 迭代次数 | 最终原始残差kW | 最终标准对偶残差 |
|---|---:|---:|---:|---:|---:|---:|
| 并网 | 65.4711154792 | 65.6758300262 | 0.312679% | 28 | 0.0189117764 | 0.0049754173 |
| 离网 | 155.2573021008 | 155.3094118517 | 0.0335635% | 19 | 0.0308347097 | 0.0016582522 |

离网最终聚合失配0.0923533164kW。ADMM交流电压并网为0.9657034475至1.0393389799pu，离网为1.0099999987至1.0180397857pu；最大线路加载率分别0.6998687653和0.1109700515。离网实际损耗备用最大0.1682283911kW，仍逐小时受原10kW与节点2剩余发电容量共同限制。

96个快照与独立OpenDSS对标的最大误差：电压 `6.09e-12pu`、线路加载率 `5.13e-11`、源有功 `5.63e-8kW`、线路损耗 `7.42e-10kW`、源无功 `3.19e-8kvar`。净Q铭牌严格为零；正常潮流重建的实际负荷P/Q允许0.001W/var的数值回读误差，不改变原有电气门槛。完整验收结果见 `acceptance-native.json`，最终设备计划和原生物理汇总见 `result-native.json`，全部实际输入/命令/端口/电气原始表见 `frames/`。

`results_native_contract_probe_02/` 保留旧二进制缺少 `import_df` 的失败；`results_native_probe_01/` 保留适配帧名误用RSDss保留后缀的失败；`results_native_probe_02/` 保留首版完整探测及其额外微VAR回读检查失败。`results_native_validation_final_01/` 的CLI与独立验收通过，但其原生测试路径适配遗漏一项；修复后重新完整运行到 `final_02`，没有改写这些旧记录。
旧有效结果 `results_validation_final_03/` 与 `results_aoe_autonomy_03/` 原样保留，属于迁移前实现。后者并网28轮、离网19轮，中央与ADMM目标差约0.312679%和0.0335635%；这些历史数值不作为当前原生迁移通过的证据。旧运行代码快照仍在历史结果 `code/` 中，当前 `run.py` 已停止外部桥接和Python物理路径。

本轮整理删除共享目录中的旧 Python 桥接客户端及专属协议测试；本例 `test_workflow.py` 继续验证当前原生控制图、原始问题身份与真实轨迹拒绝条件。清理后源码使用新目录重跑，以上结果保留原冻结身份，不能作为新源码已重跑的证据。
