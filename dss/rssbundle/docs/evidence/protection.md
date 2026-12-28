# DOC 与配网保护发布证据

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

## 本页记录

- [DOC 1_1 原始两阶段发布证据](#doc-1-1)
- [DOC 1_2原始两阶段发布证据](#doc-1-2)
- [DOC 2_1原始馈线退出案例发布证据](#doc-2-1)
- [DOC 2_2原始相间故障案例发布证据](#doc-2-2)
- [DG Protection Snapshot 发布证据](#dg-protection)

<a id="doc-1-1"></a>

## DOC 1_1 原始两阶段发布证据

原记录：`doc_1_1_publication_evidence.md`。

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Examples/DOCTechNote/1_1.dss` 原样接入。
六份官方依赖保持原始字节，保留68个Relay、77个EnergyMeter及SLG故障，不使用删除设备的诊断副本。
[机器证据](../../evidence/publications/doc_1_1_publication_evidence.json)登记源、引擎、二进制、manifest、输入及输出SHA。

<a id="doc-1-1--执行和计量边界"></a>

### 执行和计量边界

复用 `dss_execution`／40表 `ds_execution_plan`，发布冻结
`solver=newton, algorithm=newton, line_model=exact, result=bus_phase`，未新增门面。
独立消费者同时对标Normal与Newton。`Relay..* DebugTrace`只支持精确选择器与布尔属性；
PSA保留非电气诊断，不复制原生详细EventLog文本。

新可选 `zone_policy=native_snapshot` 只处理单步、关闭计量采样的Snapshot，保留完整Class.Name、
计量器声明顺序及全局支路／负荷首次归属。默认legacy和可空字段合同保留；
只允许Reset/Clear和只读ZoneList，自动采样、Take、Save、分配和削减拒绝。
原生67寄存器共5159项未采样值为0或最大值初始化哨兵-1e50，仅作为原始状态前提；
PSA采样输出为空，不声明67寄存器映射、积分、容量或EEN/UE一致，也不声明原生DFS顺序一致。
原生Snapshot时钟保持0；PSA内部单步时标不作为原生推进时间。

<a id="doc-1-1--物理模型和数值门禁"></a>

### 物理模型和数值门禁

无调压／逆变／储能／切换控制或外部策略的矩阵Snapshot母线故障，用独立电路副本求非线性负荷工作点，
保护、源流、损耗和电气输出消费同一点；完整导体、跨母线、中段及复杂控制组合保留既有边界。
保护保持闭合时不能退回故障前电压；分闸及跨Solve开断保留实际已接受快照和调度。
DSS Snapshot／QSTS ExecutionProfile按线路声明时的EarthModel选择（原生默认Deri）构建几何，
显式选择保留；普通静态／纯PSA门面既有几何默认不变。三个几何原型另比较81个原生R/X/C分量。
详细短路的单右端项改用已有稀疏求解器，避免求完整逆矩阵；真正驱动点阻抗提取入口保持原合同。

正式消费者以固定1e-3门限和精确线路模型验证：

- 两阶段各1170节点、源功率和损耗；
- 68个Relay的完整被测／被控绑定、端子、闭合终态及故障保持启用／活动／未清除；
- 77个计量定义、1315个支路成员、624个负荷归属和231边界相V/I/PQ；
- 1245条线路的两阶段端点／三相身份，以及81个几何矩阵分量。

原始10张CSV及元数据共11份文件，六组合成区域的12份文件，均由独立目录、独立NewContext重生成并逐字节比较。
已登记493个参考case、839张受管理CSV输出表；本例新增8个case／16张表。

<a id="doc-1-1--发布和搬移"></a>

### 发布和搬移

严格检查约1.283秒，bundle生成并自执行约1.431秒。
原位与独立改名搬移运行约1.343／1.207秒，
Parquet SHA均为 `919ab62d5ca2a06f7f18a8a310425877a530e68138e7b1503b5c060b4cc28819`。
直接读取已保存Parquet，最终1170节点最大归一化复电压误差 `1.11896537139e-06`，
RMS为 `6.16873036891e-07`，未用另一轮求解代替产物检查。

当前清单209个发布入口、63个未支持独立入口、576个片段。仅提升1_1；
1_2、2_1、2_2仍需各自通过原生、保护和搬移门禁。完整验证命令与结果摘要将由机器证据的verification字段登记。
消费端须使用匹配binary和新资源snapshot；本文不代表zjudss已完成新增案例的服务验收。

<a id="doc-1-1--最终验证"></a>

### 最终验证

14项DOC测试、615项导入、53项短路、43项参考清单、151项CLI及98项目录测试全部通过。
完整运行时投影审计209启用、0禁用，目录完整性诊断为零。一次独立整体审查的4项Important与1项Minor
均通过同批回归闭合；对应日志SHA与测试名见机器证据。未运行全仓格式化，未自动提交或推送。

<a id="doc-1-2"></a>

## DOC 1_2原始两阶段发布证据

原记录：`doc_1_2_publication_evidence.md`。

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，原样接入 `Examples/DOCTechNote/1_2.dss`。
六份官方输入保持原始字节；故障为S203单相接地，保留68个Relay和77个EnergyMeter。
复用1_1已经实现的模型、保护队列和未采样Snapshot计量合同，本轮没有生产代码改动。
[机器证据](../../evidence/publications/doc_1_2_publication_evidence.json)冻结源、参考、引擎、binary、manifest和实际产物SHA。

<a id="doc-1-2--独立原生门禁"></a>

### 独立原生门禁

OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5使用独立NewContext，分别执行原始Master前缀和完整1_2，
不覆盖原生算法或容差。9张CSV与元数据共10文件，在独立目录重生成后逐字节一致。
消费者 `psa/tests/doc_reference.rs::official_doc_1_2_matches_original_native_snapshot_and_meter_definitions`
对Normal和Newton均显式使用精确线路模型，归一化门限固定1e-3，核对：

- 两阶段各1170节点、源功率和损耗；
- 68个Relay完整被测／被控对象、端子、闭合终态；S203故障保持活动、启用且未清除；
- 77个计量定义、1315个支路成员、624个负荷归属及231边界相V/I/PQ；
- 1245条线路两阶段端点和三相输出身份。

几何与1_1公共源完全相同，沿用既有Deri模型与独立矩阵门禁，没有新增几何模型。
参考清单现为494个case／848张受管理CSV；本例增加1个case／9张CSV。

<a id="doc-1-2--执行与搬移"></a>

### 执行与搬移

复用 `dss_execution`／40表 `ds_execution_plan`，冻结
`solver=newton, algorithm=newton, line_model=exact, result=bus_phase`，无新门面或profile。
严格检查约1.159秒，bundle生成及自执行约1.381秒；
原位／改名搬移约1.142／1.075秒，实际Parquet逐字节一致，
SHA为 `6a185bc0bf953c9349e4c11b9bf49d314de43683e3060919b5aa07222ada03c7`。
直接读取已保存Parquet，最终1170节点最大归一化复电压误差 `4.4203184063e-06`，
RMS为 `2.34674357534e-06`；完整Rust消费者另行验证两阶段2340节点。

<a id="doc-1-2--计量和输出范围"></a>

### 计量和输出范围

原生Snapshot时钟保持0，无自动能量采样。5159个原生寄存器初始化值为0或-1e50哨兵，
PSA对应采样输出为空；不声明67寄存器映射、积分、容量、EEN/UE或原生DFS顺序一致。
`zone_policy=native_snapshot`仍只开放闭合计量边界的未采样单步Snapshot；
Take／Save／自动采样／负荷调整继续拒绝。DebugTrace保留非电气诊断，不复制原生详细EventLog文本。

<a id="doc-1-2--自动接入停止边界"></a>

### 自动接入停止边界

当前210个发布入口、62个未支持独立入口、576个片段。按顺序检查下一项2_1：
原始 `Open Line.10_sw` 省略端子，被依赖导入器以 `READ.DSS.LINE_UNRESOLVED` 拒绝。
独立原生实际使用端子2；仅在诊断副本补 `term=2` 后，PSA又在epoch 1的保护后计量阶段失败。
原生有9个保护开断且9个计量边界断开，现有区域策略明确拒绝这一组合。
CLI通用计量错误尚不能给出PSA逐目标开断顺序；这里的9个目标仅指独立原生观测。
继续需要扩展活动端子上下文及保护后开断计量区域合同，按用户指定边界停止；2_1／2_2不提升。
详细原生状态与失败摘要见本页[机器证据](../../evidence/publications/doc_1_2_publication_evidence.json)的stop字段。
消费端需匹配binary并重启生成新snapshot；本轮未部署或执行zjudss服务验收。

<a id="doc-1-2--最终验证"></a>

### 最终验证

DOC消费者15项、参考清单43项、Python目录98项全部通过；全目录运行时投影审计210启用、0禁用，
目录完整性诊断为零。生产文件与CLI SHA同1_1发布版本逐项相等；本轮重建DOC测试，
参考清单与投影审计复用现有测试程序读取当前资产。命令与日志SHA见机器证据verification字段。

独立整体审查确认1_2接入与2_1停止依据；发现的诊断元数据和函数定位均已更正。
2_1清单现按原始日志完整记录3种／85条诊断；修复后相关检查全部复验通过，无遗留审查项。

<a id="doc-2-1"></a>

## DOC 2_1原始馈线退出案例发布证据

原记录：`doc_2_1_publication_evidence.md`。

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，原样接入 `Examples/DOCTechNote/2_1.dss`。
六份官方输入保持原始字节，保留 `Open Line.10_sw` 的缺省端子、68个Relay和77个EnergyMeter。
[机器证据](../../evidence/publications/doc_2_1_publication_evidence.json)冻结源、参考、生产代码、binary、manifest及实际产物SHA。

<a id="doc-2-1--本轮实现"></a>

### 本轮实现

复用现有DssSession拦截接口，仅在PSA执行投影下放已确认的活动端子，本例有效端子为2。
新建Line默认1；母线节点重建后为2，重复Solve不会自动重置；显式开合/选择按各元件跟踪，
Clear清除状态。控制绑定、非Snapshot模式或继承使状态不确定时继续拒绝。完整目标加引号，
避免带分隔符的名字被截断成另一条线路。末次Solve后未执行尾部不参与推断；
MakeBusList、非线路enabled、BatchEdit和位置参数控制绑定造成的不确定性继续拒绝。
原始DSS与公开事件不改，powerio固定版本不换；独立谐波代理与续算保持历史缺省端子1。

无故障、无调压/逆变/储能/外部策略的被动矩阵Snapshot，仅本地DOC Relay的组合允许
在保护开断后继续按拓扑求解，直到其他保护稳定；不扩展复杂故障或混合保护组合。
此前只执行第一批5个动作便返回，本例现在完成9个动作，最终控制目标和端子与原生一致。
同轮内部先后顺序不作为相同承诺，也不复制原生详细DebugTrace EventLog文本。

共享native_snapshot区域保留开断计量边界自身，并沿另一侧按声明顺序认领支路/负荷，
不能直接把区域清空。公开支路端口电压改为原母线电压，内部悬空节点只用于电路方程。
未知物理端口绑定返回错误，已知接地端口输出零电压，避免输出构造panic。
本轮沿用zone_policy，没有新增字段或门面，仍仅限关闭能量采样的单步Snapshot；
Take／Save／自动采样／分配／削减、复杂绕组和含点负荷名保持拒绝。

<a id="doc-2-1--独立原生门禁"></a>

### 独立原生门禁

OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5分别在独立NewContext运行Master前缀与完整2_1，
不覆盖原生算法或容差。10张正式CSV与元数据、4组小型开断区域CSV/元数据共19文件，
在独立目录重生成后逐字节一致。正式消费者对Normal和Newton均显式exact、固定1e-3门限，核对：

- 两阶段各1170节点、源功率和损耗；
- 全部68保护器的完整对象/端子绑定与终态，9个实际执行的DOC开断目标/端子；
- 全部1245线路两阶段端点/三相身份及10个线路开断端子（含手动10_sw）；
- 77计量定义、1314支路成员、624负荷归属与231边界相V/I/PQ。

每种算法两阶段共6次电气求解；原生控制迭代5与PSA内部计数不作相同承诺。
原生Snapshot时钟为0，PSA内部单步时标不是原生推进时间。5159寄存器为未采样的0/-1e50初始化，
PSA能量样本为空；不声明67寄存器映射、积分、容量或EEN/UE等价。
参考清单现为499个case、862张受管理CSV；本轮新增5个case／14张CSV。

<a id="doc-2-1--发布与搬移"></a>

### 发布与搬移

复用 `dss_execution`／40表 `ds_execution_plan`，冻结
`solver=newton, algorithm=newton, line_model=exact, result=bus_phase`。
严格检查约2.769秒，bundle生成及自执行约2.709秒；
原位和独立改名搬移运行约2.739／2.479秒，Parquet逐字节一致，
SHA为 `7922f786728027ebc128c819ccbb18d2f2020eada4a1a2e309a3eae6a8f02074`。
直接读取已保存Parquet，最终1170节点最大归一化复电压误差 `1.35125450745e-05`，
RMS为 `1.35690353183e-06`，最大绝对误差约0.00911223V。
没有用另一轮求解替代产物数值检查。完整Rust消费者另验证两阶段2340节点。

当前211个发布入口、61个未支持独立入口、576个片段。2_2未提升。
消费端需匹配新版binary并重启生成新snapshot；本轮未部署或执行zjudss新增案例服务/LLM验收。

最终证据已核对源／参考／生产代码／binary／manifest／实际Parquet摘要、目录计数和既有CSV行保留；
DOC 1_1、1_2使用最终新版CLI的Parquet仍与各自历史发布逐字节一致。

<a id="doc-2-2"></a>

## DOC 2_2原始相间故障案例发布证据

原记录：`doc_2_2_publication_evidence.md`。

固定上游 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，原样接入 `Examples/DOCTechNote/2_2.dss`。
六份官方输入保持原始字节，保留p105相间故障、76个Relay与77个EnergyMeter。
[机器证据](../../evidence/publications/doc_2_2_publication_evidence.json)冻结源、参考、生产代码、binary、manifest和实际产物摘要。

<a id="doc-2-2--根因和最小修改"></a>

### 根因和最小修改

官方故障写作p105，网络实际ID为P105；导入校验按大小写不敏感通过，量测却按原拼写查找。
移除新增过流Relay、增加故障R或移除全部保护均不能解决，诊断副本只改母线拼写即可越过首阻断。
修复统一在DSS故障下放处绑定首／第二端实际母线ID，原始源和事件不改；小型SLG、同母线LL、跨母线LL大小写执行等价回归已通过。

随后实际轨迹证明只执行首批28个DOC动作便返回，缺少后续7个动作。
复用既有重算循环，仅对被动矩阵Event Snapshot、单个从0投入且无退出的永久同母线LL故障，
以及本地全端子单次DOC／确定时限过流保护开放开断后重算。Current还必须不含相／地曲线及非零瞬时定值；这些组合保留既有开断前工作点合同，本轮不改通用计时器。
保持无Fuse/Recloser、外部策略、调压／逆变／储能等准入边界。
不扩大复杂混合保护或其他故障合同；没有新增电气模型、替换依赖或增加公开门面/schema字段。

<a id="doc-2-2--独立原生与正式消费者"></a>

### 独立原生与正式消费者

OpenDSSDirect.py 0.9.4／DSS C-API 0.14.5独立NewContext运行原始Master前缀与完整2_2，不调整算法或容差。
11张正式CSV及元数据共12个文件在独立目录重生成后逐字节一致，参考清单500个case／873张受管理CSV。
F6原始入口没有详细动作日志，仅在独立诊断重放打开F6 DebugTrace；全部节点复电压与未改原始入口逐值相同。
正式电气CSV仍取原始入口，诊断重放只补充F6实际开断时刻。

Normal／Newton均显式exact、固定归一化1e-3门限，核对两阶段2340节点、源功率／损耗、全部1245线路身份及开断端子，
76保护器的完整绑定和终态、35个实际开断、77计量定义、1315支路成员／624负荷和231边界相V/I/PQ。
32个动作在相对0秒、3个在0.1秒；同轮内部先后和原生详细EventLog文本不作为相同承诺。
故障仍启用且未清除，但最终已隔离，故障端口电流与相电压为零。
轨迹记录6个基础潮流屏障；内部独立故障副本未包含在该屏障计数中，不声明总求解数或原生迭代计数等同。

原生Snapshot时钟仍为0，不把PSA内部时步或保护相对时刻解释成原生推进时间。
5159个原生寄存器仅为未采样0／-1e50初始化，PSA能量样本为空；不声明67寄存器映射、积分、容量或EEN/UE等价。
Take／Save／自动采样等拒绝边界保持。

<a id="doc-2-2--发布与搬移"></a>

### 发布与搬移

沿用 `dss_execution`／40表 `ds_execution_plan`；冻结 `solver=newton, algorithm=newton, line_model=exact, result=bus_phase`。
严格检查约4.833秒，bundle生成与自执行约4.093秒。
原位与独立改名搬移的Parquet逐字节一致，SHA为 `88d27dc2dcea80687e15edd22a993bad5658625e162a7bf6a67c1d706c8627f4`。
直接读取已保存Parquet核对最终1170节点，最大归一化复电压误差 `1.46994923488e-06`，
RMS `2.24662806099e-07`，最大绝对误差约0.00357836V。
没有用另一轮求解替代实际产物核对。

DOC 25项、时序库397项、导入615项、
短路53项与参考清单43项通过。
当前212个发布入口、60个未支持独立入口、576个片段；全目录运行时投影212启用／0禁用、Python98与完整性零诊断通过。
本轮未部署、未执行zjudss新增案例服务／LLM验收，未提交或推送。

最终独立整体审查无Critical、1项Important、无Minor；显式曲线Current误准入已由具名回归先RED后GREEN，并通过修复后的全部相关套件。
重新生成bundle与现有10个发布文件逐字节相同，最终新版CLI再次通过严格转换、自执行、原位／独立改名搬移和真实Parquet门禁。
旧1_1、1_2、2_1在最终新版CLI的Parquet仍与历史发布逐字节相同。所有源／参考／代码／binary／manifest／产物摘要、目录计数和存量行保留已核对。

<a id="dg-protection"></a>

## DG Protection Snapshot 发布证据

原记录：`dg_protection_publication_evidence.md`。

日期：2026-11-12

<a id="dg-protection--固定来源与范围"></a>

### 固定来源与范围

- 官方入口：`IEEETestCases/DG_Protection/DG_Prot_Fdr.dss`。
- 上游：`electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，根目录
  `Version8/Distrib`。
- 入口 SHA-256：`d19abd4047f04549d0421aa63cbef4b7ae215f41091d41280d656bcdf9aad6dc`。
- 发布位置：`IEEETestCases/DG_Protection/DG_Prot_Fdr.rssbundle/`。

入口保持字节不变。执行合同覆盖一个 Snapshot、三相故障、`Transformer.Tg` 端子 2 的原生
开路状态，以及三个 Recloser、两个 Fuse 和一个 Relay 的禁用终态。本次不声明 Monitor 通道、
保护动作时序、Dynamic、GFM 或年度/QSTS 性能等价。

<a id="dg-protection--有界实现合同"></a>

### 有界实现合同

- 只有显式限定的初始 `Open Transformer.<name> <terminal>` 可以进入执行计划；不限定类名、
  非法端子和其他未支持对象继续失败关闭。
- 未指定导体的 Transformer 端子动作遵循 OpenDSS：只切换相导体并保留中性导体。官方
  `Transformer.Tg` 端子 2 的状态锁定为 `[true,true,true,false]`。
- Recloser `New ... Like=...` 只允许后续直接写 `enabled`；其他属性、嵌套 Like 和动作副作用
  继续失败关闭。
- `Vsource.WindGen1` 使用 `X0=1e99` 表示三线电源。它在变压器开路后成为独立电源孤岛；短路
  Norton 系统只在这种无其他设备的三相孤立源母线上补一个零均值公共模基准。
- 活动 Fault 且没有启用 Fuse/Recloser/Relay 时，最终 Snapshot 发布已经计算出的故障后母线
  和支路表；存在启用保护时仍保留原保护时序合同。

<a id="dg-protection--构建严格检查与-artifact"></a>

### 构建、严格检查与 artifact

发布可执行文件使用以下显式 feature 边界构建：

```text
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

- release `tensoreval` SHA-256：
  `4ed3eb8976b4705f6629a50b5d3540ecaa9f004fc7314697f0efd982d78dab59`。
- 严格检查识别 69 条 DSS 语句、1 个 solve epoch、`circuit_bootstrap=true`。
- bundle schema：v2；study：`execution_plan`；兼容性：`opendss-native`；求解器：
  `newton-raphson`。
- source tree SHA-256：
  `6e5dc08d8c1cf82baf4c0350a9654d5863201f9690c51f0e5f260d7fe5e3c8a8`。
- `manifest.json` SHA-256：
  `27b2639b0068951915b7bdf245aaa18a63cbb94da22f2a7fb197341c67f545b8`。

原位置与复制到独立临时父目录并改名后的 bundle 都自执行成功，均输出 26×11 的
`voltage.csv`。两份文件均为 2,671 字节、27 行（含表头），SHA-256 均为
`c4a6024f721f8d02e2f24b12fc8c776abe9567d4b0d546babe38f1daa0f8309f`，且逐字节一致。
artifact 全量检索未发现采集根、`/tmp` 或工作树绝对路径。

<a id="dg-protection--opendss-原生数值门禁"></a>

### OpenDSS 原生数值门禁

锁定参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 直接执行未修改官方入口生成；PSA 不参与
期望值生成。PSA 比较显式设置 `line_model="exact"`。

| 指标 | 结果 |
|---|---:|
| 母线相复电压键 | 26 |
| 非故障零电压键最大相对误差 | `0.005259176861490091` |
| 最差键 | `Bm.2` |
| 原生幅值小于 1 V 的故障母线键，PSA 最大绝对幅值 | `0.0765114979168519 V` |
| OpenDSS 收敛迭代 / 控制迭代 | `2 / 1` |
| 禁用保护对象 | `3 Recloser + 2 Fuse + 1 Relay` |
| `Transformer.Tg` 端子 2 导体状态 | `[open, open, open, closed]` |

门禁使用 `0.6%` 的复电压相对误差上限；实际最大值约 `0.526%`。原生接近零的故障母线电压
单独使用 `0.2 V` 绝对上限，避免用接近零的分母放大数值噪声。

参考生成器、版本、行数和所有输出哈希保存在 PSA 的
`tests/bmopf/opendss_inputs/dg_protection/`，专用回归同时校验来源哈希、禁用控制状态、端子状态和
全部 26 个节点。

目录只把该入口一行从 `unsupported` 改为 `converted`。发布后为 191 `converted`、79
`unsupported`、578 `not_standalone_entry`。
