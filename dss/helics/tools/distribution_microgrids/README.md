# 配微开发配方与运行时负荷曲线迁移

`build_assets.rs` 保存 IEEE34／ISource 固定模型组装，`reference.rs` 保存 Gate B 与 `PhasePerturbation` 参考能力；二者由 eig-rs 的 `psa-helics/tests/support/distribution_microgrids.rs` 引用，只用于开发和测试。来源配方位于 `../../distribution_microgrids/scenario.toml`。重建通过显式忽略测试入口执行，不作为生产 CLI 的案例参数。

从 eig-rs 仓库根显式重建固定配方：

```bash
QSTS_ASSETS_OUT=/data/prepared/ieee34-qsts cargo test -p psa-helics --release --locked \
  --no-default-features --features qsts-mumps,td-tsa --test prepare_examples \
  prepare_distribution_microgrid_assets -- --ignored --exact --nocapture
```

通用生产入口为 `qsts prepare --model-config FILE --out NEWDIR [--cache-dir DIR]`，复用内容缓存导出可重定位资产，不运行联邦。`qsts run` 按资产变体名称选择成员，单变体自动选择，多变体要求 `--variant NAME`。固定模型来源、参考求解和故障注入不属于此入口。

`migrate_runtime_profiles.py` 是离线开发工具，将已经生成的旧资源升级为显式逐负荷曲线。它不属于生产运行时，不编译 Rust，不运行潮流求解，也不改写 Parquet 模型表。

需要已有的 Python 3.10+ 与 `pyarrow` 环境；工具不会安装依赖。应把包含 `catalog.json` 的完整资源根作为输入，才能同时更新案例外层清单和 catalog 身份。仅传某个案例目录时，更新范围只覆盖该目录，父目录 catalog 需要随后以完整资源根运行工具。

```bash
python3 sparrowzz/dss/helics/tools/distribution_microgrids/migrate_runtime_profiles.py \
  sparrowzz/dss/helics --dry-run

python3 sparrowzz/dss/helics/tools/distribution_microgrids/migrate_runtime_profiles.py \
  sparrowzz/dss/helics --write

python3 -m unittest discover \
  -s sparrowzz/dss/helics/tools/distribution_microgrids \
  -p 'test_migrate_runtime_profiles.py'
```

命令默认等价于 `--dry-run`，报告以 JSON 输出到标准输出；错误输出到标准错误且退出码为 1。报告列出每个变更文件的路径、字节数、SHA-256，以及按网络生成的精确负荷目标。整批输入在内存中转换并校验，成功后才开始写文件；发生文件系统写入错误时不保证事务回滚。重复执行不产生新的文件变化。

迁移边界如下：

- 识别带 `scenario` 与 `variants` 的资产 `manifest.json`，将资产 `schema_version` 升为 2；同步同目录 `scenario.json`，要求它在迁移前与内嵌场景内容一致。
- 每张 `MicrogridManifest` 删除 `phase_b_extra`，新增或保留 `load_profiles`。缺失 `microgrid_bus` 时只在本开发工具内显式补入旧值 `650`；生产加载器要求显式提供连接母线，不再隐式补值。`ScenarioManifest.distribution_load_profiles` 默认补空对象。
- 逐 variant 读取微网分区真实 `load.parquet`，按完整所属前缀 `id/` 与旧 QSTS 规则筛选：`terminal_map` 长度恰为 2，且包含字符串 `2` 与 `4`。旧规则不要求 WYE，也不限制端子顺序或 P/Q 支路数。生成曲线在闭区间 `start_tick..=end_tick` 取旧 `factor`，区间外取 1。所有 variant 的目标必须一致；存在整体模型时也核对筛选一致性。
- 新通用倍率遵守 `qsts_profile_enabled`。旧 QSTS 额外窗口却忽略它，因此旧窗口若匹配到 `qsts_profile_enabled=false` 且 `factor != 1`，工具会明确报无法无损迁移；不会静默改变模型标记或数值。倍率为 1 时省略这类无效覆盖。
- 识别同时含 `microgrid`、`tick_count` 的层级 `case.json`，将其 `schema_version` 升为 2，在 `distribution` 与 `microgrid` 网络中补 `load_profiles`，并删除顶层 `phase_b_extra`。层级窗口使用其独立旧规则：WYE、首端为字符串 `2`、P/Q 各一条支路、回流端省略/为 `0`/明确出现在所属母线 `grounded` 中，且未禁用曲线。端子 `4` 或 `N` 不是天然接地。接地别名保持模型原字节，快照规范化由生产通用能力承担。
- 精确目标必须唯一且属于对应网络，曲线长度与 `tick_count` 相同，倍率为非负有限数；旧窗口不能与已有同名 `load_profiles` 重叠。路径不能为绝对路径、含 `..`，或通过符号链接越出所属目录。未知版本、分区缺失、窗口越界和不一致资产均报错。
- 删除 `scaling_formulas` 中旧 `phase_b` 专名及引用，写入通用网络与逐负荷倍率公式；不新增场景专用生产参数。
- 依据现有 `files` 引用维护身份闭包：列表记录更新 `sha256` 与 `byte_size`，字典记录更新 SHA-256，再更新 catalog 的 `manifest_sha256`。不改外层案例封装、catalog、TD 共同案例或 RMS 的版本号。
- `baseline`、`expected`、`archive`、`reference`、`package` 与 `tools` 目录不参与转换。`examples.json` 中数值门槛与历史预期保持原字节。TD 来源追溯中的内嵌场景不作为运行时资产处理，历史身份快照不重写；模型配置不在资源中时不处理。

测试覆盖两套独立筛选、禁用曲线冲突、接地别名、闭区间、目标与文件越界、真实 Parquet 夹具、dry-run、完整清单身份闭包、历史预期与模型字节保持，以及重复迁移幂等。没有 `pyarrow` 时两个端到端测试会显式跳过，不能把这种运行视为完整验证。
