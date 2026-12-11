# IEEE123 微网教学快照

从 eig-rs 工作区根目录运行。五个正例只求一个稳态工作点，由同一个 tensoreval 完成原生物理；不运行完整日策略，也不代表频率、惯性或同步切换暂态。

| RSS | 用途 |
|---|---|
| `gfl.rss` / `gfm.rss` | 并网/离网，导出六张电气及设备状态表 |
| `minimal.rss` | 三结果解构的最小示例 |
| `pv100.rss` / `pv300.rss` | 原教学 100/300 kW 光伏请求工作点 |
| `invalid-result.rss` | 请求不存在的结果名；应返回非零且不发布成功结果 |
| `read-results.rss` / `read-pv.rss` | 注入实际 Parquet 结果后提取标量 CSV，不重新仿真 |

```bash
tensoreval --df sparrowzz/dss/examples/microgrid_snapshots/gfl.rss \
  --result-dir /tmp/snapshot-gfl --output-format parquet

tensoreval --df sparrowzz/dss/examples/microgrid_snapshots/read-results.rss \
  --input branch=/tmp/snapshot-gfl/branch.parquet \
  --input voltage=/tmp/snapshot-gfl/voltage.parquet \
  --input gfm=/tmp/snapshot-gfl/gfm.parquet \
  --input summary=/tmp/snapshot-gfl/summary.parquet \
  --result-dir /tmp/snapshot-gfl-readable --output-format csv
```

各次运行使用新的结果目录。`gfl/gfm` 六张输出为 `voltage`、`branch`、`pv`、`storage`、`gfm`、`summary`；设备表包含嵌套列，使用 Parquet 保留类型，CSV 仅用于后处理选出的标量列。`read-pv.rss` 需要 `pv`、`branch`、`summary` 三个 `--input`。

构建需要 Newton 数值后端与原生电气能力，遵循工作区约定：

```bash
cargo build -p mems --release --no-default-features \
  --features tensoreval-cli,with_tsa,with_dsa,with_dsa_mumps,aoe-strategy --bin tensoreval
```

`assets/` 是从原 V3 教学资料提取的最小闭包，11 个 DSS 输入共 42,519 字节，保留原始字节及相对 Redirect。八个 RSS 仅调整输入位置及工作目录说明，表达式、参数、出力请求和结果合同不变。逐文件来源、SHA-256 与调整范围见 [source_identity.json](source_identity.json)。本目录不依赖本地 ignored 的 notes 副本或历史数值结果。

100 kW 请求低于模型原有投入门槛时实际 PV 输出为零；300 kW 工作点可能出现某相反送，即使总 PCC 仍购电。应读取实际设备端口和逐相量，不把请求当实测值。这些快照不能替代 [完整日双 AOE 原生入口](../../strategies/ieee123_microgrid_aoe/README.md)。本轮实际运行元数据统一登记于 [入口清单](../../docs/example_entrypoints.json) 的 `execution_evidence`；物理模型仍保留 `psa_gfm_approx_v1` 的有界准稳态范围。
