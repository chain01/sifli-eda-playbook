"""Schematic geometry for first-pass local comparison. Open the source editor to confirm ambiguous nets."""

import json
import math
import re
from collections import Counter, defaultdict


def attrs(d):
    a = defaultdict(dict)
    for y in d["ATTR"].values():
        if y.get("parentId") and y.get("key") is not None:
            a[y["parentId"]][y["key"]] = y.get("value")
    return a


def unjson(s):
    try:
        ob = json.loads(s)
        return ob if isinstance(ob, dict) else {}
    except:
        return {}


def clean(x):
    return str(x).strip() if x is not None else ""


def norm(x):
    return re.sub(r"\s+", " ", clean(x))


def filled(*di):
    return {k: v for d in di if isinstance(d, dict) for k, v in d.items() if v is not None}


def named(attr):
    s = clean(attr.get("Name"))
    if s.startswith("="):
        s = re.sub(r"\{(.*?)\}", lambda m: clean(attr.get(m.group(1))), s[1:])
    return norm(s)


def xy(x, y):
    return (round(x, 4), round(y, 4))


def trans(pos, p, mode=3):
    x, y = p.get("x", 0), p.get("y", 0)
    mir = pos.get("isMirror", False)
    if mir and mode & 2 == 0:
        if mode & 4:
            x, y = x, -y
        else:
            x, y = -x, y
    r = round(pos.get("rotation", 0) % 360)
    if mode & 1:
        r = (-r) % 360
    if r == 90:
        x, y = -y, x
    elif r == 180:
        x, y = -x, -y
    elif r == 270:
        x, y = y, -x
    elif r != 0:
        c, s = math.cos(math.radians(r)), math.sin(math.radians(r))
        x, y = x * c - y * s, x * s + y * c
    if mir and mode & 2:
        if mode & 4:
            x, y = x, -y
        else:
            x, y = -x, y
    return xy(pos["x"] + x, pos["y"] + y)


def yesno(s):
    s = clean(s).lower()
    return (
        "yes"
        if s in ("yes", "true", "1", "是")
        else "no"
        if s in ("false", "no", "0", "否")
        else s or "?"
    )


def pad_map(d):
    a = attrs(d)
    refs = {
        k: clean(a[k].get("Designator") or (y.get("attrs") or {}).get("Designator"))
        for k, y in d["COMPONENT"].items()
    }
    refs = {k: v for k, v in refs.items() if v}
    nets = defaultdict(lambda: defaultdict(set))
    for i, r in d["PAD_NET"].items():
        try:
            arr = json.loads(i)
        except:
            continue
        if len(arr) < 3 or arr[1] not in refs:
            continue
        nets[refs[arr[1]]][clean(arr[2])].add(clean(r.get("padNet")))
    return {
        ref: {p: next(iter(ss)) if len(ss) == 1 else "MULTIPLE" for p, ss in a.items()}
        for ref, a in nets.items()
    }


class Groups:
    def __init__(self):
        self.par = {}

    def root(self, a):
        p = self.par
        while a in p:
            if p[a] in p:
                p[a] = p[p[a]]
            a = p[a]
        return a

    def merge(self, a, b):
        a, b = self.root(a), self.root(b)
        if a != b:
            self.par[a] = b


def prep(D):
    syms = {}
    for k, (m, d) in D["SYMBOL"].items():
        a = attrs(d)
        bypart = defaultdict(list)
        for pid, p in d["PIN"].items():
            if not isinstance(p, dict):
                continue
            bypart[p.get("partId", "")].append((pid, p, a.get(pid, {})))
        syms[k] = (m, a, bypart)
    return syms


