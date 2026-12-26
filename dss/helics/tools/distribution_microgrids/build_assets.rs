//! IEEE34/ISource 案例的离线开发组装；不编入生产库或发行工具。
//!
//! 来源配方、固定电压等级和设备编辑在这里维护。通用运行仅消费生成后的清单与模型表。

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Component, Path, PathBuf};
use std::process::Command;
use polars_core::prelude::*;
use powerio_core::Source;
use psa::dsa::parse::{DssDataFrames, DssImportProfile, import_dss_to_dataframes};
use serde::Deserialize;
use psa_helics::qsts::{QstsError, adapter, assets::*};

const RECIPE_SCHEMA_VERSION: u32 = 1;
#[derive(Debug, Deserialize)]
struct ScenarioFile {
    #[serde(default="default_snapshot_solver")]
    distribution_solver:psa::dsa::parse::PfSolver,
    schema_version: u32,
    name: String,
    generator_version: String,
    tick_count: u32,
    step_s: f64,
    distribution_load_segments: Vec<Segment>,
    source: SourceScenario,
    microgrids: Vec<MicrogridScenario>,
    distribution_regulator_taps: BTreeMap<String, f64>,
    variants: BTreeMap<String, Vec<String>>,
}


#[derive(Debug, Deserialize)]
struct SourceScenario {
    distribution_bundle: String,
    distribution_model_entry: String,
    microgrid_bundle: String,
    microgrid_model_entry: String,
}


#[derive(Debug, Deserialize)]
struct MicrogridScenario {
    #[serde(default="default_snapshot_solver")]
    solver:psa::dsa::parse::PfSolver,
    id: String,
    capacity_factor: f64,
    pcc_bus: String,
    pcc_low_bus: String,
    #[serde(default = "default_microgrid_bus")]
    microgrid_bus: String,
    interface_zb_r: f64,
    interface_zb_x: f64,
    load_segments: Vec<Segment>,
    current_segments: Vec<Segment>,
    #[serde(default)]
    phase_b_extra: Option<PhaseBExtra>,
}


#[derive(Clone, Copy, Debug, Deserialize)]
struct Segment {
    start: u32,
    end: u32,
    factor: f64,
}


#[derive(Clone, Copy, Debug, Deserialize)]
struct PhaseBExtra {
    start: u32,
    end: u32,
    factor: f64,
}


#[derive(Clone, Copy)]
enum SanitizeMode {
    Distribution,
    Microgrid,
}


struct StagingGuard(PathBuf);


impl Drop for StagingGuard {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}


fn default_microgrid_bus() -> String { "650".into() }


/// 从只读 rssbundle 派生 Q2 资产，写入 `out` 并返回清单。
///
/// `source_root` 是 `sparrowzz/dss/rssbundle`；`out` 必须位于该树之外。
/// `scenario_file` 指定场景 TOML；库不内置固定案例或默认配方。
/// 生成器不会修改 `source_root`，所有派生表和清单只写入 `out`。
///
/// # Errors
///
/// 来源清单/hash 不一致、未知 DSS 命令、PSA 导入失败、场景参数非法、
/// 表变换或 Parquet IO 失败时返回 [`QstsError`]。
pub fn build_assets(source_root: &Path, out: &Path, scenario_file: &Path) -> Result<AssetManifest, QstsError> {
    let scenario = parse_scenario(scenario_file)?;
    ensure_outside_source(source_root, out)?;
    fs::create_dir_all(out).map_err(|error| QstsError::Io {
        message: format!("创建输出目录 {} 失败：{error}", out.display()),
    })?;

    let source_lock = lock_sources(source_root, &scenario)?;
    let staging = out.join(".staging");
    if staging.exists() {
        fs::remove_dir_all(&staging).map_err(|error| QstsError::Io {
            message: format!("清理旧 staging {} 失败：{error}", staging.display()),
        })?;
    }
    let _staging_guard = StagingGuard(staging.clone());

    let mut source_edits = Vec::new();
    let distribution_import = import_bundle(
        source_root,
        &staging.join("distribution"),
        &scenario.source.distribution_bundle,
        &scenario.source.distribution_model_entry,
        SanitizeMode::Distribution,
        &mut source_edits,
    )?;
    let microgrid_import = import_bundle(
        source_root,
        &staging.join("microgrid"),
        &scenario.source.microgrid_bundle,
        &scenario.source.microgrid_model_entry,
        SanitizeMode::Microgrid,
        &mut source_edits,
    )?;

    let mut asset_edits = Vec::new();
    let distribution = derive_distribution(distribution_import, &scenario, &mut asset_edits)?;
    let microgrid_base = microgrid_import;
    let mut microgrids = BTreeMap::new();
    for microgrid in &scenario.microgrids {
        let tables = derive_microgrid(microgrid_base.clone(), microgrid, &mut asset_edits)?;
        microgrids.insert(microgrid.id.clone(), tables);
    }

    let distribution_load_multiplier = resolve_segments(
        &scenario.distribution_load_segments,
        scenario.tick_count,
        "distribution_load_segments",
    )?;
    let mut microgrid_manifests = Vec::with_capacity(scenario.microgrids.len());
    for microgrid in &scenario.microgrids {
        microgrid_manifests.push(MicrogridManifest {
            solver: microgrid.solver,
            id: microgrid.id.clone(),
            capacity_factor: microgrid.capacity_factor,
            pcc_bus: microgrid.pcc_bus.clone(),
            pcc_low_bus: microgrid.pcc_low_bus.clone(),
            microgrid_bus: microgrid.microgrid_bus.clone(),
            interface_zb_r: microgrid.interface_zb_r,
            interface_zb_x: microgrid.interface_zb_x,
            load_multiplier: resolve_segments(
                &microgrid.load_segments,
                scenario.tick_count,
                &format!("{}.load_segments", microgrid.id),
            )?,
            current_multiplier: resolve_segments(
                &microgrid.current_segments,
                scenario.tick_count,
                &format!("{}.current_segments", microgrid.id),
            )?,
            load_profiles: if let Some(extra) = &microgrid.phase_b_extra {
                validate_window(extra.start, extra.end, scenario.tick_count, "开发倍率窗口")?;
                let frame = &microgrids[&microgrid.id].load;
                let mut profiles = LoadProfiles::new();
                for row in 0..frame.height() {
                    let terminals = adapter::list_strings_column(frame, "terminal_map", row)?;
                    if terminals.len() == 2 && terminals.iter().any(|value| value == "2") && terminals.iter().any(|value| value == "4") {
                        let name = frame.column("name").and_then(|column| column.str()).map_err(|error| QstsError::AssetInvalid { message: error.to_string() })?
                            .get(row).ok_or_else(|| QstsError::AssetInvalid { message: "开发负荷缺少名称".into() })?;
                        let values = (0..scenario.tick_count).map(|tick| if (extra.start..=extra.end).contains(&tick) { extra.factor } else { 1. }).collect();
                        profiles.insert(name.to_owned(), values);
                    }
                }
                profiles
            } else { LoadProfiles::new() },
        });
    }
    let scenario_manifest = ScenarioManifest {
        distribution_solver: scenario.distribution_solver,
        tick_count: scenario.tick_count,
        step_s: scenario.step_s,
        distribution_load_multiplier,
        distribution_load_profiles: LoadProfiles::new(),
        microgrids: microgrid_manifests,
        distribution_regulator_taps: scenario.distribution_regulator_taps.clone(),
        scaling_formulas: scaling_formulas(),
        variants: scenario.variants.clone(),
    };
    validate_scenario_manifest(&scenario_manifest)?;

    let mut variants = Vec::new();
    for (variant_id, members) in &scenario.variants {
        if members.is_empty() {
            return Err(QstsError::ScenarioInvalid {
                message: format!("变体 {variant_id} 不含任何微电网"),
            });
        }
        let mut partition = BTreeMap::new();
        partition.insert("dn".to_owned(), distribution.clone());
        for member in members {
            let tables = microgrids.get(member).ok_or_else(|| QstsError::ScenarioInvalid {
                message: format!("变体 {variant_id} 引用了不存在的微电网 {member}"),
            })?;
            partition.insert(member.clone(), tables.clone());
        }
        let monolithic = derive_monolithic(&distribution, &partition, &scenario)?;
        let partition_manifest = write_partition(out, variant_id, &partition)?;
        let monolithic_manifest = write_network(out, &format!("variants/{variant_id}/monolithic"), "monolithic", &monolithic)?;
        variants.push(VariantManifest {
            id: variant_id.clone(),
            partition: partition_manifest,
            monolithic: monolithic_manifest,
        });
    }

    let manifest = AssetManifest {
        schema_version: ASSET_SCHEMA_VERSION,
        generator: GENERATOR_VERSION.to_owned(),
        scenario_name: scenario.name,
        scenario: scenario_manifest.clone(),
        source_lock: source_lock.clone(),
        source_edits,
        asset_edits,
        variants,
    };
    write_json(out, "scenario.json", &scenario_manifest)?;
    write_json(out, "source-lock.json", &source_lock)?;
    write_json(out, "manifest.json", &manifest)?;
    Ok(manifest)
}


