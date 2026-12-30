"""从选定板卡生成本地可编辑评审底稿。所有工程字符串按普通文本处理。"""

import io
import json
import math
import re
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path


def asstr(v):
    if v is None:
        return ""
    if isinstance(v, (list, dict, tuple)):
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    return str(v)


def uniq(it):
    return list(dict.fromkeys(str(v) for v in it if v is not None and str(v).strip()))


def join(it, sep="、"):
    return sep.join(uniq(it))


def lineheight(s, width):
    w = max(6, width - 2)
    return sum(
        max(1, math.ceil(sum(2 if unicodedata.east_asian_width(c) in "FWA" else 1 for c in b) / w))
        for b in asstr(s).splitlines()
    )


def clip(s, limit=270):
    s = asstr(s)
    return s if len(s) <= limit else s[: limit - 9] + "…（见来源）"


def layer(l):
    return {1: "顶层", 2: "底层", 12: "多层"}.get(l, str(l or ""))


def state(v):
    return "未取得" if v is None else v


def refpin(c, q):
    return str(c["ref"]) + "." + str(q["num"])


def visible(q, key, empty="未映射"):
    if key not in q:
        return empty
    return q[key] if q[key] else "〈空〉"


def domain(s):
    if re.match("^(GND|VSS|DGND|AGND|EP_GND|VSSA|GNDA)", s, re.I):
        return "地"
    if re.search("BUCK|DCDC|^LX$|VSW", s, re.I):
        return "降压"
    if re.search("VDD|VCC|VIO|VOUT|LDO|VREF|VBUS|VBAT|PVDD|VSYS|VIN|VCORE|BATT", s, re.I):
        return "电源或基准"
    if re.search("XTAL|XIN|XOUT|XOSC|HXT_|LXT_", s, re.I):
        return "晶体或时钟"
    if re.search("^(ANT|RF|BT_ANT)", s, re.I):
        return "射频"
    if re.search("RST|RESET|BOOT|PWKEY|SWD|DEBUG|POWERKEY|PWRKEY", s, re.I):
        return "启动或调试"
    return ""


def grouped(e, x, g):
    b = g.get("layout") or {}
    pages = g.get("pages", [])
    candidates = []
    allpins = list(e.endp(g))
    sch = defaultdict(list)
    parts = defaultdict(list)
    by_net = defaultdict(list)
    by_pad = defaultdict(list)
    for p in pages:
        for c in p["components"]:
            if not sch[c["ref"]]:
                candidates.append(c)
            sch[c["ref"]].append((p, c))
    for p, c, q in allpins:
        if e.realnet(q):
            by_net[e.realnet(q)].append((p, c, q))
    for c in b.get("parts", []):
        parts[c["ref"]].append(c)
        for pad in c["pads"]:
            if pad[0]:
                by_pad[c["ref"], pad[0]].append((c, pad))
    return b, allpins, sch, parts, by_net, by_pad


