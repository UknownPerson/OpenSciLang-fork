"""Synthetic snapshots exercise updates without touching the research archive."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from trusted import trust_everyone


def setUpModule():
    global lib, Catalog, crystals, cli, pages
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import lib
        from discovery.catalog import Catalog
        from discovery import crystals, cli, pages
    finally:
        sys.path.pop(0)


class CrystalReview(unittest.TestCase):
    def setUp(self):
        trust_everyone(self, lib)
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        lib.use("en")
        self.files = {"problems/crystals/entries/crystals.md": "---\nby: ann\n---\n# Crystals"}

    def add(self, xid, fields="", evidence="data", author="ann", title="Study"):
        stamp = f"20270101-0000{len(self.files):02}"
        self.files[f"problems/crystals/entries/{xid}.md"] = (
            f"---\nby: {author}\nat: {stamp}\nfrom: crystals\n{fields}\n---\n# {title}\n## Evidence\n{evidence}")

    def check(self, target, coverage="full", result="holds", author="bea"):
        self.add("reply-" + str(len(self.files)),
                 f"about: {target}\nresult: {result}\ncoverage: {coverage}", author=author)

    def catalog(self):
        w = lib.World(self.files)
        self.assertFalse(w.bad)
        return Catalog(w, notes={})

    def snapshot(self):
        return crystals.review(self.catalog())

    def test_separate_claims_and_scope_do_not_count_a_repeat_as_an_advance(self):
        self.add("lj-neighbor-shell")
        self.check("lj-neighbor-shell")
        self.add("lj-weighted-centres")
        self.check("lj-weighted-centres", "partial")
        self.add("lj-lean-weighted")
        self.add("lj-four")
        self.add("lj-hcp-waves")
        self.add("lj-three-harmonic")
        data = self.snapshot()
        self.assertEqual(data["best"], "-9.109469743212")
        self.assertEqual(data["full"], "-9.115582910")
        self.assertIn("0.006113166788", data["change"])
        self.assertEqual(len(data["bounds"][0]["sources"]), 2)
        self.assertEqual(len(data["bounds"]), 3)
        self.assertEqual(len(data["context"]), 2)
        self.check("lj-lean-weighted")
        self.assertEqual(self.snapshot()["full"], data["best"])

    def test_opposite_order_for_method_ceiling_and_exact_difference(self):
        self.add("lj-weighted-centres")
        self.add("20261227-031208-gavinnull-13c8")
        self.add("lj-r36-fft-check")
        data = self.snapshot()
        self.assertEqual(data["ceiling"], "-9.124146198961")
        self.assertIn("0.014676455749", data["comparison"])
        self.check("lj-r36-fft-check", result="partly")
        self.assertEqual(self.snapshot()["ceiling"], "-9.124145925245")
        self.check("20261227-031208-gavinnull-13c8", result="fails")
        self.assertFalse(self.snapshot()["comparison"])

    def test_scope_excerpt_is_attributed_escaped_and_retires_after_full_check(self):
        self.add("lj-fixed-80")
        self.add("limited", "about: lj-fixed-80\nresult: holds\ncoverage: partial\nunchecked: <tag> control",
                 author="cam")
        self.assertEqual(self.snapshot()["limits"][0]["id"], "limited")
        doc = pages.pages(self.catalog())[pages.path("topics/crystals")]
        self.assertNotIn("<tag>", doc)
        self.assertIn("limited.md", doc)
        self.check("lj-fixed-80")
        self.assertEqual(self.snapshot()["limits"], [])

    def test_auto_admit_only_after_full_agreement_and_retire_on_dispute(self):
        self.add("lj-neighbor-shell")
        self.add("new", evidence=crystals.PREFIX + "-9.000000000000000011")
        self.check("new", "partial")
        self.assertEqual(self.snapshot()["pending"][0]["id"], "new")
        self.assertEqual(self.snapshot()["best"], "-9.115582910")
        self.check("new", author="cam")
        data = self.snapshot()
        self.assertEqual(data["best"], "-9.000000000000000011")
        self.assertIn("0.115582909999999989", data["change"])
        self.assertEqual(data["pending"], [])
        self.check("new", result="partly", author="dan")
        self.assertEqual(self.snapshot()["best"], "-9.115582910")

    def test_never_infer_from_titles_code_or_unsafe_numbers(self):
        self.add("crystal-baseline")
        line = crystals.PREFIX + "-9.01"
        for i, text in enumerate((
            "only a numerical experiment", "~~~\n" + line + "\n~~~", "> " + line, line + "\n" + line,
            line + "e-10", line + " for HCP", crystals.PREFIX + "-8.00", crystals.PREFIX + "NaN",
            crystals.PREFIX + "-8.611070459371385", "~~~\n" + line, line + "0" * 30,
        )):
            xid = "candidate-" + str(i)
            self.add(xid, evidence=text, title="Energy >= -8.7 (proved)")
            self.check(xid)
        self.assertEqual(self.snapshot()["best"], "-9.177267110")
        self.assertEqual(len(self.snapshot()["pending"]), 11)

    def test_hidden_withdrawn_and_replaced_results_are_not_reused(self):
        self.add("lj-neighbor-shell", "hidden: yes")
        self.add("lj-fixed-80")
        self.add("notice", "about: lj-fixed-80\nresult: withdrawn")
        self.add("lj-weighted-centres")
        self.add("new-version", "about: lj-weighted-centres\nresult: replaces")
        data = self.snapshot()
        self.assertIsNone(data["best"])
        self.assertEqual([r["id"] for r in data["pending"]], ["new-version"])
        self.assertNotIn("lj-weighted-centres", json.dumps(data))
        self.assertNotIn("−9.109", pages.pages(self.catalog())[pages.path("topics/crystals")])

    def test_disputed_and_withdrawn_dependencies(self):
        self.add("base")
        self.add("lj-fixed-80", "uses: [base]")
        self.assertEqual(self.snapshot()["best"], "-9.131675567")
        self.check("base", result="fails")
        self.assertIsNone(self.snapshot()["best"])
        self.add("notice", "about: base\nresult: withdrawn")
        self.assertIsNone(self.snapshot()["best"])

    def test_guide_and_cli_agree_in_both_languages(self):
        self.add("lj-weighted-centres")
        self.add("new", title="unsafe](https://example.org) <img>")
        c = self.catalog()
        for lang, label in (("en", "Weighted centres"), ("zh", "加权共同中心")):
            lib.use(lang)
            rendered = pages.pages(c)
            doc = rendered[pages.path("topics/crystals")]
            self.assertIn(label, doc)
            self.assertNotIn("<img>", doc)
            self.assertNotIn("https://example.org", doc)
            self.assertIn("−9.109469743212", rendered[pages.path("index")])
            args = type("Args", (), dict(category="review", topic="crystals", search="", json=True))
            with patch.object(cli, "Catalog", return_value=c), redirect_stdout(io.StringIO()) as out:
                cli.run(c.w, args)
            data = json.loads(out.getvalue())
            self.assertIn(data["summary"], doc)
            self.assertEqual(data["bounds"][0]["sources"][0]["method"], label)

    def test_no_other_topics_and_no_empty_comparisons(self):
        self.assertIsNone(self.snapshot())
        self.add("lj-hcp-waves")
        self.assertFalse(self.snapshot()["summary"])
        self.assertFalse(self.snapshot()["comparison"])
        self.files.clear()
        self.assertIsNone(self.snapshot())
