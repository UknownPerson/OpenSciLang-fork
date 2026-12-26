"""Community pages and home links rendered from in-memory records."""
from pathlib import Path
import sys
import unittest


def setUpModule():
    # Let test_flow load lib from its temporary repository during discovery.
    global lib, Catalog, highlights, pages
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import lib
        from discovery.catalog import Catalog
        from discovery.pages import highlights, pages
    finally:
        sys.path.pop(0)


BASE = "community/pages/"
ENTRIES = "problems/optics/entries/"


class DiscoveryPages(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        lib.use("en")
        self.files = {ENTRIES + "optics.md": "---\nby: ann\ntitle_zh: 光学\n---\n# Optics"}

    def add(self, xid, title, fields="", body="## Evidence\nSample", by="ann"):
        self.files[ENTRIES + xid + ".md"] = (
            f"---\nby: {by}\nat: 20260101-000000\nfrom: optics\n{fields}\n---\n# {title}\n{body}")

    def catalog(self, today="2026-01-02", notes=None):
        return Catalog(lib.World(self.files), notes=notes or {}, today=today)

    def test_bilingual_navigation_and_record_links(self):
        self.add("lines", "Faint lines", "call: yes\ntitle_zh: 暗线", "## Open problems\nWhy?")
        self.add("prism", "Prism test", "kind: 未得到结论")
        note = {"finding": ["测得光谱", "Measured a spectrum"], "limit": ["样本不足", "Too few samples"],
                "next": ["重复实验", "Repeat the test"]}
        c = self.catalog(notes={"prism": note})
        for lang, suffix, other, prefix in (("en", ".md", ".zh.md", ""), ("zh", ".zh.md", ".md", "../")):
            with self.subTest(lang=lang):
                lib.use(lang)
                docs = pages(c)
                here = lib.tr("zh/README.md", "README.md")
                home = highlights(c, here)
                self.assertIn(f"]({prefix}{BASE}index{suffix})", home)
                self.assertIn(f"]({prefix}problems/optics/pages/lines{suffix})", home)
                index = docs[BASE + "index" + suffix]
                self.assertIn(f"](../../{here})", index)
                self.assertIn("/issues/new?template=" + lib.tr("zh-help.yml", "help.yml"), index)
                self.assertIn(lib.tr(*note["finding"]), index)
                sections = ("cases", "attempts", "topics/optics")
                for name in sections:
                    self.assertIn(f"]({name}{suffix})", index)
                for name in ("index", *sections):
                    text = docs[BASE + name + suffix]
                    self.assertIn(f"]({Path(name).name}{other})", text)
                cases = docs[BASE + "cases" + suffix]
                attempts = docs[BASE + "attempts" + suffix]
                guide = docs[BASE + "topics/optics" + suffix]
                self.assertIn(lib.tr("暗线", "Faint lines"), cases)
                self.assertIn(lib.tr(*note["limit"]), attempts)
                self.assertIn(lib.tr(*note["next"]), guide)
                self.assertIn(f"](../../problems/optics/pages/lines{suffix})", cases)
                self.assertIn(f"](../../problems/optics/pages/prism{suffix})", attempts)
                self.assertIn(f"](../../../problems/optics/pages/prism{suffix})", guide)

    def test_empty_world(self):
        self.files.clear()
        c = self.catalog()
        docs = pages(c)
        self.assertEqual(set(docs), {BASE + name + ".md" for name in ("index", "cases", "attempts")})
        self.assertNotIn("](problems/", highlights(c, "README.md"))
        self.assertNotIn("](topics/", docs[BASE + "index.md"])
        for name in ("cases", "attempts"):
            self.assertIn("No matching", docs[BASE + name + ".md"])

    def test_hidden_records_and_untrusted_titles(self):
        self.add("removed", "Withdrawn sample", "hidden: 隐私\nkind: 未得到结论")
        self.add("lens", "Lens <b> @reader A|B [click](https://example.org)", "call: yes", "## Open problems\nWhy?")
        c = self.catalog()
        docs = pages(c)
        self.assertIn("Lens", docs[BASE + "cases.md"])
        text = "\n".join([*docs.values(), highlights(c, "README.md")])
        for unsafe in ("removed.md", "Withdrawn sample", "<b>", "@reader", "A|B", "[click](", "https://example.org"):
            self.assertNotIn(unsafe, text)

    def test_deadline_removes_call_from_cases(self):
        self.add("lines", "Faint lines", "call: yes\nuntil: 2026-01-02", "## Open problems\nWhy?")
        before = pages(self.catalog())
        after = pages(self.catalog(today="2026-01-03"))
        self.assertIn("/pages/lines.md", before[BASE + "cases.md"])
        self.assertNotIn("/pages/lines.md", after[BASE + "cases.md"])
        self.assertIn("/pages/lines.md", after[BASE + "topics/optics.md"])

    def test_disagreement_updates_guide_and_cases(self):
        self.add("study", "Diffraction")
        before = pages(self.catalog())
        self.add("review", "Repeat measurement", "about: study\nresult: fails", by="bob")
        after = pages(self.catalog())
        guide = BASE + "topics/optics.md"
        self.assertIn(lib.word(lib.UNVERIFIED), before[guide])
        self.assertIn(lib.word("已验证，结果不一致"), after[guide])
        self.assertNotIn("/pages/study.md", before[BASE + "cases.md"])
        self.assertIn("/pages/study.md", after[BASE + "cases.md"])
        self.assertNotIn("/pages/study.md", after[BASE + "attempts.md"])
