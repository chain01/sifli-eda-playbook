"""从产品的功能需求定位同一个板卡上的原生网表连接。"""

from __future__ import annotations

import json
import re


def search(e, a):
    s = (e.ROOT / "数据" / "功能索引.js").read_text("utf-8-sig").strip()
    if not s.startswith("window.sifliFeatures=") or not s.endswith(";"):
        raise ValueError("未识别本机功能索引。")
    f = json.loads(s.split("=", 1)[1][:-1])
    cs = {o["id"]: o for o in f["categories"]}
    boards = f["boards"]
    aliases = {
        "屏幕": "lcd",
        "液晶屏": "lcd",
        "显示": "lcd",
        "触摸": "touch",
        "麦克风": "mic",
        "音频输入": "mic",
        "扬声器": "spk",
        "喇叭": "spk",
        "电池": "battery",
        "充电": "charge",
        "sdio": "sd",
        "usb数据": "usb",
        "调试": "uart",
        "串口": "uart",
        "swd": "uart",
        "射频": "rf",
        "天线": "rf",
        "晶体": "crystal",
        "晶振": "crystal",
        "降压": "buck",
        "开关电源": "buck",
        "摄像头": "cam",
        "wi-fi": "wifi",
        "电子墨水屏": "epd",
    }
    aliases.update({v["title"].lower().replace(" ", ""): k for k, v in cs.items()})
    if not a.words:
        return {
            "线索类别": [
                {**v, "有线索的板卡数": sum(k in g for g in boards.values())} for k, v in cs.items()
            ],
            "说明": "查同一板上的连接。多条件用空格分开。如 match lcd touch usb。默认仅有走线的板。",
        }
    req = []
    for word in a.words:
        for raw in re.split("[,，、]+", word):
            k = raw.replace(" ", "").lower().strip()
            if not k:
                continue
            k = aliases.get(k, k)
            if k not in cs:
                raise ValueError("未收录的线索 " + raw + "。可用 match 不带参数列出全部类别。")
            if k not in req:
                req.append(k)
    if not req:
        raise ValueError("需要至少一个有效功能。")

    def endpoint(v):
        return dict(zip(["图页", "位号", "脚", "脚名", "图上料号", "图纸BOM", "原生PCB网"], v))

    picks = []
    for p in e.INDEX["items"]:
        for g in p["groups"]:
            if (
                (a.layers and g["layer"] != a.layers)
                or (not a.all_boards and not g["tracks"])
                or (a.no_rats and (g["rat"] != 0 or not g["tracks"]))
            ):
                continue
            if a.model and a.model.lower() not in [z.lower() for z in g["chips"]]:
                continue
            ng = boards.get(g["key"], {})
            matches = [k for k in req if k in ng]
            if not matches or (not a.partial and len(matches) != len(req)):
                continue
            results = []
            for k in matches:
                n, u, v, count = ng[k][0]
                results.append(
                    {
                        "功能": cs[k]["title"],
                        "相关网络": [r[0] for r in ng[k]],
                        "原理图示例网": n,
                        "示例网络符号脚数": count,
                        "端点一": endpoint(u),
                        "端点二": endpoint(v),
                        "复核": cs[k]["check"],
                    }
                )
            order = (
                -len(matches),
                -int(bool(g["tracks"])),
                -int(g["rat"] == 0),
                int(bool(g["diffs"])),
                e.nat(g["key"]),
            )
            rec = {
                "工程": p["title"],
                "板卡号": g["key"],
                "板卡名": g["title"],
                "候选料号": g["chips"],
                "铜层": g["layer"],
                "线段": g["tracks"],
                "原生飞线": g["rat"],
                "PCB检查": g["drc"],
                "原理图检查": g["schdrc"],
                "料号差异": g["diffs"],
                "历史提示": e.history_note(p),
                "线索": results,
                "缺少证据": [cs[k]["title"] for k in req if k not in matches],
            }
            picks.append((order, rec))
    picks.sort(key=lambda z: z[0])
    return {
        "查询": [cs[k]["title"] for k in req],
        "来源": e.INDEX["asof"] + " 的本机快照，按板卡核对原生网表。",
        "板卡数": len(picks),
        "工程数": len({x[1]["板卡号"].split(".")[0] for x in picks}),
        "候选板卡": e.trim([b for _, b in picks], a.limit),
        "说明": "按命中数、是否有走线、是否零飞线、图板料号差异及编号排序。全网只列两个端点。连接器引出和网名只能提供线索。请用 block、pins、review 核实选配和风险，另查实际物料、当前版次与功能实测。无命中时可用 --partial。",
    }
