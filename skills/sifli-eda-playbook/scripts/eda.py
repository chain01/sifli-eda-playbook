#!/usr/bin/env python3
"""思澈 EDA 设计助手。只读设计文件。Python 3.10+。仅导出工作簿需 XlsxWriter，其他命令只用标准库。"""

import argparse
import json
import math
import os
import re
import sys
import zipfile
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True
for _f in (sys.stdin, sys.stdout, sys.stderr):
    if hasattr(_f, "reconfigure"):
        _f.reconfigure(encoding="utf-8", errors="replace")
SELF = Path(__file__).resolve().parent
AUTO = re.compile(r"^(@|\$|\?|\d+N\d+$)")
RAIL = re.compile(
    r"^(?:[+-]?\d(?:[Vv.]\d+)?[Vv]?$|.*(?:GND|VBAT|PVDD|VCC|VBUS|VDD|VSS|AVDD|VSYS|VOUT|VIN|VREF|_3V3|_1V8|3\.3V|5\.0V))",
    re.I,
)
ZERO = re.compile(r"^(?:0+([.]0+)?(?:R|Ω|OHMS?|欧|欧姆)?|0R0+)$", re.I)


def library(arg=None):
    v = arg or os.getenv("SIFLI_EDA_HOME")
    if not v:
        return None
    root = Path(v).expanduser().resolve()
    if not (root / "数据/索引.json").is_file():
        raise ValueError("知识库应包含 数据/索引.json。直接查单工程时省略 --root。")
    return root


def jsread(p):
    src = p.read_text("utf-8-sig").strip()
    if not src.startswith("window.edaProject(") or not src.endswith(");"):
        raise ValueError("工程数据不是可识别的本地快照。")
    return json.loads(src[len("window.edaProject(") : -2])


def read(p):
    return json.loads(p.read_text("utf-8-sig"))


def nat(s):
    return [int(x) if x.isdigit() else x.casefold() for x in re.split(r"(\d+)", str(s))]


def only(x, fields):
    return {k: x[k] for k in fields.split() if k in x}


def trim(items, n):
    return items[:n] if n > 0 else items


def text(s):
    return "" if s is None else str(s)


def lower(s):
    return text(s).strip().casefold()


def matches(s, t):
    return not t or lower(t) == lower(s)


def vals(v):
    return sorted(set(text(x) for x in v), key=nat)


def realnet(q):
    return q.get("sn", q.get("net", ""))


def pn(q):
    return q.get("pn", q.get("pad", ""))


def endp(g):
    for page in g["pages"]:
        for c in page["components"]:
            for q in c["pins"]:
                yield page, c, q


def schparts(g):
    return [c for p in g["pages"] for c in p["components"]]


def bom(x):
    return {"yes": "列入", "no": "未列", "?": "未知"}.get(x, x or "未知")


def looks_chip(c):
    return bool(re.search("SF32LB", c["model"], re.I)) and bool(
        re.match(r"^(?:U|IC|MOD|MCU|SOC|CPU)[0-9]", c["ref"], re.I)
    )