def enrich_status(record, D):
    """Report per-pin evidence. A net-tie is a clue only; keep each source name."""
    all_status = Counter()
    for b in record["boards"]:
        related = [pair for pair in D["PCB"].values() if (pair[0].get("board") or "") == b["board_id"]]
        aliases = Groups()
        b["status"] = Counter()
        for pg in b["pages"]:
            for arr in pg["shorts"]:
                if len(arr) == 2 and all(arr) and not any(i.startswith("@") for i in arr):
                    aliases.merge(*arr)
        pcb_models = {}
        if len(related) == 1:
            m, d = related[0]
            aa = attrs(d)
            for cid, c in d["COMPONENT"].items():
                props = filled(c.get("attrs"), aa.get(cid))
                devid = props.get("Device") or unjson(props.get("DeviceName")).get("uuid")
                dm = D["DEVICE"].get(devid, ({}, {}))[0]
                dval = dm.get("attributes", {})
                part = (
                    norm(props.get("Manufacturer Part"))
                    or norm(dval.get("Manufacturer Part"))
                    or norm(dm.get("title"))
                    or norm(unjson(props.get("DeviceName")).get("name"))
                )
                ref = norm(props.get("Designator"))
                if ref:
                    pcb_models[ref] = part
        b["refs_only_sch"] = []
        b["refs_only_pcb"] = []
        b["model_diffs"] = []
        sch_refs = set()
        for pg in b["pages"]:
            local_to_pcb = defaultdict(set)
            for c in pg["components"]:
                for pin in c["pins"]:
                    if pin["net"].startswith("@") and pin.get("pad") and pin["pad"] != "MULTIPLE":
                        local_to_pcb[pin["net"]].add(pin["pad"])
            for c in pg["components"]:
                ref = c["ref"]
                sch_refs.add(ref)
                if ref in pcb_models:
                    c["pcb_model"] = pcb_models[ref]
                    if c["pcb_model"] and c["model"] and c["model"].upper() != c["pcb_model"].upper():
                        b["model_diffs"].append([ref, c["model"], c["pcb_model"]])
                for pin in c["pins"]:
                    s = pin["net"]
                    p = pin.get("pad")
                    if not related:
                        status = "no_pcb"
                    elif len(related) > 1:
                        status = "many_pcbs"
                    elif ref not in pcb_models:
                        status = "no_pcb_ref"
                    elif p is None:
                        status = "no_pad"
                    elif p == "MULTIPLE":
                        status = "multi_pad"
                    elif not s and not p:
                        status = "both_empty"
                    elif not p:
                        status = "sch_only"
                    elif not s:
                        status = "pad_only"
                    elif p == s:
                        status = "exact"
                    elif s.startswith("@"):
                        status = "anonymous" if len(local_to_pcb[s]) == 1 else "anon_split"
                    elif p in pin.get("aliases", []) or aliases.root(p) == aliases.root(s):
                        status = "mapped_alias"
                    else:
                        status = "different"
                    pin["status"] = status
                    all_status[status] += 1
                    b["status"][status] += 1
        if len(related) == 1:
            b["refs_only_sch"] = sorted(sch_refs - set(pcb_models), key=natural)
            b["refs_only_pcb"] = sorted(set(pcb_models) - sch_refs, key=natural)
        b["model_diffs"] = [list(v) for v in dict.fromkeys(tuple(v) for v in b["model_diffs"])]
    record["status"] = dict(all_status)
    return record


def evidence_index(native):
    """Optional, read-only native EDA netlist. Never infer a missing net from the PCB."""
    out = defaultdict(lambda: {"uid": defaultdict(set), "pin": defaultdict(set)})
    if not native:
        return out
    for src in native.get("sch") or []:
        idx = out[(src.get("board"), src.get("title"))]
        for row in src.get("nl") or []:
            if len(row) < 6:
                continue
            ref, mpn, val, bom, pins, uid = row[:6]
            if uid:
                idx["uid"][clean(uid)].add((clean(ref), clean(mpn), clean(val), yesno(bom)))
            for pin in pins or []:
                if len(pin) >= 3:
                    idx["pin"][(clean(ref), clean(pin[0]))].add(clean(pin[2]))
    return out


