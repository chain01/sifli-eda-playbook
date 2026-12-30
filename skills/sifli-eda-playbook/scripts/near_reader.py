import collections
import heapq
import re
from math import hypot, radians, sin

ground = re.compile(r"^(?:GND|[ADSP]GND|VSS|GNDA|GND[0-9]+)$", re.I)
power = re.compile(
    r"^((?:AVDD|DVDD|IOVDD|VDD|PVDD|VSYS|VCC|VBAT|BATV|VCORE|VIO|HP_LDO|LP_LDO|HPSYS_LDO|LPSYS_LDO|AVCC|DCDC)(?:[^/]*))$",
    re.I,
)
xtal = re.compile("XTAL|XIN|XOUT|CLK32K|LXT_|HXT_", re.I)
buck = re.compile(r"^(BUCK[0-9]?(?:_?[A-Z0-9]*)?|LX|SW|VSW|BST|FB)$", re.I)
rf = re.compile(r"^(ANT|ANTENNA|RF[0-9]?[_]?(?:IO|OUT|IN)?|BT_ANT)$", re.I)
dnp = re.compile(r"^(?:NF|NC|DNP|DNI|NP|NA|N/A|未贴|不贴|不装|未装)(?:$|[ /(_-])", re.I)


def included(c):
    return str(c["bom"]).lower() in ("yes", "1", "true", "是") and not dnp.search(c["value"])


def en(c):
    return (
        "入表"
        if included(c)
        else "选配或未列"
        if str(c["bom"]).lower() in ("no", "false", "0", "否") or dnp.search(c["value"])
        else "待核"
    )


def group_pin(name):
    n = name.split("/")[0]
    if xtal.search(name):
        return "晶振"
    if power.match(n):
        return "电源"
    if buck.match(n):
        return "降压"
    if rf.match(n):
        return "射频"
    return ""


def soc(c):
    return re.match("^SF32LB5[0-9][A-Z0-9]", c.get("model", ""), re.I) and re.match("^U[0-9]", c["ref"])


def dist(p, q):
    return hypot(p[3] - q[3], p[4] - q[4])


def path(traces, p, q):
    # Only same-layer track end point chains, no via/plane/pad-interior inference.
    if p[5] != q[5] or p[5] not in [1, 2]:
        return None
    ids = collections.defaultdict(list)

    def cell(x, y):
        return round(x, 3), round(y, 3)

    for e in traces:
        if e[1] != p[5]:
            continue
        a = cell(e[3], e[4])
        b = cell(e[5], e[6])
        length = hypot(e[3] - e[5], e[4] - e[6])
        if len(e) > 7 and 0.0001 < abs(e[7]) < 359.999:
            angle = abs(radians(e[7]))
            length *= angle / (2 * sin(angle / 2))
        ids[a].append((b, length))
        ids[b].append((a, length))
    source = cell(p[3], p[4])
    target = cell(q[3], q[4])
    if source not in ids or target not in ids:
        return None
    dists = {source: 0}
    todo = [(0, source)]
    while todo:
        here, k = heapq.heappop(todo)
        if here > dists.get(k, 1e9):
            continue
        if k == target:
            return round(here, 4)
        for z, r in ids[k]:
            if dists.get(z, 1e9) > here + r:
                dists[z] = here + r
                heapq.heappush(todo, (here + r, z))
    return None


def analyze(b):
    by_net = collections.defaultdict(list)
    traces = collections.defaultdict(list)
    for l in b["tracks"]:
        traces[l[0]].append(l)
    for c in b["parts"]:
        for p in c["pads"]:
            if p[2] and p[3] is not None:
                by_net[p[2]].append((c, p))
    out = []
    for c in b["parts"]:
        if not soc(c) or not b["tracks"]:
            continue
        for p in c["pads"]:
            if not p[2] or p[3] is None or ground.fullmatch(p[2]):
                continue
            kind = group_pin(p[1])
            if not kind:
                continue
            peers = by_net[p[2]]
            cand = []
            for x, q in peers:
                if x is c:
                    continue
                if kind == "电源" and not (
                    re.match("^C[0-9]", x["ref"]) and any(ground.fullmatch(u[2]) for u in x["pads"])
                ):
                    continue
                if kind == "晶振" and not (
                    re.match(r"^(?:Y|X|XTAL|XT|CY)[0-9]", x["ref"])
                    and ("HZ" in x["value"].upper() or "XTAL" in x["model"].upper())
                ):
                    continue
                if kind == "降压" and not re.match(r"^L[0-9]", x["ref"]):
                    continue
                if kind == "射频" and not re.match(r"^(?:R|L|C|ANT|J|H|RF|CN)[0-9]", x["ref"]):
                    continue
                cand.append((not included(x), dist(p, q), x, q))
            if not cand:
                continue
            cand.sort(key=lambda row: row[:2])
            _, distance, other, qq = cand[0]
            if distance == 0:
                continue
            line = path(traces[p[2]], p, qq)
            groundVia = None
            if kind == "电源":
                choices = [
                    (hypot(a[3] - v[1], a[4] - v[2]), v[0])
                    for a in other["pads"]
                    if ground.fullmatch(a[2]) and a[3] is not None
                    for v in b["vias"]
                    if v[0] == a[2]
                ]
                if choices:
                    groundVia = round(min(choices)[0], 3)
            sample = {
                "kind": kind,
                "src": c["ref"],
                "model": c["model"],
                "pin": p[0],
                "pin_name": p[1],
                "net": p[2],
                "to": other["ref"],
                "pin2": qq[0],
                "value": other["value"] or other["model"],
                "assembly": en(other),
                "src_bom": en(c),
                "direct_mm": round(distance, 4),
                "trace_mm": line,
                "ground_via_mm": groundVia,
                "same_side": c["side"] == other["side"],
                "candidates": len(cand),
            }
            out.append(sample)
    return out