def file_project(path, native=None):
    from board_reader import physical
    from sheet_reader import collect
    from source_reader import bytype, extract

    if not path.is_file() or path.suffix.lower() != ".epro2":
        raise ValueError("需提供可读的单工程 .epro2 只读副本。")
    meta, ds, stats = extract(
        path, {"BOARD", "SCH", "SCH_PAGE", "PCB", "SYMBOL", "DEVICE", "FOOTPRINT"}
    )
    doc = defaultdict(dict)
    for t in ["BOARD", "SCH", "SCH_PAGE", "PCB", "SYMBOL", "DEVICE"]:
        for uid, x in bytype(ds, t).items():
            doc[t][uid] = (x["meta"], x["rows"])
    sch = collect(doc, native=native)
    layouts = physical(ds)
    from near_reader import analyze as measure
    from route_reader import analyze as collect_paths
    from route_reader import route_data

    route_docs = route_data(ds)
    for i, g in enumerate(sch["boards"], 1):
        g["ix"] = i
        g["key"] = path.name + "::" + str(i)
        g["native"] = {}
        pp = [p for p in layouts if p["board"] == g["board_id"]]
        if len(pp) > 1:
            raise ValueError("同一板卡绑定多份 PCB，请先按板拆出副本，避免混用。")
        g["layout"] = pp[0] if pp else None
        if pp:
            b = pp[0]
            b["layers"] = {str(k): v for k, v in b["layers"].items()}
            b["summary"] = {
                "layer_count": len(b["layers"]),
                "track_count": len(b["tracks"]),
                "component_count": len(b["parts"]),
                "via_count": len(b["vias"]),
                "free_pad_count": len(b["free"]),
                "title": b["title"],
            }
            if b["tracks"]:
                try:
                    b["metrics"] = measure(b)
                    b["paths"] = collect_paths(route_docs, b)
                except (
                    TypeError,
                    ValueError,
                    KeyError,
                    IndexError,
                    ArithmeticError,
                    AttributeError,
                ) as ex:
                    b["summary"]["review_flags"] = [
                        "静态路径计算不完整，请在编辑器中复核。" + str(ex)[:95]
                    ]
                    b.setdefault("metrics", [])
                    b.setdefault("paths", [])
        g["scope"] = (
            "可查走线"
            if pp and pp[0]["tracks"]
            else ("仅原理图" if g["nref"] and not pp else "未见走线")
        )
        g["chips"] = list(
            {
                (c["ref"], c["model"]): only(c, "ref model value bom")
                for c in schparts(g)
                if looks_chip(c)
            }.values()
        )
    return {
        "code": path.name,
        "id": meta.get("uuid"),
        "title": meta.get("title") or path.stem,
        "boards": sch["boards"],
        "native": False,
        "local": True,
        "read_notes": sch.get("warnings", {}),
        "read_stats": sch.get("stats", {}),
    }


@lru_cache(maxsize=3)
def project(s):
    if s.lower().endswith(".epro2"):
        return file_project(Path(s).expanduser().resolve())
    if not ROOT or not re.fullmatch(r"P?[0-9]{1,3}", s, re.I):
        raise ValueError("请提供 .epro2 路径。使用快照编号需 --root 指向本地设计知识库。")
    code = "P%03d" % int(s.lstrip("Pp"))
    p = ROOT / ("数据/工程/" + code + ".js")
    if not p.exists():
        raise ValueError("知识库没有该编号。")
    x = jsread(p)
    if x["code"] != code:
        raise ValueError("工程编号与快照不符。")
    return x


def select(arg, single=False):
    m = re.match(r"^(.*?\.epro2)::(\d+)$", arg, re.I) or re.match(
        r"^([Pp]?\d{1,3})[.](\d+)$", arg, re.I
    )
    x = project(m[1] if m else arg)
    boards = [g for g in x["boards"] if not m or g["ix"] == int(m[2])]
    if not boards:
        raise ValueError("未找到板卡。先用 show 查看完整板卡列表。")
    if single and len(boards) != 1:
        raise ValueError(
            "请明确板卡，不能混用多版数据。" + ", ".join(g["key"] + " " + g["title"] for g in boards)
        )
    return x, boards


def drc(g):
    a = g.get("native") or {}
    p = g.get("layout") or {}
    b = p.get("native") or {}
    r = b.get("rats", {})
    return {
        "原理图检查": dict(
            Counter(
                z.get("type", "") + " " + z["rule"] + " " + str(z.get("net") or "") for z in a["drc"]
            )
        )
        if a.get("ok")
        else None,
        "PCB检查": {z["name"]: z["count"] for z in b["drc"]} if b.get("ok") else None,
        "飞线": r.get("total"),
        "飞线涉及网": r.get("nets", [])[:15],
    }


def evidence(x, g):
    return {
        "工程": x["code"],
        "名称": x["title"],
        "板号": g["key"],
        "板卡": g["title"],
        "原理图": g["schematics"],
        "PCB": g["pcbs"],
        "覆盖": g["scope"],
        "位号": g["nref"],
        "主控候选": g["chips"],
        "检查": drc(g),
        "属性冲突": [c.get("attr_conflicts") for c in schparts(g) if c.get("attr_conflicts")],
        "数据": (
            "仅本机静态解析，须另跑立创原生检查"
            if x.get("local")
            else "本地快照 " + INDEX["asof"] + "，源更新时间 " + x["updated"]
        ),
    }


