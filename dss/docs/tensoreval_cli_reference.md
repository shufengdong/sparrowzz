# tensoreval 命令行使用与暂态仿真参考

本文描述单进程仿真工具 `tensoreval`。外部 PLCC 闭环、保护策略场景及实时循环使用
[`tensoreval-hil`](hil.md)，HELICS 联合仿真使用 [`tensoreval-helics`](helics.md)。
`tensoreval` 命令格式统一写为：

```text
tensoreval [参数] 输入
```

本文负责选择执行模式、准备命令行输入和解释输出。RSS 语法、函数签名和逐列 schema 分别见
[RSS 语言参考](rss_language_reference.md)、[DSA 函数参考](dsa_function_reference.md)和
[DataFrame schema 参考](dataframe_schema_reference.md)。

`tensoreval-hil` 的完整脚本入口兼容执行所需的基本参数，不承接普通工具的全部子功能。
例如 `--dss-to-rss`、`--audit-dss-results` 继续使用 `tensoreval`；HIL 的 `--study` 则表示
服务研究 JSON，不能把普通转换命令中的研究选择参数直接移植过去。
`--result-dir` 用于完整脚本的具名表导出；HIL 场景和 IEC104 文件试验使用 `--out`，
具体入口选择见[HIL 使用说明](hil.md#选择输入入口)。

## 0. 快速开始：运行仓库中的 bundle 并保存结果

下载 `tensoreval`：访问[下载地址](https://sgool.zju.edu.cn/zh-CN/solutions/calculator/)。

以下命令在仓库根目录执行，并假定 `tensoreval` 已在 `PATH` 中；本地构建后也可替换为
`./target/release/tensoreval`。输入或输出路径包含空格时，需要用引号包裹整个路径。

只在终端查看结果：

```bash
tensoreval sparrowzz/dss/rssbundle/IEEETestCases/13Bus/IEEE13Nodeckt.rssbundle
```

保存完整 CSV 结果：

```bash
tensoreval --result-dir /tmp/ieee13-csv \
  sparrowzz/dss/rssbundle/IEEETestCases/13Bus/IEEE13Nodeckt.rssbundle
```

该 bundle 声明的结果只有 `voltage`，因此生成 `/tmp/ieee13-csv/voltage.csv`。希望保留字段
类型、空值和 List 等嵌套结构时，使用 Parquet；它也适合批量仿真和后续程序读取：

```bash
tensoreval --verbose --result-dir /tmp/ieee13-parquet --output-format parquet \
  sparrowzz/dss/rssbundle/IEEETestCases/13Bus/IEEE13Nodeckt.rssbundle
```

这会生成 `/tmp/ieee13-parquet/voltage.parquet`，同时在终端打印表格和 schema。
**`--result-dir` 完整保存本次执行返回的全部结果表，但不会额外请求电流、功率、损耗或其他
内部计算数据。**输出范围、文件格式和失败行为见第 3 节。

## 1. 构建能力

配电网分析、DSS 直接执行、DSS→RSS 转换和 `.rssbundle` 运行要求发布版包含 `with_dsa`。
Normal（`current_injection`）与 Newton 的静态潮流、QSTS 和状态估计还要求 Native 稀疏后端
（MUMPS 或 Intel MKL）。没有所需 feature
时工具明确失败，不会改用另一种算法。

在仓库根目录构建常用的 MUMPS 发布版：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy --bin tensoreval
```

仅使用辐射状求解器、不需要 Native 稀疏后端时：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,aoe-strategy --bin tensoreval
```

所有 `tensoreval` 构建都必须显式关闭默认 features；常规构建同时启用 `with_tsa`、
`with_dsa` 和 `aoe-strategy`。无 Native 后端的构建仍须让案例明确选择辐射状求解器；
`--solver` 是转换参数，不能直接加在运行已有 bundle 的命令上来覆盖算法。
用 `tensoreval --help` 查看当前二进制实际提供的参数；feature 不同，可用参数和能力也可能不同。

上述常规构建启用 AOE 接口，不保证包含模型所需的 MILP/NLP 优化后端。
MILP 可额外启用 `eig-aoe/milp_highs-static`，Ipopt/MUMPS 可用 `eig-aoe/mumps-static`；
与物理潮流 MUMPS 的区别及完整构建例子见[原生工作流参考](native_workflow_reference.md)。

`--dir` 和 `--url` 当前不参与 RSDss 执行；本地脚本使用位置参数和 `#include`，远程脚本片段
使用 `#include_url`。`--complex` 是普通 Tensor/VM 模式的兼容参数，当前不改变实数、复数或
RSDss DataFrame 的执行路径。

### 1.1 配电仿真功能

| 能力 | RSDss 入口 | 输入核心 |
|---|---|---|
| DSS/BMOPF 导入 | `import_dss*`、`import_bmopf*` | 本地文件或单 URL source |
| 通用/固定辐射状/固定 Newton 静态潮流 | `ds_pf`、`ds_radial_pf`、`ds_newton_raphson_pf` | 20 张网络表和 para；通用入口缺省 Normal |
| 通用/固定辐射状/固定 Newton QSTS | `ds_qsts`、`ds_radial_qsts`、`ds_newton_raphson_qsts` | 网络、solution、曲线、控制、保护、计量和 para；可选第 34 个 AOE `strategy` 表 |
| DSS 单/多 Solve 执行计划 | `ds_dss_execution_plan`、`ds_execution_plan` | 自动识别本地路径/文件 URI/HTTPS；`para.solver` 选择求解器 |
| 谐波与 DSS Harmonic/HarmonicT | `ds_harmonic_study`、`ds_dss_harmonic_plan` | Spectrum、Monitor 和研究参数 |
| 短路与 DSS FaultStudy | `ds_fault_study`、`ds_dss_fault_study` | 网络、故障表或 DSS 生命周期 |
| WLS/MNMR/MCE 状态估计 | `ds_wls_se`、`ds_mnmr_se`、`ds_mce_se` | 网络、量测和参数 |
| Monte Carlo | `ds_monte_carlo` | 网络、场景 spec、multipliers 和参数 |
| 供电恢复重构 | `ds_restore` | 网络、开关、故障和优化参数 |
| 保护配合审计 | `ds_protection_coordination` | 保护设备、故障/电流样本、配合对和现场动作 |
| 故障定位 | `ds_fault_location` | 网络、量测和拓扑/线路假设 |
| 网络暂态 V12/V13/V14 | `ds_network_dynamics`、`ds_dss_dynamic_plan` | 网络/timeline/事件/保护表及可选 Monitor、GFM 交接，或 DSS Dynamic 命令流 |
| DSS 专项研究 | `ds_dss_auto_add`、`ds_dss_relcalc` | 有界 AutoAdd 或 RelCalc 生命周期 |
| 原生 AOE 工作流、批量物理及候选事务 | `aoe_workflow`、`ds_pf_batch`、`ds_aoe_snapshot` | 要求 `aoe-strategy`；直接 RSS 调用，尚未登记受管门面 |

所有函数的参数数量、固定位置、默认结果和完整结果集合见
[DSA 函数参考](dsa_function_reference.md)。DataFrame 的 `select/filter/join/aggregate/sort`、
列表达式和脚本内数值 Prog 见 [RSDss 函数参考](rsdss_function_reference.md)。
原生 AOE 三个入口及 `import_df/collect_frames` 的输入输出见
[原生工作流参考](native_workflow_reference.md)。

## 2. 输入模式

`tensoreval` 根据参数和输入后缀选择模式。不要在一次命令中混用下表的输入类型。

| 目标 | 命令 | 输入要求 | 结果 |
|---|---|---|---|
| 运行 RSDss DataFrame 脚本 | `tensoreval --df FILE.rss` | 一至多个 UTF-8 RSS 文件 | 输出依赖图最深层的具名 DataFrame |
| 运行普通 Tensor/VM 程序 | `tensoreval FILE.rss` | 一至多个普通 RustScript 文件 | Tensor/标量调试文本 |
| 直接执行 DSS 入口 | `tensoreval FILE.dss` | 恰好一个本地 `.dss` 入口 | 自动分类研究并输出该研究的具名 DataFrame |
| 运行便携 bundle | `tensoreval FILE.rssbundle` | 恰好一个小写 `.rssbundle` 目录 | 校验 manifest 和资产后执行 `main.rss` |
| 转换 DSS | `tensoreval --dss-to-rss FILE.dss` | 恰好一个本地 `.dss` 入口 | 缺省生成 linked `.rss`；bundle 模式还执行自校验，见第 4 节 |
| 审计已导出的 DSS 结果 | `tensoreval --audit-dss-results DIR` | 指定合同的 Parquet 结果目录，无须位置参数 | 标准输出打印一行 JSON，见第 10 节 |

`--dataframe` 与 `--df` 等价。多个 RSS 文件按命令行顺序拼接后解析；局部 `#include` 在解析前
展开。`.dss` 和 `.rssbundle` 必须独占位置参数，不能和其他脚本一起执行。

分支选择依次为：结果目录审计、bundle、DSS、普通脚本；脚本再根据 `--df` 选择 DataFrame
或 Tensor/VM 模式。`.dss` 后缀不区分大小写；bundle 必须是实际存在且后缀恰为小写
`.rssbundle` 的目录。直接 DSS 和 bundle 自动走 DataFrame 结果路径，无须添加 `--df`；
普通 `.rss` 即使调用 DSA 函数，也必须显式加 `--df`。

位置参数、`--input`、`--result-dir` 和局部 `#include` 中的相对路径均以进程当前工作目录为
基准。嵌套 `#include` 也不会改为相对被包含文件的目录；本地展开拒绝循环引用、超过 32 层
嵌套和超过 16 MiB 的展开文本。bundle 内部路径由已校验的 bundle 根目录定位，因而可搬移运行。

`main.rss` 是 CLI 的原始 DSS 生命周期复放入口。schema v2 bundle 另含只接收 DataFrame 的
`managed.rss`，供 V4 宿主按 `manifest.projection` 注入资源后运行；CLI 不把它误当作原始入口。

`--df` 的顶层程序必须只包含以分号结束的具名声明。声明绑定本身参与依赖图和输出选择，禁止
追加裸变量表达式；完整规则和正反例见
[RSDss 顶层程序约束](rss_language_reference.md#11-顶层程序约束must)。

### 2.1 命令行 DataFrame 输入

```text
tensoreval --df --input NAME=FILE [--input NAME2=FILE2] SCRIPT.rss
```

每个 `NAME` 在本次命令中必须唯一且非空，并成为 RSS 求值开始前已有的 DataFrame 变量；
脚本直接引用该 `NAME`，不需要且禁止在脚本末尾追加裸变量表达式。`.xls/.xlsx` 必须只有一个
工作表，`.parquet` 按 Parquet 读取，其他后缀按带表头 CSV 读取；所有行参与 schema 推断。
任一文件读取或解析失败时，在脚本求值前终止整个命令。

模型输入有两种不同场景：独立 RSS 脚本自行读取 DSS 时使用 `import_dss(...)`；宿主通过
`--input NAME=FILE` 注入模型表时，脚本直接引用这些 `NAME`，禁止再次调用 `import_dss`
读取同一模型。每个 `--input` 只产生一张 DataFrame，不会自动展开 DSS 文件。

`--input` 只适用于 `--df`；处理 `.dss` 时仅可与 `--dss-to-rss --mode bundle` 一起使用，
此时输入文件及 schema 被写入 bundle 清单。运行已有 bundle 时禁止 `--input`，不能用它
覆盖 bundle 冻结的输入。`--check` 路径也不接受 `--input`，即使同时指定 `--mode bundle`。
输入文件后缀按小写匹配，其他大小写会落入 CSV 读取分支。

例如，`/tmp/input.csv` 内容为：

```csv
value
1
2
```

`/tmp/select.rss` 内容为：

```text
result = select(col(value), input);
```

执行后会生成 `/tmp/selected/result.csv`：

```bash
tensoreval --df --input input=/tmp/input.csv --result-dir /tmp/selected /tmp/select.rss
```

### 2.2 常用执行参数速查

| 参数 | 用途与适用条件 |
|---|---|
| `-h`、`--help` | 查看当前二进制帮助，无须输入文件 |
| `--dataframe`、`--df` | 将普通脚本作为 DataFrame 程序执行 |
| `--input NAME=FILE` | 可重复；为 `--df` 注入表，或在 bundle 转换时冻结输入 |
| `--verbose` | 为结果表打印 schema；VM 路径结束后打印统计 |
| `--result-dir DIR` | 为 DataFrame、直接 DSS 或 bundle 的返回表创建结果文件 |
| `--output-format csv\|parquet` | 缺省 `csv`；显式指定时必须同时提供 `--result-dir` |
| `--audit-dss-results DIR` | 读取指定 Parquet 结果合同并打印 JSON；不执行仿真 |
| `--dir DIR`、`--url URL` | 当前主函数没有使用这两个参数，不会扫描目录或执行 URL |
| `--complex` | 当前两个 VM 执行分支相同，不能据此选择 DSA 算法或结果格式 |

转换专用参数见第 4 节。内部性能分析构建启用 `qsts-performance` 后，额外提供隐藏参数
`--qsts-profile-output FILE`；它要求 `--df`，在普通 DataFrame 脚本成功后写出 QSTS 性能
JSON，不是仿真结果表。父目录须预先存在；直接 `.dss` 和 bundle 分支不会执行该性能输出逻辑。

## 3. 输出协议

### 3.1 终端显示与文件输出

不指定 `--result-dir` 时，CLI 不主动导出结果表文件，也不会自动写入 bundle 目录；
它在标准输出中依次打印成功提示、`result NAME:` 和供人查看的 DataFrame 文本。表格显示
可能省略行、列或缩短数值文本，不能用它做完整数值对照。完整结果使用：

```text
tensoreval --result-dir DIR [--output-format csv|parquet] 输入
```

指定目录后仍会打印终端表格；`--verbose` 只增加 schema，不会自动写文件，也不会扩大结果集合。
如需分别保存终端输出和日志，可使用 shell 重定向：

```bash
tensoreval --result-dir /tmp/ieee13-run --output-format parquet \
  sparrowzz/dss/rssbundle/IEEETestCases/13Bus/IEEE13Nodeckt.rssbundle \
  > /tmp/ieee13.stdout.log 2> /tmp/ieee13.stderr.log
```

### 3.2 “全部结果”的范围

`--result-dir` 对已经返回的每张表保存全部行和列，保持原列名和列顺序，不受终端截断影响。
它不改变函数的 `para.result`，也不自动返回中间表或引擎支持的所有物理量：

| 执行方式 | 输出表由什么决定 |
|---|---|
| 普通 `--df` 脚本 | 依赖图最大层节点的 DataFrame 左侧绑定；不是所有声明，也不等于所有没有下游的节点 |
| 直接 `.dss` | 自动分类和执行后得到的具名结果集合 |
| `.rssbundle` | `manifest.entry` 指定的入口（当前发布案例为 `main.rss`）；返回名称和顺序必须与 `manifest.study.results` 完全一致 |

因此，读取 bundle 的 `manifest.json` 中 `study.results` 就能确认会写出哪些文件。
不要用 `projection.results` 推断 CLI 输出名；它描述宿主的受管投影映射。

例如，当前 IEEE13 bundle 只有 `voltage`，只生成一个文件；`Examples/FreqScan/Run_Scan.rssbundle`
声明 `bus_voltage`、`branch_flow`、`conductor_flow`、`bus_sequence`、`branch_sequence`、
`monitor`、`monitor_save`，会分别生成七个文件，即使某张表为零行也会导出。
不同执行入口的名称可能不同，例如 execution plan 的 linked RSS/bundle 常把母线结果绑定为
`voltage`，直接 DSS 则使用实际返回名；自动化程序应检查对应入口的合同。

若需要更多物理量，应在独立 RSS 中调用支持这些结果的函数，并正确设置结果选择和左侧绑定；
不能在脚本末尾追加 `NAME;`。bundle 执行前会校验清单和文件哈希，修改已有 `main.rss` 或
冻结输入会触发完整性校验失败，应通过转换流程重新生成。

### 3.3 保存格式

| 格式 | 文件 | 保存规则 | 适用场景 |
|---|---|---|---|
| `csv`（缺省） | `DIR/NAME.csv` | 逗号分隔文本，首行列名；数据类型不单独记录，读取时重新推断 | 查看平面表、交换简单数据 |
| `parquet` | `DIR/NAME.parquet` | Snappy 压缩的列式二进制，保留字段类型、空值和嵌套结构 | 完整归档、程序读取、含嵌套列的结果 |

CSV 不是终端表格截图或 OpenDSS 原生报告，文件使用返回 DataFrame 的 schema，不添加日志、
说明行、独立 schema 文件或额外单位转换。CSV 的数字文本也不带终端显示的截断格式。
若**任一返回表**含 List 等嵌套列，CSV 会在创建结果目录和写表之前拒绝整个导出，提示：

```text
CSV 不能保存 List 等嵌套列，请显式使用 --output-format parquet。
```

此时应改用 `--output-format parquet`，例如带 `reference_devices:List(String)` 的
`island_status` 结果。Parquet 还可以避免 CSV 回读时把字符串编号、整数宽度或空值误判成
其他类型；后续 schema 校验和第 10 节的审计应使用 Parquet。

### 3.4 目录、覆盖和失败行为

- `DIR` 不存在时递归创建；相对路径以当前工作目录为基准，一张表对应一个文件。
- 结果名只能包含 Unicode 字母、数字、`_`、`-`、`.`，不能为空，也不能是 `.` 或 `..`。
- 同名结果文件直接覆盖，无须 `--force`；目录中的其他文件不会被清理。不同案例应使用不同
  结果目录，避免覆盖或把旧文件误当成本次结果。
- 求值成功后先打印成功提示和表格，再顺序写出全部文件；不是边求解边增量落盘。
- 多文件导出没有原子提交或失败回滚。写到一半失败时，已写出的文件和当前部分文件可能保留；
  看到 `Run RSS bundle successfully` 也不能保证导出已成功，必须检查最终进程退出码。
- `--result-dir` 适用于 `--df`、直接 `.dss` 和 `.rssbundle`，不能与 `--dss-to-rss` 同用；
  显式 `--output-format` 必须同时指定 `--result-dir`。

RSDss、直接 DSS、bundle 和转换模式成功退出码为 0；输入、解析、schema、结果选择、求解或
写文件失败返回非零退出码。普通 Tensor/VM 模式的 VM 运行期错误当前只打印
`Failed to run prog`，调用方不能把它的进程退出码当作 DSA 成功门禁。诊断文本可能写入标准
错误、标准输出或日志；配电网自动化调用应同时检查退出码、预期结果名和本次结果文件。

## 4. DSS→RSS 转换

```text
tensoreval --dss-to-rss [选项] INPUT.dss
```

`--dss2rss`、`--dsstorss` 和 `--dss_to_rss` 是等价别名。常用参数：

| 参数 | 约束与效果 |
|---|---|
| `--mode linked\|bundle` | 缺省 `linked`；bundle 冻结 DSS 文件树、外部输入和 manifest |
| `--output PATH` | 缺省为同名 `.rss` 或 `.rssbundle` |
| `--source-root DIR` | DSS 允许访问的依赖根；缺省为入口父目录 |
| `--solver auto\|normal\|radial\|newton-raphson` | 生成脚本的算法选择；Normal 与 Newton 需要 Native 稀疏后端 |
| `--study KIND` | 可选 `snapshot`、`execution`、`fault-study`、`harmonic`、`study-sequence`、`auto-add`、`relcalc`、`dynamic`；省略时按源命令分类，无 `auto` 取值 |
| `--check` | 完成导入和求解校验，但不写输出 |
| `--force` | 覆盖已有转换输出 |
| `--locked-source-revision REVISION` | 仅允许 `--mode bundle`；发布 GFM `island_status` 或 V14 bundle 时提供锁定来源版本 |

上述转换参数均要求同时指定 `--dss-to-rss`。`--output` 选择生成的脚本或 bundle 路径；
`--result-dir` 才是计算结果目录，二者不能混用。转换校验与正式运行的区别如下：

| 命令形式 | 是否执行求解 | 是否写转换产物 |
|---|---|---|
| `--dss-to-rss`（linked） | 不执行；解析和转换检查仍会进行 | 写 `.rss`，保留对原 DSS 源树的引用 |
| `--dss-to-rss --mode bundle` | 在暂存 bundle 中自执行求解校验 | 校验成功后发布 `.rssbundle` 目录 |
| `--dss-to-rss --check`（包括指定 bundle 模式） | 执行求解校验 | 不写脚本或 bundle，也不导出结果表 |
| 随后 `--df CASE.rss` 或 `CASE.rssbundle` | 重新执行 | 仅加 `--result-dir` 时导出结果表 |

生成 linked RSS 成功不等于求解成功；缺少 Native 后端等问题可能到运行脚本时才暴露。
bundle 转换可能耗时较长，因为它包含自执行求解；它不会自动把校验结果保存到结果目录。

```bash
tensoreval --dss-to-rss --output /tmp/case.rss path/to/case.dss
tensoreval --df --result-dir /tmp/case-results --output-format parquet /tmp/case.rss
```

依赖跨出入口父目录时，转换可显式传 `--source-root` 指定允许的源树；这个参数不适用于直接
`.dss` 运行。已有 bundle 执行也不接受 `--solver` 或 `--study` 覆盖。
GFM bundle 缺少锁定版本会报 `GFM_LOCKED_REVISION_MISSING`；当前 V14 还要求版本为
`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，否则报 `GFM_LOCKED_REVISION_MISMATCH`。

`--solver auto` 保留源算法，未指定时默认 Normal（`current_injection`）；固定算法的边界见
[DSS 转换参考](dss_to_rss.md)。execution/mixed sequence 的 `para.solver` 接受
`normal|radial|newton`；前两者固定算法并拒绝冲突，旧 `newton` 为矩阵路由，可搭配
Normal/Newton。无 `solver` 且 `algorithm=radial` 时走辐射状，其它按显式算法、源设置、Normal
默认值依次选择。完整规则见[函数参考](dsa_function_reference.md#dss-execution-plan)。
本页入口表描述直接引擎能力，受管 Agent/参数卡限制见[直接调用与受管目录边界](dsa_function_reference.md#直接调用与受管目录边界)。

转换器先解析完整 DSS 命令流再分类。对 PSA 已支持续接合同的混合研究，当前可自动生成
`study_sequence`；没有续接合同的组合仍返回 `TENSOREVAL.DSS.TRANSLATE.MIXED_STUDY_UNSUPPORTED`，
不能理解为任意研究都能拼接。`--study study-sequence` 还可将符合条件的多个阶段显式提升为
序列，要求至少两个导入阶段；它不是给纯模型自动补齐研究命令的通用开关。
只有模型定义、没有研究命令的入口仍必须用合适的 `--study` 指定研究。schema v3 bundle
可记录研究序列及阶段信息，CLI 仍执行清单中的入口并校验完整结果列表。详细诊断码、bundle
清单和其他语义边界见 [DSS 到 RSS 严格转换](dss_to_rss.md)；本文的执行与导出行为以当前
CLI 代码为准。

`--study`、`--solver`、`--mode` 分别选择研究、求解方法、交付格式。已有命令流先分类，
例如源中已有 Yearly Solve 时，`--study snapshot` 不会截取或改写为 Snapshot，也不保证
报参数冲突。无 Solve 的完整模型应使用 `--study snapshot`；`--study execution` 不追加 Solve。
八种取值的输入前提、源命令优先级、调用方 Snapshot 检查及完整命令组合集中见
[研究类型选择](dss_to_rss.md#study-selection)。

## 5. 暂态仿真的三种入口

`tensoreval` 当前公开的是有界 RMS/phasor 网络动态，不是 EMT，也不表示完整兼容
OpenDSS Dynamic Mode。三种入口使用 PSA V12 基础合同及相应的 V13/V14 扩展：

| 场景 | 入口 | 何时使用 |
|---|---|---|
| 已有可执行 DSS Dynamic/Dynamics 命令流 | `tensoreval CASE.dss` 或 RSS 中的 `ds_dss_dynamic_plan` | 保留 DSS 时间步、故障和保护配置 |
| 需要便携交付或先审查转换 | `--dss-to-rss --study dynamic` 后运行 `.rss/.rssbundle` | 冻结依赖、先 `--check`、部署到其他目录 |
| 上游已经产生类型化 DataFrame | RSS 中的 `ds_network_dynamics` | 显式控制网络、timeline、事件、保护和结果 |

旧的 `ds_motor_dynamics` 仅保留兼容：它固定 28 个参数，只返回 `bus_voltage,motor_state,event`，
并拒绝非空 Storage。新脚本需要 Storage、PVSystem、Generator、故障、完整保护状态或设备连接
审计时使用 `ds_network_dynamics`。

## 6. DSS Dynamic/Dynamics 输入要求

直接执行：

```text
tensoreval --result-dir results CASE.dss
```

转换并执行 bundle：

```text
tensoreval --dss-to-rss --mode bundle --study dynamic --output CASE.rssbundle CASE.dss
tensoreval --result-dir results CASE.rssbundle
```

如果 DSS 已包含 Dynamic/Dynamics `Solve`，通常省略 `--study dynamic`；该参数主要用于没有研究
命令的模型入口。上例第一条命令会执行 bundle 构建校验和自执行，第二条重新运行并导出结果。

DSS 动态入口必须满足：

- 可选 Snapshot 初始化之后只能进入一个有界 Dynamic/Dynamics 生命周期；
- `h/step/stepsize` 必须形成有限、严格为正且固定的外部步长；
- `number`、`hour`、`sec/seconds` 必须形成连续、不能回拨的时钟；多个 Dynamic `Solve` 可累计，
  但不能在中途改变步长；
- `MaxControlIter` 映射到 PSA 潮流控制参数；`Tolerance` 同时映射到潮流参数与动态网络耦合
  容差，省略时 native Dynamic 门面使用 OpenDSS 默认值 `1e-4`。`MaxIterations` 映射到基础
  潮流参数；对算法不同的 PSA 动态网络迭代，它只能提高、不能降低默认的 40 次预算。调用方
  可显式提供 `para.max_network_iterations`，缺列或 null 时再读 `para.max_iter`；预算须为有限正整数；
- 前置 Snapshot 使用 DSS `Vsource` 的实际 `pu`/电压幅值收敛 STATIC RegControl/CapControl，
  再从最终 tap/step 初始化 t=0 动态设备；进入 Dynamic 后普通控制按 Time 延时队列继续运行；
- `ControlMode=Time` 和零时钟 `Time=(0,0)` 可导入；其他控制模式或非零时钟重置失败；
- Fault、TCC_Curve、Fuse、Recloser 和受支持 Relay 按有界合同导入；无曲线 Voltage Relay 作为
  永不拾取的保护对象保留；
- 只读观察按能力使用 V12 表投影或 V13 `monitor` 长表。PVSystem/Storage/VCCS 的
  mode 0/1/3 和 Fault mode 0 可保留声明式定义；Generator的电气模式为 terminal=1 的
  mode 0/1/16/17，绑定自定义程序时才支持mode 3读取变量及导数的接受快照。规范Line mode 0及Line/Transformer已验证
  adders可物化，旧受控或未适配 Line mode 0 仍保留保守观察诊断，不能伪造端流。
  Monitor action、显式采样及运行期修改等未表示的缓冲区生命周期继续拒绝；
- IndMach012 的 Daily/Yearly/Duty 曲线会完整校验并保留，但原生动态运行时不采样；其他设备的
  Dynamic 曲线消费者仍失败关闭；
- VCCS 的显式 RMS 参数支持一相或规范三相模型，保留真实端口及六状态；显式波形模型
  仅限已验证的单设备、单相、强外部参考，与 RMS 模型互斥。未验证保护、失电、孤岛
  及 Independent 混用仍拒绝；RMS 保护仅开放三相整端单次 Voltage Relay，
  VI 另支持 mode 16/32/48 和 residual，详见[电源输入合同](dataframe_schema_reference.md#voltage_source-与-current_source)；
  原样 DG_Prot_Fdr 已完成 9600 步、12 个 Monitor 的完整验收，30 张输入与16张结果在原位、改名搬移、受管及隐藏 DSS 离线运行逐字节相等；
- Generator Model=1 可使用有界 Time 域 `DynamicEq/DynOut`：四则标量 RPN、唯一显式绑定，
  两个有序输出依次表示速度偏差和转角；PVSystem/Storage 自定义方程、其他域及用户 DLL 仍拒绝。
  [原样 Kundur 发布记录](../rssbundle/README.md#generator-dynamic-expression-publication)说明5000步、7个Monitor的验收范围；
- 运行期有界 `New Fault` 及该身份后续的 `enabled` 编辑或 Enable/Disable，在 Solve 屏障后
  下放为下一实际样本的故障事件；启停不能引用此前未由运行期 `New Fault` 创建的身份；
- 运行期 `Open/Close` 只接纳单个 Line/Switch 目标，不接受额外端子／导体参数。
  Line 下放为第一端全部导体动作，Switch 保留整开关拓扑动作。其他未映射设置、对象编辑和启停、
  逐导体保护及 EMT 继续失败关闭；上述限制属于 DSS 命令适配，不替代类型化事件 API 的独立合同。

需要显式收紧数值精度和提高预算时，可用单行 CSV 冻结动态 bundle 的参数，例如 `numeric.csv`：

```csv
tol,max_iter
1e-12,1000
```

```text
tensoreval --dss-to-rss --mode bundle --input para=numeric.csv --output CASE.rssbundle CASE.dss
```

此入口只允许 `tol`、`max_iter`、`max_network_iterations`，结果集合仍由生成器冻结。
源中的显式 `Tolerance` 优先；源码 `MaxIterations` 仍可提高动态预算。
`project_dss_dynamic_plan(path, para)` 把这些设置写入受管 `spec`；直接使用
`ds_network_dynamics` 时仍须通过显式 `spec.max_network_iterations` 配置动态网络预算。

Distance/TD21 当前只覆盖完整三相端口、整端动作的已验证子集。对象和属性的详细边界见
[OpenDSS 兼容矩阵](opendss_compatibility_matrix.md)。

RSS 函数形式为：

```text
[results...] = ds_dss_dynamic_plan("CASE.dss", "result1,result2");
[results...] = ds_dss_dynamic_plan("CASE.dss", para);
[results...] = ds_dss_dynamic_plan("CASE.dss", "SOURCE_ROOT", para_or_results);
```

第一个参数必须是本地路径。三参数形式只用于限定依赖根。第二或第三参数必须是逗号分隔的结果
字符串，或一张由 `para.result` 选择结果的 DataFrame；省略 `para` 的字符串形式固定采用
`line_model=exact`。未知、重复或空结果名，以及左值数量不匹配都会失败。

## 7. 显式 DataFrame 暂态输入

```text
[results...] = ds_network_dynamics(
    network_1, ..., network_20,
    timeline, event, tcc_curve, fuse, recloser, relay, fault, spec, para
);
```

上例为 V12 的 29 参数形式，任何位置都不能省略：

1. 前 20 张表按完整网络顺序传入；`storage` 是第 20 张，可非空；
2. `timeline` 必须非空，必需 `time_s:f64`，可选
   `source_scale_re:f64=1`、`source_scale_im:f64=0`；所有值有限，`time_s` 严格递增；
3. `event`、`tcc_curve`、`fuse`、`recloser`、`relay`、`fault` 和 `spec` 没有配置时仍传零行
   DataFrame；非空时必须满足各自 schema；
4. `event` 用于明确时刻的 fault/topology/protection/storage/availability 操作；`fault` 用于带
   `on_time/off_time` 生命周期的受保护故障对象，不能互换；
5. `spec` 只能为零行或一行，控制电机机械负载、网络校正迭代、容差、松弛和同刻动作轮数；
6. `para` 必须占据第 29 个位置，可为零行；`result` 选择输出，`base_frequency_hz` 若存在必须是
   有限正数，公共潮流参数按 `PfParams` 解析。

同一个 `ds_network_dynamics` 入口还接受 30 和 35 参数形式；其他参数数量会失败：

| 版本 | 参数数量 | 在前 29 张表之后追加的输入 |
|---|---:|---|
| V12 | 29 | 无 |
| V13 | 30 | `monitor` |
| V14 | 35 | `monitor`、`handoff_bus_phase`、`handoff_storage_state`、`handoff_control_state`、`prelude_island_status`、`dynamic_handoff` |

V14 的交接表用于已支持的 Snapshot/GFM 初始化续接，需要匹配对应合同；不能以任意零行表
拼凑通过检查。当前 V14 交接消费端只接受 Storage owner，导入器能识别 PVSystem 激活不代表
端到端动态求解已支持 PV owner。参数与结果版本应一致，基础 29 参数调用不能请求扩展版本独有的结果。

逐列类型、事件 `kind` 对应的条件必需列、spec 默认值和完整网络顺序见
[网络动态输入与结果](dataframe_schema_reference.md)。零行表只表示
子系统未配置，不会绕过对非空表的校验。

## 8. 暂态输出及版本扩展

V12 函数缺省只返回 `bus_voltage`。直接执行 Dynamic `.dss` 以及转换器生成的基础 Dynamic
RSS/bundle 会请求以下 15 张表；若导入识别为 V13 Monitor 扩展，会再增加 `monitor`；若包含
V14 Snapshot/GFM 初始化交接，还会增加 `gfm_state`、`island_status`，共 18 张。
这些扩展不会让旧 bundle 自动增加输出，具体集合仍以该入口及 `study.results` 为准。
下面列出基础 V12 表：

| 类别 | 结果名 | 主要内容 |
|---|---|---|
| 网络电气量 | `bus_voltage` | 母线逐相复电压、幅值和角度 |
| 网络电气量 | `branch_current` | 元件各端子逐相复电流、幅值和角度 |
| 网络电气量 | `source_flow` | 电源端电压、电流和 P/Q |
| 动态设备 | `pvsystem_state` | PV 电流、P/Q、调制、控制误差和 SafeMode |
| 动态设备 | `storage_state` | Storage 电流、P/Q、命令、能量和 SOC |
| 动态设备 | `motor_state` | 电机滑差、转速、转角、P/Q 和电磁转矩 |
| 动态设备 | `generator_state` | Generator 电气量、内部电势、转角、转速和功率 |
| 求解审计 | `solver_trace` | 预测/校正迭代、残差和收敛标志 |
| 事件与保护 | `event` | 输入、故障、控制和保护事件是否应用及原因 |
| 事件与保护 | `fault_state` | 故障投退、清除、电流和状态变化原因 |
| 事件与保护 | `protection_state` | Fuse/Recloser/Relay 量测、计时、动作和锁定状态 |
| 事件与保护 | `frt_state` | 电压/频率穿越区、连接状态和功率状态 |
| 控制 | `control_state` | 调压器、电容器等普通控制的量测、到期动作和终态 |
| 设备汇总 | `device_state` | Load/PV/Storage/Generator 的 enabled、P/Q 和连接原因 |
| 连接审计 | `device_protection_connection` | owner、端子/导体连接及设备聚合连接状态 |

以上 15 张 V12 表均包含 `time_s` 和 `sequence`。除 `event` 的 `sequence` 位于事件身份列之后外，
其余结果以二者开头。引擎会在外部样本之间插入故障切换、保护到期、普通控制和 FRT 边界；同一个
`time_s` 可以有多个动作前后状态，必须用 `(time_s,sequence,设备身份列)` 连接和排序，不能只按
时间去重。

扩展表有独立键合同：V13 `monitor` 沿用监视器长表的 `time,monitor,element,terminal,phase,channel`
等字段，不含 V12 的 `time_s,sequence`；它按外部样本物化，跳过初始 timeline 点，同刻多个内部
状态选取最小 `sequence`。V14 `gfm_state` 含 `time_s` 但没有 `sequence`，`island_status`
使用 `epoch,step,time,island`。连接这些表时应分别使用其 schema，不能套用基础15表的键。

电压、电流、有功、无功和角度单位分别为 V、A、W、var 和 degree。PV/Storage 的 P/Q 正值表示
向网络注入，Storage 充电有功为负；电机 P/Q 正值表示流入电机。未配置的设备族返回带固定 schema
的零行表。15 张表的精确列顺序见
[DataFrame schema 参考](dataframe_schema_reference.md)，不能从
OpenDSS Monitor 列名推断。

## 9. 暂态结果选择与验收

建议按问题选择最小结果集合：

| 目标 | 建议结果 |
|---|---|
| 电压和收敛 | `bus_voltage,solver_trace` |
| 故障电流和开断顺序 | `branch_current,event,fault_state,protection_state` |
| Distance/TD21 动作 | `branch_current,event,protection_state,device_protection_connection` |
| PV/Storage/FRT | `pvsystem_state,storage_state,frt_state,device_state` |
| Generator/电机机电响应 | `generator_state,motor_state,bus_voltage,solver_trace` |
| 调压器和电容器动作 | `control_state,event,bus_voltage` |

至少检查：退出码为 0；`solver_trace.converged` 全部为 true；残差有限且满足研究容差；时间和
sequence 非递减；输入事件在 `event` 中有明确的 applied/reason；保护终态同时核对
`protection_state`、`device_state` 和 `device_protection_connection`。与 OpenDSS 比较时排除双方
离散事件边界的约定窗口，再按稳定键比较复数电压和电流。详见
[验证与故障排查](validation_and_troubleshooting.md)。

仓库内可直接执行的暂态保护案例：

```text
tensoreval --result-dir /tmp/dynamic-results \
  sparrowzz/dss/rssbundle/Examples/DistanceRelays/DistanceRelayTest.rssbundle
```

同目录的 `ReverseDistanceRelayTest`、`TD21RelayTest` 和 `ReverseTD21RelayTest` bundle 也已完成
OpenDSS 数值、动作顺序、动作次数、终态和独立目录自执行门禁。

## 10. 已导出 DSS 结果的语义审计

```bash
tensoreval --audit-dss-results /tmp/gfm-results > /tmp/gfm-audit.json
```

该模式读取已有结果，不运行 DSS 或 RSS，不要求位置参数，也不需要再指定 `--result-dir`。
成功时标准输出是一行确定性的 JSON；检查失败时返回非零退出码，并在标准错误打印
`Failed to audit DSS results`。参数解析后审计分支最先执行，建议单独调用，避免与运行参数混用。

它只支持以下两类严格 schema 合同，不是任意 CSV/Parquet 目录的通用审计工具：

| 路径 | 必需文件 | 可选文件 | JSON 主要内容 |
|---|---|---|---|
| execution/QSTS 岛状态 | `bus_phase.parquet`、`island_status.parquet` | `solve_attempt.parquet` | 求解尝试数、岛状态计数、owner 序列、限流行及逐尝试状态 |
| Dynamic GFM | `bus_voltage.parquet`、`gfm_state.parquet`、`island_status.parquet` | 无 | 动态 epoch、样本数、岛状态、owner、锁定版本和容量终止信息 |

目录中只要存在 `bus_voltage.parquet` 或 `gfm_state.parquet`，就选择 Dynamic GFM 路径，
并要求上述三张表全部存在且 schema 匹配。因此，只有 `voltage.parquet` 的 IEEE13 bundle、
只有 V12 结果的普通暂态案例，不能直接用于该审计。不要把不同案例的结果混到同一目录。
审计校验字段类型、状态组合、稳定键和跨表关联，不重新求解，也不完成 OpenDSS 数值对标；
合法的失电或容量不足状态也可能通过合同审计，应继续检查 JSON 中的 `outcome_counts`。

## 11. 常见用法问题

| 现象 | 原因与处理 |
|---|---|
| 终端显示有省略号 | 人类可读的 DataFrame 显示被截断；使用 `--result-dir` 导出完整表 |
| 只有 `voltage`，没有电流/损耗文件 | 入口只返回这一张表；先核对 `study.results` 或函数的结果选择 |
| CSV 导出提示不能保存 List | 返回集合包含嵌套列；改用 `--output-format parquet` |
| `.rss` 调用 DSA 函数却未按表执行 | 普通脚本需要 `--df`；bundle 和直接 DSS 才自动选择结果路径 |
| `--output-format` 报缺少参数依赖 | 还需要 `--result-dir DIR` |
| `--solver`、`--study` 报要求转换参数 | 它们只与 `--dss-to-rss` 联用；运行时选择在脚本参数或 bundle 中确定 |
| bundle 拒绝 `--input` | 输入已冻结，重新转换 bundle，或使用独立 `--df` 脚本 |
| bundle 报 `HASH_MISMATCH` | 清单记录的文件被修改；恢复原文件或重新生成 bundle |
| 已有结果目录中混有旧文件 | 导出只覆盖同名文件，不清理目录；为每次案例运行选择独立目录 |
| 打印成功提示后仍非零退出 | 可能在写文件阶段失败；检查标准错误，不能只匹配成功提示 |

## 12. 本页对应实现

本页按以下代码核对；实际使用时也应确认二进制来自对应源码版本：

- [CLI 参数、模式分派、结果写出及审计](../../../mems/src/bin/tensoreval.rs)
- [转换参数与 linked/bundle/check 分支](../../../mems/src/dss2rss.rs)
- [研究分类](../../../mems/src/dss2rss/classify.rs)与[转换执行选项](../../../mems/src/dss2rss/compiler.rs)
- [bundle 校验、自执行及结果合同](../../../mems/src/dss2rss/bundle.rs)与[生成脚本的结果选择](../../../mems/src/dss2rss/emit.rs)
- [DataFrame 最大依赖层输出](../../../mems/src/ml/expr_df.rs)、[输入文件读取](../../../mems/src/ml/query/input.rs)与[局部 include 展开](../../../mems/src/ml/parse/includes.rs)