def repeated_attrs(doc, ai, idx):
    """Keep conflicting component attributes. Resolve only a complete, uniquely matched variant."""
    keys = {
        "Designator",
        "Add into BOM",
        "Convert to PCB",
        "Device",
        "Manufacturer Part",
        "Value",
        "Symbol",
        "Name",
        "Unique ID",
        "Footprint",
    }
    grouped = defaultdict(lambda: defaultdict(list))
    components = doc["COMPONENT"]
    for e in doc["ATTR"].values():
        parent = e.get("parentId")
        key = e.get("key")
        if parent in components and key in keys:
            grouped[parent][key].append(e.get("value"))
    out = {}
    for cid, rows in grouped.items():
        if "Designator" not in rows:
            continue
        conflicts = {k: vs[:] for k, vs in rows.items() if len(set(map(clean, vs))) > 1}
        if not conflicts:
            continue
        record = {"fields": conflicts, "resolved_by": "pending"}
        out[cid] = record
        if "Unique ID" in conflicts:
            continue
        uid = clean(ai[cid].get("Unique ID"))
        native = idx["uid"].get(uid)
        if not uid or not native or len(native) != 1:
            continue
        ref, mpn, value, bom = next(iter(native))
        count = max(map(len, conflicts.values()))
        if not all(len(v) == count for v in conflicts.values()):
            continue
        matches = []
        for i in range(count):
            option = filled(ai[cid], {k: vs[i] for k, vs in conflicts.items()})
            if clean(option.get("Designator")) != ref:
                continue
            if bom in ("yes", "no") and yesno(option.get("Add into BOM")) != bom:
                continue
            if mpn and clean(option.get("Manufacturer Part")) != mpn:
                continue
            if value and clean(option.get("Value")) != value:
                continue
            matches.append((i, option))
        if len(matches) == 1:
            i, option = matches[0]
            record.update({"resolved_by": "native_sch_uid", "variant_index": i})
            ai[cid] = option
    return out