def show(x, boards):
    out = only(
        x, "code title path updated scope lesson sch pcb status critical url captured version sha256"
    )
    out["板卡"] = []
    for g in boards:
        b = g.get("layout") or {}
        out["板卡"].append(
            {
                **evidence(x, g),
                "图页": [p["title"] for p in g["pages"]],
                "板图统计": only(
                    b.get("summary", {}),
                    "board_key layer_count outline_mm component_count free_pad_count track_count via_count min_width_mm dominant_width_mm route_status review_flags",
                ),
                "型号差异总数": len(g.get("model_diffs", [])),
                "原生网表分组对照": only(g.get("match", {}), "common counts diffs"),
            }
        )
    if x.get("official"):
        out["原厂对照"] = x["official"]["findings"]
    return out


def find(words, n, model=None):
    res = []
    words = [w for word in words for w in lower(word).split() if w]
    for a in INDEX["items"]:
        if model and lower(model) not in {lower(m) for m in a["chips"]}:
            continue
        name = lower(" ".join([a["code"], a["title"]] + a["chips"] + a["path"]))
        notes = lower(
            " ".join(
                [
                    a["lesson"]["evidence"],
                    a["lesson"]["action"],
                    a["lesson"]["topic"],
                    a["sch"]["focus"],
                    a["pcb"]["focus"],
                ]
                + a["tags"]
                + a["sch"]["takeaways"]
                + a["pcb"]["takeaways"]
            )
        )
        key = lower(a["keywords"])
        if all(w in name or w in key or w in notes for w in words):
            score = sum(
                (100 if w == lower(a["code"]) else 5 if w in name else 3 if w in key else 1)
                for w in words
            )
            obj = only(a, "code title scope chips status critical")
            obj["经验"] = a["lesson"]["topic"]
            obj["板卡"] = [
                g["key"] + " " + g["title"]
                for g in a["groups"]
                if not model or lower(model) in {lower(m) for m in g["chips"]}
            ]
            res.append((score, obj))
    res.sort(key=lambda q: -q[0])
    return {
        "命中数": len(res),
        "工程": trim([q[1] for q in res], n),
        "提示": "仅用同版次已确认的料号和装配。命中次数不代表可靠性。",
    }


def pins(g, a):
    rows = []
    for pg, c, q in endp(g):
        if not matches(c["ref"], a.ref) or not matches(q["num"], a.pin):
            continue
        if a.net and not any(
            matches(v, a.net)
            for v in [realnet(q), pn(q), q["net"], q.get("pad", "")] + q.get("aliases", [])
        ):
            continue
        if a.contains and lower(a.contains) not in lower(
            " ".join(
                map(text, [pg["title"], c["ref"], c["model"], c["value"], q["name"], realnet(q), pn(q)])
            )
        ):
            continue
        rows.append(
            {
                "页": pg["title"],
                "位号": c["ref"],
                "料号": c["model"],
                "料号来源": c.get("model_source"),
                "值": c["value"],
                "值来源": c.get("value_source"),
                "BOM": bom(c["bom"]),
                "BOM来源": c.get("bom_source"),
                "选配标记": c["dnp_marker"],
                "脚": q["num"],
                "脚名": q["name"],
                "图上网": q["net"],
                "原生原理图网": q.get("sn"),
                "原生PCB网": q.get("pn"),
                "焊盘网": q.get("pad"),
                "明确NC": q["nc"],
                "图纸别名": q.get("aliases", []),
                "属性冲突证据": c.get("attr_conflicts"),
                "网名补充依据": q.get("resolved_by"),
            }
        )
    return {
        "引脚数": len(rows),
        "引脚": trim(rows, a.limit),
        "说明": "字段可回退至器件库名称，请看来源。null 表示未取到该层证据。@ 为本页局部匿名网，$ 开头常为自动网名。空串表示记录中的空值。",
    }


def jumpers(g):
    byref = defaultdict(list)
    for _, c, q in endp(g):
        byref[c["ref"]].append((c, q))
    edges = []
    for ref, r in byref.items():
        if not re.fullmatch(r"(R|RJ|JP|JMP)\d+[A-Z]?", ref, re.I):
            continue
        c = r[0][0]
        value = c["value"] or c["name"]
        iszero = ZERO.fullmatch(re.sub(r"\s", "", value).split("/")[0]) is not None
        ns = vals(realnet(q) for _, q in r if realnet(q))
        if len(ns) != 2 or not iszero:
            continue
        st = vals(k["bom"] for k, _ in r)
        eligible = st == ["yes"] and not any(k["dnp_marker"] for k, _ in r)
        edges.append((ref, ns[0], ns[1], eligible, "/".join(st)))
    return edges


