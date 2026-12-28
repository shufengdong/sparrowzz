# GFM 发布与统一审计证据

[文档索引](../README.md) · [当前清单](../README.md)

本页保存当时的发布、参考与复核记录。文中的“当前”“下一轮”、数量、构建命令与二进制身份均按各段原记录解释，
不代表最新状态；现行清单见[目录入口](../README.md)，通用验收规则见[案例验收](../../../docs/example_acceptance.md)。
JSON 中的相对资源仍以 `rssbundle/` 为基准；机器证据已分类归档，旧文件名的现行位置见[机器证据索引](../evidence-files.md)。
CSV、参考归档及 JSON 内的历史路径保留原身份，可点击资源链接已更新。
原始来源、结果、失败记录、容差及哈希继续保留，不把执行成功或有界近似改写为原生数值通过。

## 本页记录

- [GFM 多 epoch bundle 发布证据](#gfm-multi-epoch)
- [IEEE123 GFM QSTS bundle 发布证据](#gfm-ieee123-qsts)
- [IEEE123 GFM SwapRef/AmpLimit 发布证据](#gfm-ieee123-swapref-amplimit)
- [IEEE8500 GFM Snapshot 与 Yearly bundle 发布证据](#gfm-ieee8500)
- [GFM 十五例最终统一审计摘要](#gfm-fifteen-final-audit-completion)

<a id="gfm-multi-epoch"></a>

## GFM 多 epoch bundle 发布证据

原记录：`gfm_multi_epoch_publication_evidence.md`。

本批从 OpenDSS 官方发行树提升并发布两个完整入口：

- `Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMSnap.DSS`
- `Examples/Microgrid/GridFormingInverter/GFM_AmpsLimit_123/Run_IEEE123Bus_GFMSnap.DSS`

两者都保留 4 个原生 `Snapshot` epoch：GFL 初态、打开指定开关并切换为 GFM、保持
GFM 再求解，以及恢复 GFL/闭合开关或重复 GFM 求解。执行计划仅接受这个有界生命周期，
不会把任意 post-solve mutation 当作可发布序列。

<a id="gfm-multi-epoch--严格转换和-bundle-自执行"></a>

### 严格转换和 bundle 自执行

发布构建遵循无默认 feature 口径：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

本次 `tensoreval` SHA-256 为
`c49f525e34a0b077f269d81e5039b1b5e666741beb2d22a297cf2c1285697950`。两个 bundle 均使用
`ds_dss_execution_plan`、profile `dss_execution` 和 `ds_execution_plan`，唯一 `para` 输入冻结
Newton/exact 合同。
完整 GFM 入口严格验证 397 条展开语句和 4 个 epoch；AmpLimit 目录入口严格验证 392 条
展开语句和 4 个 epoch。两个 bundle 的原目录 `main.rss` 均独立执行成功，各产生 1,136
条 `voltage.csv` 数据记录。

为验证搬移性，bundle 分别复制并改名为 `renamed-full-gfm.rssbundle` 和
`renamed-amplimit-gfm.rssbundle` 后再次执行。搬移前后输出逐字节一致：

| 入口 | `voltage.csv` SHA-256 |
|---|---|
| GFM_IEEE123 | `c8ceb44ee04a55e9e76f56a113fe311619e2250f15b0d9c9ef5d860235ab2ee0` |
| GFM_AmpsLimit_123 | `260734cbe434f7a2d8ef84223e1679a1abc217e2cb6864b71a7d4c816fb8cbd0` |

运行时以 `.rssbundle` 后缀识别 acquisition root，因此搬移测试保留该后缀，只改变目录名和
上级路径。两个发布树均未发现 `/tmp`、本地工程目录或上游 checkout 的绝对路径泄漏。

<a id="gfm-multi-epoch--opendss-数值门禁"></a>

### OpenDSS 数值门禁

参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 从未修改的官方入口生成。PSA 门禁显式使用
`line_model="exact"`，逐 epoch 比较全部母线相电压和 Storage 复功率；开关打开的 epoch 还
验证 32 个失电导体。发布阈值为归一化电压 `1e-5`、Storage 复功率 `3 VA`。实测最大误差如下：

| 入口 | 最大归一化电压误差 | 最大 Storage 复功率误差 |
|---|---:|---:|
| GFM_IEEE123 | `4.112314026489773e-6` | `1.8875642641939643 VA` |
| GFM_AmpsLimit_123 | `4.112314026489773e-6` | `1.8875642641939643 VA` |

完整入口末 epoch 的官方源请求 `CHARGING`/GFL，但满电 Storage 在 OpenDSS 运行时归一化为
`IDLING`；比较器按 OpenDSS 的负载符号与 PSA 的注入符号进行显式换算。AmpLimit 目录入口的
重复 GFM epoch 在 OpenDSS 中也不是逐位相同，实测参考差异为 `7.23e-5 V` 和
`1.8872 VA`，仍在上述数值合同内。

<a id="gfm-multi-epoch--来源和发布文件哈希"></a>

### 来源和发布文件哈希

| 项目 | GFM_IEEE123 | GFM_AmpsLimit_123 |
|---|---|---|
| 官方入口 SHA-256 | `77934030e3010702d88ca381c2c63d5e82c5e8a718ba7dea0d53f9b2103fa1fd` | `505b6be8391ff8c62368524e8a365e915d5f934ad3ed5d7fe3a69c214a80c1ed` |
| source tree | `a95930b9e48c5143596425de20f42c11b2b0d3a50a661eee7449b8a7605685e9` | `d24c0e728c35c83f0d534c68d23f9a13a3e566900369e74024a140cd62885117` |
| `manifest.json` | `2ae87bf9433ef83c77291141625551346e78de7762f763cb33204de51aeaf497` | `c73fc755919a977931f9df68c1d5a46041250933a054c32e233bce9a20ba4e7e` |
| `main.rss` | `c4be3ed98c52b5358d906db694e3cd62adb7a83699b6b39531c9e01b6fd31ccb` | `4170dd83fe8736bce44b0c6c34a02b36988d0eced46be4929fae99388fb0b1d0` |
| `managed.rss` | `00fa875a893eba2ed26109e944041b55b0d4e375c3adb433189c2aaaefc15de9` | `00fa875a893eba2ed26109e944041b55b0d4e375c3adb433189c2aaaefc15de9` |
| `inputs/para.parquet` | `fd573beba2734d15a52873540b351ab1255364c219916bc3ea61683d1fcc1184` | `fd573beba2734d15a52873540b351ab1255364c219916bc3ea61683d1fcc1184` |

锁定参考包含 2,272 条电压数据和 8 条 Storage 状态，SHA-256 分别为
`d74d416127f1efa6311fc544e7bdef26dc42d68f0fc9f30f9db4e118a1c73356` 与
`705deefae94297b6b46852a77304df3bf85e78bb1989f2727b4f751624b332a2`。

<a id="gfm-multi-epoch--范围边界"></a>

### 范围边界

`GFM_AmpsLimit_123` 的这个 Snapshot 入口本身没有声明 `AmpLimit` 或 `AmpLimitGain`；目录名
不构成这两个属性已经受支持的证据，其 Daily 兄弟入口仍保持 unsupported。IEEE8500 GFM
候选也没有发布：原生 OpenDSS 在 `Maxiterations=20` 下 epoch 1 不收敛，而 epoch 0 和 2
收敛；PSA 对失败 epoch 立即终止符合当前合同，跨失败 epoch 继续执行属于另一项能力。

<a id="gfm-ieee123-qsts"></a>

## IEEE123 GFM QSTS bundle 发布证据

原记录：`gfm_ieee123_qsts_publication_evidence.md`。

日期：2026-11-15

<a id="gfm-ieee123-qsts--固定来源与发布范围"></a>

### 固定来源与发布范围

本批只发布两个 OpenDSS 官方入口：

- `Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMDaily.DSS`
- `Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMWholeDaily.DSS`

来源锁定为 `electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，入口 SHA-256
分别为 `17b993e4cc9193d84b05f89102e431798994a3357f096d7eeca4f4fc5965335b` 和
`ab1f52cb6b83dd4e23ab81847f139cb13d474b685471179d2665fa44e9f64728`。发布 bundle
保留未修改 DSS 来源和依赖，使用 schema v2、`execution_plan`、Newton-Raphson，以及有序输出
`bus_phase,island_status`。

<a id="gfm-ieee123-qsts--构建执行与-typed-outcome"></a>

### 构建、执行与 typed outcome

发布 CLI 按仓库约定关闭默认 features：

```text
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

release `tensoreval` SHA-256 为
`c49f525e34a0b077f269d81e5039b1b5e666741beb2d22a297cf2c1285697950`。
两个 bundle 均使用 `ds_dss_execution_plan`、profile `dss_execution` 和
`ds_execution_plan`；唯一 `para` 输入显式冻结 `solver=newton` 与 `line_model=exact`。

| 入口 | 求解尝试 | `island_status` 行 | `ENERGIZED_CONVERGED` | `DEENERGIZED_NO_REFERENCE` | `GFM_CAPACITY_INSUFFICIENT` |
|---|---:|---:|---:|---:|---:|
| GFMDaily | 25 | 31 | 31 | 0 | 0 |
| GFMWholeDaily | 25 | 49 | 49 | 0 | 0 |

三个 outcome 分别计数；本次没有 capacity 或无参考终态，因此没有把 classified terminal row
重新标记成普通收敛。两案均保留 `psa_gfm_approx_v1`、`numerical_parity=false` 和固定上游
revision/入口哈希 provenance。

<a id="gfm-ieee123-qsts--native-门禁与模型边界"></a>

### Native 门禁与模型边界

原生参考由 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5 生成。所有 PSA/native 数值断言显式
使用 `line_model="exact"`。严格电压窗口为两案初始 Snapshot、GFMDaily 小时 1-10、17、21-24；
GFM-active 电气量只作探索证据。

GFMDaily 小时 18-20 是显式 post-GFM 过渡排除：OpenDSS 的 GFM SOC 轨迹使它比 PSA 早一个
区间充满，状态化网络轨迹到小时 21 才重新进入 `1e-5` 电压门限。保留窗口的最大归一化复电压
误差为 `5.5234035082016954e-6`。小时 17 的 OpenDSS Storage 端口 P/Q 包含 `%R=50`
内部阻抗项，而 PSA 稳态合同不重复该项；该单点误差为 `29.937693242669997 VA`，使用窄化
`35 VA` 门限，其余对标点仍使用 `3 VA`。GFMWholeDaily 初始 Snapshot 最大电压误差为
`9.424552263460009e-7`，Storage 复功率误差为 `0.016574570877822384 VA`。

<a id="gfm-ieee123-qsts--artifact-哈希确定性与搬移"></a>

### Artifact 哈希、确定性与搬移

| 项目 | GFMDaily | GFMWholeDaily |
|---|---|---|
| source tree | `b0a9d69d8975b4efe02177d200a7fe4aa50a3208cb039645acfd2ffae98c8f76` | `88a38148d32ea72883a7463306674a8388d2961cd0da29ad2918fd10e2ac238f` |
| `manifest.json` | `4e7600f89ccd230169f7e643507e8c8a86587331c17cf83a0dd01969c70c6bb7` | `774087dc8dd4ab7042935c4b71a082403bba63716a4fe7f96121583fa687f2fe` |
| `main.rss` | `cc661d48873fad055eb38ae7594e6cd7a16b88f3047e66d2fbde71095bee77f8` | `e20f5b96b3407dc1e1ab39fec632d17c25be47e9b43d7548f6f8e9fe4bb4dd62` |
| `managed.rss` | `00fa875a893eba2ed26109e944041b55b0d4e375c3adb433189c2aaaefc15de9` | `00fa875a893eba2ed26109e944041b55b0d4e375c3adb433189c2aaaefc15de9` |
| `inputs/para.parquet` | `fd573beba2734d15a52873540b351ab1255364c219916bc3ea61683d1fcc1184` | `fd573beba2734d15a52873540b351ab1255364c219916bc3ea61683d1fcc1184` |
| `bus_phase.parquet` | `8593268dd93370f2b910855ecbb9ae061f141aa1ce2dbb2ef0cb1b6839572750` | `9051b4767ee9140985ad5f179407eafe2a7d7c6ef0704fd321b7b7487b8f26a5` |
| `island_status.parquet` | `cabe6d6bf1f1bdbaad765270b2e1ac1c91f4379cd3ccc9eac7befcf7f7bc1bdf` | `21cf9e38d05b0ff24eefd5bc598e7f4b65ca2b552bc80d3bc8ce042affd47503` |

候选只按字节复制到最终位置，没有重新生成。第二个独立 candidate root 的 bundle 树逐文件一致；
最终位置执行后，再复制到独立父目录并改名执行，四个 Parquet 输出仍与上表逐字节一致。两份
artifact 全量文本扫描均未发现 acquisition、临时目录或 worktree 绝对路径。

<a id="gfm-ieee123-qsts--catalog-与范围边界"></a>

### Catalog 与范围边界

`conversion_report.csv` 只把上述两行从 `unsupported` 改为 `converted`，清空旧诊断并记录
bounded V2/native/搬移证据。全表仍为 848 行，当前计数为 196 `converted`、74 `unsupported`、
578 `not_standalone_entry`；其余 846 行的规范化 SHA-256 为
`f131615c9914dea4ca3c49ea2b7fe20a368c8cb9f336cb64e9d90b073d5b5900`。

本次明确不声明或实施：SwapRef、AmpLimit Daily、IEEE8500 GFM、Dynamic GFM、PVSystem GFM、
radial GFM、任意 Daily GFM，以及最终十五入口审计闭环。这两个有界官方 QSTS 入口的发布不会
扩大到上述能力。

<a id="gfm-ieee123-swapref-amplimit"></a>

## IEEE123 GFM SwapRef/AmpLimit 发布证据

原记录：`gfm_ieee123_swapref_amplimit_publication_evidence.md`。

本批只提升固定上游版本中的三个未修改入口，执行模型仍标识为
`psa_gfm_approx_v1`，`source_model=opendss_builtin_gfm`，且
`numerical_parity=false`。主动 GFM 时段只做结构、所有权、连续性和限流门禁；OpenDSS 数值比较仅
覆盖冻结的非 GFM 窗口。

<a id="gfm-ieee123-swapref-amplimit--固定来源与工具链"></a>

### 固定来源与工具链

- 上游提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`。
- 入口 SHA-256：
  - `GFM_IEEE123/Run_IEEE123Bus_GFMDailySwapRef.DSS`：`56efe1adc9adb9f0dd7345ea090568e8d12d15a6febf9f5f3de1acc318e785cd`；
  - `GFM_AmpsLimit_123/Run_IEEE123Bus_GFMDailySwapRef.DSS`：`c87125a1172d53ca5c60994f8f65941738955f3120748d44a49a00785193fa18`；
  - `GFM_AmpsLimit_123/Run_IEEE123Bus_GFMDaily.DSS`：`609882f2e46acbc2331be32825a9fc3321317b56530454797bd4846285769c2d`。
- 独立原生证据使用 OpenDSSDirect.py `0.9.4` / DSS C-API `0.14.5`；
  `metadata.json`、`native_bus_phase.csv`、`native_device.csv` 的 SHA-256 分别为
  `465b1c6b9ab9abe6d1aca3f41392a23f9018d237b330119af6db93bbd003b358`、
  `40b5c1b36fb80230684b1b12d58be6265a7dc053a0cc9ac75ecef1b9e417e5bf`、
  `b332e6b45810418040568d02fcfb6813701759631d563e93b0d46b552eb05b79`。
- 发布构建命令为
  `cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval`；
  可执行文件 SHA-256 为
  `c49f525e34a0b077f269d81e5039b1b5e666741beb2d22a297cf2c1285697950`。三个 bundle 统一使用
  `ds_dss_execution_plan` → `dss_execution` → `ds_execution_plan`，并由唯一 `para` 输入冻结
  Newton/exact 合同；内嵌
  `version-rs` 身份为提交 `4d677d55a`，提交时间 `2026-11-16 03:38:02 +00:00`。

<a id="gfm-ieee123-swapref-amplimit--执行所有权与限流"></a>

### 执行、所有权与限流

三个入口均完成 25 次求解。两个 SwapRef bundle 各输出 49 条 `island_status`，已完成 barrier
的所有权序列均为 `None → Storage.mystorage → PVSystem.myPV → Storage.mystorage`；AmpLimit
Daily 输出 31 条，所有权序列为 `None → None → Storage.mystorage → None`。两个 SwapRef
各有 49 条 `ENERGIZED_CONVERGED`；AmpLimit Daily 有 29 条 `ENERGIZED_CONVERGED` 和 2 条
`GFM_CAPACITY_INSUFFICIENT`。三者均无 `DEENERGIZED_NO_REFERENCE`，且没有把 capacity 结果
重标为普通收敛。

AmpLimit Daily 的 `Storage.mystorage` 在 typed `island_status` 中有 2 条
`i_limited=true` 的 capacity 终止记录；它们在所有公共支路达到限流时保留最后一个已接受的
切换前解，而不是发布为普通收敛。有限且处于 active Storage GFM 状态的最大观测电流为
`320.0171993056328 A`。声明的平衡 Delta `AmpLimit=500 A` 先规范化为
`500/sqrt(3) A` Delta 支路能力；OpenDSS Storage GFM 适配器把端口改为 FourLeg 对地支路，
再映射为等效的 `500 A` 公共支路/导体限值。这是一次保持拓扑语义的约定转换。
`AmpLimitGain=0.76` 保持来源信息，不进入 `psa_gfm_approx_v1` 方程。

<a id="gfm-ieee123-swapref-amplimit--有界精确线路数值窗口"></a>

### 有界精确线路数值窗口

所有 PSA/OpenDSS 数值断言显式设置 `line_model="exact"`。两个 SwapRef 入口只比较 step 0；
AmpLimit Daily 只比较并网 step 0..10。归一化复电压门限为 `1e-5`，设备复功率门限通常为
`3 VA`；两个 SwapRef 的 step 0 `PVSystem.myPV` 因已锁定的 OpenDSS 端口残差局部放宽到
`4 VA`。

| 案例 | 比较步 | 最大归一化复电压误差 | 最大设备复功率误差 |
|---|---:|---:|---:|
| IEEE123 SwapRef | 0 | `5.803924977559147e-7` | `3.7459818143985375 VA` |
| AmpLimit 目录 SwapRef | 0 | `5.803924977559147e-7` | `3.7459818143985375 VA` |
| AmpLimit Daily | 0..10 | `5.523403508204881e-6` | `1.6974251806441745 VA` |

<a id="gfm-ieee123-swapref-amplimit--bundle-与结果身份"></a>

### Bundle 与结果身份

| 案例 | source tree | manifest | main.rss | bus_phase Parquet | island_status Parquet |
|---|---|---|---|---|---|
| IEEE123 SwapRef | `c912295fc9b42f357060ed723b1f51191a089981ad77469f84718738bc233e6e` | `d63d86ebfab97aee209a603d113f39b4e8e483e20a22d105cfca5b8f502c0b1f` | `0f8af0ea2f1673385ce549a39e08e0a83d48e5a33c4fd9ab1ef879f919c6baf9` | `50b4fe950a86491d05d8a1f91644f3d14dd39ccde4ae88520165283161b99242` | `93aac04c8afd379867404fa3809f79e35a99d0ac1d2e4c6f3b72bb49596ea06a` |
| AmpLimit SwapRef | `f4dd7e6b02e8989223335f5a22536e5fd281cc635bb6490e3cc9e0936eb8389b` | `88fa5dd8733807a28357c68fd4a12ceaa085770b154a5700dfffb34ee17e26be` | `8c6515a2d0752baf43a8d7039cac9ed7a621d3a85842151df3eeb149c23de8ea` | `dd23e0a28ba578844a5b67ecd947f178be7100b61df3ea5445181ca948d6df2d` | `93aac04c8afd379867404fa3809f79e35a99d0ac1d2e4c6f3b72bb49596ea06a` |
| AmpLimit Daily | `fa70afafae966b43e31291eb3dab78881350f94859da1265d9809d7acd796965` | `602c8426e0a5425ab45f001972774e1e5196c625155df0d0ddb283bcf366756f` | `087499b3374c799cbed5a2b90968960a84920a0743c77169168e4b797b8308d2` | `4a692a43fe3e94d990974b42d62f193da7e160ab97a72b9db3ecf61e67aa2837` | `726e655569f2a08875eaeffb1da8bba4f514b16ac13da82ba55acd490de64b00` |

三个 bundle 共用 `managed.rss` SHA-256
`00fa875a893eba2ed26109e944041b55b0d4e375c3adb433189c2aaaefc15de9`；共用
`inputs/para.parquet` SHA-256 为 `fd573beba2734d15a52873540b351ab1255364c219916bc3ea61683d1fcc1184`。候选目录原样安装后，
又在改名父目录中、上游采集根不可见时重新执行；两组 `bus_phase` / `island_status` Parquet
逐字节一致，bundle 内绝对构建路径匹配数为 0。发布检查器还直接读取两组 Parquet，核对
完整 schema/dtype、每次 284 个唯一且顺序稳定的 bus/phase 坐标、有限乘数、终止岛全 NaN
电压、epoch/step/time 顺序，以及逐 attempt 的 island ordinal、outcome/reason、限流标志、
reference kind/device、owner 和模型身份。AmpLimit Daily 的 capacity 精确发生在全局 attempt
12、13（epoch 2 的局部 step 1、2）；此时所有 GFM 支路已转为 PQ，故公共
`reference_kind=NONE`，但仍保留 `Storage.mystorage` 与 `psa_gfm_approx_v1` 作为 capacity
证据。检查器还拒绝符号链接或哈希不符的 `--tensoreval`，并确认搬移前后语义一致。

<a id="gfm-ieee123-swapref-amplimit--catalog-与范围边界"></a>

### Catalog 与范围边界

`conversion_report.csv` 仅提升上述三行，保持 848 行；当前计数为 196 `converted`、74
`unsupported`、578 `not_standalone_entry`。除三条目标行外的 845 行规范化 SHA-256 为
`00b5884edec592aa6cccb3283f61232151cee45d5ae970e92777ccf905206641`。两个既有未加引号的
reason 逗号按末列自由文本规范化后参与该摘要，源 CSV 字节未改写。

本批不声明 OpenDSS 主动 GFM 数值等价、任意 GFM 参考调度或同时多参考、`AmpLimitGain`/`Kp`/
`PITol`/`kVDC` 的电气语义、IEEE8500 GFM、Dynamic 或 Snapshot-to-Dynamic GFM、径向 GFM，
也不代表最终十五入口审计已关闭。

<a id="gfm-ieee8500"></a>

## IEEE8500 GFM Snapshot 与 Yearly bundle 发布证据

原记录：`gfm_ieee8500_publication_evidence.md`。

日期：2026-11-18

<a id="gfm-ieee8500--固定来源与发布范围"></a>

### 固定来源与发布范围

本批发布三个官方入口：

- `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/Run_8500Node_GFMSnap.dss`
- `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/Run_8500Node_GFMDaily.dss`
- `Examples/Microgrid/GridFormingInverter/GFM_IEEE8500/Run_8500Node_GFMDailySmallerPV.dss`

来源锁定为 `electricdss-tst@3b208397160213cae4a9e2d0a7d1aa3528ce26e1`。入口
入口 SHA-256 与完整依赖树 SHA-256 分别为：

| 入口 | entry SHA-256 | tree SHA-256 |
|---|---|---|
| Snapshot | `e8f9c801f15b329b6b57fed075d78dc3f839cd61fbcff7f513db8ab60de57d65` | `14e5e7f636be07569675b53ee024facbec6bdac53447f0617e44ab1608ffe210` |
| Daily | `1332b26e774629f4609ffebc6547fc71e1384e2598ca55b7633a8c60632d2e84` | `f53f352f73e849c7993a66f0e682a72c11ed6481bca22e50f1c293422f9d168f` |
| DailySmallerPV | `59b6358790dca58fab3d0e0abb0a90ebb5e29b8891a80c4e5a07633e54975ec0` | `154eef4d289b80e02c5cb3dbad2807051e0e1bb9ecb8a4b653d4fe7663a303f6` |

三个 bundle 均保留未修改 DSS 来源和各自依赖，使用 schema v2、`execution_plan`、
Newton-Raphson，并显式冻结
`line_model=exact` 与有序结果 `bus_phase,island_status,solve_attempt`。

manifest 的 GFM provenance 固定 `model_identity=psa_gfm_approx_v1`、
`numerical_parity=false`、上述 revision 和入口哈希。本发布不把 PSA GFM 稳态近似声明为
OpenDSS GFM 数值等价。

<a id="gfm-ieee8500--构建与执行"></a>

### 构建与执行

发布 CLI 按仓库约定关闭默认 features：

```text
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_dsa_mumps --bin tensoreval
```

Task 6 Snapshot release `tensoreval` SHA-256 为
`a4478ba45f498a5ace00ddc20a59522797a047d8a876f5069720b3ca1c87a561`；Task 8 Yearly
release SHA-256 为
`774063ba5c4f87cb7f925acf4feaa8916958813621beee39d212426d7009fc01`。源级
`--check` 验证 6,438 条 DSS 语句、3 个 solve epoch 和显式 circuit bootstrap。正式 bundle
在原位置执行成功，公开表形状如下：

| 结果 | 行数 | 列数 |
|---|---:|---:|
| `bus_phase` | 25,620 | 11 |
| `island_status` | 5 | 15 |
| `solve_attempt` | 3 | 13 |

`/usr/bin/time -l` 记录 43.34 秒 real、43.36 秒 user、1.59 秒 sys，最大常驻内存
741,720,064 字节，峰值内存 footprint 638,979,136 字节；低于 10 分钟和 8 GiB 门限。

Yearly 资源门禁在 `macOS 26.6.2 (25G83)`、`arm64`、
`rustc 1.99.1 (58cf8f9c3 2026-10-13)`、`cargo 1.99.1`、MUMPS 5.9.1 上用上述
Task 8 release 二进制独立执行：

| 入口 | bus_phase | island_status | solve_attempt | real/user/sys | 最大 RSS | peak footprint | 门限 |
|---|---:|---:|---:|---|---:|---:|---|
| Daily | 213,500 | 33 | 25 | 203.99/202.74/2.63 s | 1,587,314,688 B | 1,806,029,888 B | <30 min、<8 GiB |
| DailySmallerPV | 828,380 | 129 | 97 | 413.59/408.75/5.15 s | 3,086,827,520 B | 5,119,798,720 B | <45 min、<8 GiB |

两个入口的公开尝试均为 `SOLVED`，`electrical_rows=FULL`、
`state_commit=NUMERIC_AND_DECLARATIVE`，没有 generic failure。Daily 的 33 条 status 与
DailySmallerPV 的 129 条 status 全部为 `ENERGIZED_CONVERGED`；两者 owner 序列均为
`null → null → Storage.mystorage → null`，GFM owner 只出现在开关断开的 epoch 2。

<a id="gfm-ieee8500--failure-aware-三表审计"></a>

### Failure-aware 三表审计

三次 source attempt 的发布结果为
`SOLVED → CLASSIFIED_TERMINAL → SOLVED`，均满足 `electrical_rows=FULL`、
`state_commit=NUMERIC_AND_DECLARATIVE`、空 attempt reason/code 和连续恢复来源约束。
审计使用 ledger 的稳定键桥接：

- `bus_phase`：`epoch,solve_event_sequence,time`；
- `island_status`：`epoch,step,time`；
- 所有 attempt 均保留同一完整 canonical bus/phase identity。

typed island outcome 合计为 4 条 `ENERGIZED_CONVERGED`、1 条
`DEENERGIZED_NO_REFERENCE`、0 条 `GFM_CAPACITY_INSUFFICIENT`。epoch 1 的第二个岛被明确分类为
无参考终态，epoch 2 由 `Storage.mystorage` 作为 GFM reference 恢复；owner 序列为
`null → null → Storage.mystorage`。中间 terminal attempt 没有被丢弃、替换为 last-known-good，
也没有伪装为普通收敛。

<a id="gfm-ieee8500--artifact-哈希确定性与搬移"></a>

### Artifact 哈希、确定性与搬移

| 项目 | SHA-256 |
|---|---|
| `manifest.json` | `244f0de5108697efb4c6c4440dfd6d7773a0e6c06d82c59124045ac8c5892be7` |
| `main.rss` | `76f1765d655d7a62f40ecd3fdd78241551f80e67d17ddd679f37d52b2aa90fd4` |
| `managed.rss` | `1a4796abdc748f3092f70ddce30383c138668089e77b83867f38e960670b5ba5` |
| `inputs/para.parquet` | `df0775b0188904c5cf0a151500b9e24e9dde2b8badac9871c6bae86e5a547a50` |
| `bus_phase.parquet` | `1fa54bb56e0593e83b37de05d88042e8b618a8c64105cff1ab1f2392a9c79aff` |
| `island_status.parquet` | `2c8a2b011f7795401109eccea4e4bcf5e74756d4a608f5402f41e3ed5ed52b40` |
| `solve_attempt.parquet` | `aab30a8aea2ceb7abf64e12a49cb8780e7828838cf0088866a1d16d2afd0286d` |

Yearly bundle 与原位置执行结果哈希如下：

| 入口/项目 | SHA-256 |
|---|---|
| Daily `manifest.json` | `e454ae35d431b254df70adf21360c99179a5f689b88c046f7f8a9576109a4cc0` |
| Daily `main.rss` | `0f2510a789c5ab16f21611cda8758e9d1ffa8388c019f0745a4ba855baeb442c` |
| Daily `bus_phase.parquet` | `1e55df0f3df8e3f4e88ba3b6b41b2cdb95e2e6a34ac083e51d1716c94e0a4415` |
| Daily `island_status.parquet` | `e582cdf8e5abbea71ec0839091e7700af308b97429a958e04a4913b3ca9d94a3` |
| Daily `solve_attempt.parquet` | `8667c28feb6f246531be51ea91d43bb719b8b4a3602c9e5003568e709c05030b` |
| DailySmallerPV `manifest.json` | `3f49b972fe7ebb483d706cfef861df1c732457cc8c509c19d21a102e009dba9b` |
| DailySmallerPV `main.rss` | `b78341d28c6db0083684dc4a62794fbb53a8609d99a06f09bfee17a5e97cf52f` |
| DailySmallerPV `bus_phase.parquet` | `805561b9ab76f2e4971a7ab512e43a4c28bdbc8c7360596ddd0d936cb517d0c1` |
| DailySmallerPV `island_status.parquet` | `5458049147110320bfb9ac0eea3b82236ca684e30cb1b783bafa98cffc216f33` |
| DailySmallerPV `solve_attempt.parquet` | `bb8579700f098bc8be282ccf100d582019ab12b64a51f374dcf06a8f99ae608c` |
| 两者 `managed.rss` | `1a4796abdc748f3092f70ddce30383c138668089e77b83867f38e960670b5ba5` |
| 两者独立生成的 `inputs/para.parquet` | `df0775b0188904c5cf0a151500b9e24e9dde2b8badac9871c6bae86e5a547a50` |

同一锁定来源独立再生成到第二个临时目录后，19 个 bundle 文件经 `diff -rq` 逐文件一致。
完整 bundle 复制到不同父目录并改名后，在采集根之外仍执行成功，并返回相同三张表及形状，
因此 relocation Gate 9B 为绿色。

Daily 与 DailySmallerPV 也分别独立再生成，两个案例各自的 19 个文件均逐字节一致。两个 bundle
复制到不同父目录并分别改名后再次执行，三张 Parquet 与原位置结果逐字节一致；该比较同时覆盖
Parquet schema、列顺序与内容哈希。虽然两者的 `para.parquet` 内容相同，但文件均由各自生成过程
独立创建；manifest、entry、source tree 和 RSS 主程序保持不同，不共享案例输入闭包。

<a id="gfm-ieee8500--回归与-catalog"></a>

### 回归与 catalog

聚焦三表审计测试 4/4、failure-aware IEEE8500 生成器测试 3/3、manifest 三结果约束测试
1/1、完整 `dss2rss::` 回归 105/105 通过。完整回归同时锁定普通单结果 bundle 的公开
`voltage` 命名和既有 IEEE123 两结果路径，避免能力集合改造破坏旧 ABI。
Task 7 的两个原生/两个 PSA Yearly 生命周期测试 4/4 通过；Task 8 的 catalog validator 78/78
通过，并实际遍历全部 199 个已发布 bundle 的路径无关 DataFrame 投影。

`conversion_report.csv` 把两个 Yearly 入口从 `unsupported` 改为 `converted`。当前 848 个入口统计为
199 `converted`、71 `unsupported`、578 `not_standalone_entry`。`case_projections.json` 已由
Task 5 通用登记 Snapshot/Daily/Yearly 等 `SnapshotOrQsts` 模式的权威 `solve_attempt` 能力，
本阶段不添加 IEEE8500 案例特例。

<a id="gfm-ieee8500--非目标范围"></a>

### 非目标范围

本批不声明辐射状 GFM、动态 GFM、PVSystem GFM 或 PSA/OpenDSS GFM 数值等价，也不扩大
`numerical_parity=false` 的模型声明。已记录的性能门限仅适用于上述机器、二进制和三个锁定入口；
后续入口仍须分别通过完整
failure-aware ledger、资源门限、确定性和 relocation 门禁。

<a id="gfm-fifteen-final-audit-completion"></a>

## GFM 十五例最终统一审计摘要

原记录：`gfm_fifteen_final_audit_completion.md`。

状态：Item 11 已完成，固定 GFM 清单达到 15/15，第 1—11 项全部完成。

本摘要同步父仓库机器记录 `psa/benchmarks/gfm_fifteen_final_audit.json` 的可独立核对信息，避免
本仓库 README 使用越出仓库的相对链接。机器记录 schema 为
`psa.gfm-fifteen-final-audit.v2`，文件 SHA-256 为
`e6c012400dee197177c9541964454d50bba52b3780a85920a7862f55e69aadf2`。

<a id="gfm-fifteen-final-audit-completion--固定身份与结果"></a>

### 固定身份与结果

- 被审计 bundle 提交：`9c85a31e7898871091595a53682044bf8bc4bebb`；
- 父仓库审计实现提交：`69b1b3bfc8ed743cba25f4efba2c2a3c9ca8fec9`；
- 上游源码提交：`3b208397160213cae4a9e2d0a7d1aa3528ce26e1`；
- 十五个入口的固定集合 SHA-256：
  `5d92da7d4e9c81718fb3aa66ead26390759fc9da6eb970f14209ac20e0d7e5b0`；
- canonical `tensoreval` SHA-256：
  `9439e4daa95b67dd38b8a3c9c1297aa6c06965cc4f488e685286118280585e23`；
- case spec SHA-256：
  `9053c828e67ba5c8961788a2bf3183225bcc9f3338c93a9f4074487a5154c506`；
- 工具链：`rustc 1.99.1 (58cf8f9c3 2026-10-13)`、
  `cargo 1.99.1 (5f94df478 2026-08-27)`；
- 构建命令：
  `cargo build -p mems --release --no-default-features --features tensoreval-cli,with_dsa_mumps --bin tensoreval`。

十五例从同一清洁固定源树重建两轮。每轮均完成 15 次原位执行和 15 次改名搬移执行，两轮
合计 60 次 bundle 执行；journal 的 270/270 个阶段全部通过。每轮公开状态合计为 1200 个
`ENERGIZED_CONVERGED`、8 个 `DEENERGIZED_NO_REFERENCE` 和 4 个
`GFM_CAPACITY_INSUFFICIENT`。候选树与发布树逐例一致，原位和搬移结果逐文件 SHA-256 一致。

catalog 保持 848 行，其中 202 个入口已发布、68 个独立入口仍为 unsupported、578 个文件不是
独立入口；十五个 GFM 目标全部属于 202 个已发布入口。

<a id="gfm-fifteen-final-audit-completion--保留边界"></a>

### 保留边界

全部十五例仍明确标识 `psa_gfm_approx_v1` 和 `numerical_parity=false`。该模型用于执行固定
OpenDSS 示例的 PSA 有界近似，不等价于 OpenDSS 原生 GFM 数值轨迹，不是 EMT，也不声明完整
OpenDSS Dynamic Mode、内部控制器或 IEEE 1547 认证能力。
