"""记录案例文件闭包；冻结二进制留在本地，仓库通过源码及哈希复现。"""

import hashlib
import json
import argparse
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[3]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", default="results/v3")
    args=parser.parse_args()
    validation=json.loads((ROOT/args.results/"validation.json").read_text())
    if not validation["passed"] or len(validation["records"])!=24:
        raise ValueError("正式验证未完成，不能生成完成状态清单")
    migration=json.loads((ROOT/args.results/"strategy-migration.json").read_text())
    if not migration["passed"] or len(migration["records"])!=24:
        raise ValueError("通用驱动迁移未全部通过，不能生成完成状态清单")
    files=[]
    local_binaries=[]
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path==ROOT/"manifest.json" or "__pycache__" in path.parts:
            continue
        item={"path":str(path.relative_to(ROOT)),"sha256":sha(path),"bytes":path.stat().st_size}
        if path.name=="ieee123_microgrid_aoe" and "_inputs" in path.parts:
            local_binaries.append(item)
        else:files.append(item)
    source=[REPO/"psa/examples/ieee123_microgrid_aoe.rs",*sorted((REPO/"psa/examples/ieee123_microgrid").glob("*.rs")),
            REPO/"psa/src/dsa/pf/time_series/aoe_snapshot.rs",REPO/"psa/src/dsa/pf/time_series/step_transaction.rs"]
    package={"schema":"ieee123.microgrid.aoe.teaching-case","schema_version":3,
        "case_id":"ieee123_microgrid_aoe","status":"validated_with_documented_model_limits",
        "control_models":[{"path":"aoes/grid.csv","id":70001,"mode":"grid"},
                          {"path":"aoes/island.csv","id":70002,"mode":"island"}],
        "adapter":"PSA公开AoeSnapshotDriver及原生设备适配器；非psa.aoe.strategy.bundle",
        "strategy_location":"双AOE CSV；初始化/提案/反馈/提交四阶段",
        "economic_solver":"SyncAoe的MILP动作调用HiGHS；96时段、1152变量",
        "current_results":args.results,
        "runner_source":[{"path":str(p.relative_to(REPO)),"sha256":sha(p)} for p in source],
        "validation":{"scenarios":12,"policies":2,"complete_days":24,"accepted_minute_steps":34560,
                      "per_phase_no_export":True,"per_phase_storage_capacity":True,"critical_loads_energized":True,
                      "soc_constraints":True,"universal_economic_superiority":False,"voltage_quality_guaranteed":False},
        "model_limits":{"gfm":"psa_gfm_approx_v1","numerical_parity":False,"frequency_dynamics":False,
                        "pv_branch_powers_are_not_conductor_powers":True,"recovery_hold":"five qualifying minute samples"},
        "files":files,"local_frozen_executables_excluded_from_git":local_binaries}
    (ROOT/"manifest.json").write_text(json.dumps(package,ensure_ascii=False,indent=2)+"\n")
    print(f"案例清单已生成：{len(files)}个文件，{len(local_binaries)}份本地冻结可执行文件。")


if __name__=="__main__":main()
