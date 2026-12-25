"""离线锁定 PYPOWER case118 和官方双时间轴，准备 TSA＋DSA 公共输入。"""
import argparse
import os
import hashlib
import inspect
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from importlib.metadata import distribution, version

import numpy as np


def neutral(value):
    """保留有限数值与方向明确的无穷边界，拒绝 NaN。"""
    if isinstance(value, np.ndarray):
        return neutral(value.tolist())
    if isinstance(value, list):
        return [neutral(item) for item in value]
    if isinstance(value, (float, np.floating)):
        if math.isnan(value):
            raise ValueError("模型包含 NaN")
        return ("Infinity" if value > 0 else "-Infinity") if math.isinf(value) else float(value)
    return value


def build_transmission_inputs(case, profiles, ticks):
    """原始矩阵逐元素导出，曲线仍按原母线行号循环绑定九列。"""
    profiles = np.asarray(profiles, dtype=float)
    if type(ticks) is not int or not 1 <= ticks <= 288 or profiles.shape != (288, 9):
        raise ValueError("研究需要 288×9 曲线和 1..288 个 tick")
    if not np.isfinite(profiles).all() or (profiles < 0).any():
        raise ValueError("负荷曲线必须非负且有限")
    data = dict(base_mva=float(case["baseMVA"]), bus=neutral(case["bus"]), gen=neutral(case["gen"]),
                branch=neutral(case["branch"]), gencost=neutral(case["gencost"]),
                gen_ids=[f"gen:{i}" for i in range(len(case["gen"]))],
                branch_ids=[f"branch:{i}" for i in range(len(case["branch"]))])
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    data["source_sha256"] = hashlib.sha256(raw).hexdigest()
    bindings = []
    for index, row in enumerate(case["bus"]):
        if not math.isfinite(row[0]) or row[0] != int(row[0]):
            raise ValueError("外部母线编号必须为整数")
        p = float(row[2]) * profiles[:ticks, index % 9]
        for field, values in [("pd_mw", p), ("qd_mvar", p * math.tan(math.acos(.85)))]:
            bindings.append(dict(object_kind="bus", object_id=str(int(row[0])), field=field,
                                 mode="Absolute", values=values.tolist()))
    return data, dict(grid=dict(start_ns=0, step_ns=300_000_000_000, ticks=ticks), profiles=bindings,
                      events=[], mode={"PeriodicOpf": {"stride_ticks": 3}})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--official", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--ticks", type=int, default=288)
    args = parser.parse_args()
    old = Path(os.environ["EIG_RS_ROOT"]).resolve() / "psa-helics/examples/td_pypower"
    sys.path.insert(0, str(old))
    from prepare_official import verify_files
    from transmission import sample_profiles
    from pypower.case118 import case118
    from scipy.io import loadmat
    official = args.official.resolve()
    lock = verify_files(official)
    case = case118()
    data, scenario = build_transmission_inputs(case, sample_profiles(loadmat(official / "normalized_load_data_1min_ORIGINAL.mat")["my_data"]), args.ticks)
    if sum(row[0] == 118 for row in data["bus"]) != 1:
        raise ValueError("主网必须包含唯一母线 118")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    subprocess.run([sys.executable, str(old / "prepare_ieee123_assets.py"), "--official-data",
                    str(official / "normalized_load_data_1min_ORIGINAL.mat"), "--official-model",
                    str(official / "1a_IEEE_123_feeder.glm"), "--tick-count", str(args.ticks),
                    "--out", str(out / "feeder-prepared")], check=True)
    source = Path(inspect.getsourcefile(case118))
    provenance = dict(schema="psa.td.prepared/1", official=lock, python=sys.version,
                      versions={name: version(name) for name in ("pypower", "numpy", "scipy", "OpenDSSDirect.py")},
                      case118_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                      transmission_source_sha256=data["source_sha256"], ticks=args.ticks)
    for name, value in [("transmission.json", data), ("transmission-scenario.json", scenario), ("provenance.json", provenance)]:
        (out / name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    for name in ("LICENSE", "NOTICE"):
        shutil.copyfile(official / name, out / ("official-" + name))
    pypower = distribution("pypower")
    license_dir = pypower.locate_file(f"pypower-{pypower.version}.dist-info/licenses")
    for name in ("LICENSE", "AUTHORS"):
        shutil.copyfile(license_dir / name, out / ("PYPOWER-" + name))
    print(json.dumps(dict(prepared=str(out), ticks=args.ticks, case_source=data["source_sha256"])))


if __name__ == "__main__":
    main()
