# 验证与故障排查

先按[工具总索引](README.md)确定当前执行路径，避免在不同输入和结果合同之间套用参数：

| 工具 | 先检查 | 继续排查 |
|---|---|---|
| `tensoreval` | RSS/DSS/bundle、功能与后端、具名表和导出 | 本页的解析、schema、求解与暂态章节；[主指南](tensoreval.md) |
| `tensoreval-hil` | `--scenario`、完整 RSS 或 `controller` 配置，策略报告与退出码 | [HIL 入口与结果](#hil-入口与结果排查)、[主指南](tensoreval-hil.md) |
| `tensoreval-helics` | capabilities/contract、案例资源、角色日志与联邦时间 | [主指南](tensoreval-helics.md)、[稳定错误码](catalog/helics-errors.json)和[兼容合同](tensoreval-helics.md#version-matching) |

RSS 脚本的验证分三层：语法和依赖图、DataFrame/分析契约、与独立基准的数值一致性。
“脚本能运行”只覆盖前两层；需要声明 OpenDSS 数值等价时，还必须完成第三层。
当前目录要求按[案例验收规则](example_acceptance.md)确定，不能把运行成功直接写成数值对标通过。
文档和目录的静态一致性检查不代替这三层实际执行；维护命令见[文档维护](README.md#文档维护与生成边界)。

## 1. 最小验证流程

先运行脚本：

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_power_flow.rss
```

再运行使用相同网络和分析类型的对照脚本：

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_daily_qsts.rss
```

谐波整网计算应使用发布版 `tensoreval`：

```bash
tensoreval --df sparrowzz/dss/basic/ieee13_harmonic.rss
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

manifest schema v2/v3 还会校验 `projection` 和 `managed.rss` 的哈希；v3 用于有序研究序列，
不能把多个阶段拆成彼此无状态的独立调用。命令行直接复放 bundle 时
执行 `main.rss`；zjudss V4 应读取 `projection.profile`、导入 DataFrame 资源后执行
`managed.rss`。受管入口出现 `.dss`、`import_dss`、`source_root` 或 URL 表示 bundle 合同损坏，
必须重新生成，禁止在服务器上补路径。

## 2. 当前案例的对照规则

发布前集成测试直接执行 `sparrowzz/dss/basic/*.rss`，并复用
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

1. 保留同一份 `.dss` 网络与需要验证的有序命令流；独立 Python/driver 按相同源顺序运行，
   不通过删除保护、计量或开关命令把未支持案例改成成功。
2. 固定 OpenDSS 版本、control mode、tap/state、负荷电压模型和求解模式；
   PSA 显式设 `line_model=exact`，默认 Modified 忽略线路两端并联导纳，不能用于原生一致性断言。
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

### CSV 无法保存 List/Struct 等嵌套列

`--result-dir` 默认使用 CSV。任一所选结果含嵌套 dtype 时，运行器在创建结果目录和文件前
返回“CSV 不能保存 List 等嵌套列”，求解成功也不会自动转成字符串。使用：

```bash
tensoreval --df --result-dir results --output-format parquet path/to/case.rss
```

命令行 `.dss/.rssbundle` 执行使用相同规则。也可先在 RSS 中显式投影成平坦标量列，
但不能通过丢弃物理身份或相信息来掩盖 schema 差异。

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
- IEEE9500 的零导体额定电流准入已补齐，Normal/Emergency 额定值分别保留为无运行限额语义；
  不能再把早期非正载流量诊断当作当前唯一阻塞。现仍有 Generator kVA 映射缺口；完整官方
  入口在锁定原生版本的 Normal/Newton 严格设置下运行 1000 次仍不收敛，不能将其输出当有效参考。
- DOCTechNote 的旧首诊断已被后续实现与发布覆盖：1_1、1_2、2_1 已按有界 Snapshot 合同发布，
  2_2 也已按单个永久相间故障与保护后重算合同发布。2_1 保留原始省略端子的开关动作和 9 个 DOC 保护开断；只在被动矩阵 Snapshot
  与未采样 `native_snapshot` 区域合同内接纳，Take/Save/自动能量采样等仍拒绝。
  当前边界见[DOC 2_1 证据](../rssbundle/docs/evidence/protection.md#doc-2-1)，
  [旧逐入口证据](../rssbundle/evidence/remaining_ordered_parity_2026-12-09.json) 只代表当时首诊断。

### `--study` 与 Snapshot 路由

| 现象或诊断 | 排查与处理 |
|---|---|
| `TENSOREVAL.DSS.CLASSIFY.STUDY_REQUIRED` | 源只有模型，未指定研究；完整模型可先用 `--dss-to-rss --study snapshot --check` |
| 无 Solve 模型加 `--study execution` 仍报缺 Solve | execution 不追加求解；需要单步稳态研究时使用 snapshot |
| `PSA.DSS.SNAPSHOT_EXECUTION.MODEL_REQUIRED` | 检查唯一 Circuit、原始无 Solve，以及最终单 epoch、Snapshot、Number=1；不能覆盖已有非 Snapshot 模式 |
| 传入 `--study snapshot` 却仍生成年度执行计划 | 源已有研究命令，当前实现优先按源分类；该参数不是强制覆盖开关 |
| `--study auto` 或 `--study yearly` 被拒绝 | 这两个值不存在；省略表示自动分类，年度方式由 DSS 命令或显式研究表定义 |
| 运行已有 bundle 时 `--study` 报联用错误 | 它只用于 `--dss-to-rss` 转换；重新构建符合目标研究的包 |

静态导入失败后转交执行计划不是忽略诊断；后者仍独立验证依赖、模型和状态语义。
先查看最终错误族，避免用删除控制/计量声明来强制静态导入。完整规则与例子见
[研究类型选择](dss_to_rss.md#study-selection)。

## 7. 求解和数值差异

### 原始 API 与高精度独立参考

发布状态须连同参考类型阅读。部分显式 Snapshot 使用 `psa/ci/refine_dss_reference.py`
基于原生元件导纳及声明参数计算高精度独立参考，保持固定 `1e-3` 完整端口门槛；
原始 OpenDSS API 的近零功率差异及原生算法不收敛证据另外保存。验收阈值未放宽不表示
参考数据未变化，也不表示原始 API 比较已经全部通过。

Celso 后续已按该口径发布；早期停止记录是历史证据。检查全部预期物理端口、绕组及控制
终态的覆盖，不只比较节点电压。高精度参考和 Python 属于离线验收工具，不是运行 bundle
的依赖。具体范围、原始限制和可重放证据以[发布清单](../rssbundle/docs/README.md#结果)为准。

### 原生 AOE 接口错误

`SolverBackendUnavailable` 表示实际 AOE 模型需要的优化后端未编入。`aoe-strategy` 与
`with_dsa_mumps` 不会自动启用 HiGHS；按模型需要补充 `eig-aoe/milp_highs-static` 或其他
已实现后端，构建示例见[原生工作流参考](native_workflow_reference.md)。

`aoe_workflow` 要求单行 spec、唯一非空 request_id、完整命令集合及有限数值；
`ds_pf_batch` 还检查绑定重叠、索引、目标类型和逐请求收敛；`ds_aoe_snapshot` 检查配置、
时钟、候选预算、真实物理反馈及提交约束。`batch_method` 使用 `normal|radial|newton`，
不能直接填 CLI 值 `newton-raphson`。这些接口尚无受管 schema，不要套用 QSTS 策略包参数。
输入与返回表详见[原生工作流参考](native_workflow_reference.md)。

### 混合研究 selector / 阶段错误

`ds_dss_study_sequence` 使用 `<index>.<result>`；`study_status` 是唯一不带阶段前缀的
全局结果，且必须显式请求。索引必须非递减，不能重复、缺失或请求初始化专用阶段的电气结果。
受管 `ds_study_sequence` 固定 48 参数，`sequence_request` 必须精确匹配
`study_index:u64,result:str`；每行只写一个不带阶段前缀的结果，不能把逗号列表塞进一格。

当前只注册 Snapshot→Direct/FaultStudy/Harmonic、FaultStudy→Harmonic；未注册的 Daily、
Yearly、Dynamic 等跨模式组合仍失败关闭。转换器的 `--study study-sequence` 要求至少两个
导入阶段，不会给纯模型补齐研究命令。任一阶段失败时不返回成功前缀，先检查阶段转换诊断，
再检查该阶段本身的对象/求解边界。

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
| `aoe_strategy_feature_disabled` | 当前 `tensoreval` 构建未启用 `aoe-strategy` | 用 `--no-default-features --features tensoreval-cli,with_tsa,with_dsa,aoe-strategy` 构建 |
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

DSS Dynamic 的时钟按秒字段逐拍累加并按小时进位，连续多个 `Solve` 共用累计时钟。
对标时使用实际输出时间与序号，不用 `start + tick * step` 重建保护到期时刻；
含 RMS 或波形 VCCS 的设备集对声明式 Fault 的正 `OnTime`，在实际采样时间严格越过后投入；零 `OnTime` 初始投入。
原样 HWDyn 在 Snapshot 后运行 125 步、步长 `0.002 s`、内部采样 `10000 Hz`，保留 4 个 Monitor；
`OnTime=0.1 s` 的首次投入采样为 `t=0.10000000000000007 s`，不能按理想十进制边界提前投入。

### 同一时刻出现重复结果

V12 基础结果中这通常是正确的动作边界，不是重复计算。故障投入/切除、保护到期、普通控制和 FRT 状态变化
可以在同一个 `time_s` 形成动作前后多个 `sequence`。按 `(time_s,sequence,身份列)` 排序和
连接，不要只保留每个时间的第一行或最后一行。

V13 `monitor` 是例外：它沿用 QSTS Monitor 的 `time`（秒）和
`monitor,element,terminal,phase,channel` 等身份列，不带 `sequence`；只在外部时点
（不含初始点）投影同刻最小 `sequence` 的设备状态。不能把该投影当成完整边界轨迹。
V14 `gfm_state` 使用 `time_s` 和 owner 身份，`island_status` 使用 `epoch,step,island`；
应按各自 schema 连接，不能为扩展表臆造 `sequence`。

### 暂态运行成功但保护结果不对

同时检查：

1. `event.applied` 和 `reason` 是否表明输入动作真正执行；
2. `protection_state` 的量测、pickup、timer、operation、pending action 和 locked-out；
3. `device_state` 的保护 owner、有效连接和断开原因；
4. `device_protection_connection` 的 terminal/conductor/phase、owner 连接和聚合连接；
5. `solver_trace.converged` 以及残差是否在动作前后都有效。

Distance/TD21只接纳完整三相端口和整端动作的有界子集。逐导体保护、未验证的VCCS保护/失电/孤岛、
用户DLL、EMT及未映射Monitor不会退化运行。Generator的有界Time域DynamicEq/DynOut已接纳，
出错时检查声明顺序、变量唯一绑定、两个DynOut顺序及原始RPN；PVSystem/Storage自定义方程仍拒绝。
表达式Monitor mode 3必须读取接受态变量／导数，不能拿重新求值结果或最终端流幅值替代。
严格精度下遇到初始化／耦合不收敛，应先核实显式数值预算进入`spec.max_network_iterations`，
不能把预算耗尽的残差直接判为浮点精度下限。配置方法见[动态CLI输入要求](tensoreval_cli_reference.md#6-dss-dynamicdynamics-输入要求)。
RMS VCCS 应检查严格 JSON `rms_dynamics`、正电流基值、单相标签或三相 `1,2,3` 顺序，以及外部参考电源连通性。
无前置 Snapshot 时，首预测阶段使用 CalcV 串联冷种子；有 Snapshot 时使用已收敛的交接电压，
对标时应保留原始求解顺序。RMS VCCS 的三相整端单次 Voltage Relay 读取真实相对地电压，动作后在同拍检查
实际端流、连接状态与六个动态状态；滤波后的 `Vrms` 用于设备动态状态观测。
DG_Prot_Fdr 的高精度原生正式门禁覆盖完整 9600 步、7,307,391 项，零失败，最大归一化误差 `4.219980826e-6`。
用户明确授权：仅当两侧 I0/I2 幅值均不超过 `1e-3 A`，以复数实部/虚部及幅值按原 `1e-3` 门槛验收；
原始相角的 5750 项失败仍留审计。其他角度、功率和近零 Q 门槛不放宽。
原生默认精度参考的 975 项失败另行保留，不能宣称默认精度全部通过；证据见[发布记录](../rssbundle/docs/history/publication-2026-12.md#vccs-protection-publication)。

### VCCS 波形参数或状态失败

检查 `current_source.waveform_dynamics` 是否为严格 JSON、绑定 `model="voltage_controlled"`，
并与 `rms_dynamics` 互斥。`base_voltage_v`、`sample_frequency_hz` 必须有限且为正；
`input_x/input_y`、`output_x/output_y` 必须分别非空等长且有限，两组横坐标严格递增，
用于 bp2 初始化反查的 `output_y` 严格递增或严格递减。单点保留原生常量语义；
`denominator/numerator` 非空等长且有限，分母首项严格为 1。

运行时窗口为内部采样频率除以设备基频的截断整数；窗口与每阶段样本均不得超过 `1e6`，
滤波器长度不得超过窗口，系数与样本运算预算不得超过 `1e8`，每步至少一次内部采样。
原生 PWL 顺序扫描中的近点 `1e-5` 是数学语义，不能用它放宽数值验收门槛。
参数 JSON 通过仅表示设备常数合法；基频、窗口及阶段预算仍由独立数学层复核，
端口与组合准入由网络适配层复核。不要为绕过运行错误而删除这些分层校验。
检查设备是否为单个波形 VCCS、单相标签 1/2/3，且具有强外部参考与正运行电流基值；
Independent 混用、DSS bp1/bp2 同引用的共享游标、多波形设备、三相波形、波形保护、
失电/孤岛/短路/谐波组合均未开放。typed 独立数组允许数值相同。

波形六状态依次为 `Vwave,Iwave,Irms,Ipeak,BP1out,Hout`；
仅出现波形时，`device_state` 增加可选 `vccs_model`（`rms`/`waveform`）区分六项数组，RMS-only 不增列。
Monitor 0/1/3 与既有 VI 投影使用真实端口；网络注入使用 `Irms*BaseCurr` 和实际端电压角，
不直接注入 `Iwave`。内部波形采样仍驱动相量网络，不表示 EMT。
排查预测／校正差异时，分别核对平方窗口及曲线游标、滤波历史及环形索引：前者在两个阶段均接纳，
后者仅由校正提交；波形初始化使用被动电流相角，RMS 初始化只读取第一相幅值。
开发维护的模块分工与候选缓冲约束见[波形动态合同](../../../psa/docs/opendss_electromechanical_transient.md#vccs-waveform-dynamics)。
两个动态字段均为空时旧稳态、RMS 列序及 serde 不变；40 表入口、30 张动态输入位置及 29/30/35 参数不变。
HWDyn 完整 125 步的 18,974 项固定 `1e-3` 检查已通过，默认原生参考也通过；
正式参考、负控制与离线运行证据见 [rssbundle 发布记录](../rssbundle/docs/history/publication-2026-12.md#vccs-waveform-publication)及其原生归档。

### V13 Monitor 或 V14 初始化交接失败

`ds_network_dynamics` 接受 29/30/35 参数。29 参数不能请求 `monitor`，30 参数的末尾是
`monitor`，35 参数再追加五张 Snapshot/GFM 交接表；不能把它们插到 `para` 之前。
动态 Monitor 对 PVSystem/Storage/VCCS terminal 1 的 mode 0/1/3 及 Fault terminal 1 的 mode 0
生成单独长表；VCCS 与普通 Line/Transformer 的 VI mode 16/32/48 和 residual 也可物化。
AutoTrans/Switch 的新增组合、action、显式采样及运行期修改等未表示的缓冲区生命周期继续拒绝。
新生成的 V13 受管入口须保留完整 16 表，并通过 `para.result` 显式选择全部结果；不能只按默认值返回电压。

V14 必须提供完整、身份匹配的 Snapshot 前序和交接，不能拿空表绕过校验。DSS 有界 GFM
生命周期要求恰好两次 Snapshot、其间一次已声明开关 Line terminal 1 动作、之后一次三相
Storage/PVSystem 的 GFM 激活再进入一次 Dynamic；其他组合会返回
`PSA.DSS.GFM.DYNAMIC_LIFECYCLE_UNSUPPORTED` 或相应拓扑诊断。发布 V14 bundle 还必须
提供正确的 `--locked-source-revision`；缺失或不匹配分别报
`GFM_LOCKED_REVISION_MISSING` / `GFM_LOCKED_REVISION_MISMATCH`。

求解成功后仍检查 `gfm_state` 与 `island_status` 的有效性、owner 和分类结果；
`psa_gfm_approx_v1` 是有界近似，不能将所有未收敛或限流状态重标为普通收敛。

### 暂态数值比较在事件附近放大

先用 OpenDSS/PSA 两侧事件的并集确定排除窗口，再比较其余稳态采样。当前已发布 Distance 案例
排除任一事件前后 1 个外部步长，TD21 排除任一事件前后 5 ms；窗口只用于数值统计，事件顺序、
次数、动作时刻和最终状态仍须单独比较。完整命令和各版本结果解释见
[tensoreval 暂态参考](tensoreval_cli_reference.md)。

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
- 暂态基础结果按 `time_s,sequence` 和设备身份列连接，V13/V14 扩展表按各自 schema 连接，
  并检查 solver/event/终态三类证据；
- 混合研究保留阶段身份，嵌套结果显式使用 Parquet 落盘；
- 文档、案例和机器可读 catalog 同步更新。

## HIL 入口与结果排查

先确定执行的是完整脚本、场景 TOML，还是 IEC104 文件试验。
同名 `hil.toml` 不保证结构相同；参数与路径基准见[HIL 输入参考](hil-input-reference.md)，
输出、退出码与复核范围见[HIL 结果参考](hil-result-reference.md)。

| 现象 | 检查方法 |
|---|---|
| `完整脚本输入需要启用 tensoreval-input feature` | 换用包含 `tensoreval-input` 的 HIL；标准场景的最小构建不包含完整 RSS 执行库 |
| `未知参数 --case` | 当前没有通用案例名选择器；单项案例用 `--scenario FILE.toml`，IEC104 用对应的 `controller --config` |
| 完整 RSS 不接受 `--out` | 完整脚本导出使用 `--result-dir`；场景和 IEC104 文件试验使用 `--out` |
| 场景找不到 DSS | 检查 TOML 所在目录到 `../models/` 的相对关系，不要把 `models` 复制进错误的层级 |
| RSS 的模型、曲线或策略资源找不到 | 按案例 README 进入正确的工作目录；`--hil-config` 不会改变脚本资源的解析基准 |
| 两份 `hil.toml` 不能互换 | 完整脚本同步配置、IEC104 配置和场景 TOML 分别由不同入口解析，按声明职责选择文件 |
| 运行退出 2 | 先看策略报告中的具体断言；通信丢包案例可能预期失败，其他未通过断言不能自动改记为通过 |
| `strategy` 输出中没有逐拍 CSV | 该模式只累计指标并输出策略报告；单馈线离线普通运行可改用 `strategy-trace` |
| 扫描目录没有逐案例 CSV | 扫描在根目录输出 `sweep_report.json/.md`，不承诺逐拍原始表；不要给扫描加 `strategy-trace` |
| 没有终端或通道审计 JSON | 在支持的单馈线离线普通运行或离线扫描中显式加 `--audit`，并保留 `Event`、`SwitchState` 结果表 |
| 同步 PLCC 注册超时 | 核对 HIL 的监听地址、PLCC 的 `--sync-peer`、`--bee-id` 及研究/模型绑定；该模式不使用 MQTT |
| IEC104 无法完成部署或 reset | 按案例目录启动配置指定的 PLCC，确认包含 `with_mqttd`；按 `run.log` 定位连接、配置、reset 或阶段回执失败 |
| 退出 0 但 `run.json` 是 `partial` | 检查是否指定 `--max-steps`；步数限制后的正常退出不等于完成全部时域 |

标准通信案例的 `matched_expectation` 与 `protection_passed` 必须分别解读。
通用 IEEE37 扫描的原有未通过断言见[场景现状](../hil/scenarios/README.md)，
不要通过降低定值、缩短时域或关闭断言把它们改称通过。

开发目录检查出现 `study sequence physical schema differs` 时，比较
[`catalog/dataframes.json`](catalog/dataframes.json) 的 `sequence_inputs` 与生产代码中的固定列序；
补齐已支持字段、dtype、单位和普通输入的继承合同，再运行目录校验与正反例。
不得通过放开未知列或跳过物理 schema 对照消除错误，也不能以目录校验代替真实数值回归。
