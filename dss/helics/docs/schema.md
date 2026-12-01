# 案例与结果 schema

## 1. 案例目录

```text
CASE_DIR/
├─ manifest.json          # schema_id=psa-helics.case, schema_version=1
├─ case.toml              # 案例配置
├─ provenance.json        # 来源、生成器与派生说明
├─ README.md              # 人类可读说明（可选）
├─ configs/               # 角色配置（QSTS 为占位/绑定说明）
├─ assets/                # QSTS：build-assets 生成的 Parquet 资产
└─ baseline/expected.json # QSTS：发布侧一体化对照基线（可选）
```

`manifest.json` 列出除自身外的全部文件：`path`、`byte_size`、`sha256`、
`purpose`（`case_config`/`model`/`config`/`input`/`provenance`/`data`/
`baseline`）和可选 `schema`。案例目录只读；运行结果不得写回。

### case.toml（QSTS）

```toml
case_id = "ieee34_one_microgrid"
study = "qsts"
engine_contract = "psa-helics-parquet-v1"

[time]
step_s = 60.0
end_s = 3600.0          # 最后一个 tick 的时间 = (tick_count-1)*step_s

[qsts]
assets = "assets"
variant = "one_mg"      # one_mg | three_mg

[[roles]]
role = "psa_qsts_solver"
federate_id = "qsts"
config = "configs/qsts.toml"

[[roles]]
role = "coordinator"
federate_id = "coordinator"
config = "configs/coordinator.toml"

[[roles]]
role = "recorder"
federate_id = "recorder"
config = "configs/recorder.toml"
```

- 资产 `assets/manifest.json` 的 `scenario.step_s` 必须等于 `[time].step_s`；
  `(tick_count-1)*step_s` 必须等于 `end_s`。
- `variant` 必须在资产场景的 `variants` 中存在。
- `data_control` 和 RMS 角色不能出现在 QSTS 案例中。

## 2. catalog.json（发布根）

```json
{
  "schema_id": "psa-helics.catalog",
  "schema_version": 1,
  "engine_kind": "psa_helics",
  "engine_contract": "psa-helics-parquet-v1",
  "status": "published",
  "cases": [
    {
      "case_id": "ieee34_one_microgrid",
      "study": "qsts",
      "manifest_sha256": "...",
      "required_capabilities": ["qsts", "native_helics", "parquet"],
      "platforms": ["linux-x86_64"],
      "status": "published"
    }
  ]
}
```

发布根的 case 目录集合必须与 catalog 精确一致；manifest 哈希、study、
能力/平台必须匹配。根目录只允许 `catalog.json`、`README.md`、`docs/` 和案例目录。

## 3. QSTS 运行结果

### run-report.json

`CaseRunReport`：case_id、case_root、manifest_sha256、binary_sha256、
broker_address、last_accepted_tick、roles[]（federate_id、role、pid、
success、exit_code、result_file、log_file、last_accepted_tick、error）。

### QSTS manifest.json / roles/

QSTS runner 的运行清单（run_id、variant、tick_count、pccs、broker、source_lock、
model_hash、运行器路径/SHA-256/版本、角色 PID/退出码）。`roles/*.json` 为各角色
`RoleReport` 或错误。

### comparison.json

每个接受 tick 与 monolithic Exact Newton 的最大误差：

- `max_voltage_relative_error`：`{value,tick,pcc,phase}`；
- `max_power_error_w`：`{value,tick,pcc,phase}`；
- `voltage_tolerance=1e-5`、`power_tolerance_w=1.0`、`passed`。

### replay.json / replay-report.json

`replay.json`：记录器重放的 `messages`、`accepted_ticks`、逐 tick 的 `round` 和
`pccs`。`cosim replay` 另写 `replay-report.json`（case_id、manifest/binary hash、
matched、original/replay last tick、differences）。

### performance.json

资产导入、角色墙钟、报告耗时、峰值 RSS、角色 HELICS 迭代次数、接受外层轮次和
报告行数；注明默认不并行、不声明实时 SLA。

### recorder/messages.ndjson

记录器实际接收且变化的原子报文与 Accept 事件：

```json
{"kind":"message","topic":"<federate>/qsts/<pcc>/<kind>","text":"<JSON>"}
{"kind":"accepted","tick":0,"outer_iteration":3}
```

### report/*.parquet（Snappy）

`pcc_exchange.parquet`：tick、pcc、phase、p_import_w、q_import_var、v_re_v、
v_im_v、outer_iteration、voltage_residual_pu、power_residual；每 tick × PCC × 相
一行。

`bus_voltage.parquet`：tick、network、bus、phase、v_re_v、v_im_v、v_mag_v、
v_angle_rad；在已接受边界/功率处重算的分区全母线。

`coupling_status.parquet`：tick、accepted、outer_iteration、
voltage_residual_pu、power_residual、pcc_count。

## 4. 单位与符号

- 电压 V（复量以实部/虚部列表示）、功率 W/var；角度 rad。
- `p_import_w` 以流入 PCC/网络为正；反送电为负。
- 时间 s；tick 为从 0 开始的物理步编号。
- QSTS 相序固定 1/2/3；不接受缺相或置换相。