fn parse_scenario(path: &Path) -> Result<ScenarioFile, QstsError> {
    let contents = fs::read_to_string(path).map_err(|error| QstsError::Io {
        message: format!("读取场景文件 {} 失败：{error}", path.display()),
    })?;
    let scenario: ScenarioFile = toml::from_str(&contents).map_err(|error| QstsError::ScenarioInvalid {
        message: format!("解析场景文件 {} 失败：{error}", path.display()),
    })?;
    if scenario.schema_version != RECIPE_SCHEMA_VERSION {
        return Err(QstsError::ScenarioInvalid {
            message: format!(
                "scenario schema 版本 {} 与资产 schema {} 不一致",
                scenario.schema_version, RECIPE_SCHEMA_VERSION
            ),
        });
    }
    if scenario.generator_version != GENERATOR_VERSION {
        return Err(QstsError::ScenarioInvalid {
            message: format!(
                "scenario generator {} 与当前 {} 不一致",
                scenario.generator_version, GENERATOR_VERSION
            ),
        });
    }
    if scenario.tick_count == 0 || scenario.step_s <= 0.0 {
        return Err(QstsError::ScenarioInvalid {
            message: "tick_count 必须为正、step_s 必须为正".into(),
        });
    }
    if scenario.microgrids.is_empty() {
        return Err(QstsError::ScenarioInvalid {
            message: "至少需要一个微电网".into(),
        });
    }
    let mut ids = BTreeSet::new();
    let mut pcc_buses = BTreeSet::new();
    for microgrid in &scenario.microgrids {
        if !valid_namespace_id(&microgrid.id) {
            return Err(QstsError::ScenarioInvalid {
                message: format!("微电网 id `{}` 不是安全的命名空间标识", microgrid.id),
            });
        }
        if !ids.insert(microgrid.id.clone()) {
            return Err(QstsError::ScenarioInvalid {
                message: format!("重复的微电网 id {}", microgrid.id),
            });
        }
        if !pcc_buses.insert(microgrid.pcc_bus.clone()) {
            return Err(QstsError::ScenarioInvalid {
                message: format!("重复的 PCC 母线 {}", microgrid.pcc_bus),
            });
        }
        if !(microgrid.capacity_factor.is_finite() && microgrid.capacity_factor > 0.0) {
            return Err(QstsError::ScenarioInvalid {
                message: format!("微电网 {} 的 capacity_factor 必须为正有限值", microgrid.id),
            });
        }
        let z = num_complex::Complex64::new(microgrid.interface_zb_r, microgrid.interface_zb_x);
        if !z.re.is_finite() || !z.im.is_finite() || z.re < 0.0 || z.norm_sqr() <= 0.0 {
            return Err(QstsError::ScenarioInvalid {
                message: format!("微电网 {} 的接口阻抗必须为非负实部的有限非零复数", microgrid.id),
            });
        }
    }
    for (variant, members) in &scenario.variants {
        if members.is_empty() {
            return Err(QstsError::ScenarioInvalid {
                message: format!("变体 {variant} 不含任何微电网"),
            });
        }
        for member in members {
            if !ids.contains(member) {
                return Err(QstsError::ScenarioInvalid {
                    message: format!("变体 {variant} 引用了未知微电网 {member}"),
                });
            }
        }
    }
    Ok(scenario)
}


