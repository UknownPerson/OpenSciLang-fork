"""Exercise the progress views without writing to published topics."""
import io
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


def setUpModule():
    global build, check, hub, lib
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import build, check, hub, lib
    finally:
        sys.path.pop(0)


class Progress(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr(*lib.LANGS))
        lib.use("en")
        self.files = {}
        self.add("topic", "", question=True)

    def add(self, xid, parent="topic", *, uses="", question=False, extra="", title="", topic="topic"):
        head = (f"by: author\nai: none\ndecided: human\nat: 20260101-000000\n"
                f"from: {parent}\nuses: [{uses}]\n{extra}")
        body = "" if question else "## Method\nMeasured samples.\n## Evidence\nData from trial.\n## Uncertainties\nSample size.\n"
        self.files[f"problems/{topic}/entries/{xid}.md"] = (
            f"---\n{head}\n---\n# {title or xid}\n{body}## Open problems\nTry more cases.")

    def test_leaf_results_are_visible_and_citations_do_not_reparent_them(self):
        self.add("first")
        self.add("second", uses="first")
        self.add("third", "second", uses="first, second")
        self.add("verify", extra="about: first\nresult: holds")
        w = lib.World(self.files)
        for lang, suffix, gap, kind in [("en", ".md", "open-problems", "Verification"),
                                        ("zh", ".zh.md", "待解决", "验证")]:
            lib.use(lang)
            with patch.object(w, "shaken_at", side_effect=lambda xid: xid == "third"):
                text = build.tree(w, "topic")
            graph, rows = text.split("```\n", 1)
            ids = {name: num for num, name in re.findall(r'  (e\d+)\["\d+ · (\w+)<br/>', graph)}
            self.assertEqual(set(ids), {"topic", "first", "second", "third", "verify"})
            self.assertEqual(graph.count(" --> "), 4)
            self.assertIn(f"{ids['topic']} --> {ids['second']}", graph)
            self.assertIn(f"{ids['second']} --> {ids['third']}", graph)
            self.assertNotIn(f"{ids['first']} --> {ids['second']}", graph)
            self.assertIn(kind, graph)
            self.assertIn(("引用 " if lang == "zh" else "cites ") + ids["first"][1:], graph)
            self.assertIn(":::changed", graph)
            self.assertIn(f"pages/third{suffix}#{gap}", rows)
            row = next(line for line in rows.splitlines() if "[second]" in line)
            self.assertIn(f"pages/first{suffix}", row)
            self.assertEqual(w.chain("second"), ["topic", "second"])
            output = io.StringIO()
            with redirect_stdout(output):
                hub.show_branches(w, "topic")
            self.assertIn("  - third  [third]", output.getvalue())
            self.assertIn("- first  [first]", output.getvalue())

    def test_large_flat_topic_keeps_paths_and_accounts_for_omissions(self):
        self.add("branch")
        self.add("child", "branch")
        self.add("ask", "child", question=True)
        for i in range(100):
            self.add(f"leaf-{i:02}")
        w = lib.World(self.files)
        with patch.object(w, "under", wraps=w.under) as under:
            text = build.tree(w, "topic")
            under.assert_called_once_with("topic")
        self.assertIn("Showing 60 of 104", text)
        self.assertIn("44 omitted", text)
        self.assertEqual(text.count(" --> "), 59)
        self.assertIn("leaf-99", text)
        self.assertNotIn("leaf-00", text)
        self.assertIn("ask<br/>", text)
        self.assertEqual(text, build.tree(w, "topic"))
        sizes, shown = w.branch_overview("topic", 3)
        self.assertEqual(shown, ["topic", "branch", "child"])
        self.assertEqual(sizes["branch"], 3)

    def test_unavailable_nodes_are_only_placeholders_when_needed(self):
        self.add("hidden", title="private title", extra="hidden: 广告")
        self.add("child", "hidden", title='1-(1-ε)^T "] <img> @name | [x](link)')
        self.add("gone", title="lost title")
        self.add("notice", extra="about: gone\nresult: withdrawn")
        text = build.tree(lib.World(self.files), "topic")
        self.assertIn("Hidden record", text)
        self.assertIn("1-（1-ε）^T", text)
        self.assertEqual(text.count(" --> "), 2)
        for raw in ["private title", "lost title", "notice", "@name", "<img>", "](link)"]:
            self.assertNotIn(raw, text)

    def test_parent_hint_is_advisory_and_specific_to_a_local_starting_point(self):
        self.add("prior")
        self.add("other", "", topic="other", question=True)
        self.add("outside", "other", topic="other")
        self.add("draft", uses="prior, outside")
        w = lib.World(self.files)
        draft = w.entries["draft"]

        def review():
            warnings = []
            check.check_entry(w, draft, self.fail, self.fail, warnings.append, "author", (), None)
            return warnings

        self.assertEqual(len(review()), 1)
        self.assertIn("prior", review()[0])
        self.assertNotIn("outside", review()[0])
        self.assertEqual(draft.get("from"), "topic")
        self.assertEqual(draft.list("uses"), ["prior", "outside"])
        draft.head["from"] = "prior"
        self.assertEqual(review(), [])
        draft.head.update({"from": "topic", "uses": ["outside"]})
        self.assertEqual(review(), [])
        self.add("ask", question=True)
        self.add("draft", uses="prior", extra="about: ask\nresult: holds\nredid: Answered the question")
        w = lib.World(self.files)
        draft = w.entries["draft"]
        self.assertEqual(review(), [])
