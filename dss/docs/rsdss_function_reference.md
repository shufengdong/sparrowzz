# RSDss 函数参考

本页提供普通 RSS 与 HIL 完整脚本共用的 DataFrame 函数参考。运行场景见 [tensoreval 主指南](tensoreval.md)与 [HIL 主指南](tensoreval-hil.md)，工具边界见[总索引](README.md)。

本文记录 `tensoreval --dataframe` 当前实际注册的 DataFrame 函数。顶层调用先由
`frame_function.rs` 或 `frame_ops.rs` 分派；嵌套表达式由 `translate.rs` 转为 Polars
表达式。函数名在顶层分派时转成小写；嵌套列表达式的函数名按原样匹配，必须使用下文的小写形式。

## 阅读规则

- 签名从左到右就是 RSS 实参顺序；`expr...` 表示至少一个表达式；
- `frame`、`left`、`right` 必须解析为当前上下文中的 DataFrame，既可引用变量，也可嵌套返回单表的调用；
- `name/type/direction/mode/how` 等控制参数必须是字面量或能解析成对应字符串的名称，
  不能用一列在运行期逐行决定；
- 通用整表函数执行后返回一张 DataFrame；`height/width` 返回一个 RSDss 标量，TSA/DSA 入口按各自多表合同返回；
- 单表分派器当前只校验“DataFrame 之前的表达式数量不少于最低值”。下表给出唯一推荐的
  规范签名；多传的表达式可能被忽略或改变选择结果，脚本生成器不得依赖这种兼容行为；
- 整表函数和列表达式函数按各节标明的精确 arity 校验；
- Polars 的列类型、null 和溢出错误不会自动修复，会作为 RSDss 执行错误返回。

## 1. 单表函数

单表函数的最后一个参数是输入 DataFrame，前面的参数是表达式。

| 函数 | 签名 | 行为 |
|---|---|---|
| `height` | `height(frame)` | 返回行数标量 |
| `width` | `width(frame)` | 返回列数标量 |
| `select` | `select(expr..., frame)` | 选择或计算列；至少一个表达式 |
| `filter` | `filter(select_expr..., predicate, frame)` | 按最后一个表达式过滤，再选择前面的表达式 |
| `with_column` | `with_column(expr, frame)` | 增加或替换一列 |
| `with_columns` | `with_columns(expr..., frame)` | 增加或替换多列 |
| `group_by` | `group_by(key..., frame)` | 按键分组并聚合全部列 |
| `agg` | `agg(group_by(key...), aggregate..., frame)` | 显式分组聚合 |
| `drop_nulls` | `drop_nulls(frame)` | 删除含 null 的行 |
| `drop_nans` | `drop_nans(frame)` | 删除含 NaN 的行 |
| `fill_null` | `fill_null(value, frame)` | 填充 null |
| `fill_nan` | `fill_nan(value, frame)` | 填充 NaN |
| `count` | `count(frame)` | 各列计数 |
| `null_count` | `null_count(frame)` | 各列 null 数 |
| `first` / `last` | `first(frame)` / `last(frame)` | 每列首值/末值 |
| `reverse` | `reverse(frame)` | 反转行顺序 |
| `cast_all` | `cast_all(type, frame)` | 全表转换类型 |
| `limit` | `limit(n, frame)` | 取前 `n` 行；`n` 必须是数值字面量 |
| `tail` | `tail(n, frame)` | 取后 `n` 行；`n` 必须是数值字面量 |
| `sum` / `min` / `max` | `sum(frame)` 等 | 按列聚合 |
| `mean` / `median` | `mean(frame)` 等 | 按列聚合 |
| `shift` | `shift(periods, frame)` | 整表位移 |
| `shift_and_fill` | `shift_and_fill(fill, periods, frame)` | 位移并填充值；实现按末两个表达式依次弹出 |

别名同时可用：`withcolumn`、`withcolumns`、`groupby`、`dropnulls`、`dropnans`、
`fillnull`、`fillnan`、`nullcount`、`castall`、`aggregate`、`shiftandfill`。

