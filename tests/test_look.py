"""Exercise the default shortlist without touching a participant's settings."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch


def setUpModule():
    global hub, lib
    tools = str(Path(__file__).resolve().parents[1] / "tools")
    with patch.object(sys, "path", [tools, *sys.path]):
        import hub, lib


class Look(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        self.files = {}
        self.add("sky")

    def add(self, xid, topic="sky", parent=None, claim=False, gap="", by="ann", **fields):
        meta = dict(by=by, at="20260101-000000", **fields)
        meta["from"] = "" if xid == topic else (parent or topic)
        head = "\n".join(f"{k}: {v}" for k, v in meta.items())
        body = "## Evidence\nData\n" if claim else ""
        if gap:
            body += "## Open problems\n" + gap
        self.files[f"problems/{topic}/entries/{xid}.md"] = f"---\n{head}\n---\n# {xid}\n{body}"

    def catalog(self):
        return hub.Catalog(lib.World(self.files), notes={}, today="2026-01-10")

    def directions(self, login="bob"):
        return {x.id: k for x, k in self.catalog().directions("sky", login)}

    def run_look(self, *args, settings=None, login="", lang="en"):
        settings = dict(settings or {})
        with patch.object(sys, "argv", ["hub.py", "look", *args]), redirect_stdout(io.StringIO()) as out, \
                patch.object(hub, "world", return_value=lib.World(self.files)), \
                patch.object(hub, "problems", return_value=["sky"]), \
                patch.object(hub, "saved", return_value=lang), patch.object(hub, "login", return_value=login), \
                patch.object(hub, "get", side_effect=lambda k: settings.get(k, "")), \
                patch.object(hub, "put", side_effect=settings.__setitem__):
            hub.main()
        return out.getvalue()

    def test_small_and_new_topics_are_visible_without_annotations(self):
        self.add("idea", gap="Look for the missing band")
        for i in range(50):
            self.add(f"trial-{i}", claim=True)
        self.add("poetry", "poetry", gap="Compare editions")
        self.add("sound", "sound")
        self.add("result", "sound", claim=True)
        c = self.catalog()
        chosen = {top.id: (x.id, kind) for top, x, kind in hub.starting_points(c, "bob", "fixed")}
        self.assertEqual(chosen["poetry"], ("poetry", "topic"))
        self.assertEqual(chosen["sound"], ("result", "verify"))
        self.assertIn(chosen["sky"][1], ("question", "verify"))
        kinds = {kind for i in range(50) for top, _, kind in hub.starting_points(c, "bob", str(i))
                 if top.id == "sky"}
        self.assertEqual(kinds, {"question", "verify"})

    def test_no_closed_hidden_or_superseded_leads(self):
        self.add("expired", until="2026-01-09")
        self.add("removed", hidden="隐私")
        self.add("old", claim=True, gap="Old gap")
        self.add("new", claim=True, gap="New gap", about="old", result="replaces")
        self.add("solved")
        self.add("answer", parent="solved", claim=True, about="solved", result="holds")
        self.add("review", claim=True, about="answer", result="holds", by="bob")
        self.assertEqual(self.directions(), {"new": "extend"})

    def test_pending_solution_needs_another_reader(self):
        self.add("ask")
        self.add("answer", parent="ask", claim=True, about="ask", result="holds", gap="Open detail")
        self.assertEqual(self.directions(), {"answer": "solution"})
        self.assertEqual(self.directions("ann"), {})

    def test_disagreement_and_dependency_checks_remain_visible(self):
        self.add("source", claim=True)
        self.add("study", claim=True, uses="[source]")
        self.add("review", claim=True, about="study", result="partly", by="cat")
        self.add("dependent", claim=True, uses="[study]")
        self.assertEqual(self.directions(), {"source": "dependency", "study": "dispute",
                                             "dependent": "dispute"})

    def test_rotate_kinds_before_records_and_bound_output(self):
        self.add("question")
        for i in range(40):
            self.add(f"report-{i}", claim=True, gap="What happens in another sample?")
        c = self.catalog()
        kinds = {next(hub.starting_points(c, "", str(i)))[2] for i in range(100)}
        self.assertEqual(kinds, {"question", "extend"})
        for i in range(8):
            self.add(f"topic-{i}", f"topic-{i}")
        picks = list(hub.starting_points(self.catalog(), "", "seed"))
        self.assertEqual(len({top.id for top, _, _ in picks}), 5)

    def test_guest_entropy_and_signed_in_stability(self):
        self.add("question", gap="Compare two samples")
        with patch.object(hub.secrets, "token_hex", side_effect=["first", "second"]) as entropy:
            self.assertIn("look --all", self.run_look())
            self.assertIn("Compare two samples", self.run_look(lang="zh"))
            self.assertEqual(self.run_look(login="bob"), self.run_look(login="bob"))
            self.assertEqual(entropy.call_count, 2)

    def test_full_overview_and_saved_requests(self):
        self.add("question", gap="Compare two samples")
        self.add("study", claim=True, gap="Extend the sample")
        full = self.run_look("--all")
        self.assertIn("read question", full)
        self.assertIn("read study", full)
        for action in ("verify", "验证", "extend"):
            text = self.run_look("--do", action)
            self.assertIn("read study", text)
            self.assertNotIn("read question", text)
        scoped = self.run_look(settings={"where": "question"})
        self.assertNotIn("read study", scoped)
        self.assertIn("read question", scoped)
        self.assertNotIn("read study", self.run_look("--all", settings={"do": "solve"}))
        self.assertIn("look --all", self.run_look("--clear", settings={"do": "verify"}))
        self.assertIn("review", self.run_look("--ask", "review", "--minutes", "10"))
        self.assertIn("write --new", self.run_look("--do", "new-topic"))

    def test_local_language_does_not_require_setup(self):
        self.add("question", gap="Compare results")
        self.assertIn("未解问题", self.run_look("--lang", "zh"))
        self.assertIn("Open question", self.run_look())
        with patch.object(sys, "argv", ["hub.py", "read", "question", "--lang", "zh"]), \
                patch.object(hub, "saved", return_value="en"), patch.object(hub, "put") as put, \
                patch.object(hub, "cmd_read") as read:
            hub.main()
            read.assert_called_once()
            self.assertEqual(lib.tr("zh", "en"), "zh")
            put.assert_not_called()