def trace(g, a):
    seed = a.net
    edges = jumpers(g)
    allnets = {realnet(q) for _, _, q in endp(g) if realnet(q)}
    hits = [n for n in allnets if lower(n) == lower(seed)]
    if seed in hits:
        hits = [seed]
    if len(hits) != 1:
        raise ValueError("需给出本板唯一原理图网名。可先用 pins --contains 精确定位。")
    group = set(hits)
    links = []
    options = []
    seen = set()
    conflict = []
    for _ in range(len(edges) + 1):
        changed = False
        for ref, x, y, on, st in edges:
            if not on or ref in seen or (x not in group and y not in group):
                continue
            seen.add(ref)
            group.update([x, y])
            links.append([ref, x, y, st])
            changed = True
        if not changed:
            break
    for ref, x, y, on, st in edges:
        if not on and (x in group or y in group):
            options.append([ref, x, y, st])
    rows = []
    for pg, c, q in endp(g):
        if realnet(q) in group:
            rows.append(
                [
                    pg["title"],
                    c["ref"] + "." + q["num"],
                    q["name"],
                    realnet(q),
                    c["value"],
                    bom(c["bom"]),
                ]
            )
    return {
        "起始网络": hits[0],
        "条件可达": vals(group),
        "列入且无选配标记的零欧": links,
        "相邻未列或冲突选件": options,
        "端点总数": len(rows),
        "端点": trim(rows, a.limit),
        "限制": "只沿明确的两端 0 Ω 电阻计算。未跨网桥、开关、磁珠或稳压器。BOM 标记不保证已装。不同名称的电源域需核实，不自动判短路。",
    }


