"""Build observed PCB connections in mm. Shape geometry is for inspection, not fabrication."""

import collections
import math
from math import atan2, cos, hypot, pi, radians, sin, tan

from source_reader import attrs, bytype, key, loads


def mm(x):
    v = round((x or 0) * 0.0254, 5)
    return v if v else 0


def tostr(x):
    return "" if x == None else str(x).strip()


def parse(k, default=None):
    try:
        return loads(k)
    except Exception:
        return default


def id_value(key):
    data = parse(key, [])
    return str(data[-1]) if data else str(key)


def copper_layers(d):
    return {
        int(v.get("layerId") or id_value(j)): v.get("layerName", "")
        for j, v in d["rows"]["LAYER"].items()
        if v.get("layerType") in ("TOP", "BOTTOM", "SIGNAL", "PLANE", "INNER") and v.get("use", True)
    }


def iterate_pcb(ds, d):
    a = attrs(d)
    dev = bytype(ds, "DEVICE")
    fp = bytype(ds, "FOOTPRINT")
    nets = collections.defaultdict(dict)
    for k, v in d["rows"]["PAD_NET"].items():
        p = parse(k, [])
        if len(p) < 4:
            continue
        _, cid, num, pid, *_ = p
        nets[str(cid)][str(pid)] = (str(num), tostr(v.get("padNet")))
    for k, v in d["rows"]["COMPONENT"].items():
        cfg = (v.get("attrs") or {}) | a[k]
        device = dev.get(cfg.get("Device"), {}) or dev.get(
            (parse(cfg.get("DeviceName"), {}) or {}).get("uuid"), {}
        )
        props = device.get("meta", {}).get("attributes") or {}
        library = (
            fp.get(cfg.get("Footprint"))
            or fp.get(d["id"] + "_" + k)
            or fp.get(props.get("Footprint"))
            or {}
        )
        yield k, v, cfg, device, props, library, nets[k]


def arc(x, y, ex, ey, angle):
    theta = radians(float(angle or 0))
    if abs(theta) < 1e-7 or abs(theta) >= 2 * pi - 0.0001 or (x == ex and y == ey):
        return [(ex, ey)]
    dx, dy = ex - x, ey - y
    offs = 0.5 / tan(theta * 0.5)
    cx, cy = (x + ex) / 2 - dy * offs, (y + ey) / 2 + dx * offs
    r = hypot(x - cx, y - cy)
    start = atan2(y - cy, x - cx)
    nr = max(3, math.ceil(abs(angle) / 8))
    return [
        (cx + r * cos(start + theta * j / nr), cy + r * sin(start + theta * j / nr))
        for j in range(1, nr)
    ] + [(ex, ey)]


def polyline(p):
    if not p:
        return []
    if isinstance(p[0], list):
        return [c for path in p for c in polyline(path)]
    if p[0] == "R":
        x, y, w, h = p[1:5]
        ang = radians((p[5] if len(p) > 5 else 0) or 0)
        cs = cos(ang)
        sn = sin(ang)
        return [
            [
                (x + cs * dx - sn * dy, y + sn * dx + cs * dy)
                for dx, dy in ((0, 0), (w, 0), (w, -h), (0, -h), (0, 0))
            ]
        ]
    if p[0] == "CIRCLE":
        x, y, r = p[1:4]
        return [[(x + r * cos(pi * j / 20), y + r * sin(pi * j / 20)) for j in range(41)]]
    if not isinstance(p[0], (float, int)) or len(p) < 2:
        return []
    x, y = p[:2]
    ls = [(x, y)]
    i = 2
    while i < len(p):
        if p[i] in ("L", "M", "LINE"):
            i += 1
            continue
        elif p[i] in ("ARC", "CARC") and i + 3 < len(p):
            a, ex, ey = p[i + 1 : i + 4]
            ls.extend(arc(x, y, ex, ey, a))
            i += 4
            x, y = ex, ey
        elif i + 1 < len(p) and isinstance(p[i], (float, int)) and isinstance(p[i + 1], (float, int)):
            x, y = p[i : i + 2]
            ls.append((x, y))
            i += 2
        else:
            break
    return [ls] if len(ls) > 1 else []