fn ensure_outside_source(source_root: &Path, out: &Path) -> Result<(), QstsError> {
    let source = fs::canonicalize(source_root).map_err(|error| QstsError::Io {
        message: format!("解析来源根 {} 失败：{error}", source_root.display()),
    })?;
    let out_parent = out.parent().unwrap_or_else(|| Path::new("."));
    fs::create_dir_all(out_parent).map_err(|error| QstsError::Io {
        message: format!("创建输出父目录 {} 失败：{error}", out_parent.display()),
    })?;
    let out_canonical = fs::canonicalize(out_parent)
        .map_err(|error| QstsError::Io {
            message: format!("解析输出父目录 {} 失败：{error}", out_parent.display()),
        })?
        .join(out.file_name().unwrap_or_default());
    if out_canonical.starts_with(&source) {
        return Err(QstsError::AssetInvalid {
            message: format!("输出目录 {} 不能位于只读来源树 {} 内", out.display(), source.display()),
        });
    }
    Ok(())
}


fn lock_sources(source_root: &Path, scenario: &ScenarioFile) -> Result<SourceLock, QstsError> {
    let sparrowzz_root = source_root.parent().and_then(Path::parent).unwrap_or(source_root);
    let commit = git_head(sparrowzz_root);
    let bundles = [
        (&scenario.source.distribution_bundle, "distribution", &scenario.source.distribution_model_entry),
        (&scenario.source.microgrid_bundle, "microgrid", &scenario.source.microgrid_model_entry),
    ];
    let mut locks = Vec::new();
    for (bundle, _, model_entry) in bundles {
        let bundle_root = source_root.join(bundle);
        let manifest_path = bundle_root.join("manifest.json");
        let manifest_bytes = fs::read(&manifest_path).map_err(|error| QstsError::Io {
            message: format!("读取 bundle manifest {} 失败：{error}", manifest_path.display()),
        })?;
        let manifest_sha256 = sha256_bytes(&manifest_bytes);
        let manifest: BundleManifest = serde_json::from_slice(&manifest_bytes).map_err(|error| QstsError::SourceInvalid {
            message: format!("解析 bundle manifest {} 失败：{error}", manifest_path.display()),
        })?;
        validate_relative(&manifest.source.entry)?;
        validate_relative(&manifest.source.root)?;
        validate_relative(model_entry)?;
        if !model_entry.starts_with(&manifest.source.root) {
            return Err(QstsError::SourceInvalid {
                message: format!("模型入口 {model_entry} 不在 source root {} 内", manifest.source.root),
            });
        }
        let mut files = Vec::new();
        for file in &manifest.files {
            validate_relative(&file.path)?;
            let path = bundle_root.join(&file.path);
            let actual = sha256_file(&path)?;
            if actual != file.sha256 {
                return Err(QstsError::SourceInvalid {
                    message: format!(
                        "来源文件 {} hash 不一致：manifest={} actual={}",
                        file.path, file.sha256, actual
                    ),
                });
            }
            files.push(SourceFileLock {
                path: file.path.clone(),
                sha256: actual,
            });
        }
        locks.push(BundleLock {
            bundle: bundle.clone(),
            entry: manifest.source.entry,
            root: manifest.source.root,
            manifest_sha256,
            tree_sha256: manifest.source.tree_sha256,
            files,
        });
    }
    Ok(SourceLock {
        sparrowzz_commit: commit,
        bundles: locks,
    })
}


fn import_bundle(
    source_root: &Path,
    staging: &Path,
    bundle: &str,
    model_entry: &str,
    mode: SanitizeMode,
    source_edits: &mut Vec<SourceEdit>,
) -> Result<DssDataFrames, QstsError> {
    let bundle_root = source_root.join(bundle);
    let manifest_path = bundle_root.join("manifest.json");
    let manifest: BundleManifest = serde_json::from_slice(&fs::read(&manifest_path).map_err(|error| QstsError::Io {
        message: format!("读取 bundle manifest {} 失败：{error}", manifest_path.display()),
    })?)
    .map_err(|error| QstsError::SourceInvalid {
        message: format!("解析 bundle manifest {} 失败：{error}", manifest_path.display()),
    })?;
    fs::create_dir_all(staging).map_err(|error| QstsError::Io {
        message: format!("创建 staging {} 失败：{error}", staging.display()),
    })?;
    for file in &manifest.files {
        let source = bundle_root.join(&file.path);
        let destination = staging.join(&file.path);
        if let Some(parent) = destination.parent() {
            fs::create_dir_all(parent).map_err(|error| QstsError::Io {
                message: format!("创建 staging 目录 {} 失败：{error}", parent.display()),
            })?;
        }
        fs::copy(&source, &destination).map_err(|error| QstsError::Io {
            message: format!("复制来源文件 {} -> {} 失败：{error}", source.display(), destination.display()),
        })?;
    }
    let entry = staging.join(model_entry);
    match mode {
        SanitizeMode::Distribution => {
            let original = fs::read_to_string(&entry).map_err(|error| QstsError::Io {
                message: format!("读取模型入口 {} 失败：{error}", entry.display()),
            })?;
            let sanitized = sanitize_declarations(&original, mode, model_entry, source_edits)?;
            fs::write(&entry, sanitized).map_err(|error| QstsError::Io {
                message: format!("写入 staging 入口 {} 失败：{error}", entry.display()),
            })?;
        }
        SanitizeMode::Microgrid => {
            let original = fs::read_to_string(&entry).map_err(|error| QstsError::Io {
                message: format!("读取模型入口 {} 失败：{error}", entry.display()),
            })?;
            scan_microgrid_source(&original, model_entry, source_edits)?;
            source_edits.push(SourceEdit {
                file: model_entry.to_owned(),
                line: 0,
                action: "重建声明入口：只 Redirect 模型定义，省略 solve/Open/monitor/daily/plot".into(),
            });
            let clean_entry = "Clear\nSet DefaultBaseFrequency=60\nNew Circuit.ieee13nodeckt\n\
Redirect Vsource.dss\nRedirect LineCode.DSS\nRedirect Line.DSS\nRedirect Load.DSS\n\
Redirect Transformer.DSS\nRedirect Capacitor.DSS\nRedirect Isource.DSS\nRedirect BusVoltageBases.DSS\n";
            fs::write(&entry, clean_entry).map_err(|error| QstsError::Io {
                message: format!("写入 staging 入口 {} 失败：{error}", entry.display()),
            })?;
            let definition_files = [
                "vsource.dss",
                "linecode.dss",
                "line.dss",
                "load.dss",
                "transformer.dss",
                "capacitor.dss",
                "isource.dss",
                "busvoltagebases.dss",
            ];
            for file in &manifest.files {
                let lower = file.path.to_ascii_lowercase();
                let file_name = lower.rsplit('/').next().unwrap_or(&lower);
                if !definition_files.contains(&file_name) {
                    continue;
                }
                let path = staging.join(&file.path);
                let text = fs::read_to_string(&path).map_err(|error| QstsError::Io {
                    message: format!("读取 staging 定义 {} 失败：{error}", path.display()),
                })?;
                let sanitized = sanitize_declarations(&text, SanitizeMode::Microgrid, &file.path, source_edits)?;
                fs::write(&path, sanitized).map_err(|error| QstsError::Io {
                    message: format!("写入 staging 定义 {} 失败：{error}", path.display()),
                })?;
            }
        }
    }
    let acquisition_root = staging.join(&manifest.source.root);
    let source = Source::open(&entry)
        .map_err(|error| QstsError::SourceInvalid {
            message: format!("打开 staging 入口 {} 失败：{error}", entry.display()),
        })?
        .with_acquisition_root(&acquisition_root)
        .map_err(|error| QstsError::SourceInvalid {
            message: format!("设置 acquisition root {} 失败：{error}", acquisition_root.display()),
        })?;
    let result = import_dss_to_dataframes(source, DssImportProfile::StaticPowerFlow).map_err(|error| {
        let details = error
            .diagnostics()
            .iter()
            .filter(|diagnostic| diagnostic.severity == psa::dsa::parse::DssImportDiagnosticSeverity::Error)
            .map(|diagnostic| format!("{} {} {:?}: {}", diagnostic.code, diagnostic.message, diagnostic.target, diagnostic.code))
            .collect::<Vec<_>>()
            .join(" | ");
        QstsError::SourceInvalid {
            message: format!("PSA 导入 {bundle} 失败：{details}"),
        }
    })?;
    Ok(result.dataframes)
}


