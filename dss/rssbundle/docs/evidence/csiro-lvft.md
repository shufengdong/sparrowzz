# CSIRO 澳大利亚低压馈线 Snapshot 验收

[发布目录](../README.md) · [固定参考验收规则](../../../docs/example_acceptance.md)

## 来源与冻结身份

来源为 CSIRO [RepresentativeLVNetworks](https://github.com/csiro-energy-systems/RepresentativeLVNetworks/tree/b715e88a9bf0c04892970a7adf6129b4d775adfc) 的提交
`b715e88a9bf0c04892970a7adf6129b4d775adfc`，扫描根为 `data/`。A–W 共 23 个
`Master.dss` 是具有完整 Snapshot Solve 的独立网络。各自的 Redirect 依赖保持原始字节，
包括原始换行、大小写、线路停运及频率声明。

- [原始数据和许可证归档](../../evidence/publications/csiro_lvft_sources_2027-01-02.tar.gz)，包含全部 23 个网络。
- [CSIRO 许可证](../../CSIRO/LVFT/LICENSE)。
- [固定 OpenDSS 原生参考](../../evidence/publications/csiro_lvft_native_reference_2027-01-02.json.gz)。
- [完整验收记录](../../evidence/publications/csiro_lvft_publication_2027-01-02.json)，含来源及候选二进制 SHA-256、逐量测误差、失败诊断、发布包 manifest 摘要。
- [单独转换清单](../../CSIRO/LVFT/conversion_report.csv)，路径相对于上游 `data/`，发布包位于各网络对应的子目录。

原生参考使用 OpenDSSDirect.py 0.9.4 / DSS C-API 0.14.5。先在隔离目录原样执行
每个入口，保留原始求解结果；随后在相同电路中用原生 Newton、容差 `1e-10`、
最大迭代和控制迭代均为 200 再求解，保留独立精确参考。23 个入口的原样及精确参考
均收敛。原始文件没有补写 `Set DefaultBaseFrequency`、连接、开关状态或任何求解参数。

## 首轮门禁与结果

候选为 eig-rs 提交 `56d950d396b952a05be96c1ef601775490be225b` 的 release
`tensoreval`，构建功能为 `tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy`，
关闭默认 features。所有详细潮流显式设置 `line_model=exact`，求解容差 `1e-10`、
最大迭代 200。

使用固定归一化误差 $|a-b|/\max(|b|,1) \le 10^{-3}$ 核对原始和精确参考。
母线电压、线路和变压器各端口的复电压、电流、功率、支路损耗、源端口、源总功率、
负荷实际合计 P/Q、变压器绕组实际线圈电压、电流与分接头，以及全网损耗均须通过。
原生端口统一采用流入元件为正；候选支路末端反向换算。相域省略的单一变压器接地
中性点按其余端口电流的负和归算，在相同固定误差门禁内比较；反浮置对地导纳的完整计数
由[两相模型的独立回归](../../../../../psa/docs/two_phase_transformer_contract.md)核验。
电源接地返回端按同一导体的反向电流核对。负荷采用现有 `load_state` 接口的设备合计功率及带电状态，
记录的原生详细负荷端口仍完整保留。

| 项目 | 结果 |
|---|---:|
| 原样及精确原生参考均收敛 | 23 / 23 |
| Normal 与 Newton 严格转换均通过 | 15 / 23 |
| 两种求解器的全部原始及精确参考门禁通过 | 15 / 23 |
| 每种参考的详细数值比较次数（合计两种求解器） | 25,248 |
| 相对原样参考最大归一化误差 | 6.161e-4 |
| 相对精确参考最大归一化误差 | 1.007e-5 |
| Newton bundle 原位及改名搬移电压逐值一致 | 15 / 15 |
| 仅提供 21 张受管输入表与 `managed.rss` 的离线重放电压逐值一致 | 15 / 15 |
| 从冻结源归档与压缩参考独立重放的验收记录一致 | 23 / 23 |
| 实际发布目录运行的电压与验收记录逐值一致 | 15 / 15 |

首轮发布网络为 A、C、E、F、I、K、L、M、N、O、Q、R、S、U、V。发布包的研究为
Snapshot Newton，默认交付 `voltage`。详细验收通过同一个便携包内的 DSS 投影和正常
求解入口获得完整结果，原样数据仍保存在包中。

## 首轮未通过的来源及能力边界

| 来源 | 原始模型特征 | 首轮诊断 |
|---|---|---|
| B、D、G、J、P | LineCode 显式 BaseFreq=50 Hz，原生 Circuit 缺省 60 Hz | `PSA.DSS.LINECODE.EARTH_BASE_FREQUENCY_UNSUPPORTED` |
| H | `Load.load1` 所在母线 `N310513` 没有馈线连接，原生三个节点为零电压 | `TENSOREVAL.DSS.TRANSLATE.SOLVE_FAILED`，拓扑不支持 |
| T | 两相 Delta-Wye 变压器，源为 22 kV，低压侧负荷接第二相；原生 8 个节点均带电 | 同上 |
| W | 六条声明线路禁用，原生 762 个节点中 702 个电压为零 | 同上 |

首轮普通 LineCode 大地回流模型显式拒绝异基频输入，因此需要建立跨基频的电气矩阵及
实际 Hz 数值合同，覆盖静态、短路、时序和谐波消费者。H/W 指向原生未供电分量的
识别与完整结果交付，T 指向两相 Delta-Wye 的端口与线圈投影。后三者当时的严格 CLI
只返回外层拓扑诊断。该批次保留全部失败的原生结果及原始输入，作为下节修复的固定参考。

## 通用性修复及第二轮验收

修复后，原先未发布的 B、D、G、H、J、P、T、W 全部使用相同的来源、原始和精确原生参考及
固定 `1e-3` 门禁通过验收。独立来源现已发布 23 个 Snapshot bundle，原有 15 个发布包文件
与本轮重新生成的包逐字节一致。

| 修复类别 | 通用模型变化 | 本轮通过 |
|---|---|---:|
| 异基频普通 LineCode | 消费已换算到网络基频的电气矩阵，谐波按原 LineCode 基频叠加实际频率增量，校验取回历史 | B、D、G、J、P |
| 无独立供电源的普通负荷分量 | 完整保留有效母线、支路与负荷身份，复用无参考端子证书交付零状态，并支持零电压分量的原生 CalcVoltageBases 规则 | H、W |
| 两相双绕组变压器 | 完整导体多端口方程、独立线圈基准、Lead/Lag、真实第三导体、反浮置及物理端口报告 | T |

H 的 3 个失电节点及 1 个未供电负荷、W 的 702 个失电节点及 127 个未供电负荷均按原生参考保留。
两相变压器的额定电流与真实线圈、端口测量在静态合同中统一。短路、频率研究与动态两相模型保留已有
准入边界，须分别建立独立证据后开放。

| 验收项 | 本轮结果 |
|---|---:|
| Normal 与 Newton 严格转换通过 | 23 / 23 |
| 两种求解器全部原样与精确参考门禁通过 | 23 / 23 |
| 每种参考的详细电气比较次数（两种求解器合计） | 48,284 |
| 相对原样参考最大归一化误差 | 6.161e-4 |
| 相对精确参考最大归一化误差 | 1.007e-5 |
| 原位、搬移、21 输入表受管重放电压逐值一致 | 23 / 23 |
| 全部现行静态 bundle 实际发布路径运行（既有 32 个及新增 8 个） | 40 / 40 |

[第二轮完整验收记录](../../evidence/publications/csiro_lvft_repair_acceptance_2027-01-02.json)
登记候选二进制及工作区源码身份、全部数值检查、8 个新增发布包、冻结参考及原始输入哈希。
既有 32 个静态包的电压节点身份全部一致，其中 28 个电压表逐值相同，其余最大归一化电压变化为 `3.877e-16`。
PSA MUMPS 配置的库级和六个相关集成目标共 4,202 项通过、1 项既有忽略，MEMS DSS 相关及失败事务回归 158 项通过，
Python 发布和目录回归 195 项通过，全部 284 个包的投影合同和实际 manifest 路径清单通过核对。
首轮报告继续保留当时的失败诊断。PSA 侧技术合同见
[普通 LineCode 大地回流](../../../../../psa/docs/linecode_earth_return_closure.md)、
[无参考分量](../../../../../psa/docs/PSA_IMPORT_AND_RELEASE.md)及
[两相双绕组变压器](../../../../../psa/docs/two_phase_transformer_contract.md)。

## 代码整理后的复测

2027-01-02 对频率历史、失电分量、两相物理端口及验证脚本进行整理后，使用相同冻结来源、参考和门禁重新验证。
23 个网络的双求解器及搬移、受管重放全部通过，每种参考仍完成 48,284 次比较，最大归一化误差仍分别为
`6.161e-4`（原样）和 `1.007e-5`（精确）。重新生成的 23 个 bundle 与发布目录内对应文件逐字节一致。
40 个已发布静态包全部运行成功；按母线和相别比对第二轮实际输出，36 个包逐值一致，其余最大归一化复电压差为 `5.897e-16`。
PSA MUMPS 配置共 4,203 项通过、1 项既有忽略；其中失电负荷功率更新回归已纳入通用矩阵测试组。
Python 发布及目录回归 195 项通过，284 个 manifest 的目录核对通过。

本次复测的 `tensoreval` SHA-256 为 `1c935d415ad6545f2f77969f5108cc63c7db21032701993fc92990180b86e3df`，
验证脚本 SHA-256 为 `4d1a5b2ffc08d06e42aeba8acbceafd69b297e627f1dc57fcaf4c0d58397ec4a`。
首轮与第二轮机器证据继续记录各自实际候选及脚本的身份，冻结来源与参考文件哈希保持一致。

## 固定参考复测

从 eig-rs 根目录执行。只需要 Python 及 PyArrow，原生参考无需重采。
候选二进制路径可替换为任何具备所需功能的版本。

```bash
mkdir -p /tmp/csiro-lvft-inputs
tar -xzf sparrowzz/dss/rssbundle/evidence/publications/csiro_lvft_sources_2027-01-02.tar.gz \
  -C /tmp/csiro-lvft-inputs
python3 -B psa/ci/validate_csiro_snapshot_bundles.py verify \
  --source-root /tmp/csiro-lvft-inputs \
  --reference sparrowzz/dss/rssbundle/evidence/publications/csiro_lvft_native_reference_2027-01-02.json.gz \
  --cli /path/to/tensoreval --output /tmp/csiro-lvft-replay
```

输出目录须为空。工具复核每个源文件的冻结哈希，运行严格检查、生成并搬移候选包，
导出相同研究的详细结果，实际重放受管入口，通过全部门禁的候选标为 `publication_ready`。
全部 23 个网络均进入复测。`validation.json` 按来源记录实际数值、通过标记或失败诊断，
验收时需确认全部来源的 `publication_ready` 为 `true`。新回执单独保存，历史取证文件继续保留。
需要验证原生参考可再生成性时，从固定提交的干净上游检出目录使用 `capture` 子命令，
在上述原生引擎版本下生成独立文件，与已冻结参考比较。
