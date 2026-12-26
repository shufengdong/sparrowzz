//! 准备 QSTS 待验资产，再凭外部门禁报告导出 candidate；不直接发布正式资源。
//!
//! 先用 `--prepare-only --sparrowzz-dir ... --verified-assets-dir ... --source-license ...`
//! 准备逐例资产。原始门禁应消费这些确切字节，并将报告放到
//! `--gates-dir/<case_id>/<gate_id>.json`；再使用 `--verified-assets-dir ...`
//! `--gates-dir ... --out ...` 调用通用导出器。程序不生成通过报告。

use std::fs;
use std::path::{Path, PathBuf};

use clap::Parser;
use psa_helics::case::{
    Capability, CaseRole, CaseTime, ENGINE_CONTRACT, GateRef, ProvenanceSource, Publication, QstsCaseConfig,
    RoleKind, StudyKind, VerifiedAssets, current_platform, export_case_to_root, write_catalog,
};
use psa_helics::qsts::assets::load_assets;
#[path = "distribution_microgrids/build_assets.rs"]
pub(crate) mod builder;
fn build_assets(source: &Path, out: &Path) -> Result<psa_helics::qsts::assets::AssetManifest, psa_helics::qsts::QstsError> {
    let recipe = Path::new(env!("CARGO_MANIFEST_DIR")).join("../sparrowzz/dss/helics/distribution_microgrids/scenario.toml");
    builder::build_assets(source, out, &recipe)
}

const CASES: [(&str, &str); 2] = [
    ("ieee34_one_microgrid", "one_mg"),
    ("ieee34_three_microgrids", "three_mg"),
];
const REQUIRED_GATES: [&str; 11] = [
    "qsts-gate-a", "qsts-gate-b", "qsts-q1", "qsts-q2", "qsts-q3", "qsts-q4",
    "qsts-q5", "qsts-q6", "qsts-q7", "qsts-q8", "qsts-q9",
];

#[derive(Debug, Parser)]
struct Args {
    /// 待验资产根；准备时必须不存在，导出时读取其中两个案例目录。
    #[arg(long)]
    verified_assets_dir: PathBuf,
    /// 只准备资产，不生成发布案例或通过报告。
    #[arg(long)]
    prepare_only: bool,
    /// 准备资产时使用的只读 sparrowzz 仓库根。
    #[arg(long, required_if_eq("prepare_only", "true"))]
    sparrowzz_dir: Option<PathBuf>,
    /// 来源资产的实际许可/归属声明；由调用方核实后提供。
    #[arg(long, required_if_eq("prepare_only", "true"))]
    source_license: Option<String>,
    /// 原始门禁报告根：每例一个目录，每个必要门禁一个 JSON 报告。
    #[arg(long, required_unless_present = "prepare_only")]
    gates_dir: Option<PathBuf>,
    /// candidate staging 根；必须不存在，不默认写入正式 sparrowzz。
    #[arg(long, required_unless_present = "prepare_only")]
    out: Option<PathBuf>,
}

pub fn export_from(arguments: Vec<String>) {
    let args = Args::parse_from(arguments);
    if let Err(error) = run(&args) {
        eprintln!("QSTS 候选案例生成失败：{error}");
        std::process::exit(1);
    }
}

struct Scratch(PathBuf);