`height/width/drop_nulls/drop_nans/count/null_count/first/last/reverse/sum/min/max/mean/
median` 的规范形式不含表达式；`select/with_columns/group_by` 可接收多个表达式；
`filter` 的规范形式包含选择表达式和 predicate；当前实现也接受仅有 predicate 的形式，但随后
选择空列集，不应依赖它保留原列。`agg` 的第一个表达式必须是
`group_by(...)`，其后至少一个聚合表达式。`with_column/fill_null/fill_nan/cast_all/limit/
tail/shift` 只使用最后一个表达式，`shift_and_fill` 使用最后两个表达式。

`limit/tail` 的当前实现只接受解析成浮点字面量的 `n`，随后按 Rust `f64 as u32` 转换：
小数向零截断，负值变成 0，超范围值饱和到 `u32::MAX`。可移植脚本必须写
`0..=4294967295` 内的非负整数字面量，不应利用截断或饱和行为。

### `filter` 示例

```text
result = filter(
    col(bus),
    col(phase),
    col(v_mag),
    col(v_mag) > 1000,
    voltage
);
```

若只想保留全部原列，应显式使用 `all()` 作为选择表达式。

## 2. 整表函数

本节的通用函数与 DSA、TSA、AOE 扩展分别注册。`import_df` 和 `collect_frames` 也可直接调用；
它们以及 `aoe-strategy` 扩展的输入输出详见[原生工作流参考](native_workflow_reference.md)。

| 函数 | 签名 | 返回 |
|---|---|---|
| `import_df` | `import_df(path)` | 从本地 CSV、Parquet 或单表 Excel 读取一张表，路径相对进程工作目录 |
| `collect_frames` | `collect_frames(frame...)` | 按参数顺序返回表，不拼接、不求解 |
| `aoe_workflow` | `aoe_workflow(inputs,spec)` | 固定三表：commands、audit、solvers；要求 `aoe-strategy` |
| `ds_pf_batch` | `ds_pf_batch(20张网络表,snapshots,bindings,para)` | 固定八表；要求 `aoe-strategy`，共 23 参数 |
| `ds_aoe_snapshot` | `ds_aoe_snapshot(inputs,spec)` | 固定六表：steps、passes、solvers、voltage、ports、initialization；要求 `aoe-strategy` |

后三项尚未登记为 DSA 受管门面；直接调用能力不表示 Agent 参数卡已支持。

### `df`

```text
para = df(alias("exact", line_model), alias("bus_phase,summary", result));
timeline = df(alias(arange(0, 3) * 0.01, time_s));
```

`df(expr...)` 至少接收一个列表达式，不需要输入表；实现是在零列空表上执行 `select`。
纯标量表达式通常形成单行，`arange` 等表达式可以产生多行，广播与长度兼容性遵循 Polars。
应通过 `alias` 明确列名，并通过 `cast` 明确 DSA 所需的整数或布尔类型。
`df()` 无参数形式失败；方括号 Tensor 字面量不因此成为通用 DataFrame 行字面量。

### `rename` / `rename_columns`

```text
renamed = rename([0, q], [p_w, q_var], frame);
```

固定 3 个参数：旧列引用、新列引用、输入表。两组引用各可使用单个名称、名称数组、零基
列序号或名称/序号混合数组；两边长度必须相同。数字在两组参数中都表示输入表的列序号，
因此新列名若是数字文本必须加引号。序号应为合法的非负整数；越界失败。当前使用 Polars
非严格重命名，缺失的旧列名不会被改名；重复目标名称等冲突按 Polars 规则失败。

### `join`

```text
joined = join(left, right, left_columns, right_columns, how);
```

固定 5 个参数。列参数可以是单个名称、逗号分隔字符串或名称数组。当前实现只接受
`inner`、`left`、`right` 和 `full` 四种 `how`；其他值返回 `Unsupported join type`。
左右键列表必须非空、长度相同，并且列必须存在；重复列名和后缀处理沿用 Polars join。

