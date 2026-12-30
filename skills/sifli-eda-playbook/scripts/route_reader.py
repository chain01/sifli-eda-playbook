"""Conservative static path candidates from the design file. No native connectivity or impedance claims."""

import json
import re
from collections import Counter, defaultdict, deque
from heapq import heappop, heappush
from itertools import count
from math import atan2, ceil, cos, dist, hypot, pi, radians, sin, tan
from statistics import median


def meta(d):
    return next(iter(d.get("META", {}).values()), {})


def hkeys(h):
    try:
        return json.loads(h)
    except Exception:
        return []


M = 0.0254


def mm(x, n=4):
    return round(float(x) * M, n) if isinstance(x, (float, int)) else None


def rn(x, n=3):
    return round(x, n) if x is not None else None


def fmt(x, n=3):
    return f"{x:.{n}f}".rstrip("0").rstrip(".") if x is not None else "—"


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def arc_len(a, b, ang):
    chord = dist(a, b)
    r = radians(abs(ang or 0))
    if chord < 1e-12 or r < 1e-5 or abs(sin(r / 2)) < 1e-10:
        return chord
    return chord * r / (2 * abs(sin(r / 2)))


def arc_points(a, b, ang, step=6):
    sweep = radians(ang or 0)
    if abs(sweep) <= 1e-7 or abs(tan(sweep / 2)) < 1e-10 or dist(a, b) < 1e-8:
        return [a, b]
    x, y = a
    u, v = b
    z = 0.5 / tan(sweep / 2)
    cx = (x + u) / 2 - (v - y) * z
    cy = (y + v) / 2 + (u - x) * z
    r = hypot(x - cx, y - cy)
    st = atan2(y - cy, x - cx)
    count = max(1, ceil(abs(ang) / step))
    splits = [j / count for j in range(1, count)]
    for k in range(-6, 7):
        t = (k * pi / 2 - st) / sweep
        if 0 < t < 1:
            splits.append(t)
    return (
        [a]
        + [(cx + r * cos(st + sweep * t), cy + r * sin(st + sweep * t)) for t in sorted(set(splits))]
        + [b]
    )


def decode(p, factor=M, step=6):
    if not p:
        return []
    if p[0] == "R":
        x, y, w, h = p[1:5]
        theta = radians(p[5] or 0)
        points = [
            (x + cos(theta) * dx - sin(theta) * dy, y + sin(theta) * dx + cos(theta) * dy)
            for dx, dy in [(0, 0), (w, 0), (w, -h), (0, -h), (0, 0)]
        ]
    elif p[0] == "CIRCLE":
        x, y, r = p[1:4]
        cnt = max(24, 4 * ceil(90 / step))
        points = [(x + r * cos(t * 2 * pi / cnt), y + r * sin(t * 2 * pi / cnt)) for t in range(cnt)]
        points.append(points[0])
    else:
        if type(p[0]) not in [int, float]:
            raise ValueError(("Path command", p[:14]))
        points = [(p[0], p[1])]
        i = 2
        mode = "L"
        while i < len(p):
            if isinstance(p[i], str):
                mode = p[i]
                i += 1
            if i >= len(p):
                break
            if mode == "L":
                points.append((p[i], p[i + 1]))
                i += 2
            elif mode in ("ARC", "CARC"):
                points.extend(arc_points(points[-1], (p[i + 1], p[i + 2]), p[i], step)[1:])
                i += 3
            else:
                raise ValueError(("Unexpected path", mode, p[:15]))
    return [(x * factor, y * factor) for x, y in points]


def group_paths(a):
    if not a:
        return []
    if isinstance(a[0], list):
        return a
    return [a]


def trace_xy(v):
    return ((v["startX"] * M, v["startY"] * M), (v["endX"] * M, v["endY"] * M))


def pair_overlap(left, right):
    # Same-layer straight segments, similar direction (within 0.25 deg), project and retain nearest nonnegative edge gap.
    # This is not a DRC or impedance estimator.
    bylay = defaultdict(list)
    for r in right:
        if r[5] == "LINE" and r[4] >= 0.12:
            bylay[r[0]].append(r)
    out = Counter()
    weighted = Counter()
    for layer, a, b, w, length, kind, ang in left:
        if kind != "LINE" or length < 0.12:
            continue
        ux = (b[0] - a[0]) / length
        uy = (b[1] - a[1]) / length
        candidates = []
        xs = set()
        for r in bylay[layer]:
            _, c, d, t, l, *_ = r
            cross = abs((d[0] - c[0]) * uy - (d[1] - c[1]) * ux) / l
            if cross > 0.0043634:
                continue
            ci = (c[0] - a[0]) * ux + (c[1] - a[1]) * uy
            di = (d[0] - a[0]) * ux + (d[1] - a[1]) * uy
            start = max(0, min(ci, di))
            end = min(length, max(ci, di))
            if end - start < 0.12:
                continue
            sep1 = (c[0] - a[0]) * uy - (c[1] - a[1]) * ux
            sep2 = (d[0] - a[0]) * uy - (d[1] - a[1]) * ux
            mid = (start + end) / 2
            sep = abs(sep1 + (sep2 - sep1) * (mid - ci) / (di - ci))
            gap = sep - (w + t) / 2
            if gap < -0.0005 or gap > 0.8:
                continue
            candidates.append((start, end, max(0, gap), w, t))
            xs.update([start, end])
        xs = sorted(xs)
        for s, e in zip(xs, xs[1:]):
            distances = [(gap, lw, rw) for i, j, gap, lw, rw in candidates if i <= s and e <= j]
            if not distances:
                continue
            gap, lw, rw = min(distances)
            weighted[(rn(lw, 4), rn(rw, 4), rn(gap, 3))] += e - s
            out[rn(gap, 3)] += e - s
    matched = sum(out.values())
    return {
        "parallel_mm": rn(matched),
        "modal_gap_mm": out.most_common(1)[0][0] if out else None,
        "modal_gap_length_mm": rn(out.most_common(1)[0][1]) if out else 0.0,
        "segments_sample": [
            {"p_width_mm": lw, "n_width_mm": rw, "edge_gap_mm": gap, "overlap_mm": rn(overlap)}
            for (lw, rw, gap), overlap in weighted.most_common(5)
        ],
    }


def quantile(values):
    if not values:
        return {}
    arr = sorted(values)
    return {"min": rn(arr[0]), "median": rn(median(arr)), "max": rn(arr[-1]), "n": len(arr)}


def layer_tag(lid, ids):
    return "L" + str(ids.index(lid) + 1) if lid in ids else "ALL" if lid == 12 else str(lid)


def track_stream(b, ids):
    for k in ("LINE", "ARC"):
        for v in b.get(k, {}).values():
            lid = v.get("layerId")
            if lid not in ids:
                continue
            p, q = trace_xy(v)
            ang = v.get("angle", 0) if k == "ARC" else 0
            length = arc_len(p, q, ang)
            yield (
                (v.get("netName") or ""),
                (lid, p, q, float(v.get("width", 0) or 0) * M, length, k, ang),
            )


