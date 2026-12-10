# ExpControl原始完整五段发布证据

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Examples/ExpControl/Master.dss` 原样接入。
Master、两个DSS依赖及四份CSV曲线共7份资产保持原始字节；不缩短86400步，不删除控制器，不改零动态参数。
二进制、源、manifest、输入和搬移输出摘要见[机器证据](expcontrol_publication_evidence.json)。

## 控制语义与边界

复用已有 `dss_execution`／40表 `ds_execution_plan`，冻结 `solver=newton, algorithm=newton, line_model=exact, result=bus_phase`。
Clear结束当前电气声明作用域并重新初始化状态，普通Solve继续使用既有声明与状态。
新增单相动态只接纳单PV相对中性点、Daily／Static与固定续算步长；PreferQ、电流限幅、零Qmax和其他调度组合明确拒绝。
原生Static保留TResponse声明但不执行低通；每步首次动作、上次动作目标、未投影Q指令和停机历史分别保存。
先用设备已限幅P计算控制器Q余量，并应用原生对称kvarMax；首步使用原始Vreg，之后更新时再钳位。
既有零动态、多成员和线间控制不因公共INACTIVE列进入新路径。

## 原生数值证据

固定OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5，完整原始Compile与顶层命令逐段重放的15份监测CSV逐字节一致。
持久消费者 `psa/tests/expcontrol_official_reference.rs` 完整运行五段各86400步，共432000时点，逐点核对V、I和PV复功率，
另比较25个最终节点及五段源功率／损耗。归一化分母 `max(abs(reference),1)`，门限预先固定 `1e-3`；
复功率按P/Q配成复数，不把零无功分量单独做相对误差。

最大V／I／复功率归一化误差为 `1.1189255e-05`／`9.7891349e-05`／`0.0001291163`。
五份12步合成轨迹覆盖突变／停机、低出力切入、设备先限幅、超界初始Vreg和小无功限额；另有21780步过零前缀。
后三份合成输入显式使用潮流容差1e-10消除原生停机线流残差，官方原始源仍使用原始算法和容差。
合成边界不另计官方案例。全部14份独立重生成资产逐字节一致。

正式轨迹为6912000字节little-endian float32，在参考manifest按带SHA数值输入资产登记，CSV输出另计。
本轮增加6个参考case，当前485 cases／823 CSV输出；完整轨迹的格式、长度和每行均由消费者验证。

## 发布、搬移与审计

严格检查耗时 `148.93s`，发布前自执行 `139.98s`。
默认bus_phase按既有合同只保留最后epoch的最终时点，完整研究仍运行全部五段。
原位与独立目录改名执行均完成；两次 `5` 行 `voltage.parquet` 的SHA256相同：
`a8a3811e00d971f753d35be6065b6a9ce7d82c7e5ab9cd5604c7eee35ee4cb6b`。
数值检查直接读取实际执行生成的原位Parquet，按最后epoch的86400秒取5个最终节点，不重复运行另一研究；
最大归一化复电压误差 `3.3801466e-10`。

最终回归：官方及边界13项、导入615项、参考manifest43项、Clear1项、既有ExpControl22项、
Civanlar1项、Watt-Var2项、CLI151项、目录Python98项全部通过；全目录真实投影208启用、0禁用。
一次独立审查无Critical，6项Important及有限性小项已修复并完成回归。
目录为208个已发布、64个未支持独立入口及576个片段，独立入口分母272，未把合成参考或依赖算为新增入口。

DOC仍需单独闭合计量／保护，Transmission暂缓，年度片段不算独立入口。
zjudss文档同步不代表服务已重启，也不代表新snapshot的真实ProcessEngine或LLM旅程已验收。
