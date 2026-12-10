//! 原生PSA快照证据；在仓库根目录运行，输出JSON到标准输出。
//! 本程序直接复用交付物理模块，不读取历史结果、不用请求值冒充实际功率。

#[path = "../../../../../psa/examples/ieee123_microgrid/physics.rs"]
mod physics;

use std::error::Error;
use std::path::Path;
use physics::{PhysicalInput, Physics};

fn main() -> Result<(), Box<dyn Error>> {
    let case_dir = Path::new("sparrowzz/dss/strategies/ieee123_microgrid_aoe");
    let model = Physics::load(&case_dir.join("templates/gfl.dss"), &case_dir.join("templates/gfm.dss"))?;
    let mut cases = Vec::new();
    for (name, grid_connected, pv_kw) in [
        ("低辐照度请求低于原生投入门槛", true, 100.0),
        ("总有功输入仍存在单相倒送", true, 300.0),
        ("孤岛构网储能吸收多余光伏", false, 200.0),
    ] {
        let input = PhysicalInput { grid_connected, load_factor: 1.0, phase_factor: [1.0; 3], pv_kw,
            battery_kw: 0.0, soc: 0.8, normal_on: grid_connected, important_on: grid_connected };
        let result = model.solve(&input)?;
        cases.push(serde_json::json!({"name": name, "input": input, "result": result}));
    }
    let evidence = serde_json::json!({
        "description": "完整IEEE123网络的独立原生Newton精确线路快照，功率为实际求解端口值",
        "units": {"power": "kW", "reactive_power": "kvar", "voltage": "V", "voltage_per_unit": "pu"},
        "phase_order": ["1/A", "2/B", "3/C"],
        "pv_native_thresholds": {"cut_in": 0.2, "cut_out": 0.2, "rating_kva": 800.0,
            "explanation": "两门槛相同；每次独立分钟快照按原生20%投入门槛决定投入，不宣称不同门槛滞环"},
        "power_sign": {"pcc": "97→197为正输入", "storage": "正放电、负充电"},
        "snapshot_semantics": "原生Newton exact，SOC由父运行器唯一积分；快照不计算动态频率，RegControl保留导入tap并冻结自动调档",
        "reproduction": {
            "build_command": "python3 /tmp/ieee123-build-cache/cache-rustc.py -O sparrowzz/dss/strategies/ieee123_microgrid_aoe/experiments/physics_probe.rs -o /tmp/ieee123-build-cache/physics-evidence-probe",
            "run_command": "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /tmp/ieee123-build-cache/physics-evidence-probe > sparrowzz/dss/strategies/ieee123_microgrid_aoe/experiments/physics-probes.json",
            "compiler": "rustc 1.99.0",
            "build_note": "编译命令复用本机已验证的PSA/MUMPS依赖缓存；物理模块源码及模板均保存在仓库"
        },
        "cases": cases
    });
    println!("{}", serde_json::to_string_pretty(&evidence)?);
    Ok(())
}