def via_info(b, ids):
    spans = {}
    for h, v in b.get("RULE", {}).items():
        if hkeys(h)[1] == "BLIND":
            for span in v.get("ruleContext", {}).get("blinds", {}).get("content", []) or []:
                spans[span["name"]] = (span["staLayerId"], span["endLayerId"])
    for k, v in b.get("VIA", {}).items():
        typ = v.get("viaType", "NORMAL")
        requested = spans.get(v.get("ruleName"))
        layers = (
            requested if requested or typ == "BLIND" else (ids[0], ids[-1]) if len(ids) >= 2 else None
        )
        if layers and any(lid not in ids for lid in layers):
            layers = None
        source = (
            "跨度未知"
            if not layers
            else "盲埋孔规则"
            if typ == "BLIND"
            else "类型与盲埋孔规则冲突"
            if requested
            else "常规孔按顶底层估计"
        )
        yield {
            "id": k,
            "net": v.get("netName") or "",
            "x": v["centerX"] * M,
            "y": v["centerY"] * M,
            "hole_mm": mm(v["holeDiameter"]),
            "diameter_mm": mm(v["viaDiameter"]),
            "type": typ,
            "span": layers,
            "span_source": source,
            "rule": v.get("ruleName", ""),
        }


def cu_layers(b):
    layer = {
        int(hkeys(h)[1]): v
        for h, v in b.get("LAYER", {}).items()
        if v.get("layerType")
        in ("TOP", "BOTTOM", "SIGNAL", "PLANE", "POWER", "INNER", "INNER_PLANE", "GROUND")
    }
    stack = {int(hkeys(h)[1]): v for h, v in b.get("LAYER_PHYS", {}).items()}
    used = set(
        int(v["layerId"])
        for k in ("POUR", "VIA", "ARC", "LINE", "COMPONENT", "FILL")
        for v in b.get(k, {}).values()
        if v.get("layerId") and (v["layerId"] in (1, 2) or 15 <= v["layerId"] <= 46)
    )
    ids = {lid for lid, v in layer.items() if v.get("use")} | used
    if not ids:
        ids = set(stack) & set(layer)
    order = lambda lid: stack.get(lid, {}).get(
        "zIndex", -1 if lid == 1 else 100000 if lid == 2 else lid
    )
    return sorted(ids, key=order), layer, stack


def open_poly(b, ids, n=None):
    # Open stroked polylines are separate from normal track records.
    for k, v in b.get("POLY", {}).items():
        layer = v.get("layerId")
        net = v.get("netName") or ""
        if layer not in ids or n is not None and net != n:
            continue
        path = v.get("path") or []
        width = mm(v.get("width"), 7)
        if len(path) < 5 or not width or path[2] not in ("L", "ARC") or path[:2] == path[-2:]:
            continue
        if path[2] == "ARC" and len(path) == 6:
            start = tuple(x * M for x in path[:2])
            end = tuple(x * M for x in path[-2:])
            ang = path[3]
            yield net, k, (layer, start, end, width, arc_len(start, end, ang), "ARC", ang)
        elif path[2] == "L" and all(isinstance(p, (int, float)) for p in path[3:]):
            pts = decode(path)
            for p, q in zip(pts, pts[1:]):
                yield net, k, (layer, p, q, width, dist(p, q), "LINE", 0)


GND_RE = re.compile(r"^(?:GND|DGND|AGND|PGND|SGND|\w+_GND|GND_\w+|GNDA|GNDD|VSS|0)$", re.I)
POWER_RE = re.compile(
    r"^(?:(?:[+-]?\d+(?:[.]\d+)?V\d*(?:$|_))|(?:A|D|P|IO)?V(?:CC|DD|BAT|SS|BUS|IN|OUT|SYS|EXT|IO|MEM|USB|MAIN|LDO|BAT|CORE|DC|REF|PP)|PWR(?:$|_\d)|\+?VBAT|VBUS|DCIN|VBUS|BAT\+|(?:LCD|SD|USB|TF|SDIO|SPI|EMMC|WIFI|VDDIO)_?(?:VDD|VBAT|VBUS|VCC|\dV))",
    re.I,
)


def gnd(n):
    return bool(GND_RE.search(n or ""))


def pwr(n):
    return gnd(n) or bool(POWER_RE.search(n or ""))


def name(s):
    return str(s).strip() if s is not None else ""


def classify_part(c):
    t = c["part"].upper()
    f = c["footprint"].upper()
    r = c["ref"].upper()
    if re.search(r"^(?:PAD-|MODULE_)?SF32LB(?:52|55|56|57|58)", t) and not re.search(
        r"SOCK|TEST|ADAPTER", t
    ):
        if re.search("MODULE|MOD[-_ ]?|LGA[_ -]?(?:36|29)", f) or re.search(r"-MOD(?:[-_ ]|$)", t):
            return "模组"
        if re.search(r"(?:QFN|BGA|WLCSP|FCBGA|LGA|CSP)", f):
            return "芯片"
        return "待核封装"
    if (
        re.search(r"XTAL|CRYSTAL|SMD-?OSC|OSCILLATOR", f + " " + t)
        or re.match(r"^Y\d+", r)
        or (
            re.match(r"^X\d+", r) and re.search(r"(?:MHZ|KHZ|32\.768)", str(c.get("value", "")).upper())
        )
    ):
        return "晶振候选"
    if re.search(
        r"(?:^|[-_\s])ANT(?:ENNA)?(?:$|[ _-])|IPEX|U\.FL|SMA-KE|ADWH00", f + " " + t
    ) or re.match(r"^(?:ANT|SMA)\d+", r):
        return "天线端候选"
    if (
        re.search(r"USB[-_A-C0-9 ]|TYPE[ _-]?C", f)
        or re.match(r"^USB\d+", r)
        or re.search(r"^(?:TYPE[ _-]?C|USB-[ABC])", t)
    ):
        return "USB 接口候选"
    if re.match(r"^(?:R|C|L|FB|RT)\d+$", r):
        return re.match(r"^([A-Z]+)", r).group(1)
    if re.match(r"^(?:CN|JP|J|P|TOP|H|FH|CON|FPC)\d+", r) or re.search(
        r"FPC|HDR-|CON[-_]|NGFF-|TFP0|MICRO-?SD|PCB_TF_CARD", f + " " + t
    ):
        return "接口候选"
    if re.match(r"^(?:TP|TST|TEST)\d+", r):
        return "测试点"
    return "其他"


def attrmap(doc):
    a = defaultdict(dict)
    for o in doc.get("ATTR", {}).values():
        a[o.get("parentId")][o.get("key")] = o.get("value")
    return a


