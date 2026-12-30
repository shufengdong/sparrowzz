# DSS 机器目录格式

本目录并列保存 `tensoreval --df` DataFrame 研究门面合同与 PSA HELICS 合同。RSS 调用方必须从同一版本同时读取：

- `functions.json`（schema version 2）：函数分派名、arity、规范参数组和结果名；
  `conditional_results` 列出需按各自条件请求的结果（当前为 QSTS AOE 策略侧车及加载收据），
  它们与原生 `*_RESULT_NAMES` 分离，但仍出现在 `results` 和门面的结果列表中；
- `study_facades.json`（schema version 2）：逐门面的参数位置、`inputKind`、`schemaRef`、结果映射和结果选择约束；version 2 增加基于启用行的结果条件例外及可选 `ignoredParameters`；
- `dataframes.json`（schema version 4）：输入、Struct 和结果 DataFrame 的完整执行 schema；version 4 正式发布机器规则联合类型，并规定只有 Struct 列可以声明 `card`。
- `case_projections.json`（schema version 2）：DSS 来源函数到 DataFrame 门面的投影 profile、projector 完整输出、门面输入/结果合同、bundle 结果映射与稳定诊断。

`study_facades.json` 是研究门面的入口索引，`dataframes.json` 是它引用的类型库。调用方禁止从函数名、参数名、Rust 源码、样例或说明段落推断执行事实。

`ds_harmonic_execution_plan` 的七类结果必须引用专用的
`result_frames.harmonic_execution_*` schema。它们把任意频率次数、实际频率、Solve 序号和连续
时钟发布为固定尾部列 `frequency_order`、`frequency_hz`、`step_index`、`time_s`；静态
`result_frames.harmonic_*` schema 仅属于 `ds_harmonic_study`，禁止混用。

## PSA HELICS 独立合同

HELICS 的协议为 `psa-helics-parquet-v1`，案例目录为 `dss/helics/catalog.json`。应用文档从
当前启用 `native-helics,mumps` 的类型注册表生成：主指南为 `tensoreval-helics.md`，
输入和结果各自保留参考页，机器 JSON 使用 `helics-` 前缀。

- [`helics-manifest.json`](helics-manifest.json)：三份 Markdown 与六份机器目录的哈希、字节数与章节索引，不包含清单自身；
- [`helics-document_index.json`](helics-document_index.json)：按稳定 section ID、文件和锚点检索；
- [`helics-engine.json`](helics-engine.json)：协议、版本、实际能力和公开命令；应与目标程序的 `cosim contract --json` 相同；
- [`helics-studies.json`](helics-studies.json)：研究可用性与完整输入/结果合同；
- [`helics-inputs.json`](helics-inputs.json)：模型/Data/Struct 输入、单位、主键和 `mutation` 变更边界；
- [`helics-results.json`](helics-results.json)：Snappy Parquet 结果及含 tick/phase 的完整复合主键；
- [`helics-errors.json`](helics-errors.json)：CLI 稳定错误码。

QSTS 在上述构建中可用；一微网案例仅投影 `mg1`，曲线须覆盖该变体的完整 tick 网格。
`study.time`、`study.pcc`、`study.roles` 的公共覆盖保持模板值，`scenario.events` 只允许空覆盖。
应用中编辑 PCC 经用户确认后由服务端组合为私有案例；命名输入的路径由 adapter 管理。
所有文件、哈希与索引须一并更新，保留其他引擎目录；校验命令为：

```bash
tensoreval-helics api-docs --layout helics --out sparrowzz/dss/docs --verify
```

