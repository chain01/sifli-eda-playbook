"""以指定引脚为起点提取局部拓扑。跨过元件表示查看另一侧，不合并网络。"""

import re
from collections import defaultdict, deque


def collect(e, g, a):
    ref = a.ref.strip()
    nums = [n.strip() for n in re.split(r"[,，、\s]+", a.pins) if n.strip()]
    if not ref or not nums:
        raise ValueError("请指定基准元件和一个或多个引脚。")
    if a.depth < 0 or a.depth > 5:
        raise ValueError("展开级数应为 0 至 5。")
    b = g.get("layout") or {}
    native = g.get("native") or {}
    pbn = b.get("native") or {}
    pool = list(e.endp(g))
    byref = defaultdict(list)
    bynet = defaultdict(list)
    pcb = defaultdict(list)
    cells = defaultdict(list)
    flags = []
    for rec in pool:
        p, c, q = rec
        byref[c["ref"]].append(rec)
        n = e.realnet(q)
        if n:
            bynet[n].append(rec)
    for c in b.get("parts", []):
        pcb[c["ref"]].append(c)
        for q in c.get("pads", []):
            if q[0]:
                cells[(c["ref"], str(q[0]))].append(q)
    sources = [k for k in byref if e.matches(k, ref)]
    if len(sources) != 1:
        raise ValueError("未定位唯一原理图位号，请核对板卡、大小写与器件编号。")
    base = sources[0]
    seed = []
    for num in nums:
        sel = [z for z in byref[base] if e.matches(z[2]["num"], num)]
        if not sel:
            raise ValueError("未找到该原理图脚。" + base + "." + num)
        if len(sel) > 1:
            flags.append(base + "." + num + " 有重复引脚，逐项核对图页与焊盘。")
        seed.extend(sel)
    if len(pcb[base]) != 1:
        flags.append("基准位号无唯一 PCB 实例，相对摆位保留待核。")
    pivot = pcb[base][0] if len(pcb[base]) == 1 else {}

    def physical(pad):
        return {"网": pad[2], "面或层": pad[5], "中心mm": pad[3:5]}

    def addr(r):
        p, c, q = r
        return c["ref"] + "." + q["num"]

    def brief(r):
        p, c, q = r
        return {
            "图页": p["title"],
            "位置": addr(r),
            "脚名": q["name"],
            "图上网": q["net"],
            "原生原理图": q.get("sn"),
            "原生PCB": q.get("pn"),
            "焊盘": [physical(v) for v in cells[c["ref"], q["num"]]],
            "另有网名": q.get("aliases", []),
            "NC": q["nc"],
        }

    def ispair(r):
        if not re.fullmatch(r"(?:R|C|L|FB|F|JMP|JP|RJ)\d+[A-Z]?", r, re.I):
            return False
        pins = byref[r]
        return len(pins) == 2 and len(set(t[2]["num"] for t in pins)) == 2

    def direction(y):
        if y.get("side") == 1:
            return "顶层"
        if y.get("side") == 2:
            return "底层"
        return y.get("side")

    def shift(z):
        if not pivot:
            return None
        if any(not isinstance(c.get(k), (int, float)) for c in (z, pivot) for k in ("x", "y")):
            return None
        return [round(z[k] - pivot[k], 5) for k in ("x", "y")]

    def pos(z):
        return {
            "PCB料号或名称": z.get("model"),
            "封装": z.get("footprint"),
            "PCB列单": e.bom(z.get("bom")),
            "面": direction(z),
            "角度": z.get("angle"),
            "基点mm": [z.get("x"), z.get("y")],
            "相对基点mm": shift(z),
        }

    def rail(n):
        return bool(e.RAIL.search(n) or re.fullmatch(r"(?:DGND|AGND|VSSA|GND[A-Z]*|[VA]DD|0)", n, re.I))

    def ground(n):
        return bool(re.fullmatch(r"(?:GND[0-9A-Z_]*|[DAPSR]GND|VSS[0-9A-Z_]*|0)", n, re.I))

    zeros = e.jumpers(g)
    zeroes = defaultdict(list)
    for r, u, v, on, states in zeros:
        if on:
            zeroes[u].append((r, v))
            zeroes[v].append((r, u))
    rats = pbn.get("rats") or {}
    ratq = dict(rats.get("nets", []))
    wanted = {addr(r) for r in seed}
    rootnets = list(dict.fromkeys(e.realnet(q) for _, _, q in seed if e.realnet(q)))
    seen = set(rootnets)
    todo = deque((n, 0) for n in rootnets)
    steps = []
    links = []
    reached = {base}
    shown = {base}
    edone = set()
    for rec in seed:
        q = rec[2]
        if not e.realnet(q):
            flags.append(addr(rec) + " 无明确原理图网，NC 和图纸状态需另核。")
    while todo:
        n, depth = todo.popleft()
        rows = bynet[n]
        # 以种子和可展开的无源件为先，保留真实脚号和网络分区。
        rows = sorted(
            rows,
            key=lambda r: (0 if addr(r) in wanted else 1 if ispair(r[1]["ref"]) else 2, e.nat(addr(r))),
        )
        coords = []
        targets = []
        zz = zeroes[n]
        if len(zz) >= 2 and not ground(n):
            if len({v for r, v in zz if rail(v)}) > 1:
                flags.append(
                    "多路异名电源候选。"
                    + n
                    + " 通过列入图纸 BOM 的 0 Ω 到 "
                    + "、".join(r + " → " + v for r, v in zz)
                    + "，先核装配互斥与实际电压。"
                )
            elif not rail(n):
                flags.append(
                    n
                    + " 有多路列入图纸 BOM 的 0 Ω 分支。"
                    + "、".join(r + " → " + v for r, v in zz)
                    + "，核实各自用途和实际装配。"
                )
        for r in rows:
            p, c, q = r
            ref = c["ref"]
            reached.add(ref)
            pad = cells[ref, str(q["num"])]
            if q.get("aliases") or c.get("attr_conflicts"):
                flags.append(addr(r) + " 有别名或属性冲突，先核原生记录。")
            if (
                q.get("sn")
                and q.get("pn")
                and q["sn"] != q["pn"]
                and not (e.AUTO.match(q["sn"]) or e.AUTO.match(q["pn"]))
            ):
                flags.append(addr(r) + "  图板网名有差异。" + q["sn"] + " / " + q["pn"])
            for d in pad:
                if d[2]:
                    coords.append(d[2])
            if not ispair(ref) or ref == base or ref in edone:
                continue
            if depth >= a.depth or ground(n) or (rail(n) and n not in rootnets):
                continue
            pair = byref[ref]
            nxt = next(t for t in pair if t[2]["num"] != q["num"])
            other = e.realnet(nxt[2])
            if not other or other == n:
                continue
            edone.add(ref)
            stop = rail(other) and other not in rootnets
            links.append(
                {
                    "图页": p["title"],
                    "从网": n,
                    "本侧": addr(r),
                    "器件": c["model"],
                    "值或名称": c["value"],
                    "图纸BOM": e.bom(c["bom"]),
                    "选配标记": c["dnp_marker"],
                    "另侧": addr(nxt),
                    "另侧网": other,
                    "边界": "电源或地，不再展开" if stop else "单独网络",
                }
            )
            if not stop and other not in seen:
                seen.add(other)
                todo.append((other, depth + 1))
        subset = e.trim(rows, a.limit)
        shown.update(r[1]["ref"] for r in subset)
        for nn in e.vals(coords):
            nt = b.get("net", {}).get(nn, {})
            if ratq.get(nn, 0):
                flags.append("原生飞线。" + nn + " 有 " + str(ratq[nn]) + " 条，请查两端实际连接。")
            targets.append(
                {
                    "PCB网": nn,
                    "线段数": nt.get("segments"),
                    "整网平面长mm": nt.get("mm"),
                    "整网过孔": nt.get("vias"),
                    "原生飞线": ratq.get(nn, 0) if "total" in rats else None,
                }
            )
        if len(targets) > 1:
            flags.append(n + " 对应多个 PCB 焊盘网络，请核对网表版本、网桥和互斥选件。")
        steps.append(
            {
                "网络": n,
                "距起点的元件级数": depth,
                "引脚记录数": len(rows),
                "端点": [brief(r) for r in subset],
                "焊盘网汇总": e.trim(targets, a.limit),
            }
        )
    scmods = {r[0]: r[1] for r in native.get("nl", []) if r[1]}
    pcmods = {r[0]: r[1] for r in pbn.get("nl", []) if r[1]}
    if not pbn.get("ok"):
        flags.append("未取得原生 PCB 网表与飞线。几何和文件属性仅供初筛。")
    for r in reached:
        if r in scmods and r in pcmods and scmods[r] != pcmods[r]:
            flags.append(r + " 原生图板料号不同。" + scmods[r] + " / " + pcmods[r])
    for v in native.get("drc", []):
        if v.get("rule") in ("GLOBALNETSHORTED", "NETSHORTED", "PIN2PAD", "MISSFOOTPRINT"):
            flags.append(
                "本板原生检查含 "
                + v["rule"]
                + " "
                + str(v.get("net") or "")
                + "，请进一步定位是否涉及该模块。"
            )
    mat = []
    for r in sorted(
        shown | edone, key=lambda v: (0 if v == base else 1 if v in edone else 2, e.nat(v))
    ):
        sub = byref[r]
        row = {
            "位号": r,
            "原理图页": e.vals(p["title"] for p, c, q in sub),
            "料号或器件名": e.vals(c["model"] for p, c, q in sub),
            "值或名称": e.vals(c["value"] for p, c, q in sub),
            "原图BOM": e.vals(e.bom(c["bom"]) for p, c, q in sub),
            "选配标记": any(c["dnp_marker"] for p, c, q in sub),
            "原生料号": [scmods.get(r), pcmods.get(r)],
            "PCB实例": [pos(c) for c in pcb[r]],
        }
        mat.append(row)
    traces = [
        e.only(t, "net src dst src_func dst_func path_mm net_mm quality path_vias layers max_offset_mm")
        for t in b.get("paths", [])
        if t["src"] in wanted or t["dst"] in wanted
    ]
    metrics = [
        t
        for t in b.get("metrics", [])
        if t["src"] + "." + t["pin"] in wanted or t["to"] + "." + t["pin2"] in wanted
    ]
    if not b.get("tracks"):
        flags.append("未见同板普通走线。不能由这份资料推导实际布线。")
    return {
        "板卡": g["key"] + " " + g["title"],
        "基准": base,
        "实际选中": [brief(r) for r in seed],
        "优先复核": sorted(
            set(flags),
            key=lambda t: (
                0
                if ("GLOBALNETSHORTED" in t or "原生图板料号" in t or "多路异名电源" in t)
                else 1
                if t.startswith("原生飞线")
                else 2,
                t,
            ),
        ),
        "计数": {
            "网络": len(steps),
            "两脚器件关系": len(links),
            "相关位号": len(reached),
            "摆位行": len(mat),
            "近端测量": len(metrics),
            "候选路径": len(traces),
        },
        "网络分组": e.trim(steps, a.limit),
        "跨器件关系": e.trim(links, a.limit),
        "物料与摆位": e.trim(mat, a.limit),
        "同网邻近候选": e.trim(metrics, a.limit),
        "端点路径": e.trim(traces, a.limit),
        "原生摘要": e.drc(g),
        "口径": "按原生原理图网分组，缺少原生字段时使用本地图纸连接。只跨识别到的两脚 R/C/L/磁珠等查看邻网，含候选和未装件，不视为电气短接。遇供电与地停止外扩。坐标为设计基点，单位 mm，X 向右、Y 向上，未按基准器件角度反旋。底面与顶面用同一板坐标。偏心、换层、孔深、参考地、组装和工作模式须另核。用 --limit 0 取全部。",
    }
