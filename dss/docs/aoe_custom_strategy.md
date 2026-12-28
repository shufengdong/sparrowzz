# AOE 自定义控制策略（PSA Rust API）

本地物理与 AOE 策略从 [tensoreval](tensoreval.md)进入；需要外部 PLCC 实际执行策略时从 [tensoreval-hil](tensoreval-hil.md)进入。三种仿真入口的选择见[总索引](README.md)。

本页说明 `tensoreval` / RSDss 文档与 PSA AOE 自定义策略的当前边界。AOE 策略已在
PSA Rust API、示例和 `ds_qsts` / `ds_radial_qsts` / `ds_newton_raphson_qsts` 的可选第 34 个
`strategy` DataFrame 中接入；不新增 `ds_*_aoe_strategy` 函数名。旧 33 参数调用保持
原行为。通用 `ds_qsts` 缺省 Normal，可按 `para.algorithm` 选择三种算法，
固定两入口忽略该字段。机器目录已登记通用 QSTS 和两种固定门面的忽略声明，受管 snapshot 加载边界见[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

## 扩展能力与验收状态

以下列出当前能力；既有验收记录包含基于主仓库 `dde30f5a4` 的 push 前审核修复，
通用算法与 group stream 行为按当前引擎描述。功能门禁与全库严格静态门禁分别记账。

| 扩展项 | 已公开能力 | 验收边界 |
|---|---|---|
| 3.1 命令生命周期审计 | Rust `AoeStrategyReport.audits`、RSDss `strategy_audit` | 已有验收记录；RSDss 仅在请求时返回审计表 |
| 3.2 原生结果投影流 | Rust projected stream，返回投影统计 | RSDss 三种 QSTS 入口均使用携带结果投影的 group stream |
| 3.3 多来源与所有权 | 多行策略表、`strategy_id`、跨策略写冲突校验 | 已有验收记录；点别名和模型 ID 在研究内唯一 |
| 3.4 检查点生命周期 | 身份摘要、克隆、释放与整数毫秒回退 | 已有验收记录；仅进程内，不支持磁盘/跨进程序列化 |
| 3.5 故障与轨迹组合 | 策略启用时可组合 `fault` 与 `execution_trace` | 已有验收记录；原生路径仍拒绝非空 fault 与轨迹组合 |
| 3.6 STATIC/EVENT 门面 | `TIME`、`STATIC`、`EVENT` | 已有验收记录；`OFF`、缺省和非法模式拒绝 |
| 3.7 通用包、显式根、远程源 | 单一包 schema、本地/远程混合来源、加载收据 | 受控 HTTPS、哈希失败关闭、DNS/传输超时与本地包等价性回归通过 |

`7985031c1` 已补入研究共享预算、全部声明预校验和 manifest 异常的来源脱敏；push 前
修复进一步加入逐文件立即核验、DNS 调用等待、分段正文总时限和远程路径错误族回归。系统 DNS 线程不能
强制取消，超时后仍占有槽位直到完成，后台解析全进程最多 8 个，迟到结果不发起 HTTP。
受控 HTTPS 测试显式信任测试 CA，生产信任链、地址限制和代理规则不变。
当前验证边界与历史审核结论见[实现约束、调度事务与安全边界](../../../psa/docs/aoe_custom_strategy.md#aoe-implementation-contracts)，
前期快照见[验收记录](../../../psa/docs/aoe_custom_strategy_acceptance.md)。

完整 RSS 中的同步策略也可通过 `tensoreval-hil --df --hil-config hil.toml` 委派给外部 PLCC，
保留原物理算法、点绑定、设备延时、检查点和真实执行结果。配置按研究输出名与模型 ID 分配控制器，
必要的独立通信配置不强制转成 RSS 表，见 [HIL 使用说明](tensoreval-hil.md)。

## 当前可用入口

本页主体描述 QSTS 控制注入及 PSA Rust API。当前整表分派器还提供
`aoe_workflow(inputs,spec)`、23 参数 `ds_pf_batch` 和两参数 `ds_aoe_snapshot`，分别承担
AOE 业务工作流、独立批量物理验证和候选反馈事务；完整输入输出见
[原生工作流参考](native_workflow_reference.md)。它们同样要求 `aoe-strategy`，但不使用
QSTS 第 34 个策略来源表，也没有对应的受管 catalog 门面。

AOE 策略由 `psa` crate 的 `aoe-strategy` feature 提供，输入是独立的七列模型 CSV 与
点绑定 CSV，不修改原生 QSTS 输入表。

| 入口 | 用途 |
|---|---|
| `try_pf_time_series_study_with_aoe_strategy_from_tables` / `..._stream_from_tables` | 通用算法 study / stream；缺省 Normal |
| `try_pf_time_series_study_with_aoe_strategy_group_stream_from_tables` | 通用算法、多来源、故障/轨迹选项与结果投影 |
| `try_radial_pf_time_series_study_with_aoe_strategy_from_tables` | 辐射状 study + 策略报告 |
| `try_radial_pf_time_series_study_with_aoe_strategy_stream_from_tables` | 辐射状 stream + 组合 step 回调 |
| `try_newton_raphson_pf_time_series_study_with_aoe_strategy_from_tables` | Newton study |
| `try_newton_raphson_pf_time_series_study_with_aoe_strategy_stream_from_tables` | Newton stream |
| `try_*_with_aoe_strategy_bundle_from_tables` / `..._bundle_stream_from_tables` | 一份点表、多模型文件的 study / stream |
| `try_*_with_aoe_strategy_group_from_tables` / `..._group_stream_from_tables` | 多份带身份策略包的 study / stream |
| `try_*_with_aoe_strategy_group_options_from_tables` | 多来源策略与故障、执行轨迹组合 |
| `try_*_with_aoe_strategy_projected_stream_from_tables` | 单模型策略与原生结果投影、统计 |
| 单模型 study / stream / projected stream 的 `..._with_continuation` 变体 | 带检查点的进程内续算 |

单文件输入为 `AoeStrategyInput { model_csv, points_csv }`；多模型文件使用
`AoeStrategyBundleInput { model_csvs, points_csv }`，`model_csvs` 顺序即 manifest
`control_models` 数组顺序。每个模型文件独立解析，AOE ID 跨文件必须唯一。
多来源输入使用 `AoeStrategyNamedBundleInput { strategy_id, model_csvs, points_csv }`
与 `AoeStrategyGroupInput { bundles }`；故障和轨迹选项使用
`AoeStrategyStudyOptions { fault, execution_trace }`，组合结果为
`AoeStrategyTracedStudyResult`。Rust API 接收已读取内容，不执行目录或 URL 加载。

结果使用 feature-only 的 `AoeStrategyStudyResult` / `AoeStrategyStreamResult` /
`AoeStrategyStepResult`，不改变既有 `TimeSeriesPowerFlowResult` 或
`TimeSeriesStreamResult`。完整 API 合同见
[`../../../psa/docs/aoe_custom_strategy.md`](../../../psa/docs/aoe_custom_strategy.md)。

### 投影流与检查点

projected stream 接收 `TimeSeriesResultProjection`，只裁剪原生结果，策略汇总仍是固定
大小的 `AoeStrategySummary`，并返回 `TimeSeriesProjectionStats`。
RSDss 的 `ds_qsts`、`ds_radial_qsts` 和 `ds_newton_raphson_qsts` 均使用带原生结果投影的
AOE group stream：按请求构造投影，逐步累积原生输出，支持故障和执行轨迹选项；仅请求
`strategy_step` 时才累积跨步策略详情，`strategy_audit` 与 `execution_trace` 按请求返回。
这种流式接入不表示全部结果占用恒定内存：所请求的长表、审计和轨迹仍需在研究结束前保留。
Rust stream 回调已交付的成功时步不会因后续时步失败而撤回；RSDss 门面在整次研究成功后
才发布累积输出，失败时不交付成功前缀。

`AoeStrategyContinuation::identity()` 提供兼容身份，其 `policy_version()` 和 `digest()`
不包含当前可变状态；恢复时仍重新校验模型、绑定、求解配置与所有权。`release()` 幂等
释放该句柄状态，`is_released()` 可查询释放状态；释放后 `clock_time_s()` 返回 `None`，
恢复返回 `InvalidTime`。释放一个克隆不影响其他分支。
回退参数仍遵守非负、整毫秒合同；身份摘要既不是可序列化检查点，也不能代替包来源收据。

## 调用根、strategy 表与最小示例

### 调用根

未提供显式 `strategy_root` 时，`strategy_dir` 的调用根是该次 `ds_*` 门面求值开始时捕获的
进程当前工作目录（规范化后），与 `.rss` 文件所在位置无关；提供显式根时以该根为边界。
门面不会在求值中改变工作目录。`strategy_dir` 必须是非空
相对目录，拒绝绝对路径、URI/`file:` 和 `..` 分量；解析后的目录必须仍位于调用根内，
所有声明的策略文件也不能通过符号链接越出策略目录。

### strategy 表

第 34 个 `strategy` 表为零行、一行或多行。零行表示未启用（可以没有列）；非空表允许
`strategy_dir`、`strategy_url`、`strategy_root`、`enabled`、`strategy_id` 列。
每行必须且只能提供 `strategy_dir`（本地目录）或 `strategy_url`（远程包），未使用的
来源列可以缺省或为 null。`enabled` 可选布尔列，默认 `true`；列存在时每行必须是非 null
布尔值。单行时可省略
`strategy_id` 或提供 null，结果侧车中的 `strategy_id` 为空字符串；多行时 `strategy_id` 必填、
非空且唯一。完整 34 参数调用必须给出第 34 个位置；旧 33 参数调用整体省略该位置。

本地行可共享一个可选 `strategy_root`：缺省使用进程当前工作目录；指定时所有本地行
必须给出同一个非空路径，根 canonicalize 后作为目录/文件包含边界。远程行必须把
`strategy_root` 留空。`enabled=false` 仍校验列类型、来源互斥、路径字面值和共享根
一致性，但不访问文件系统或网络。

RSS 中构造单行、启用策略的表：

```text
strategy = select(
    alias("sparrowzz/dss/strategies/low_voltage_cap", strategy_dir),
    para
);
```

省略 `enabled` 即默认启用。需要显式写入布尔列时，RSS 没有布尔字面量，可用比较表达式
生成：`alias(gt(1.0, 0.0), enabled)` 为 `true`，`alias(gt(0.0, 1.0), enabled)` 为
`false`。

多目录时每行一个目录，并用 `strategy_id` 区分：

```text
strategy_alpha = select(
    alias("alpha", strategy_id),
    alias("sparrowzz/dss/strategies/low_voltage_cap", strategy_dir),
    para
);
strategy_beta = select(
    alias("beta", strategy_id),
    alias("sparrowzz/dss/strategies/switch_control", strategy_dir),
    para
);
strategy = concat("vertical", strategy_alpha, strategy_beta);
```

多目录要求所有点别名（大小写不敏感）和 AOE 模型 ID 在整个研究内唯一；不同策略可以
观测同一只读物理量，但不能声明同一个可写目标，否则以
`aoe_strategy_ownership_conflict` 拒绝。旧单目录脚本不需要增加 `strategy_id`。

显式根示例：

```text
strategy = select(
    alias("/srv/aoe/strategies", strategy_root),
    alias("low_voltage_cap", strategy_dir),
    para
);
```

远程包示例（必须构建启用 `aoe-strategy-remote`，并显式设置
`PSA_AOE_ALLOW_REMOTE=1`）：

```text
strategy = select(
    alias("https://example.test/aoe/low_voltage_cap/", strategy_url),
    para
);
```

远程 URL 只允许 HTTPS、无 userinfo/query/fragment，结尾必须是 `/` 或
`/manifest.json`；代理、重定向和私有/回环地址均拒绝。远程与本地行可以在同一张表
混合，但每行只能选择一种来源。

需要审计包身份时在 `para.result` 显式请求 `strategy_source`。它返回固定列
`strategy_index,strategy_id,source_kind,source_locator,source_location_sha256,manifest_sha256,bundle_schema,policy_version`：
本地来源写安全相对目录，远程来源只写脱敏 origin，不输出 URL 路径原文。未启用策略时
该结果是保留列类型的零行表；不请求该结果时不产生额外读取或收据输出。
收据合同标识为 `psa.aoe.strategy.source.v1`；包字节身份、来源身份与运行时续算兼容
身份分别比较，不能用 continuation 摘要代替 manifest 哈希。

远程来源的未闭合项见上文扩展状态；示例 URL 只说明表结构，不表示该外部地址可用或已完成验收。

### 可运行案例

RSDss 门面提供两个可运行案例，目的、运行方式和预期结果见
[`../README.md`](../README.md#aoe-自定义策略案例)：

| 案例 | 内容 |
|---|---|
| [`../basic/aoe_low_voltage_cap_qsts.rss`](../basic/aoe_low_voltage_cap_qsts.rss) | 只读咨询：策略包加载、状态采样、表达式/事件求值、侧车输出 |
| [`../basic/aoe_switch_control_qsts.rss`](../basic/aoe_switch_control_qsts.rss) | 开关线路写控制：`line_state` 延时命令、重求解与电压变化（Newton） |

两个示例都从 eig-rs 工作区根目录运行；若在 sparrowzz 独立仓库根运行，去掉
`sparrowzz/` 前缀，并把 `strategy_dir` 改为 `dss/strategies/...`。写设备的完整约束见
上文 `points.csv` 的 `command=true` 与 PSA 使用指南。

## PSA 原生示例

**目的**：验证 AOE 与 PSA Rust API 的写控制闭环：电容投切、延时、挂起、幂等和续算前行为。
与 RSDss 示例不同，这里直接构造网络和策略输入，不经过 DSS 导入或 DataFrame 门面。

**如何使用**：

```bash
cargo run -p psa --locked --no-default-features --features aoe-strategy \
  --example aoe_strategy_qsts
```

示例模型和点表在
[`../../../psa/examples/data/aoe_strategy`](../../../psa/examples/data/aoe_strategy)，包括
`model.csv`、`points.csv`、`case.json` 和 `manifest.json`。`--steps 1` 只跑一个时步查看
挂起；`--native` 对比无策略结果；`--bundle-dir` 指定完整包。七列 CSV、单位/方向、
动作生命周期和续算限制见
[`../../../psa/docs/aoe_custom_strategy.md`](../../../psa/docs/aoe_custom_strategy.md)。

**预期结果**：

- t=30/60 s：`load/1` 电压 224.651501 V，电容级数 0；
- t=90 s：延时命令到期，电容级数 1，电压 226.210860 V，本步实际动作 1；
- t=120 s：电压保持 226.210860 V，不再动作，末态挂起 0；
- `--steps 1` 时末态挂起数为 1。

## 与 tensoreval/RSDss 的关系

`ds_qsts` / `ds_radial_qsts` / `ds_newton_raphson_qsts` 的完整 arity 为 34：

- 33 参数：原有 QSTS；
- 第 34 个 `strategy` DataFrame：列为 `strategy_dir`、`strategy_url`、`strategy_root`、
  `enabled`、`strategy_id`；每行只选择一种来源，本地行共享根，多行按表行顺序加载；
- 策略包使用 `manifest.json`、`points`、有序 `control_models` 和可选 `case`；
- `control_models` 数组顺序即模型文件加载顺序，一个目录可以包含多个 AOE 模型文件；
- 启用策略时 `control_mode` 必须显式为 `TIME`、`STATIC` 或 `EVENT`；`OFF`、缺省和
  非法值拒绝；
- 启用策略时可以同时使用非空 `fault` 和 `execution_trace`。故障期间保护优先；
  若当前故障候选没有可验证的已解侧车，策略扫描跳过并取消旧解上的挂起命令，审计
  记录 `canceled`/`reason=fault`；故障消除或保护结束后重新咨询。`execution_trace`
  与策略侧车同时返回，轨迹记录原生控制/保护动作，策略命令仍以 `strategy_audit` 为准；
- `strategy_summary` / `strategy_step` / `strategy_audit` 只在策略启用且 `para.result`
  请求时出现。
- `strategy_source` 同样按需请求，但无启用策略时返回具有固定列类型的空表，不报
  `aoe_strategy_not_enabled`；它不与前三张运行时侧车混用启用条件。

`strategy_audit` 是命令生命周期固定长表：
`step_index,alias,command_id,aoe_id,action_index,candidate_version,due_time_s,applied_time_s,state,reason,strategy_id`。
`strategy_step` 同样在末尾追加 `strategy_id`；旧单目录调用的该列为空字符串。
`state` 为 `requested`、`pending`、`applied`、`unchanged`、`canceled`、`failed` 或
`skipped`；同一 `command_id` 跨时步稳定；失败时整次研究失败，不交付部分审计。

不要把 `model_csv`/`points_csv` 拼进 `para`；不要假设存在新的 `ds_*aoe_strategy*`
函数名。目录、manifest、模型/点表和所有权冲突均 fail closed。完整调用合同见
[`../../../psa/docs/aoe_custom_strategy.md`](../../../psa/docs/aoe_custom_strategy.md)。

## 与 PLCC AOE 运行时的区别

PSA 使用严格同步的 `SyncAoe`：在 QSTS 求解循环内按仿真时步执行，不等待真实时钟，
拒绝非零 `timeout`、cron/日历触发、带确认动作、可写局部变量/动态目标和全局状态；
任一步失败即整步回滚。

PLCC 使用异步 `Dispatcher`：常驻进程、量测驱动，支持事件超时、cron、确认链、
共享 `GlobalContext`、暂停/恢复和主备切换。

因此 PLCC 中常见的带超时、确认或 cron 的 AOE 模型不能直接交给 PSA；完整对比见
[PSA 使用指南](../../../psa/docs/aoe_custom_strategy.md#与-plcc-aoe-运行时的区别)。

## 策略包格式

策略目录由 `manifest.json` 声明。当前只有一种包 schema，没有旧版本兼容分支：

```json
{
  "schema": "psa.aoe.strategy.bundle",
  "schema_version": 1,
  "policy_version": 1,
  "points": { "path": "points.csv", "sha256": "<sha256>" },
  "case": { "path": "case.json", "sha256": "<sha256>" },
  "control_models": [
    { "path": "aoes/model_1.csv", "sha256": "<sha256>" },
    { "path": "aoes/model_2.csv", "sha256": "<sha256>" }
  ]
}
```

- `schema` 必须为 `psa.aoe.strategy.bundle`，`schema_version` 必须为 `1`；
- `policy_version` 必须等于发布常量 `AOE_STRATEGY_POLICY_VERSION`（当前为 `1`）；
- `points` 和 `control_models` 必需；`control_models` 非空，按数组顺序加载，AOE ID 跨文件必须唯一；
- 旧字段 `models` 不再接受，也不能同时提供新旧字段；控制模型子目录统一使用 `aoes/`；
- `case` 可选，只参与包身份和复现记录，不覆盖调用方网络、`solution` 或 `para`；
- 所有声明路径必须是安全相对路径，不能是绝对路径、URI 或含 `..`；模型路径必须以
  `.csv` 结尾；
- 不允许旧 `files` 映射、旧 schema 名称或未知字段；缺失文件报
  `aoe_strategy_bundle_missing`，公共校验器的文件映射含未声明项时报
  `aoe_strategy_manifest_invalid`。目录加载器只读取声明文件，不自动加载目录中的其他文件。

旧 v1/v2 包均需改用上述 schema 与 `schema_version=1`，具体迁移区别为：

- v1：把 `files` 映射中的点表转换为 `points` 对象，模型转换为 `control_models` 数组，
  需要保留的复现文件转换为可选 `case` 对象。
- v2：保留原 `points`、`case` 对象，把原 `models` 数组改名为 `control_models`，再改 schema 并增加格式版本；
  必须保留模型数组顺序，也可以按新合同省略 case。

文件字节未变时可沿用原 SHA-256，修改文件后才更新对应摘要；manifest 自身已改变，
需更新其审计记录。`policy_version` 是引擎政策版本，不能代替包格式版本。

### points.csv

点表每行一个测点或写目标；`kind`、`element` 两列必须存在，其余列按名匹配、顺序不限：

```csv
alias,kind,element,phase,command,delay_s
load_v,bus_vmag,loadbus,avg,false,
cap_states,capacitor_states,Capacitor.cap1,,true,60
```

| 列 | 必需 | 默认 | 规则 |
|---|---|---|---|
| `alias` | 否 | 自动生成 | ASCII 字母或 `_` 开头，后接 ASCII 字母、数字或 `_`，最长 128 字节；大小写不敏感唯一，拒绝数字寻址与保留后缀；省略时按物理目标生成并检测碰撞 |
| `kind` | 是 | — | 24 种点种类之一，见下表 |
| `element` | 是 | — | 设备或母线名称；可带 `Class.` 前缀，短名跨设备类歧义会拒绝 |
| `phase` | 否 | 视 `kind` | `avg`、`max`、`total`、`all` 或单相标签 `a/b/c/n/1/2/3` |
| `terminal` | 否 | 支路为 1，其余省略 | bus 点禁止；支路点只能 1 或 2；其他设备从 1 开始 |
| `winding` | 否 | 省略 | 仅 `regulator_tap` 允许，从 1 开始 |
| `command` | 否 | `false` | 接受 `true/false`、`1/0`、`yes/no`；`true` 仅限可写 kind |
| `delay_s` | 否 | `0` | 秒，有限非负；非 command 行只接受空值或数值 `0` |

#### kind、单位与 phase

| kind | 单位 / 方向 | phase 允许值 | 可写 |
|---|---|---|---|
| `bus_vmag` | V | 空/`avg` 或单相 | 否 |
| `bus_vang_deg` | 度，相对参考相角 | 必须单相 | 否 |
| `branch_p` / `branch_q` | W / var，正值从所选端口母线流入元件 | 空/`total` 或单相 | 否 |
| `branch_i` | A，所选端口电流幅值 | 空/`max` 或单相 | 否 |
| `branch_p_loss` / `branch_q_loss` | W / var，两端流入功率之和 | 空/`total` 或单相 | 否 |
| `load_p` / `load_q` | W / var，实际已供负荷 | 空/`total` 或单相 | 否 |
| `generator_p` / `generator_q` | W / var，设备向网络注入 | 空/`total` 或单相 | 否 |
| `ibr_p` / `ibr_q` | W / var | 空/`total` 或单相 | 否 |
| `source_p` / `source_q` | W / var，正值为源向网络供电 | 空/`total` 或单相 | 否 |
| `storage_p` | W，正放电、负充电 | 空/`total` 或单相 | 否 |
| `storage_soc` | 0..1 | 必须为空 | 否 |
| `capacitor_states` | 投入级数 | 必须为空 | 是 |
| `regulator_tap` | 实际变比 pu | 必须为空 | 是 |
| `switch_state` / `line_state` | 0 分、1 合 | 空/`all` 或单相 | 是 |
| `storage_p_cmd` | 接受的整机 W | 空/`total` 或单相 | 是 |
| `ibr_p_cmd` / `ibr_q_cmd` | 接受的整机 W / var | 空/`total` 或单相 | 是 |

单相标签为 `a`、`b`、`c`、`n`、`1`、`2`、`3`；`avg`/`max`/`total`/`all` 为聚合值。
`command=true` 只允许用于上表标为可写的 7 种 kind；其余 kind 标记 command 会被拒绝。

#### element 前缀

| kind | 允许的 `Class.` 前缀 |
|---|---|
| `bus_vmag` / `bus_vang_deg` | `Bus.` |
| `branch_*` | `Line.`、`Switch.`、`Transformer.` |
| `line_state` | `Line.` |
| `switch_state` | `Switch.` |
| `load_p/q` | `Load.` |
| `generator_p/q` | `Generator.` |
| `ibr_*` | `Ibr.`、`PvSystem.` |
| `source_p/q` | `Source.`、`Vsource.` |
| `storage_*` | `Storage.` |
| `capacitor_states` | `Capacitor.` |
| `regulator_tap` | `Regulator.`、`Transformer.` |

点种类按导入后的 PSA 设备类别选择。DSS 的 `Line switch=yes` 保留有限阻抗与并联电容，
导入后属于 `line` 表，应绑定 `line_state,Line.<name>`；`switch_state,Switch.<name>`
用于显式 `switch` 表。二者都以 0 表示断开、1 表示闭合，但目标集合和类前缀不能混用。
更改点表后须同步 `manifest.json` 中 `points.sha256`，保持策略包身份校验有效。

省略前缀时按名称直接匹配；同一短名出现在多个设备类时会拒绝，需写成 `Class.name`。
本仓库只读示例的 `points.csv` 只保留 `load_v`。测量单位、端口方向与写入约束的完整说明见
[`../../../psa/docs/aoe_custom_strategy.md`](../../../psa/docs/aoe_custom_strategy.md)。

### model.csv

七列、四块，空字段和最后的保留列也占列数：

| 块 | 七列含义 |
|---|---|
| 模型 | AOE ID、Enabled、名称、Trigger Type、Trigger Parameter、Variable Definition、保留空列 |
| 局部定义 | AOE ID、Variable Definition、其余五个空列 |
| 事件 | AOE ID、event ID、Name、Type、Timeout(ms)、Expression、保留空列 |
| 动作 | AOE ID、Source and Target Node、Name、Fail Mode、Type、Action Parameters1、Action Parameters2 |

模板见
[`../strategies/low_voltage_cap/model.csv`](../strategies/low_voltage_cap/model.csv)。

### case.json 与完整性

`case.json` 可选，只作为复现身份参与哈希校验，不覆盖调用方的网络、`solution` 或
`para`。每次读取声明文件后都会核对 SHA-256，不一致报
`aoe_strategy_hash_mismatch`。重算清单中的哈希：

```bash
python3 - <<'PY'
from pathlib import Path
import hashlib, json
d = Path('sparrowzz/dss/strategies/low_voltage_cap')
m = json.loads((d / 'manifest.json').read_text())
h = lambda p: hashlib.sha256((d / p).read_bytes()).hexdigest()
m['points']['sha256'] = h(m['points']['path'])
if 'case' in m:
    m['case']['sha256'] = h(m['case']['path'])
for model in m['control_models']:
    model['sha256'] = h(model['path'])
(d / 'manifest.json').write_text(json.dumps(m, indent=2) + '\n')
PY
```

## 错误族

门面稳定错误族（错误文本还包含调用根、策略目录、manifest 身份、文件位置和时步信息）：

| 错误族 | 含义 | 处理 |
|---|---|---|
| `aoe_strategy_feature_disabled` | 构建未启用 `aoe-strategy` | 用 `--no-default-features --features tensoreval-cli,with_tsa,with_dsa,aoe-strategy` 构建 |
| `aoe_strategy_not_enabled` | 未启用策略却请求运行时侧车 | 去掉 `strategy_summary`/`strategy_step`/`strategy_audit`，或提供启用的第 34 表；`strategy_source` 无启用策略时为空表 |
| `aoe_strategy_unsupported_mode` | `control_mode` 不是显式 `TIME`/`STATIC`/`EVENT` | 设置 `TIME`/`STATIC`/`EVENT`；`OFF` 仍拒绝 |
| `aoe_strategy_unsupported_combination` | 启用策略却走全量落地缓冲路径 | 使用支持的流式/收集式门面路径 |
| `aoe_strategy_path_invalid` | 目录或声明路径不安全、越界 | `strategy_root` 可为存在的绝对目录；`strategy_dir` 和声明文件必须是边界内的安全相对路径，不含 URI、`..` |
| `aoe_strategy_bundle_missing` | 目录、manifest 或声明文件缺失 | 检查策略目录和声明文件名 |
| `aoe_strategy_hash_mismatch` | 文件 SHA-256 与声明不符 | 重算清单，不要跳过校验 |
| `aoe_strategy_manifest_invalid` | schema、schema_version、policy_version、字段或声明不合法 | 按单一 schema 结构修正 manifest |
| `aoe_strategy_remote_disabled` | 远程源未在构建或运行环境启用 | 构建启用 `aoe-strategy-remote`，并设置 `PSA_AOE_ALLOW_REMOTE=1` |
| `aoe_strategy_remote_url_invalid` | URL scheme、userinfo、query、fragment、主机或路径非法 | 使用无凭据、无查询的 HTTPS 包 URL |
| `aoe_strategy_remote_unreachable` | DNS、TLS、连接或 HTTP 状态失败 | 检查来源可达性和证书 |
| `aoe_strategy_remote_redirect` | 来源返回重定向 | 改为直接指向最终 HTTPS 包地址 |
| `aoe_strategy_remote_limit` | 文件/总大小、超时或重试预算超限 | 缩小包或拆分策略 |
| `aoe_strategy_remote_path_invalid` | 声明路径越出 base URL 或不是安全 ASCII 相对路径 | 修正 manifest 路径，不要做编码修复 |
| `aoe_strategy_invalid_input` | strategy 表结构、CSV、绑定、只读写入或时间输入错误 | 按错误中的行列、kind 和位置修正 |
| `aoe_strategy_unknown_target` | 目标设备不存在 | 核对 `element` 的设备类前缀和名称 |
| `aoe_strategy_ownership_conflict` | 与原生控制或其他策略争用写字段 | 移除重叠写目标 |
| `aoe_strategy_evaluation_failed` | 策略表达式或扫描运行失败 | 按位置和时步信息检查模型 |
| `native_time_series_failure` | 原生 QSTS 失败 | 按原生后端诊断处理 |

## 验证

```bash
cargo test -p psa --locked --no-default-features --features aoe-strategy \
  --test aoe_strategy
cargo test -p psa --locked --no-default-features --features aoe-strategy \
  --lib aoe_strategy::tests::
cargo run -p psa --locked --no-default-features --features aoe-strategy \
  --example aoe_strategy_qsts
```

Normal 与 Newton 策略入口需要可用的 MUMPS 或 MKL 后端；辐射状示例不需要原生线性代数后端。
构建 CLI 的完整示例：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy --bin tensoreval
```

远程来源在上述列表中额外启用 `aoe-strategy-remote`；该 feature 不能代替运行时的
`PSA_AOE_ALLOW_REMOTE=1`。

两个 RSDss 示例（从仓库根执行）：

```bash
tensoreval --df sparrowzz/dss/basic/aoe_low_voltage_cap_qsts.rss
tensoreval --df sparrowzz/dss/basic/aoe_switch_control_qsts.rss
```

只读示例的构建需显式使用 `--no-default-features` 与
`--features tensoreval-cli,with_tsa,with_dsa,aoe-strategy`；开关写控制使用 Newton 法，
还需启用 `with_dsa_mumps` 或 `with_dsa_mkl`。

实测结果：只读示例 `qsts_voltage` (8, 9)、`strategy_summary` (1, 2)、`strategy_step`
(16, 16)，`scan_count=4`；开关示例 `qsts_voltage` (12, 9)、`strategy_summary` (1, 2)、
`strategy_step` (10, 16)，`scan_count=5`，30 s 电压 228.941772 V，60 s 断开后
224.650188 V。