### `sort`

```text
sorted = sort(by, descending, maintain_order, frame);
```

- `by`：一个或多个列名；
- `descending`：与列对应的字符串/数组，`true/down/descending/default` 为降序，
  `false/up/ascending` 为升序；
- `maintain_order`：`true` 或 `maintain_order` 时保持稳定顺序。

`by` 必须至少一列。`descending` 只能给一个值（广播到全部排序列）或与 `by` 等长；
未知 direction token 当前按降序处理。`maintain_order` 的其他值均按 false 处理。

还存在只有一个输入 DataFrame 时的三参数隐式形式。新脚本应使用四参数显式形式。

### `concat`

```text
combined = concat("vertical", frame1, frame2, frame3);
```

当前实现有两条显式分支：

| 模式 | 行为 |
|---|---|
| `vertical` | 相同 schema 纵向拼接 |
| `diagonal` | 按列名对角拼接，缺列填 null |
| `horizontal` | 横向拼接 |

除 `diagonal` 和 `horizontal` 外，当前实现走普通纵向拼接路径；它不会提供
`vertical_relaxed` 的类型放宽或 `align` 的公共列对齐语义。新脚本应只写上述三种明确
模式。第一个参数固定为模式槽。无参数形式会按变量名排序后拼接上下文中的所有
DataFrame，依赖范围过大，不应用于仿真脚本。

### `pivot`

```text
wide = pivot(on, index, values, aggregate, maintain_order, separator, frame);
```

固定 7 个参数。`on/index/values` 接受一个或多个列名，`aggregate` 是 Polars 聚合表达式，
`maintain_order` 是字符串布尔值，`separator` 用于生成列名。
`on` 至少一列；`maintain_order` 只有忽略大小写后等于 `true` 才为真。所有列都按严格
存在规则解析。

### `unpivot`

```text
long = unpivot(on, index, frame);
```

显式形式固定 3 个参数。只有一个输入表时还支持隐式列名形式，新脚本应使用显式形式。
显式形式中 `on` 是展开为 value/variable 行的列，`index` 是保留的标识列。隐式形式会
反转参数顺序后按中点分成 `on/index`，奇数列的划分不直观，仅保留旧脚本兼容。

### `import_df_url`

```text
frame = import_df_url("https://example.test/input.csv");
```

固定一个 URL 参数，下载后由 DataFrame 文件读取器解析。远程失败返回结构化执行错误。
URL scheme 只能是 HTTP/HTTPS；解析格式取 URL path 的扩展名：`.xls/.xlsx` 读取一个
工作表，`.parquet` 读取 Parquet，其他扩展名按 CSV 读取。下载使用当前公共 30 秒、
64 MiB 上限。

### 输电网入口（`with_tsa`）

当前引擎还通过 `frame_ops/tsa.rs` 注册以下入口。它们使用独立 TSA 表结构，不接受 DSA
的 20 张网络表；这组直接调用能力尚未登记到本目录的 DSA 受管 catalog，不能据此推断受管
产品已经支持。

| 函数 | 签名 | 返回表（固定顺序） |
|---|---|---|
| `ts_import_case` | `ts_import_case(path,import_parameters)` | `case,bus,gen,branch,gencost` |
| `ts_runpf` | `ts_runpf(case,bus,gen,branch,gencost,parameters)` | `bus,gen,branch,step_summary,metadata` |
| `ts_runopf` | `ts_runopf(case,bus,gen,branch,gencost,parameters)` | `bus,gen,branch,step_summary,metadata` |
| `ts_time_series` | `ts_time_series(case,bus,gen,branch,gencost,profiles,events,study,parameters)` | `bus,gen,branch,step_summary,metadata` |