def pad_label(row, with_pin=False):
    z = row["ref"] + "." + row["num"] if row["num"] else row["ref"]
    if with_pin and row["pin"]:
        z += "(" + row["pin"] + ")"
    return z


def transform(c, x, y):
    ox, oy = c["fp_origin"]
    dx = (x - ox) * M
    dy = (y - oy) * M * (-1 if c["layer"] == 2 else 1)
    th = radians(c.get("angle") or 0)
    return (c["x_mm"] + dx * cos(th) - dy * sin(th), c["y_mm"] + dx * sin(th) + dy * cos(th))


def decode_parts(b, d):
    attr = attrmap(b)
    parts = {}
    lookup = defaultdict(list)
    extra = []
    symcache = {}
    missing = Counter()
    labels = Counter()
    for oid, x in b.get("COMPONENT", {}).items():
        a = attr.get(oid, {})
        device = meta(d.get("DEVICE", {}).get(a.get("Device"), {}))
        da = device.get("attributes") or {}
        fpid = a.get("Footprint") or da.get("Footprint")
        foot = d.get("FOOTPRINT", {}).get(fpid) or {}
        fp = meta(foot).get("title") or ""
        if not fp:
            missing["footprint"] += 1
        if not device:
            missing["device"] += 1
        sid = da.get("Symbol")
        if sid not in symcache:
            sym = d.get("SYMBOL", {}).get(sid, {})
            symcache[sid] = {
                str(v.get("Pin Number")): name(v.get("Pin Name"))
                for v in attrmap(sym).values()
                if "Pin Number" in v
            }
        t = name(device.get("title") or da.get("Manufacturer Part"))
        if not t and x.get("attrs", {}).get("DeviceName"):
            try:
                t = json.loads(x.get("attrs", {})["DeviceName"]).get("name", "")
            except Exception:
                pass
        r = name(a.get("Designator")) or ("@" + oid[:8])
        c = {
            "ref": r,
            "part": t,
            "footprint": fp,
            "value": name(da.get("Value")),
            "layer": x.get("layerId"),
            "x_mm": mm(x.get("x")),
            "y_mm": mm(x.get("y")),
            "angle": x.get("angle"),
            "pins": symcache[sid],
            "nets": [],
            "pad_data": foot.get("PAD", {}),
            "primitive": oid,
        }
        cv = next(iter(foot.get("CANVAS", {}).values()), {})
        c["fp_origin"] = (cv.get("originX") or 0, cv.get("originY") or 0)
        for typ in ("POLY", "LINE", "ARC", "FILL"):
            for shape in foot.get(typ, {}).values():
                if shape.get("layerId") != 11:
                    continue
                if typ in ("LINE", "ARC"):
                    points = [
                        arc_points(
                            (shape["startX"], shape["startY"]),
                            (shape["endX"], shape["endY"]),
                            shape.get("angle", 0),
                        )
                    ]
                else:
                    points = [decode(ptr, factor=1.0) for ptr in group_paths(shape.get("path"))]
                for pp in points:
                    if len(pp) >= 2:
                        extra.append([transform(c, x, y) for x, y in pp])
        c["kind"] = classify_part(c)
        parts[oid] = c
        labels[r] += 1
    for h, v in b.get("PAD_NET", {}).items():
        p = hkeys(h)
        if len(p) < 3:
            missing["bad_pad_net_id"] += 1
            continue
        oid = p[1]
        k = str(p[2])
        net = v.get("padNet") or ""
        if not net:
            continue
        if oid not in parts:
            missing["orphan_pad_net"] += 1
            continue
        c = parts[oid]
        symbol = c["pins"].get(k, "")
        footpad = c["pad_data"].get(str(p[3])) if len(p) > 3 else None
        if not footpad:
            # Only fall back when the matching pad is unambiguous.
            candidates = [x for x in c["pad_data"].values() if str(x.get("num")) == k]
            footpad = candidates[0] if len(candidates) == 1 else None
        if not footpad:
            missing["pad_shape_missing"] += 1
        a = {"ref": c["ref"], "num": k, "net": net, "id": oid, "pin": symbol, "kind": c["kind"]}
        if (
            footpad
            and c.get("x_mm") is not None
            and footpad.get("centerX") is not None
            and footpad.get("centerY") is not None
        ):
            a["xy"] = transform(c, footpad["centerX"], footpad["centerY"])
            fl = footpad.get("layerId")
            a["layer"] = (3 - fl if c.get("layer") == 2 else fl) if fl in (1, 2) else fl
            a["fp_pad"] = footpad
        lookup[net].append(a)
        c["nets"].append(a)
    for h, v in b.get("PAD", {}).items():
        n = v.get("netName") or ""
        if not n:
            continue
        lookup[n].append(
            {
                "ref": "PAD",
                "num": name(v.get("num")),
                "net": n,
                "id": "pad-" + h,
                "pin": "",
                "kind": "独立焊盘",
                "xy": (v["centerX"] * M, v["centerY"] * M),
                "layer": v.get("layerId"),
                "fp_pad": v,
            }
        )
    duplicates = [k for k, n in labels.items() if n > 1]
    return parts, lookup, dict(missing, duplicate_refs=duplicates), extra


def hist(segs):
    counts = Counter()
    lengths = Counter()
    for layer, p, q, w, l, *_ in segs:
        w = rn(w, 4)
        counts[w] += 1
        lengths[w] += l
    return [{"width_mm": w, "length_mm": rn(v), "count": counts[w]} for w, v in lengths.most_common()]


def trace_stats(segs):
    ws = hist(segs)
    lengths = Counter()
    counts = Counter()
    for lid, p, q, w, l, *_ in segs:
        lengths[lid] += l
        counts[lid] += 1
    return {
        "segments": len(segs),
        "length_mm": rn(sum(lengths.values())),
        "widths_mm": sorted({w["width_mm"] for w in ws}),
        "dominant_width_mm": ws[0]["width_mm"] if ws else None,
        "layers": sorted(counts, key=lambda k: (k == 2, k)),
        "by_layer_mm": {str(k): rn(x) for k, x in lengths.items()},
    }


def capture_segment(v):
    l, p, q, w, s, k, a = v
    return {
        "layer": l,
        "from_mm": [rn(z) for z in p],
        "to_mm": [rn(z) for z in q],
        "width_mm": rn(w, 4),
        "length_mm": rn(s),
        "type": k,
    }


def nkey(s):
    return tuple((1, int(x)) if x.isdigit() else (0, x) for x in re.split(r"(\d+)", s))


