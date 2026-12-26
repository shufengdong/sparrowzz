#!/usr/bin/env python3
"""离线迁移运行时负荷曲线；默认只报告，显式 --write 才写入。"""

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import sys


class MigrationError(ValueError):
    """输入不能安全、无损迁移。"""


def safe_path(root, relative):
    root = Path(root).resolve()
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        raise MigrationError(f"文件路径越界：{relative}")
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise MigrationError(f"文件路径越界：{relative}")
    return target


def network_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise MigrationError(f"网络标识非法：{value!r}")
    return value


def window_values(extra, ticks):
    if type(ticks) is not int or ticks <= 0:
        raise MigrationError("tick_count 必须为正整数")
    if not isinstance(extra, dict):
        raise MigrationError("旧额外倍率窗口必须为对象")
    start, end, factor = (extra.get(k) for k in ("start_tick", "end_tick", "factor"))
    if type(start) is not int or type(end) is not int or not 0 <= start <= end < ticks:
        raise MigrationError(f"额外倍率窗口越界：{start}..={end}，tick_count={ticks}")
    if not isinstance(factor, (float, int)) or isinstance(factor, bool) or not math.isfinite(factor) or factor <= 0:
        raise MigrationError("额外倍率必须为正有限数")
    return [float(factor) if start <= tick <= end else 1.0 for tick in range(ticks)]


def unique_rows(rows, prefix=None):
    found = {}
    for row in rows:
        name = row.get("name")
        if not isinstance(name, str) or not name:
            raise MigrationError("load.name 必须为非空字符串")
        if prefix is not None and not name.startswith(prefix + "/"):
            raise MigrationError(f"负荷目标越界：{name} 不归属于 {prefix}")
        if name in found:
            raise MigrationError(f"load.name 重复：{name}")
        if "qsts_profile_enabled" in row and type(row["qsts_profile_enabled"]) is not bool:
            raise MigrationError(f"{name} 的 qsts_profile_enabled 必须为布尔值")
        found[name] = row
    return found


def qsts_profiles(rows, owner, extra, ticks):
    values = window_values(extra, ticks)
    prefix = network_id(owner) + "/"
    owned = unique_rows([row for row in rows if isinstance(row.get("name"), str) and row["name"].startswith(prefix)], owner)
    profiles = {}
    for name, row in owned.items():
        terminals = row.get("terminal_map")
        # 严格复现旧适配器：不增加 WYE、支路数或端子顺序限制。
        if not isinstance(terminals, list) or len(terminals) != 2 or "2" not in terminals or "4" not in terminals:
            continue
        if row.get("qsts_profile_enabled", True) is False:
            if any(value != 1.0 for value in values):
                raise MigrationError(f"无法无损迁移：旧 QSTS 窗口作用于禁用曲线负荷 {name}")
            continue
        profiles[name] = values.copy()
    return profiles


def hierarchical_profiles(rows, buses, extra, ticks):
    values = window_values(extra, ticks)
    owned = unique_rows(rows)
    grounded = {}
    for bus in buses:
        if bus.get("id") in grounded:
            raise MigrationError(f"母线标识重复：{bus.get('id')}")
        grounded[bus.get("id")] = bus.get("grounded")
    profiles = {}
    for name, row in owned.items():
        if str(row.get("configuration", "")).upper() != "WYE":
            continue
        terminals = row.get("terminal_map")
        if not isinstance(terminals, list) or not terminals or terminals[0] != "2":
            continue
        p, q = row.get("p_nom"), row.get("q_nom")
        if not isinstance(p, list) or not p or not isinstance(q, list) or len(p) != len(q):
            raise MigrationError(f"B 相负荷 {name} 的 P/Q 支路数量无效")
        if len(p) != 1:
            continue
        neutral = terminals[1] if len(terminals) > 1 else None
        if len(terminals) > 2:
            raise MigrationError(f"B 相负荷 {name} 必须为单相接地支路")
        if neutral not in (None, "0"):
            bus = row.get("bus")
            if bus not in grounded or not isinstance(grounded[bus], list) or neutral not in grounded[bus]:
                raise MigrationError(f"B 相负荷 {name} 的回流端 {neutral} 未在母线 {bus} 接地")
        if row.get("qsts_profile_enabled", True):
            profiles[name] = values.copy()
    return profiles


def read_rows(path):
    try:
        import pyarrow.parquet as pq
    except ImportError as error:
        raise MigrationError("需要已有 pyarrow 环境；本工具不自动安装依赖") from error
    if not path.is_file():
        raise MigrationError(f"模型表不存在：{path}")
    try:
        return pq.read_table(path).to_pylist()
    except Exception as error:
        raise MigrationError(f"读取 Parquet 失败：{path}：{error}") from error