def collect(D, mode=3, native=None):
    """Map geometry, resolve symbols and PCB pad names. Do not short a net tie automatically."""
    evidence = evidence_index(native)
    S = prep(D)
    diag = Counter()
    seen = defaultdict(list)
    boards = {}

    def board(bid):
        if bid not in boards:
            boards[bid] = {
                "board_id": bid,
                "title": D["BOARD"].get(bid, ({}, {}))[0].get("title", "未绑定板卡"),
                "schematics": [],
                "pages": [],
                "pcbs": [],
            }
        return boards[bid]

    for skey, (m, d) in D["SCH"].items():
        board(m.get("board") or "")["schematics"].append(m.get("title", ""))
    maps = defaultdict(list)
    for key, (m, d) in D["PCB"].items():
        bid = m.get("board") or ""
        maps[bid].append(pad_map(d))
        board(bid)["pcbs"].append(m.get("title", ""))
    for uid, (m, d) in D["SCH_PAGE"].items():
        sch = m.get("schematic", "")
        if sch not in D["SCH"]:
            diag["orphan_page"] += 1
            # Keep these labelled only when no associated schematic exists in the export.
            if sch:
                continue
        sm = D["SCH"].get(sch, ({}, {}))[0]
        bid = sm.get("board") or ""
        brd = board(bid)
        ai = attrs(d)
        page = {
            "uuid": uid,
            "title": clean(m.get("title")),
            "sch": sm.get("title", ""),
            "order": m.get("zIndex") or 0,
            "notes": [],
            "components": [],
            "wire_count": len(d["WIRE"]),
            "flags": [],
            "shorts": [],
            "tables": [],
        }
        brd["pages"].append(page)
        idx = evidence[(brd["title"], page["sch"])]
        conflicts = repeated_attrs(d, ai, idx)
        for cid, detail in conflicts.items():
            diag["attribute_conflicts"] += 1
            seen["attribute_conflicts"].append(
                [page["title"], clean(ai[cid].get("Designator")), detail]
            )
        for tid, t in d["TEXT"].items():
            if norm(t.get("value")):
                page["notes"].append(norm(t["value"]))
        for tid, t in d["TABLE"].items():
            entries = defaultdict(dict)
            for cell in t.get("tableCell", []):
                if isinstance(cell, dict) and norm(cell.get("value")):
                    value = norm(cell.get("value"))
                    r0, c0 = cell.get("rowIndex", 0), cell.get("columnIndex", 0)
                    for r in range(r0, r0 + min(500, cell.get("rowSpan", 1) or 1)):
                        for cc in range(c0, c0 + min(100, cell.get("colSpan", 1) or 1)):
                            entries[r][cc] = value
            nc = max((max(cols) + 1 for cols in entries.values()), default=0)
            table = []
            if nc > 1000:
                continue
            for r in sorted(entries):
                row = [entries[r].get(j, "") for j in range(nc)]
                table.append(row)
                page["notes"].append(" ｜ ".join(row))
            page["tables"].append(table)
        g = Groups()
        line_endpoints = set()
        # Match equal endpoints. A wire crossing without a common endpoint is not an electrical node.
        for lid, seg in d["LINE"].items():
            gid = seg.get("lineGroup")
            if not gid or gid not in d["WIRE"]:
                diag["unbound_line"] += 1
                continue
            p = xy(seg["startX"], seg["startY"])
            q = xy(seg["endX"], seg["endY"])
            line_endpoints.update((p, q))
            g.merge(gid, p)
            g.merge(gid, q)
        names = defaultdict(list)
        for wid, wire in d["WIRE"].items():
            label = clean(ai[wid].get("NET"))
            if label:
                names[g.root(wid)].append(label)
        points = defaultdict(list)
        localties = []
        for cid, c in d["COMPONENT"].items():
            aa = ai.get(cid, {})
            ca = c.get("attrs") or {}
            cdev = unjson(ca.get("DeviceName"))
            did = aa.get("Device") or cdev.get("uuid") or ca.get("Device")
            dm = D["DEVICE"].get(did, ({}, {}))[0]
            da = dm.get("attributes", {})
            sid = aa.get("Symbol") or ca.get("Symbol") or da.get("Symbol")
            if sid not in S and da.get("Symbol") in S:
                sid = da.get("Symbol")
            sym, sa, parts = S.get(sid, ({}, {}, {}))
            part = c.get("partId")
            a = filled(sa.get(part), da, ca, aa)
            ref = clean(aa.get("Designator") or ca.get("Designator"))
            sk = sym.get("docType")
            if sk == 20:
                continue
            pins = parts.get(part, [])
            if not pins and len(parts) == 1:
                pins = next(iter(parts.values()))
                diag["part_1_fallback"] += 1
            if sk in (18, 19):
                net = (
                    clean(aa.get("Global Net Name"))
                    or clean(aa.get("Name"))
                    or clean(a.get("Global Net Name"))
                    or named(a)
                )
                if not net:
                    diag["unnamed_port"] += 1
                    continue
                p = trans(c, pins[0][1] if pins else {}, mode)
                names[g.root(p)].append(net)
                page["flags"].append(net)
                continue
            if sk == 22:
                localties.append([g.root(trans(c, p, mode)) for pid, p, pa in pins])
                diag["short_symbol"] += 1
                continue
            if not ref:
                diag["no_ref_" + str(sk)] += 1
                if not sym:
                    diag["no_sym"] += 1
                continue
            if not pins:
                diag["no_pins"] += 1
                seen["no_pins"].append([uid, ref, part, sid, sk])
            if not sym:
                diag["no_sym"] += 1
            # Preserve the field used for display. A device title is not necessarily a purchasing code.
            model_source, model = next(
                (
                    (src, norm(v))
                    for src, v in (
                        ("Manufacturer Part", a.get("Manufacturer Part")),
                        ("Device.title", dm.get("title")),
                        ("DeviceName.name", cdev.get("name")),
                        ("Symbol.title", sym.get("title")),
                    )
                    if norm(v)
                ),
                ("", ""),
            )
            value_source, value = next(
                (
                    (src, v)
                    for src, v in (
                        ("Value", norm(a.get("Value"))),
                        ("Resistance", norm(a.get("Resistance"))),
                        ("Capacitance", norm(a.get("Capacitance"))),
                        ("Inductance", norm(a.get("Inductance"))),
                        ("Name", named(a)),
                    )
                    if v
                ),
                ("", ""),
            )
            bom_source = next(
                (
                    src
                    for src, obj in [
                        ("ATTR", aa),
                        ("COMPONENT", ca),
                        ("DEVICE", da),
                        ("PART", sa.get(part)),
                    ]
                    if isinstance(obj, dict) and obj.get("Add into BOM") is not None
                ),
                "",
            )
            rec = {
                "ref": ref,
                "model": model,
                "value": value,
                "name": named(a),
                "sym": sym.get("title", ""),
                "id": clean(a.get("Unique ID")) or ("ref:" + ref),
                "part": part,
                "device": norm(dm.get("title")),
                "bom": yesno(a.get("Add into BOM")),
                "to_pcb": yesno(a.get("Convert to PCB")),
                "pins": [],
                "x": c.get("x"),
                "y": c.get("y"),
                "rot": c.get("rotation", 0),
                "mirror": c.get("isMirror", False),
                "footprint": norm(unjson(ca.get("FootprintName")).get("name"))
                or norm(a.get("Supplier Footprint")),
                "aux": {
                    k: norm(a[k])
                    for k in (
                        "Voltage Rating",
                        "Voltage Rated",
                        "Type",
                        "Power(Watts)",
                        "LCSC Part Name",
                        "Current - Saturation(Isat)",
                        "DC Resistance(DCR)",
                        "Supplier Part",
                        "Tolerance",
                        "Current Rating",
                        "Temperature Coefficient",
                        "Capacitance",
                        "Resistance",
                        "Inductance",
                        "Frequency",
                    )
                    if a.get(k)
                },
            }
            rec["dnp_marker"] = bool(
                re.search(
                    r"(^|[/ _(-])(NC|DN[IFP]|DNP|N/?F|N/?M|NOMOUNT|DNI|不贴|不装|不焊)(?:$|[/ _)-])",
                    " ".join([value, rec["name"]]),
                    re.I,
                )
            )
            rec.update(
                {"model_source": model_source, "value_source": value_source, "bom_source": bom_source}
            )
            if cid in conflicts:
                rec["attr_conflicts"] = conflicts[cid]
            page["components"].append(rec)
            rev = Counter()
            for pid, p, pa in pins:
                pi = filled(pa, ai.get(cid + "-" + pid))
                num = clean(pi.get("Pin Number"))
                name = clean(pi.get("Pin Name"))
                pt = trans(c, p, mode)
                pin = {
                    "num": num,
                    "name": name,
                    "net": "",
                    "nc": yesno(pi.get("NO_CONNECT")) == "yes",
                    "xy": pt,
                }
                if not num:
                    diag["empty_pin_num"] += 1
                if pt in line_endpoints:
                    diag["pin_on_line_end"] += 1
                if pin["nc"]:
                    diag["explicit_nc"] += 1
                diag["pins"] += 1
                rec["pins"].append(pin)
                points[g.root(pt)].append((ref, pin))
            if "pinClass" in ca and ca["pinClass"]:
                diag["pinclass"] += 1
        localgroups = {}
        for key, l in points.items():
            labels = list(dict.fromkeys(names.get(key, [])))
            if len(labels) > 1:
                diag["multiname"] += 1
                seen["multiname"].append([page["title"], labels, [r + "." + p["num"] for r, p in l]])
            if labels:
                name = labels[0]
            elif len(l) > 1 or (len(l) == 1 and l[0][1]["xy"] in line_endpoints):
                name = "@" + str(page["order"]) + ":" + min(r + "." + p["num"] for r, p in l)
            else:
                name = ""
            localgroups[key] = name
            for r, p in l:
                p["net"] = name
                if len(labels) > 1:
                    p["aliases"] = labels[1:]
                # Tiny export-coordinate differences can detach an exact endpoint.
                # Keep the empty offline result and require native evidence, never a radius-only merge.
                cand = idx["pin"].get((r, p["num"]))
                if not name and not p["nc"] and cand and len(cand) == 1:
                    net = next(iter(cand))
                    if net and not net.startswith(("$", "@")):
                        nearby = [
                            q
                            for q in line_endpoints
                            if 0 < math.dist(p["xy"], q) < 0.05 and net in names.get(g.root(q), [])
                        ]
                        if len(nearby) == 1:
                            p.update(
                                {
                                    "offline_net": "",
                                    "net": net,
                                    "resolved_by": "native_sch_pin",
                                    "nearby_endpoint": nearby[0],
                                }
                            )
                            diag["native_endpoint"] += 1
                            seen["native_endpoint"].append(
                                [page["title"], r, p["num"], net, p["xy"], nearby[0]]
                            )
                if p["net"].startswith("@"):
                    diag["anonymous"] += 1
                elif p["net"]:
                    diag["named"] += 1
                if p["nc"] and p["net"]:
                    diag["named_nc"] += 1
        for nodes in localties:
            page["shorts"].append([localgroups.get(k) or (names.get(k) or [""])[0] for k in nodes])
        page["flags"] = sorted(set(page["flags"]))
        page["net_labels"] = sorted({v for values in names.values() for v in values})
        page["components"].sort(key=lambda c: natural(c["ref"]))
    for bid, b in boards.items():
        b["pages"].sort(key=lambda pg: (pg["sch"], pg["order"], pg["title"]))
        comps = sum([p["components"] for p in b["pages"]], [])
        refs = Counter(c["ref"] for c in comps)
        b["nref"] = len(refs)
        if not comps:
            continue
        unq = defaultdict(set)
        for c in comps:
            unq[c["ref"]].add(c["id"])
        for ref, ids in unq.items():
            if len(ids) > 1:
                diag["duplicate_ref"] += 1
                seen["duplicate_ref"].append([b["title"], ref, len(ids)])
        if len(maps[bid]) != 1:
            continue
        mp = maps[bid][0]
        for c in comps:
            ref = c["ref"]
            if ref not in mp:
                diag["no_pcbref"] += 1
                continue
            for p in c["pins"]:
                if p["num"] not in mp[ref]:
                    diag["missing_pad"] += 1
                    continue
                tgt = mp[ref][p["num"]]
                p["pad"] = tgt
                net = p["net"]
                diag["mapped"] += 1
                if tgt == "MULTIPLE":
                    diag["ambiguous_pad"] += 1
                    continue
                if not tgt and not net:
                    diag["both_empty"] += 1
                    continue
                if not net:
                    diag["only_pcb"] += 1
                    continue
                if not tgt:
                    diag["only_sch"] += 1
                    continue
                if net.startswith("@"):
                    diag["anon_with_pcb"] += 1
                    continue
                if tgt == net or tgt in p.get("aliases", []):
                    diag["match"] += 1
                    continue
                diag["diff"] += 1
                seen["diff"].append(
                    [b["title"], ref, p["name"], p["num"], net, tgt, c["rot"], c["mirror"]]
                )
    return enrich_status(
        {"boards": list(boards.values()), "stats": dict(diag), "warnings": dict(seen)}, D
    )


def natural(s):
    return [int(v) if v.isdigit() else v.lower() for v in re.split(r"(\d+)", s)]