class Board:
    def __init__(self, i, d, uid):
        self.i = i
        self.uuid = uid
        b = self.b = d["PCB"][uid]
        m = meta(b)
        self.out = o = {
            "uuid": uid,
            "title": m.get("title", ""),
            "board_uuid": m.get("board", ""),
            "board_name": meta(d.get("BOARD", {}).get(m.get("board"), {})).get("title", ""),
        }
        ids, layer, stack = cu_layers(b)
        self.ids = ids
        components, padmap, issues, extra = decode_parts(b, d)
        self.comps = components
        self.pads = padmap
        self.traces = traces = defaultdict(list)
        self.allsegs = ss = []
        self.by_layer = bylayer = defaultdict(list)
        self.vias = vs = list(via_info(b, ids))
        self.viaby = byvia = defaultdict(list)
        for v in vs:
            byvia[v["net"]].append(v)
        for net, segment in track_stream(b, ids):
            traces[net].append(segment)
            ss.append(segment)
            bylayer[segment[0]].append(segment)
        histo = hist(ss)
        self.core = core = [c for c in components.values() if c["kind"] in ("芯片", "模组", "待核封装")]
        self.usb = [c for c in components.values() if c["kind"] == "USB 接口候选"]
        self.xtal = [c for c in components.values() if c["kind"] == "晶振候选"]
        self.antenna = [c for c in components.values() if c["kind"] == "天线端候选"]
        # Copper evidence for routing. A single primitive does not confirm connectivity.
        zones = defaultdict(list)
        for t in ["POUR", "FILL", "POLY"]:
            for v in b.get(t, {}).values():
                if v.get("layerId") in ids and v.get("netName"):
                    zones[v["netName"]].append([t, v["layerId"]])
        self.zones = zones
        self.decl = decl = {
            hkeys(k)[1]: x for k, x in b.get("NET", {}).items() if len(hkeys(k)) >= 2 and hkeys(k)[1]
        }
        netnames = sorted(
            (set(decl) | set(traces) | set(padmap) | set(zones) | set(byvia)) - {""}, key=nkey
        )
        self.nets = nets = {}
        for n in netnames:
            att = decl.get(n, {})
            row = trace_stats(traces[n])
            row.update(
                pads=len(padmap[n]),
                logical_pin_count=len({(p["id"], p["num"]) for p in padmap[n]}),
                vias=len(byvia[n]),
            )
            if padmap[n]:
                row["terminals"] = [pad_label(k) for k in padmap[n]]
            if att.get("differentialName"):
                row.update(
                    diff_group=att.get("differentialName"), positive_flag=att.get("isPositiveNet")
                )
            if att.get("equalLengthGroupName"):
                row.update(eq_group=att["equalLengthGroupName"])
            if zones[n]:
                row["copper_objects"] = zones[n]
            if byvia[n] and n != "GND":
                row["via_gnd_nearest_mm"] = quantile(
                    [v["nearest_ground"] for v in byvia[n] if "nearest_ground" in v]
                )
            nets[n] = row


def pcs(p):
    return {k: p.get(k) for k in ["ref", "num", "net", "pin", "kind"]}


def unique(seq):
    return list(dict.fromkeys(seq))


def pad_terminals(a, n):
    return unique([pad_label(p) for p in a.pads[n]])


def netwrap(a, n):
    data = a.nets.get(n, {})
    return {
        "net": n,
        "terminals": pad_terminals(a, n),
        "route_length_mm": data.get("length_mm", 0),
        "widths_mm": data.get("widths_mm", []),
        "trace_layers": data.get("layers", []),
        "vias": data.get("vias", 0),
    }


def compact_route(a, ns):
    ns = unique(ns)
    allss = [x for n in ns for x in a.traces[n]]
    return {
        **trace_stats(allss),
        "nets": ns,
        "vias": sum(len(a.viaby[n]) for n in ns),
        "with_trace_nets": sum(bool(a.traces[n]) for n in ns),
    }


def linegaps(a, n):
    via = [v for v in a.viaby[n] if "nearest_ground" in v]
    if not via:
        return None
    z = max(via, key=lambda v: v["nearest_ground"])
    return {
        "signal_xy_mm": [rn(z["x"]), rn(z["y"])],
        "ground_xy_mm": z["nearest_ground_xy"],
        "distance_mm": z["nearest_ground"],
    }


def differential(a):
    groups = defaultdict(list)
    candidates = {}
    issues = []
    for n, x in a.decl.items():
        if x.get("differentialName"):
            groups[x["differentialName"]].append(n)

    def plusnet(n):
        return bool(re.search(r"(?:D\+|DP|CLKP|D\dP|_IP|_UP\+)$", n, re.I))

    def minusnet(n):
        return bool(re.search(r"(?:D-|DM|DN|CLKN|D\dN|_IN|_UP-)$", n, re.I))

    def name_kind(n):
        if re.search(r"(?:DSI|MIPI)_(?:D\d|CLK)[PN]$", n, re.I):
            return "DSI"
        if re.search(r"(?:USB\d*|(?:^|_)CH)_?D[PNM+-]$|^D[PMN+-]$", n, re.I):
            return "USB"
        return "其它差分组"

    for group, ns in groups.items():
        if len(ns) != 2:
            issues.append({"group": group, "nets": ns, "issue": "差分组网数不等于 2"})
            continue
        p, n = sorted(
            ns, key=lambda k: (not plusnet(k), minusnet(k), not a.decl[k].get("isPositiveNet"), k)
        )
        typ = name_kind(p)
        if typ == "其它差分组":
            if "USB" in group.upper():
                typ = "USB"
            if "DSI" in group.upper():
                typ = "DSI"
        flags = [a.decl[k].get("isPositiveNet") for k in [p, n]]
        if plusnet(p) and minusnet(n) and flags != [True, False]:
            issues.append(
                {
                    "group": group,
                    "nets": [p, n],
                    "issue": "正负元数据与网络名次序不符",
                    "positive_flags": flags,
                }
            )
        elif flags[0] == flags[1]:
            issues.append(
                {"group": group, "nets": [p, n], "issue": "两网正负标志相同", "positive_flags": flags}
            )
        candidates[frozenset(ns)] = {
            "pair_type": typ,
            "p": p,
            "n": n,
            "group": group,
            "source": "工程差分组",
        }
    norm = defaultdict(list)
    for n in a.nets:
        typ = name_kind(n)
        if typ == "其它差分组":
            continue
        key = re.sub(r"^P[ABC]_\d+_", "", n.upper())
        norm[typ, key[:-1]].append(n)
    for (typ, key), ns in norm.items():
        if len(ns) != 2:
            continue
        p, n = sorted(ns, key=lambda s: not plusnet(s))
        if not plusnet(p) or not minusnet(n):
            continue
        if frozenset(ns) not in candidates:
            candidates[frozenset(ns)] = {
                "pair_type": typ,
                "p": p,
                "n": n,
                "group": None,
                "source": "配对网名",
            }
    # Use connector pin labels only when the same component supplies a unique D+ and D- network. No pin-mux extrapolation.
    for c in a.usb:
        pp = {
            x["net"] for x in c["nets"] if re.fullmatch(r"(?:USB_?)?(?:D\+|DP)(?:\d)?", x["pin"], re.I)
        }
        nn = {
            x["net"]
            for x in c["nets"]
            if re.fullmatch(r"(?:USB_?)?(?:D-|DN|DM)(?:\d)?", x["pin"], re.I)
        }
        if len(pp) != 1 or len(nn) != 1:
            continue
        p, n = next(iter(pp)), next(iter(nn))
        key = frozenset([p, n])
        if p == n or pwr(n) or pwr(p):
            continue
        if key not in candidates:
            candidates[key] = {
                "pair_type": "USB",
                "p": p,
                "n": n,
                "group": None,
                "source": c["ref"] + " 信号脚名",
            }
        elif candidates[key]["pair_type"] == "其它差分组":
            candidates[key]["pair_type"] = "USB"
        if candidates[key]["p"] != p and candidates[key]["source"] == "工程差分组":
            issues.append(
                {
                    "group": candidates[key]["group"],
                    "nets": [p, n],
                    "issue": "接口脚名与差分正负元数据需核对",
                }
            )
        candidates[key]["usb_port"] = c["ref"]
    out = []
    for v in candidates.values():
        p, n = v["p"], v["n"]
        l = a.nets[p]
        r = a.nets[n]
        left = a.traces[p]
        right = a.traces[n]
        paired = bool(left and right)
        stats = pair_overlap(left, right)
        lp = sum(s[4] for s in left)
        ln = sum(s[4] for s in right)
        v.update(
            p_length_mm=rn(lp),
            n_length_mm=rn(ln),
            delta_mm=rn(abs(lp - ln)) if paired else None,
            p_vias=l["vias"],
            n_vias=r["vias"],
            p_terminals=pad_terminals(a, p),
            n_terminals=pad_terminals(a, n),
            p_widths_mm=l["widths_mm"],
            n_widths_mm=r["widths_mm"],
            p_layers=l["layers"],
            n_layers=r["layers"],
            paired_trace=paired,
            **stats,
        )
        v["multi_terminal"] = len(v["p_terminals"]) > 2 or len(v["n_terminals"]) > 2
        v["signal_ground_vias"] = {k: linegaps(a, k) for k in [p, n] if a.viaby[k]}
        out.append(v)
    return out, issues


