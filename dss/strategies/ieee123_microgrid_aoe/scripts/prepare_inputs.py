"""冻结来源和场景；只在显式调用时重建案例输入，不修改来源 bundle。"""

import hashlib
import json
import math
import re
import shutil
from pathlib import Path
from build_aoe_control import build as build_aoe_control

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT.parents[1] / "rssbundle/Examples/Microgrid/GridFormingInverter/GFM_IEEE123/Run_IEEE123Bus_GFMDaily.rssbundle"
SOURCE = BUNDLE / "dss/IEEETestCases/123Bus"
DEFAULT_LOAD = [0.677, 0.6256, 0.6087, 0.5833, 0.58028, 0.6025, 0.657, 0.7477,
                0.832, 0.88, 0.94, 0.989, 0.985, 0.98, 0.9898, 0.999,
                1.0, 0.958, 0.936, 0.913, 0.876, 0.876, 0.828, 0.756]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tariff(hour, name):
    if name == "flat":
        return 0.65
    if name == "shifted":
        hour = (hour - 3) % 24
    return 0.30 if hour < 7 or hour >= 22 else 0.90 if hour < 10 else 0.60 if hour < 17 else 1.20


def load_at(minute, name):
    hour = minute / 60
    shift = 3 if name == "shifted_unbalanced" else 0
    x = (hour - shift) % 24
    i = int(x)
    factor = DEFAULT_LOAD[i] * (1 - x + i) + DEFAULT_LOAD[(i + 1) % 24] * (x - i)
    phases = [1.0, 1.0, 1.0]
    if name == "high":
        factor *= 1.45
    elif name == "shifted_unbalanced":
        phases = [1.25, 0.75, 1.15]
    return factor, phases


def build_scenario(price, load, pv, disturbance=None):
    name = f"{price}__{load}" if disturbance is None else disturbance
    forecast, actual = [], []
    for minute in range(1440):
        factor, phases = load_at(minute, load)
        available = 800 * pv[minute]
        if disturbance == "island_load_surge" and 11 * 60 <= minute < 13 * 60:
            # 集中增加可中断工业支路，避免把关键负荷也同时放大而混淆研究目标。
            phases[0] *= 7.0
            if 12 * 60 <= minute < 12 * 60 + 30:
                phases[1] *= 12.0
            available *= 0.10
        if disturbance == "island_cloud" and 12 * 60 <= minute < 13 * 60:
            available *= 0.02
        if disturbance == "grid_forecast_error" and 17 * 60 <= minute < 19 * 60:
            factor *= 0.40
            available = min(800, available * 1.5 + 200)
        actual.append({"minute": minute, "load_factor": factor, "phase_factor": phases,
                       "pv_available_kw": available, "tariff": tariff(minute / 60, price),
                       "grid_available": not 600 <= minute < 960})
    # 日前仅使用正常预测；压力扰动不泄漏到优化器。
    for slot in range(96):
        minute = slot * 15
        samples = [load_at(m, load) for m in range(minute, minute + 15)]
        loads = [sum(base * f * ph[k] for f, ph in samples) / 15 for k, base in enumerate([140, 80, 100])]
        forecast.append({"duration_h": 0.25, "grid_connected": not 40 <= slot < 64,
                         "load_kw": loads, "pv_available_kw": 800 * sum(pv[minute:minute + 15]) / 15,
                         "tariff": tariff(minute / 60, price)})
    return {"schema_version": 2, "name": name,
            "role": "development_stress" if disturbance=="island_load_surge" else "validation" if price == "shifted" or disturbance else "development",
            "step_s": 60, "revision": 2 if disturbance=="island_load_surge" else 1, "forecast": forecast, "actual": actual,
            "battery": {"power_kw": 800, "energy_kwh": 6000, "eta_charge": 0.9,
                        "eta_discharge": 0.9, "soc_min": 0.2, "soc_max": 1.0,
                        "soc_initial": 0.6, "soc_terminal": 0.6}}


