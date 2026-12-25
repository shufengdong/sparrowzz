"""批量启动三个原生 tensoreval 案例，检查运行结果；不参与案例控制。"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from common import sha256

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from check_example_outputs import check_outputs

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
CASES = [
    ("ieee123_restoration_aoe", "scripts/run.py", ""),
    ("decc_admm_aoe", "run.py", "frames"),
    ("ieee33_stochastic_aoe", "run.py", ""),
]


def run(binary, output):
    binary, output = binary.resolve(), output.resolve()
    if not binary.is_file():
        raise ValueError(f"缺少tensoreval可执行文件：{binary}")
    if output.exists() and any(output.iterdir()):
        raise ValueError("总结果目录非空，拒绝覆盖")
    output.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    report = {"passed": False, "binary_sha256": sha256(binary), "cases": {}}
    for name, entry, frame_directory in CASES:
        destination = output / name
        command = [sys.executable, str(HERE.parent / name / entry), "--tensoreval-bin", str(binary), "--output", str(destination)]
        print(f"运行：{name}", flush=True)
        with (output / f"{name}.log").open("w") as log:
            completed = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, env=environment, cwd=PROJECT)
        if completed.returncode:
            report["cases"][name] = {"passed": False, "returncode": completed.returncode}
            (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
            raise RuntimeError(f"{name}运行失败，详见{output / (name + '.log')}")
        try:
            validation = check_outputs(destination / frame_directory)
        except (ValueError, OSError) as error:
            report["cases"][name] = {"passed": False, "error": str(error)}
            (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
            raise RuntimeError(f"{name}结果无效：{error}") from error
        report["cases"][name] = validation
        (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    report["passed"] = True
    (output / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(CASES)} 个案例运行及输出检查通过：{output / 'summary.json'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tensoreval-bin", type=Path, default=PROJECT / "target/release/tensoreval")
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    run(arguments.tensoreval_bin, arguments.output)