def prepare(e, x, g):
    from argparse import Namespace

    from near_reader import analyze

    b, allpins, sch, parts, by_net, by_pad = grouped(e, x, g)
    local = bool(x.get("local"))
    native = g.get("native") or {}
    pn = b.get("native") or {}
    record = e.audit(x, g, Namespace(limit=0))
    chips = {i["ref"]: i["model"] for i in g.get("chips", []) if i.get("ref")}
    chips.update({c["ref"]: c["model"] for p, c, q in allpins if e.looks_chip(c)})
    nets = b.get("net", {})
    rats = pn.get("rats", {})
    ratsby = dict(rats.get("nets", []))
    bm = {a[0]: a[1] for a in pn.get("nl", []) if a[1]}
    sm = {a[0]: a[1] for a in native.get("nl", []) if a[1]}
    name = g["key"] + "  /  " + g["title"]
    tabs = []

    def add(title, desc, heads, widths, rows, edit=(), cols=1):
        heads = heads.split("|")
        rows = list(rows)
        assert len(heads) == len(widths) and all(len(row) == len(heads) for row in rows), title
        tabs.append((title, desc, heads, widths, rows, edit, cols))

    sched = []
    for n in record["复核线索"]:
        cat = n.get("类别", "")
        src = n.get("source_url", "")
        h = n.get("title") or "　".join(
            [str(n[k]) for k in ["网", "页", "位置", "状态", "位号", "位号候选"] if k in n]
        )
        rest = {
            k: v
            for k, v in n.items()
            if k
            not in (
                "类别",
                "title",
                "evidence",
                "action",
                "source_url",
                "id",
                "rule_id",
                "board",
                "ref",
            )
        }
        msg = n.get("evidence") or "　".join(f"{k} {asstr(v)}" for k, v in rest.items())
        action = n.get("action") or "对照正确版次的设计、原生检查及正式装配表，补核证据。"
        sched.append(
            [
                cat,
                h or n.get("ref") or "本板",
                clip(msg, 530),
                action,
                n.get("rule_id", ""),
                "待确认",
                "",
                "",
                src,
            ]
        )
    if local:
        sched.insert(
            0,
            [
                "待补原生证据",
                "当前文件",
                "现有工程文件仅按静态图元解析。没有本轮原生网表、飞线或规则检查结论。",
                "用同版立创副本核实输出。保留版本、规则覆盖范围与截图。",
                "",
                "待确认",
                "",
                "",
                "",
            ],
        )
    sched += [
        ["固定核对", a, h, q, "", "待确认", "", "", ""]
        for a, h, q in [
            (
                "产品版本",
                "目标料号、供电、外设及装配方案需固定。",
                "收齐签字版本的需求、BOM 和不装清单。",
            ),
            (
                "电源与启动",
                "上电、工作、休眠、掉电可能有不同负载和引脚角色。",
                "核每条供电的并发峰值、复位拉阻、时序与回灌。",
            ),
            (
                "制造与接口",
                "叠层、板厂能力、连接器视角和外壳净空决定实际边界。",
                "核工艺、实际阻抗与每段的连续参考层，签字确认。",
            ),
            (
                "发布前",
                "走线长度、图纸属性与正式装配和实物需分开确认。",
                "重查当前版原生结果、生产文件与样机测试。",
            ),
        ]
    ]
    add(
        "待核事项",
        "每项填责任人和关闭证据。复核线索是待调查的条件，不能直接当成确认故障。",
        "类别|位置或问题|观察到什么|建议复核|规则号|状态|责任人|补充证据|原厂原文",
        [20, 29, 52, 42, 14, 14, 13, 35, 21],
        sched,
        (5, 6, 7),
        2,
    )
    pinrows = []
    powers = []
    ports = []
    jmp = e.jumpers(g)
    hops = defaultdict(list)
    for ref, a, d, on, flags in jmp:
        for n, other in ((a, d), (d, a)):
            hops[n].append((ref, other, on))

    def peers(net, pin, n=11):
        if not net:
            return ""
        t = uniq(refpin(c, q) for p, c, q in by_net.get(net, []) if refpin(c, q) != pin)
        return "、".join(t[:n]) + (f" 等 {len(t)} 脚" if len(t) > n else "")

    for p, c, q in allpins:
        r = c["ref"]
        pin = refpin(c, q)
        net = e.realnet(q) or ""
        foot = by_pad.get((r, q["num"]), [])
        nm = q["name"] or ""
        fn = domain(nm.split("/")[0]) or (domain(nm) if re.search("XTAL|RESET|BOOT", nm, re.I) else "")
        potential = fn or (domain(net) if not e.AUTO.match(net) else "")
        padnet = join((a[2] or "〈空〉" for cx, a in foot))
        xy = join((layer(a[5]) + " " + str(a[3]) + " / " + str(a[4]) for cx, a in foot))
        title = p["title"]
        if r in chips and potential:
            more = join((a + " → " + z + ("（列入）" if on else "（待核）") for a, z, on in hops[net]))
            powers.append(
                [potential, pin, nm, title, net, peers(net, pin, 8), more, padnet, xy, "", "", ""]
            )
        tag = (
            "主控"
            if r in chips
            else "连接器"
            if re.match(r"^(J|CN|FPC|P|USB|H|CON|HDMI|SLOT|CARD|JST|BTB|LCD)\d+", r, re.I)
            else "其他"
        )
        if tag != "其他":
            ports.append(
                [
                    tag,
                    pin,
                    title,
                    nm,
                    net,
                    peers(net, pin, 7),
                    padnet or "未匹配或无网",
                    xy,
                    "",
                    "",
                    "",
                    "",
                ]
            )
        status = {
            "exact": "同名",
            "different": "核异名",
            "no_pad": "查焊盘号",
            "explicit_nc": "NC",
            "anonymous": "自动名待配",
            "no_pcb_ref": "未匹配位号",
            "no_pcb": "无配套板图",
            "empty": "空",
            "sch_only": "图侧有网",
            "pad_only": "焊盘有网",
            "multi_pad": "复核多焊盘",
        }.get(q.get("status"), q.get("status", ""))
        pinrows.append(
            [
                r,
                q["num"],
                title,
                nm,
                q["net"],
                visible(q, "sn", "未取得" if local else "未映射"),
                visible(q, "pn", "未取得" if local else "未映射"),
                padnet or "未匹配",
                xy,
                "是" if q.get("nc") else "",
                join(q.get("aliases") or []),
                status,
                peers(net, pin, 6),
            ]
        )
    sortkey = lambda x: (0 if x[0] == "主控" else 1, e.nat(x[1]))
    powers.sort(key=lambda x: (x[0], e.nat(x[1])))
    ports.sort(key=sortkey)
    add(
        "主控与电源",
        "按思澈主控的脚名或网名初选电源、晶体和关键脚。0 Ω 只列直接相邻选项。人工填写供电方向、电压和时序，不按网名猜实装。",
        "功能候选|位号.脚|功能名与复用|图页|原理图网|同网端点示例|候选 0 Ω 通路|PCB 焊盘网|层面 X / Y mm|实际来源与方向|电压及条件|复核或测试点",
        [15, 14, 36, 25, 22, 36, 38, 20, 27, 24, 22, 26],
        powers,
        (9, 10, 11),
        2,
    )
    add(
        "主控与接口",
        "按主控与常用接口位号筛选。完整范围见“全部引脚”。方向、电平、固件与实际装配均须按目标版本确认。",
        "类别|位号.脚|图页|脚名|图纸网|同网端点示例|焊盘网|层面 X / Y mm|方向与电平|上电状态|固件用途|线序与接点面",
        [13, 15, 23, 38, 23, 37, 20, 26, 21, 21, 23, 22],
        ports,
        (8, 9, 10, 11),
        2,
    )
    zrows = []
    for r, a, d, on, flags in sorted(jmp, key=lambda row: e.nat(row[0])):
        c = sch[r][0][1]
        other = join(
            ref
            for v in (a, d)
            if len(hops[v]) <= 8 and not e.RAIL.search(v)
            for ref, n, flag in hops[v]
            if ref != r
        )
        zrows.append(
            [
                r,
                c["value"],
                e.bom(flags),
                "有" if c.get("dnp_marker") else "",
                a,
                peers(a, "", 6),
                d,
                peers(d, "", 6),
                other,
                "待确认",
                "",
                "",
            ]
        )
    add(
        "零欧选项",
        "只收录可从标称值识别且两端网名明确的 0 Ω。共节点选件可能并非互斥。图纸 BOM 不代表实装，核对 NF、DNP 及生产清单。",
        "位号|标称值|图纸 BOM|不贴标记|网络 A|A 端附近引脚|网络 B|B 端附近引脚|共节点选件|实际装配|所属配置|证据",
        [14, 16, 12, 13, 23, 33, 23, 33, 27, 15, 22, 34],
        zrows,
        (9, 10, 11),
    )
    metrics = b.get("metrics") if b else None
    if b and metrics is None:
        metrics = analyze(b)
    mr = []
    for t in metrics or []:
        mr.append(
            [
                t["kind"],
                t["src"] + "." + t["pin"],
                t["pin_name"],
                t["net"],
                t["to"] + "." + t["pin2"],
                t["value"],
                t["assembly"],
                t["candidates"],
                "同面" if t["same_side"] else "异面",
                t["direct_mm"],
                t["trace_mm"] if t["trace_mm"] is not None else "待逐层查",
                t.get("ground_via_mm"),
                "",
                "",
            ]
        )
    add(
        "摆位与回路",
        "单位 mm。按 PCB 料号和脚名识别，优先选同网且列入的邻近候选。投影未计孔深，同层路径只追焊盘中心。地孔为候选，需另查实际地铜。",
        "功能|起点|PCB 脚名|网名|邻近候选|值或名称|PCB 列单|候选数|位置|投影中心距|同层路径|候选地孔距|回路复核|建议改动",
        [12, 14, 26, 23, 15, 20, 13, 10, 10, 14, 14, 14, 33, 33],
        mr,
        (12, 13),
        2,
    )
    nrows = []
    coords = defaultdict(list)
    for r, aa in parts.items():
        for c in aa:
            for pad in c["pads"]:
                if pad[2]:
                    coords[pad[2]].append(r + "." + str(pad[0] or "?"))
    for n in sorted(set(nets) | set(ratsby) | set(coords), key=e.nat):
        if not n:
            continue
        d = nets.get(n, {})
        endpoints = uniq(coords[n])
        typ = (
            "电源或地"
            if e.RAIL.search(n)
            else "接口或时钟候选"
            if re.search(
                "USB|DP_|DM_|D[PN]$|CLK|DAT|D[0-9]|MIPI|MPI|DSI|RF|ANT|QSPI|LCD|SDIO|XTAL|EMMC|DQS|CMD",
                n,
                re.I,
            )
            else "其他"
        )
        nrows.append(
            [
                n,
                typ,
                clip("、".join(endpoints), 260),
                d.get("terminals"),
                d.get("segments"),
                d.get("mm"),
                d.get("vias"),
                join(b.get("layers", {}).get(str(z[0]), z[0]) for z in d.get("layers", [])),
                join(z[0] for z in d.get("widths", [])),
                ratsby.get(n, 0) if rats.get("total") is not None else "未取得",
                "",
                "",
                "",
            ]
        )
    nrows.sort(
        key=lambda a: (
            0
            if isinstance(a[9], int) and a[9] > 0
            else 1
            if a[1].startswith("接口")
            else 2
            if a[1].startswith("电源")
            else 3
        )
    )
    add(
        "走线与回流",
        "只列有名网络。整网长度合计铜层 LINE 和 ARC，未加铜皮、孔深或单列图形。先确认真正的端点和实装模式，再核叠层、阻抗和回流。",
        "PCB 网名|类别初筛|部分焊盘端点|焊盘数|线段数|整网 mm|过孔数|走线层|线宽 mm|原生飞线|实际收发端|参考层与回流|约束与量测结果",
        [23, 19, 51, 11, 11, 13, 11, 25, 22, 13, 25, 27, 32],
        nrows,
        (10, 11, 12),
        1,
    )
    pathrows = []
    for p in b.get("paths", []):
        pathrows.append(
            [
                p["net"],
                p["src"],
                p["dst"],
                p["src_func"],
                p["dst_func"],
                p.get("net_mm"),
                p.get("path_mm"),
                p.get("path_vias"),
                p.get("quality"),
                p.get("max_offset_mm"),
                join(p.get("layers") or []),
                ratsby.get(p["net"], 0) if rats.get("total") is not None else "未取得",
                "",
                "",
            ]
        )
    if pathrows:
        add(
            "端点量测",
            "历史快照的重点端点候选，单位 mm。空白表示未追到可用静态路径。即使存在路径，同网仍可能有飞线。偏心值、支路和跨层需复核。",
            "PCB 网名|发送端候选|接收端候选|起点脚名|终点脚名|整网|路径|路径孔|端点质量|最大偏心|图层编号|同网飞线|真实功能|支路与时序核查",
            [23, 16, 16, 26, 24, 13, 13, 11, 17, 13, 18, 13, 24, 32],
            pathrows,
            (12, 13),
            2,
        )
    add(
        "全部引脚",
        "原图导线、原生原理图与原生 PCB 的网名分开记录。自动网名可变化。本机新文件未取得原生记录，保留待查状态。",
        "位号|脚号|图页|引脚名|图上网名|原生原理图|原生 PCB|PCB 焊盘网|层面 X / Y mm|NC|别名|静态比较|同网端点示例",
        [14, 11, 26, 38, 22, 22, 22, 22, 27, 9, 28, 17, 40],
        sorted(pinrows, key=lambda x: (e.nat(x[0]), e.nat(x[1]))),
        (),
        2,
    )
    materials = []
    for r in sorted(set(sch) | set(parts), key=e.nat):
        cs = [c for p, c in sch[r]]
        pc = parts[r]
        gg = lambda k: join(c.get(k) for c in cs)
        pp = lambda k: join(c.get(k) for c in pc)
        labs = join(p["title"] for p, c in sch[r])
        codes = join(c["ref"] + " · " + str(c["x"]) + " / " + str(c["y"]) for c in pc)
        if not cs:
            st = "仅 PCB 识别到"
        elif not b:
            st = "无同板 PCB"
        elif not pc:
            st = "未匹配 PCB 位号"
        elif sm.get(r) and bm.get(r) and sm[r] != bm[r]:
            st = "原生料号差异"
        elif any(c.get("attr_conflicts") for c in cs):
            st = "多套属性"
        elif any(c.get("dnp_marker") and c.get("bom") == "yes" for c in cs):
            st = "选贴待核"
        elif len(uniq(c["bom"] for c in cs)) > 1:
            st = "多单元 BOM"
        elif gg("bom") != pp("bom"):
            st = "两侧列单待查"
        else:
            st = "核对实装"
        materials.append(
            [
                r,
                st,
                labs,
                sm.get(r, ""),
                bm.get(r, ""),
                gg("model"),
                gg("model_source"),
                gg("value"),
                gg("value_source"),
                join(e.bom(c.get("bom")) for c in cs),
                join(e.bom(c.get("bom")) for c in pc),
                pp("model"),
                pp("footprint"),
                join(layer(c["side"]) for c in pc),
                codes,
                "待确认",
                "",
                "",
            ]
        )
    materials.sort(
        key=lambda r: (
            0 if r[1] in ["原生料号差异", "多套属性", "多单元 BOM"] else 2 if r[1] == "核对实装" else 1
        )
    )
    add(
        "器件与装配",
        "位号合并多单元。库名、名称和原生料号分别保留，空白优先回原图确认。采购与实装列留给对应版本的生产资料。",
        "位号|复核提示|图页|原生图料号|原生板料号|图上料号或器件名|名称来源|标称值或名称|值来源|图纸 BOM|PCB BOM|PCB 器件名|PCB 封装|面别|PCB 基点 mm|实际装配|实物订货号|生产证据",
        [13, 20, 22, 24, 24, 26, 19, 23, 15, 13, 13, 26, 25, 12, 27, 15, 26, 30],
        materials,
        (15, 16, 17),
        2,
    )
    rules = []
    refs = []
    seen = set()
    for m in uniq(chips.values()):
        hit = e.official(m, limit=0)
        doc = hit.get("订购表") or {}
        rules.append(
            [
                m,
                "料号",
                "核对料号与封装",
                hit["匹配"],
                join([doc.get("package"), doc.get("scope")]),
                "先核实采购、封装、温度与存储配置。缺失时向原厂核实。",
                doc.get("section"),
                doc.get("source_version"),
                doc.get("source_url"),
                "待确认",
                "",
            ]
        )
        for v in hit["规则"]:
            rules.append(
                [
                    m,
                    v["id"],
                    v["title"],
                    clip(v.get("applies"), 220),
                    clip(v["check"], 340),
                    clip(v.get("exception"), 180),
                    v.get("section"),
                    v.get("source_version"),
                    v.get("source_url"),
                    "待确认",
                    "",
                ]
            )
        for p in e.INDEX["items"]:
            if p["code"] == x["code"]:
                continue
            for gc in p["groups"]:
                if m.upper() not in {z.upper() for z in gc["chips"]}:
                    continue
                if (m, gc["key"]) in seen:
                    continue
                seen.add((m, gc["key"]))
                l = p["lesson"]
                refs.append(
                    [
                        m,
                        gc["key"],
                        p["title"],
                        gc["title"],
                        gc["scope"],
                        state(gc["rat"]),
                        state(gc["drc"]),
                        l["topic"],
                        l["evidence"],
                        l["action"],
                        "",
                    ]
                )
    add(
        "原厂核对",
        "依据图纸主控候选匹配。规则需逐条确认型号、版本、封装与适用条件。未精确命中时保留待核。打开原厂链接需网络。",
        "图纸候选料号|规则|主题|适用条件|核对要求|例外与补充|章节|版本|原厂原文|状态|复核结论",
        [25, 15, 29, 37, 54, 42, 25, 19, 18, 15, 36],
        rules,
        (9, 10),
        2,
    )
    refs.sort(key=lambda r: (r[0], 0 if r[4] == "可查走线" else 1, 0 if r[5] == 0 else 1, r[1]))
    add(
        "同料号案例",
        "在本机快照内按图纸主控候选料号精确查找。排除本编号。相同走线副本仍各自列示。项目经验可能涉及其他板卡，先核同板适用性。",
        "料号|板号|工程|板卡|范围|飞线|PCB 项|工程经验|证据定位|复核动作|适用性",
        [25, 14, 35, 30, 15, 12, 12, 29, 47, 46, 31],
        refs,
        (10,),
        2,
    )
    issues = []
    for a in native.get("drc", []):
        issues.append(
            [
                "原理图",
                a["type"],
                a["rule"],
                a.get("net"),
                a["count"],
                "关联图元",
                clip(a.get("objects", [])[:4], 210),
                "",
                "",
            ]
        )
    for p in pn.get("drc", []):
        issues.append(
            [
                "PCB",
                "检查组",
                p["name"],
                clip(p.get("nets", []), 200),
                p["count"],
                "分组明细",
                clip(p.get("examples", [])[:3], 320),
                "",
                "",
            ]
        )
    for n, v in ratsby.items():
        issues.append(
            [
                "PCB",
                "飞线",
                "未连接关系",
                n,
                v,
                "飞线条数",
                "与 Connection Error 可能重复计入，请分别看。",
                "",
                "",
            ]
        )
    add(
        "原生记录",
        "立创原生检查与飞线来自知识库对应快照。同一问题可能出现在多个检查项，勿相加计故障。对新文件本表为空，需在当前版本单独运行原生检查。",
        "来源|类型|规则|网络或涉及范围|计数|口径|定位示例|责任人|关闭记录",
        [13, 15, 30, 44, 10, 15, 57, 16, 34],
        issues,
        (7, 8),
        2,
    )
    for n, desc, heads, ws, rs, ed, co in tabs:
        if len(rs) > 1048560:
            raise ValueError("记录超过 Excel 单页范围，需先分板。")
    count = dict((n, len(r)) for n, d, h, w, r, u, c in tabs)
    return tabs, dict(
        file=x["title"],
        code=g["key"],
        title=g["title"],
        local=local,
        parts=g["nref"],
        pages=len(g["pages"]),
        chips=join([k + " " + v for k, v in chips.items()]),
        pcb=b.get("title", "未绑定 PCB"),
        rat=state(rats.get("total")),
        scount=len(native["drc"]) if native.get("ok") else "未取得",
        pcount=sum(p["count"] for p in pn["drc"]) if pn.get("ok") else "未取得",
        n=count,
        source=record["板卡信息"]["数据"],
        summary=x.get("lesson", {}),
    )


