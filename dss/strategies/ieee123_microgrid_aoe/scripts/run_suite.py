"""逐场景运行同一控制程序，保存日志、原始轨迹和失败记录。"""

import argparse
import concurrent.futures
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_one(binary, case_root, record, policy, output):
    destination = output / record["name"] / policy
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise ValueError(f"拒绝覆盖已有实验：{destination}")
    log_path = destination.parent / f"{policy}.log"
    command = [str(binary), str(case_root), str(case_root / record["path"]), policy, str(destination)]
    environment = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", RAYON_NUM_THREADS="1")
    started = time.monotonic()
    with log_path.open("w") as log:
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=environment)
    record_out = {"scenario": record["name"], "role": record["role"], "policy": policy,
                  "input_sha256": record["sha256"], "returncode": result.returncode,
                  "wall_seconds": time.monotonic() - started, "command": command,
                  "log": str(log_path.relative_to(output))}
    if result.returncode:
        destination.mkdir(exist_ok=True)
        (destination / "failure.json").write_text(json.dumps(record_out, ensure_ascii=False, indent=2) + "\n")
    # 无损压缩全母线相电压，分钟摘要和AOE审计保持直接可读。
    voltage = destination / "voltages.csv"
    if voltage.exists():
        with voltage.open("rb") as source, gzip.GzipFile(filename=str(voltage) + ".gz", mode="wb", mtime=0) as target:
            shutil.copyfileobj(source, target)
        voltage.unlink()
    passes = destination / "control-passes.ndjson"
    if passes.exists():
        with passes.open("rb") as source, gzip.GzipFile(filename=str(passes) + ".gz", mode="wb", mtime=0) as target:
            shutil.copyfileobj(source, target)
        passes.unlink()
    print(f"{record['name']} {policy}: exit={result.returncode}, {record_out['wall_seconds']:.1f}s", flush=True)
    return record_out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--scenario", action="append")
    parser.add_argument("--policy", action="append", choices=["optimized", "rule"])
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    args.output.mkdir(parents=True, exist_ok=True)
    frozen = args.output.resolve() / "_inputs"
    frozen.mkdir(exist_ok=False)
    case_root = frozen / "case"
    case_root.mkdir()
    for name in ["source", "templates", "aoes", "scenarios"]:
        shutil.copytree(ROOT / name, case_root / name)
    for name in ["IEEELineCodes.DSS", "points.json", "source-lock.json", "scenarios.json"]:
        shutil.copyfile(ROOT / name, case_root / name)
    frozen_binary = frozen / "ieee123_microgrid_aoe"
    shutil.copy2(binary, frozen_binary)
    binary = frozen_binary
    repo = ROOT.parents[3]
    runner = repo / "psa/examples/ieee123_microgrid_aoe.rs"
    if runner.exists():
        shutil.copy2(runner, frozen / runner.name)
        shutil.copytree(runner.parent / "ieee123_microgrid", frozen / "runner-modules")
    # 冻结控制和物理内核的实际源码，工作树中的物理改动不能只用HEAD替代。
    for name in ["eig-aoe/src", "eig-expr/src", "psa/src"]:
        source = repo / name
        target = frozen / "core-source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, target)
        else:
            shutil.copy2(source, target)
    for name in ["Cargo.toml", "Cargo.lock", "psa/Cargo.toml", "eig-aoe/Cargo.toml", "eig-expr/Cargo.toml",
                 "eig-domain/Cargo.toml", "eig-db/Cargo.toml"]:
        target = frozen / "core-source" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo / name, target)
    (frozen / "build-identity.json").write_text(json.dumps({
        "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip(),
        "rustc": subprocess.check_output(["rustc", "+1.99.0", "--version"], cwd=repo, text=True).strip(),
        "features": ["aoe-strategy", "tsa", "mumps"], "default_features": False,
        "note": "运行器、案例与本次求解核心源码单独冻结；基础仓库还存在未提交工作，不能只用HEAD替代源码身份。",
    }, ensure_ascii=False, indent=2) + "\n")
    hashes = {str(p.relative_to(frozen)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in frozen.rglob("*") if p.is_file()}
    (frozen / "identity.json").write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n")
    catalog = json.loads((case_root / "scenarios.json").read_text())
    selected = [s for s in catalog["scenarios"] if not args.scenario or s["name"] in args.scenario]
    if not selected:
        raise ValueError("没有匹配的场景")
    for s in selected:
        if hashlib.sha256((case_root / s["path"]).read_bytes()).hexdigest() != s["sha256"]:
            raise ValueError(f"场景哈希不符：{s['name']}")
    jobs = [(s, p) for s in selected for p in (args.policy or ["optimized", "rule"])]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_one, binary, case_root, s, p, args.output) for s, p in jobs]
        records = [future.result() for future in concurrent.futures.as_completed(futures)]
    identity = {"binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(), "records": sorted(records, key=lambda s: (s["scenario"], s["policy"]))}
    (args.output / "execution.json").write_text(json.dumps(identity, ensure_ascii=False, indent=2) + "\n")
    if any(r["returncode"] for r in records):
        raise SystemExit("存在失败场景；已保留轨迹与失败日志，不能把本轮记为全部通过。")


if __name__ == "__main__":
    main()
