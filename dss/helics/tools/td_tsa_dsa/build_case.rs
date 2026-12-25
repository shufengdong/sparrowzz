//! 把锁定的 PYPOWER 主网和既有 IEEE123 派生表转换成可重定位主配案例。
use std::{path::PathBuf,fs};
use polars_core::prelude::*;
use psa::{td::{*,io::*},tsa::*};
use psa_helics::qsts::assets::td_feeder::load_td_feeder_assets;

struct Args {
    prepared:PathBuf,
    assets:PathBuf,
    source:PathBuf,
    package:PathBuf,
    out:PathBuf,
    pf_only:bool,
}
pub fn build_case(prepared:PathBuf, assets:PathBuf, source:PathBuf, package:PathBuf, out:PathBuf, pf_only:bool)->Result<(),Box<dyn std::error::Error>> {
    let args=Args{prepared,assets,source,package,out,pf_only};let case=TransmissionCase::from_data(serde_json::from_slice(&fs::read(args.prepared.join("transmission.json"))?)?)?;
    let mut transmission:TransmissionScenario=serde_json::from_slice(&fs::read(args.prepared.join("transmission-scenario.json"))?)?;
    if args.pf_only {transmission.mode=StudyMode::PfOnly;}
    let legacy=load_td_feeder_assets(&args.assets)?;
    if legacy.variants.len()!=1 || legacy.manifest.scenario.microgrids.len()!=1 || transmission.grid.tick_count()!=legacy.manifest.scenario.tick_count as usize {return Err("主配准备需要唯一馈线且时间轴一致".into());}
    let grid=&legacy.manifest.scenario.microgrids[0];let mut tables=legacy.variants.values().next().ok_or("缺少馈线表")?.clone();
    let bus=case.data().bus.iter().find(|b|b[0]==118.).ok_or("主网缺少母线 118")?;
    let boundary_bus=format!("{}/{}",grid.id,grid.microgrid_bus);
    let ids=tables.bus.column("id")?.str()?;let rows=(0..ids.len()).filter(|&i|ids.get(i).is_some_and(|v|v.eq_ignore_ascii_case(&boundary_bus))).collect::<Vec<_>>();
    if rows.len()!=1 {return Err("馈线高压边界母线必须唯一".into());}
    let mut bases=if let Ok(c)=tables.bus.column("voltage_base_v") {let values=c.f64()?;(0..tables.bus.height()).map(|i|values.get(i)).collect::<Vec<_>>()}else{vec![None;tables.bus.height()]};
    // 高压额定值来自派生案例的子站声明，显式写入公共边界母线。
    let winding_high_kv=138.;if (bus[9]-winding_high_kv).abs()>1e-9 {return Err("母线118基准与已声明138kV子站不符".into());}
    bases[rows[0]]=Some(winding_high_kv*1000./3f64.sqrt());tables.bus.with_column(Column::new("voltage_base_v".into(),bases))?;
    let link=TdLink{pcc_id:grid.id.clone(),network_id:grid.id.clone(),transmission_bus:118,distribution_bus:boundary_bus,distribution_base_kv:winding_high_kv,load_scale:15.,zb_r_ohm:grid.interface_zb_r,zb_x_ohm:grid.interface_zb_x,initial_vm_scale:1.043,initial_va_deg:0.};
    let mut profiles=Vec::new();let names=tables.load.column("name")?.str()?;let selected=tables.load.column("qsts_profile_enabled").ok().map(|c|c.bool()).transpose()?;
    for i in 0..tables.load.height() {if selected.is_none_or(|f|f.get(i)==Some(true)) {profiles.push(TdFeederProfile{network_id:grid.id.clone(),object_kind:"load".into(),object_id:names.get(i).ok_or("负荷名为空")?.into(),values:grid.load_multiplier.clone()});}}
    if tables.current_source.height()>0 {let names=tables.current_source.column("name")?.str()?;for i in 0..names.len() {profiles.push(TdFeederProfile{network_id:grid.id.clone(),object_kind:"current_source".into(),object_id:names.get(i).ok_or("电流源名为空")?.into(),values:grid.current_multiplier.clone()});}}
    let scenario=TdScenario{transmission,links:vec![link],feeder_profiles:profiles};let models=vec![TdFeederModel{network_id:grid.id.clone(),tables}];
    let digest=prepare_rspower_package(&args.source,&args.package,if args.pf_only{"pf"}else{"pf_opf"})?;
    let package=RspowerPackage::load(&args.package,&digest)?;let prepared=PreparedTransmissionSolver::prepare(package,SolverCapabilities{opf:!args.pf_only,..Default::default()})?;
    let mut provenance:serde_json::Value=serde_json::from_slice(&fs::read(args.prepared.join("provenance.json"))?)?;
    provenance["feeder_source"]=serde_json::to_value(&legacy.manifest)?;
    for (name,relative) in [("official_license","official-LICENSE"),("official_notice","official-NOTICE")] {provenance[name]=fs::read_to_string(args.prepared.join(relative))?.into();}
    let mut notices = Vec::new();
    for name in ["official-LICENSE", "official-NOTICE", "PYPOWER-LICENSE", "PYPOWER-AUTHORS"] {
        notices.push((name, fs::read(args.prepared.join(name))?));
    }
    notices.push(("OpenDSS-License.txt", fs::read(args.assets.join("License.txt"))?));
    let digest=write_td_case(&args.out,&case,&scenario,&models,&SessionOptions::default(),&args.package,&prepared,provenance)?;
    for (name, bytes) in notices {
        fs::write(args.out.join(name), bytes)?;
    }
    println!("{}",serde_json::json!({"case":args.out,"case_digest":digest,"ticks":scenario.transmission.grid.tick_count()}));Ok(())
}
