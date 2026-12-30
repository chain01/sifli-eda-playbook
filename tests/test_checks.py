"""使用虚构的两位号工程，不依赖任何团队数据。"""

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "sifli-eda-playbook"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import check
import eda
import render_rules


def gerber(*commands):
    return (
        "\n".join(["%FSLAX45Y45*%", "%MOMM*%", "%ADD10C,0.2*%", "G75*", "G54D10*", *commands, "M02*"])
        + "\n"
    ).encode()


GKO = gerber(
    "G01X0Y0D02*", "G01X254000Y0D01*", "G01X254000Y254000D01*", "G01X0Y254000D01*", "G01X0Y0D01*"
)
FLASH = gerber("G01X10000Y30000D03*")
PNP = "Designator\tLayer\tSMD\tMid X\tMid Y\tRotation\r\nR1\tT\tYes\t1.27mm\t1.27mm\t90\r\nTP1\tB\tNo\t0.508mm\t0.508mm\t0\r\n"
PLAN = "位号,贴装\nR1,装\nTP1,裸焊盘\n"


class Assembly(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        d = Path(td.name)
        self.path = d / "sample.epro2"
        self.fab = d / "gerber.zip"
        self.pnp = d / "raw.csv"
        self.plan = d / "plan.csv"
        self.pnp.write_bytes(PNP.encode("utf-16"))
        self.plan.write_text(PLAN, encoding="utf-8-sig")
        self.export()
        self.pack()

    def export(self, typ="POLY", poly_type="BOARD_OUTLINE"):
        records = [
            ("DOCHEAD", "pcb", dict(uuid="pcb", docType="PCB")),
            (
                typ,
                "edge",
                dict(layerId=11, polyType=poly_type, path=[0, 0, "L", 100, 0, 100, 100, 0, 100, 0, 0]),
            ),
            ("COMPONENT", "a", dict(layerId=1, x=50, y=50, angle=90)),
            ("COMPONENT", "b", dict(layerId=2, x=20, y=20, angle=0)),
            ("ATTR", "c", dict(parentId="a", key="Designator", value="R1")),
            ("ATTR", "d", dict(parentId="b", key="Designator", value="TP1")),
        ]
        text = "".join(
            json.dumps(dict(type=t, id=i), separators=(",", ":")) + "||" + json.dumps(v) + "|\n"
            for t, i, v in records
        )
        with zipfile.ZipFile(self.path, "w") as z:
            z.writestr("project2.json", "{}")
            z.writestr("board.epru", text)

    def pack(self, gko=GKO, top=FLASH, bottom=gerber()):
        with zipfile.ZipFile(self.fab, "w") as z:
            for ext, data in [("GKO", gko), ("GTP", top), ("GBP", bottom)]:
                if data is not None:
                    z.writestr("sample." + ext, data)

    def run_check(self):
        native, parts = check.project(self.path)
        return check.fabrication(self.fab, native), check.assembly(parts, self.pnp, self.plan)

    def test_top_only_with_back_contacts(self):
        outline, counts = self.run_check()
        self.assertAlmostEqual(outline["面积mm²"], 2.54**2)
        self.assertEqual((counts["T装"], counts["B装"], counts["B裸焊盘"]), (1, 0, 1))

    def test_dnp_two_paste_centers(self):
        self.plan.write_text("位号,贴装\nR2,不装\n", encoding="utf8")
        self.pnp.write_text(
            "Designator,Layer,Pins,Mid X,Mid Y,Pad X,Pad Y\nR2,T,2,1mm,0mm,0.5mm,0mm\n", encoding="utf8"
        )
        top = gerber(
            "G01X50000Y0D03*",
            "G36*",
            "G01X140000Y-1000D02*",
            "G01X160000Y-1000D01*",
            "G01X160000Y1000D01*",
            "G01X140000Y1000D01*",
            "G01X140000Y-1000D01*",
            "G37*",
        )
        self.pack(top=top)
        centers = []
        check.fabrication(self.fab, check.project(self.path)[0], centers)
        self.assertEqual(check.dnp_review(self.pnp, self.plan, centers)["疑似开窗数"], 2)

    def test_fake_outline(self):
        self.export("LINE")
        with self.assertRaisesRegex(ValueError, "BOARD_OUTLINE"):
            self.run_check()
        self.export("POLY", "GRAPHIC")
        with self.assertRaisesRegex(ValueError, "BOARD_OUTLINE"):
            self.run_check()

    def test_outline_errors(self):
        for points in [
            [(0, 0), (5, 0), (0, 5), (1, 0)],
            [(0, 0), (6, 6), (0, 5), (4, 0), (0, 0)],
            [(0, 0), (5, 0), (1, 0), (0, 4), (0, 0)],
        ]:
            with self.subTest(points=points), self.assertRaises(ValueError):
                check.outline(points)

    def test_wrong_outline_export(self):
        for bad in [
            GKO.replace(b"254000", b"258000"),
            GKO.replace(b"D01", b"D02", 1),
            GKO.replace(b"G01", b"G02", 1),
            GKO.replace(b"MOMM", b"MOIN"),
            GKO[:-5],
        ]:
            self.pack(gko=bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.run_check()

    def test_bottom_paste_or_missing_file(self):
        for bad in [FLASH, gerber("G36*", "G37*"), gerber("X1Y1D01*"), gerber("X1Y1*"), None]:
            self.pack(bottom=bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.run_check()

    def test_missing_top_paste(self):
        self.pack(top=gerber())
        with self.assertRaisesRegex(ValueError, "顶面"):
            self.run_check()

    def test_plan_errors(self):
        for bad in [
            PLAN + "R1,装\n",
            PLAN.replace("裸焊盘", "装"),
            PLAN.replace("TP1", "TP2"),
            PLAN.replace("裸焊盘", "未知"),
            PLAN.replace("R1,装", "R1,不装"),
        ]:
            self.plan.write_text(bad, encoding="utf8")
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.run_check()

    def test_coordinate_errors(self):
        for a, b in [("90", "0"), ("1.27mm", "2.27mm"), ("TP1\tB", "TP1\tT"), ("Yes", "No")]:
            self.pnp.write_bytes(PNP.replace(a, b).encode("utf-16"))
            with self.subTest(change=b), self.assertRaises(ValueError):
                self.run_check()


class Nets(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.sch = Path(td.name) / "s.json"
        self.pcb = Path(td.name) / "b.json"
        self.part = {
            "props": {"Designator": "J1", "Device": "connector", "Footprint": "F", "Unique ID": "A"},
            "pinInfoMap": {"1": {"net": "GND"}, "2": {"net": "VIN"}, "3": {"net": ""}},
        }
        self.sch.write_text(self.data(), encoding="utf8")

    def data(self):
        return json.dumps({"components": {"a": self.part}})

    def test_match(self):
        self.pcb.write_text(self.data(), encoding="utf8")
        self.assertEqual(check.compare(self.sch, self.pcb)["空网待核NC"], 1)

    def test_swap_with_same_net_count(self):
        pins = self.part["pinInfoMap"]
        pins["1"], pins["2"] = pins["2"], pins["1"]
        self.pcb.write_text(self.data(), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "J1.1"):
            check.compare(self.sch, self.pcb)

    def test_footprint_change(self):
        self.part["props"]["Footprint"] = "other"
        self.pcb.write_text(self.data(), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "Footprint"):
            check.compare(self.sch, self.pcb)

    def test_equal_counts_but_swapped_population(self):
        plan = self.sch.with_name("plan.csv")
        a = json.loads(self.data())["components"]["a"]
        b = json.loads(self.data())["components"]["a"]
        a["props"].update({"Assembly": "装", "Add into BOM": "yes"})
        b["props"].update(
            {"Designator": "J2", "Unique ID": "B", "Assembly": "不装", "Add into BOM": "no"}
        )
        data = json.dumps({"components": {"a": a, "b": b}})
        for path in (self.sch, self.pcb):
            path.write_text(data, encoding="utf8")
        plan.write_text("位号,贴装\nJ1,装\nJ2,不装\n", encoding="utf8")
        self.assertTrue(check.compare(self.sch, self.pcb, plan)["逐位号核装配计划"])
        plan.write_text("位号,贴装\nJ1,不装\nJ2,装\n", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "J1"):
            check.compare(self.sch, self.pcb, plan)

    def test_duplicate_key(self):
        self.pcb.write_text('{"components":{},"components":{}}', encoding="utf8")
        with self.assertRaisesRegex(ValueError, "重复"):
            check.compare(self.sch, self.pcb)


class Rules(unittest.TestCase):
    def test_unsupported_model(self):
        result = eda.official("SF32LB527UD6-UNKNOWN", limit=0)
        self.assertIsNone(result["订购表"])
        self.assertTrue(all("UNLISTED" in r["scope"] for r in result["规则"]))

    def test_model_specific_scope(self):
        result = eda.official(" sf32lb527ud6 ", limit=0)
        self.assertEqual(result["适用范围"], "52-BAT")
        self.assertIn("RF-01", [r["id"] for r in result["规则"]])
        self.assertTrue(all("52-BAT" in r["scope"] for r in result["规则"]))

    def test_reference_integrity(self):
        data = json.loads((SKILL / "references/rules.json").read_text("utf8"))
        ids = {r["id"] for r in data["rules"]}
        self.assertEqual(len(ids), len(data["rules"]))
        self.assertTrue(
            all(
                r["source_url"].startswith("https://") and r["evidence_required"] for r in data["rules"]
            )
        )
        self.assertEqual(render_rules.render(data), (SKILL / "references/rules.md").read_text("utf8"))


if __name__ == "__main__":
    unittest.main()
