# 验证与故障排查

RSS 脚本的验证分三层：语法和依赖图、DataFrame/分析契约、与独立基准的数值一致性。
“脚本能运行”只覆盖前两层；迁移 OpenDSS 工作时还必须完成第三层。

## 1. 最小验证流程

先运行脚本：

```bash
tensoreval --df sparrowzz/dss/ieee13_power_flow.rss
```

再运行使用相同网络和分析类型的对照脚本：

```bash
tensoreval --df sparrowzz/dss/ieee13_daily_qsts.rss
```

谐波整网计算应使用发布版 `tensoreval`：

```bash
tensoreval --df sparrowzz/dss/ieee13_harmonic.rss
```

Normal（`current_injection`）与 Newton 的静态潮流、QSTS 和状态估计需要包含 Native 稀疏后端
（MUMPS 或 MKL）的安装版本。算法选择异常时先区分通用 `ds_pf` / `ds_qsts` 的
`para.algorithm`、固定门面的忽略字段，以及 execution/mixed sequence 的 `para.solver`；
`solver=normal` 已有效并固定 Normal，显式路由的冲突算法会被拒绝。详见
[潮流参考](dsa_function_reference.md#3-静态潮流)及[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

### Bundle 验证

便携 `.rssbundle` 直接作为 `tensoreval` 的唯一输入：

```bash
tensoreval path/to/case.rssbundle
```

运行器依次校验 manifest schema、规范化相对路径与文件存在性、文件哈希、外部输入 schema，
然后才解析和执行 `main.rss`，最后核对结果名称与顺序。因此被修改的脚本或 DSS 文件会以
`TENSOREVAL.RSS.BUNDLE.HASH_MISMATCH` 失败，不会先进入解析器。不要手工修改已发布 bundle；应从
源 DSS 重新构建。移动整个 bundle 不影响运行；删除原始 DSS 文件树也不影响运行。若转换时
依赖根目录推断不符合项目布局，应使用
`tensoreval --dss-to-rss --mode bundle --source-root DIR INPUT.dss` 重新生成。

manifest schema v2 还会校验 `projection` 和 `managed.rss` 的哈希。命令行直接复放 bundle 时
执行 `main.rss`；zjudss V4 应读取 `projection.profile`、导入 DataFrame 资源后执行
`managed.rss`。受管入口出现 `.dss`、`import_dss`、`source_root` 或 URL 表示 bundle 合同损坏，
必须重新生成，禁止在服务器上补路径。

## 2. 当前案例的对照规则

发布前集成测试直接执行 `sparrowzz/dss/*.rss`，并复用
`psa/tests/bmopf` 的 OpenDSS CSV 基准。当前规则为：

| 案例 | 比较量 | 误差定义 | 容差 |
|---|---|---|---:|
| IEEE13/34/123 静态潮流 | 每个 bus/phase 的复电压 | `abs(actual-reference) / max(abs(reference), 1)` | `1e-3` |
| IEEE13/34 谐波 | 每个 harmonic/bus/phase 的复电压 | 同上 | `< 1e-3` |
| IEEE13 短路 | `voc`, `v_f`, `i_f` 的第一参与相复相量 | 同上 | `< 5e-3` |
| IEEE34 短路 | 同上 | 同上 | `< 1e-4` |
| 4Bus Daily QSTS | 每个 sample-time/bus/phase 的复电压 | 同上 | `< 1e-3` |
| Distance Relay Dynamic | 稳态窗口的母线复电压/支路复电流、事件和 9 组 Relay 终态 | 数值按缩放误差；事件按顺序和时刻 | 数值 `< 3.4e-8`，事件最大差 1 个 10 ms 样本 |
| TD21 Relay Dynamic | 稳态窗口的母线复电压/支路复电流、29 个事件和 9 组 Relay 终态 | 数值按缩放误差；动作按顺序、次数和时刻 | 数值 `< 5.7e-8`，累计动作时钟差最大 4 ms |

因此 dff_script 与 PSA 使用同一批 OpenDSS fixture，但“所有 PSA 测试共用一个容差”并不
成立。PSA 不同对象族和量测有各自的 `QuantitySpec` 与 tolerance。新增 RSS 案例时，应复用
它所对应的 PSA 基准和误差定义，而不是复制某个无关案例的阈值。

QSTS 的结果时间是步末，曲线在步首采样。4Bus 对照把输出 `time` 减去 `step_size_s` 后再
与 OpenDSS 的 sample time 连接。这是当前时间契约，不应通过平移 CSV 来掩盖 off-by-one。

## 3. 生成可靠 OpenDSS 基准

1. 保留同一份声明式 `.dss` 网络；OpenDSS 运行命令放在独立 Python/driver 中。
2. 固定 OpenDSS 版本、control mode、tap/state、负荷电压模型和求解模式。
3. 以复数实部/虚部导出原始量，避免先舍入幅值和角度。
4. 保存稳定键：母线为 `lower(bus), phase`，谐波再加 `harmonic`，时间序列再加采样时刻。
5. 对所有预期键做一一覆盖检查；不能只比较两个结果的交集。
6. 在误差报告中保存最大误差键、actual、reference、误差公式和阈值。

角度比较前要统一单位。PF `bus_phase.v_ang` 使用 rad；谐波输出
`voltage_angle` 使用 degree。OpenDSS 的端口电流通常以流入元件为正，比较线路末端电流前
要按 `branch_flow` 的方向约定转换符号。

## 4. 解析和编译错误

### `expected ...`、语句无法解析

- 每条赋值/调用以 `;` 结束；
- 多返回值写成 `[a, b] = function(...)`；
- 注释使用 `//` 或 `/* ... */`；
- `#include` 是预处理指令，不是普通函数调用。

### `DataFrame mixed graph only accepts variable declarations`

**触发条件**：`tensoreval --df` 的顶层程序中出现了变量声明以外的语句。最常见原因是在结果
声明后追加裸变量，试图显式选择输出：

```text
// 错误：第二行的 result; 是裸表达式
result = select(col(value), input);
result;
```

正确修改是删除裸表达式，只保留产生结果的具名声明：

```text
// 正确：最大依赖层的 result 绑定会自动成为输出
result = select(col(value), input);
```

函数结果的左侧绑定已经建立依赖图节点。`if`、`for`、`return` 等普通 RustScript 语句也不能
直接放在 `--df` 顶层；需要数值控制流时，把它放在 `name = { ... };` 声明右侧。**不要把给
裸变量补分号写成修复方法**：`result` 和 `result;` 都不是变量声明，只有 `NAME = RHS;` 或
`[NAME1, NAME2] = RHS;` 才合法。

### unknown variable / frame

RSS 图按变量依赖求值。裸标识符在表达式参数中常被翻译为字符串字面量；DataFrame 位置的
名称则必须已由输入或前一条语句定义。列引用使用 `col(name)`，多列选择使用 `cols(a,b)`。

### 返回数量不匹配

`para.result` 决定 DSA 多返回值的数量和顺序。若写入
`"bus_phase,summary"`，左侧必须正好有两个绑定：

```text
[voltage, summary] = ds_radial_pf(..., para);
```

## 5. DataFrame schema 错误

### missing column / invalid row,column

先定位函数的位置参数，再对照 [DataFrame schema 参考](dataframe_schema_reference.md)。完整
网络形式的前 20 张表是固定顺序；QSTS 另外 13 张研究表也是固定顺序，启用 AOE 策略时再在
末尾追加第 34 个 `strategy` 表。零行表可以占可选位置，非空的错误表会进入解析器并在具体
行列失败。

### 类型无法转换

常见原因包括：

- 本应是 `list<str>` 的 `terminal_map` 被构造成单个字符串；
- `tcc_curve.c_array/t_array` 不是列表或长度与 `npts` 不等；
- `number`, `shots`, `terminal` 等整数语义由浮点或字符串产生了非整数值；
- 同一 `load_shape` 的 `period_s/interpolation/use_actual` 不一致；
- 用 null 表示缺省，但该列的解析器要求有限数值。

### unknown/duplicate result

`para.result` 会转为小写并按逗号拆分。空项、未知名和重复名都会失败。可用结果必须从
[DSA 函数参考](dsa_function_reference.md) 选择。

## 6. DSS 导入错误

导入器采用 fail-closed：有错误诊断时不返回部分网络。优先查看稳定 code 和 category，
不要依赖 message 文本。

| category/code 类型 | 含义 | 处理 |
|---|---|---|
| `UnknownCommand` | 上游 parser 未识别语句 | 检查拼写、版本或拆出执行命令 |
| `UnsupportedCommand` | 命令存在但不属于当前 profile | 把 Solve/Export 等改为 RSS `ds_*` 和后处理 |
| `UnsupportedObject/Property` | 无无损 DataFrame 映射 | 查兼容矩阵，显式构造表或缩小模型 |
| `InvalidTopology` | 引用、端子或几何无法组成网络 | 检查对象名、相数和端子映射 |
| `IncludeError` | include 路径、深度或预算失败 | 使用本地入口，检查相对路径和循环引用 |
| `UnresolvedReference` | 曲线、设备或控制目标不唯一/不存在 | 使用完整对象名并消除大小写后重名 |
| `UnrepresentableStateTransition` | 有序运行时动作无法映射 | 改用显式 QSTS 表或等待对应 adapter 公开 |

`import_dss_url` 只获取一个远程 source，不能假定它拥有本地目录中的 Redirect 文件树。

2026-12-09 开关排序与快照修复后的排查边界：

- `PSA.DSS.EXECUTION.STATE_REPLAY_ORDER_UNREPRESENTABLE`：动作后改写同目标的布局或Like等定义，
  当前不能无损重放。初始动作后声明无关对象已支持，不能再把所有后继New/Set都归为不支持。
- `PSA.DSS.LINE.SWITCH_IMPEDANCE_INVALID`：先检查引用及参数；仅由开关引用、无单位的纯序分量
  LineCode 已保留赋值时快照。矩阵、显式Code单位、复制或几何历史不能套用该保留规则，
  也不能用最终raw值替换历史快照来消除诊断。
- IEEE9500 的当前 `PSA.DSS.LINE.GEOMETRY_INVALID` 包含非正导线载流量；完整官方入口在固定
  原生版本中也达到1000次迭代且产生NaN，不能将其结果当作有效参考。
- 四个DOCTechNote入口首先被Relay BatchEdit准入检查拒绝；不能删除debugtrace或保护／计量命令
  后声称完整入口通过。详见[逐入口证据](../rssbundle/remaining_ordered_parity_2026-12-09.json)。

## 7. 求解和数值差异

### 不收敛

先请求 `summary` 并缩小到静态潮流。检查电源、孤岛、开关状态、变压器 tap、负荷功率和
line model。Radial 与 Newton 都失败时，优先检查模型；只有一种失败时，再检查该算法的
拓扑假设和后端。

### 电压整体偏差

依次检查：源电压/相角、变压器连接和额定基准、线路单位、负荷 W/var 换算、tap 与
控制器初态。不要先扩大容差。

### 个别相或末端符号相反

检查 `terminal_map_*` 和 delta/wye 连接。结果连接必须使用 bus/phase 或
element/terminal/phase 稳定键，不能按行号比较。

### QSTS 第一个点错位

`solution.hour/seconds` 是步进前的时钟，曲线在这个时刻采样，首个结果标记为
`start + step_size_s`。检查曲线 `time_s`、period/interpolation 和测试中的时刻映射。

### AOE 策略启用失败

先确认第 34 个 `strategy` 表的行数和列：零行表示不启用；非空时每行选择一个来源，允许
`strategy_dir`、`strategy_url`、`strategy_root`、`enabled`、`strategy_id` 五列。本地行
必须有非空安全相对 `strategy_dir`，本地行要么全部不指定根，要么共享同一个非空
`strategy_root`；无显式根时相对进程当前工作目录，不相对 `.rss` 文件目录。
远程行使用 HTTPS `strategy_url`，`strategy_dir` 与 `strategy_root` 为 null；未使用的
来源列可以缺省或为 null，不能用空字符串代替。单行 ID 可省略或为 null；多行 ID 必须
非空且唯一。`enabled=false` 仍校验表结构与路径字面值，但不会读取文件或发起网络请求。
多来源还要求点别名和 AOE 模型 ID 在整个研究内唯一，可写物理目标不能跨策略重复声明。

远程行还需构建启用 `aoe-strategy-remote` 并设置 `PSA_AOE_ALLOW_REMOTE=1`；本地行
不要求远程门禁。包必须使用 `psa.aoe.strategy.bundle` / `schema_version=1`，旧 v1/v2
不能直接加载。迁移步骤及当前远程验收边界见 [AOE 自定义控制策略](aoe_custom_strategy.md)。

常见错误与处理：

| 错误族 | 原因 | 处理 |
|---|---|---|
| `aoe_strategy_feature_disabled` | 当前 `tensoreval` 构建未启用 `aoe-strategy` | 用 `--no-default-features --features tensoreval-cli,with_dsa,aoe-strategy` 构建 |
| `aoe_strategy_not_enabled` | 未启用策略却请求了 `strategy_summary`/`strategy_step`/`strategy_audit` | 去掉运行时侧车，或追加启用的第 34 个策略表；`strategy_source` 无启用策略时为空表 |
| `aoe_strategy_unsupported_mode` | `solution.control_mode` 不是显式 `TIME`/`STATIC`/`EVENT` | 设置 `TIME`/`STATIC`/`EVENT`；`OFF` 仍拒绝 |
| `aoe_strategy_unsupported_combination` | 启用策略却走全量落地缓冲路径 | 使用支持的流式/收集式门面路径 |
| `aoe_strategy_path_invalid` | 本地目录或声明路径越界，或显式根非法 | `strategy_root` 可为存在的绝对目录；`strategy_dir` 和声明文件仍须安全相对路径，符号链接不能越界 |
| `aoe_strategy_bundle_missing` | 策略目录、manifest 或声明文件缺失 | 按 manifest 声明补齐文件 |
| `aoe_strategy_hash_mismatch` | 文件 SHA-256 与 manifest 声明不符 | 重算并更新声明，不要跳过校验 |
| `aoe_strategy_manifest_invalid` | schema、`schema_version`、`policy_version`、字段或声明不合法 | 按单一 `psa.aoe.strategy.bundle` 结构修正 |
| `aoe_strategy_remote_disabled` | 远程源未在构建/运行环境启用 | 启用 `aoe-strategy-remote` 并设置 `PSA_AOE_ALLOW_REMOTE=1` |
| `aoe_strategy_remote_url_invalid` | HTTPS URL 或地址不安全 | 使用无凭据/查询的 HTTPS 包地址 |
| `aoe_strategy_remote_unreachable` | DNS/TLS/连接/HTTP 状态失败 | 检查来源可达性和证书 |
| `aoe_strategy_remote_redirect` | 来源返回重定向 | 改为最终 HTTPS 地址 |
| `aoe_strategy_remote_limit` | 大小/超时预算超限 | 缩小包或拆分策略 |
| `aoe_strategy_remote_path_invalid` | 声明路径越界或非安全 ASCII 相对路径 | 修正 manifest 路径 |
| `aoe_strategy_invalid_input` | strategy 表结构、CSV、绑定、只读写入或时间输入错误 | 按错误中的行列、kind 和位置修正 |
| `aoe_strategy_unknown_target` | 目标设备不存在 | 核对 `element` 的设备类前缀和名称 |
| `aoe_strategy_ownership_conflict` | 与原生控制或其他策略争用同一写字段 | 移除重叠写目标 |
| `aoe_strategy_evaluation_failed` | 策略表达式或扫描运行失败 | 按位置、时步和候选版本信息检查模型 |
| `native_time_series_failure` | 原生 QSTS 失败 | 按原生后端诊断处理，不归因于策略 |

排查复现身份时请求 `strategy_source`，比较实际 manifest 哈希和来源位置摘要；
`strategy_summary` 的扫描次数及 continuation 的兼容摘要不能代替包身份。排查实际命令
是否应用、取消或保持时查看 `strategy_audit`；原生控制和保护动作查看 `execution_trace`。
启用策略时 `fault` 与轨迹可以组合，未启用策略的原生 QSTS 路径仍拒绝该组合。

当前只有单一 schema `psa.aoe.strategy.bundle`：`points`/可选 `case` 对象和有序
`models` 数组，`schema_version` 必须为 1，旧 `files` 映射不再接受。
`models` 顺序就是模型文件加载顺序，AOE ID 跨文件必须唯一。目录加载器只读取声明文件，
不会自动扫描或加载其他文件；调用公共包校验器时，显式传入的文件映射不能包含未声明项。
错误必须按稳定文本和 manifest 字段定位，不要通过跳过哈希或改写文件来“修复”。

### 谐波很慢

使用 release；只计算需要的 `h_max`；先在 IEEE13 验证频谱和输出，再扩到更大馈线。
debug 下 CIGRE-LV 整网谐波可能需要约 30 分钟，不应据此判断死锁。

## 8. 暂态仿真排查

### timeline 或 Dynamic 时钟失败

显式表入口检查 `timeline.time_s` 是否有限、非空并严格递增。DSS 入口检查 `h/step/stepsize`
是否始终为同一个正数，以及多个 `Solve` 的 `hour/sec/seconds` 是否连续。不要用非零
`Time=(hour,sec)` 重置掩盖回拨；当前 adapter 会 fail closed。

### 同一时刻出现重复结果

这通常是正确的动作边界，不是重复计算。故障投入/切除、保护到期、普通控制和 FRT 状态变化
可以在同一个 `time_s` 形成动作前后多个 `sequence`。按 `(time_s,sequence,身份列)` 排序和
连接，不要只保留每个时间的第一行或最后一行。

### 暂态运行成功但保护结果不对

同时检查：

1. `event.applied` 和 `reason` 是否表明输入动作真正执行；
2. `protection_state` 的量测、pickup、timer、operation、pending action 和 locked-out；
3. `device_state` 的保护 owner、有效连接和断开原因；
4. `device_protection_connection` 的 terminal/conductor/phase、owner 连接和聚合连接；
5. `solver_trace.converged` 以及残差是否在动作前后都有效。

Distance/TD21 只接纳完整三相端口和整端动作的有界子集。逐导体端口、DynamicEq/DynOut、VCCS、
用户 DLL、EMT 或未映射 Monitor 不会退化运行，而会返回稳定诊断。

### 暂态数值比较在事件附近放大

先用 OpenDSS/PSA 两侧事件的并集确定排除窗口，再比较其余稳态采样。当前已发布 Distance 案例
排除任一事件前后 1 个外部步长，TD21 排除任一事件前后 5 ms；窗口只用于数值统计，事件顺序、
次数、动作时刻和最终状态仍须单独比较。完整命令和 15 张结果解释见
[tensoreval 暂态参考](tensoreval_cli_reference.md#8-v12-暂态输出)。

## 9. 新脚本合入前检查表

- `.rss` 中解释了模型、分析、关键参数和输出；
- `--df` 顶层只有以分号结束的具名声明，结果绑定后没有追加裸变量表达式；
- 模型来源明确：独立脚本使用 `import_dss`，宿主 `--input` 注入时直接引用绑定名且不重复导入；
- 使用完整网络参数，没有依赖含糊的 legacy 短形式；
- 所有位置参数与 DSA reference 一致；
- 使用 AOE 策略时确认第 34 个 `strategy` 表、`TIME`/`STATIC`/`EVENT` 模式、目录 manifest 和侧车请求一致；
- OpenDSS 与 RSS 使用同一电气假设和单位；
- 基准按稳定键覆盖全部预期行；
- 容差来自同类 PSA 测试或有明确的数值依据；
- 直接 `tensoreval --df` 运行通过；
- 对应发布前集成测试通过；
- 大型谐波测试在 release 下运行；
- 暂态结果按 `time_s,sequence` 和设备身份列连接，并检查 solver/event/终态三类证据；
- 文档、案例和机器可读 catalog 同步更新。