def validate_profiles(profiles, owned, ticks):
    if not isinstance(profiles, dict):
        raise MigrationError("load_profiles 必须为对象")
    for name, values in profiles.items():
        if name not in owned:
            raise MigrationError(f"负荷目标不存在或越界：{name}")
        if not isinstance(values, list) or len(values) != ticks:
            raise MigrationError(f"负荷 {name} 的曲线长度与 tick_count 不符")
        if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0 for x in values):
            raise MigrationError(f"负荷 {name} 的曲线必须为非负有限数")


def merge_profiles(existing, generated):
    overlap = set(existing) & set(generated)
    if overlap:
        raise MigrationError(f"旧窗口与既有 load_profiles 冲突：{sorted(overlap)}")
    return {**existing, **generated}


def migrate_scenario(scenario, manifest, base, details):
    ticks = scenario["tick_count"]
    if type(ticks) is not int or ticks <= 0:
        raise MigrationError("tick_count 必须为正整数")
    scenario.setdefault("distribution_load_profiles", {})
    if not isinstance(scenario["distribution_load_profiles"], dict):
        raise MigrationError("distribution_load_profiles 必须为对象")
    distribution_found = False
    for variant in manifest["variants"]:
        for network in variant["partition"]:
            if network["id"] == "dn" and scenario["distribution_load_profiles"]:
                distribution_found = True
                tables = [table for table in network["tables"] if table["name"] == "load"]
                if len(tables) != 1:
                    raise MigrationError("配网必须恰有一张 load 表")
                owned = unique_rows(read_rows(safe_path(base, tables[0]["path"])), "dn")
                validate_profiles(scenario["distribution_load_profiles"], owned, ticks)
    if scenario["distribution_load_profiles"] and not distribution_found:
        raise MigrationError("配网负荷目标没有对应分区模型")
    for grid in scenario["microgrids"]:
        owner = network_id(grid["id"])
        extra = grid.pop("phase_b_extra", None)
        grid.setdefault("microgrid_bus", "650")
        grid.setdefault("load_profiles", {})
        candidates = []
        for variant in manifest["variants"]:
            for network in variant["partition"]:
                if network["id"] != owner:
                    continue
                tables = [table for table in network["tables"] if table["name"] == "load"]
                if len(tables) != 1:
                    raise MigrationError(f"网络 {owner} 必须恰有一张 load 表")
                rows = read_rows(safe_path(base, tables[0]["path"]))
                owned = unique_rows(rows, owner)
                validate_profiles(grid["load_profiles"], owned, ticks)
                candidates.append(qsts_profiles(rows, owner, extra, ticks) if extra is not None else {})
                monolithic = variant.get("monolithic")
                if monolithic is not None and extra is not None:
                    tables = [table for table in monolithic["tables"] if table["name"] == "load"]
                    if len(tables) != 1:
                        raise MigrationError("整体模型必须恰有一张 load 表")
                    full_rows = read_rows(safe_path(base, tables[0]["path"]))
                    if qsts_profiles(full_rows, owner, extra, ticks) != candidates[-1]:
                        raise MigrationError(f"微网 {owner} 的分区与整体模型窗口目标不一致")
        if not candidates:
            raise MigrationError(f"未找到微网 {owner} 的分区模型表")
        if any(candidate != candidates[0] for candidate in candidates[1:]):
            raise MigrationError(f"微网 {owner} 在不同 variant 中的窗口目标不一致")
        grid["load_profiles"] = merge_profiles(grid["load_profiles"], candidates[0])
        details.append({"network": owner, "rule": "qsts_legacy_2_4", "generated_targets": sorted(candidates[0])})
    formulas = scenario.setdefault("scaling_formulas", {})
    for key in list(formulas):
        if "phase_b" in key or "phase_b_extra" in str(formulas[key]):
            del formulas[key]
    formulas["network.load.p_nom/q_nom"] = "value * network_load_multiplier[tick] * load_profiles[load.name][tick]；未指定负荷时倍率为1，qsts_profile_enabled=false时保持原值"
    for key in ["mgN.load.p_nom", "mgN.load.q_nom"]:
        if key in formulas:
            formulas[key] = "value * capacity_factor * mg_load_multiplier[tick] * load_profiles[load.name][tick]；未指定负荷时额外倍率为1"
    for key in ["dn.load.p_nom", "dn.load.q_nom"]:
        if key in formulas:
            formulas[key] = "value * distribution_load_multiplier[tick] * distribution_load_profiles[load.name][tick]；未指定负荷时额外倍率为1"


def excluded(path, root):
    # 历史身份快照、数值预期和算法包只读保留。
    return bool(set(path.relative_to(root).parts[:-1]) & {"baseline", "expected", "archive", "reference", "tools", "package"})