def group_name(n):
    s = n.upper()
    if m := re.match(r"^(S[AB])_?\d+_(MPI\d+)_(?:CLK|CS\d*|D\d+|IO\d+)$", s):
        return m[1] + "_" + m[2]
    s = re.sub(r"^P[ABC]_?\d+_", "", s)
    if re.search(r"DPI_[RGB][0-7]_TE$", s):
        s = s[:-3]
    if re.search(r"LCD_QSPI_D[0-3]_DC#?$", s):
        s = s.split("_DC")[0]
    if re.fullmatch(r"(?:EDP|EPD)_(?:D\d+|CLK|CKV|CPV|GMODE|LE|OE|SPH|SPV|STV)", s):
        return s[:3] + " 并行"
    if re.fullmatch(r"(?:CTP|TP|TPS)_S(?:DA|CL)", s):
        return s.split("_")[0] + "_SCL/SDA"
    if m := re.fullmatch(r"^(LCDC\d+_Q?SPI)_(?:CLK|CS\d*|D\d+|IO\d+)$", s):
        return m[1]
    for rg, fn in [
        (
            r"^(MPI\d+|QSPI\d*|SPI\d+)_(?:CLK|SCLK|CS\d*|D\d+|DQ\d+|IO\d+|DI|DO|MISO|MOSI|SCK)$",
            lambda m: m[1],
        ),
        (
            r"^(SDIO\d*|SD\d*|EMMC\d*|TF)_?(?:CLK|CMD|D[0-9]+|DATA[0-9]+|CLKIN|SCLK|DAT[0-9]+|DIO[0-9]+)$",
            lambda m: m[1],
        ),
        (
            r"^(?:LCD[C\d]*_)?(?:DPI_|RGB_?)?(?:[RGB][0-7]|HSYNC|VSYNC|PCLK|DE|HS|VS)$",
            lambda m: "DPI/RGB",
        ),
        (r"^(?:LCD[C\d]*_)?(?:DPI|RGB)_?(?:P?CLK|DE|VSYNC|HSYNC)$", lambda m: "DPI/RGB"),
        (
            r"^(?:LCD[C\d]*_?)(?:Q?SPI_)?(?:D[0-9]+|CS\d*|SDI|SDO|CL[K]|SCLK|SCK|SDA|SCL|PCLK|CLK)$",
            lambda m: "LCD",
        ),
        (r"^(?:LCD_)?(?:DSI|MIPI)_(?:CLK|D\d)[PN]$", lambda m: "DSI"),
        (
            r"^(I2S\d*|PDM\d*|IIS\d*|PCM\d*)_(?:MCLK|BCLK|LRCK|CLK|DI|DO|DAT|D[0-9]+|SCLK|SDO|SCK|SDI|DATA|LRC|LRCLK|WS|DATA[0-9]+)$",
            lambda m: m[1],
        ),
        (r"^((?:DBG_)?UART\d*)_?(?:TXD|RXD|TX|RX|CTS|RTS)$", lambda m: m[1]),
        (r"^(.*I2C\d*)_?(?:SDA|SCL)$", lambda m: m[1]),
        (r"^(?:DBG_)?(?:SWCLK|SWDIO)$", lambda m: "SWD"),
        (r"^(?:LCD_)?SD(?:IO)?_?(?:D[A-Z]*\d+|CLK|CMD)$", lambda m: "SD"),
    ]:
        m = re.fullmatch(rg, s)
        if m:
            return fn(m)
    return None


def buses(a):
    groups = defaultdict(list)
    for n in a.nets:
        if g := group_name(n):
            groups[g].append(n)
        if x := a.decl.get(n, {}).get("equalLengthGroupName"):
            groups["等长组 " + x].append(n)
    if "DPI/RGB" in groups:
        rgb = groups["DPI/RGB"]
        if len(rgb) < 6 or len({m[1] for n in rgb if (m := re.search(r"([RGB])[0-7]$", n, re.I))}) < 2:
            del groups["DPI/RGB"]
        else:
            for n in list(groups.get("LCD", [])):
                if n.upper() in {"LCD_CLK", "LCDCLK", "LCD_PCLK", "LCDPCLK"}:
                    rgb.append(n)
                    groups["LCD"].remove(n)
            if "CLK" in a.nets and not any(x.endswith("CLK") for x in rgb):
                rgb.append("CLK")
    if {"PA_14_CLK", "PA_15_CMD", "PA_16_D0"} <= set(a.nets):
        groups["PA_CLK/CMD/D"] = [n for n in a.nets if re.fullmatch(r"PA_\d+_(CLK|CMD|D[0-3])", n)]
    if "CMD" in a.nets and "CLK" in a.nets and "DAT0" in a.nets:
        groups["CLK/CMD/DAT"] = [n for n in a.nets if re.fullmatch(r"CLK|CMD|DAT\d+", n)]
    out = []
    for name, ns in groups.items():
        if len(ns) < 2:
            continue
        ns = sorted(ns, key=nkey)
        traced = [n for n in ns if a.traces[n]]
        if traced:
            short = min(traced, key=lambda n: a.nets[n]["length_mm"])
            long = max(traced, key=lambda n: a.nets[n]["length_mm"])
            mi = a.nets[short]["length_mm"]
            ma = a.nets[long]["length_mm"]
            span = rn(ma - mi)
        else:
            short = long = mi = ma = span = None
        out.append(
            {
                "group": name,
                "nets": ns,
                "nets_count": len(ns),
                "with_trace": len(traced),
                "shortest_net": short,
                "longest_net": long,
                "short_mm": mi,
                "long_mm": ma,
                "range_mm": span if len(traced) > 1 else None,
                "vias": sum(a.nets[n]["vias"] for n in ns),
                "multi_endpoint_nets": [n for n in ns if len(pad_terminals(a, n)) > 2],
            }
        )
    return sorted(out, key=lambda r: (-r["nets_count"], r["group"]))