fn sanitize_declarations(
    text: &str,
    mode: SanitizeMode,
    file: &str,
    edits: &mut Vec<SourceEdit>,
) -> Result<String, QstsError> {
    let mut output = String::with_capacity(text.len());
    let mut drop_continuation = false;
    for (index, line) in text.lines().enumerate() {
        let line_number = index + 1;
        let trimmed = line.trim_start();
        if trimmed.is_empty() || trimmed.starts_with('!') || trimmed.starts_with("//") {
            output.push_str(line);
            output.push('\n');
            drop_continuation = false;
            continue;
        }
        if trimmed.starts_with('~') {
            if drop_continuation {
                continue;
            }
            let filtered = strip_profile_bindings(line);
            if filtered != line {
                edits.push(SourceEdit {
                    file: file.to_owned(),
                    line: line_number,
                    action: "移除 daily/yearly/growth/duty/spectrum 自动绑定".into(),
                });
            }
            output.push_str(&filtered);
            output.push('\n');
            continue;
        }
        drop_continuation = false;
        let code = strip_inline_comment(line);
        let first = first_token(code).to_ascii_lowercase();
        // OpenDSS 允许省略 `Edit` 的元素属性赋值行，例如
        // `Load.s860.vminpu=0.85`；只接纳带 `.` 和 `=` 的受控属性形式。
        let property_assignment = first_token(code).contains('.') && first_token(code).contains('=');
        let allowed = property_assignment
            || matches!(
                first.as_str(),
                "clear" | "set" | "new" | "edit" | "redirect" | "calcvoltagebases" | "buscoords" | "makebuslist"
            );
        if !allowed {
            return Err(QstsError::SourceInvalid {
                message: format!(
                    "{file}:{line_number}: 未识别的来源命令 `{}`",
                    first_token(code)
                ),
            });
        }
        if first == "new" {
            let class = new_class(code).to_ascii_lowercase();
            if (class.starts_with("regcontrol.") || class.starts_with("capcontrol."))
                && matches!(mode, SanitizeMode::Distribution | SanitizeMode::Microgrid)
            {
                {
                    drop_continuation = true;
                    edits.push(SourceEdit {
                        file: file.to_owned(),
                        line: line_number,
                        action: format!("删除自动控制声明 `{class}`"),
                    });
                    continue;
                }
            }
        }
        let filtered = strip_profile_bindings(line);
        if filtered != line {
            edits.push(SourceEdit {
                file: file.to_owned(),
                line: line_number,
                action: "移除 daily/yearly/growth/duty/spectrum 自动绑定".into(),
            });
        }
        output.push_str(&filtered);
        output.push('\n');
    }
    Ok(output)
}


fn scan_microgrid_source(text: &str, file: &str, edits: &mut Vec<SourceEdit>) -> Result<(), QstsError> {
    let allowed = [
        "clear",
        "set",
        "new",
        "edit",
        "redirect",
        "makebuslist",
        "buscoords",
        "calcvoltagebases",
        "solve",
        "open",
        "close",
        "plot",
        "show",
        "interpolate",
        "monitor",
        "export",
    ];
    for (index, line) in text.lines().enumerate() {
        let trimmed = line.trim_start();
        if trimmed.is_empty() || trimmed.starts_with('!') || trimmed.starts_with("//") || trimmed.starts_with('~') {
            continue;
        }
        let token = first_token(strip_inline_comment(line));
        let lower = token.to_ascii_lowercase();
        if !allowed.contains(&lower.as_str()) {
            return Err(QstsError::SourceInvalid {
                message: format!("{file}:{}: 未识别的执行命令 `{token}`", index + 1),
            });
        }
        if matches!(
            lower.as_str(),
            "solve" | "open" | "close" | "plot" | "show" | "interpolate" | "monitor" | "export"
        ) {
            edits.push(SourceEdit {
                file: file.to_owned(),
                line: index + 1,
                action: format!("省略运行命令 `{token}`"),
            });
        }
    }
    Ok(())
}


fn strip_inline_comment(line: &str) -> &str {
    line.split('!').next().unwrap_or(line)
}


fn first_token(line: &str) -> &str {
    line.split_whitespace().next().unwrap_or("")
}


fn new_class(line: &str) -> &str {
    let mut tokens = line.split_whitespace();
    let _ = tokens.next();
    let second = tokens.next().unwrap_or("");
    second.strip_prefix("object=").unwrap_or(second)
}