impl Scratch {
    fn new() -> Result<Self, String> {
        let stamp = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH)
            .map_err(|error| error.to_string())?.as_nanos();
        let path = std::env::temp_dir().join(format!("psa-helics-qsts-export-{}-{stamp}", std::process::id()));
        fs::create_dir(&path).map_err(|error| error.to_string())?;
        Ok(Self(path))
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn run(args: &Args) -> Result<(), String> {
    let scratch = Scratch::new()?;
    if args.prepare_only {
        let source = args.sparrowzz_dir.as_ref().ok_or("准备资产需要 --sparrowzz-dir")?;
        let license = args.source_license.as_ref().filter(|value| !value.trim().is_empty())
            .ok_or("准备资产需要非空 --source-license")?;
        reject_existing(&args.verified_assets_dir)?;
        let prepared = scratch.0.join("prepared");
        prepare_assets(source, license, &prepared)?;
        publish_directory(&prepared, &args.verified_assets_dir)?;
        println!("已准备待验资产 {}；请先执行原始门禁，不得把此目录当作通过验收的候选", args.verified_assets_dir.display());
        return Ok(());
    }

    let out = args.out.as_ref().ok_or("导出案例需要 --out")?;
    let gates = args.gates_dir.as_ref().ok_or("导出案例需要 --gates-dir 原始门禁报告")?;
    reject_existing(out)?;
    let candidate = scratch.0.join("candidate");
    fs::create_dir(&candidate).map_err(|error| error.to_string())?;
    for (case_id, variant) in CASES {
        let source = args.verified_assets_dir.join(case_id);
        let descriptor = VerifiedAssets::load(&source).map_err(|error| error.to_string())?;
        if descriptor.case_id != case_id || descriptor.study != StudyKind::Qsts
            || descriptor.qsts.as_ref().map(|qsts| qsts.variant.as_str()) != Some(variant)
        {
            return Err(format!("{case_id} 的待验资产身份或变体不一致"));
        }
        let expected_gates = gate_refs();
        if descriptor.gates.len() != expected_gates.len()
            || expected_gates.iter().any(|expected| !descriptor.gates.iter()
                .any(|actual| actual.id == expected.id && actual.report == expected.report))
        {
            return Err(format!("{case_id} 必须声明 Gate A/B 与 Q1–Q9 全部门禁，不得删减"));
        }
        let verified = scratch.0.join(case_id);
        copy_tree(&source, &verified)?;
        fs::create_dir_all(verified.join("gates")).map_err(|error| error.to_string())?;
        for gate in expected_gates {
            let report = gates.join(case_id).join(format!("{}.json", gate.id));
            let metadata = fs::symlink_metadata(&report)
                .map_err(|error| format!("缺少原始门禁报告 {}：{error}", report.display()))?;
            if !metadata.is_file() || metadata.file_type().is_symlink() {
                return Err(format!("原始门禁报告必须是普通文件：{}", report.display()));
            }
            fs::copy(&report, verified.join(&gate.report)).map_err(|error| error.to_string())?;
        }
        export_case_to_root(&verified, &candidate).map_err(|error| error.to_string())?;
    }
    write_catalog(&candidate).map_err(|error| error.to_string())?;
    write(&candidate.join("README.md"), "# PSA HELICS QSTS 候选案例\n\n本目录经原始门禁输入身份核对后生成，status 为 candidate。正式发布前仍须执行匹配发行包的完整发布门禁。\n")?;
    publish_directory(&candidate, out)?;
    println!("已核对原始门禁并写入 {} 个 QSTS candidate：{}", CASES.len(), out.display());
    Ok(())
}

fn gate_refs() -> Vec<GateRef> {
    REQUIRED_GATES.iter().map(|id| GateRef {
        id: (*id).into(), report: format!("gates/{id}.json"),
    }).collect()
}

fn prepare_assets(source: &Path, license: &str, prepared: &Path) -> Result<(), String> {
    let built = prepared.join(".built");
    build_assets(&source.join("dss/rssbundle"), &built).map_err(|error| error.to_string())?;
    let assets = load_assets(&built).map_err(|error| error.to_string())?;
    let revision = assets.manifest.source_lock.sparrowzz_commit.clone()
        .ok_or("无法确定来源 sparrowzz revision，不能准备可发布资产")?;
    for (case_id, variant) in CASES {
        let root = prepared.join(case_id);
        copy_tree(&built, &root.join("models/qsts"))?;
        for name in ["qsts", "coordinator", "recorder"] {
            write(&root.join(format!("configs/{name}.toml")),
                "# 最小 QSTS 角色绑定配置；资产及变体由案例 study 指定。\nschema_version = 1\n")?;
        }
        let scenario = &assets.manifest.scenario;
        let descriptor = VerifiedAssets {
            schema_id: "psa-helics.verified-assets".into(), schema_version: 1,
            case_id: case_id.into(), study: StudyKind::Qsts, engine_contract: ENGINE_CONTRACT.into(),
            publication: Publication::Public,
            required_capabilities: vec![Capability::Qsts, Capability::NativeHelics, Capability::Parquet],
            platforms: vec![current_platform()], gates: gate_refs(),
            time: CaseTime { step_s: scenario.step_s,
                end_s: f64::from(scenario.tick_count.saturating_sub(1)) * scenario.step_s },
            qsts: Some(QstsCaseConfig { assets: "models/qsts".into(), variant: variant.into() }),
            provenance: ProvenanceSource {
                source_repository: "sparrowzz/dss/rssbundle".into(), source_revision: revision.clone(),
                license: license.into(), derivation: Some("按 QSTS 场景派生；逐源文件身份与派生编辑见 models/qsts/manifest.json。派生结果不声明与 OpenDSS 逐值等价。".into()),
            },
            roles: [
                (RoleKind::PsaQstsSolver, "qsts"), (RoleKind::Coordinator, "coordinator"), (RoleKind::Recorder, "recorder"),
            ].into_iter().map(|(role, name)| CaseRole {
                role, federate_id: name.into(), config: format!("configs/{name}.toml"),
            }).collect(),
            inputs: Vec::new(),
        };
        write(&root.join("assets.toml"), &toml::to_string_pretty(&descriptor).map_err(|error| error.to_string())?)?;
    }
    fs::remove_dir_all(&built).map_err(|error| error.to_string())?;
    Ok(())
}

fn reject_existing(path: &Path) -> Result<(), String> {
    if path.symlink_metadata().is_ok() {
        return Err(format!("目标 {} 必须不存在，禁止覆盖正式资源或已有候选", path.display()));
    }
    Ok(())
}

fn publish_directory(source: &Path, destination: &Path) -> Result<(), String> {
    reject_existing(destination)?;
    let parent = destination.parent().filter(|path| !path.as_os_str().is_empty()).unwrap_or_else(|| Path::new("."));
    fs::create_dir_all(parent).map_err(|error| error.to_string())?;
    let name = destination.file_name().ok_or("输出目录缺少文件名")?.to_string_lossy();
    let temporary = parent.join(format!(".{name}.qsts-export-{}", std::process::id()));
    reject_existing(&temporary)?;
    let result = copy_tree(source, &temporary).and_then(|()|
        fs::rename(&temporary, destination).map_err(|error| error.to_string()));
    if result.is_err() {
        let _ = fs::remove_dir_all(&temporary);
    }
    result
}

fn write(path: &Path, text: &str) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|error| error.to_string())?;
    }
    fs::write(path, text).map_err(|error| format!("写 {} 失败：{error}", path.display()))
}

