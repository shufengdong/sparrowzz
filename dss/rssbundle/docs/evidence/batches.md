# 批量入口发布证据

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

## 本页记录

- [五个模型入口 Snapshot 批量发布证据](#five-model-snapshot)
- [后续五个 OpenDSS 执行入口发布证据](#next-five-candidate)
- [第二批五个执行入口发布证据](#next-five-batch-2)
- [第三批五个 ckt24 MemoryMapping 入口发布证据](#next-five-batch-3)
- [最终小候选组发布与终局扫描证据](#final-small-candidates)

<a id="five-model-snapshot"></a>

## 五个模型入口 Snapshot 批量发布证据

原记录：`five_model_snapshot_publication_evidence.md`。

<a id="five-model-snapshot--固定输入与合同"></a>

### 固定输入与合同

- 上游：`dss-extensions/electricdss-tst` 提交
  `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Version8/Distrib`。
- 五个入口都以显式 Snapshot、Radial 和 `line_model=exact` 发布。
- 前四个 bundle 使用发布二进制
  `876ce8e214cec6ad56c541a658406648b3b5eca63cfb618e600459e0596dcc34`；
  GFM balanced 在补齐 converter 的显式 static-projection 路由后使用
  `d3370dd39f3ecefeabbbea8682f46377bbe35d5779c24d35d924901e169c4fe7`。
- 旧二进制对 GFM balanced 的严格检查只报
  `loadshape.pvshape` 和 `loadshape.LoadShape1` 两个
  `PSA.DSS.OBJECT.UNSUPPORTED`。新边界只允许显式 static projection 丢弃无消费者的
  LoadShape 计算语义；普通 `import_dss` 和任何被 `Daily`、`Yearly`、`Duty`、
  `CVRCurve`、`ControlSignal` 或全局默认曲线引用的声明仍然 fail closed。

<a id="five-model-snapshot--入口身份与-bundle-门禁"></a>

### 入口身份与 bundle 门禁

| 官方入口 | 源 SHA-256 | 严格检查 | manifest 文件数 | manifest SHA-256 | 搬移结果 |
|---|---|---:|---:|---|---:|
| `Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_kvar.dss` | `9d6ad8c4671f4662459a0d6f5945ae884448b05fe3d14079acce58bb78318099` | 12 条语句，1 epoch | 3 | `6cbf15d0bb6e3ad1f9001a4406b68b4d88b514151d58bc1bbcf6c0f144294146` | 3 行电压 |
| `Examples/InverterModels/PVSystem/CurrentkvarLimite/PV_currentkvarLimit_kvarNEG.dss` | `7ee44094d1a4fcbe4f01d0c076f9b69e2a07059572cbfd98e17826f95bded7ff` | 12 条语句，1 epoch | 3 | `8a28fecbb18be23fa27736b7e438120ce9b4fc707496fac8be8f2db8d4bef5b2` | 3 行电压 |
| `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/Master-unbal.dss` | `303089cddf567f758594f54730963a416e5caaa6004bfb04e7bbe73bd7c2f364` | 7,590 条语句，1 epoch | 14 | `9673701081b345ca420667da9e86a294303ef1a2df74a5ada46c3d2a23da3c14` | 11,038 行电压 |
| `IEEETestCases/8500-Node/Master.dss` | `9bd0e17f33e9ec7e0baa46693abeec069b148cbee8477301d77450f95d601ad8` | 6,413 条语句，1 epoch | 14 | `604ba246bbb132e1bd7e9272e3c7b8e0b13cd586801f8a1655066b8853c1ee8b` | 11,038 行电压 |
| `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/Master.dss` | `901c7cdf24abf5a05e00643cfec2a6d60b669468c7e35c14f43bb268df223425` | 6,416 条语句，1 epoch | 16 | `cee45815d13e77c585bd165f5393cff6982a2b6bd53fd96ac23be62d5a90b73c` | 11,038 行电压 |

每个 bundle 的 schema-v2 manifest、`radial` solver、`ds_radial_pf` source function 和全部
`.files[]` SHA-256 都已重新校验。五个 bundle 均复制到独立 `/tmp` 父目录后直接执行成功；closure
中没有固定上游临时目录或工作树绝对路径。GFM balanced 的 16 个 manifest 文件明确包含
`LoadShapes.dss` 与 `LoadShape1.CSV`，因此保留原始资产闭包而不把两条曲线应用到 Snapshot 网络。

<a id="five-model-snapshot--数值等价证据"></a>

### 数值等价证据

两个 CurrentkvarLimite 文件分别从未修改官方源生成 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5
参考，并由两个独立 PSA consumer 检查 3 个复电压和 3 个 PV 相 P/Q。电压最大归一化误差门限为
`1e-9`，相功率绝对误差门限为 `1e-6 W/var`。`kvarNEG` 只体现在文件名和 `casename`；官方内容仍是
`kvar=500`，两个入口的七张原生输出 CSV 逐字节相同。本发布不把它描述为负 kvar 案例。

GFM unbalanced Master 与既有原生对标入口只有尾部空行差异。balanced 官方 Master 则直接使用
既有 IEEE8500 balanced reference。`ieee8500_original_decks_lower_to_single_step_static_control_execution_profiles`
显式传入 `line_model="exact"`，对 balanced/unbalanced 各比较 8,531 个原生节点、15,882 个端口
电流、15,882 个端口功率、元件功率/损耗、源端汇总和控制终态；本批两次独立重跑均通过。

GFM balanced 与官方 balanced Master 的唯一源差异是 `Redirect LoadShapes.dss`。实际 Master
重定向闭包中没有曲线消费者；两个搬移结果的 11,038 个 `bus + phase` 键完全相同，复电压最大/RMS
归一化误差分别为 `1.2399434592283917e-16` / `1.1045306762394304e-17`，最大绝对误差为
`9.094947017729282e-13 V`（一 ULP 量级）。由此同时闭合了源差异、投影网络维度与最终数值结果
三个门禁。

<a id="five-model-snapshot--目录结论"></a>

### 目录结论

`conversion_report.csv` 只把上述五行从 `not_standalone_entry` 改为 `converted`：计数由
`156/108/584` 更新为 `161/108/579`，独立入口分母由 264 增至 269，尚未发布的独立入口仍为
108。`numerical_comparison.csv` 为五个入口分别记录对应 consumer、门限与搬移结果。

<a id="next-five-candidate"></a>

## 后续五个 OpenDSS 执行入口发布证据

原记录：`next_five_candidate_publication_evidence.md`。

<a id="next-five-candidate--固定输入与构建"></a>

### 固定输入与构建

- 上游：`dss-extensions/electricdss-tst` 提交
  `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的未修改 `Version8/Distrib`。
- release `tensoreval` SHA-256：
  `e7e0a3cba88469a8fc191a927c067f57f0e47be7b39d941a5c8c860de0607f52`。
- 构建命令显式使用 `--no-default-features --features tensoreval-cli,with_dsa_mumps`。
- 所有 PSA/OpenDSS 比较通过 DSS plan 的 `line_model=exact` 合同执行；原生环境为
  OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5。

<a id="next-five-candidate--artifact-身份与搬移执行"></a>

### Artifact 身份与搬移执行

| 官方入口 | 源 SHA-256 | solver | manifest 文件数 | manifest SHA-256 | 搬移输出行数 |
|---|---|---|---:|---|---:|
| `EPRITestCircuits/ckt5/Run_ckt5.dss` | `6fc218c3849f02c655fdbdedb6a35cd13cece50dcbd8bde5223c47d20726c9be` | Radial | 16 | `1ddbffbed1d51e233cfc33d51277ebb9a1eff7c5db0ef9e30cd265e9f544c921` | 34,588,428 |
| `Examples/Scripts/Storage-Quasi-Static-Example/Run_Demo1.dss` | `c94e1d5480e45bf20f2506e48e70ca1eca3fbb5c7ce45acef1317fb892c16999` | Radial | 17 | `e0e0a6b6e85e715c37b245562b75abb7c46b284171716e217cdf4e32177a9581` | 761,964 |
| `IEEETestCases/123Bus/Run_YearlySim.dss` | `7231261d7f13e119b18c03ebe217cdfae3864adc6b453bee858a8fcb796dbac7` | Radial | 11 | `9f16c24c72a0433213d84d0f8f2def6a1ea824f712974763016b9408c882dbbe` | 200,716 |
| `Examples/CIM/IEEE13_Assets.dss` | `679387c9d71611ba238761227dce69df670008517e3f3ba3cfef985b8a0ca92c` | Radial | 4 | `24fd32bc3a52c5e03b84755b607c6ec08e951e85159450e3bed5d64c292f56ff` | 86 |
| `EPRITestCircuits/ckt24/Run_Ckt24.dss` | `27c4e99f714c65576005e2574fd3873a18ee902fc1364c087bcb4f34db932f4c` | Newton-Raphson | 24 | `42562233494ab41974194f90a5e0ef28efe86163812067ddae473760377a6818` | 7,522 |

五个 bundle 均复制到独立 `/tmp` 父目录后直接执行成功。manifest 共声明 72 个文件；从
`sparrowzz` 提交后的 Git blob 逐一复算 SHA-256，零不匹配。Ckt24 官方 CRLF 资产
`AllocationFactors_Base.Txt` 由精确 `.gitattributes -text` 规则保留字节，避免新 checkout
破坏 manifest 哈希。

<a id="next-five-candidate--数值门禁"></a>

### 数值门禁

| 入口 | 最终状态 | 原生节点匹配 | 最大归一化误差 | RMS 误差 | 最大绝对误差 |
|---|---|---:|---:|---:|---:|
| Ckt5 | epoch 1，31,536,000 s，完整 8,760 点 | 3,437 / 3,437 | `8.20624e-4` | `1.67163e-4` | `0.200969 V` |
| Storage Demo | epoch 1，86,400 s，192 个 7.5 分钟点 | 3,437 / 3,437 | `9.34665e-4` | `1.79327e-4` | `0.227861 V` |
| IEEE123 Yearly | epoch 2，2,592,000 s，720 小时 | 278 / 278 | `2.10120e-6` | `1.15223e-6` | `0.00523409 V` |
| IEEE13 Assets | epoch 1，第二次 Solve | 41 / 41 | `2.75110e-3` | `4.37630e-4` | `6.33659 V` |
| Ckt24 | epoch 0，Snapshot | 7,522 / 7,522 | `3.10352e-2` | `3.20093e-3` | `7.31081 V` |

Ckt5 和 Storage 对共同的 3,437 个原生节点全部比较；PSA 另外显式保留 511 个 OpenDSS
节点清单不列出的相槽位，不用这些额外行替代原生键。IEEE13 的两个额外相槽位电压严格为零。
Ckt24 的最差点位于一个低压二次节点，采用锁定的 5% 大型二次网门限；全网 RMS 为 0.3201%。

Ckt5 官方脚本在完成最终 Solve 后请求不存在的 `ckt5mon` 导出，IEEE13 Assets 在第二次 Solve
后请求发行树中不存在的 UUID 文件；两者都只影响求解后外部文件副作用。原生数值读取保留已收敛的
最后电气状态，bundle manifest 则记录并忽略这些非电气副作用，不把它们描述为已生成的文件。

<a id="next-five-candidate--catalog-结论"></a>

### Catalog 结论

`conversion_report.csv` 只把上述五个既有独立入口从 `unsupported` 改为 `converted`。
目录从 161/108/579 更新为 166 `converted`、103 `unsupported`、579
`not_standalone_entry`；独立入口分母保持269。两个原拟选的LVTestCaseNorthAmerican脚本当时因
有序导入限制未发布，未用路径白名单或静默删命令绕过。

2026-12-09复核更正：两个原始入口各有一个Solve，旧记录对“数百个跨场景清空、重建”的
解释不成立。初始开关排序及LineCode有效快照关联修复后，两例已完成独立原生数值及搬移验证并
发布，见[低压网发布记录](feeders.md#lv-north-american)。本页其余内容保留原五例的历史证据。

<a id="next-five-candidate--最终回归"></a>

### 最终回归

五个案例全部处理、bundle 与 catalog 提交完成后，才运行本批第一次完整集成套件；随后用测试框架
`--quiet` 复跑以取得未被逐项名称截断的汇总：

```text
CARGO_TARGET_DIR=/home/dongshufeng/IdeaProjects/eig-rs/target \
  cargo test -p psa --features mumps-static --test dss_import -- --quiet

test result: ok. 522 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 286.45s
```

<a id="next-five-batch-2"></a>

## 第二批五个执行入口发布证据

原记录：`next_five_batch_2_publication_evidence.md`。

<a id="next-five-batch-2--固定输入与合同"></a>

### 固定输入与合同

- 上游固定为 `dss-extensions/electricdss-tst` 提交
  `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Version8/Distrib`。
- 发布用 `tensoreval` SHA-256 为
  `53b3358d1b9d7b9e3ed7956d31d1a77e708ffdfbbe061c2db1d916c8be9dac3e`；构建命令显式使用
  `--no-default-features --features tensoreval-cli,with_dsa_mumps`。
- 数值参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 生成；锁定 CSV SHA-256 为
  `1f7fd4fe6bac7d1ace680c0167164d5ad28396ab54f6237562c8f15ca24ccf45`。
- 所有 PSA/OpenDSS 数值 consumer 都显式设置 `line_model=exact`。三个 Ckt24 入口执行 100 个
  Daily 时点；Paulo 入口执行 Snapshot 加 24 个 Daily 时点；Matlab IEEE 519 文件只发布其自身的
  初始化 Snapshot，不声明外部 `Main_Script.m` 驱动的谐波循环等价。

<a id="next-five-batch-2--入口身份与-portable-bundle"></a>

### 入口身份与 portable bundle

| 官方入口 | 源 SHA-256 | manifest 文件数 | manifest SHA-256 | 搬移输出 |
|---|---|---:|---|---:|
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24-nomm.dss` | `8a26e40705c7ecf1cc2bd5de4cec1b831aee87638b37295246c40f1d80d21866` | 25 | `3e6a01b90d54817dfe9b0941b84c790476d9295488d107a2782f92807b77dcd9` | 752,200×11 |
| `Examples/Paulo_Example/DSSFiles/MASTER_RedeTeste13Barras.dss` | `4f89440ea97eaa762baa6463a2c1852296abc80ebbc75b95964b3351594201ac` | 21 | `d357e4e4b92e8f6a386da6e48777d91eaaa56f36f121b44bc81c0047ec6bb632` | 1,025×11 |
| `Examples/Matlab/HarmonicT_MATLAB/IEEE_519.DSS` | `41e09c7d8a032095a2d673a74b07c47ad2f35b21f47f2fb01ce7d62723c60404` | 7 | `656d1b033e6dedbc7cd759a8abe50617a19f85136ce26c33ab47b570c0b815c0` | 24×11 |
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24-mm-csv-p.dss` | `a7f381d4aaab2817d947ea95859c7827b3cdea11d2e79bd2327137d0936f0225` | 25 | `c2a683eabb98ff9f36bbb9dfe87a32d7c5d615b805feb12514bba5fb8ffc6b43` | 752,200×11 |
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24-mm-csv-pq.dss` | `fea128432622113ab6262bf0332347a687340f27e3f2d13bfca76504e0db7134` | 25 | `dc69ec5c7b98484e0435b4d645863e4f4084ae8d3bfdc50a4b7532d32950f89d` | 752,200×11 |

五个 schema-v2 manifest 均通过 artifact、entry、投影、排序唯一相对路径、目录边界、声明文件
SHA-256 和结果表名称校验。实际文件集合严格等于 `.files[]` 加 `manifest.json`，无未声明文件。
五个目录复制到独立 `/tmp` 父目录并改名后直接执行成功。

官方 `AllocationFactors_Base.Txt` 使用 CRLF 且扩展名大小写混合。bundle 的 `.gitattributes` 已补充
`*.Txt -text`；对新提交的全部 103 个 manifest 声明 Git blob 重新计算 SHA-256，零不匹配，确保
fresh checkout 不会因换行归一化破坏 manifest。

<a id="next-five-batch-2--数值门禁"></a>

### 数值门禁

| 案例/状态 | 电压覆盖 | 最大归一化误差 | RMS 误差 | 源相 P/Q 最大误差 | 门限 |
|---|---:|---:|---:|---:|---|
| Ckt24 non-MM、CSV-P、CSV-PQ 各自最终时点 | 各 7,522 | `1.925665549117e-2` | `2.089016156633e-3` | `1.20917821865e-2` | `2.5e-2` / `3e-3` / `1.5e-2` |
| Paulo Snapshot | 41 | `1.354779913e-2` | `7.4598057985e-3` | `9.8921419858e-2` | `2e-2` / `1e-2` / `1.1e-1` |
| Paulo Daily 最终时点 | 41 | `6.98888e-5` | `1.6077e-5` | `2.728e-5` | 同上 |
| Matlab IEEE 519 初始化 Snapshot | 24 | `1.5376e-7` | `1.2742e-7` | `1.03128e-6` | `1e-6` / `2e-7` / `2e-6` |

每个状态同时锁定三相源端复功率。DSS C-API 0.14.5 在 Linux 上对旧式
`MemoryMapping=Yes` 与 `CSVFile`/`PQCSVFile` 组合触发 SIGFPE，因此两个 MM 原生探针使用完全相同
的官方网络和数据资产，只移除不改变电气样本的存储提示；PSA 另行要求 CSV-P/CSV-PQ 与 non-MM
原生状态通过相同门禁，并要求非法 MemoryMapping 值失败关闭。

<a id="next-five-batch-2--目录结论"></a>

### 目录结论

`conversion_report.csv` 只把上述五行从 `unsupported` 改为 `converted`。计数由
`166/103/579` 更新为 `171/98/579`，独立入口分母保持 269。完整逐案例摘要记录在
`numerical_comparison.csv`；源参考生成器与逐点锁定 CSV 位于 PSA 测试资产中。

<a id="next-five-batch-3"></a>

## 第三批五个 ckt24 MemoryMapping 入口发布证据

原记录：`next_five_batch_3_publication_evidence.md`。

<a id="next-five-batch-3--固定输入与实现边界"></a>

### 固定输入与实现边界

- 上游固定为 `dss-extensions/electricdss-tst` 提交
  `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Version8/Distrib`。
- 发布 `tensoreval` SHA-256 为
  `68d08ff957223d27027ba5fefdcf413d22fdea950d405bf96afb9a6cf9204544`；构建命令为
  `cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval`。
- 通用实现只增加 LoadShape 直接/嵌入式 `SngFile`、`DblFile` 的小端 IEEE-754 float32/float64
  解码、依赖收集和 bundle 路径改写。空文件、错误字节宽度、非有限值、缺失文件和超过
  10,000,000 点均使用稳定诊断失败关闭，未扩展其他 Shape 类。
- OpenDSS 参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 生成；CSV SHA-256 为
  `67e5d8f8bfc9e5ec4bce0e4a2356f8418c35fbdee5a0e9b6d87d22b14300700e`，连续两次生成
  byte-identical。所有 PSA consumer 显式设置 `line_model=exact`。

<a id="next-five-batch-3--入口身份与-portable-bundle"></a>

### 入口身份与 portable bundle

| 官方入口 | 源 SHA-256 | manifest 文件数 | manifest SHA-256 | 搬移输出 |
|---|---|---:|---|---:|
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24-mm-txt-p.dss` | `bcd0e76fbc8aba0509b8dc93388ade7eab3ece45dc8cb5bd49c7483ff15b09dc` | 25 | `e6e363b1eca76f216982981d1aa77a38248678bacee66573e245fd5e91405a7e` | 752,200×11 |
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24-mm-txt-pq.dss` | `b231f63161a2511c34ef93a8559cbb1bf8ea5f195a1738a7f10d59c2b270db89` | 25 | `2d32d2cbe383fde4caac871002b5f26eab37146130d7406f1b7da4663457d324` | 752,200×11 |
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24-mm-dbl-p.dss` | `e469503699a443459cf92501695288c0e704c984dc53e386c662ea11a09b6f34` | 25 | `48df054e9029068b4148bbb2906a5f544f9a8e4ec13294e033d3850a3f05e197` | 752,200×11 |
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24-mm-sng-p.dss` | `ff9b994520af9e1be6a93592a4abe2481754af54c1521542b5cd7a62656ff5b8` | 25 | `c30883860c6c5ee4a14fdad6a7c01ff8a937b867ea71e98168c2a282760f40b9` | 752,200×11 |
| `Examples/MemoryMappingLoadShapes/ckt24/master_ckt24.dss` | `f27c46d4cc3e8bfb2a0d2aa1ab55dff1a36d63f3921f245f6187f3c4da6a6621` | 23 | `47bec74101f12104399ac97548a1487186ec90556ccf4d76c8f5332cb01900f6` | 752,200×11 |

五个 schema-v2 manifest 均通过 artifact、entry、投影、唯一相对路径、目录闭包和逐文件
SHA-256 校验；实际文件集合严格等于 `.files[]` 加 `manifest.json`。五个 bundle 分别复制到
独立 `/tmp` 父目录并改名后直接执行成功。DBL 及两个 SNG bundle 中的二进制资产与官方源
逐字节相同；提交 `a478c52` 的 123 个 manifest 声明 Git blob 复算 SHA-256 后零不匹配。

<a id="next-five-batch-3--数值门禁"></a>

### 数值门禁

五个入口均执行官方 `mode=yearly number=100`，最终时刻为 360,000 秒。每例比较全部 7,522 个
原生母线相复电压和 `Vsource.source` 三相 P/Q：

| 案例组 | 最大复电压相对误差 | RMS 复电压相对误差 | 源相 P/Q 最大误差 | 门限 |
|---|---:|---:|---:|---|
| TXT-P / TXT-PQ / DBL-P | `1.9256655491171382e-2` | `2.0890161566336843e-3` | `1.2091782186519844e-2` | `2.5e-2` / `3e-3` / `1.5e-2` |
| SNG-P / legacy SNG | `1.9256655486532877e-2` | `2.0890161535589056e-3` | `1.2091782231033592e-2` | 同上 |

聚焦测试 `cargo test -p psa --features mumps-static --test dss_import next_five_batch_3 -- --nocapture`
为 5/5 通过，参考清单完整性测试为 1/1 通过。目录、文档和父仓库 gitlink 提交后统一运行
`cargo test -p psa --features mumps-static --test dss_import`，结果为 542/542 通过、0 失败、
0 忽略，耗时 504.92 秒。

<a id="next-five-batch-3--目录结论"></a>

### 目录结论

`conversion_report.csv` 只把上述五行从 `unsupported` 改为 `converted`。计数由
`171/98/579` 更新为 `176/93/579`，独立入口分母保持 269。该批只证明 100 个一小时时点的
最终电气状态，不声明 8,760 小时性能、跨机器 SLA 或其他未执行研究。

<a id="final-small-candidates"></a>

## 最终小候选组发布与终局扫描证据

原记录：`final_small_candidates_publication_evidence.md`。

<a id="final-small-candidates--固定输入和通用小修"></a>

### 固定输入和通用小修

- 上游固定为 `dss-extensions/electricdss-tst` 提交
  `3b208397160213cae4a9e2d0a7d1aa3528ce26e1` 的 `Version8/Distrib`，未修改官方输入。
- 发布 `tensoreval` SHA-256 为
  `b170bbe060821fda49a63a714ff41c6b968180d5e16a46912b80b8766ef7504e`；构建命令为
  `cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval`。
- 通用修复只在 DSS `Clear` 时结束 LoadShape Normalize 审计对象生命周期，并支持已由原生属性
  清单锁定的 ExpControl `DERList` 成员别名和 `QBias`、`VRegMin`、`VRegMax`、`QMaxLead`、
  `QMaxLag`、`PreferQ` 默认值。官方 `Examples/ExpControl/Master.dss` 随后仍要求单相
  `VRegTau=300` 动态轨迹；现有 reference-backed 运行时只支持三相动态，因此未发布该案例，
  也未把数值语义扩展伪装成小修。

<a id="final-small-candidates--secondarytestcircuit_modified-发布"></a>

### SecondaryTestCircuit_modified 发布

| 官方入口 | 源 SHA-256 | manifest 声明文件数 | manifest SHA-256 | 搬移输出 |
|---|---|---:|---|---:|
| `IEEETestCases/SecondaryTestCircuit_modified/Master.DSS` | `3745d7e7c67cc2f02094f2a72b8acfdc3938318a70cfb85e8a6f3267d2527033` | 82 | `ef8c3f03d8e29c1ff5524362f8c40e1721037aaf2ca0c187700823babddd00b3` | 118×11 |

schema-v2 bundle 的实际目录严格为 82 个 `.files[]` 加 `manifest.json`。bundle 在原目录执行成功，
复制到独立 `/tmp` 父目录并改名后也执行成功；两次各产生 118 行，排序后逐字节一致。catalog
校验覆盖 177 个 projected bundles，报告 zero completeness diagnostics。

原生参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 连续生成两次，CSV 均为
`27bebc9ac245a85720ff981d5544fdd281639ca5395645c0a04080b748786f4c`。显式
`line_model=exact` 的 Rust consumer 比较全部 118 个 native bus-phase 复电压和三相源端 P/Q：

| 指标 | 实测 | 门限 |
|---|---:|---:|
| 最大复电压相对误差 | `2.9768622780833826e-2` | `3.1e-2` |
| RMS 复电压相对误差 | `8.558778979334618e-3` | `9e-3` |
| 源相复功率最大相对误差 | `7.97605042875059e-2` | `8.1e-2` |

该证据只覆盖一个 Snapshot 终态，不声明 QSTS、8,760 小时性能或跨机器 SLA。

<a id="final-small-candidates--终局扫描结论"></a>

### 终局扫描结论

发布后 catalog 为 177 `converted`、92 `unsupported`、579 `not_standalone_entry`，独立入口
分母仍为 269。`candidate_scan_2026-11-08-final.json` 用上述 release 工具重新扫描全部 92 个
`unsupported`：85 个转换失败，7 个只能完成 linked conversion，严格 check 为 0 个成功。

- 唯一 scope 已确认且只剩一个新诊断的完整入口是
  `EPRITestCircuits/epri_dpv/M1/Master_NoPV.dss`；4,279 条语句和两个 epoch 均已导入，但 epoch 0
  被现有 QSTS 求解器以“network topology is unsupported”拒绝。radial 和 Newton 都已独立探测失败，
  这不是解析器小修。
- 其余 6 个 conversion-success 文件均为 `circuit_bootstrap=false` 的会话片段，依赖先前已存在的
  circuit，不能作为独立发布入口。
- 其他低 gap-count 项涉及 Direct/Time/Multi-Actor 生命周期、1–3 之外的相导体标签、缺失上游
  资产、执行后拓扑重构、动态设备/控制对象或混合 Fault/Harmonic 生命周期；都需要新的运行时、
  数据模型或数值 oracle。

因此在“不修改官方输入、必须独立 strict check、必须有原生 exact 数值门禁”的口径下，已经没有
能通过小修改发布的剩余案例。

<a id="final-small-candidates--最终验证"></a>

### 最终验证

- `cargo test -p psa --features mumps-static --test reference_manifest -- --nocapture`：40/40 通过。
- `PYTHONDONTWRITEBYTECODE=1 python3 sparrowzz/dss/docs/catalog/validate_catalog.py`：177 个
  projected bundles，zero completeness diagnostics。
- `cargo test -p psa --features mumps-static --test dss_import`：546/546 通过，0 失败、0 忽略，
  耗时 496.77 秒。