fn strip_profile_bindings(line: &str) -> String {
    // 只删除 `daily=...` 等绑定本身，保留其余 token 的原始空白和引号；
    // 不能先 split_whitespace 再 join，否则 `conns='wye wye'` 这类带空格
    // 的引号值会被拆坏。
    const KEYS: [&str; 5] = ["daily=", "yearly=", "growth=", "duty=", "spectrum="];
    let lower = line.to_ascii_lowercase();
    let mut output = String::with_capacity(line.len());
    let mut cursor = 0usize;
    while cursor < line.len() {
        let rest = &lower[cursor..];
        let Some((offset, key_len)) = KEYS
            .iter()
            .filter_map(|key| rest.find(key).map(|offset| (offset, key.len())))
            .min_by_key(|(offset, _)| *offset)
        else {
            output.push_str(&line[cursor..]);
            break;
        };
        let start = cursor + offset;
        let boundary = start == 0 || line.as_bytes()[start - 1].is_ascii_whitespace();
        if !boundary {
            output.push_str(&line[cursor..start + key_len]);
            cursor = start + key_len;
            continue;
        }
        output.push_str(&line[cursor..start]);
        let mut end = start + key_len;
        while end < line.len() && !line.as_bytes()[end].is_ascii_whitespace() {
            end += 1;
        }
        cursor = end;
    }
    output
}


fn git_head(root: &Path) -> Option<String> {
    let output = Command::new("git")
        .arg("-C")
        .arg(root)
        .args(["rev-parse", "HEAD"])
        .output()
        .ok()?;
    if !output.status.success() {
        return None;
    }
    String::from_utf8(output.stdout).ok().map(|text| text.trim().to_owned())
}


fn resolve_segments(segments: &[Segment], tick_count: u32, label: &str) -> Result<Vec<f64>, QstsError> {
    if tick_count == 0 {
        return Err(QstsError::ScenarioInvalid {
            message: format!("{label}: tick_count 必须为正"),
        });
    }
    let mut sorted = segments.to_vec();
    sorted.sort_by_key(|segment| segment.start);
    let mut out = Vec::with_capacity(tick_count as usize);
    let mut next = 0u32;
    for segment in sorted {
        validate_window(segment.start, segment.end, tick_count, label)?;
        if segment.start != next {
            return Err(QstsError::ScenarioInvalid {
                message: format!(
                    "{label}: 分段从 {} 开始，但期望从 {next} 开始（不得留空或重叠）",
                    segment.start
                ),
            });
        }
        if !(segment.factor.is_finite() && segment.factor > 0.0) {
            return Err(QstsError::ScenarioInvalid {
                message: format!("{label}: 分段 {}..={} 的 factor 必须为正有限值", segment.start, segment.end),
            });
        }
        out.extend(std::iter::repeat_n(segment.factor, (segment.end - segment.start + 1) as usize));
        next = segment.end + 1;
    }
    if next != tick_count {
        return Err(QstsError::ScenarioInvalid {
            message: format!("{label}: 分段在 {next} 结束，但 tick_count={tick_count}"),
        });
    }
    Ok(out)
}


fn validate_window(start: u32, end: u32, tick_count: u32, label: &str) -> Result<(), QstsError> {
    if start > end || end >= tick_count {
        return Err(QstsError::ScenarioInvalid {
            message: format!("{label}: 非法 tick 窗口 {start}..={end}（tick_count={tick_count}）"),
        });
    }
    Ok(())
}


fn derive_distribution(
    mut tables: DssDataFrames,
    scenario: &ScenarioFile,
    edits: &mut Vec<AssetEdit>,
) -> Result<DssDataFrames, QstsError> {
    tables = prefix_network(tables, "dn")?;
    let mut taps = BTreeMap::new();
    for (name, value) in &scenario.distribution_regulator_taps {
        if !value.is_finite() || *value <= 0.0 {
            return Err(QstsError::ScenarioInvalid {
                message: format!("调压器 {name} 的 tap 必须为正有限值"),
            });
        }
        taps.insert(format!("dn/{name}"), *value);
    }
    tables.transformer = set_f64_by_string(&tables.transformer, "name", "tap", &taps)?;
    for (name, value) in &taps {
        edits.push(AssetEdit {
            network: "dn".into(),
            action: "set".into(),
            target: format!("transformer {name}.tap"),
            detail: format!("{value}"),
        });
    }

    for microgrid in &scenario.microgrids {
        let pcc_bus = format!("dn/{}", microgrid.pcc_bus);
        let low_bus = format!("dn/{}", microgrid.pcc_low_bus);
        if !string_column_contains(&tables.bus, "id", &pcc_bus)? {
            return Err(QstsError::SourceInvalid {
                message: format!("配电网缺少 PCC 母线 {pcc_bus}"),
            });
        }
        tables.bus = append_row(
            &tables.bus,
            &[
                ("id", Cell::Str(low_bus.clone())),
                ("terminals", Cell::ListStr(vec!["1".into(), "2".into(), "3".into(), "4".into()])),
                ("grounded", Cell::ListStr(vec!["4".into()])),
                ("voltage_base_v", Cell::F64(4_160.0 / 3.0_f64.sqrt())),
            ],
        )?;
        tables.transformer = append_row(&tables.transformer, &pcc_transformer_cells(&pcc_bus, &low_bus, microgrid))?;
        tables.load = append_row(&tables.load, &pcc_load_cells(&microgrid.id, &low_bus))?;
        edits.push(AssetEdit {
            network: "dn".into(),
            action: "synthesize".into(),
            target: format!("bus {low_bus}"),
            detail: "4.16 kV grounded-wye PCC 低压母线".into(),
        });
        edits.push(AssetEdit {
            network: "dn".into(),
            action: "synthesize".into(),
            target: format!("transformer dn/tx_{}", microgrid.id),
            detail: "24.9/4.16 kV 500 kVA XHL=2% %R=0.25/winding tap=1 无励磁损耗".into(),
        });
        edits.push(AssetEdit {
            network: "dn".into(),
            action: "synthesize".into(),
            target: format!("load dn/pcc_load_{}", microgrid.id),
            detail: "逐相恒功率 PCC 代理，初值 0，正值为吸收".into(),
        });
    }
    Ok(tables)
}


