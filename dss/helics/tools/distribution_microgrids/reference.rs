//! 历史 Gate B 基线及显式相位扰动，仅供离线开发与测试调用。

use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;
use polars_core::prelude::*;
use psa::dsa::pf::PowerFlowResult;
use serde::{Deserialize, Serialize};
use psa_helics::qsts::{QstsError, assets::{Assets, VariantAssets}};
pub use psa_helics::qsts::adapter::*;

pub use psa_helics::qsts::adapter::{SNAPSHOT_LINE_MODEL as GATE_B_LINE_MODEL, SNAPSHOT_TOLERANCE as GATE_B_SOLVER_TOLERANCE};
/// 历史基线文件版本。
pub const GATE_B_SCHEMA_VERSION: u32 = 1;

/// 在测试副本中施加单相电流源扰动，再调用通用求解器。
pub fn solve_monolithic_with_perturbation(assets: &VariantAssets, tick: u64, perturbation: Option<&PhasePerturbation>) -> Result<PowerFlowResult, QstsError> {
    let Some(perturbation) = perturbation else { return solve_monolithic(assets, tick) };
    let mut changed = assets.clone();
    changed.monolithic.current_source = apply_phase_perturbation(&changed.monolithic.current_source, perturbation)?;
    solve_monolithic(&changed, tick)
}
/// 有界单相扰动；用于验证结果不是平衡化重建。
#[derive(Clone, Debug)]
pub struct PhasePerturbation {
    /// 网络 id，例如 `mg1`。
    pub network: String,
    /// 物理相编号 1..=3。
    pub phase: u8,
    /// 该相电流源幅值的乘数。
    pub factor: f64,
}


/// expected.json 的顶层结构。
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct GateBBaseline {
    /// schema 版本。
    pub schema_version: u32,
    /// 场景名。
    pub scenario: String,
    /// 生成器版本。
    pub generator: String,
    /// 固定线路模型。
    pub line_model: String,
    /// 快照求解容差。
    pub solver_tolerance: f64,
    /// 各变体。
    pub variants: BTreeMap<String, VariantBaseline>,
}


/// 一个变体的基线。
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct VariantBaseline {
    /// monolithic 表集合的稳定 hash。
    pub model_sha256: String,
    /// 逐 tick 摘要。
    pub ticks: Vec<TickBaseline>,
}


/// 一个 tick 的数值基线。
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct TickBaseline {
    /// 物理 tick。
    pub tick: u64,
    /// 全网有功损耗，W。
    pub p_loss_w: f64,
    /// 全网无功损耗，var。
    pub q_loss_var: f64,
    /// 按母线电压基值折算的最小相电压，pu。
    pub min_v_pu: f64,
    /// 按母线电压基值折算的最大相电压，pu。
    pub max_v_pu: f64,
    /// `source_flow` 中唯一源数量。
    pub source_count: usize,
    /// 各微电网 PCC 的逐相进口功率，W/var；正值为微电网吸收。
    pub pcc: BTreeMap<String, PccBaseline>,
}


/// 一个 PCC 的逐相基线。
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct PccBaseline {
    /// 进口有功，W；负值为反送。
    pub p_import_w: [f64; 3],
    /// 进口无功，var；负值为反送。
    pub q_import_var: [f64; 3],
}


/// 生成一个变体的完整 61 点 Gate B 基线。
///
/// # Errors
///
/// 任一 tick 求解失败或结果非有限时返回 [`QstsError`]。
pub fn solve_gate_b(assets: &VariantAssets) -> Result<VariantBaseline, QstsError> {
    let mut ticks = Vec::with_capacity(assets.scenario.tick_count as usize);
    for tick in 0..u64::from(assets.scenario.tick_count) {
        let result = solve_monolithic(assets, tick)?;
        ticks.push(tick_baseline(assets, tick, &result)?);
    }
    Ok(VariantBaseline {
        model_sha256: assets.model_hash(),
        ticks,
    })
}


/// 生成所有变体的 Gate B 基线。
///
/// # Errors
///
/// 任一变体求解失败时返回 [`QstsError`]。
pub fn build_gate_b_baseline(assets: &Assets) -> Result<GateBBaseline, QstsError> {
    let mut variants = BTreeMap::new();
    for (id, variant) in &assets.variants {
        variants.insert(id.clone(), solve_gate_b(variant)?);
    }
    Ok(GateBBaseline {
        schema_version: GATE_B_SCHEMA_VERSION,
        scenario: assets.manifest.scenario_name.clone(),
        generator: assets.manifest.generator.clone(),
        line_model: GATE_B_LINE_MODEL.to_owned(),
        solver_tolerance: GATE_B_SOLVER_TOLERANCE,
        variants,
    })
}


