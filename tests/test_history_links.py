"""Historical mentions are navigation, separate from live verification."""
from pathlib import Path
import sys
import argparse
import contextlib
import io
import json
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "problems/paper-check/tools")]
import build, history_links, lib, paper_pages, papers


def record(xid, name, extra="", text="evidence"):
    path = f"problems/pool/entries/{xid}.md"
    src = "https://github.com/Ephemeral6/OpenSciLang/blob/" + "a" * 40
    head = (f"by: {name}\nfrom: pool\nsource: {src}/contributions/series/{xid}.json\n"
            "paper: Example | https://doi.org/10.1234/example\n")
    return path, f"---\n{head}{extra}---\n# {xid}\n## Evidence\n{text}"


class History(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        self.edge = dict(source="two", target="one", kind="citation", file="two.md", match="one.json")

    def example(self, hidden="", text="See one.json"):
        w = lib.World(dict([record("one", "ann", hidden), record("two", "bob", text=text)]))
        w.history = history_links.Index(w.entries, [self.edge])
        return w

    def test_historical_links_never_change_status_or_evidence(self):
        w = self.example()
        self.assertEqual(len(w.history.edges), 1)
        self.assertEqual({g["kind"] for g in w.history.groups}, {"task", "document"})
        self.assertEqual(w.deps("two"), [])
        self.assertEqual(w.mark("one"), lib.UNVERIFIED)
        self.assertFalse(w.users)
        self.assertFalse(w.replies)
        for language, suffix in [("en", ".md"), ("zh", ".zh.md")]:
            lib.use(language)
            path, index = build.history_page(w)
            self.assertTrue(path.endswith("history" + suffix))
            for a, b in (("one", "two"), ("two", "one")):
                self.assertIn(f"]({a}{suffix})", index)
                section = build.history_section(w, w.entries[a], build.page(w.entries[a]))
                self.assertIn(f"]({b}{suffix})", "\n".join(section))

    def test_hidden_or_withdrawn_evidence(self):
        w = self.example(hidden="hidden: 隐私\n")
        self.assertFalse(w.history.edges)
        self.assertFalse(w.history.groups)
        self.assertFalse(w.history.by_id)
        self.assertFalse(self.example(text="Different record").history.edges)
        w = self.example()
        for edge in (dict(self.edge, source="one"), dict(self.edge, file="../one.json")):
            with self.assertRaises(ValueError):
                history_links.Index(w.entries, [edge])

    def test_no_duplicate_or_guessed_edges(self):
        w = self.example()
        with self.assertRaises(ValueError):
            history_links.Index(w.entries, [self.edge, self.edge])
        only_groups = history_links.Index(w.entries, [])
        self.assertTrue(only_groups.groups)
        self.assertFalse(only_groups.edges)

    def test_original_attachment_and_upstream_evidence(self):
        entries = self.example().entries
        url = "https://github.com/Ephemeral6/OpenSciLang/pull/42"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            attachment = root / "problems/pool/files/two/original.json"
            attachment.parent.mkdir(parents=True)
            edge = dict(self.edge, file="original.json", external=url)
            self.assertFalse(history_links.Index(entries, [edge], root).edges)
            attachment.write_text('"one.json"', encoding="utf-8")
            self.assertEqual(len(history_links.Index(entries, [edge], root).edges), 1)
            del edge["file"]
            self.assertEqual(history_links.Index(entries, [edge], root).edges[0]["path"], url)
            with self.assertRaises(ValueError):
                history_links.Index(entries, [dict(edge, external="https://example.org/")], root)

    def test_independent_progress_counts_scope_once(self):
        files = [record("one", "ann"), record("two", "bob"), record("three", "cc")]
        for name, who, target, extra in [("own", "ANN", "one", ""),
                                         ("yes", "bob", "one", ""), ("more", "cc", "one", ""),
                                         ("hidden", "ann", "two", "hidden: 隐私\n")]:
            files.append(record(name, who, f"about: {target}\nresult: holds\nredid: {name} | scope\n{extra}"))
        w = lib.World(dict(files))
        lines = paper_pages.progress(w, {"a": [(x, "") for x in w.entries.values()]}, ".md", lambda zh, en: en)
        text = "\n".join(lines)
        self.assertIn("1 of 3", text)
        self.assertIn("2 remain", text)
        self.assertIn("yes", text)
        self.assertIn("more", text)
        self.assertNotIn("own.md", text)
        self.assertNotIn("hidden.md", text)

    def test_queue_uses_latest_version_and_never_counts_replies_as_targets(self):
        files = [record("old", "ann"), record("same", "bob"), record("done", "bob"),
                 record("new", "ann", "about: old\nresult: replaces\n"),
                 record("check", "cc", "about: done\nresult: holds\n"),
                 record("prior", "cc", "about: old\nresult: holds\n"),
                 record("hidden", "bob", "hidden: 隐私\n")]
        w = lib.World(dict(files))
        w.entries["paper-check"] = lib.Entry("problems/paper-check/entries/paper-check.md",
                                            "---\nby: ann\n---\n# Topic")
        result = papers.checks_by_target(w, list(w.entries.values()))
        self.assertEqual(set(result), {"new", "same", "done"})
        self.assertEqual(result["new"][1], [])
        self.assertEqual(result["done"][1][0].id, "check")
        parser = argparse.ArgumentParser()
        papers.configure(parser)

        def run(*args):
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                papers.pending(w, parser.parse_args(["--pending", "--json", *args]))
            return json.loads(buf.getvalue())

        page = run("--limit", "1", "--offset", "1")
        self.assertEqual(page, {"total": 2, "items": [{"record": "same", "sources": ["10.1234/example"]}]})
        self.assertEqual(run("--reviewer", "BOB")["items"], [{"record": "new", "sources": ["10.1234/example"]}])
        with self.assertRaises(ValueError):
            run("--track", "elastic")

    def test_pool_verifications_without_paper_are_counted_once(self):
        first = record("one", "ann")
        review = record("reply", "bob", "about: one\nresult: holds\n")
        other = record("another", "cc", "about: one\nresult: holds\nhidden: 隐私\n")
        files = {p: s if p == first[0] else s.replace("paper: Example | https://doi.org/10.1234/example\n", "")
                 for p, s in [first, review, other]}
        w = lib.World(files)
        self.assertEqual(set(w.paper_imports), {"one", "reply"})
        self.assertEqual(w.entries["reply"].get("from"), "pool")
        self.assertEqual(list(papers.checks_by_target(w, w.paper_imports.values())), ["one"])