fn pcc_transformer_cells(pcc_bus: &str, low_bus: &str, microgrid: &MicrogridScenario) -> Vec<(&'static str, Cell)> {
    let v_from = 24_900.0;
    let v_to = 4_160.0;
    let s_rating = 500_000.0;
    let z_base_from = v_from * v_from / s_rating;
    let z_base_to = v_to * v_to / s_rating;
    vec![
        ("name", Cell::Str(format!("dn/tx_{}", microgrid.id))),
        ("subtype", Cell::Str("wye_wye".into())),
        ("bus_from", Cell::Str(pcc_bus.to_owned())),
        ("bus_to", Cell::Str(low_bus.to_owned())),
        ("terminal_map_from", Cell::ListStr(vec!["1".into(), "2".into(), "3".into()])),
        ("terminal_map_to", Cell::ListStr(vec!["1".into(), "2".into(), "3".into()])),
        ("v_nom_from", Cell::F64(v_from)),
        ("v_nom_to", Cell::F64(v_to)),
        ("s_rating", Cell::F64(s_rating)),
        ("phases", Cell::U32(3)),
        ("xsc_pct", Cell::ListF64(vec![2.0])),
        ("tap", Cell::F64(1.0)),
        ("r_series_from", Cell::F64(0.0025 * z_base_from)),
        ("r_series_to", Cell::F64(0.0025 * z_base_to)),
        ("x_series_from", Cell::F64(0.01 * z_base_from)),
        ("x_series_to", Cell::F64(0.01 * z_base_to)),
        ("no_load_loss_pct", Cell::F64(0.0)),
        ("imag_pct", Cell::F64(0.0)),
        ("ppm_antifloat", Cell::F64(0.0)),
    ]
}


fn derive_microgrid(mut tables: DssDataFrames, scenario: &MicrogridScenario, edits: &mut Vec<AssetEdit>) -> Result<DssDataFrames, QstsError> {
    let removed_bus = remove_rows_by_string(&tables.bus, "id", &["sourcebus".to_owned()])?;
    if removed_bus.height() == tables.bus.height() {
        return Err(QstsError::SourceInvalid {
            message: "微电网来源缺少 sourcebus，无法验证删除边界".to_owned(),
        });
    }
    tables.bus = removed_bus;
    let removed_transformer = remove_rows_by_string(&tables.transformer, "name", &["sub".to_owned()])?;
    if removed_transformer.height() == tables.transformer.height() {
        return Err(QstsError::SourceInvalid {
            message: "微电网来源缺少 Transformer.sub，无法验证删除边界".to_owned(),
        });
    }
    tables.transformer = removed_transformer;
    if tables.voltage_source.height() == 0 {
        return Err(QstsError::SourceInvalid {
            message: "微电网来源缺少 Vsource.source，无法验证删除边界".into(),
        });
    }
    tables.voltage_source = empty_like(&tables.voltage_source);
    edits.push(AssetEdit {
        network: scenario.id.clone(),
        action: "delete".into(),
        target: "bus sourcebus".into(),
        detail: "移除来源侧孤立母线".into(),
    });
    edits.push(AssetEdit {
        network: scenario.id.clone(),
        action: "delete".into(),
        target: "transformer sub".into(),
        detail: "移除 115/4.16 kV 来源变压器".into(),
    });
    edits.push(AssetEdit {
        network: scenario.id.clone(),
        action: "delete".into(),
        target: "voltage_source source".into(),
        detail: "移除配电网来源；分区形式由 PCC 边界源替代".into(),
    });

    let taps: BTreeMap<String, f64> = ["reg1", "reg2", "reg3"].into_iter().map(|name| (name.to_owned(), 1.0)).collect();
    tables.transformer = set_f64_by_string(&tables.transformer, "name", "tap", &taps)?;
    tables.load = scale_list_column(&tables.load, "p_nom", scenario.capacity_factor)?;
    tables.load = scale_list_column(&tables.load, "q_nom", scenario.capacity_factor)?;
    tables.current_source = scale_list_column(&tables.current_source, "i_magnitude", scenario.capacity_factor)?;
    // OpenDSS Isource 的正电流沿用“流入元件”方向；PSA typed runtime 的
    // i_angle 是向网络注入的角度。官方快照的 source_flow p>0 实测确认二者
    // 相差 π；仅独立相量源加 π。电压控制源已沿实际端电压注入，保留零相角。
    tables.current_source = add_independent_current_source_angles(&tables.current_source)?;
    tables.shunt = scale_f64_column(&tables.shunt, "kvar", scenario.capacity_factor)?;
    tables.shunt = scale_list_column(&tables.shunt, "b", scenario.capacity_factor)?;
    tables.capacitor = scale_f64_column(&tables.capacitor, "q_rated", scenario.capacity_factor)?;
    edits.push(AssetEdit {
        network: scenario.id.clone(),
        action: "set".into(),
        target: "transformer reg1/reg2/reg3.tap".into(),
        detail: "固定为 1.0 并移除 RegControl".into(),
    });
    edits.push(AssetEdit {
        network: scenario.id.clone(),
        action: "scale".into(),
        target: "load p_nom/q_nom, current_source i_magnitude, shunt kvar/b".into(),
        detail: format!("容量系数 {}", scenario.capacity_factor),
    });
    edits.push(AssetEdit {
        network: scenario.id.clone(),
        action: "angle+pi".into(),
        target: "current_source.i_angle".into(),
        detail: if tables.current_source.get_column_index("model").is_some() {
            "仅 independent 独立源按 Isource 方向加 π；缺省或 null 仍为独立源，voltage_controlled 保留原有零相角".into()
        } else {
            "OpenDSS Isource 正电流为流入元件，PSA i_angle 为网络注入；官方快照 source_flow p>0 实测确认相差 π".into()
        },
    });
    edits.push(AssetEdit {
        network: scenario.id.clone(),
        action: "retain".into(),
        target: "line 671692".into(),
        detail: "保持闭合，不执行来源 Open 命令".into(),
    });
    prefix_network(tables, &scenario.id)
}


