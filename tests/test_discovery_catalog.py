"""Discovery rules on small, in-memory research graphs."""
from pathlib import Path
import sys
import unittest
import unittest.mock


def setUpModule():
    # Let test_flow import lib from its temporary repository during discovery.
    global lib, Catalog
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import lib
        from discovery.catalog import Catalog
    finally:
        sys.path.pop(0)


def record(xid, topic="crystals", parent=None, question=False, **fields):
    parent = "" if xid == topic else parent or topic
    head = {"by": "ann", "at": "20260101-000000", "from": parent, **fields}
    meta = "\n".join(f"{key}: {value}" for key, value in head.items())
    body = "## Open problems\nWhy?" if question or not parent else "## Evidence\nSample"
    return f"problems/{topic}/entries/{xid}.md", f"---\n{meta}\n---\n# {xid}\n{body}"


def world(*records):
    return lib.World(dict([record("crystals"), *records]))


class DiscoveryCatalog(unittest.TestCase):
    def test_weekly_picks_are_stable_and_rotate(self):
        w = world(record("first", question=True, call="yes"), record("second", question=True, call="yes"))
        def pick(day):
            return [x.id for x in Catalog(w, notes={}, today=day).featured()]
        self.assertEqual(len(pick("2026-01-05")), 1)
        self.assertEqual(pick("2026-01-05"), pick("2026-01-11"))
        self.assertNotEqual(pick("2026-01-11"), pick("2026-01-12"))

    def test_first_topic_always_leads_the_weekly_picks(self):
        rows = [r for t in ("archery", "birds", "clouds", "papers")
                for r in (record(t, t), record(t + "-ask", t, question=True, call="yes"))]
        w = world(record("ask", question=True, call="yes"), *rows)
        with unittest.mock.patch.dict(lib.CONFIG, {"order": ["crystals"], "last": ["papers"]}):
            weeks = [[x.problem for x in Catalog(w, notes={}, today=f"2026-01-{day:02}").featured()]
                     for day in (5, 12, 19, 26)]
        for picks in weeks:
            self.assertEqual(len(picks), 3)
            self.assertEqual(picks[0], "crystals")
            self.assertNotIn("papers", picks[:-1])
        self.assertEqual({t for picks in weeks for t in picks}, {"crystals", "archery", "birds", "clouds", "papers"})

    def test_hidden_result_is_not_reclassified_as_a_solved_question(self):
        w = world(record("hidden", hidden="隐私"), record("check", by="bob", about="hidden", result="holds"))
        self.assertEqual(w.result(w.entries["check"]), "结果一致")

    def test_direct_and_imported_paper_records(self):
        w = world(record("engineering", "engineering"), record("pool", "pool", pool="yes"),
                  record("paper-check", "paper-check"), record("direct", "paper-check"),
                  record("paper", "pool", paper="Study | https://doi.org/10.1234/example", kind="未得到结论"),
                  record("review", "pool", by="bob", about="paper", result="holds"),
                  record("other", "pool", kind="未得到结论"))
        c = Catalog(w, notes={})
        self.assertCountEqual(c.topics, ["crystals", "paper-check"])
        self.assertCountEqual([x.id for x in c.records("paper-check")], ["direct", "paper", "review"])
        self.assertCountEqual(c.attempts, [w.entries["paper"], w.entries["other"]])
        self.assertEqual(c.topic(w.entries["other"]), "pool")
        self.assertEqual(c.topic(w.entries["paper"]), "paper-check")
        self.assertEqual(w.entries["paper"].get("from"), "pool")

    def test_disagreement_and_affected_evidence_are_cases_not_failed_attempts(self):
        w = world(record("study"), record("dependent", uses="[study]"),
                  record("review", by="bob", about="study", result="fails"),
                  record("stable"), record("refuted", by="bob", about="stable", result="fails"),
                  record("recheck", by="cat", about="refuted", result="fails"),
                  record("quiet", question=True), record("attempt", kind="未得到结论"))
        c = Catalog(w, notes={})
        self.assertCountEqual([x.id for x in c.cases], ["study", "dependent", "refuted"])
        self.assertEqual(c.attempts, [w.entries["attempt"]])

    def test_calls_close_after_deadline_or_verified_solution_but_remain_readable(self):
        rows = [record("due", question=True, call="yes", until="2026-01-02"),
                record("ask", question=True, call="yes"),
                record("answer", parent="ask", about="ask", result="holds")]
        pending = Catalog(world(*rows), notes={}, today="2026-01-02")
        self.assertCountEqual([x.id for x in pending.cases], ["due", "ask"])
        check = record("check", parent="ask", by="bob", about="answer", result="holds")
        closed = Catalog(world(*rows, check), notes={}, today="2026-01-03")
        self.assertEqual(closed.cases, [])
        self.assertCountEqual([x.id for x in closed.records("crystals")], ["due", "ask", "answer", "check"])

    def test_editorial_text_requires_all_sources_to_be_current(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        w = world(record("report"), record("hidden", hidden="隐私"), record("old", kind="未得到结论"),
                  record("new", about="old", result="replaces"))
        x = w.entries["report"]
        text = {"finding": ["结果", "Finding"], "next": ["下一步", "Next"],
                "case": ["如何验证？", "How to verify?"], "limit": ["样本不足", "Too few samples"]}
        c = Catalog(w, notes={"report": dict(text, sources=["new"])})
        self.assertCountEqual([r.id for r in c.records("crystals")], ["report", "new"])
        self.assertEqual(c.cases, [x])
        self.assertEqual(c.attempts, [x])
        for i, lang in enumerate(("zh", "en")):
            lib.use(lang)
            for key, pair in text.items():
                self.assertEqual(c.text(x, key), pair[i])
        plain = Catalog(w, notes={})
        self.assertEqual(plain.text(x, "finding"), x.name())
        self.assertTrue(plain.text(x, "next").strip())
        for source in ("hidden", "old", "missing"):
            with self.subTest(source=source):
                c = Catalog(w, notes={"report": dict(text, sources=["new", source])})
                self.assertEqual(c.cases, [])
                self.assertEqual(c.attempts, [])
                for key in text:
                    self.assertEqual(c.text(x, key), plain.text(x, key))