def board_detail(g, a):
    b = g.get("layout")
    if not b:
        return {"提示": "该板没有对应 PCB，可使用 pins 核查电气。"}
    lines = []
    tracks = b["tracks"]
    named = a.net
    for n, s in b["net"].items():
        if not matches(n, named) or (a.contains and lower(a.contains) not in lower(n)):
            continue
        if a.ref and not any(
            t["ref"].casefold() == lower(a.ref) and any(u[2] == n for u in t["pads"])
            for t in b["parts"]
        ):
            continue
        lines.append({"网": n, **s})
    nets = {s["网"] for s in lines}
    parts = []
    pads = []
    for c in b["parts"]:
        if not matches(c["ref"], a.ref):
            continue
        keep = [p[:8] for p in c["pads"] if matches(p[0], a.pin) and p[2] in nets]
        if keep and (a.ref or a.net or a.contains):
            parts.append({**only(c, "ref model footprint x y side angle"), "焊盘": keep})
    free = [
        p[:8]
        for p in b["free"]
        if matches(p[0], a.pin)
        and (not a.net or matches(p[2], a.net))
        and (not a.contains or lower(a.contains) in lower(p[2]))
    ]
    paths = [
        only(p, "net src dst quality path_mm path_vias net_mm layers gap_sum_mm max_offset_mm")
        for p in b.get("paths", [])
        if p["net"] in nets
        and (
            not a.ref
            or lower(p["src"].split(".")[0]) == lower(a.ref)
            or lower(p["dst"].split(".")[0]) == lower(a.ref)
        )
    ]
    out = {
        "板图": b["title"],
        "单位": "mm。焊盘列为编号、库脚名、网、X、Y、层、宽、高。网长累计全部铜线，路径未含孔深或覆铜。",
        "层": b["layers"],
        "概况": only(
            b["summary"],
            "layer_count outline_mm track_count via_count dominant_width_mm min_width_mm route_status review_flags via_rule_conflicts",
        ),
        "网总数": len(lines),
        "网": trim(lines, a.limit),
        "器件": trim(parts, a.limit),
        "独立焊盘数": len(free),
        "独立焊盘": trim(free, a.limit),
        "路径数": len(paths),
        "端点路径": trim(paths, a.limit),
        "近端测量": trim(
            [
                p
                for p in b.get("metrics", [])
                if p["net"] in nets and (not a.ref or a.ref in (p["src"], p["to"]))
            ],
            a.limit,
        ),
        "原生飞线": [
            [n, c] for n, c in b.get("native", {}).get("rats", {}).get("nets", []) if n in nets
        ]
        if b.get("native", {}).get("ok")
        else None,
        "差分候选": trim(
            [p for p in b["summary"].get("pairs", []) if p["p"] in nets or p["n"] in nets], a.limit
        ),
    }
    if b.get("summary", {}).get("review_flags"):
        out["另外复核"] = b["summary"]["review_flags"]
    out["路径说明"] = (
        "仅部分重点信号建立端点路径。零条记录可能是未建模，不能据此判断线。中心邻近指端点落在中心约 0.01 mm 以内。偏心、容差接点与跨层路径均需再核。网总长取 LINE 和 ARC，另有 POLY 时单列补充。"
    )
    if named:
        selected = [p for p in b.get("paths", []) if p["net"] in nets and p.get("line_indices")]
        splits = []

        def piece_length(t):
            d = math.hypot(t[3] - t[5], t[4] - t[6])
            theta = abs(math.radians(t[7])) if len(t) > 7 else 0
            return d * theta / (2 * math.sin(theta / 2)) if 1e-6 < theta < 2 * math.pi - 1e-4 else d

        for i, p in enumerate(selected[:18]):
            parts_net = [t for t in tracks if t[0] == p["net"]]
            for q in selected[:i]:
                if q["net"] != p["net"] or q["src"] != p["src"]:
                    continue
                l = 0
                arcs = [t[5] for t in b.get("extra", []) if t[0] == p["net"] and len(t) > 5]
                pieces = parts_net + arcs
                for f, k in zip(p["line_indices"], q["line_indices"]):
                    if f != k:
                        break
                    l += piece_length(pieces[f])
                if l:
                    splits.append(
                        {
                            "同起点": p["src"],
                            "共用起始段_mm": round(l, 3),
                            "各自剩余铜长_mm": {
                                p["dst"]: round(
                                    max(0, sum(piece_length(pieces[i]) for i in p["line_indices"]) - l),
                                    3,
                                ),
                                q["dst"]: round(
                                    max(0, sum(piece_length(pieces[i]) for i in q["line_indices"]) - l),
                                    3,
                                ),
                            },
                        }
                    )
        out["按起点拆分"] = trim(splits, a.limit)
        out["线段_网层宽起点终点可选弧角"] = trim([t for t in tracks if t[0] in nets], a.limit)
        out["过孔_网坐标外径孔径类型规则"] = trim([t for t in b["vias"] if t[0] in nets], a.limit)
    return out


def join_compare(g):
    comps = defaultdict(list)
    by = defaultdict(list)
    ports = defaultdict(set)
    for c in schparts(g):
        comps[c["ref"]].append(c)
    for pg, c, q in endp(g):
        k = c["ref"] + "." + text(q["num"])
        label = realnet(q)
        if label:
            ports[label].add(k)
        by[k].append([label, q["name"], q["nc"], pg["title"], pn(q)])
    signatures = {}
    for k, rows in by.items():
        labels = vals(x[0] for x in rows)
        display = []
        for s in labels:
            if s and AUTO.search(s):
                peers = vals(ports[s] - {k})
                display.append("局部→" + (",".join(peers) if peers else "单端"))
            else:
                display.append(s or "空")
        signatures[k] = {
            "网": " / ".join(display),
            "脚名": " / ".join(vals(x[1] for x in rows)),
            "NC": any(x[2] for x in rows),
            "页": " / ".join(vals(x[3] for x in rows)),
            "焊盘网": " / ".join(vals(x[4] for x in rows if x[4] and not AUTO.search(x[4]))),
        }
    summary = {
        r: {
            key: " / ".join(vals(c.get(key, "") for c in cs))
            for key in ["model", "value", "bom", "footprint", "dnp_marker"]
        }
        for r, cs in comps.items()
    }
    return summary, signatures