fn derive_monolithic(
    distribution: &DssDataFrames,
    partition: &BTreeMap<String, DssDataFrames>,
    scenario: &ScenarioFile,
) -> Result<DssDataFrames, QstsError> {
    let proxy_loads: Vec<String> = scenario
        .microgrids
        .iter()
        .map(|microgrid| format!("dn/pcc_load_{}", microgrid.id))
        .collect();
    let mut monolithic = distribution.clone();
    monolithic.load = remove_rows_by_string(&monolithic.load, "name", &proxy_loads)?;
    monolithic.linecode = append_row(
        &monolithic.linecode,
        &[
            ("name", Cell::Str("dn/interface_zb".into())),
            ("n_conductors", Cell::U32(3)),
            ("r_series", Cell::ListF64(diagonal3(0.01))),
            ("x_series", Cell::ListF64(diagonal3(0.03))),
            ("g_from", Cell::ListF64(vec![0.0; 9])),
            ("b_from", Cell::ListF64(vec![0.0; 9])),
            ("g_to", Cell::ListF64(vec![0.0; 9])),
            ("b_to", Cell::ListF64(vec![0.0; 9])),
        ],
    )?;
    for (id, network) in partition {
        if id == "dn" {
            continue;
        }
        monolithic = concat_networks(&monolithic, network)?;
        let microgrid = scenario
            .microgrids
            .iter()
            .find(|microgrid| microgrid.id == *id)
            .ok_or_else(|| QstsError::ScenarioInvalid {
                message: format!("分区网络 {id} 没有场景映射"),
            })?;
        let linecode = if microgrid.interface_zb_r == 0.01 && microgrid.interface_zb_x == 0.03 {
            "dn/interface_zb".to_owned()
        } else {
            let name = format!("dn/interface_zb_{id}");
            monolithic.linecode = append_row(&monolithic.linecode, &[
                ("name", Cell::Str(name.clone())),
                ("n_conductors", Cell::U32(3)),
                ("r_series", Cell::ListF64(diagonal3(microgrid.interface_zb_r))),
                ("x_series", Cell::ListF64(diagonal3(microgrid.interface_zb_x))),
                ("g_from", Cell::ListF64(vec![0.0; 9])),
                ("b_from", Cell::ListF64(vec![0.0; 9])),
                ("g_to", Cell::ListF64(vec![0.0; 9])),
                ("b_to", Cell::ListF64(vec![0.0; 9])),
            ])?;
            name
        };
        monolithic.line = append_row(
            &monolithic.line,
            &[
                ("name", Cell::Str(format!("dn/interface_{id}"))),
                ("bus_from", Cell::Str(format!("dn/{}", microgrid.pcc_low_bus))),
                ("bus_to", Cell::Str(format!("{id}/{}", microgrid.microgrid_bus))),
                ("terminal_map_from", Cell::ListStr(vec!["1".into(), "2".into(), "3".into()])),
                ("terminal_map_to", Cell::ListStr(vec!["1".into(), "2".into(), "3".into()])),
                ("linecode", Cell::Str(linecode)),
                ("length", Cell::F64(1.0)),
            ],
        )?;
    }
    Ok(monolithic)
}


fn scaling_formulas() -> BTreeMap<String, String> {
    [
        ("mgN.load.p_nom", "value * capacity_factor * mg_load_multiplier[tick]"),
        ("mgN.load.q_nom", "value * capacity_factor * mg_load_multiplier[tick]"),
        ("mgN.current_source.i_magnitude", "value * capacity_factor * mg_current_multiplier[tick]; i_angle += pi"),
        ("mgN.shunt.kvar", "value * capacity_factor"),
        ("mgN.shunt.b", "value * capacity_factor"),
        ("mg3.phase_b_wye.load.p_nom/q_nom", "value * phase_b_extra.factor when start_tick <= tick <= end_tick"),
        ("dn.load.p_nom", "value * distribution_load_multiplier[tick]"),
        ("dn.load.q_nom", "value * distribution_load_multiplier[tick]"),
        ("dn.pcc_load.p_nom/q_nom", "runtime S_import per phase; positive absorbs"),
        ("dn.tx_mgN", "XHL=2% split 1%/winding; %R=0.25/winding; tap=1; no no-load loss"),
    ]
    .into_iter()
    .map(|(key, value)| (key.to_owned(), value.to_owned()))
    .collect()
}


fn add_independent_current_source_angles(frame: &DataFrame) -> Result<DataFrame, QstsError> {
    let models = frame.column("model").ok().map(|values| values.str()).transpose().map_err(|error| QstsError::SourceInvalid {
        message: format!("current_source.model 必须为 String：{error}"),
    })?;
    let independent: Vec<bool> = (0..frame.height()).map(|row| {
        match models.and_then(|values| values.get(row)).unwrap_or("independent") {
            "independent" => Ok(true),
            "voltage_controlled" => Ok(false),
            value => Err(QstsError::SourceInvalid { message: format!("current_source.model 第 {row} 行非法：{value}") }),
        }
    }).collect::<Result<_, _>>()?;
    let column = "i_angle";
    if frame.get_column_index(column).is_none() {
        return Ok(frame.clone());
    }
    let list = frame.column(column).map_err(|error| QstsError::AssetInvalid {
        message: format!("读取列 {column} 失败：{error}"),
    })?;
    let lists = list.list().map_err(|error| QstsError::AssetInvalid {
        message: format!("列 {column} 不是列表：{error}"),
    })?;
    let out: Vec<Option<Series>> = (0..lists.len())
        .map(|row| {
            lists.get_as_series(row).map(|series| {
                if !independent[row] { return series; }
                let values: Vec<f64> = series
                    .f64()
                    .map(|values| (0..values.len()).filter_map(|index| values.get(index).map(|value| value + std::f64::consts::PI)).collect())
                    .unwrap_or_default();
                Series::new("".into(), values)
            })
        })
        .collect();
    replace_column(frame, column, Series::new(column.into(), out))
}


fn pcc_load_cells(id: &str, low_bus: &str) -> Vec<(&'static str, Cell)> {
    pcc_load_cells_at_voltage(id, low_bus, 4_160.0 / 3.0_f64.sqrt())
}

fn derivation_scenario(scenario: &ScenarioManifest) -> ScenarioFile {
    ScenarioFile {
        distribution_solver: scenario.distribution_solver,
        schema_version: RECIPE_SCHEMA_VERSION,
        name: "application-study".into(),
        generator_version: GENERATOR_VERSION.into(),
        tick_count: scenario.tick_count,
        step_s: scenario.step_s,
        distribution_load_segments: Vec::new(),
        source: SourceScenario {
            distribution_bundle: String::new(),
            distribution_model_entry: String::new(),
            microgrid_bundle: String::new(),
            microgrid_model_entry: String::new(),
        },
        microgrids: scenario
            .microgrids
            .iter()
            .map(|microgrid| MicrogridScenario {
                solver: microgrid.solver,
                id: microgrid.id.clone(),
                capacity_factor: microgrid.capacity_factor,
                pcc_bus: microgrid.pcc_bus.clone(),
                pcc_low_bus: microgrid.pcc_low_bus.clone(),
                microgrid_bus: microgrid.microgrid_bus.clone(),
                interface_zb_r: microgrid.interface_zb_r,
                interface_zb_x: microgrid.interface_zb_x,
                load_segments: Vec::new(),
                current_segments: Vec::new(),
                phase_b_extra: None,
            })
            .collect(),
        distribution_regulator_taps: scenario.distribution_regulator_taps.clone(),
        variants: scenario.variants.clone(),
    }
}