def main():
    source_out, templates, scenarios = ROOT / "source", ROOT / "templates", ROOT / "scenarios"
    for directory in [source_out, templates, scenarios]:
        directory.mkdir(exist_ok=True)
    identity = []
    for original in sorted(SOURCE.iterdir()):
        if original.is_file():
            target = source_out / original.name
            shutil.copyfile(original, target)
            identity.append({"path": str(original.relative_to(BUNDLE)), "sha256": digest(original),
                             "copied_to": str(target.relative_to(ROOT))})
    # IEEE123目录中的线路参数文件是转发入口，必须保留其上一级依赖。
    original = SOURCE.parent / "IEEELineCodes.DSS"
    target = ROOT / "IEEELineCodes.DSS"
    shutil.copyfile(original, target)
    identity.append({"path": str(original.relative_to(BUNDLE)), "sha256": digest(original),
                     "copied_to": str(target.relative_to(ROOT))})
    declaration = """! IEEE123 光储微网的派生声明；原始来源逐字节保存在 source。
Redirect ../source/IEEE123Master.dss
New Transformer.TSto1 phases=3 windings=2 buses=(StoBus 101) conns=(delta wye) kvs=(0.48 4.16) kvas=(1000 1000) taps='1 1' XHL=0.5
New Transformer.TPV1 phases=3 windings=2 buses=(PVBus 108) conns=(delta wye) kvs=(0.48 4.16) kvas=(1000 1000) taps='1 1' XHL=0.5
New Storage.mystorage phases=3 conn=delta bus1=StoBus kV=0.48 kva=800 kWrated=800 kWhrated=6000 %stored=60 %reserve=20
~ %EffCharge=90 %EffDischarge=90 %IdlingkW=1 %R=50 %X=0 State={state} ControlMode={mode}
New PVSystem.myPV phases=3 conn=delta bus1=PVBus kV=0.48 kva=800 pmpp=800
{opening}
Set VoltageBases=[4.16,0.48]
CalcVoltageBases
Solve Mode=Snapshot Number=1 ControlMode=Off
"""
    for mode, state, opening in [("GFL", "IDLING", ""), ("GFM", "DISCHARGING", "Open Line.sw5 terminal=1")]:
        (templates / f"{mode.lower()}.dss").write_text(declaration.format(mode=mode, state=state, opening=opening))
    raw = (SOURCE / "PVShape.dss").read_text()
    values = re.search(r"mult=\[([^\]]+)\]", raw, re.I).group(1)
    pv = [float(x) for x in values.split()]
    assert len(pv) == 1440
    catalog = []
    for price in ["tou", "flat", "shifted"]:
        for load in ["normal", "high", "shifted_unbalanced"]:
            scenario = build_scenario(price, load, pv)
            path = scenarios / f"{scenario['name']}.json"
            path.write_text(json.dumps(scenario, ensure_ascii=False, separators=(",", ":")) + "\n")
            catalog.append({"name": scenario["name"], "role": scenario["role"], "path": str(path.relative_to(ROOT)), "sha256": digest(path)})
    for disturbance in ["island_load_surge", "island_cloud", "grid_forecast_error"]:
        scenario = build_scenario("tou", "normal", pv, disturbance)
        path = scenarios / f"{scenario['name']}.json"
        path.write_text(json.dumps(scenario, ensure_ascii=False, separators=(",", ":")) + "\n")
        catalog.append({"name": scenario["name"], "role": scenario["role"], "path": str(path.relative_to(ROOT)), "sha256": digest(path)})
    (ROOT / "source-lock.json").write_text(json.dumps({"bundle": str(BUNDLE.relative_to(ROOT.parents[1])),
        "bundle_manifest_sha256": digest(BUNDLE / "manifest.json"), "files": identity,
        "changes": ["不执行来源的日时序脚本，使用派生单快照声明", "光储日曲线由场景显式提供",
                    "初始SOC改为60%，其余设备额定值保留", "负荷控制复用L107和L104端口，不改变线路阻抗"]}, ensure_ascii=False, indent=2) + "\n")
    (ROOT / "scenarios.json").write_text(json.dumps({"schema_version": 2, "frozen_before_full_run": True,
        "scenarios": catalog}, ensure_ascii=False, indent=2) + "\n")
    build_aoe_control()
    print(f"已冻结 {len(identity)} 个来源文件、{len(catalog)} 个场景。")


if __name__ == "__main__":
    main()