def diff(g, h, a):
    ca, pa = join_compare(g)
    cb, pb = join_compare(h)
    out = []

    def filt(k):
        return matches(k.split(".")[0], a.ref) and (not a.pin or matches(k.split(".")[-1], a.pin))

    for k in sorted(pa.keys() | pb.keys(), key=nat):
        if not filt(k):
            continue
        x = pa.get(k, {})
        y = pb.get(k, {})
        fields = [v for v in ["网", "脚名", "NC", "焊盘网"] if x.get(v) != y.get(v)]
        if not fields:
            continue
        rail = any(RAIL.search(o.get("网", "")) for o in (x, y))
        cat = (
            "电源或地引脚"
            if rail and "网" in fields
            else ("脚位新增或移除" if not x or not y else "脚名或连接变化")
        )
        out.append([cat, k, "、".join(fields), x, y])
    if not a.pin:
        for r in sorted(ca.keys() | cb.keys(), key=nat):
            if not matches(r, a.ref):
                continue
            x, y = ca.get(r, {}), cb.get(r, {})
            if not x or not y:
                out.append(["器件新增或移除", r, "位号", x, y])
                continue
            d = [k for k in x if x[k] != y[k]]
            if d:
                out.append(
                    ["型号或装配变化", r, "、".join(d), {k: x[k] for k in d}, {k: y[k] for k in d}]
                )
    order = ["电源或地引脚", "型号或装配变化", "脚名或连接变化", "器件新增或移除", "脚位新增或移除"]
    out.sort(key=lambda r: order.index(r[0]))
    return {
        "A": g["key"] + " " + g["title"],
        "B": h["key"] + " " + h["title"],
        "总数": len(out),
        "分类": dict(Counter(r[0] for r in out)),
        "差异_类别位置属性原新": trim(out, a.limit),
        "边界": "同位号同脚号对照。自动网名按本板端点归一，元件重新编号后需人工配对。缺失焊盘网只代表该层证据不足。",
    }


def official(model=None, term="", limit=16):
    rules = read(SELF.parent / "references/rules.json")
    m = model.strip().upper() if model else None
    catalog = {k.upper(): v for k, v in rules["catalog"].items()}
    doc = catalog.get(m, {})
    scope = doc.get("scope", "UNLISTED")
    rows = []
    for r in rules["rules"]:
        if m and scope not in r["scope"]:
            continue
        par = r.get("parameters") or {}
        if m and par.get("only_models") and m not in par["only_models"]:
            continue
        if m and par.get("only_packages") and doc.get("package") not in par["only_packages"]:
            continue
        if term and lower(term) not in lower(json.dumps(r, ensure_ascii=False)):
            continue
        rows.append(r)
    return {
        "型号": model,
        "订购表": doc or None,
        "匹配": "已命中"
        if doc
        else ("未精确命中。先向原厂核料号，不套用近似型号。" if m else "未指定"),
        "适用范围": scope if m else "未筛选",
        "候选数": len(rows),
        "规则": trim(rows, limit),
        "限制": "使用本地核对时的资料版次。仍需逐条核对适用前提和例外，正式设计请确认最新原厂版本。",
    }


