"""从冻结的DSS声明与母线坐标生成案例SVG拓扑，不修改仿真输入。"""

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
NAVY, TEAL, GRAY = "#103b66", "#087f8c", "#617486"
NORMAL, IMPORTANT, CRITICAL = "#2375b8", "#bd7414", "#7955a3"
INPUTS = ["source/IEEE123Master.dss", "source/IEEE123Regulators.DSS", "source/BusCoords.dat",
          "source/IEEE123Loads.DSS", "templates/gfl.dss", "templates/gfm.dss"]


def add(parent, tag, **attributes):
    return ET.SubElement(parent, f"{{{SVG}}}{tag}", {k.replace("_", "-"): str(v) for k, v in attributes.items()})


def label(parent, x, y, value, size=21, color=NAVY, weight=400, anchor="start", **attrs):
    item = add(parent, "text", x=x, y=y, fill=color, font_size=size, font_weight=weight, text_anchor=anchor, **attrs)
    item.text = value
    return item


def path(parent, points, color=NAVY, width=3, **attrs):
    return add(parent, "path", d="M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in points),
               fill="none", stroke=color, stroke_width=width, stroke_linecap="round", stroke_linejoin="round", **attrs)


def commands(relative):
    """读取本案例涉及的声明及续行；不充当通用DSS解释器。"""
    result = []
    for raw in (ROOT / relative).read_text().splitlines():
        line = raw.split("!", 1)[0].strip()
        if line.startswith("~") and result:
            result[-1] += " " + line[1:]
        elif line:
            result.append(line)
    return result


def elements(relative):
    result = []
    for line in commands(relative):
        match = re.match(r"new\s+(?:object=)?(line|transformer)\.([\w]+)\s+(.*)", line, re.I)
        if not match:
            continue
        kind, name, properties = match.groups()
        if kind.lower() == "line":
            buses = re.findall(r"bus[12]\s*=\s*([\w.]+)", properties, re.I)
        else:
            match = re.search(r"buses\s*=\s*[\[(]([^\])]+)", properties, re.I)
            buses = match.group(1).split() if match else re.findall(r"\bbus\s*=\s*([\w.]+)", properties, re.I)
        buses = [bus.split(".")[0].lower() for bus in buses]
        if len(buses) != 2:
            raise ValueError(f"元件{name}没有明确的两个母线端点")
        result.append({"name": f"{kind.lower()}.{name.lower()}", "buses": buses,
                       "kind": "regulator" if name.lower().startswith("reg") else kind.lower(),
                       "switch": bool(re.search(r"switch\s*=\s*yes", properties, re.I))})
    return result


def reachable(edges, start, excluded=()):
    adjacent = defaultdict(set)
    for element in edges:
        if element["name"] in excluded:
            continue
        a, b = element["buses"]
        adjacent[a].add(b)
        adjacent[b].add(a)
    seen, queue = {start}, [start]
    while queue:
        for node in adjacent[queue.pop()] - seen:
            seen.add(node)
            queue.append(node)
    return seen