def export(e, x, g, destination):
    try:
        import xlsxwriter
    except ImportError:
        raise RuntimeError(
            "生成 Excel 需要 XlsxWriter。请使用 Codex 随附的 Python，或在运行环境装入 XlsxWriter。"
        )
    import urllib.parse

    output = Path(destination).expanduser().resolve()
    if output.suffix.lower() != ".xlsx":
        raise ValueError("底稿文件名需要以 .xlsx 结尾。")
    if output.exists():
        raise FileExistsError("已存在同名文件，请给新底稿另取名称。")
    if not output.parent.is_dir():
        raise FileNotFoundError("请使用已存在的本地文件夹。")
    tabs, m = prepare(e, x, g)
    buffer = io.BytesIO()
    book = xlsxwriter.Workbook(
        buffer,
        {
            "in_memory": True,
            "strings_to_formulas": False,
            "strings_to_urls": False,
            "strings_to_numbers": False,
        },
    )
    book.set_properties(
        {
            "title": clip(m["file"], 74) + " · 单板设计评审",
            "author": "思澈 EDA 设计助手",
            "comments": "图纸与实装分别核对，历史数据仅供参考。",
        }
    )

    def fmt(**kw):
        default = {
            "font_name": "Microsoft YaHei",
            "font_size": 10,
            "font_color": "#183946",
            "valign": "vcenter",
            "text_wrap": True,
        }
        default.update(kw)
        return book.add_format(default)

    big = fmt(bold=True, font_size=16, font_color="#FFFFFF", bg_color="#123846", indent=1)
    hdr = fmt(bold=True, font_color="#FFFFFF", bg_color="#086F6B", align="center")
    small = fmt(font_size=10, font_color="#315966", bg_color="#EDF5F4", indent=1)
    back = fmt(bold=True, font_color="#A3EDDB", bg_color="#123846", align="center", underline=True)
    link = fmt(font_color="#00786F", bold=True, underline=True, bg_color="#EAF5F2", align="center")
    title = fmt(bg_color="#E3EEEF", font_color="#144556", bold=True, align="center")
    value = fmt(font_color="#173D49", bg_color="#F6F9FA", indent=1)
    warn = fmt(bg_color="#FFF1EA", font_color="#9E461C", bold=True, indent=1)
    muted = fmt(bg_color="#F8FAFA", font_color="#69818B", align="center")
    cells = {
        (style, alt): fmt(
            bg_color=(
                ["#FFFFFF", "#F3F7F8"]
                if style == 0
                else ["#FFF5D9", "#FFF1CC"]
                if style == 1
                else ["#E7F4F1", "#DEF0EC"]
            )[alt],
            bold=style == 2,
            font_color="#096D66" if style == 2 else "#715116" if style == 1 else "#203D4A",
            bottom=1,
            bottom_color="#E3ECEF",
            align="left" if style != 2 else "center",
        )
        for style in (0, 1, 2)
        for alt in (0, 1)
    }

    def setup(s):
        s.hide_gridlines(2)
        s.set_zoom(86)
        s.set_landscape()
        s.set_paper(8)
        s.fit_to_pages(1, 0)
        s.set_margins(0.28, 0.28, 0.38, 0.40)
        s.set_footer("&L思澈硬件设计　·　内部复核&R&P / &N")
        s.set_tab_color("#148471")

    home = book.add_worksheet("评审首页")
    setup(home)
    home.set_tab_color("#10394A")
    home.set_portrait()
    home.set_paper(9)
    home.fit_to_pages(1, 1)
    home.set_zoom(93)
    for i, w in enumerate([20, 13, 17, 16, 19, 20, 18, 15]):
        home.set_column(i, i, w)
    home.merge_range("A1:H1", "单板设计评审底稿　 /　" + clip(m["code"], 50), big)
    home.set_row(0, 40)

    def row(rownum, k, v, ft=value):
        home.write(rownum - 1, 0, k, title)
        home.merge_range(rownum - 1, 1, rownum - 1, 7, clip(v, 310), ft)
        home.set_row(rownum - 1, max(26, min(90, 16 * lineheight(clip(v, 310), 110) + 7)))

    row(2, "工程与板卡", m["file"] + "  /  " + m["title"])
    row(3, "本次覆盖", f"{m['pages']} 页原理图，{m['parts']} 个板内位号。PCB　{m['pcb']}")
    row(4, "主控候选", m["chips"] or "未按常用位号和思澈主控料号识别。请核实目标器件。")
    row(5, "数据来源", m["source"])
    row(
        6,
        "原生检查",
        f"原理图记录　{m['scount']}　　 PCB 明细　{m['pcount']}　　 飞线　{m['rat']}　　各项单独核查。",
        warn if any(m[x] for x in ["scount", "pcount", "rat"]) else value,
    )
    row(
        7,
        "确认步骤",
        "先确认版本与实装，再查主控电源、选配和接口，最后复核摆位、走线、原生检查及样机。淡黄色栏留给评审人填写。",
    )
    row(
        8,
        "复用注意",
        m["summary"].get("action")
        or "新工程的静态解析只供初筛。原生记录未取得时，请在对应版本重新核对。",
    )
    home.set_row(8, 10)
    home.set_row(9, 25)
    home.write("A10", "点击进入", hdr)
    home.write("B10", "记录数", hdr)
    home.merge_range("C10:H10", "如何使用这张表", hdr)
    for i, (name, detail, heads, widths, rows, edit, freeze) in enumerate(tabs, 10):
        home.set_row(i, max(34, 16 * lineheight(detail, 96) + 8))
        home.write_url(i, 0, "internal:'" + name + "'!A1", link, name)
        home.write(i, 1, len(rows), title)
        home.merge_range(i, 2, i, 7, detail, value)
        ws = book.add_worksheet(name)
        setup(ws)
        end = len(heads) - 1
        ws.freeze_panes(4, freeze)
        ws.repeat_rows(0, 3)
        ws.repeat_columns(0, freeze - 1)
        ws.set_row(0, 34)
        ws.set_row(1, 37)
        ws.set_row(2, 24)
        ws.set_row(3, 34)
        ws.write_url(0, 0, "internal:'评审首页'!A1", back, "返回首页")
        stop = 1
        size = widths[1]
        while size < 103 and stop < end:
            stop += 1
            size += widths[stop]
        ws.merge_range(0, 1, 0, stop, name + "　/　" + clip(m["code"], 45), big)
        ws.merge_range(1, 0, 1, stop, detail, small)
        ws.merge_range(
            2,
            0,
            2,
            stop,
            "淡黄色可填　 ·　空白或未匹配须回原图查证　 ·　共 " + str(len(rows)) + " 条",
            small,
        )
        for j, (h, w) in enumerate(zip(heads, widths)):
            ws.set_column(j, j, w)
            ws.write(3, j, h, hdr)
            if j in edit and h in ("状态", "实际装配") and rows:
                opts = (
                    ["待确认", "装", "不装"]
                    if h == "实际装配"
                    else ["待确认", "需修改", "复验中", "已关闭", "不适用"]
                )
                ws.data_validation(
                    4,
                    j,
                    3 + len(rows),
                    j,
                    {
                        "validate": "list",
                        "source": opts,
                        "error_title": "从状态列表选择",
                        "error_message": "请按统一选项填报。",
                    },
                )
        if not rows:
            ws.merge_range(4, 0, 4, stop, "当前板卡未取得此类记录。请按实际适用范围核实。", muted)
            ws.set_row(4, 38)
        else:
            ws.autofilter(3, 0, 3 + len(rows), end)
        for ri, rowv in enumerate(rows, 4):
            ht = 1
            for j, v in enumerate(rowv):
                ft = cells[1 if j in edit else 2 if j == 0 else 0, ri % 2]
                if v is None or v == "":
                    ws.write_blank(ri, j, None, ft)
                    continue
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    ws.write_number(ri, j, v, ft)
                    continue
                z = asstr(v)
                if (
                    heads[j] == "原厂原文"
                    and z.startswith("https://")
                    and urllib.parse.urlsplit(z).hostname
                    in ("downloads.sifli.com", "wiki.sifli.com", "www.sifli.com")
                ):
                    ws.write_url(ri, j, z, link, "查看原文")
                    continue
                z = clip(z, 900)
                ws.write_string(ri, j, z, ft)
                ht = max(ht, lineheight(z, widths[j]))
            ws.set_row(ri, min(385, max(26, ht * 16 + 8)))
    book.close()
    buffer.seek(0)
    with zipfile.ZipFile(buffer) as z:
        if z.testzip() is not None:
            raise RuntimeError("生成结果未通过文件校验。")
    with output.open("xb") as target:
        target.write(buffer.getvalue())
    return {
        "文件": str(output),
        "板卡": m["code"],
        "来源": m["source"],
        "页签数": len(tabs) + 1,
        "各表记录数": m["n"],
        "使用方式": "在评审首页按主题进入，淡黄色列填写实装、测量、复核状态和责任人。工程原文件未改动。",
    }
