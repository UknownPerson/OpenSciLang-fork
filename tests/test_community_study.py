"""Study statistics and personal pages over the same in-memory research graphs."""
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch


def setUpModule():
    # Let test_flow load lib from its temporary repository during discovery.
    global lib, credits, Catalog, Activity, profiles, study
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import lib
        import credits
        from discovery.catalog import Catalog
        from community.activity import Activity
        from community import profiles, study
    finally:
        sys.path.pop(0)


LANGUAGES = (("en", ".md", ".zh.md"), ("zh", ".zh.md", ".md"))


class ResearchGraph(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        lib.use("en")
        self.files = {}
        self.add("optics", "owner")

    def add(self, xid, by, topic="optics", parent=None, question=False, title=None, **fields):
        parent = "" if xid == topic else parent or topic
        head = {"by": by, "at": f"20260101-0000{len(self.files):02d}", "from": parent, **fields}
        meta = "\n".join(f"{key}: {value}" for key, value in head.items())
        body = "## Open problems\nWhy?" if question or not parent else "## Evidence\nSample"
        self.files[f"problems/{topic}/entries/{xid}.md"] = f"---\n{meta}\n---\n# {title or xid}\n{body}"

    def paper(self):
        self.add("paper-check", "owner", "paper-check")
        self.add("pool", "group", "pool", pool="yes")
        self.add("paper", "Ann", "pool", moved_by="Bob", paper="Study | https://doi.org/10.1234/example")
        self.add("review", "Bob", "pool", about="paper", result="partly")
        self.add("outside", "Cat", uses="[paper]")

    def activity(self):
        return Activity(Catalog(lib.World(self.files), notes={}))


class Study(ResearchGraph):
    def test_current_sample_and_one_count_per_source_per_kind(self):
        self.add("base", "Ann", decided="human")
        self.add("old", "ANN", decided="ai")
        self.add("revision", "ann", about="old", result="replaces", uses="[base]")
        self.add("hidden", "Dan", hidden="隐私")
        self.add("archive", "Eve", "engineering")
        self.add("first", "Cat", moved_by="Bob", decided="ai", uses="[base]")
        self.add("second", "Dan", moved_by="Bob", decided="human")
        self.add("extension", "Bob", parent="first", uses="[first, second, base, first]", decided="ai")
        data = study.snapshot(self.activity())
        self.assertEqual(data["records"], ["extension", "revision", "base"])
        self.assertEqual((data["accounts"], data["moved"]), (2, 2))
        metrics = data["metrics"]
        self.assertEqual(metrics["human"], dict(numerator=1, denominator=3, ids=["base"]))
        self.assertEqual(metrics["ai"], dict(numerator=1, denominator=3, ids=["extension"]))
        for kind in ("cite", "follow"):
            self.assertEqual(metrics[kind], dict(numerator=1, denominator=3, ids=["extension"], on_moved=1))
        self.assertCountEqual(
            [(e["source"], e["target"], sorted(e["kinds"]), e["target_moved"]) for e in data["edges"]],
            [("extension", "first", ["cite", "follow"], True), ("extension", "second", ["cite"], True),
             ("extension", "base", ["cite"], False)])

    def test_disagreement_denominator_and_latest_disputed_pair(self):
        self.add("ask", "Ann", question=True)
        self.add("answer", "Bob", parent="ask", about="ask", result="holds", title_zh="解答")
        self.add("objection", "Cat", parent="ask", about="ask", result="fails")
        self.add("self", "BOB", parent="ask", about="answer", result="fails")
        self.add("overturned", "Cat", parent="ask", about="answer", result="holds")
        self.add("refute", "Dan", parent="ask", about="overturned", result="fails")
        self.add("partial", "Eve", parent="ask", about="answer", result="partly", title_zh="复查")
        self.add("agree", "Fay", parent="ask", about="answer", result="holds")
        a = self.activity()
        metrics = study.snapshot(a)["metrics"]
        self.assertEqual(metrics["verify"], dict(numerator=3, denominator=8, on_moved=0,
                                                 ids=["agree", "partial", "refute"]))
        self.assertEqual(metrics["disagree"], dict(numerator=2, denominator=3, on_moved=0,
                                                   ids=["partial", "refute"]))
        for lang, suffix, other in LANGUAGES:
            lib.use(lang)
            here, text = study.page(a)
            self.assertEqual(here, "community/pages/study" + suffix)
            self.assertIn(f"](study{other})", text)
            self.assertIn(f"](../../docs/study{suffix})", text)
            self.assertIn("| 2 / 3 |", text)
            self.assertIn(lib.tr("部分一致", "results partly agree"), text)
            for xid, label in (("answer", "解答"), ("partial", "复查")):
                self.assertIn(f"[{lib.tr(label, xid)}](../../problems/optics/pages/{xid}{suffix})", text)
            self.assertNotIn(f"/agree{suffix}", text)

    def test_topic_follows_source_catalog_not_target_or_storage_directory(self):
        self.paper()
        a = self.activity()
        paper = study.snapshot(a, "paper-check")
        self.assertEqual((paper["topic"], paper["records"], paper["moved"]), ("paper-check", ["review"], 1))
        self.assertEqual(paper["edges"], [dict(source="review", target="paper", kinds=["verify"],
                                               target_moved=True, result="partly")])
        for kind in ("verify", "disagree", "by_importer"):
            self.assertEqual(paper["metrics"][kind]["on_moved"], 1)
        optics = study.snapshot(a, "optics")
        self.assertEqual((optics["records"], optics["moved"]), (["outside"], 0))
        self.assertEqual(optics["edges"], [dict(source="outside", target="paper", kinds=["cite"],
                                                target_moved=True, result=None)])

    def test_no_sample_and_fallback_without_checks(self):
        self.add("imported", "Ann", moved_by="Bob")
        a = self.activity()
        self.add("question", "Bob", question=True)
        self.add("answer", "Ann", parent="question", about="question", result="holds")
        no_checks = self.activity()
        data = study.snapshot(a)
        self.assertEqual((data["records"], data["accounts"], data["moved"]), ([], 0, 1))
        for metric in data["metrics"].values():
            self.assertEqual((metric["numerator"], metric["denominator"], metric["ids"]), (0, 0, []))
        answered = study.snapshot(no_checks)
        self.assertEqual(answered["records"], ["answer", "question"])
        self.assertEqual(answered["edges"], [])
        self.assertEqual(answered["metrics"]["disagree"]["denominator"], 0)
        for lang, suffix, _ in LANGUAGES:
            lib.use(lang)
            text = study.page(a)[1]
            self.assertIn(lib.tr("无样本", "No sample"), text)
            self.assertNotIn("0 / 0", text)
            self.assertNotIn(f"/imported{suffix}", text)
            self.assertIn(f"](../../problems/optics/pages/answer{suffix})", study.page(no_checks)[1])


class Profiles(ResearchGraph):
    def test_directory_and_two_way_feedback_link_both_records_and_counterpart(self):
        self.add("ask", "Ann", question=True)
        self.add("answer", "Bob", parent="ask", about="ask", result="holds")
        self.add("base", "ANN", title_zh="原稿")
        self.add("extension", "Bob", parent="base", uses="[base]")
        self.add("review", "Ann", about="extension", parent="base", result="partly")
        a = self.activity()
        for lang, suffix, other in LANGUAGES:
            lib.use(lang)
            pages = dict(profiles.pages(a))
            directory = pages["community/pages/people" + suffix]
            self.assertEqual(directory.count(f"[Ann](../../people/ann{suffix})"), 1)
            ann, bob = pages["people/ann" + suffix], pages["people/bob" + suffix]
            self.assertIn(f"](ann{other})", ann)
            self.assertIn(f"](../community/pages/people{suffix})", ann)
            helped = lib.tr("我帮到了谁", "How I helped others")
            ann_in, ann_out = ann.split(helped + " (1)")
            bob_in, bob_out = bob.split(helped + " (2)")
            self.assertIn(lib.tr("别人如何回应我的工作", "How others responded to my work") + " (2)", ann_in)

            def row(peer, source, relation, target):
                path = "../problems/optics/pages/"
                label = lib.tr("原稿", "base") if target == "base" else target
                return (f"]({peer}{suffix}) | [{source}]({path}{source}{suffix}) | {relation} | "
                        f"[{label}]({path}{target}{suffix})")

            for text, peer in ((ann_in, "bob"), (bob_out, "ann")):
                self.assertIn(row(peer, "answer", lib.tr("提交解答", "proposed answer"), "ask"), text)
                self.assertIn(row(peer, "extension", lib.tr("接续、引用", "follow-up, citation"), "base"), text)
            for text, peer in ((ann_out, "bob"), (bob_in, "ann")):
                kind = lib.tr("验证 (部分一致)", "verification (results partly agree)")
                self.assertIn(row(peer, "review", kind, "extension"), text)

    def test_imports_belong_to_author_with_catalog_topic_and_real_record_path(self):
        self.paper()
        pages = dict(profiles.pages(self.activity()))
        self.assertNotIn("people/group.md", pages)
        for login, xid in (("ann", "paper"), ("bob", "review")):
            work = pages[f"people/{login}.md"].split("## How others")[0]
            self.assertIn("](../problems/paper-check/README.md) · 1 record", work)
            self.assertIn(f"](../problems/pool/pages/{xid}.md)", work)
            self.assertEqual(work.count("/pool/pages/"), 1)

    def test_current_work_is_separate_from_credits_versions_and_hidden_records(self):
        self.add("engineering", "owner", "engineering")
        self.add("packet", "Ann", "engineering")
        self.add("old", "Ann")
        self.add("latest", "ANN", about="old", result="replaces")
        self.add("secret", "Ann", hidden="隐私", title="Private material")
        self.add("withdrawn", "Ghost", hidden="隐私", uses="[latest]")
        stats = dict(commits=3, added=8, deleted=1, files=2, text_lines=7)
        with patch.object(credits, "CREDITS", {"people": {"Ann": stats}, "records": {}}):
            pages = dict(profiles.pages(self.activity()))
        self.assertNotIn("ghost.md", pages["community/pages/people.md"])
        work, history = pages["people/ann.md"].split("## Original project contributions")
        self.assertIn("](../problems/optics/pages/latest.md)", work)
        self.assertNotIn("/old.md", work)
        self.assertNotIn("/packet.md", work)
        self.assertIn("3 credited commits", history)
        self.assertIn("](../archive/pages/packet.md)", history)
        self.assertEqual(history.count("## Authored records"), 1)
        self.assertIn("](../problems/optics/pages/old.md) (superseded by an updated version)", history)
        self.assertIn("Hidden record", history)
        for private in ("Private material", "/secret.md", "/withdrawn.md"):
            self.assertNotIn(private, "\n".join(pages.values()))

    def test_recent_work_and_feedback_show_five_newest_but_count_all(self):
        self.add("base", "Ann")
        for i in range(6):
            self.add(f"cite{i}", "Bob", uses="[base]")
        pages = dict(profiles.pages(self.activity()))
        recent = pages["people/bob.md"].split("## How others")[0]
        self.assertIn("6 records", recent)
        feedback = pages["people/ann.md"].split("## Authored records")[0]
        self.assertIn("How others responded to my work (6)", feedback)
        for text in (recent, feedback):
            self.assertEqual(re.findall(r"/pages/cite(\d+)\.md", text), list("54321"))

    def test_untrusted_names_and_titles_are_plain_text(self):
        self.add("base", "@Ann|", title="Base <b> A|B [click](https://example.org) @reader")
        self.add("review", "Bob", about="base", result="fails")
        a = self.activity()
        text = "\n".join([study.page(a)[1], *dict(profiles.pages(a)).values()])
        self.assertIn("Base", text)
        for unsafe in ("@Ann", "Ann|", "<b>", "A|B", "[click](", "https://example.org", "@reader"):
            self.assertNotIn(unsafe, text)
