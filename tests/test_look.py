"""Exercise the default shortlist without touching a participant's settings."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from trusted import trust_everyone


def setUpModule():
    global hub, lib
    tools = str(Path(__file__).resolve().parents[1] / "tools")
    with patch.object(sys, "path", [tools, *sys.path]):
        import hub, lib


class Look(unittest.TestCase):
    def setUp(self):
        trust_everyone(self, lib)
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        self.files = {}
        self.add("sky")

    def add(self, xid, topic="sky", parent=None, claim=False, gap="", by="ann", **fields):
        meta = dict(by=by, at=fields.pop("at", "20260101-000000"), **fields)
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
                patch.object(hub, "discussions", return_value={}), \
                patch.object(hub, "problems", return_value=["sky"]), \
                patch.object(hub, "saved", return_value=lang), patch.object(hub, "login", return_value=login), \
                patch.object(hub, "get", side_effect=lambda k: settings.get(k, "")), \
                patch.object(hub, "put", side_effect=settings.__setitem__):
            hub.main()
        return out.getvalue()

    def test_checks_suggest_research_only_for_default_look(self):
        self.add("open", gap="What would disprove the model?")
        self.add("untested", claim=True)
        for i in range(10):
            self.add(f"study-{i}", claim=True)
            self.add(f"check-{i}", claim=True, gap="Repeat this check", by="bob", about=f"study-{i}", result="holds",
                     coverage="partial", at=f"20260201-0000{i:02d}")
        # An older record with a later-sorting ID is outside the window.
        self.add("z-old", claim=True, by="bob")
        self.add("import", claim=True, by="bob", moved_by="ann", at="20260301-000000")
        self.add("hidden", claim=True, by="bob", hidden="隐私", at="20260302-000000")
        text = self.run_look(login="bob")
        self.assertIn("last 10 records were checks", text)
        self.assertIn("read open", text)
        self.assertIn("寻找反例", self.run_look(login="bob", lang="zh"))
        self.add("lead", claim=True, gap="Test another sample")
        self.assertIn("read lead", self.run_look(login="bob"))
        self.assertNotIn("last 10", self.run_look())
        self.assertNotIn("last 10", self.run_look("--all", login="bob"))
        self.assertNotIn("last 10", self.run_look("--do", "verify", login="bob"))
        scoped = self.run_look(login="bob", settings={"where": "untested"})
        self.assertIn("read untested", scoped)
        self.assertNotIn("last 10", scoped)
        self.add("new", claim=True, by="bob", at="20260303-000000")
        self.assertNotIn("last 10", self.run_look(login="bob"))

    def test_research_including_answers_suggests_check_by_account_id(self):
        self.add("ask")
        self.add("untested", claim=True)
        for i in range(9):
            self.add(f"own-{i}", by="oldname", by_id=1234, claim=True)
        settings = {"userid": "1234"}
        self.add("namesake", by="bob", by_id=5678)
        self.assertNotIn("last 10", self.run_look(login="bob", settings=settings))
        self.add("answer", by="bob", by_id=1234, parent="ask", about="ask", result="holds", claim=True)
        text = self.run_look(login="bob", settings=settings)
        self.assertIn("independently check", text)
        self.assertIn("read untested", text)
        self.assertNotIn("read own-", text)
        self.assertIn("独立核验", self.run_look(login="bob", settings=settings, lang="zh"))

    def test_only_one_alternative_and_fallback_when_unavailable(self):
        for i in range(8):
            self.add(f"t{i}", f"t{i}")
        for i in range(10):
            self.add(f"own-{i}", by="bob", claim=True)
        self.assertNotIn("last 10", self.run_look(login="bob"))
        before = list(hub.starting_points(self.catalog(), "bob", "fixed"))
        outside = next(f"t{i}" for i in range(8) if f"t{i}" not in {t.id for t, _, _ in before})
        self.add("other", outside, claim=True)
        c = self.catalog()
        after, hint = hub.shortlist(c, "bob", "fixed")
        self.assertTrue(hint)
        self.assertEqual([t.id for t, _, _ in after], [outside] + [t.id for t, _, _ in before[:4]])
        self.assertEqual(after[0][1].id, "other")
        self.assertEqual(self.run_look(login="bob").count("last 10"), 1)

    def test_following_up_on_another_check_does_not_trigger_a_research_hint(self):
        for i in range(10):
            self.add(f"study-{i}", claim=True)
            self.add(f"check-{i}", by="bob", about=f"study-{i}", result="holds", claim=True,
                     gap="Repeat this check")
        text = self.run_look(login="bob")
        self.assertIn("read check-", text)
        self.assertNotIn("last 10", text)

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

    def test_specified_result_can_be_verified_again(self):
        self.add("study", claim=True)
        self.add("check", claim=True, about="study", result="holds", redid="Recounted every sample", by="cat")
        self.add("doubt", claim=True, about="study", result="partly", redid="Checked half of the table", by="bob")
        self.add("private", claim=True, about="study", result="fails", redid="Withdrawn", hidden="隐私", by="dan")
        for request in ("verify", ""):
            text = self.run_look(settings={"where": "study", "do": request}, login="bob")
            self.assertIn("1. Verify: repeat the specified result independently\n      study", text)
            self.assertIn("Existing verifications: 2", text)
            for shown in ("cat. Conclusion: results agree. Scope: Recounted every sample (check)",
                          "bob. Conclusion: results partly agree. Scope: Checked half of the table (doubt)", "read study"):
                self.assertIn(shown, text)
            self.assertNotIn("No such work", text)
            self.assertNotIn("Withdrawn", text)
        self.assertIn("已有 2 条验证，可以再次独立验证", self.run_look(settings={"where": "study", "do": "验证"}, lang="zh"))
        self.assertIn("does not count", self.run_look(settings={"where": "study", "do": "verify"}, login="ann"))
        # 其他类型的工作和未指定结果时，推荐不变
        self.assertNotIn("Existing verifications", self.run_look(settings={"where": "study", "do": "extend"}))
        self.assertIn("No such work", self.run_look("--do", "verify"))

    def test_specified_result_follows_updates_and_stays_unique(self):
        self.add("old", claim=True)
        self.add("new", claim=True, about="old", result="replaces")
        text = self.run_look(settings={"where": "old", "do": "verify"})
        self.assertIn("old has an updated version", text)
        self.assertIn("read new", text)
        self.assertEqual(self.run_look(settings={"where": "new", "do": "verify"}).count("read new"), 1)
        self.add("gone", claim=True, hidden="隐私")
        self.add("late", claim=True, until="2020-01-01")
        for xid in ("gone", "late"):
            self.assertIn("No such work", self.run_look(settings={"where": xid, "do": "verify"}))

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