fn copy_tree(source: &Path, target: &Path) -> Result<(), String> {
    fs::create_dir_all(target).map_err(|error| error.to_string())?;
    for entry in fs::read_dir(source).map_err(|error| error.to_string())? {
        let entry = entry.map_err(|error| error.to_string())?;
        let path = entry.path();
        let metadata = fs::symlink_metadata(&path).map_err(|error| error.to_string())?;
        if metadata.file_type().is_symlink() {
            return Err(format!("待验资产不允许软链接：{}", path.display()));
        } else if metadata.is_dir() {
            copy_tree(&path, &target.join(entry.file_name()))?;
        } else if metadata.is_file() {
            fs::copy(&path, target.join(entry.file_name())).map_err(|error| error.to_string())?;
        } else {
            return Err(format!("待验资产必须是普通文件或目录：{}", path.display()));
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn preparation_and_missing_original_gate_never_publish_candidate() {
        let temp = Scratch::new().unwrap();
        let verified = temp.0.join("verified");
        let prepared = Args {
            verified_assets_dir: verified.clone(), prepare_only: true,
            sparrowzz_dir: Some(Path::new(env!("CARGO_MANIFEST_DIR")).join("../sparrowzz")),
            source_license: Some("仅测试夹具的许可说明，不用于发布".into()), gates_dir: None, out: None,
        };
        run(&prepared).expect("准备资产应成功且不制造通过报告");
        assert!(!verified.join("catalog.json").exists());
        for (case_id, _) in CASES {
            assert!(verified.join(case_id).join("assets.toml").is_file());
            assert!(!verified.join(case_id).join("manifest.json").exists());
            assert!(!verified.join(case_id).join("gates").exists());
        }
        let gates = temp.0.join("original-gates");
        fs::create_dir(&gates).unwrap();
        let candidate = temp.0.join("candidate");
        let export = Args {
            verified_assets_dir: verified.clone(), prepare_only: false, sparrowzz_dir: None,
            source_license: None, gates_dir: Some(gates), out: Some(candidate.clone()),
        };
        let error = run(&export).expect_err("没有原始门禁不得生成候选");
        assert!(error.contains("qsts-gate-a"), "{error}");
        assert!(!candidate.exists());

        let path = verified.join(CASES[0].0).join("assets.toml");
        let mut descriptor = VerifiedAssets::load(path.parent().unwrap()).unwrap();
        descriptor.gates.pop();
        write(&path, &toml::to_string_pretty(&descriptor).unwrap()).unwrap();
        let error = run(&export).expect_err("删除门禁声明也不能规避验收");
        assert!(error.contains("不得删减"), "{error}");
        assert!(!candidate.exists());
    }
}
