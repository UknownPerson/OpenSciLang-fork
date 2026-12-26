"""Public work and direct contributions on small in-memory research graphs."""
from pathlib import Path
import sys
import unittest


def setUpModule():
    # Let test_flow load lib from its temporary repository during discovery.
    global lib, Activity, Catalog
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import lib
        from community.activity import Activity
        from discovery.catalog import Catalog
    finally:
        sys.path.pop(0)


class CommunityActivity(unittest.TestCase):
    def setUp(self):
        self.files = {}
        self.add("optics", "owner")

    def add(self, xid, by, topic="optics", parent=None, question=False, **fields):
        parent = "" if xid == topic else parent or topic
        head = {"by": by, "at": f"20260101-0000{len(self.files):02d}", "from": parent, **fields}
        meta = "\n".join(f"{key}: {value}" for key, value in head.items())
        body = "## Open problems\nWhy?" if question or not parent else "## 依据\n样本"
        self.files[f"problems/{topic}/entries/{xid}.md"] = f"---\n{meta}\n---\n# {xid}\n{body}"

    def activity(self):
        w = lib.World(self.files)
        catalog = Catalog(w, notes={})
        a = Activity(catalog)
        self.assertIs(a.catalog, catalog)
        self.assertIs(a.w, w)
        return a

    def assertEdges(self, a, *expected):
        self.assertIsInstance(a.edges, list)
        times = [e.source.at for e in a.edges]
        self.assertEqual(times, sorted(times, reverse=True))
        for e in a.edges:
            self.assertIsInstance(e.kinds, tuple)
        entries = a.w.entries
        self.assertCountEqual(
            [(e.source, e.target, tuple(sorted(e.kinds))) for e in a.edges],
            [(entries[src], entries[dst], tuple(sorted(kinds))) for src, dst, *kinds in expected])

    def test_only_current_public_work_can_appear_at_either_end(self):
        self.add("base", "ben")
        self.add("old", "ann", uses="[base]")
        self.add("hidden", "ann", hidden="隐私", uses="[base]")
        self.add("engineering", "owner", topic="engineering")
        self.add("archived", "ann", topic="engineering", uses="[base]")
        self.add("reader", "cat", uses="[optics, old, hidden, archived]")
        self.add("new", "ann", about="old", result="replaces")
        a = self.activity()
        self.assertEqual(a.items, [a.w.entries[i] for i in ("new", "reader", "base")])
        self.assertEqual(a.authored("ann"), [a.w.entries["new"]])
        self.assertEdges(a)

    def test_pool_imports_with_and_without_a_paper_appear_once_under_the_author(self):
        self.add("paper-check", "owner", topic="paper-check")
        self.add("pool", "owner", topic="pool", pool="yes")
        self.add("group", "owner", topic="pool", pool="yes")
        self.add("note", "ann", topic="pool", parent="group", moved_by="curator")
        self.add("paper", "Ann", topic="pool", parent="group", moved_by="curator",
                 paper="Study | https://doi.org/10.1234/example")
        self.add("reader", "curator", uses="[paper]")
        a = self.activity()
        self.assertEqual(a.items, [a.w.entries[i] for i in ("reader", "paper", "note")])
        self.assertEqual(a.authored("ANN"), [a.w.entries["paper"], a.w.entries["note"]])
        self.assertEqual(a.authored("curator"), [a.w.entries["reader"]])
        self.assertEdges(a, ("reader", "paper", "cite"))

    def test_login_case_does_not_split_authorship_or_create_self_help(self):
        self.add("study", "Ann")
        self.add("extension", "ANN", parent="study", uses="[study]")
        self.add("correction", "ann", about="study", result="fails")
        a = self.activity()
        self.assertEqual(a.authored("aNn"), [a.w.entries[i] for i in ("correction", "extension", "study")])
        self.assertEqual(a.authored("unknown"), [])
        self.assertEdges(a)

    def test_merge_repeated_citations_per_pair_and_keep_direct_follow_ups(self):
        self.add("seed", "ann")
        self.add("biology", "owner", topic="biology")
        self.add("external", "ann", topic="biology")
        self.add("study", "bob", parent="seed", uses="[seed, external, seed, external]")
        self.add("extension", "cat", parent="study")
        self.assertEdges(self.activity(), ("extension", "study", "follow"),
                         ("study", "seed", "follow", "cite"), ("study", "external", "cite"))

    def test_answer_and_verification_do_not_also_extend_their_parent(self):
        self.add("question", "ann", question=True)
        self.add("answer", "bob", parent="question", about="question", result="holds")
        self.add("evidence", "dan")
        self.add("check", "cat", parent="question", about="answer", result="holds",
                 uses="[answer, evidence]")
        self.assertEdges(self.activity(), ("check", "answer", "verify"),
                         ("check", "evidence", "cite"), ("answer", "question", "solve"))

    def test_overturned_verification_loses_its_edge_but_keeps_the_recheck(self):
        self.add("study", "ann")
        self.add("review", "bob", about="study", result="partly")
        self.assertEdges(self.activity(), ("review", "study", "verify"))
        self.add("recheck", "cat", about="review", result="fails")
        self.assertEdges(self.activity(), ("recheck", "review", "verify"))

    def test_answer_revision_keeps_its_question(self):
        self.add("ask", "Ann", question=True)
        self.add("answer", "Ben", parent="ask", about="ask", result="holds")
        self.add("revision", "Ben", parent="ask", about="answer", result="replaces")
        self.assertEdges(self.activity(), ("revision", "ask", "solve"))