def audit(x, g, a):
    notes = []
    suggestions = []
    b = g.get("layout") or {}
    for d in x.get("official", {}).get("findings", []):
        if not d.get("board") or d["board"] == g["title"]:
            notes.append(
                {
                    "类别": d["priority"],
                    **only(d, "id rule_id title board ref evidence action source_url"),
                }
            )
    for r in g.get("native", {}).get("drc", []):
        if r.get("type") == "error" or r["rule"] != "ATTRMATCHCODE":
            notes.append(
                {
                    "类别": "原理图原生检查",
                    "证据": only(r, "rule net type count"),
                    "定位样例": r.get("objects", [])[:2],
                }
            )
    for m in g.get("match", {}).get("diffs", []):
        notes.append({"类别": "原生网表料号有差异", "位号_原理图_PCB": m})
    for m in g.get("model_diffs", []):
        if re.match("^(U|IC|MCU|MOD|FPC|J|CN)", m[0]):
            notes.append(
                {
                    "类别": "两边思澈料号不同，优先核查当前版本"
                    if all(re.fullmatch(r"SF32LB[A-Z0-9]+", z.upper()) for z in m[1:])
                    else "库属性差异候选，通用名称或后缀单独核实",
                    "位号_原理图_PCB": m,
                }
            )
    for name, count in g.get("status", {}).items():
        if count and name in (
            "different",
            "pad_only",
            "sch_only",
            "anon_split",
            "multi_pad",
            "no_pad",
            "no_pcb_ref",
            "many_pcbs",
        ):
            notes.append({"类别": "静态引脚对照线索", "状态": name, "数量": count})
    groups = defaultdict(list)
    for c in schparts(g):
        groups[c["ref"]].append(c)
    for r, cs in groups.items():
        if any(c.get("attr_conflicts") for c in cs):
            notes.insert(
                0,
                {
                    "类别": "同一符号存有多组属性，按原生网表与实际选贴复核",
                    "位号候选": r,
                    "证据": [c.get("attr_conflicts") for c in cs if c.get("attr_conflicts")],
                },
            )
        if len({c["bom"] for c in cs}) > 1:
            notes.append({"类别": "同一位号多单元 BOM 冲突", "位号": r})
        if any(c["bom"] == "yes" and c["dnp_marker"] for c in cs):
            notes.append({"类别": "列入 BOM 但有选配标记", "位号": r})
    branches = defaultdict(list)
    for ref, l, r, on, state in jumpers(g):
        for u, v in [(l, r), (r, l)]:
            if on and RAIL.search(v):
                branches[u].append([ref, v])
    for k, v in branches.items():
        if len({row[1] for row in v}) > 1:
            notes.insert(
                0,
                {
                    "类别": "同一节点经多个零欧到异名电源候选，需核实选贴",
                    "网": k,
                    "位号和对端": v,
                    "相关引脚": [
                        c["ref"] + "." + q["num"] + " " + q["name"]
                        for _, c, q in endp(g)
                        if realnet(q) == k and not c["ref"].startswith("R")
                    ],
                },
            )
    for page, c, q in endp(g):
        if q.get("aliases"):
            notes.append(
                {
                    "类别": "图纸同一点存在多个网名",
                    "页": page["title"],
                    "位置": c["ref"] + "." + q["num"],
                    "网名": [q["net"]] + q["aliases"],
                }
            )
    if not b or not b.get("tracks"):
        notes.append({"类别": "无可用 PCB 走线，不能推导布线经验"})
    if b:
        for r in b.get("summary", {}).get("review_flags") or []:
            notes.append({"类别": "板图复核线索", "证据": r})
        if b.get("native", {}).get("rats", {}).get("total", 0) > 0:
            notes.insert(
                0, {"类别": "立创存在飞线，不宜作为完整走线模板", "数量": b["native"]["rats"]["total"]}
            )
    for m in vals(c.get("model") for c in g["chips"] if c.get("model")):
        rules = official(m, "", 0)
        h = find([], 0, m)
        candidate = [o for o in h["工程"] if o["code"] != x["code"]]
        suggestions.append(
            {
                "料号": m,
                "原厂出处": rules["订购表"],
                "匹配": rules["匹配"],
                "候选原厂核对项": [r["id"] for r in rules["规则"]],
                "相同记录料号的工程": trim(
                    [{k: w[k] for k in ("code", "板卡", "scope", "status", "经验")} for w in candidate],
                    6,
                ),
            }
        )
    return {
        "板卡信息": evidence(x, g),
        "线索总数": len(notes),
        "复核线索": trim(notes, a.limit),
        "同料号参考": trim(suggestions, a.limit),
        "下一步": [
            "核实装配表、确切料号、供电模式和母板线序",
            "结合叠层、接口和尺寸约束评审摆位及回流",
            "在副本重跑原理图与 PCB 原生检查，核飞线、铺铜和样机结果",
        ],
        "范围": "当前文件静态解析，未运行原生检查。相同型号仅作候选。不得按缺少提示判为通过。"
        if x.get("local")
        else "快照中的候选线索，不代表生产状态或已验证故障。",
    }