/// 将 Gate B 基线写入 JSON。
///
/// # Errors
///
/// 序列化或写文件失败时返回 [`QstsError::Io`]。
pub fn write_gate_b_baseline(assets: &Assets, path: &Path) -> Result<GateBBaseline, QstsError> {
    let baseline = build_gate_b_baseline(assets)?;
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|error| QstsError::Io {
            message: format!("创建 {} 失败：{error}", parent.display()),
        })?;
    }
    let bytes = serde_json::to_vec_pretty(&baseline).map_err(|error| QstsError::Io {
        message: format!("序列化 Gate B 基线失败：{error}"),
    })?;
    fs::write(path, bytes).map_err(|error| QstsError::Io {
        message: format!("写入 {} 失败：{error}", path.display()),
    })?;
    Ok(baseline)
}


fn apply_phase_perturbation(frame: &DataFrame, perturbation: &PhasePerturbation) -> Result<DataFrame, QstsError> {
    if !(1..=3).contains(&perturbation.phase) {
        return Err(QstsError::AssetInvalid {
            message: format!("扰动相 {} 不在 1..=3", perturbation.phase),
        });
    }
    if !perturbation.factor.is_finite() || perturbation.factor <= 0.0 {
        return Err(QstsError::AssetInvalid {
            message: "扰动倍率必须为正有限值".into(),
        });
    }
    let names = frame.column("name").map_err(|error| QstsError::AssetInvalid {
        message: format!("current_source 缺少 name：{error}"),
    })?;
    let names = names.str().map_err(|error| QstsError::AssetInvalid {
        message: format!("current_source.name 不是字符串：{error}"),
    })?;
    let phase = perturbation.phase.to_string();
    let mut matched = false;
    let i_magnitude = scale_list_column_if(frame, "i_magnitude", perturbation.factor, |row| {
        let matches_network = names
            .get(row)
            .is_some_and(|name| name.starts_with(&format!("{}/", perturbation.network)));
        let matches_phase = list_strings_column(frame, "terminal_map", row)
            .is_ok_and(|terminals| terminals.iter().any(|terminal| terminal == &phase));
        let hit = matches_network && matches_phase;
        matched |= hit;
        hit
    })?;
    if !matched {
        return Err(QstsError::AssetInvalid {
            message: format!(
                "扰动未匹配到 {} 相 {} 的电流源",
                perturbation.network, perturbation.phase
            ),
        });
    }
    replace_column(frame, "i_magnitude", i_magnitude)
}


fn tick_baseline(assets: &VariantAssets, tick: u64, result: &PowerFlowResult) -> Result<TickBaseline, QstsError> {
    let electrical = result.summary.electrical.as_ref().ok_or_else(|| QstsError::AssetInvalid {
        message: format!("tick {tick} 未返回包含损耗的电气报告"),
    })?;
    let p_loss = electrical.p_loss;
    let q_loss = electrical.q_loss;
    if !p_loss.is_finite() || !q_loss.is_finite() {
        return Err(QstsError::AssetInvalid {
            message: format!("tick {tick} 损耗非有限：P={p_loss}, Q={q_loss}"),
        });
    }
    let bases = bus_voltage_bases(&assets.monolithic.bus)?;
    let (min_v, max_v) = voltage_range_pu(&result.bus_phase, &bases)?;
    let source_count = source_count(&result.source_flow)?;
    let mut pcc = BTreeMap::new();
    for microgrid in &assets.scenario.microgrids {
        if !assets.partition.contains_key(&microgrid.id) {
            continue;
        }
        let line = format!("dn/interface_{}", microgrid.id);
        pcc.insert(microgrid.id.clone(), pcc_baseline(&result.branch_flow, &line)?);
    }
    Ok(TickBaseline {
        tick,
        p_loss_w: p_loss,
        q_loss_var: q_loss,
        min_v_pu: min_v,
        max_v_pu: max_v,
        source_count,
        pcc,
    })
}


