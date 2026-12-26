"""Local assistance plans on small research graphs."""
import sys
import unittest
from pathlib import Path


def setUpModule():
    global lib, Catalog, Activity, plan
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import lib
        from discovery.catalog import Catalog
        from community.activity import Activity
        from community.assist import plan
    finally:
        sys.path.pop(0)


class Assistance(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        self.files = {}

    def add(self, xid, topic="sky", question=False, gap=False, parent=None, **fields):
        prefix = f"problems/{topic}/entries/"
        group = "pool: yes\n" if topic == "pool" else ""
        self.files[prefix + topic + ".md"] = f"---\nby: ann\n{group}---\n# {topic}"
        head = {"by": "ann", "at": "20260101-000000", "from": parent or topic, **fields}
        meta = "\n".join(f"{k}: {v}" for k, v in head.items())
        body = "" if question else "\n## Evidence\nSample"
        if question or gap:
            body += "\n## Open problems\nWhy?"
        self.files[prefix + xid + ".md"] = f"---\n{meta}\n---\n# {xid}{body}"

    def activity(self):
        return Activity(Catalog(lib.World(self.files), notes={}, today="2026-01-02"))

    def test_pending_answer_instead_of_duplicate_solution(self):
        self.add("ask", question=True, call="yes")
        self.add("answer", parent="ask", by="bob", about="ask", result="holds")
        self.add("revision", parent="ask", by="bob", about="answer", result="replaces")
        a = self.activity()
        row, = plan(a, "ANN")
        self.assertEqual((row["id"], row["kind"]), ("revision", "verify"))
        self.assertEqual(plan(a, "BOB"), [])
        self.add("check", parent="ask", by="cat", about="revision", result="holds")
        self.assertEqual(plan(self.activity(), "guest"), [])

    def test_recheck_disagreement_and_affected_citation_once(self):
        self.add("study", gap=True)
        self.add("dependent", uses="[study]")
        self.add("check", by="Bob", about="study", result="partly")
        self.add("revision", by="Bob", about="check", result="replaces")
        a = self.activity()
        self.assertEqual({r["id"]: r["kind"] for r in plan(a, "guest")},
                         {"study": "recheck", "dependent": "recheck"})
        self.assertEqual([r["id"] for r in plan(a, "bOb")], ["dependent"])

    def test_only_active_public_calls_and_unfinished_work(self):
        self.add("quiet", question=True)
        self.add("closed", question=True, call="yes", until="2026-01-01")
        self.add("expired", parent="closed")
        self.add("open", question=True, call="yes", until="2026-01-02")
        self.add("hidden", hidden="隐私")
        self.add("attempt", kind="未得到结论")
        self.add("tried", kind="未得到结论")
        self.add("mine", parent="tried", by="Me")
        rows = plan(self.activity(), "me")
        self.assertEqual([(r["id"], r["kind"]) for r in rows], [("open", "solve"), ("attempt", "extend")])

    def test_citation_priority_diversity_and_budget(self):
        self.add("base", gap=True)
        self.add("newer", uses="[base]", by="bob")
        self.add("other", topic="sea", by="cat")
        self.add("call", question=True, call="yes")
        a = self.activity()
        rows = plan(a, "guest", kind="verify", limit=2)
        self.assertEqual([r["id"] for r in rows], ["base", "other"])
        self.assertEqual(plan(a, "guest", topic="sea"), rows[1:])
        self.assertEqual(plan(a, "guest", limit=0), [])
        for budget in (0, 1, 5, 10, 14, 20, 30, 100):
            rows = plan(a, "guest", minutes=budget)
            self.assertEqual(rows, plan(a, "guest", minutes=budget))
            self.assertEqual(len({r["id"] for r in rows}), len(rows))
            self.assertLessEqual(sum(r["minutes"] for r in rows), budget)
        self.assertEqual(plan(a, "guest", minutes=5)[0]["kind"], "extend")

    def test_imported_attempt_plain_text_and_translations(self):
        self.add("paper", topic="pool", by="@Ann|", kind="未得到结论",
                 paper="Study | https://doi.org/10.1234/example", title_zh="试验 <b> @user")
        self.add("local", topic="paper-check", by="me")
        a = self.activity()
        rows = []
        for lang in ("zh", "en"):
            lib.use(lang)
            row, = plan(a, "me", topic="paper-check")
            self.assertEqual(set(row), set("id topic kind minutes author title task deliverable".split()))
            self.assertEqual((row["id"], row["topic"], row["kind"]), ("paper", "paper-check", "extend"))
            self.assertNotRegex(row["title"] + row["author"], r"[@|<]")
            rows.append(row)
        for field in ("title", "task", "deliverable"):
            self.assertNotEqual(rows[0][field], rows[1][field])