def parse_args():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--root", help="设计知识库目录")
    sub = arg.add_subparsers(dest="cmd", required=True)

    def parser(name, desc, source=True):
        p = sub.add_parser(name, help=desc)
        p.add_argument("--limit", type=int, default=20, help="每组返回数，0 为全部")
        if source:
            p.add_argument("target", help="本机 .epro2 副本或本地快照编号，路径可加 ::板号")
        return p

    p = parser("match", "按功能在同一板卡上查真实网络，空参列出信号类别", False)
    p.add_argument("words", nargs="*")
    p.add_argument("--model")
    p.add_argument("--partial", action="store_true")
    p.add_argument("--all-boards", action="store_true")
    p.add_argument("--no-rats", action="store_true")
    p.add_argument("--layers", type=int, choices=[2, 4, 6])
    p = parser("find", "按关键词查工程，空格分隔多个条件", False)
    p.add_argument("words", nargs="*")
    p.add_argument("--model")
    parser("show", "列工程证据与全部板卡")
    parser("review", "只读初筛，按板给出核查线索和原厂资料")
    p = parser("block", "以指定引脚为起点提取原理图局部、跨器件关系及 PCB 相对摆位")
    p.add_argument("--ref", required=True)
    p.add_argument("--pins", required=True, help="脚号，以逗号分隔")
    p.add_argument("--depth", type=int, default=2, help="跨两脚无源件级数，0 到 5")
    p = parser("workbook", "从单板生成新的可编辑 Excel 底稿，使用全部记录")
    p.add_argument("--out", required=True, help="新的本机 .xlsx 文件名，不覆盖现有文件")
    p = parser("notes", "查图注、表格与页名")
    p.add_argument("--contains", default="")
    p = parser("rules", "按完整料号和内容查官方对照规则", False)
    p.add_argument("--model")
    p.add_argument("--contains", default="")
    p = parser("trace", "沿明确列 BOM 的零欧电阻追网")
    p.add_argument("--net", required=True)
    for name, title in [
        ("pins", "原理图和 PCB 引脚"),
        ("pcb", "走线、过孔、端点路径、独立焊盘"),
        ("diff", "按相同位号与脚号比对两份板"),
    ]:
        p = parser(name, title)
        if name == "diff":
            p.add_argument("other")
        else:
            p.add_argument("--net")
            p.add_argument("--contains", default="")
        p.add_argument("--ref")
        p.add_argument("--pin")
    return arg.parse_args()


def run(a):
    global ROOT, INDEX
    if a.limit < 0:
        raise ValueError("limit 应为 0 或正整数。")
    ROOT = library(a.root) if a.cmd != "rules" else None
    INDEX = read(ROOT / "数据/索引.json") if ROOT else {"items": []}
    if a.cmd in ("match", "find") and not ROOT:
        raise ValueError("跨工程搜索需要 --root 指向本机设计知识库。可用 show 直接查单个 .epro2。")
    if a.cmd == "match":
        from matcher import search

        return search(sys.modules[__name__], a)
    if a.cmd == "find":
        return find(a.words, a.limit, a.model)
    if a.cmd == "rules":
        return official(a.model, a.contains, a.limit)
    x, boards = select(a.target, a.cmd not in ("show", "review"))
    if a.cmd == "show":
        return show(x, boards)
    if a.cmd == "review":
        return [audit(x, g, a) for g in boards]
    g = boards[0]
    if a.cmd == "block":
        from circuit import collect

        return {"来源": evidence(x, g)["数据"], **collect(sys.modules[__name__], g, a)}
    if a.cmd == "workbook":
        from assessment import export

        return export(sys.modules[__name__], x, g, a.out)
    if a.cmd == "diff":
        y, other = select(a.other, True)
        return {
            "左侧来源": evidence(x, g)["数据"],
            "右侧来源": evidence(y, other[0])["数据"],
            **diff(g, other[0], a),
        }
    if a.cmd == "notes":
        notes = [
            [p["title"], s] for p in g["pages"] for s in p["notes"] if lower(a.contains) in lower(s)
        ]
        return {
            "板卡": g["key"],
            "来源": evidence(x, g)["数据"],
            "图注数": len(notes),
            "图注与表格": trim(notes, a.limit),
        }
    return {
        "工程与板卡": g["key"] + " " + g["title"],
        "来源": evidence(x, g)["数据"],
        **{"pins": pins, "pcb": board_detail, "trace": trace}[a.cmd](g, a),
    }


def main():
    try:
        print(json.dumps(run(parse_args()), ensure_ascii=False, indent=2, allow_nan=False))
    except (
        ValueError,
        FileNotFoundError,
        KeyError,
        TypeError,
        IndexError,
        OSError,
        zipfile.BadZipFile,
        RuntimeError,
    ) as e:
        print(
            json.dumps(
                {"未完成": str(e), "操作": "核对板卡、文件格式和资料完整性。原文件未修改。"},
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