def comp_near(c, d):
    if any(p.get("x_mm") is None for p in [c, d]):
        return None
    return rn(hypot(c["x_mm"] - d["x_mm"], c["y_mm"] - d["y_mm"]))


def xy_dist(p, q):
    return rn(dist(p["xy"], q["xy"])) if p.get("xy") and q.get("xy") else None


def oscillator(a):
    rows = []
    for y in a.xtal:
        for yp in y["nets"]:
            n = yp["net"]
            if pwr(n) or yp["pin"].upper() in {"VDD", "VCC"}:
                continue
            matches = []
            for cp in a.pads[n]:
                if cp["id"] == y["primitive"]:
                    continue
                if re.search(
                    r"XTAL(?:48M|32K)?_(?:XI|XO)|^X(?:IN|OUT|I|O)\d*$|^OSC_(?:IN|OUT)$|^XTAL_(?:IN|OUT|P|N)$|^XTAL[01]$",
                    cp["pin"],
                    re.I,
                ):
                    matches.append((cp, None))
            if not matches:
                for p in a.pads[n]:
                    if p["kind"] not in {"R", "L"}:
                        continue
                    r = a.comps[p["id"]]
                    nextnets = unique(
                        [q["net"] for q in r["nets"] if q["net"] != n and not pwr(q["net"])]
                    )
                    if len(nextnets) != 1:
                        continue
                    for q in a.pads[nextnets[0]]:
                        if re.search(
                            r"XTAL(?:48M|32K)?_(?:XI|XO)|^X(?:IN|OUT|I|O)\d*$|^OSC_(?:IN|OUT)$|^XTAL_(?:IN|OUT|P|N)$|^XTAL[01]$",
                            q["pin"],
                            re.I,
                        ):
                            matches.append((q, r["ref"]))
            basis = "芯片脚功能"
            if not matches:
                matches = [(q, None) for q in a.pads[n] if q["kind"] == "芯片"]
                basis = "同网唯一芯片，复用待核"
            matches = list({(x["id"], x["num"], x["net"], r): (x, r) for x, r in matches}.values())
            if len(matches) == 1:
                cp, series = matches[0]
                cc = a.comps.get(cp["id"])
                ns = unique([n, cp["net"]])
                cpu = pad_label(cp)
                pin = cp["pin"]
                core = cc["part"]
                gap = xy_dist(yp, cp)
                center = comp_near(y, cc)
            else:
                series = cp = cpu = pin = core = gap = center = None
                ns = [n]
            label = [pad_label(p) for k in ns for p in a.pads[k]]
            attached = unique(
                [
                    p["ref"]
                    for k in ns
                    for p in a.pads[k]
                    if p["id"] != y["primitive"]
                    and (not cp or p["id"] != cp["id"])
                    and p["ref"] != series
                ]
            )
            payload = compact_route(a, ns)
            record = {
                "ref": y["ref"],
                "pin": yp["num"],
                "part": y["part"],
                "value": y["value"],
                "chip": core,
                "chip_pin": cpu,
                "chip_pin_name": pin,
                "series": series,
                "other_refs": attached,
                "terminals": unique(label),
                "center_mm": center,
                "pad_projected_mm": gap,
                **payload,
            }
            record.update(
                xtal_pin_name=yp["pin"],
                match_basis=("经串接器件识别" if series else basis)
                if record["chip_pin"]
                else "未识别唯一芯片",
            )
            if yp["pin"].upper() in ("GND", "VSS"):
                record["symbol_label_note"] = "库脚名为地，实际为非地网，查封装与器件手册"
            if payload["vias"]:
                record["ground_via_max_mm"] = max(
                    (v["nearest_ground"] for k in ns for v in a.viaby[k] if "nearest_ground" in v),
                    default=None,
                )
            rows.append(record)
    return rows


def core_signals(a):
    selected = []
    for c in a.core:
        if c["kind"] == "模组":
            continue
        for cp in c["nets"]:
            n = cp["net"]
            pin = cp["pin"].upper()
            cls = None
            if re.fullmatch(r"ANT|BRF_ANT|RF_ANT|RFIO|RF_IO|RF_P|LNA_IN", pin):
                cls = "RF"
            elif re.fullmatch(r"BUCK\d*_(?:LX|SW|VSW)", pin):
                cls = "BUCK-SW"
            elif re.fullmatch(r"BUCK\d*_(?:VOUT|FB)", pin):
                cls = "BUCK-FB"
            elif re.fullmatch(r"(?:VCC|PVDD|VBAT|VBATS|VBUS|SYS_VBAT|VIN)", pin):
                cls = "主供电"
            elif re.search(r"^(?:AVDD|VDD)(?:\d+)?(?:_|IO)", pin) and not gnd(n):
                cls = "供电域"
            if not cls:
                continue
            targets = [
                p
                for p in a.pads[n]
                if p["id"] != cp["id"] and p["kind"] in {"R", "C", "L", "FB", "天线端候选"}
            ]
            gaps = [(xy_dist(cp, p), pad_label(p)) for p in targets if xy_dist(cp, p) is not None]
            nearest = min(gaps) if gaps else (None, None)
            row = dict(
                kind=cls,
                ref=c["ref"],
                part=c["part"],
                pin=cp["num"],
                pin_name=cp["pin"],
                net=n,
                nearest_passive=nearest[1],
                pad_projected_mm=nearest[0],
                others=unique([p["ref"] for p in targets])[:10],
            )
            if cls in ["BUCK-SW", "BUCK-FB"]:
                inds = [p for p in targets if p["kind"] == "L"]
                if inds:
                    row.update(inductor=pad_label(inds[0]), inductor_gap_mm=xy_dist(cp, inds[0]))
            if a.traces[n]:
                seg = min(a.traces[n], key=lambda v: v[3])
                row["narrow_segment"] = capture_segment(seg)
            selected.append(row)
    return list({(x["ref"], x["pin"], x["net"]): x for x in selected}.values())


