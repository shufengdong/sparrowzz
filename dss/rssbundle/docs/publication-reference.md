# rssbundle 发布与扫描参考

[目录入口](README.md) · [主题与历史索引](README.md) · [共享验收规则](../../docs/example_acceptance.md)

本页维护发布清单、独立扫描及支持范围的长期规则。最新发布总数由根目录和各独立来源的
`conversion_report.csv` 与[目录入口](README.md#结果)共同核对；各轮证据的数字是当时快照，不随新发布回填。
转换、输入表、RSS/bundle 输出和数值验收细则分别复用现有参考，避免并行维护多套合同。

## 独立上游来源

不同上游在 `rssbundle/` 下按来源设置独立命名空间及 `conversion_report.csv`，
路径相对于该来源自己的冻结扫描根。各清单的已发布路径拼接清单所在目录的命名空间后，
共同与实际 manifest 集合逐项核对。bundle 内的原始依赖即使包含同名报告也不作为发布清单；
官方扫描仍读取根清单。CSIRO 来源的版本、原始输入、固定参考、发布范围与复测工具见
[澳大利亚低压馈线](evidence/csiro-lvft.md)。

## 逐文件结果

[`conversion_report.csv`](../conversion_report.csv) 包含原发行树 848 条与补充官方 Test 来源 4 条，
三类状态的当前计数见[结果](README.md#结果)。带扫描标记的现行报告为九列；历史七列发布快照继续保留：

- `source_path`：相对于该来源修订根的规范 POSIX 路径；原发行树相对于 `Version8/Distrib`，
  补充官方 Test 来源相对于对应 SVN `trunk`。两种来源不能共用同一上游提交身份；
- `status`：独立入口使用 `converted` 或 `unsupported`，模型片段和公共依赖使用
  `not_standalone_entry`；扫描失败、排除标记和参考后端状态不改写此分类；
- `primary_diagnostic`：阻止转换的首个稳定诊断码；
- `all_diagnostic_codes` 和 `diagnostic_count`：该文件返回的诊断集合及数量；
- `source_root`：报告登记的依赖范围；`.` 对原发行树表示整个 `Version8/Distrib`。
  补充来源结合其修订说明与冻结转换命令解释，不能直接拼接到原发行树；
- `reason`：具体失败、排除或发布依据；
- `native_status`：仅 `skip_native_reference` 填 `nonconvergent` 或 `crash`，其他策略留空；
- `scan_policy`：独立候选扫描的排除依据，见下表。已发布来源不能携带排除标记。

| `scan_policy` | 排除依据 | `--retry-native-failures` 是否恢复扫描 |
|---|---|---|
| 空 | 无额外排除标记；是否参与由 `status` 和 `scope` 决定 | 按所选 `scope` 正常参与 |
| `skip_native_reference` | 固定参考后端不收敛或崩溃 | 是；保留标记和失败记录 |
| `skip_non_case` | 不是独立案例，如定义、模板或会话片段 | 否 |
| `skip_native_runtime` | 不属于当前原生运行合同，如外部 DLL ABI 或并行性能演示 | 否 |
| `skip_missing_inputs` | 缺少匹配的官方曲线、波形或父入口输入 | 否 |
| `skip_project_scope` | 按明确的项目范围决定暂缓或不接入 | 否 |

非原生失败项须在支持范围、来源或必要输入发生变化后人工核实解除，不能靠更换求解器或原生重试自动恢复。
这些标记只筛选独立扫描，不屏蔽主案例导入依赖；扫描器从目录读取通用策略，不按案例名分派。

报告保留每个文件的首要失败原因；同一文件的全部诊断码保存在
`all_diagnostic_codes`。需要修复某个入口时，应对该文件重新运行命令以取得完整诊断：

```bash
tensoreval --dss-to-rss --check \
  --source-root /path/to/electricdss-tst/Version8/Distrib \
  /path/to/electricdss-tst/Version8/Distrib/path/to/case.dss
```

只有上述检查成功后才生成 bundle：

```bash
tensoreval --dss-to-rss --mode bundle \
  --source-root /path/to/electricdss-tst/Version8/Distrib \
  --output sparrowzz/dss/rssbundle/path/to/case.rssbundle \
  /path/to/electricdss-tst/Version8/Distrib/path/to/case.dss
```

## 独立候选扫描

扫描入口为 eig-rs 的 `psa/ci/scan_rssbundle_candidates.py`；它读取现行 CSV 的通用策略标记。
CLI 的 `--scope` 和 `load_scan_entries` 的 `scope` 参数均默认 `unsupported`，只检查该状态的来源。
显式 `--scope remaining`（库参数 `scope="remaining"`）联合评估未发布入口和模型/片段记录，筛选结果不意味着每条都是完整可运行研究。
`load_scan_entries(..., scope="remaining")` 与 CLI 使用同一选择规则；不按路径或元件名另写白名单。

| 扫描范围 | 不重试：选中 / 排除 | 加 `--retry-native-failures`：选中 / 排除 |
|---|---:|---:|
| `unsupported`，省略 `--scope` 时使用 | 10 / 36 | 13 / 33 |
| `remaining`，显式联合未发布来源 | 10 / 581 | 15 / 576 |

以下策略条数按 `remaining` 范围统计；排除数与来源的原 `status` 分开解释。

| 策略 | 当前条数 | 后续条件 |
|---|---:|---|
| `skip_non_case` | 560 | 定义、模板、会话片段或其他非独立输入；有完整父入口时作为依赖使用 |
| `skip_missing_inputs` | 4 | 取得匹配的官方曲线、波形或完整父入口后再人工评估 |
| `skip_native_runtime` | 4 | 原生 DLL ABI 或并行性能演示不属于当前电气执行合同 |
| `skip_native_reference` | 5 | 固定参考后端不收敛或崩溃；只有这类可用原生失败重试选项恢复扫描 |
| `skip_project_scope` | 8 | 按已确认的支持范围决定不接入或暂缓 |
| 合计 | 581 | 原始分类与历史诊断保留，不通过排除标记改变来源数量 |

852 条来源扣除 261 条已发布记录，得到 591 条未发布记录；排除 581 条后默认剩余 10 条，均为 `unsupported`。
`--retry-native-failures` 仅恢复前述 5 条原生失败来源，扫描为 15 条，其中 `unsupported` 为 13 条；
不会恢复另外 576 条范围或输入排除记录，也不会自动清除原标记。
扫描回执保留 `excluded_entries`、跳过总数和分类计数；历史复扫不能替代当前 CSV 的选择策略。

清单与历史扫描的机器记录位于[remaining_ordered_parity_2026-12-09.json](../evidence/remaining_ordered_parity_2026-12-09.json)。
其 `scan_inventory` 为现行数量，带日期的发布、排除与失败节点保留各自创建时身份。
读取当前剩余集合只需使用扫描器的加载接口；实际探测、求解与发布必须按相应门禁单独执行。

## 支持范围与恢复条件

| 范围 | 当前决定与边界 | 原始决定 |
|---|---|---|
| GIC、VSConverter、UPFC | 不接入相关模型和研究；`unsupported`、源文件与诊断保留，不据此推断原生收敛性 | [项目范围](history/publication-2026-12.md#project-scope-exclusions) |
| NCIM | 暂缓独立算法与对应 Kundur 入口；已有可信原生参考不能替代 PSA 实现和验收 | [NCIM](history/publication-2026-12.md#ncim-deferred) |
| WindGen | 模型与两个完整研究入口暂缓；恢复前须固定适用原生引擎并原样完成完整研究和重复性 | [WindGen](history/publication-2026-12.md#windgen-deferred) |
| 原生参考失败 | 保留固定后端下不收敛/崩溃及完整失败证据，不以候选部分输出充当参考 | [参考排除记录](history/publication-2026-12.md#结果) |
| 缺必要输入 | 不合成官方波形或删声明凑成可运行输入，取得匹配资源后人工复核 | [输入排除记录](history/publication-2026-12.md#结果) |

支持范围变化须有明确决定、解除标记及实际验收；更换求解器或重试不能自动授予新能力。
GFM 的 `psa_gfm_approx_v1`、`numerical_parity=false` 与独立原生数值对标分别记录，见
[GFM 统一审计](evidence/gfm.md#gfm-fifteen-final-audit-completion)。

## 长期合同与开发验证

| 要检查的内容 | 权威参考 |
|---|---|
| 严格转换、模型与研究选择、execution sequence | [DSS→RSS](../../docs/dss_to_rss.md) |
| 现行对象、控制、动态和未支持边界 | [兼容矩阵](../../docs/opendss_compatibility_matrix.md) |
| 固定参考、比较量、容差、重放与重采 | [案例验收规则](../../docs/example_acceptance.md) |
| 正常执行、具名输出、后端与功能集合 | [tensoreval](../../docs/tensoreval.md)、[CLI 参考](../../docs/tensoreval_cli_reference.md) |
| 案例投影、目录完整性与文件身份 | [机器目录](../../docs/catalog/README.md) |
| 证据、生成物与提交边界 | [维护说明](../../docs/documentation_maintenance.md) |

文档维护不重新运行仿真。从 eig-rs 根目录检查目录和扫描策略：

```bash
python3 -B sparrowzz/dss/docs/catalog/validate_catalog.py
python3 -B sparrowzz/dss/tools/audit_example_entrypoints.py --check
python3 -B -m unittest psa.ci.test_scan_rssbundle_candidates
python3 -B -m unittest psa.ci.test_check_gfm_fifteen_final
```

这些检查验证静态目录、策略和已登记证据，不重放全部 261 个物理研究，也不更新固定参考。
新发布仍需通过该研究的独立数值、实际产物、搬移和离线执行等适用门禁。