fn validate_relative(path: &str) -> Result<(), QstsError> {
    let path = Path::new(path);
    if path.is_absolute()
        || path
            .components()
            .any(|component| !matches!(component, Component::Normal(_) | Component::CurDir))
    {
        return Err(QstsError::SourceInvalid {
            message: format!("路径 {} 不是受控相对路径", path.display()),
        });
    }
    Ok(())
}


#[cfg(test)]
mod solver_derivation_tests {
    use super::*;
    use psa::dsa::parse::PfSolver;

    fn source_derivation_fixture(current_source: DataFrame) -> (DssDataFrames, MicrogridScenario) {
        let tables = DssDataFrames {
            bus: DataFrame::new(2, vec![Column::new("id".into(), ["sourcebus", "mg"])]).unwrap(),
            transformer: DataFrame::new(4, vec![
                Column::new("name".into(), ["sub", "reg1", "reg2", "reg3"]),
                Column::new("tap".into(), [1.0; 4]),
            ]).unwrap(),
            voltage_source: DataFrame::new(1, vec![Column::new("name".into(), ["source"])]).unwrap(),
            current_source,
            line: DataFrame::empty(), linecode: DataFrame::empty(), load: DataFrame::empty(), motor: DataFrame::empty(),
            transformer_winding: DataFrame::empty(), transformer_impedance: DataFrame::empty(), generator: DataFrame::empty(),
            ibr: DataFrame::empty(), switch: DataFrame::empty(), shunt: DataFrame::empty(), capacitor: DataFrame::empty(),
            reactor: DataFrame::empty(), spectrum: DataFrame::empty(), control_profile: DataFrame::empty(), xy_curve: DataFrame::empty(),
            base_frequency_hz: 60.0,
        };
        let scenario = MicrogridScenario {
            solver: PfSolver::Newton, id: "mg1".into(), capacity_factor: 2.0, pcc_bus: "mg".into(), pcc_low_bus: "mg".into(),
            microgrid_bus: "mg".into(), interface_zb_r: 0.01, interface_zb_x: 0.03,
            load_segments: Vec::new(), current_segments: Vec::new(), phase_b_extra: None,
        };
        (tables, scenario)
    }

    fn current_frame(models: Option<Column>) -> DataFrame {
        let mut frame = DataFrame::new(3, vec![
            Column::new("name".into(), ["legacy", "explicit", "controlled"]),
            Column::new("bus".into(), ["mg"; 3]),
            Column::new("i_magnitude".into(), [Series::new("".into(), [2.0]), Series::new("".into(), [3.0]), Series::new("".into(), [4.0])]),
            Column::new("i_angle".into(), [Series::new("".into(), [0.25]), Series::new("".into(), [-0.5]), Series::new("".into(), [0.0])]),
        ]).unwrap();
        if let Some(models) = models { frame.with_column(models).unwrap(); }
        frame
    }

    #[test]
    fn microgrid_derivation_preserves_voltage_controlled_direction_in_mixed_sources() {
        let input = current_frame(Some(Column::new("model".into(), [None, Some("independent"), Some("voltage_controlled")])));
        let (tables, scenario) = source_derivation_fixture(input);
        let mut edits = Vec::new();
        let derived = derive_microgrid(tables, &scenario, &mut edits).unwrap().current_source;
        let angles = derived.column("i_angle").unwrap().list().unwrap();
        for (row, expected) in [0.25 + std::f64::consts::PI, -0.5 + std::f64::consts::PI, 0.0].into_iter().enumerate() {
            assert_eq!(angles.get_as_series(row).unwrap().f64().unwrap().get(0), Some(expected));
        }
        let magnitudes = derived.column("i_magnitude").unwrap().list().unwrap();
        for (row, expected) in [4.0, 6.0, 8.0].into_iter().enumerate() {
            assert_eq!(magnitudes.get_as_series(row).unwrap().f64().unwrap().get(0), Some(expected));
        }
        let models = derived.column("model").unwrap().str().unwrap();
        assert_eq!((0..models.len()).map(|row| models.get(row)).collect::<Vec<_>>(),
            vec![None, Some("independent"), Some("voltage_controlled")]);
    }

    #[test]
    fn microgrid_derivation_preserves_legacy_shape_without_model() {
        let (tables, scenario) = source_derivation_fixture(current_frame(None));
        let mut edits = Vec::new();
        let derived = derive_microgrid(tables, &scenario, &mut edits).unwrap().current_source;
        assert!(derived.get_column_index("model").is_none());
        assert_eq!(derived.column("i_angle").unwrap().list().unwrap().get_as_series(2).unwrap().f64().unwrap().get(0), Some(std::f64::consts::PI));
        assert!(edits.iter().any(|edit| edit.action == "angle+pi"));
    }

    #[test]
    fn microgrid_derivation_rejects_invalid_current_source_model() {
        for models in [Column::new("model".into(), ["independent", "invalid", "voltage_controlled"]),
            Column::new("model".into(), [0_i32, 1, 2])] {
            let (tables, scenario) = source_derivation_fixture(current_frame(Some(models)));
            let error = derive_microgrid(tables, &scenario, &mut Vec::new()).unwrap_err();
            assert!(matches!(error, QstsError::SourceInvalid { .. }), "{error}");
        }
    }

    #[test]
    fn scenario_normalization_preserves_explicit_solver_selection() {
        let mut scenario: ScenarioManifest = serde_json::from_value(serde_json::json!({
            "tick_count":1,"step_s":60.0,"distribution_load_multiplier":[1.0],
            "microgrids":[{"id":"mg1","capacity_factor":1.0,"pcc_bus":"mg","pcc_low_bus":"mg","microgrid_bus":"mg",
                "interface_zb_r":0.01,"interface_zb_x":0.03,"load_multiplier":[1.0],"current_multiplier":[1.0]}],
            "distribution_regulator_taps":{},"scaling_formulas":{},"variants":{"fixture":["mg1"]}
        })).unwrap();
        let defaults = derivation_scenario(&scenario);
        assert_eq!(defaults.distribution_solver, PfSolver::Newton);
        assert_eq!(defaults.microgrids[0].solver, PfSolver::Newton);
        for solver in [PfSolver::Normal, PfSolver::Radial, PfSolver::Newton] {
            scenario.distribution_solver = solver;
            scenario.microgrids[0].solver = solver;
            let normalized = derivation_scenario(&scenario);
            assert_eq!(normalized.distribution_solver, solver);
            assert_eq!(normalized.microgrids[0].solver, solver);
        }
    }
}
