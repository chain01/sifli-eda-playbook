"""立创 EDA 专业版离线复核。仅支持资料中列出的原生导出格式。"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

from source_reader import attrs, bytype, extract


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "JSON 中有重复键，请重新导出")
            result[key] = value
        return result

    return json.loads(path.read_text("utf-8-sig"), object_pairs_hook=unique)


def nets(path):
    components = {}
    pins = {}
    for part in read_json(path)["components"].values():
        p = part["props"]
        ref = p["Designator"].strip()
        require(ref and ref not in components, f"缺失或重复位号 {ref}")
        keys = (
            "Device",
            "Unique ID",
            "Footprint",
            "Add into BOM",
            "Assembly",
            "Manufacturer Part",
            "Supplier Part",
            "Value",
        )
        require(all(p.get(k) for k in keys[:3]), f"{ref} 缺少器件、唯一标识或封装")
        components[ref] = {k: p.get(k) for k in keys}
        require(part["pinInfoMap"], f"{ref} 缺少引脚信息")
        for key, pin in part["pinInfoMap"].items():
            require(key.strip() and isinstance(pin["net"], str), f"{ref} 脚号或网名缺失")
            if "number" in pin:
                require(str(pin["number"]) == key, f"{ref} 的 {key} 脚号字段不一致")
            pins[ref, key] = pin["net"]
    require(pins, "空网表")
    return components, pins


def same_refs(left, right, title):
    only_left = sorted(set(left) - set(right))
    only_right = sorted(set(right) - set(left))
    require(
        not only_left and not only_right,
        f"{title} 集合不符，左侧独有 {only_left[:12]}，右侧独有 {only_right[:12]}",
    )


def compare(sch, pcb, plan=None):
    a, x = nets(sch)
    b, y = nets(pcb)
    same_refs(a, b, "原理图与 PCB 位号")
    same_refs(x, y, "原理图与 PCB 脚号")
    issues = [f"{ref} {k}" for ref in a for k in a[ref] if a[ref][k] != b[ref][k]]
    issues += [f"{ref}.{pin} 网络" for ref, pin in x if x[ref, pin] != y[ref, pin]]
    if plan is not None:
        roles = rows(plan)
        same_refs(a, roles, "网表与装配计划")
        for ref, fields in a.items():
            role = roles[ref]["贴装"]
            require(role in ("装", "不装", "裸焊盘"), f"{ref} 贴装类别未定")
            bom = "yes" if role == "装" else "no"
            if fields["Assembly"] != role or fields["Add into BOM"] != bom:
                issues.append(f"{ref} 装配计划与网表标志不符或未填写")
    require(not issues, f"图板差异共 {len(issues)} 处，前 20 处 {issues[:20]}")
    return {
        "器件": len(a),
        "逐位号核装配计划": plan is not None,
        "脚号": len(x),
        "有网": sum(bool(v) for v in x.values()),
        "空网待核NC": sum(not v for v in x.values()),
        "非空网络数": len(set(x.values()) - {""}),
    }


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def intersects(a, b, c, d):
    for i in (0, 1):
        if max(a[i], b[i]) < min(c[i], d[i]) or max(c[i], d[i]) < min(a[i], b[i]):
            return False
    return cross(a, b, c) * cross(a, b, d) <= 0 and cross(c, d, a) * cross(c, d, b) <= 0


def outline(points):
    # 坐标按十万分之一毫米取整，避免浮点交点误差。
    require(
        4 <= len(points) <= 1001 and points[0] == points[-1], "板框必须显式闭合，支持 3 至 1000 条直边"
    )
    vertices = points[:-1]
    require(len(set(vertices)) == len(vertices), "板框有重复顶点或零长边")
    edges = list(zip(points, points[1:]))
    area = 0
    for i, (a, b) in enumerate(edges):
        c = edges[(i + 1) % len(edges)][1]
        if cross(a, b, c) == 0:
            require(sum((b[k] - a[k]) * (c[k] - b[k]) for k in (0, 1)) > 0, "板框折返")
        for j in range(i + 2, len(edges)):
            if i or j != len(edges) - 1:
                require(not intersects(a, b, *edges[j]), "板框自交或非相邻边接触")
        area += cross((0, 0), a, b)
    require(area, "板框无面积")
    w, h = [(max(axis) - min(axis)) / 1e5 for axis in zip(*vertices)]
    return {"边数": len(edges), "宽mm": w, "高mm": h, "面积mm²": abs(area) / 2e10}


def project(path):
    _, docs, _ = extract(path, {"BOARD", "PCB"})
    boards = list(bytype(docs, "PCB").values())
    require(len(boards) == 1, "请选择仅含一份有效 PCB 的工程副本")
    board = boards[0]
    shapes = [
        (t, v)
        for t, rows in board["rows"].items()
        if t != "LAYER"
        for v in rows.values()
        if v.get("layerId") == 11
    ]
    require(
        len(shapes) == 1 and shapes[0][0] == "POLY" and shapes[0][1].get("polyType") == "BOARD_OUTLINE",
        "第 11 层须有唯一的 POLY / BOARD_OUTLINE。其他板框形式需人工核对",
    )
    path_data = shapes[0][1]["path"]
    seq = [p for p in path_data if p != "L"]
    require(
        len(seq) % 2 == 0 and all(type(v) in (int, float) and math.isfinite(v) for v in seq),
        "仅支持直边板框",
    )
    points = [(round(x * 2540), round(y * 2540)) for x, y in zip(seq[::2], seq[1::2])]
    outline(points)
    parts = {}
    attr = attrs(board)
    for key, p in board["rows"]["COMPONENT"].items():
        ref = attr[key]["Designator"].strip()
        require(ref and ref not in parts and p["layerId"] in (1, 2), f"核实 PCB 位号与安装面 {ref}")
        parts[ref] = (
            "T" if p["layerId"] == 1 else "B",
            p["x"] * 0.0254,
            p["y"] * 0.0254,
            p.get("angle") or 0,
        )
    require(parts, "PCB 未读取到器件")
    return points, parts


def gerber(data, ext):
    # 采用白名单。其他指令、圆弧、隐式 D 码、拼板及多轮廓均转人工。
    lines = [x.strip() for x in data.decode("utf-8-sig").splitlines() if x.strip()]
    lines = [x for x in lines if not re.fullmatch(r"G04[^*]*\*", x)]
    require(
        lines[:2] == ["%FSLAX45Y45*%", "%MOMM*%"] and lines[-1] == "M02*",
        f"{ext} 需完整的公制 4.5 绝对坐标文件",
    )
    points = []
    draws = 0
    region = None
    for line in lines[2:-1]:
        if re.fullmatch(r"%ADD[1-9]\d+[CR],[\d.]+(?:X[\d.]+)?\*%|G75\*|(?:G54)?D[1-9]\d+\*", line):
            continue
        if line == "G36*" and ext == "GTP":
            require(region is None, "GTP 区域嵌套")
            region = []
            continue
        if line == "G37*" and ext == "GTP":
            require(region and len(region) >= 4 and region[0] == region[-1], "GTP 区域不完整")
            points.append(tuple((max(v) + min(v)) / 2 for v in zip(*region)))
            region = None
            continue
        op = re.fullmatch(r"(?:G01)?X(-?\d{1,9})Y(-?\d{1,9})D0?([123])\*", line)
        require(op, f"{ext} 存在未支持的图形或指令，需人工核验")
        x, y, d = map(int, op.groups())
        if ext == "GTP":
            if region is not None:
                require(d == (1 if region else 2), "GTP 仅支持单轮廓区域")
                region.append((x, y))
            elif d == 3:
                points.append((x, y))
            else:
                require(d == 2, "GTP 仅支持区域和闪孔开窗")
        if ext == "GKO":
            require(d == (1 if points else 2), "板框应为一次起笔、连续直线闭合")
            points.append((x, y))
        elif d in (1, 3):
            draws += 1
    if ext == "GBP":
        require(not draws, "底面有锡膏图形")
    if ext == "GTP":
        require(draws and points and region is None, "顶面未识别到完整锡膏图形")
    if ext == "GKO":
        outline(points)
    return points


def fabrication(path, native, top_centers=None):
    with zipfile.ZipFile(path) as z:
        for ext in ("GKO", "GBP", "GTP"):
            files = [i for i in z.infolist() if i.filename.upper().endswith("." + ext)]
            require(len(files) == 1 and files[0].file_size < 64_000_000, f"需唯一且小于 64 MB 的 {ext}")
            points = gerber(z.read(files[0]), ext)
            if ext == "GTP" and top_centers is not None:
                top_centers.extend((x / 1e5, y / 1e5) for x, y in points)
            if ext == "GKO":
                a, b = native[:-1], points[:-1]
                require(len(a) == len(b), "板框边数不同")

                # 接受起点和绕行方向变化，原点、坐标轴与顶点位置仍须一致。
                def near(p, q):
                    return max(abs(p[0] - q[0]), abs(p[1] - q[1])) <= 100

                require(
                    any(
                        all(near(p, b[(i + step * j) % len(b)]) for j, p in enumerate(a))
                        for i, q in enumerate(b)
                        if near(a[0], q)
                        for step in (-1, 1)
                    ),
                    "工程与 GKO 顶点不符，核实原点、方向与版本",
                )
                info = outline(points)
    return info


def rows(path):
    data = path.read_bytes()
    enc = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    text = data.decode(enc).replace("\r", "")
    require(text.strip(), "空表")
    reader = csv.DictReader(
        io.StringIO(text), delimiter="\t" if "\t" in text.splitlines()[0] else ",", strict=True
    )
    require(len(set(reader.fieldnames)) == len(reader.fieldnames), "存在重复列")
    table = {}
    for row in reader:
        ref = (row.get("Designator") or row.get("位号") or "").strip()
        require(None not in row and ref and ref not in table, f"表格列异常或缺失、重复位号 {ref}")
        table[ref] = row
    require(table, "表格无有效位号")
    return table


def mm(s):
    require(re.fullmatch(r"[-+]?\d+(?:\.\d+)?mm", s), "贴片坐标需带 mm 单位")
    return float(s[:-2])


def assembly(parts, pnp, plan):
    coords = rows(pnp)
    roles = rows(plan)
    same_refs(parts, coords, "PCB 与全量坐标")
    same_refs(coords, roles, "坐标与装配计划")
    tally = Counter()
    for ref, q in coords.items():
        kind = roles[ref]["贴装"]
        require(kind in ("装", "不装", "裸焊盘"), f"{ref} 贴装类别未定")
        side, x, y, angle = parts[ref]
        require(side == q["Layer"], f"{ref} 安装面不符")
        require(
            abs(mm(q["Mid X"]) - x) <= 0.0011 and abs(mm(q["Mid Y"]) - y) <= 0.0011, f"{ref} 坐标不符"
        )
        if kind == "装":
            require(side == "T" and q["SMD"] == "Yes", f"{ref} 实装件不在顶面或非 SMT")
            require(abs((float(q["Rotation"]) - angle + 180) % 360 - 180) <= 0.01, f"{ref} 角度不符")
        tally[side + kind] += 1
    require(tally["T装"], "装配计划无实装器件")
    return {k: tally[k] for k in ("T装", "B装", "T不装", "B不装", "T裸焊盘", "B裸焊盘")}


def dnp_review(pnp, plan, centers):
    """对称双端阻容的首焊盘及其对称点，与开窗中心近似匹配。"""
    coords = rows(pnp)
    matched, pending = {}, []
    indices = set()
    for ref, role in rows(plan).items():
        q = coords[ref]
        if role["贴装"] != "不装" or q["Layer"] != "T":
            continue
        if not (
            re.fullmatch(r"[RC][0-9]+", ref)
            and q.get("Pins") == "2"
            and q.get("Pad X")
            and q.get("Pad Y")
        ):
            pending.append(ref)
            continue
        center = (mm(q["Mid X"]), mm(q["Mid Y"]))
        pad = (mm(q["Pad X"]), mm(q["Pad Y"]))
        other = tuple(2 * m - v for m, v in zip(center, pad))
        hits = {i for i, p in enumerate(centers) if min(math.dist(p, pad), math.dist(p, other)) <= 0.01}
        if hits:
            indices.update(hits)
            matched[ref] = len(hits)
        if len(hits) != 2:
            pending.append(ref)
    return {
        "疑似开窗数": len(indices),
        "按位号": matched,
        "未匹配完整或不适用": pending,
        "注意": "仅初筛顶面双端对称阻容，未命中仍需复查。开钢网前核实所有不装位。",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="mode", required=True)
    for mode, help_text, fields in [
        ("nets", "比较原生原理图与 PCB 网表", "sch pcb"),
        ("single", "核实直边板框和顶面贴片方案", "project gerber pnp plan"),
    ]:
        parser = sub.add_parser(mode, help=help_text)
        if mode == "nets":
            parser.add_argument("--plan", type=Path, help="可选，按本项目装配标志逐位号比对")
        for key in fields.split():
            parser.add_argument("--" + key, type=Path, required=True)
    args = ap.parse_args()
    try:
        if args.mode == "nets":
            report = compare(args.sch, args.pcb, args.plan)
        else:
            native, parts = project(args.project)
            centers = []
            report = {
                "板框": fabrication(args.gerber, native, centers),
                "贴片": assembly(parts, args.pnp, args.plan),
                "不装位开窗提示": dnp_review(args.pnp, args.plan, centers),
                "底面锡膏": "未见绘制",
                "顶面锡膏": "有图形，逐焊盘开窗及不装位仍需核对",
            }
        print(
            json.dumps(
                {"已核对": report, "范围": "仅检查列出的文件与字段。仍需原生检查、工艺和实物复核。"},
                ensure_ascii=False,
                indent=2,
            )
        )
    except (
        ValueError,
        TypeError,
        IndexError,
        KeyError,
        AttributeError,
        OverflowError,
        OSError,
        csv.Error,
        RuntimeError,
        zipfile.BadZipFile,
    ) as exc:
        print(f"未通过或资料不足，请复核 {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