def main():
    base = elements("source/IEEE123Master.dss") + elements("source/IEEE123Regulators.DSS")
    extra = elements("templates/gfl.dss")
    assert extra == elements("templates/gfm.dss"), "并网、离网模板的接入连接必须一致"
    edges = base + extra
    buses = {bus for e in edges for bus in e["buses"]}
    assert len({e["name"] for e in edges}) == len(edges)
    micro = reachable(edges, "197", ["line.sw5"])
    expected_micro = {"197", "101", "102", "103", "104", "105", "106", "107", "108", "109",
                      "110", "111", "112", "113", "114", "300", "pvbus", "stobus"}
    assert micro == expected_micro and "97" not in micro
    assert len(reachable(edges, "150")) == len(buses)
    named = {e["name"]: e for e in edges}
    assert named["line.sw5"]["buses"] == ["97", "197"]
    assert set(named["transformer.tsto1"]["buses"]) == {"101", "stobus"}
    assert set(named["transformer.tpv1"]["buses"]) == {"108", "pvbus"}
    assert re.search(r"Open\s+Line\.sw5", (ROOT / "templates/gfm.dss").read_text(), re.I)
    groups = {"普通A相": ({"109", "111", "112", "113", "114"}, NORMAL, 140),
              "重要B相": ({"106", "107"}, IMPORTANT, 80),
              "关键C相": ({"102", "103", "104"}, CRITICAL, 100)}
    # 负荷额定值只用于注释，直接核对冻结负荷声明，避免把分组标签当作运行结果。
    loads = {}
    for line in commands("source/IEEE123Loads.DSS"):
        if not re.match(r"new\s+load\.", line, re.I):
            continue
        bus = re.search(r"bus1\s*=\s*(\w+)\.(\d+)", line, re.I)
        power = re.search(r"\bkw\s*=\s*([\d.]+)", line, re.I)
        if bus and power:
            loads[bus.group(1)] = (int(bus.group(2)), float(power.group(1)))
    for phase, (_, (nodes, _, total)) in zip([1, 2, 3], groups.items()):
        assert sum(loads[b][1] for b in nodes) == total
        assert all(loads[b][0] == phase for b in nodes)
    coords = {}
    for line in (ROOT / "source/BusCoords.dat").read_text().splitlines():
        if line.strip():
            bus, x, y = line.split()
            coords[bus.lower()] = (float(x), float(y))
    # 对同坐标辅助点作小幅分离，并给没有来源坐标的端点补位置；连接不变。
    for node, offset in {"150r": (90, 0), "9r": (0, 95), "25r": (-90, 0), "160r": (90, 0)}.items():
        x, y = coords[node]
        coords[node] = x + offset[0], y + offset[1]
    coords.update({"300_open": (2900, 4050), "94_open": (2360, 1220),
                   "stobus": (3280, 2450), "pvbus": (3280, 3050)})
    assert buses <= coords.keys()
    positions = {bus: (70 + (coords[bus][0] - 100) * 0.24, 300 + (4140 - coords[bus][1]) * 0.225) for bus in buses}
    root = ET.Element(f"{{{SVG}}}svg", width="2400", height="1530", viewBox="0 0 2400 1530",
                      role="img", **{"aria-labelledby": "title description"})
    add(root, "title", id="title").text = "IEEE123 光储微网：完整馈线与微网局部拓扑"
    add(root, "desc", id="description").text = "左侧保留来源DSS全部母线与连接，绿色表示sw5下游微网；右侧放大微网，展示197至101、105、108、300主干及三组负荷。光伏经TPV1接108，储能经TSto1接101。图示并网状态，离网时sw5断开。"
    add(root, "style").text = 'text {font-family:"Noto Sans CJK SC","Microsoft YaHei",sans-serif;} .node-text {paint-order:stroke;stroke:#fff;stroke-width:5;stroke-linejoin:round;}'
    add(root, "rect", width=2400, height=1530, fill="white")
    label(root, 60, 65, "IEEE123 光储微网：完整馈线与局部拓扑", 42, weight=700)
    label(root, 60, 108, "ZJUDSS / AOE  ·  按案例冻结DSS声明与原始母线坐标生成", 24, GRAY)
    path(root, [(60, 135), (2340, 135)], "#d7e6ed", 2)
    label(root, 60, 194, "完整 IEEE123 馈线", 30, weight=700)
    label(root, 60, 233, "绿色为微网；保留辅助母线。调压器同端点多相单元按组表示。", 21, GRAY)
    label(root, 1430, 194, "微网局部放大", 30, weight=700)
    label(root, 1430, 233, "图示并网连接；10:00—16:00 断开 sw5，储能切换为 GFM。", 21, GRAY)
    path(root, [(1385, 170), (1385, 1380)], "#d7e6ed", 2)
    overview = add(root, "g", id="overview")
    # 同一对母线的多相调压器合并绘制，保留各物理元件名称供独立核验。
    pairs = defaultdict(list)
    for e in edges:
        pairs[tuple(sorted(e["buses"]))].append(e)
    for pair, members in sorted(pairs.items()):
        a, b = pair
        names = [e["name"] for e in members]
        group = add(overview, "g", id="overview-edge-" + names[0], data_bus_from=a, data_bus_to=b,
                    data_elements=" ".join(names))
        add(group, "title").text = "、".join(names) + f"：{a}—{b}"
        color = TEAL if a in micro and b in micro else NAVY
        is_boundary = "line.sw5" in names
        if is_boundary:
            color = "#d87822"
        width = 4 if a in micro and b in micro or is_boundary else 2.5
        path(group, [positions[a], positions[b]], color, width,
             **({"stroke_dasharray": "6 5"} if "_open" in a or "_open" in b else {}))
        x, y = ((positions[a][i] + positions[b][i]) / 2 for i in [0, 1])
        if any(e["kind"] in {"regulator", "transformer"} for e in members):
            add(group, "rect", x=x-5, y=y-5, width=10, height=10, fill="white", stroke=color, stroke_width=2, transform=f"rotate(45 {x} {y})")
        elif any(e["switch"] for e in members):
            add(group, "rect", x=x-4, y=y-4, width=8, height=8, fill="white", stroke=color, stroke_width=2)
        if is_boundary:
            label(group, x+12, y+8, "sw5", 18, color, 700)
    label_boxes = []
    node_boxes = [(x-5, y-5, x+5, y+5) for x, y in positions.values()]

    def intersects(a, b):
        return a[0] < b[2]+3 and a[2]+3 > b[0] and a[1] < b[3]+3 and a[3]+3 > b[1]

    for bus in sorted(buses):
        x, y = positions[bus]
        node = add(overview, "g", id="overview-bus-"+bus, data_bus=bus)
        add(node, "circle", cx=x, cy=y, r=4, fill=TEAL if bus in micro else NAVY)
        # 在节点四周选择无标签碰撞的位置，避免调压器辅助母线编号重叠。
        size = 15 if not bus.isdigit() else 18
        text_width = len(bus) * size * 0.62
        candidates = [(7, -8, "start"), (7, 23, "start"), (-7, -8, "end"),
                      (-7, 23, "end"), (0, -23, "middle"), (0, 36, "middle"),
                      (18, -28, "start"), (-18, 36, "end")]
        if bus in {"150r", "9r", "25r", "160r", "61s", "stobus", "pvbus"}:
            candidates = candidates[1:] + candidates[:1]
        choices = []
        for dx, dy, anchor in candidates:
            left = x+dx - (text_width if anchor == "end" else text_width/2 if anchor == "middle" else 0)
            box = (left, y+dy-size, left+text_width, y+dy+3)
            collisions = sum(intersects(box, other) for other in label_boxes + node_boxes)
            collisions += 100 * (box[0] < 60 or box[2] > 1380 or box[1] < 260 or box[3] > 1230)
            choices.append((collisions, dx, dy, anchor, box))
        _, dx, dy, anchor, box = min(choices, key=lambda item: item[0])
        label_boxes.append(box)
        label(node, x+dx, y+dy, bus, size, TEAL if bus in micro else NAVY, 600, anchor,
              **{"class": "node-text"})
    label(root, 80, 1275, "图例：深蓝＝上游馈线；青绿＝微网；橙色＝PCC；◇＝变压器/调压器；□＝开关。", 21, GRAY)
    label(root, 80, 1314, "虚线支线终点为原模型 300_OPEN / 94_OPEN 独立端点，不与 300 / 94 并接。", 20, GRAY)
    label(root, 80, 1352, "线长不按比例；无节点标记的交叉不连接；省略负荷、电容器图标和各相导线。", 20, GRAY)
    label(root, 80, 1390, f"含辅助及新增低压母线共 {len(buses)} 个；{len(edges)} 个两端元件按 {len(pairs)} 组连接绘制。", 20, GRAY)
    # 局部图保留全部十八个微网母线，另显示上游97作为PCC定位点。
    zoom_pos = {"97": (1630, 300), "197": (1630, 410), "101": (1630, 520),
                "102": (1810, 520), "103": (2020, 520), "104": (2300, 520),
                "105": (1630, 720), "106": (1810, 720), "107": (2300, 720),
                "108": (1630, 920), "109": (1810, 920), "110": (2020, 920),
                "111": (2020, 1080), "112": (2020, 845), "113": (2200, 845),
                "114": (2340, 845), "300": (1630, 1080), "stobus": (1460, 520), "pvbus": (1460, 920)}
    add(root, "rect", x=1410, y=380, width=970, height=770, rx=18,
        fill="#f3faf8", stroke="#8fc9bd", stroke_width=2, stroke_dasharray="10 8")
    label(root, 1810, 418, "sw5 下游微网边界", 22, TEAL, 600)
    zoom = add(root, "g", id="microgrid-detail")
    zoom_edges = [e for e in edges if set(e["buses"]) <= micro or e["name"] == "line.sw5"]
    for e in zoom_edges:
        a, b = e["buses"]
        group = add(zoom, "g", id="detail-edge-"+e["name"], data_bus_from=a, data_bus_to=b, data_elements=e["name"])
        add(group, "title").text = f"{e['name']}：{a}—{b}"
        color = "#d87822" if e["name"] == "line.sw5" else TEAL
        path(group, [zoom_pos[a], zoom_pos[b]], color, 4)
        x, y = ((zoom_pos[a][i] + zoom_pos[b][i]) / 2 for i in [0, 1])
        if e["kind"] == "transformer":
            add(group, "circle", cx=x-8, cy=y, r=12, fill="white", stroke=TEAL, stroke_width=2)
            add(group, "circle", cx=x+8, cy=y, r=12, fill="white", stroke=TEAL, stroke_width=2)
            label(group, x, y-35, "TSto1" if "tsto" in e["name"] else "TPV1", 19, TEAL, 600, "middle")
        if e["name"] in {"line.sw5", "line.l104", "line.l107"}:
            add(group, "rect", x=x-8, y=y-8, width=16, height=16, fill="white", stroke=color, stroke_width=3)
            if e["name"] != "line.sw5":
                label(group, x, y-45, e["name"].split(".")[1].upper()+" 切负荷端口", 18, GRAY, anchor="middle")
    for bus, (x, y) in zoom_pos.items():
        color = next((c for nodes, c, _ in groups.values() if bus in nodes), TEAL if bus in micro else NAVY)
        node = add(zoom, "g", id="detail-bus-"+bus, data_bus=bus)
        add(node, "circle", cx=x, cy=y, r=7, fill=color)
        label(node, x+10, y-13, {"stobus": "StoBus", "pvbus": "PVBus"}.get(bus, bus), 23, color, 700,
              **{"class": "node-text"})
    label(root, 1665, 330, "sw5 / PCC：97 → 197", 22, "#b56215", 700)
    label(root, 1665, 361, "并网闭合；离网断开", 20, GRAY)
    for bus, y, title, mode in [("stobus", 565, "储能 mystorage", "并网 GFL / 离网 GFM"),
                                 ("pvbus", 965, "光伏 myPV", "跟网型 GFL")]:
        x, by = zoom_pos[bus]
        path(root, [(x, by+7), (x, y)], TEAL, 3)
        add(root, "rect", x=1418, y=y, width=190, height=86, rx=10, fill="white", stroke=TEAL, stroke_width=2)
        label(root, 1513, y+32, title, 20, TEAL, 700, "middle")
        label(root, 1513, y+62, mode, 17, GRAY, anchor="middle")
    for x, (name, (_, color, total)) in zip([1430, 1770, 2100], reversed(list(groups.items()))):
        label(root, x, 1205, f"{name} · {total} kW", 23, color, 700)
    label(root, 1430, 1244, "额定需求为案例分组；场景倍率改变实际需求。普通组先切，重要组后切。", 20, GRAY)
    label(root, 1430, 1295, "光伏：800 kW / 800 kVA；储能：800 kW / 800 kVA / 6000 kWh。", 21)
    label(root, 1430, 1334, "两台接入变压器均为 1 MVA、0.48/4.16 kV；主馈线为 4.16 kV。", 21)
    label(root, 1430, 1373, "并网：日前计划＋逐相 PCC 纠偏；离网：光储平衡＋分级负荷控制。", 21)
    path(root, [(60, 1430), (2340, 1430)], "#d7e6ed", 2)
    label(root, 60, 1470, "说明：拓扑及设备示意，不代表某分钟的电压、功率或负荷投切结果；分相调压器组保留物理元件清单。", 21, GRAY)
    identities = {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in INPUTS}
    report = {"说明": "从案例冻结声明抽取连接；不执行prepare_inputs.py，不改写仿真输入。", "输入SHA256": identities,
              "母线数量": len(buses), "元件数量": len(edges), "连接组数量": len(pairs),
              "微网母线": sorted(micro), "连接元件": edges,
              "核验": ["全部母线从150可达", "断开sw5后197侧恰为18个微网母线", "光伏接108，储能接101",
                       "GFL和GFM接入连接一致", "三组负荷额定功率和相别与冻结负荷声明一致"],
              "矢量形式": "原生SVG路径、形状与文字，无嵌入位图。"}
    add(root, "metadata", id="topology-source").text = json.dumps(report, ensure_ascii=False)
    ET.indent(root)
    output = ROOT / "topology.svg"
    ET.ElementTree(root).write(output, encoding="utf-8", xml_declaration=True)
    parsed = ET.parse(output).getroot()
    overview_node = parsed.find(f".//{{{SVG}}}g[@id='overview']")
    assert {node.get("data-bus") for node in overview_node.iter() if node.get("data-bus")} == buses
    rendered = {name for node in overview_node.iter() for name in node.get("data-elements", "").split()}
    assert rendered == {e["name"] for e in edges}
    assert not parsed.findall(f".//{{{SVG}}}image")
    report["SVG_SHA256"] = hashlib.sha256(output.read_bytes()).hexdigest()
    (ROOT / "topology-check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(f"已生成 {output}：{len(buses)}个母线、{len(edges)}个元件、{len(micro)}个微网母线，结构核验通过。")


if __name__ == "__main__":
    main()