def migrate(root, dry_run=False):
    root = Path(root).resolve()
    if not root.is_dir():
        raise MigrationError(f"资源根不存在：{root}")
    planned = {}
    documents = {}
    details = []
    for candidate in sorted(root.rglob("*.json")):
        if excluded(candidate, root) or candidate.name not in {"manifest.json", "case.json", "catalog.json"}:
            continue
        path = safe_path(root, candidate.relative_to(root))
        try:
            documents[path] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise MigrationError(f"读取 JSON 失败：{path}：{error}") from error

    def save(path, document):
        data = (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if data != path.read_bytes():
            planned[path] = data

    for path, document in documents.items():
        if isinstance(document.get("scenario"), dict) and isinstance(document.get("variants"), list):
            document = copy.deepcopy(document)
            if document.get("schema_version") not in (1, 2):
                raise MigrationError(f"不支持的资产 schema_version：{document.get('schema_version')}")
            scenario_path = safe_path(path.parent, "scenario.json")
            if scenario_path.exists():
                standalone = json.loads(scenario_path.read_text(encoding="utf-8"))
                if standalone != document["scenario"]:
                    raise MigrationError(f"scenario.json 与资产清单不一致：{path.parent}")
            migrate_scenario(document["scenario"], document, path.parent, details)
            document["schema_version"] = 2
            save(path, document)
            if scenario_path.exists():
                save(scenario_path, document["scenario"])
        elif path.name == "case.json" and isinstance(document.get("microgrid"), dict) and "tick_count" in document:
            document = copy.deepcopy(document)
            if document.get("schema_version") not in (1, 2):
                raise MigrationError(f"不支持的层级 schema_version：{document.get('schema_version')}")
            ticks = document["tick_count"]
            if type(ticks) is not int or ticks <= 0:
                raise MigrationError("tick_count 必须为正整数")
            extra = document.pop("phase_b_extra", None)
            for key in ["distribution", "microgrid"]:
                network = document[key]
                owner = network_id(network["id"])
                rows = read_rows(safe_path(path.parent, f"{owner}/load.parquet"))
                owned = unique_rows(rows)
                network.setdefault("load_profiles", {})
                validate_profiles(network["load_profiles"], owned, ticks)
                if key == "microgrid" and extra is not None:
                    buses = read_rows(safe_path(path.parent, f"{owner}/bus.parquet"))
                    generated = hierarchical_profiles(rows, buses, extra, ticks)
                    network["load_profiles"] = merge_profiles(network["load_profiles"], generated)
                    details.append({"network": owner, "rule": "hierarchical_grounded_wye", "generated_targets": sorted(generated)})
            document["schema_version"] = 2
            save(path, document)

    # 按已有清单边维护身份闭包，不重算任何物理模型或历史预期。
    for _ in range(len(documents) + 1):
        previous = dict(planned)
        for path, original in documents.items():
            document = json.loads(planned[path]) if path in planned else copy.deepcopy(original)
            affected = False
            files = document.get("files")
            if isinstance(files, list):
                for record in files:
                    target = safe_path(path.parent, record["path"])
                    if target in planned:
                        record["sha256"] = hashlib.sha256(planned[target]).hexdigest()
                        record["byte_size"] = len(planned[target])
                        affected = True
            elif isinstance(files, dict):
                for relative in files:
                    target = safe_path(path.parent, relative)
                    if target in planned:
                        files[relative] = hashlib.sha256(planned[target]).hexdigest()
                        affected = True
            for record in document.get("cases", []):
                if "manifest_sha256" not in record:
                    continue
                case_id = network_id(record["case_id"])
                target = safe_path(path.parent, f"{case_id}/manifest.json")
                if target in planned:
                    record["manifest_sha256"] = hashlib.sha256(planned[target]).hexdigest()
                    affected = True
            if affected:
                save(path, document)
        if previous == planned:
            break
    else:
        raise MigrationError("文件身份引用存在无法收敛的循环")

    report = {"root": str(root), "dry_run": dry_run,
              "changed_files": [{"path": str(path.relative_to(root)), "byte_size": len(data),
                                 "sha256": hashlib.sha256(data).hexdigest()} for path, data in sorted(planned.items())],
              "networks": details}
    if not dry_run:
        for path, data in sorted(planned.items()):
            path.write_bytes(data)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="案例资源根或包含多个案例及 catalog.json 的资源目录")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="只校验并打印计划（默认）")
    group.add_argument("--write", action="store_true", help="校验成功后写入迁移结果")
    args = parser.parse_args()
    try:
        print(json.dumps(migrate(args.root, dry_run=not args.write), ensure_ascii=False, indent=2))
    except (MigrationError, KeyError, TypeError) as error:
        print(f"迁移失败：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