def outline(d):
    out = []
    for typ in ["POLY", "LINE", "ARC", "FILL"]:
        for v in d["rows"][typ].values():
            if v.get("layerId") != 11:
                continue
            if typ in ("POLY", "FILL"):
                p = v.get("path") or []
            else:
                p = (
                    [v["startX"], v["startY"]]
                    + (["ARC", v.get("angle", 0)] if typ == "ARC" else ["L"])
                    + [v["endX"], v["endY"]]
                )
            for seq in polyline(p):
                out.append([[mm(x), mm(y)] for x, y in seq])
    return out


def pin_names(ds):
    out = {}
    for sid, s in bytype(ds, "SYMBOL").items():
        a = attrs(s)
        pn = {}
        for k in s["rows"]["PIN"]:
            num = tostr(a[k].get("Pin Number"))
            name = tostr(a[k].get("Pin Name"))
            if num and name and name != num:
                if num in pn and pn[num] != name:
                    pn[num] = ""
                else:
                    pn[num] = name
        out[sid] = pn
    return out


def build_pad(p, x, y, cs, sn, flip, angle, num, name, net):
    localX, localY = (p.get("centerX") or 0), (p.get("centerY") or 0) * flip
    px = mm(x + localX * cs - localY * sn)
    py = mm(y + localX * sn + localY * cs)
    layer = p.get("layerId", 12)
    if layer in (1, 2) and flip < 0:
        layer = 3 - layer
    raw = p.get("defaultPad") or {}
    size_w, size_h = raw.get("width"), raw.get("height")
    padtype = raw.get("padType")
    aa = (angle + flip * (p.get("padAngle") or 0)) % 360
    shape = {"ELLIPSE": "e", "OVAL": "o", "RECT": "r"}.get(padtype, "?")
    if not size_w or not size_h:
        pairs = [z for seq in polyline(raw.get("path", [])) for z in seq]
        if pairs:
            xx, yy = zip(*pairs)
            size_w = max(xx) - min(xx)
            size_h = max(yy) - min(yy)
            aa = angle
        else:
            size_w = size_h = 0
    return [num, name, net, px, py, layer, mm(size_w), mm(size_h), aa, shape]


