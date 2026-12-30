"""把离线规则表渲染为 GitHub 可读手册。"""

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "skills" / "sifli-eda-playbook" / "references"


def render(data):
    phases = ["选型", "原理图", "布局", "布线", "生产", "样机"]
    lines = [
        "# 思澈硬件检查规则",
        "",
        f"资料快照 {data['as_of']} · {len(data['rules'])} 条检查规则 · {len(data['catalog'])} 个完整料号 · {len(data['sources'])} 项资料",
        "",
        "本页由 [rules.json](rules.json) 生成。更新数据后从仓库根目录运行 `python tools/render_rules.py`。",
        "",
        " · ".join(f"[{p}](#{p})" for p in phases) + " · [订购料号](#订购料号)",
        "",
    ]
    lines.extend("- " + p for p in data["matching_policy"])
    lines += ["", "## 订购料号", "", "|完整型号|检查范围|封装|出处|", "|---|---|---|---|"]

    def link(r):
        return f"[{r['doc']} · {r['source_version']} · {r['section']}]({r['source_url']})"

    for model, p in sorted(data["catalog"].items()):
        lines.append(f"|{model}|{p['scope']}|{p.get('package', '待核')}|{link(p)}|")
    lines += ["", "## 范围代号", ""]
    lines.extend(f"- `{k}` {v}" for k, v in data["scopes"].items())
    for phase in phases:
        lines += ["", f"## {phase}", ""]
        for r in data["rules"]:
            if r["phase"] != phase:
                continue
            p = r.get("parameters") or {}
            lines += [
                f"### {r['id']} {r['title']}",
                "",
                f"**{r['mode']}** · " + " / ".join(r["scope"]),
                "",
                r["applies"],
                "",
            ]
            for key, label in [("only_models", "仅限型号"), ("only_packages", "仅限封装")]:
                if p.get(key):
                    lines += [f"{label} " + "、".join(p[key]), ""]
            lines += [
                r["check"],
                "",
                f"> **例外与边界**　{r['exception']}",
                "",
                "**应留证据**　" + "、".join(r["evidence_required"]),
                "",
                "**资料**　" + " · ".join(link(i) for i in [r, *r.get("also", [])]),
                "",
            ]
    return "\n".join(lines).rstrip() + "\n"


if __name__ == "__main__":
    data = json.loads((BASE / "rules.json").read_text("utf8"))
    (BASE / "rules.md").write_text(render(data), encoding="utf8", newline="\n")