分别固定 2、6、6、9 个参数，并各返回 5 张表。导入参数必须恰好一行，只接受
`gc_object_budget_bytes`；求解参数显式指定本地算法包及 digest。输入、单位、后端和时序合同见
[PSA 输电网独立时序](../../../psa/docs/rspower_transmission_timeseries.md#dataframe-与-tensoreval)。

## 3. 列表达式函数

以下清单以 `translate` 的实际执行分支为准，不包含外层单表函数末尾的 DataFrame 参数。
同名函数可能同时存在于顶层和表达式层，例如 `sort(by,...,frame)` 排序整张表，
`sort(expr,direction)` 排序一个表达式。

### 选择器和特殊表达式

| 函数 | 行为 |
|---|---|
| `all()` | 选择全部列 |
| `pi()` | 产生 π 字面量 |
| `element()` | `pivot` 等列表/聚合上下文中的当前元素 |
| `col(name)` | 按字符串字面量读取一列 |
| `cols(name...)` | 按一个或多个字符串字面量选择多列，至少一个参数 |
| `group_by(key...)` | 仅作为顶层 `agg/aggregate` 的第一个参数标记分组键；不单独进入普通表达式求值 |

### 行、计数和唯一性

| 函数 | 行为 |
|---|---|
| `reverse(expr)` | 反转表达式的行顺序 |
| `count(expr)` | 非 null 值计数 |
| `null_count(expr)` | null 值计数 |
| `len(expr)` | 当前分组/上下文长度 |
| `first(expr)`, `last(expr)` | 首值、末值 |
| `n_unique(expr)` | 唯一值数量 |
| `unique(expr)` | 唯一值序列 |
| `arg_unique(expr)` | 唯一值首次出现位置 |
| `arg_min(expr)`, `arg_max(expr)` | 最小值、最大值的位置 |
| `is_unique(expr)` | 每行是否只出现一次 |
| `is_duplicated(expr)` | 每行是否为重复值 |
| `head(expr,n)`, `tail(expr,n)` | 取表达式头/尾 `n` 项；`n` 必须是数值字面量 |

### null、NaN 和布尔

| 函数 | 行为 |
|---|---|
| `not(expr)` | 布尔取反 |
| `not_null(expr)`, `is_null(expr)` | 非 null/null 判定 |
| `drop_nulls(expr)` | 从表达式中移除 null |
| `not_nan(expr)`, `is_nan(expr)` | 非 NaN/NaN 判定 |
| `drop_nans(expr)` | 从表达式中移除 NaN |
| `any_horizontal(expr)` | 对传入的 selector 表达式做横向 any |

### 比较、命名和类型

| 函数 | 行为 |
|---|---|
| `eq(left,right)`, `neq(left,right)` | 相等、不等比较 |
| `eq_missing(left,right)`, `neq_missing(left,right)` | 带 missing/null 等价规则的相等、不等比较 |
| `lt(left,right)`, `gt(left,right)` | 小于、大于 |
| `lt_eq(left,right)`, `gt_eq(left,right)` | 小于等于、大于等于 |
| `alias(expr,name)` | 把表达式命名为字符串字面量 `name` |
| `cast(expr,type)` | 转为第 4 节列出的类型 |
| `when_then_otherwise(predicate,yes,no)` | 条件表达式 |

### 聚合和统计

| 函数 | 行为 |
|---|---|
| `sum(expr)`, `min(expr)`, `max(expr)` | 求和、最小值、最大值；裸字符串参数按列名解释 |
| `mean(expr)`, `avg(expr)`, `median(expr)` | 均值、中位数；`avg` 是 `mean` 的别名 |
| `nan_min(expr)`, `nan_max(expr)` | 保留 NaN 规则的最小值、最大值 |
| `min_horizontal(expr)`, `max_horizontal(expr)` | 对 selector 展开的列做横向最小/最大值 |
| `sum_horizontal(expr)` | 对 selector 展开的列做横向求和，当前固定 `ignore_nulls=false` |
| `std(expr,ddof)`, `var(expr,ddof)` | 标准差、方差；`ddof` 必须是可转为 `u8` 的数值字面量 |
| `dot(left,right)` | 点积 |

### 排序、筛选、位移和累计

| 函数 | 行为 |
|---|---|
| `sort(expr,direction)` | 排序表达式；`true/down/descending` 降序，`false/up/ascending` 升序，其他值也按降序 |
| `filter(expr,predicate)` | 在表达式级按 predicate 过滤 `expr` |
| `shift(expr,periods)` | 位移；`periods` 必须是数值字面量 |
| `shift_and_fill(expr,periods,fill)` | 位移并用 `fill` 表达式填充；`periods` 必须是数值字面量 |
| `cum_count(expr,reverse)` | 累计计数 |
| `cum_sum(expr,reverse)` | 累计求和 |
| `cum_min(expr,reverse)`, `cum_max(expr,reverse)` | 累计最小值、最大值 |
| `cum_prod(expr,reverse)` | 累计乘积 |

累计函数的 `reverse` 按字符串读取；`cum_count/cum_min/cum_max/cum_prod` 忽略大小写后匹配
`true`，`cum_sum` 只匹配小写 `true`。推荐统一写 `"true"` 或 `"false"`；数值 `1` 不表示反向。

### 数学函数

| 函数 | 行为 |
|---|---|
| `abs(expr)`, `sign(expr)` | 绝对值、符号 |
| `exp(expr)`, `log1p(expr)` | 指数、`ln(1+x)` |
| `log(expr,base)` | 以表达式 `base` 为底的对数 |
| `pow(expr,exponent)` | 幂；指数必须是数值字面量 |
| `sqrt(expr)`, `cbrt(expr)` | 平方根、立方根 |
| `sin`, `cos`, `tan`, `cot` | `fn(expr)`，输入按弧度 |
| `arcsin`, `arccos`, `arctan` | `fn(expr)`，结果按弧度 |
| `sinh`, `cosh`, `tanh` | 双曲函数 `fn(expr)` |
| `arcsinh`, `arccosh`, `arctanh` | 反双曲函数 `fn(expr)` |
| `degrees(expr)`, `radians(expr)` | 弧度转角度、角度转弧度 |
| `floor(expr)`, `ceil(expr)` | 向下、向上取整 |
| `round(expr,decimals)` | 按小数位数取整；`decimals` 必须是可转为 `u32` 的数值字面量 |
| `arange(start,end[,step[,dtype]])` | 生成范围；默认 `step=1`、`dtype=i32`，step 和 dtype 必须是字面量 |

### 字符串函数

| 函数 | 行为 |
|---|---|
| `split(expr,by)` | 按表达式 `by` 分割字符串 |
| `starts_with(expr,prefix)`, `ends_with(expr,suffix)` | 前缀、后缀判定 |
| `contains(expr,pattern[,strict])` | 正则包含匹配；`strict` 默认为 true，决定无效正则是否报错 |
| `replace(expr,pattern,value[,literal])` | 替换第一个匹配；`literal` 默认为 true，false 时按正则模式 |
| `find(expr,pattern[,strict])` | 返回匹配位置；`strict` 默认为 true |
| `slice(expr,offset,length)` | 字符串切片，不是 DataFrame 行切片 |
| `to_lowercase(expr)`, `to_uppercase(expr)` | 转为小写、大写 |

`replace` 的 `literal` 与 `contains/find` 的 `strict` 在当前实现中经数值转换后判断是否大于
零。省略时为 true；显式启用/禁用应写数值 `1/0`。裸 `true/false` 以及字符串
`"true"/"false"` 不是此处的布尔字面量，它们转为零，因此都关闭该选项。
`contains` 的第三参数在翻译器中局部命名为 `literal`，但传给 Polars 的实际语义是
`strict`；它不提供字面子串匹配开关，需要字面模式时应先转义正则特殊字符。
例如 `contains("aa", ".", 1)` 返回 true；无效模式 `"["` 在 strict=1 时失败，
strict=0 时产生 null。

### 只在 arity 校验器中出现的名称

`sum_col`、`min_col`、`max_col`、`mean_col`、`avg_col`、`median_col` 当前会通过
`is_fun_arg_num_ok`，但 `translate` 没有对应执行分支，调用会返回
`Unimplemented function`。它们不属于可用函数，文档和机器 catalog 不把它们列入
supported 集合。

### 字面量参数总表

| 参数族 | 必须是字面量的函数 | 接受值/默认值 |
|---|---|---|
| 列名 | `col,cols,alias`，整表 join/sort/pivot/unpivot | 字符串、裸名称或名称数组；裸名称不读取同名列值 |
| 类型 | `cast,cast_all,arange` 的 dtype | 第 4 节类型名；`arange` 默认 `i32` |
| 行数/位移 | `head,tail,shift,shift_and_fill,limit` | 数值字面量；各函数再转换到目标整数类型 |
| 统计参数 | `std,var,round` | `ddof -> u8`，`decimals -> u32` |
| 字符串模式 | `contains,replace,find` 的末参数 | 默认均启用；显式用数值 `1/0`，按 `u8` 转换后是否大于零判断 |
| 累计方向 | `cum_*` 的 `reverse` | 字符串 `"true"` 反向；`cum_sum` 区分大小写 |
| 排序方向 | 表达式 `sort` 的 direction | `false/up/ascending` 升序，其余值降序 |

省略可选参数时只应用表中明确写出的默认值。null 不是“省略”：传入 null 后由表达式或
Polars 类型规则处理，不能代替缺省实参。数值参数的兼容转换器会把字符串、null 和目标类型越界值
回退为零；脚本应主动给出合法数值，不能把这种回退误认为类型验证或默认值。

## 4. 类型名称

`cast`/`cast_all` 支持基础类型短名及时间类型，包括：

```text
i8 i16 i32 i64 i128
u8 u16 u32 u64 u128
f32 f64
str bool binary null unknown
date time
datetime[ms] datetime[μs] datetime[ns]
duration[ms] duration[μs] duration[ns]
```

`datetime[unit,timezone]` 还可携带 Chrono 能解析的时区。微秒单位使用字符 `μs`；写成
`us` 会回退到毫秒。未知类型会回退为 Polars `Unknown(Any)`，因此脚本生成器应只使用
参考中列出的类型。

## 5. 列名与 DataFrame 名的上下文

```text
col(bus)       // 读取 bus 列
alias(1, bus)  // 生成名为 bus 的列
select(..., bus) // 最后一个 bus 是 DataFrame 变量
```

DataFrame 参数位置还保留 `frame_columns` 兼容后缀：当 `frame` 已在执行上下文中时，
解析器生成一张只有 `columns:str` 列的列名表，例如 `select(all(), input_columns)` 可查看已注入
`input` 的列名。该后缀不提供 dtype，也不会自动把依赖名改写成 `input`；引用脚本声明产生的
表时不能依靠它建立依赖。避免给实际 DataFrame 变量使用 `_columns` 后缀，以免被特殊解析。

相同裸名称在不同参数位置具有不同含义。生成脚本时应优先保留清楚的变量名，例如
`bus_table`、`voltage_result`，并用 `col(...)` 显式访问列。

## 6. 失败语义

- arity 不符合注册规则：`InvalidArgumentCount` 或解析阶段的 wrong-number 错误；
- DataFrame 变量不存在：`MissingDataFrame`；
- 函数已通过名称校验但没有执行分支：`UnsupportedFunction`/`Unimplemented function`；
- 列不存在、类型不兼容或 Polars 操作失败：`Polars`；
- 字符串控制参数、URL、隐式表上下文或 DSA 语义无效：`OperationFailed`。

这些错误都终止当前 ExprGraph 求值，不产生部分声明结果。`tensoreval --df` 将失败映射为
非零退出码；调用方应同时保留标准输出和标准错误以取得完整诊断。