def pcb_model(ds, d, sym):
    r = d["rows"]
    parts = []
    stats = collections.Counter()
    layers = copper_layers(d)
    mask = {1, 2, *range(15, 47)}
    name = bytype(ds, "BOARD").get(d["meta"].get("board"), {}).get("title")
    netpts = collections.defaultdict(set)
    routes = []
    vias = []
    edges = outline(d)
    nets = collections.defaultdict(
        lambda: {
            "segments": 0,
            "mm": 0,
            "vias": 0,
            "widths": collections.Counter(),
            "layers": collections.Counter(),
            "terminals": 0,
        }
    )
    for typ in ("LINE", "ARC"):
        for k, l in r[typ].items():
            lid = l.get("layerId")
            if lid not in mask:
                continue
            net = tostr(l.get("netName"))
            x, y, ex, ey = [l.get(p, 0) for p in ("startX", "startY", "endX", "endY")]
            w = mm(l.get("width"))
            angle = l.get("angle", 0) if typ == "ARC" else 0
            for a, b in [(x, y), (ex, ey)]:
                netpts[net].add((round(a), round(b)))
            entry = [net, lid, w, mm(x), mm(y), mm(ex), mm(ey)]
            length = hypot(ex - x, ey - y) * 0.0254
            if angle:
                ang = abs(radians(angle))
                if 0.000001 < ang < 2 * pi - 0.0001:
                    length = length * ang / (2 * sin(ang / 2))
                entry.append(angle)
            routes.append(entry)
            st = nets[net]
            st["segments"] += 1
            st["mm"] += length
            st["widths"][w] += length
            st["layers"][lid] += length
    for v in r["VIA"].values():
        net = tostr(v.get("netName"))
        vias.append(
            [
                net,
                mm(v.get("centerX")),
                mm(v.get("centerY")),
                mm(v.get("viaDiameter")),
                mm(v.get("holeDiameter")),
                v.get("viaType", ""),
                v.get("ruleName", ""),
            ]
        )
        nets[net]["vias"] += 1
    for k, v, cfg, dev, props, fp, pn in iterate_pcb(ds, d):
        x, y = v["x"], v["y"]
        a = v.get("angle", 0) or 0
        side = v.get("layerId", 1)
        ref = tostr(cfg.get("Designator")) or "?" + k[:7]
        part = tostr(
            dev.get("title")
            or (parse(cfg.get("DeviceName"), {}) or {}).get("name")
            or props.get("Manufacturer Part")
        )
        value = tostr(cfg.get("Value") or props.get("Value"))
        bom = tostr(cfg.get("Add into BOM") or props.get("Add into BOM"))
        c = cos(radians(a))
        s = sin(radians(a))
        flip = -1 if side == 2 else 1
        origin = next(iter(fp.get("rows", {}).get("CANVAS", {}).values()), {})
        dx = origin.get("originX") or 0
        dy = (origin.get("originY") or 0) * flip
        x0 = x - c * dx + s * dy
        y0 = y - s * dx - c * dy
        if dx or dy:
            stats["origin_shift"] += 1
        if fp:
            for ed in outline(fp):
                edges.append(
                    [
                        [
                            round(mm(x0) + xp * c - yp * flip * s, 5),
                            round(mm(y0) + xp * s + yp * flip * c, 5),
                        ]
                        for xp, yp in ed
                    ]
                )
                stats["footprint_edge"] += 1
        padlist = []
        seen = set()
        names = sym.get(props.get("Symbol"), {}) if not v.get("pinSwap") else {}
        pp = fp.get("rows", {}).get("PAD", {})
        activeNums = collections.Counter(tostr(p.get("num")) for p in pp.values())
        bynum = collections.defaultdict(list)
        for i, (nu, nt) in pn.items():
            if nu:
                bynum[nu].append((i, nt))
        for pid, p in pp.items():
            num = tostr(p.get("num"))
            net = ""
            if pid in pn and pn[pid][0] == num:
                seen.add(pid)
                stats["linked"] += 1
                net = pn[pid][1]
            else:
                if pid in pn:
                    stats["num_mismatch"] += 1
                candidates = bynum.get(num, [])
                if activeNums[num] == 1 and len(candidates) == 1 and candidates[0][0] not in seen:
                    h, net = candidates[0]
                    seen.add(h)
                    stats["number_only"] += 1
                else:
                    stats["unmapped"] += 1
            pd = build_pad(p, x0, y0, c, s, flip, a, num, names.get(num, ""), net)
            if net and netpts.get(net):
                stats["with_endpoints"] += 1
                if (round(pd[3] / 0.0254), round(pd[4] / 0.0254)) in netpts[net]:
                    stats["center_match"] += 1
            padlist.append(pd)
        for pid, (num, net) in pn.items():
            if pid in seen:
                continue
            if not net:
                stats["extra_blank"] += 1
            elif pid in fp.get("rows", {}).get("VIA", {}):
                stats["footprint_via"] += 1
            else:
                stats["unlinked"] += 1
                stats["extra_with_num"] += int(bool(num) and num in activeNums)
        if not fp:
            stats["missing_footprint"] += 1
        if not dev:
            stats["missing_device"] += 1
        if v.get("pinSwap"):
            stats["pin_swap"] += 1
        parts.append(
            {
                "ref": ref,
                "model": part,
                "value": value,
                "bom": bom,
                "footprint": fp.get("title", ""),
                "x": mm(x),
                "y": mm(y),
                "side": side,
                "angle": a,
                "pads": padlist,
            }
        )
    standalone = []
    for k, p in r["PAD"].items():
        standalone.append(
            build_pad(p, 0, 0, 1, 0, 1, 0, tostr(p.get("num")), "", tostr(p.get("netName")))
        )
    for p in [p for comp in parts for p in comp["pads"]] + standalone:
        if p[2]:
            nets[p[2]]["terminals"] += 1
    for k, v in r["NET"].items():
        if v.get("differentialName"):
            nets[id_value(k)]["diff"] = [v.get("differentialName"), bool(v.get("isPositiveNet"))]
    for n, st in nets.items():
        for p in ("layers", "widths"):
            st[p] = [[x, round(l, 4)] for x, l in st[p].most_common()]
        st["mm"] = round(st["mm"], 4)
    parts.sort(key=lambda p: key(p["ref"]))
    return {
        "uuid": d["id"],
        "title": d["title"],
        "board": d["meta"].get("board", ""),
        "assembly": name or "未分配板卡",
        "layers": layers,
        "parts": parts,
        "free": standalone,
        "tracks": routes,
        "vias": vias,
        "edges": edges,
        "net": dict(nets),
        "counts": dict(stats),
        "pour": [[o.get("netName"), o.get("layerId")] for o in r["POUR"].values() if o.get("netName")],
    }


def physical(ds):
    pins = pin_names(ds)
    return [pcb_model(ds, d, pins) for d in bytype(ds, "PCB").values()]