def rf_walk(a, launch):
    # Topological candidate paths through two-terminal passives. Never assume options actually fitted.
    sources = unique([r["net"] for r in launch if r["kind"] == "RF" and not pwr(r["net"])])
    rows = []
    for src in sources:
        q = deque([(src, [], [src])])
        seen = set()
        while q:
            n, parts, nets = q.popleft()
            if n in seen:
                continue
            seen.add(n)
            for p in a.pads[n]:
                if p["kind"] == "天线端候选":
                    c = a.comps[p["id"]]
                    near = []
                    rows.append(
                        {
                            "launch": src,
                            "port": pad_label(p),
                            "part": c["part"],
                            "via_components": parts,
                            "near_keepout": near,
                            **compact_route(a, nets),
                        }
                    )
                if len(parts) >= 6 or p["kind"] not in {"L", "C", "R", "FB"}:
                    continue
                passive = a.comps[p["id"]]
                choices = unique(
                    [v["net"] for v in passive["nets"] if v["net"] != n and not pwr(v["net"])]
                )
                if len(choices) != 1:
                    continue
                k = choices[0]
                if k not in seen:
                    q.append((k, parts + [p["ref"]], nets + [k]))
    return list({(r["port"], tuple(r["nets"]), tuple(r["via_components"])): r for r in rows}.values())


def enrich(a):
    o = a.out
    o["pairs"], o["pair_issues"] = differential(a)
    o["buses"] = buses(a)
    o["crystal_signals"] = oscillator(a)
    o["chip_signals"] = core_signals(a)
    o["rf_candidates"] = rf_walk(a, o["chip_signals"])
    o["power_nets"] = sorted(
        [n for n in a.nets if pwr(n) and not gnd(n)], key=lambda n: -a.nets[n]["length_mm"]
    )
    return o


TRACE_TOL = 0.001
LAND_TOL = 0.01
MAX_OFFSET = 0.5
JOIN_TOL = 0.010


def distance_xy(xy, point):
    return hypot(xy[0] - point[0], xy[1] - point[1])


def rad_pad(pad):
    q = pad.get("fp_pad") or {}
    shape = q.get("defaultPad") or {}
    if shape.get("padType") not in ("RECT", "OVAL", "ELLIPSE", "ROUND", "CIRCLE"):
        return None
    if hypot(q.get("padOffsetX", 0) or 0, q.get("padOffsetY", 0) or 0) * M > 0.001 or q.get(
        "specialPad"
    ):
        return None
    w = mm(shape.get("width"))
    h = mm(shape.get("height"))
    if not w or not h:
        return None
    return min(w, h) / 2


def tags(a, b):
    groups = defaultdict(list)
    for r in b["pairs"]:
        for n in [r["p"], r["n"]]:
            groups[n].append(r["pair_type"] + (" " + r["group"] if r["group"] else ""))
    for r in b["buses"]:
        for n in r["nets"]:
            groups[n].append(r["group"])
    for r in b["crystal_signals"]:
        for n in r["nets"]:
            groups[n].append(r["value"] or "时钟候选")
    for r in b["rf_candidates"]:
        for n in r["nets"]:
            groups[n].append("RF 候选")
    for r in b["chip_signals"]:
        if r["kind"] in ("BUCK-SW", "BUCK-FB", "RF"):
            groups[r["net"]].append(r["kind"])
    return {k: unique(v) for k, v in groups.items() if k in a.nets}


def priority(p):
    kind = {
        "芯片": 0,
        "模组": 1,
        "待核封装": 2,
        "接口候选": 4,
        "USB 接口候选": 4,
        "晶振候选": 5,
        "天线端候选": 5,
        "R": 6,
        "C": 6,
        "L": 6,
        "测试点": 7,
    }.get(p.get("kind"), 3)
    return (
        kind,
        nkey(p["ref"]),
        nkey(p["num"]),
        p.get("layer") or 0,
        tuple(round(v, 4) for v in p.get("xy") or (0, 0)),
    )