fn bus_voltage_bases(bus: &DataFrame) -> Result<BTreeMap<String, f64>, QstsError> {
    let ids = bus.column("id").map_err(|error| QstsError::AssetInvalid {
        message: format!("bus 缺少 id：{error}"),
    })?;
    let ids = ids.str().map_err(|error| QstsError::AssetInvalid {
        message: format!("bus.id 不是字符串：{error}"),
    })?;
    let bases = bus.column("voltage_base_v").map_err(|error| QstsError::AssetInvalid {
        message: format!("bus 缺少 voltage_base_v：{error}"),
    })?;
    let bases = bases.f64().map_err(|error| QstsError::AssetInvalid {
        message: format!("bus.voltage_base_v 不是浮点：{error}"),
    })?;
    let mut out = BTreeMap::new();
    for row in 0..bus.height() {
        let (Some(id), Some(base)) = (ids.get(row), bases.get(row)) else {
            continue;
        };
        if base.is_finite() && base > 0.0 {
            out.insert(id.to_owned(), base);
        }
    }
    Ok(out)
}


fn voltage_range_pu(bus_phase: &DataFrame, bases: &BTreeMap<String, f64>) -> Result<(f64, f64), QstsError> {
    let buses = bus_phase.column("bus").map_err(|error| QstsError::AssetInvalid {
        message: format!("bus_phase 缺少 bus：{error}"),
    })?;
    let buses = buses.str().map_err(|error| QstsError::AssetInvalid {
        message: format!("bus_phase.bus 不是字符串：{error}"),
    })?;
    let magnitudes = bus_phase
        .column("v_mag")
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("bus_phase 缺少 v_mag：{error}"),
        })?
        .f64()
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("bus_phase.v_mag 不是浮点：{error}"),
        })?;
    let mut min = f64::INFINITY;
    let mut max = f64::NEG_INFINITY;
    for row in 0..bus_phase.height() {
        let (Some(bus), Some(magnitude)) = (buses.get(row), magnitudes.get(row)) else {
            continue;
        };
        let Some(base) = bases.get(bus) else {
            continue;
        };
        let pu = magnitude / base;
        if !pu.is_finite() {
            return Err(QstsError::AssetInvalid {
                message: format!("tick 电压非有限：{bus}={magnitude}"),
            });
        }
        min = min.min(pu);
        max = max.max(pu);
    }
    if !min.is_finite() || !max.is_finite() {
        return Err(QstsError::AssetInvalid {
            message: "bus_phase 没有可折算电压".into(),
        });
    }
    Ok((min, max))
}


fn source_count(source_flow: &DataFrame) -> Result<usize, QstsError> {
    let sources = source_flow
        .column("source")
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("source_flow 缺少 source：{error}"),
        })?
        .str()
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("source_flow.source 不是字符串：{error}"),
        })?;
    let mut unique = BTreeSet::new();
    for row in 0..sources.len() {
        if let Some(name) = sources.get(row) {
            unique.insert(name.to_owned());
        }
    }
    Ok(unique.len())
}


fn pcc_baseline(branch_flow: &DataFrame, element: &str) -> Result<PccBaseline, QstsError> {
    let elements = branch_flow
        .column("element")
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow 缺少 element：{error}"),
        })?
        .str()
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow.element 不是字符串：{error}"),
        })?;
    let phases = branch_flow
        .column("phase_from")
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow 缺少 phase_from：{error}"),
        })?
        .str()
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow.phase_from 不是字符串：{error}"),
        })?;
    let p_from = branch_flow
        .column("p_from")
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow 缺少 p_from：{error}"),
        })?
        .f64()
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow.p_from 不是浮点：{error}"),
        })?;
    let q_from = branch_flow
        .column("q_from")
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow 缺少 q_from：{error}"),
        })?
        .f64()
        .map_err(|error| QstsError::AssetInvalid {
            message: format!("branch_flow.q_from 不是浮点：{error}"),
        })?;
    let mut p_import_w = [0.0; 3];
    let mut q_import_var = [0.0; 3];
    let mut found = [false; 3];
    for row in 0..branch_flow.height() {
        if elements.get(row) != Some(element) {
            continue;
        }
        let Some(phase) = phases.get(row).and_then(|phase| phase.parse::<usize>().ok()) else {
            continue;
        };
        if !(1..=3).contains(&phase) {
            continue;
        }
        let (Some(p), Some(q)) = (p_from.get(row), q_from.get(row)) else {
            continue;
        };
        p_import_w[phase - 1] = p;
        q_import_var[phase - 1] = q;
        found[phase - 1] = true;
    }
    if found.iter().any(|found| !found) {
        return Err(QstsError::AssetInvalid {
            message: format!("branch_flow 缺少接口 {element} 的三相功率"),
        });
    }
    Ok(PccBaseline {
        p_import_w,
        q_import_var,
    })
}
