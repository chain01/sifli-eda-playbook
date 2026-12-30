"""Offline reader for read-only EDA study snapshots."""

import collections
import json
import re
import zipfile
from pathlib import Path

loads = json.loads


def key(j):
    return tuple(int(i) if i.isdigit() else i.lower() for i in re.split(r"(\d+)", str(j)))


def active(d):
    return not d.get("deleted")


def extract(file, types=None):
    docs = {}
    stat = collections.Counter()
    with zipfile.ZipFile(file) as z:
        if sum(f.file_size for f in z.infolist()) > 1_500_000_000:
            raise ValueError("解包总量超过 1.5 GB，请按板拆分只读副本。")
        metadata = loads(z.read("project2.json"))
        entries = [f for f in z.namelist() if f.endswith(".epru")]
        if len(entries) != 1:
            raise ValueError(f"{entries=}")
        cur = None
        needed = False
        typ = "unknown"
        with z.open(entries[0]) as src:
            for num, line in enumerate(src, 1):
                if not line.strip():
                    continue
                try:
                    if line.startswith(b'{"type":"DOCHEAD"'):
                        pass
                    elif cur is not None and not needed:
                        continue
                    s = line.rstrip(b"\r\n").removesuffix(b"|")
                    head, sep, body = s.partition(b"||")
                    h = loads(head)
                    typ = h["type"]
                    if typ == "DOCHEAD":
                        hd = loads(body)
                        uid = hd["uuid"]
                        docType = hd["docType"]
                        k = (docType, uid)
                        needed = (types is None or docType in types) and docType not in (
                            "BLOB",
                            "FONT",
                            "CONFIG",
                            "PICTURE",
                        )
                        cur = docs.setdefault(
                            k,
                            {
                                "type": docType,
                                "id": uid,
                                "segments": 0,
                                "rec": {},
                                "head": {},
                                "deleted": False,
                                "meta": {},
                                "rows": collections.defaultdict(dict),
                            },
                        )
                        cur["segments"] += 1
                        cur["head"] = hd
                        continue
                    if not needed:
                        continue
                    if not sep:
                        raise ValueError("no separator")
                    t = h.get("ticket", 0)
                    rid = str(h.get("id", ""))
                    if typ == "ELE_PLACEHOLDER":
                        continue
                    q = (typ, rid)
                    if q in cur["rec"]:
                        stat["duplicates"] += 1
                        if cur["rec"][q] > t:
                            continue
                    cur["rec"][q] = t
                    if not body or body in (b"null", b"{}"):
                        stat["tombstones"] += 1
                        cur["rows"][typ].pop(rid, None)
                        continue
                    v = loads(body)
                    if isinstance(v, dict) and v:
                        cur["rows"][typ][rid] = v
                    elif not v:
                        cur["rows"][typ].pop(rid, None)
                except Exception as e:
                    raise ValueError(f"{Path(file).stem} row {num} {typ}: {e}") from e
    for d in docs.values():
        row = d["rows"]
        deleted = list(row["DELETE_DOC"].values())
        if deleted:
            d["deleted"] = bool(deleted[-1].get("isDelete"))
        d["meta"] = row.get("META", {}).get("META", next(iter(row["META"].values()), {}))
        d["title"] = d["meta"].get("title", "")
        del d["rec"]
    for d in docs.values():
        meta = d["meta"]
        if d["type"] in ("PCB", "SCH", "SCH_PAGE"):
            parent = (
                docs.get(("BOARD", meta.get("board")))
                if d["type"] != "SCH_PAGE"
                else docs.get(("SCH", meta.get("schematic")))
            )
            if parent and parent.get("deleted"):
                d["deleted"] = True
    return metadata, docs, stat


def bytype(docs, typ):
    return {uid: d for (t, uid), d in docs.items() if typ == t and active(d)}


def attrs(d):
    a = collections.defaultdict(dict)
    for v in d["rows"]["ATTR"].values():
        if v.get("key") is not None:
            a[v.get("parentId", "")][v["key"]] = v.get("value")
    return a