class Graph:
    def __init__(self, a, n):
        self.a = a
        self.n = n
        self.edges = defaultdict(list)
        self.nodes = defaultdict(list)
        self.xy = {}
        self.layer = {}
        self.pads = sorted(a.pads[n], key=priority)
        self.vias = a.viaby[n]
        self.extra_poly = [s for net, k, s in open_poly(a.b, a.ids, n) if s[5] == "ARC" and n]
        self.segs = list(a.traces[n]) + self.extra_poly
        self.total = sum(z[4] for z in self.segs)
        self.counter = count()
        self.connector = {}
        self.term = {}
        self.via = {}
        self.skipped = []
        for ix, (layer, p, q, w, l, *_) in enumerate(self.segs):
            u = self.node(layer, p)
            v = self.node(layer, q)
            self.join(u, v, l, "line", idx=ix)
        # Keep short real lines. A proximity jump can only bridge an open end to a different same-layer endpoint.
        for lid, ns in self.nodes.items():
            cand = []
            for u in ns:
                if len(self.edges[u]) != 1:
                    continue
                nb = {v for v, _ in self.edges[u]}
                possible = [
                    (distance_xy(self.xy[u], self.xy[v]), v) for v in ns if v != u and v not in nb
                ]
                if not possible:
                    continue
                d, v = min(possible)
                if d <= JOIN_TOL:
                    cand.append((min(u, v), max(u, v), d))
            for u, v, d in sorted(set(cand)):
                self.join(u, v, 0, "join", off=d, layer=lid)
        for i, via in enumerate(self.vias):
            if not via["span"] or "冲突" in via["span_source"]:
                self.skipped.append(i)
                continue
            p, q = sorted(a.ids.index(v) for v in via["span"])
            layers = a.ids[p : q + 1]
            u = self.land((via["x"], via["y"]), layers, (via["diameter_mm"] or 0) / 2, "via", i)
            self.via[u] = i
        for i, p in enumerate(self.pads):
            l = p.get("layer")
            layers = a.ids if l == 12 and p.get("fp_pad", {}).get("plated") else [l]
            self.term[i] = self.land(p.get("xy"), layers, rad_pad(p), "pad", i)

    def join(self, u, v, w, kind, **kw):
        if u == v:
            return
        e = {"kind": kind, "len": w, **kw}
        self.edges[u].append((v, e))
        self.edges[v].append((u, e))

    def node(self, layer, p):
        candidates = [(distance_xy(p, self.xy[u]), u) for u in self.nodes[layer]]
        if candidates:
            gap, u = min(candidates)
            if gap <= TRACE_TOL:
                return u
        u = next(self.counter)
        self.xy[u] = p
        self.layer[u] = layer
        self.nodes[layer].append(u)
        return u

    def land(self, p, layers, r, kind, ix):
        u = next(self.counter)
        self.xy[u] = p
        self.connector[u] = (kind, ix)
        if p is None:
            return u
        for layer in layers:
            vs = self.nodes.get(layer, [])
            if not vs:
                continue
            d, v = min((distance_xy(self.xy[v], p), v) for v in vs)
            in_rect = False
            if kind == "pad" and self.pads[ix]["kind"] == "独立焊盘":
                fp = self.pads[ix].get("fp_pad") or {}
                shape = fp.get("defaultPad") or {}
                if (
                    shape.get("padType") == "RECT"
                    and not shape.get("radius")
                    and not fp.get("specialPad")
                    and not fp.get("padOffsetX")
                    and not fp.get("padOffsetY")
                ):
                    ang = radians(-(fp.get("padAngle") or 0))
                    dx = self.xy[v][0] - p[0]
                    dy = self.xy[v][1] - p[1]
                    in_rect = (
                        abs(dx * cos(ang) - dy * sin(ang)) < mm(shape["width"]) / 2 - 0.005
                        and abs(dy * cos(ang) + dx * sin(ang)) < mm(shape["height"]) / 2 - 0.005
                    )
            if d <= LAND_TOL or r and d <= min(MAX_OFFSET, r - 0.005) or in_rect:
                self.join(u, v, 0, kind, off=d, idx=ix, layer=layer)
        return u

    def route(self, start=0, end=None):
        if end is None:
            end = len(self.pads) - 1
        u = self.term[start]
        v = self.term[end]
        base = {
            "src": pad_label(self.pads[start]),
            "dst": pad_label(self.pads[end]),
            "src_no": start,
            "dst_no": end,
            "src_func": self.pads[start].get("pin", ""),
            "dst_func": self.pads[end].get("pin", ""),
            "src_xy_mm": list(map(rn, self.xy[u])) if self.xy[u] else None,
            "dst_xy_mm": list(map(rn, self.xy[v])) if self.xy[v] else None,
            "src_l": self.pads[start].get("layer"),
            "dst_l": self.pads[end].get("layer"),
            "pads": len(self.pads),
            "net": self.n,
            "net_mm": rn(self.total),
            "poly_arc_mm": rn(sum(s[4] for s in self.extra_poly)),
            "nvia": len(self.vias),
            "excluded_vias": len(self.skipped),
            "zones": len(self.a.zones.get(self.n, [])),
        }
        if self.xy[u] and self.xy[v]:
            base["air_mm"] = rn(distance_xy(self.xy[u], self.xy[v]))
        if self.xy[u] is None or self.xy[v] is None:
            return {**base, "quality": "缺唯一焊盘坐标"}
        if not self.segs:
            return {**base, "quality": "未见中心线"}
        if not self.edges[u] or not self.edges[v]:
            return {**base, "quality": "焊盘中心附近未见同层线端"}
        seq = count()
        queue = [(0, 0, 0, 0, next(seq), u, [])]
        seen = set()
        while queue:
            bad, jumps, cost, hops, _, x, steps = heappop(queue)
            if x in seen:
                continue
            seen.add(x)
            if x == v:
                vias = unique([e["idx"] for q, y, e in steps if e["kind"] == "via"])
                lineids = [e["idx"] for q, y, e in steps if e["kind"] == "line"]
                connected = [e for q, y, e in steps if e["kind"] != "line"]
                layers = []
                for j in lineids:
                    if not layers or layers[-1] != self.segs[j][0]:
                        layers.append(self.segs[j][0])
                vmax = max([e["off"] for e in connected], default=0)
                via_mm = [
                    self.vias[j]["nearest_ground"] for j in vias if "nearest_ground" in self.vias[j]
                ]
                err = 0
                for q, y, e in steps:
                    if e["kind"] == "line":
                        _, p1, p2, *_ = self.segs[e["idx"]]
                        err += min(
                            distance_xy(self.xy[q], p1) + distance_xy(self.xy[y], p2),
                            distance_xy(self.xy[q], p2) + distance_xy(self.xy[y], p1),
                        )
                residual = sum(e["off"] for e in connected) + err
                through_pads = unique(
                    [
                        pad_label(self.pads[e["idx"]])
                        for e in connected
                        if e["kind"] == "pad" and e["idx"] not in (start, end)
                    ]
                )
                if not lineids:
                    return {**base, "quality": "共用端点，路径无可量线段"}
                return {
                    **base,
                    "quality": "中心邻近" if bad == 0 else "焊盘或孔内偏心",
                    "joins": jumps,
                    "path_mm": rn(cost),
                    "other_mm": rn(max(0, self.total - cost)),
                    "path_vias": len(vias),
                    "via_order": vias,
                    "via_gnd_measured": len(via_mm),
                    "via_gnd_max_mm": max(via_mm, default=None),
                    "layers": layers,
                    "path_segments": len(lineids),
                    "line_indices": lineids,
                    "max_offset_mm": rn(vmax, 4),
                    "gap_sum_mm": rn(residual, 4),
                    "through_pads": through_pads,
                }
            for y, e in self.edges[x]:
                if y in seen:
                    continue
                # Prefer paths anchored at pad centres, then shorter drawings. A land connects at most one endpoint per layer.
                r = int(e.get("off", 0) > LAND_TOL)
                heappush(
                    queue,
                    (
                        bad + r,
                        jumps + (e["kind"] == "join"),
                        cost + e["len"],
                        hops + 1,
                        next(seq),
                        y,
                        steps + [(x, y, e)],
                    ),
                )
        return {**base, "quality": "线端图未贯通"}


def analyze_board(a, b):
    key = b["board_key"]
    rows = []
    for n, labels in tags(a, b).items():
        if len(a.pads[n]) < 2 or len(a.pads[n]) > 12 or pwr(n):
            continue
        g = Graph(a, n)
        for j in range(1, len(g.pads)):
            row = {"key": key, "labels": labels, **g.route(0, j)}
            rows.append(row)
    return rows


def route_data(ds):
    data = defaultdict(dict)
    for (kind, uid), v in ds.items():
        if not v.get("deleted") and kind in ("BOARD", "PCB", "DEVICE", "SYMBOL", "FOOTPRINT"):
            data[kind][uid] = v["rows"]
    return data


def analyze(data, b):
    if not b.get("tracks"):
        return []
    a = Board(None, data, b["uuid"])
    d = enrich(a)
    d["board_key"] = b["uuid"]
    b["summary"]["pairs"] = d.get("pairs", [])
    b["extra"] = []
    for n, _, (l, start, end, width, length, kind, angle) in open_poly(a.b, a.ids):
        if kind == "ARC" and n:
            b["extra"].append([n, l, width, "POLY", [], [n, l, width, *start, *end, angle]])
    rows = analyze_board(a, d)
    for row in rows:
        row.pop("via_gnd_measured", None)
        row.pop("via_gnd_max_mm", None)
    return rows
