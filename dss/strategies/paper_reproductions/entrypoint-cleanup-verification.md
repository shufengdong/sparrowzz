# AOE 示例入口整理与当前源码验收

2026-12-11 将必要的离线 AOE 模型构造归位到 `dss/tools/aoe_build.py`，统一阶段图、局部命名空间、失败分支与单求解模型写出。该工具不启动进程、不执行求解和物理；DECC、IEEE33、IEEE123 恢复案例的运行入口仍是原生 RSS。

旧 `AoeClient`、两份旧 Python 桥接宿主及专属测试已从当前源删除。`common.py` 仅保留独立 OpenDSS 与 SHA 辅助。DECC 当前 `test_workflow.py`、IEEE33 的 `verify_workflow.py` 与原生验收复用的函数保持维护，不因名字包含 workflow 被误删。

## 原始模型再生成

迁移前后分别在两个空临时目录实际调用三例离线生成器，再与受控原始文件完整字节比较：

| 案例 | CSV 与 points 文件数 | 迁移前后及原文件 |
|---|---:|---|
| DECC | 28 | 逐字一致 |
| IEEE33 | 26 | 逐字一致 |
| IEEE123 恢复 | 4 | 逐字一致 |

29 份 CSV 与 29 份 points 的完整 SHA 记录见 [再生成核验记录](aoe-build-regeneration-check.json)。原始目标、约束、边界、初值、变量顺序和求解动作编号没有改变；受控原 `aoes/`、场景输入、DSS 与来源网络均无改动。临时 `.workflow.json` 的 `solver.source` 是临时模型绝对路径，只作为生成诊断；受控原 metadata 未重写。

## 新运行身份

IEEE33 当前受控 `native/input_snapshot` 从空目录重建：删去历史宿主与专属测试，增加共享构造与验收支持源，清单为 54 项。快照实际文件集合与清单完全相等，每项 SHA 均一致。正式验收拒绝缺少共享构造来源身份，即使运行/离线清单被同步修改也拒绝。

IEEE123 恢复的执行前身份显式冻结共享构造器；DECC 的代码快照与 SHA 同时记录公共构造器和独立验收支持源。三例仍校验实际二进制及当前源，旧结果不更新哈希来冒充清理后源码。历史 `results*/input_snapshot` 全部保留原字节。

## 当前构建的完整运行

最终使用当前主仓源码构建的 `target/tensoreval-example-cleanup-20261211`，SHA256 为 `3f56366625b8421fa9ce173dbb65badf2c03ee1924b050c7c40bd45b44ffb4a2`。构建关闭默认 features，显式使用 `tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy`；AOE 内求解不要求额外开启 mems 的 `with_allsolvers` 门面。

新正式总目录为 `/tmp/three-native-paper-example-cleanup-current-tip-20261211`，由 `run_all.py` 逐例启动一次原生 CLI 并执行原独立验收。三个 CLI 与三个独立验收实际退出码均为 0，总表 `summary.json` 的 `passed=true`，记录的二进制 SHA 与实际文件一致。

| 案例 | 本次真实执行 | 验收结果 |
|---|---|---|
| IEEE123 恢复 | 两种拓扑、2 个 MILP；恢复价值 631.0 → 860.7 | 原数学与独立 OpenDSS 924 项、原生安全与跨引擎 94 项通过 |
| DECC | 190 次 NLP、96 个交流快照；并网 28 轮、离网 19 轮 | 原目标、残差、冷热身份、端口与独立 OpenDSS 通过；CLI 约 83.12 秒 |
| IEEE33 | 4501 个请求、7521 次最优 MILP、4503 个交流快照 | 完整 1500 共同场景、原始数学、安全与独立 OpenDSS 通过 |

DECC NLP 状态为 `locally_optimal`，不宣称一般非凸全局最优。IEEE33 的确定性、随机、集中式总成本分别为 1148.0834309101256、1073.782483531285、1028.8011253303953；原成本与安全门槛保持不变。

## 当前结果的回归与负例

| 验证 | 结果 | 原始日志/产物 |
|---|---|---|
| 公共离线构造及快照来源合同 | 4/4，通过 | `paper_reproductions/test_aoe_build.py` |
| DECC 当前原生适配、数学身份及真实轨迹篡改 | 13/13，通过，无跳过 | `/tmp/aoe-cleanup-current-tip-decc-tests.log` |
| IEEE33 正式身份、共享源缺失与同步篡改 | 4/4，通过 | `/tmp/aoe-cleanup-current-tip-ieee33-tests.log` |
| IEEE123 恢复的原生命令、端口、安全与真实设点负例 | 7/7，按指定原因拒绝 | `/tmp/three-native-paper-example-cleanup-current-tip-negatives-20261211` |

真实设点负例将 dg2 无功提高 1 kvar，原生实际无功增量为 0.9999999999999956 kvar；完整验收随后以“端口回读与真实命令不同”拒绝，证明未用身份缺失代替命令依赖检查。Python 源 AST 解析和 `git diff --check` 通过；没有运行全局格式化。

复跑入口：

```bash
python3 -B sparrowzz/dss/strategies/paper_reproductions/run_all.py \
  --tensoreval-bin target/tensoreval-example-cleanup-20261211 \
  --output /tmp/three-native-paper-example-cleanup-new-run
```

必须使用新输出目录。独立 OpenDSS 依赖只提供给验收环境，原生仿真不调用 Python 求解宿主或 OpenDSS。
