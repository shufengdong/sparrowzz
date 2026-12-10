"""依次运行三个独立案例，保留各自日志和验收结果。"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from common import sha256

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
CASES = [
    ("ieee123_restoration_aoe", "scripts/run.py", "verification.json"),
    ("decc_admm_aoe", "run.py", "acceptance.json"),
    ("ieee33_stochastic_aoe", "run.py", "verification.json"),
]


def run(binary, output):
    binary, output = binary.resolve(), output.resolve()
    if not binary.is_file():
        raise ValueError(f"缺少AOE可执行文件：{binary}")
    if output.exists() and any(output.iterdir()):
        raise ValueError("总结果目录非空，拒绝覆盖")
    output.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    available = Path("/tmp/ieee123-oracle-deps")
    if available.is_dir():
        environment["PYTHONPATH"] = str(available) + os.pathsep + environment.get("PYTHONPATH", "")
    report = {"passed": False, "binary_sha256": sha256(binary), "cases": {}}
    for name, entry, artifact in CASES:
        destination = output / name
        command = [sys.executable, str(HERE.parent / name / entry), "--aoe-bin", str(binary), "--output", str(destination)]
        print(f"运行：{name}", flush=True)
        with (output / f"{name}.log").open("w") as log:
            completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=environment, cwd=PROJECT)
        if completed.returncode:
            report["cases"][name] = {"passed": False, "returncode": completed.returncode}
            (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
            raise RuntimeError(f"{name}运行失败，详见{output / (name + '.log')}")
        validation = json.loads((destination / artifact).read_text())
        if validation.get("passed") is not True:
            raise RuntimeError(f"{name}没有明确通过独立验收")
        report["cases"][name] = validation
        (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    report["passed"] = True
    (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"三个独立案例验收通过：{output / 'summary.json'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aoe-bin", type=Path, default=PROJECT / "target/psa-full-regression-cache-20261204/release/examples/paper_aoe_bridge")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    run(arguments.aoe_bin, arguments.output)
