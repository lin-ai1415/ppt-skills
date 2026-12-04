"""Regression tests for the installed PowerPoint verification tools."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "ppt-workbench" / "scripts"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
OFFICE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PML = "http://schemas.openxmlformats.org/presentationml/2006/main"
DRAW = "http://schemas.openxmlformats.org/drawingml/2006/main"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
PREFIX = f'<p:sld xmlns:p="{PML}" xmlns:a="{DRAW}" xmlns:r="{OFFICE}"'


def rels(*entries):
    links = "".join(f'<Relationship Id="{rid}" Type="{OFFICE}/{kind}" Target="{target}" {mode}/>'
                    for rid, kind, target, mode in entries)
    return f'<Relationships xmlns="{REL}">{links}</Relationships>'


ROOT_RELS = rels(("doc", "officeDocument", "/deck/main.xml", ""))
MAIN_RELS = rels(("second", "slide", "./s2.xml", ""), ("first", "slide", "s%201.xml", ""))
CONTENT = (f'<Types xmlns="{CT}"><Default Extension="xml" ContentType="application/xml"/>'
           '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
           '</Types>')
MAIN = (f'<p:presentation xmlns:p="{PML}" xmlns:r="{OFFICE}">'
        '<p:sldIdLst><p:sldId id="257" r:id="second"/><p:sldId id="256" r:id="first"/></p:sldIdLst>'
        '<p:sldSz cx="12192000" cy="6858000"/></p:presentation>')
TEXT_SLIDE = (PREFIX + '><p:cSld><p:spTree><p:sp><a:t>原始标题</a:t>'
              '</p:sp></p:spTree></p:cSld></p:sld>')
NOTES = (f'<p:notes xmlns:p="{PML}" xmlns:a="{DRAW}"><p:cSld><p:spTree>'
         '<p:sp><p:nvSpPr><p:nvPr><p:ph type="body"/></p:nvPr></p:nvSpPr>'
         '<a:t>讲稿</a:t></p:sp></p:spTree></p:cSld></p:notes>')
SECOND = PREFIX + ' show="0"><p:pic r:link="web"/></p:sld>'
PARTS = {
    "[Content_Types].xml": CONTENT,
    "_rels/.rels": ROOT_RELS,
    "deck/main.xml": MAIN,
    "deck/_rels/main.xml.rels": MAIN_RELS,
    "deck/s2.xml": SECOND,
    "deck/_rels/s2.xml.rels": rels(("web", "image", "https://example.com/never-fetch", 'TargetMode="External"')),
    "deck/s 1.xml": TEXT_SLIDE,
    "deck/_rels/s 1.xml.rels": rels(("n", "notesSlide", "../notes/n1.xml", "")),
    "notes/n1.xml": NOTES,
}


class WorkbenchTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def command(self, script, *arguments, success=True):
        run = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, arguments)],
                             capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(run.returncode, int(not success), (run.stdout, run.stderr))
        return json.loads(run.stdout)

    def deck(self, filename="deck.pptx", overrides=None):
        target = self.folder / filename
        with ZipFile(target, "w") as package:
            for name, content in (PARTS | (overrides or {})).items():
                if content is not None:
                    package.writestr(name, content)
        return target

    def check(self, deck, *args, success=True):
        return self.command("check_pptx.py", deck, "--json", *args, success=success)

    def test_inventory_reads_presentation_order_and_hidden_slides(self):
        report = self.check(self.deck(), "--expect-slides", 2)
        second, first = report["slides"]
        self.assertEqual([slide["part"] for slide in report["slides"]], ["deck/s2.xml", "deck/s 1.xml"])
        self.assertTrue(second["hidden"])
        self.assertEqual(second["external_relationships"], 1)
        self.assertTrue(first["speaker_notes"])
        self.assertEqual(first["text_shapes"], 1)

    def test_expected_count_includes_hidden_slides(self):
        report = self.check(self.deck(), "--expect-slides", 1, success=False)
        self.assertIn("Expected 1 slides, found 2", report["errors"])

    def test_existing_part_with_wrong_slide_relationship_type_fails(self):
        bad_rels = MAIN_RELS.replace(OFFICE + '/slide" Target="s%201.xml"', OFFICE + '/notesSlide" Target="s%201.xml"')
        report = self.check(self.deck(overrides={"deck/_rels/main.xml.rels": bad_rels}), success=False)
        self.assertTrue(any("does not reference an internal slide" in msg for msg in report["errors"]))

    def test_duplicate_slide_occurrence_fails(self):
        bad_main = MAIN.replace('r:id="first"', 'r:id="second"')
        report = self.check(self.deck(overrides={"deck/main.xml": bad_main}), success=False)
        self.assertTrue(any("listed more than once" in msg for msg in report["errors"]))

    def test_unregistered_xml_relationship_fails(self):
        bad = SECOND.replace('r:link="web"', 'r:link="wrong"')
        report = self.check(self.deck(overrides={"deck/s2.xml": bad}), success=False)
        self.assertTrue(any("undeclared relationship ID 'wrong'" in msg for msg in report["errors"]))

    def test_missing_content_type_and_part_fail(self):
        report = self.check(self.deck(overrides={"deck/s 1.xml": None, "asset.zzz": "asset"}), success=False)
        self.assertIn("Missing content type: asset.zzz", report["errors"])
        self.assertTrue(any("resolves to missing part 'deck/s 1.xml'" in msg for msg in report["errors"]))

    def test_malformed_xml_and_duplicate_relationship_are_reported(self):
        duplicate = rels(("second", "slide", "s2.xml", ""), ("second", "slide", "s2.xml", ""))
        result = self.check(self.deck(overrides={"deck/_rels/main.xml.rels": duplicate, "bad.xml": "<bad"}),
                            success=False)
        self.assertTrue(any(msg.startswith("bad.xml:") for msg in result["errors"]))
        self.assertTrue(any("duplicate ID" in msg for msg in result["errors"]))

    def test_protected_parts_report_scope(self):
        before = self.deck("before.pptx")
        revised = self.deck("after.pptx", {"deck/s 1.xml": TEXT_SLIDE.replace("原始标题", "新标题")})
        report = self.check(revised, "--against", before, "--protect", "notes/*")
        self.assertEqual(report["changes"]["modified"], ["deck/s 1.xml"])
        report = self.check(revised, "--against", before, "--protect", "deck/s*", success=False)
        self.assertEqual(report["errors"], ["Protected part changed: deck/s 1.xml"])
        report = self.check(revised, "--against", before, "--protect", "wrong/*", success=False)
        self.assertEqual(report["errors"], ["Protected pattern matched no parts: wrong/*"])

    def test_invalid_zip_returns_json_error(self):
        bad = self.folder / "bad.pptx"
        bad.write_bytes(b"not a zip")
        report = self.check(bad, success=False)
        self.assertTrue(report["errors"])

    def pdf(self, name, second="second page", count=2, width=280):
        import pymupdf
        target = self.folder / name
        with pymupdf.open() as pdf:
            for text in ["first page", second][:count]:
                page = pdf.new_page(width=width, height=150)
                page.insert_text((26, 42), text)
            pdf.save(target)
        return target

    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "PyMuPDF unavailable")
    def test_visual_diff_and_targeted_page_exception(self):
        first, second = self.pdf("before.pdf"), self.pdf("after.pdf", "changed")
        report = self.command("compare_pdfs.py", first, second, success=False)
        self.assertTrue(report["pages"][0]["identical"])
        self.assertGreater(report["pages"][1]["different_ratio"], 0)
        self.command("compare_pdfs.py", first, second, "--ignore-page", 2)
        self.command("compare_pdfs.py", first, second, "--ignore-page", 3, success=False)
        self.command("compare_pdfs.py", first, second, "--ignore-page", 1, "--ignore-page", 2, success=False)

    @unittest.skipUnless(importlib.util.find_spec("pymupdf"), "PyMuPDF unavailable")
    def test_visual_geometry_and_count_are_independent_of_threshold(self):
        base = self.pdf("base.pdf")
        smaller = self.pdf("smaller.pdf", width=200)
        short = self.pdf("short.pdf", count=1)
        report = self.command("compare_pdfs.py", base, smaller, "--max-ratio", 1, success=False)
        self.assertEqual(report["pages"][0]["reason"], "page geometry")
        report = self.command("compare_pdfs.py", base, short, "--max-ratio", 1, success=False)
        self.assertIn("Page count changed", report["errors"][0])


if __name__ == "__main__":
    unittest.main()