文档按需读取的入口和实际应用流程见 [HELICS 文档](../tensoreval-helics.md#docs-overview)。
zjudss 集成约定为重启时读取并发布新的不可变资源快照，新研究使用当前快照、既有运行保留其
冻结身份；实际服务端的确认、CAS、权限及配额流程需另行验收，不能由本仓库 CLI 校验推断已实现。

## rssbundle 投影合同

`case_projections.json` 是案例导入的权威机器合同。启用 profile 的 `inputs` 和 `results`
必须逐字段等于目标 `study_facades.json` 门面；`resultMap` 描述来源函数的结果选择名，
`bundleResultMap` 描述 manifest 中旧脚本绑定名到目标结果名的映射。`managedEntry` 固定为
`managed.rss`。`compatibility.failClosed=true` 且必须提供 `stableDiagnostic`。

`manifest.study.results` 是原生 bundle 结果全集，`manifest.projection.results` 是 managed
门面实际选择的有序子集。启用 profile 的 selector 固定使用
`profile.resultMap(manifest.projection.results)`；不得从原生全集为 managed 调用生成未绑定结果。
新生成的 Dynamic bundle 在原生与受管入口使用同一版本的完整结果：V12 为 15 项，
V13 为 16 项（末尾含 `monitor`），V14 为 18 项。受管脚本通过
`selected_para = with_columns(alias("结果名列表", result), para)` 冻结与结果绑定一致的选择，
不能依赖只返回一张表的默认值。既有 V13 原生 16 项、受管仅选 V12 的 15 项的历史包继续兼容，
但新包不会再省略 Monitor。统一 `ds_network_dynamics` 的当前规范门面为 V14：35 参数、18 类结果；
运行时继续兼容 V12 的 29 参数/15 类结果和 V13 的 30 参数/16 类结果。V14 在 `monitor`
之后追加 `gfm_state`、`island_status` 两张结果；五张 Snapshot/GFM 交接表属于新增输入，
`dss_dynamic_plan_v14` 投影发布对应完整位置合同。
它不把 V13 `monitor` 的 `time` 键或 V14 岛状态的 `epoch/step` 键改成 V12 的时间键。

每个启用 profile 的 `projectorOutputs` 是 projector 返回 DataFrame 的完整有序合同，位置从 1
连续编号。每项必须包含 `id`、`alias`、`inputKind`、`schemaRef`、`required`、`position` 和
`disposition`：

- `facade_input` 必须另带 `targetInput`，并与 `inputs` 中一个输入唯一、同 schema、同角色地映射；
- `diagnostic` 是导入诊断资源，不声明 `targetInput`，也禁止注入目标研究门面。

`inputs[].id` 是与函数参数位置对应的稳定身份，`alias` 是宿主注入脚本时使用的默认变量名；
两者允许不同。`targetInput` 始终引用稳定 `id`，不能引用 alias。默认 alias 必须唯一，并且禁止与
门面的任何结果名冲突，不论该结果是否标记为 `recommended`。例如 `ds_fault_study` 的故障输入保持 `id=fault`、
`schemaRef=frames.fault` 和第 21 位不变，但使用 `alias=fault_input`，结果名仍为 `fault`。

`projectorOutputs` 必须覆盖 projector 的每一张返回表，包括零行表和尾部诊断表。宿主禁止按
固定数量截断、根据列名猜测，或把诊断表伪装成研究输入。例如 fault projector 的第 23 张表为：

```json
{
  "id": "import_diagnostic",
  "alias": "import_diagnostic",
  "inputKind": "data",
  "schemaRef": "execution_inputs.import_diagnostic",
  "required": true,
  "position": 23,
  "disposition": "diagnostic"
}
```

bundle manifest schema v2 的 `projection` 包含 `source_function`、`profile`、`projector`、
`target_function`、`managed_entry`、`status`、`stable_diagnostic` 和有序 `results`。每个结果项
明确给出 `source`、`target` 和无冲突的 `binding`。`managed.rss` 只引用已注入 DataFrame
别名；DSS 文件与 `main.rss` 是可审计导入来源，不是受管研究的运行依赖。

```json
{
  "projection": {
    "source_function": "ds_dss_execution_plan",
    "profile": "dss_execution",
    "projector": "project_dss_execution_plan",
    "target_function": "ds_execution_plan",
    "managed_entry": "managed.rss",
    "status": "enabled",
    "stable_diagnostic": "PSA.DSS.PROJECTION.INVALID",
    "results": [
      {"source": "voltage", "target": "bus_phase", "binding": "result_voltage"}
    ]
  }
}
```

统一执行 profile 不再通过函数名区分 radial 与 Newton。bundle 必须提供一个经过哈希校验的
`inputs/para.parquet`，当前生成器把 `solver` 冻结为 `radial` 或兼容矩阵路由 `newton`、
`line_model` 为 `exact`，并按
原顺序冻结 `result`。目录只允许这个 `para` Struct 覆盖 projector 的同名输出；任何模型表或
数据表 alias 冲突都以 fail-closed 方式拒绝。上述是现有发布 bundle 的冻结参数；通用参数卡的
`solver` 缺省保持省略，不能自动补 `newton`。直接调用无 `solver` 且 `algorithm=radial` 时走辐射状，
其余走兼容矩阵路由；实际算法依次取显式 `algorithm`、DSS 源设置、Normal 默认值。省略
结果选择时默认返回 `bus_phase`。

直接参数解析另接受固定 Normal 的 `solver=normal`；不能据此把既有 bundle 中的 `newton`
解释为完整 Newton 算法。生成器选择显式 Normal 或 Newton 时，通过 `algorithm` 列冻结
`current_injection` 或 `newton`；auto 未覆盖时仍可继承逐 epoch 的源算法。

`island_status` 仅在非辐射状的 authoritative buffered 路径可用；请求它或计划本身要求
权威孤岛状态时，`execution_trace` 不可用。DirectFault 继续只提供 `bus_voltage`、`bus_phase`、
`branch_flow`、`fault_state`、`execution_trace`、`diagnostics` 和 `events`。source facade 会从值本身
识别本地路径、`file:` URI 和 HTTP(S)，传输方式不会改变求解器选择。

当前源函数与受管门面的结果可用性合同通过 `solverWhenOmitted` 描述省略 solver 的路由：
先对 `para.algorithm` 去除首尾空白并忽略 ASCII 大小写，`radial` 进入辐射状，其余进入兼容矩阵路由。
该合同不再使用简单的 `solverDefault`；矩阵路由的实际算法仍按显式算法、源设置、Normal 默认值选择。
普通与 DirectFault 结果列出三种 solver，权威孤岛结果列出 `normal` 和 `newton`。既有 bundle 的
`case_projections` 保留已冻结的路由和参数身份，不由本次目录更新重新解释。

宿主必须先以 `projector` 对 `source.entry` 做一次导入，严格按 `projectorOutputs[].position`
解释返回值；将 `inputKind=model` 的表写入模型版本，将 `data|struct` 写入可替换本地资源，保存
`disposition=diagnostic` 的导入诊断，再按 `targetInput` 和 `inputs[].position` 注入默认 alias。
结果卡使用 manifest 的 `results[].target` 写入 profile 声明的 selector；最终输出资源名使用
`results[].binding`。宿主禁止把 `source.entry` 或 `source.root` 传给受管脚本。

截至 2026-12-20，245 个发布 manifest 的投影均为 `enabled`，按实际 profile 统计如下。
该统计是发布输入身份和路由分布，不表示本次重新执行全部案例。

| profile | 数量 | manifest 中的求解器分类 |
|---|---:|---|
| `dss_execution` | 183 | 137 个 radial、44 个 newton-raphson、2 个 normal |
| `dss_snapshot_execution` | 28 | 25 个 newton-raphson、3 个 normal |
| `dss_dynamic_plan_v1` | 7 | 由动态研究合同决定 |
| `dss_dynamic_plan_v14` | 3 | 带 Snapshot/GFM 交接 |
| `dss_study_sequence_v1` | 7 | 按各研究阶段决定 |
| `dss_static_radial_v1` | 9 | radial |
| `dss_static_newton_v1` | 6 | newton-raphson |
| `dss_fault_study_v1` | 2 | 由短路研究合同决定 |

`dss_harmonic_plan_v1` 当前没有独立发布案例；有序序列中的谐波阶段不另计为独立 bundle。
AutoAdd/RelCalc 的新 bundle
会发布 `disabled` profile 与 `TENSOREVAL.RSS.BUNDLE.PROJECTION_UNAVAILABLE`，不会生成近似研究。

单 PV Watt-Var 原始无 Solve 模型通过显式 Snapshot 发布，沿用 `dss_static_newton_v1`；
受管目标为 `ds_newton_raphson_pf`，无需新增投影 profile。十三个 VARMAX 工作点的双入口数值门禁
及原位／改名搬移证据见[发布记录](../../rssbundle/docs/evidence/pv-controls.md#wattvar-singleton)。

原始无Solve且含SwtControl的Civanlar模型通过显式Snapshot发布，使用
`project_dss_snapshot_execution_plan`／`dss_snapshot_execution`，复用同一40表 `ds_execution_plan`。
新profile只改变导入语义与身份，其他ABI及冻结参数合同与 `dss_execution` 相等；不能通过普通计划
投影默默补研究。模式复位与真实Normal的边界见
[Civanlar记录](../../rssbundle/docs/evidence/feeders.md#civanlar-snapshot)。

调用方 Snapshot 要求原始无 Solve、唯一 Circuit，内存追加裸 Solve 后仍须满足单 epoch、
Snapshot、Number=1。静态 21 表与执行计划 40 表的选择、源命令优先级及参数示例见
[研究类型选择](../dss_to_rss.md#study-selection)。上一批 12 个入口中 11 个来自无研究命令的
完整模型，1 个来自原 unsupported；不能把全部增长解释为未支持设备模型已实现。

2026-12-09 新增的 CIM IEEE13、北美低压网 Master／SecPar 使用 `dss_execution`，同时冻结
`solver=newton`、`algorithm=newton`、`line_model=exact`。路由数量按 manifest 统计，不能只凭
旧 `solver=newton` 名称推断所有既有案例的实际数值算法。完整数值和搬移证据见
[发布清单](../../rssbundle/docs/README.md)。

## AOE 策略合同与已知边界

通用 `ds_qsts` 与固定 `ds_radial_qsts`、`ds_newton_raphson_qsts` 三种 QSTS 门面的完整 arity 为 34，兼容旧 33 参数调用；第 34 位引用 `frames.strategy`，
输入类别为 `data`。来源列为 `strategy_dir` / `strategy_url`，本地共享根为 `strategy_root`，
另有 `enabled` 和 `strategy_id`。未使用的来源列和远程行的根允许为 null；单行 ID 也
允许为 null，多行 ID 仍须非空且唯一。输入列可空不等于任意来源组合均合法。

四张策略结果引用 `qsts_outputs.strategy_summary`、`strategy_step`、`strategy_audit`
与 `strategy_source`，都在显式请求时交付。前三张要求策略启用；加载收据不要求有启用
策略，无启用策略时返回保留类型的空表。四张表都与 Rust 构造器校验列顺序，审计和
收据各有列顺序漂移的拒绝测试；收据合同标识为 `psa.aoe.strategy.source.v1`。

AOE 包使用单独的 manifest 格式 `psa.aoe.strategy.bundle` / `schema_version=1`，与
本目录 JSON 的 schema version、rssbundle manifest v2 不是同一种版本。旧 AOE v1/v2
需要[显式迁移](../aoe_custom_strategy.md#策略包格式)，不能作为当前格式直接读取。
当前模型清单字段为 `control_models`，控制模型子目录为 `aoes/`；旧字段 `models` 不再接受。

三种 QSTS 的 `execution_trace` 仅在 `fault` 非空且没有启用策略行时不可用。
该条件由 version 2 的 `conditional_unavailable.when` 与 `unless` 共同表达，详见下节。
远程 HTTPS 成功路径等价性和完整严格静态门禁也应与 catalog 结构检查分别验收。

## 结果条件合同（study_facades version 2）

消费者必须先检查 `study_facades.json.schema_version == 2`；新版消费者拒绝 version 1，
仅支持 version 1 的旧消费者也必须拒绝 version 2，不能忽略 `unless` 后继续执行。
version 1 无法完整表达启用策略时的故障与轨迹组合，不能作为此版本的兼容合同。
其余三个 catalog 的格式版本不变；AOE 策略包自身仍为 `schema_version=1`。

```json
{
  "type": "conditional_unavailable",
  "result": "execution_trace",
  "when": { "input": "fault", "nonEmpty": true },
  "unless": {
    "input": "strategy",
    "anyEnabledRow": { "field": "enabled", "default": true }
  }
}
```

`conditional_unavailable` 只允许 `type`、`result`、`when` 和可选的 `unless`。
`when` 必须且只能含 `input` 与布尔 `nonEmpty`，按指定输入的行数是否大于零比较。
`unless` 必须且只能含 `input` 与 `anyEnabledRow`；后者必须且只能含 `field` 和
布尔 `default`。`input` 引用门面的稳定输入 id；`field` 必须引用该输入 schema 的
布尔列。所有未知字段、未知输入、未知列和错误类型均拒绝，不能静默忽略。

结果不可用的条件为 `when 为真且 unless 不为真`；省略 `unless` 时只判断 `when`。
`anyEnabledRow` 按完整输入表求值：

- 输入整体省略或零行时为假；因此旧 33 参数调用和空策略表仍受原生故障/轨迹限制。
- 非空表缺少整个 `enabled` 列时，每行使用 `default=true`，因此存在启用策略。
- 列存在时，每行必须为非 null 的布尔值；任一 `true` 即为真，全 `false` 为假。
- 所有行均须完成类型校验；不能因前一行为 `true` 而跳过后续非法值。

生成器须先按输入 schema 验证表结构与取值，再执行结果条件。`validate_catalog.py`
提供宿主可导入的参考执行入口 `unavailable_results(study_facades, dataframes,
function, input_rows)`：`input_rows` 是以输入 id 为键、行字典列表为值的映射，返回
不可用结果名的集合。缺省输入用缺省键或空列表表示；列缺省须在所有行省略该键，
列存在时每行均须提供该键。它校验版本和条件结构，并执行上述行语义，不替代完整
输入校验或潮流求解。该入口的行为回归覆盖两种 QSTS 的空表、全禁用、启用、缺省列
和多行混合情况，以及 null、错误类型和未知条件字段的拒绝。
参考执行器可以与 catalog JSON 独立分发，无需 Rust 源码；宿主导入模块后自行读取并
传入同一发布版本的两个 JSON 对象。模块中的默认路径仅用于完整主仓库的完整性校验，
独立分发时不能调用依赖源码、rssbundle 和其余文档的 `main()`。

## 执行合同与展示字段

下列字段属于执行合同，修改后必须视为 schema 变化：

- `study_facades.resultConstraints` 及其条件和例外谓词；
- `dtype_grammar`；
- `contract.kind`、`rowCount`、`shape` 和 `columnPolicy`；
- `columns` 中的顺序、`name`、`dtype`、`required`、`nullable` 和 `unit`；
- `stableKeys`、`sortKeys`、`columnAliases`、`allowedConversions` 和 `rules`；
- Struct 列的 `card`；
- `discriminator`、`variants`、`base_schema` 和 `baseMerge`。

`title`、`description`、`note`、`context`、`differences` 以及列说明用于展示。展示文字可以调整，不能覆盖或补充缺失的执行合同。`contract.source` 是可审计的源码或测试依据，也必须指向仓库内真实路径或已登记的虚拟源码 URI。

## dtype grammar version 1

`dataframes.json.dtype_grammar` 是唯一合法类型语法。语法为：

```text
dtype := primitive | semantic | constructor "<" dtype ">"
```

原子类型包括 `str`、`bool`、`i32`、`u8`、`u32`、`u64` 和 `f64`。一元构造器包括：

- `list<T>`：Arrow `List<T>`、Parquet `LIST<T>`；元素不可为 null，整格是否可为 null 由列的 `nullable` 决定；
- `matrix<T>`：物理表示仍为 Arrow/Parquet 一维 List，逻辑上按行主序扁平编码；矩阵维度由字段规则、相数或配套表决定。

语义类型包括：

- `u32_semantics`：上传时可接受可无损转成 `u32` 的 `u32/u64/i32/f64`，数值必须有限、非负、为整数且不超过 `u32::MAX`；规范落盘类型是 Arrow `UInt32`；
- `u32_or_list_bool`：电容器 `states` 可使用已投入步数 `UInt32`，或使用按物理步顺序排列的 `List<Boolean>`；一个上传列只能选择其中一种物理形态；
- `f64_or_list`：同一上传列选择标量 `Float64` 或 `List<Float64>` 物理形态，具体广播规则由字段合同决定；
- `f64_or_matrix`：标量 `Float64` 或行主序扁平 `List<Float64>`；
- `str_or_list`：标量 Utf8 或 `List<Utf8>`，标量逻辑上是一项列表。

一个 Arrow/Parquet 列必须选择一种物理形态；语义联合类型不允许同一列逐行混用物理 dtype。`upload_conversions` 给出唯一允许的受控转换。未登记类型、非法泛型和隐式有损转换必须拒绝。

## 通用 DataFrame contract

每个被门面直接或通过 `base_schema` 间接引用的 schema 都有 `contract`：

```json
{
  "kind": "model|data|struct|result",
  "rowCount": "zero|one|zero_or_one|zero_or_more|one_or_more",
  "shape": "uniform|discriminated",
  "columnPolicy": {"mode": "closed|open|dynamic", "unknownColumns": "forbidden|ignored"},
  "columns": [],
  "stableKeys": [],
  "sortKeys": [],
  "columnAliases": {},
  "allowedConversions": [],
  "rules": [],
  "source": []
}
```

`columns` 是规范列顺序。每列必须显式给出：

- `required`：该列是否必须存在；
- `nullable`：列存在时单元格是否允许 null；
- `dtype`：dtype grammar 中的合法类型；
- `unit`：物理单位，或字面值 `not_applicable`。

`required=false` 与 `nullable=true` 含义不同：前者允许整列缺失，后者允许已有列中的单元格为 null。缺字段既不表示“尚未记录”，也不表示“不适用”。不适用必须显式写为 `not_applicable` 或由 variant/规则禁用。

当前输入解析器普遍使用 open column policy：未知列被明确标记为 `ignored`。结果表使用 closed policy：未列出的结果列不属于合同。若以后出现动态列，`mode=dynamic` 必须同时发布可解析的生成规则。

`stableKeys` 表示行身份键，`sortKeys` 表示规范排序键；空列表表示该 schema 没有发布稳定键或排序承诺。`columnAliases` 从允许的上传别名映射到规范列名。别名不会成为额外结果列。

## 门面忽略参数（study_facades version 2）

每个门面可在顶层声明 `ignoredParameters`，格式为输入 **ID** 到字段名数组的对象，例如
`"ignoredParameters": {"para": ["algorithm"]}`。缺省等价于空对象；旧 snapshot 未声明时仍可读取。
它表示该字段对本门面不生效，参数卡应隐藏并禁用对应字段；保留原始参数值和模板，
不能通过删列或重写值改变输入资源。该声明只作用于当前门面，不修改共享 Struct schema。

键必须引用本门面已有的 `inputKind=struct` 输入 ID，值必须为其中已存在字段的唯一非空名称数组。
未知输入、非 Struct 输入、未知或重复字段、错误类型和与任何结果 selector 字段冲突的声明均须失败关闭；
结果条件的 selector 使用输入 alias；忽略字段的冲突检查同时识别 ID 与 alias，不能用两者差异绕过。
非空 `ignoredParameters` 属于门面合同，必须进入门面 hash；消费者不得凭函数名推断忽略字段。

固定静态门面 `static_power_flow_radial`、`static_power_flow_newton` 与固定 QSTS 门面
`qsts_radial`、`qsts_newton` 均声明 `{"para":["algorithm"]}`，分别固定前推回代法或完整 Newton，
参数不能切换算法。通用 `ds_pf` 与 `ds_qsts`（门面 `id=qsts`、`family=qsts`）保留
`para.algorithm`，缺省 Normal；`normal` 与 `current_injection` 同义，另接受 `radial`、`newton`，
算法值去除首尾空白并忽略 ASCII 大小写。Normal/Newton 需要 Native 稀疏后端。完整规则详见
[静态潮流参考](../dsa_function_reference.md#3-静态潮流)。

## Struct 参数卡

`kind=struct` 的 `rowCount` 只能是 `zero`、`one` 或 `zero_or_one`。每个 Struct 列都必须带有完整
`card`。`kind=model|data|result` 的列禁止声明 `card`；这些表由模型版本或普通数据资源提供，
不能被参数卡片解释。

```json
{
  "default": {"state": "value|required|omitted", "value": 100},
  "unit": {"state": "value|not_applicable", "value": "s"},
  "range": {
    "state": "bounded|not_applicable",
    "minimum": 0,
    "maximum": null,
    "minimumInclusive": false,
    "maximumInclusive": false
  },
  "enum": {"state": "values|not_applicable", "values": []},
  "visibleWhen": {"state": "always|condition", "when": {}},
  "enabledWhen": {"state": "always|condition", "when": {}}
}
```

默认值状态不可省略：

- `value`：省略字段时解析器采用给定值；
- `required`：用户必须填写，没有默认值；
- `omitted`：省略表示 `None` 或交由外部上下文，不存在隐含值。

`rules` 保存跨字段约束。version 4 的规则联合类型包括 `positive`、`nonnegative`、`range`、
`compare`、`conditional_compare`、`conditional_required`、`conditional_enabled`、
`conditional_ignored`、`conditional_empty_input`、`mutually_exclusive`、
`mutually_exclusive_groups`、`length`、`length_equal`、`equal_length`、`paired_presence`、
`unique`、`unique_items`、`unique_csv_items`、`finite`、`requires`、`forbidden`、`enum`、
`strictly_increasing`、`positive_contiguous`、`contiguous_zero_based`、`exactly_one_variant` 和
`cross_table_dense_matrix`。未登记的规则类型必须拒绝。规则引用的本 schema 字段必须存在；
涉及另一个门面的输入时使用 `input` 明确标识，禁止仅靠文字说明。

`contiguous_zero_based` 的结构固定为：

```json
{"type": "contiguous_zero_based", "field": "snapshot_index"}
```

它禁止其他字段。`field` 必须是 schema 中真实存在的无符号整数列（`u32`、`u64` 或
`u32_semantics`）。非空表中该列必须从 0 开始、严格递增且相邻值差恰好为 1；空表是否允许只由
该 schema 的 `rowCount` 决定，规则本身不改变行数约束。

`dataframes.json` 从 version 3 升到 4，是因为规则联合类型和非 Struct `card` 禁令会改变消费者
是否接受合同；`case_projections.json` 从 version 1 升到 2，是因为 `projectorOutputs` 成为启用
profile 的必需执行字段。消费者必须按版本 fail closed，不能把新字段静默塞回旧版本语义。

## 多形态表

`shape=uniform` 禁止声明 discriminator 或 variants。`shape=discriminated` 必须声明两者：

- `discriminator.source=column`：由真实列值选择；
- `source=presence`：由一组字段是否出现选择，并以 `synthetic=true` 表明判别字段不是上传列；
- `source=external_struct`：由同一门面的另一个 Struct 字段选择。

每个 variant 有稳定 `id`、机器 `when` 条件，以及 `required`、`optional`、`enabled` 或 `sideSchemas`。这些字段和侧表引用都必须存在。`relay`、`reactor`、`transformer`、动态事件、状态估计量测和 Monte Carlo replay 表均按此格式发布，不需要调用方从自然语言或名称猜测行形态。

## base_schema 合并

`base_schema` 只能指向同一 `dataframes.json` 中 `<catalogSection>.<schemaName>` 两段式顶层 schema。禁止指向 `columns`、`required` 等嵌套对象或数组。

继承 schema 必须声明：

```json
"baseMerge": {
  "order": "base_then_local|local_then_base",
  "override": "forbidden"
}
```

解析时递归展开整个继承闭包。`base_then_local` 先放基类列再放本地列；`local_then_base` 用于保存前缀列。任何重名列均为冲突，不能覆盖 dtype、nullable、单位或顺序。未知引用和循环也必须拒绝。QSTS 结果通过该规则继承静态或状态结果的完整列合同，而非只继承列名。

## 完整性与发布检查

Model、Data、Struct 和 Result 合同都必须包含非空的解析后列集、合法 dtype、显式单位和 source。Struct 还必须能独立生成参数卡；Result 必须能在不读 Rust 源码的情况下生成 Arrow/Parquet schema。

从 eig-rs 根目录运行：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/docs/catalog/validate_catalog.py
PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/docs/catalog/test_validate_catalog.py
```

校验器遍历 `study_facades.json` 的全部门面及传递 `base_schema` 引用，还扫描全部 rssbundle
manifest、`managed.rss`、结果映射和文件哈希。目录发布要求两个命令均通过且完整性诊断为零。
当前目录为 33 个 DSA 函数、20 个门面、245 个 bundle；既有校验测试为 99 项。
校验器不执行全部仿真，也不覆盖未登记为 DSA 门面的直接整表扩展，如
`aoe_workflow`、`ds_pf_batch`、`ds_aoe_snapshot` 及 TSA 入口；这些接口的直接调用合同见
[原生工作流参考](../native_workflow_reference.md)和[RSDss 参考](../rsdss_function_reference.md)。
通过检查不表示运行服务已
加载新目录；消费端须以匹配 binary 和资源树重启并发布新 snapshot，旧 snapshot 不热更新。

## 有序研究序列 v1

`dss_study_sequence_v1` 发布 `ds_dss_study_sequence(path, [source_root], selector_or_para)`、
`project_dss_study_sequence(path)` 和路径无关的 `ds_study_sequence` 门面。
投影器与受管门面共享恰好 48 张位置表，包括带类型的空设备族和诊断表。
`sequence_inputs` 发布全部物理列和类型。`para` 的必需列仍为 `line_model:str`，值为 `exact`；可选列为 `solver:str`、`algorithm:str`、
`max_iter:u32`、`max_control_iter:u32`、`tol:f64`。sequence 与 execution 的 `solver` 均接受
`normal`、`radial`、`newton`，忽略 ASCII 大小写但不去除首尾空白；参数卡默认 `state=omitted`。
`normal` 固定 Normal，`radial` 固定辐射状，两者均拒绝冲突的 `algorithm`；旧 `newton` 是兼容矩阵路由，
可搭配 Normal/Newton。省略 `solver` 且显式 `algorithm=radial` 时走辐射状，其余按显式算法、
各阶段 DSS 源设置、Normal（`current_injection`）默认值依次选择。`solver=auto` 与
`solver=newton_raphson` 无效。`algorithm` 的四值枚举去除首尾空白并忽略 ASCII 大小写。详见
[有序研究参考](../dsa_function_reference.md#有序-study-sequenceds_dss_study_sequence--ds_study_sequence)。

linked 结果选择器使用 `<index>.<result>`，例如
`study_status,0.bus_phase,1.fault_result,2.bus_voltage`；也可由参数表的 `result` 代替结果字符串。
受管选择使用固定列为 `study_index:u64`、`result:str` 的 `sequence_request`；第 0 阶段的
`bus_phase` 行表示请求 `0.bus_phase`，同一阶段的多个结果分别占行。
按投影阶段 ID 发起请求时选择该阶段的默认结果；空请求为每个产出结果的阶段选择一张默认表。
`study_status` 行使用任意有效阶段号，选择唯一的整序列状态表。

结果保留选择器顺序，阶段号须非递减。空项、未限定阶段、重复、未知、阶段不存在或阶段逆序
的选择器均失败。所有阶段执行成功后才返回表；任一阶段失败不返回部分结果。
`study_status` 包含初始化阶段，且仅在显式请求时返回。既有 schema v2 bundle 的结果列表不变。

`execution.bus_phase`、`harmonic.bus_voltage` 等带族前缀的目录名仅用于区分 schema。
调用方按 `publicName` 和 `selectorTemplate` 生成 `0.bus_phase` 等公开选择器；不能把目录键
直接当成运行时选择器。缺省对每个产出结果的 Snapshot/Direct/Harmonic 阶段选择
`bus_voltage`，FaultStudy 阶段选择 `fault_result`，不会隐式追加 `study_status`。

已有执行投影还发布可省略但不可为 null 的 String 列 `execution_epoch.solve_kind` 和
`storage.port_model`。当前投影器会生成这两列；旧注入表可以省略，分别使用解析器默认值
`snapshot_or_qsts` 和 `PQ`。

`frames.current_source` 与 `sequence_inputs.current_source` 发布可省略、可为 null 的
String 列 `model` 和 `rms_dynamics`。`model` 缺列或 null 默认 `independent`；非 null 值
严格接受 `independent` 和 `voltage_controlled`，区分大小写且不去除首尾空白。
`rms_dynamics` 缺列或 null 保持旧独立源/稳态行为；非 null 值为严格 JSON，仅允许与
`voltage_controlled` 绑定，字段、单位、有限性和归一化约束见
[电源输入合同](../dataframe_schema_reference.md#voltage_source-与-current_source)。
执行计划及谐波快照通过 `base_schema` 继承两列；有序研究序列的封闭列集显式保留两列，
精确兼容旧表缺列，不放宽其他 schema；`i_angle` 的单位均为 rad。

有界 RMS 动态采用真实一相端口或三相正序方向；HWPLL/HWPLL3 原始完整轨迹已通过固定 `1e-3` 门禁并发布。
30 张输入表和 16 张结果表在原位、搬移、受管及隐藏 DSS 的离线运行中逐字节一致。
三相整端单次 Voltage Relay 及 VI mode 16/32/48/residual 已由原样 DG_Prot_Fdr 的完整 9600 步验收覆盖，
其近零序电流策略和默认/高精度原生边界见[发布记录](../../rssbundle/docs/history/publication-2026-12.md#vccs-protection-publication)。
HW 波形、其他未验证保护、失电、孤岛、独立电流源混用、短路及谐波组合继续显式拒绝。
`network_dynamic_v12_device_state` 仅在存在真实端口观测时可追加 `phase`、`vccs_states`、
`v_re/v_im/i_re/i_im` 可选 List 列，基础列和封闭列策略不变；电流流入元件为正。
VCCS 六状态依原生公开号输出，mode 3 的第五、第六通道唯一化为 `NA[5]`、`NA[6]`；
Fault 的真实端口仅用于 terminal 1 mode 0，不复用 VCCS 状态。

HELICS 输入注册表同步声明可选 `rms_dynamics`，QSTS 应用保留参数不代表开放动态执行。
生成目录与哈希须使用启用 `native-helics,mumps` 的生成器统一更新；
注册表变更本身不证明生成目录已刷新，也不构成原生轨迹对标证据。

## DataFrame 整表辅助能力

`functions.json` 同步登记 `df(expr...)`、`rename/rename_columns(old,new,frame)` 及
DataFrame 参数位置的 `<frame>_columns` 列名表兼容引用。`rename` 不是普通列表达式函数，
顶层要求恰好三个参数；列名表引用也不是可独立调用的函数。完整用法见
[RSDss 函数参考](../rsdss_function_reference.md)。目录登记不等于服务端旧 snapshot 已加载
这些能力，宿主仍须消费匹配版本的函数目录。

`with_tsa` 的 `ts_import_case`、`ts_runpf`、`ts_runopf`、`ts_time_series` 属于独立的直接
引擎能力，当前这组 DSA 函数与受管门面目录没有登记对应 TSA 合同。直接脚本可以按
[RSDss 函数参考](../rsdss_function_reference.md)调用，目录驱动产品不能据此自动推断支持。

## 历史发布记录

以下数字和停止边界描述当批发布时的状态，不覆盖上文当前统计及后续案例证据。

### 2026-12-09 ExpControl完整五段

原始 `Examples/ExpControl/Master.dss` 已发布，复用 `dss_execution`／40表 `ds_execution_plan`，冻结Newton／exact。
五段各86400步，完整432000时点V/I/PQ、25最终节点及五段源／损耗通过固定1e-3原生门禁。
新增单相动态限单PV相对中性点、Daily／Static、固定续算步长、PreferQ=false和LimitCurrent=false；零Qmax及其他调度组合继续拒绝。
Clear重建声明和控制状态，普通Solve续算；原位和独立改名搬移的Parquet逐字节一致。
该批发布时为208个bundle、全部可投影、0禁用；后续发布数量见上文完整性检查及后续记录。
详见[发布证据](../../rssbundle/docs/evidence/pv-controls.md#expcontrol)。


2026-12-10新增DOC `Examples/DOCTechNote/1_1.dss` 原始两阶段，该批发布后为209个bundle。
复用 `dss_execution`／40表执行门面，冻结Newton／exact；未采样Snapshot区域使用可选
`zone_policy=native_snapshot`，默认legacy与可空字段合同保留；Take／Save／自动采样／负荷调整拒绝。
完整数值和实际Parquet门禁见[发布证据](../../rssbundle/docs/evidence/protection.md#doc-1-1)。


2026-12-10继续新增DOC `1_2.dss`，该批发布后为210个bundle；仍复用 `dss_execution`／40表，
冻结Newton／exact，无新profile或schema。两阶段原生参考与实际Parquet证据见
[1_2记录](../../rssbundle/docs/evidence/protection.md#doc-1-2)。该批发布时2_1的省略端子与保护后开断计量
边界尚未开放；随后已验证的支持范围见下一条2_1记录。


2026-12-10新增DOC `2_1.dss`，当时211个bundle；复用 `dss_execution`／40表与Newton／exact。
本例包含9个DOC开断和开断计量边界，未增加profile、参数位置或schema字段。
计量策略仍只开放未采样单步Snapshot；开断边界仍保留，按原生规则分配另一侧区域。
已验证的Line活动端子在执行投影下放，源原文与事件保留，未知上下文继续拒绝。
证据见[2_1记录](../../rssbundle/docs/evidence/protection.md#doc-2-1)。

2026-12-10新增DOC `2_2.dss`，当时212个bundle；复用 `dss_execution`／40表与Newton／exact。
本例76保护器执行35个DOC／过流开断，单个永久同母线相间故障在隔离后电流为零；无新profile、参数位置或schema字段。
原生、真实Parquet及独立改名搬移证据见[2_2记录](../../rssbundle/docs/evidence/protection.md#doc-2-2)。

2026-12-10新增RunVplot，当时213个bundle；复用dss_execution／40表及Newton／exact，未增加schema字段。
本例显式补同目录官方主文件别名，不能据此声明任意缺失依赖自动补齐。详见[证据](../../rssbundle/docs/evidence/candidate-followup.md#runvplot-ckt5)。

2026-12-10新增SeasonTarget基础Snapshot，当时214个bundle；复用dss_execution／40表及Newton／exact。
没有新增季节控制schema或年度默认映射；与StorageController／EnergyMeter的季节组合保持拒绝。
见[发布与停止证据](../../rssbundle/docs/evidence/candidate-followup.md#season-base)。

该批最终目录门禁为214启用／0禁用、完整性零诊断；当时98项Python测试通过。年度失败探针不进入正式案例或数值通过清单。

逆变器动态表达式继续使用原30表输入与16表结果。`frames.ibr/storage` 的可选 `dynamic_expression`
采用严格JSON String，分别配对PV/Storage表达式标签；`ibr.dynamic_panel_profile` 保存固定Daily STEP，
`load/storage.dynamic_snapshot_operating_point` 分离Snapshot初值与动态命令。固定序列v1的对应表保留这些
可选列并兼容旧缺列。V13 当前还支持内置 GFL 储能与独立 PV 的真实前奏接受包，使用可选
`spec.storage_snapshot_initialization` 和逐设备 `dynamic_snapshot_operating_point`，绑定相同网络、时钟及实际状态。
V14 纯 Storage 修订1／2保持原七列，含 PV 的修订3追加 `available_p/inverter_on`，PV 能量相关列为空；
动态结果补充逐所有者 `island` 与逐岛 `gfm_owners`。实际版本与字段约束见
[DataFrame schema](../dataframe_schema_reference.md#v14-snapshot-交接与增量结果)。
PV/Storage结果与Generator一样，仅有表达式设备时追加成对可选
`dynamic_variable_names/values`，内置行可为null；mode3读取接受快照。精确字段与约束以`dataframes.json`为准。

## PV 来源声明列

`frames.ibr` 包含 11 个可选 `open_dss_pv_*` 来源字段，保存原始全机 kVA、Pmpp、无功设点及限额、
无功门槛、CutIn/CutOut、名义功率因数和版本化名义状态。普通输入允许缺列或 null，
执行计划与谐波快照通过 `frames.ibr` 继承；固定有序研究的 `sequence_inputs.ibr` 则按生产 ABI
在 `study_index` 后显式保留同序的 11 列。旧序列表只兼容生产投影器登记的后加列缺省，
不放宽原有闭合列集或 dtype 校验。

来源值使用原始全机单位，与逐相 SI 量和当前控制工作点分开；
`open_dss_pv_nominal_state` 由生产解析器校验版本、来源声明与名义状态，不由目录消费者
从当前求解结果重造。字段单位及约束见[IBR 输入说明](../dataframe_schema_reference.md#ibr)。
目录校验直接对照 `psa/src/dsa/parse/dss_sequence_schema.rs`，新增列必须同时更新普通合同、
序列列序及字段说明；不要通过修改校验器绕开缺列。
