# OpenDSS 官方发行文件转换清单

本目录保存 `tensoreval` 严格转换并按各自合同验收的便携 `rssbundle`、来源清单与固定参考证据。
正常运行使用已发布包；转换、参考采集与发布扫描属于开发维护。

[文档与证据索引](docs/README.md) · [发布与扫描参考](docs/publication-reference.md) · [案例验收规则](../docs/example_acceptance.md)

## 来源和范围

- 原发行树固定为 `dss-extensions/electricdss-tst` 的提交 `3b208397160213cae4a9e2d0a7d1aa3528ce26e1`，扫描根为 `Version8/Distrib`。
- 补充来源为官方 SVN `r4174` 的 `trunk/Test` 四个入口：`PVSystemTest-Duty.dss`、`LoadTest.DSS`、`TestDDRegulator.dss` 与 `ODRegTest.dss`。
- 原发行树和补充来源分别保留自己的修订、源文件字节与依赖；补充来源不表示重扫全部 `trunk/Test`。
- 发布包可按原目录结构或整体复制后运行，不需要取得上游源树或安装 Python/OpenDSS；仍须使用具备相应功能和数值后端的 `tensoreval`。

## 结果

当前状态取自 [`conversion_report.csv`](conversion_report.csv)，852 条来源记录的三类状态互斥：

| `status` | 来源记录数 | 含义 |
|---|---:|---|
| `converted` | 261 | 已按各自研究、固定参考和适用门禁验收并发布 |
| `unsupported` | 46 | 尚未通过该入口的完整验收，可能有输入、编排、参考或设备能力阻塞 |
| `not_standalone_entry` | 545 | 无研究命令的完整模型、公共定义、模板或会话片段；不能全部当作可发布案例 |
| 合计 | 852 | 原发行树 848 条，加补充官方来源 4 条 |

来源条目数不等于待发布包数；`unsupported` 不保证已具备完整 Circuit、Solve 与全部依赖。
完整模型只有在调用方明确研究、依赖闭合且语义可表达时才能继续评估，不能给任意片段补 Solve 凑数。
详细字段、首诊断解释和筛选规则见[发布与扫描参考](docs/publication-reference.md)。

## 运行一个包

以下命令从 eig-rs 根目录执行，程序已加入 `PATH`：

```bash
tensoreval --result-dir /tmp/ieee13-bundle --output-format parquet   sparrowzz/dss/rssbundle/IEEETestCases/13Bus/IEEE13Nodeckt.rssbundle
```

选择其他案例时，替换为相应 `.rssbundle` 目录。复制时保留整包，不能只取其中的 RSS 或输入表。
包内 manifest 决定入口、冻结绑定与声明结果，不能用 `--input` 覆盖已固定的绑定。
输出、后端和构建说明见 [tensoreval 主指南](../docs/tensoreval.md)与[命令行参考](../docs/tensoreval_cli_reference.md)。

## 验证与研究边界

- 数值验收固定原始来源、关联输入、独立原生参考、比较量和容差；历史二进制 SHA 用于追溯，不限制当前候选版本。
- 执行成功、搬移成功和数值对标分别记录。Snapshot、QSTS、短路、谐波、动态、多研究及近似研究按各自声明验收。
- `numerical_parity=false` 的 GFM 有界近似不计为完整 OpenDSS 原生数值通过，也不据此声明 EMT、完整内部控制器或认证能力。
- 固定参考重放、重采条件与普通案例的不同要求统一见[案例验收规则](../docs/example_acceptance.md)，不在各发布记录复制一套新规则。

[GFM 十五例最终审计](docs/evidence/gfm.md#gfm-fifteen-final-audit-completion)保留当时固定身份、两轮执行与 `psa_gfm_approx_v1` 边界；
其他记录按[主题索引](docs/README.md)查阅。历史记录中的“当前”、候选顺序和数量只代表各自记录时点，最新数量以本页清单为准。

## 支持范围与扫描

默认候选扫描读取 `scan_policy`，不根据案例名跳过，不改发布状态，也不屏蔽主案例导入其依赖。
按 `--scope remaining` 统计，筛选后剩余 10 条，排除 581 条；加 `--retry-native-failures` 后为 15 条，其中 `unsupported` 为 13 条。
CLI 省略 `--scope` 时只检查 `unsupported`，重试时选中 13 条，不包含另外两条模型/片段来源。
范围含义、排除类别、重试条件和维护命令见[扫描规则](docs/publication-reference.md#独立候选扫描)。
以下锚点也是冻结机器证据中记录的决定入口，继续维护其当前含义。

<a id="project-scope-exclusions"></a>

### 项目支持范围排除

按已确认的项目决定，GIC、VSConverter、UPFC 不接入；WindGen 研究与 NCIM 算法暂缓。
合计 8 个未发布来源标记 `skip_project_scope`，默认扫描与 `--retry-native-failures` 均跳过。
已发布且不含相应换流器的 SG2012 基础网络继续保留。恢复须明确调整支持范围并人工解除标记。
详细分类见[支持范围](docs/publication-reference.md#支持范围与恢复条件)，原始决定与工具链探针见[历史记录](docs/history/publication-2026-12.md#project-scope-exclusions)。

<a id="ncim-deferred"></a>

### NCIM 暂缓

`Examples/NCIM/Xmission_System_Kundur2Area/Master.dss` 继续保留 `unsupported` 与范围排除标记。
已取得原样官方参考不等于 PSA 已通过该入口验收；当前不扩展独立 NCIM 执行合同。
范围变化后仍需独立实现与数值验收，历史原生参考及停止依据见[NCIM 记录](docs/history/publication-2026-12.md#ncim-deferred)。

<a id="windgen-deferred"></a>

### WindGen 暂缓

本项目当前不支持 WindGen 模型及两个完整研究入口，尚未建立包含目标参数和方程的合格独立原生参考。
这不等于 OpenDSS 没有该模型或已证明其不能在 Linux 运行。
恢复前须固定适用原生引擎，原样完成完整研究、Monitor、有限输出和重复性验证，再评估 PSA 接入。
两个 WindRamp 缺少官方波形属于 `skip_missing_inputs`，与模型暂缓分别记录。详情见[历史核验与恢复条件](docs/history/publication-2026-12.md#windgen-deferred)。

## 文档与证据维护

- [发布与扫描参考](docs/publication-reference.md)：清单字段、筛选、研究范围与维护入口。
- [主题证据和历史进展索引](docs/README.md)：按研究主题查发布记录，按轮次查过程与旧审计。
- [转换参考](../docs/dss_to_rss.md)、[兼容矩阵](../docs/opendss_compatibility_matrix.md)：长期可用的转换合同和能力边界。
- [资源与发布维护](../docs/documentation_maintenance.md)：输入、生成物、证据与 Git 边界。

原始 JSON、CSV、参考归档与 bundle 内容分别保留原身份；文档整理不刷新历史哈希、不改写旧数值或发布结论。
