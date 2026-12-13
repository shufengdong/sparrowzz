"""批量启动三个原生tensoreval案例，再执行独立验收；不参与案例控制。"""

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
    ("ieee123_restoration_aoe", "scripts/run.py", "scripts/verify_native.py", ("--output",), "verification_native.json"),
    ("decc_admm_aoe", "run.py", "verify_native.py", (), "acceptance-native.json"),
    ("ieee33_stochastic_aoe", "run.py", "verify_native.py", (), "verification_native.json"),
]


def run(binary, output):
    binary, output = binary.resolve(), output.resolve()
    if not binary.is_file():
        raise ValueError(f"缺少tensoreval可执行文件：{binary}")
    if output.exists() and any(output.iterdir()):
        raise ValueError("总结果目录非空，拒绝覆盖")
    output.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    available = Path("/tmp/ieee123-oracle-deps")
    if available.is_dir():
        environment["PYTHONPATH"] = str(available) + os.pathsep + environment.get("PYTHONPATH", "")
    report = {"passed": False, "binary_sha256": sha256(binary), "cases": {}}
    for name, entry, verifier, verifier_options, artifact in CASES:
        destination = output / name
        command = [sys.executable, str(HERE.parent / name / entry), "--tensoreval-bin", str(binary), "--output", str(destination)]
        print(f"运行：{name}", flush=True)
        with (output / f"{name}.log").open("w") as log:
            completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=environment, cwd=PROJECT)
        if completed.returncode:
            report["cases"][name] = {"passed": False, "returncode": completed.returncode}
            (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
            raise RuntimeError(f"{name}运行失败，详见{output / (name + '.log')}")
        with (output / f"{name}-verification.log").open("w") as log:
            completed = subprocess.run([sys.executable, str(HERE.parent / name / verifier), *verifier_options, str(destination)],
                                       stdout=log, stderr=subprocess.STDOUT, env=environment, cwd=PROJECT)
        if completed.returncode:
            raise RuntimeError(f"{name}独立验收失败，详见{output / (name + '-verification.log')}")
        validation = json.loads((destination / artifact).read_text())
        if validation.get("passed") is not True:
            raise RuntimeError(f"{name}没有明确通过独立验收")
        if validation.get("formal") is False:
            raise RuntimeError(f"{name}只有探测身份，不能记为正式通过")
        report["cases"][name] = validation
        (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    report["passed"] = True
    (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"三个独立案例验收通过：{output / 'summary.json'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tensoreval-bin", type=Path, default=PROJECT / "target/psa-full-regression-cache-20261204/release/tensoreval")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    run(arguments.tensoreval_bin, arguments.output)
