"""Private subscriptions against small, successive versions of the same World."""
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


def setUpModule():
    # test_flow selects its own lib during discovery.
    global lib, Catalog, Activity, Watch
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
    try:
        import lib
        from discovery.catalog import Catalog
        from community.activity import Activity
        from community.watch import Watch
    finally:
        sys.path.pop(0)


def record(xid, topic="lab", parent=None, question=False, title=None, **fields):
    head = {"by": "Ada", "at": "20260101-120000", "from": "" if xid == topic else parent or topic, **fields}
    meta = "\n".join(f"{key}: {value}" for key, value in head.items())
    body = "## Open problems\nWhy?" if question or xid == topic else "## Evidence\nSample"
    return f"problems/{topic}/entries/{xid}.md", f"---\n{meta}\n---\n# {title or xid}\n{body}"


def activity(*rows):
    return Activity(Catalog(lib.World(dict([record("lab"), *rows])), notes={}))


class CommunityWatch(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.path = self.root / ".cache/community/following.json"
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        lib.use("en")

    def watch(self, *rows):
        return Watch(activity(*rows), self.path)

    def test_default_location_is_per_checkout_and_reads_create_nothing(self):
        a = activity(record("study"))
        with patch.object(lib, "ROOT", self.root):
            w = Watch(a)
            self.assertEqual(w.following(), [])
            self.assertEqual(w.updates(), [])
            self.assertFalse(self.path.parents[1].exists())
            self.assertEqual(w.follow(" @ADA "), {"target": "@ada", "changed": True})
            self.assertTrue(self.path.is_file())
            self.assertFalse(Watch(a).follow("@Ada")["changed"])
            self.assertEqual(len(w.following()), 1)
            if os.name == "posix":
                self.assertEqual(self.path.stat().st_mode & 0o077, 0)
        with patch.object(lib, "ROOT", self.root / "other"):
            self.assertEqual(Watch(a).following(), [])

    def test_each_follow_has_its_own_snapshot_and_only_mark_read_advances_it(self):
        base = [record("study"), record("prior", parent="study")]
        self.watch(*base).follow("study")
        extra = record("early", parent="prior", at="20250101-000000")
        w = self.watch(*base, extra)
        w.follow("lab")
        self.assertFalse(w.follow("study")["changed"])
        before = self.path.read_bytes()
        with patch("os.replace", side_effect=AssertionError("unexpected write")):
            rows = w.updates()
            self.assertEqual(self.watch(*base, extra).updates(), rows)
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual([(r["target"], r["id"], r["kind"]) for r in rows], [("study", "early", "follow")])
        self.assertEqual(w.updates(mark_read=True), rows)
        self.assertEqual(w.updates(), [])
        self.assertEqual(self.watch(*base, extra, record("later")).updates()[0]["target"], "lab")

    def test_cross_topic_citation_valid_replies_and_language_independent_status(self):
        base = [record("study"), record("other", "other")]
        self.watch(*base).follow("study")
        lib.use("zh")
        self.assertEqual(self.watch(*base).updates(), [])
        w = self.watch(*base, record("cite", "other", uses="[study]", by="Bob"),
                       record("self", about="study", result="holds", by="ADA"),
                       record("void", about="study", result="holds", by="Cat"),
                       record("refute", about="void", result="fails", by="Dan"),
                       record("check", about="study", result="partly", by="Bob"),
                       record("hidden", hidden="隐私", uses="[study]"))
        rows = w.updates()
        self.assertCountEqual([(r["id"], r["kind"]) for r in rows],
                              [("cite", "cite"), ("check", "verify"), ("study", "status")])
        change = next(r for r in rows if r["kind"] == "status")
        self.assertEqual((change["previous"], change["status"]), (lib.UNVERIFIED, "已验证，结论有分歧"))
        lib.use("en")
        self.assertEqual(next(r for r in w.updates(True) if r["kind"] == "status")["previous"],
                         "not verified by others")
        lib.use("zh")
        self.assertEqual(w.updates(), [])

    def test_solution_then_verification_changes_question_status(self):
        ask = record("ask", question=True)
        answer = record("answer", parent="ask", about="ask", result="holds")
        self.watch(ask).follow("ask")
        rows = self.watch(ask, answer).updates(True)
        self.assertCountEqual([r["kind"] for r in rows], ["solve", "status"])
        rows = self.watch(ask, answer, record("proof", parent="ask", about="answer", result="holds", by="Bob")).updates()
        self.assertIn(("ask", "status", "solved"), [(r["id"], r["kind"], r["status"]) for r in rows])

    def test_overturned_verification_changes_dependent_status_without_a_new_direct_edge(self):
        base = [record("source"), record("study", uses="[source]"),
                record("review", by="Bob", about="source", result="fails")]
        self.watch(*base).follow("study")
        w = self.watch(*base, record("recheck", by="Cat", about="review", result="fails"))
        rows = w.updates(True)
        self.assertEqual([(r["id"], r["kind"]) for r in rows], [("study", "status")])
        self.assertIn("evidence needs review", rows[0]["previous"])
        self.assertEqual(rows[0]["status"], "not verified by others")
        self.assertEqual(w.updates(), [])

    def test_replacement_follows_authorized_latest_version(self):
        base = [record("study", handover="[Bob]")]
        self.watch(*base).follow("study")
        base.append(record("invalid", about="study", result="replaces", by="Cat"))
        self.assertEqual(self.watch(*base).updates(), [])
        base.append(record("second", about="study", result="replaces", by="Bob"))
        rows = self.watch(*base).updates(True)
        self.assertIn(("second", "replace"), [(r["id"], r["kind"]) for r in rows])
        base.append(record("third", about="second", result="replaces", by="Bob"))
        w = self.watch(*base, record("child", parent="third"))
        self.assertEqual(w.following()[0]["title"], "third")
        self.assertCountEqual([(r["id"], r["kind"]) for r in w.updates()], [("third", "replace"), ("child", "follow")])

    def test_topic_import_and_account_publications_use_current_public_data(self):
        base = [record("paper-check", "paper-check"), record("pool", "pool", pool="yes"), record("study")]
        w = self.watch(*base)
        w.follow("paper-check")
        w.follow("@Ada")
        w = self.watch(*base, record("imported", "pool", paper="Study | https://doi.org/10.1234/example",
                                     by="ADA", title="[title](url) <b> @someone"),
                       record("secret", by="Ada", hidden="隐私"), record("archive", "engineering"))
        rows = w.updates()
        self.assertCountEqual([(r["target"], r["kind"]) for r in rows], [("paper-check", "follow"), ("@ada", "publish")])
        self.assertTrue(all(r["id"] == "imported" and "<" not in r["title"] and "@" not in r["title"] for r in rows))
        json.dumps(rows)

    def test_unavailable_targets_can_be_removed_without_leaking_previous_text(self):
        w = self.watch(record("study", title="private title"))
        w.follow("study")
        w.follow("@ada")
        self.assertNotIn("private title", self.path.read_text(encoding="utf-8"))
        w = self.watch(record("study", hidden="隐私", title="private title"), record("archive", "engineering"),
                       record("pool", "pool", pool="yes"))
        self.assertFalse(any(r["available"] for r in w.following()))
        self.assertNotIn("private title", json.dumps([w.updates(), w.following()]))
        self.assertEqual([(r["kind"], r["by"], r["status"]) for r in w.updates(True)], [("status", "", "hidden")])
        self.assertEqual(w.updates(), [])
        for target in ("study", "archive", "pool", "missing", "@bogus", "../lab", "@"):
            with self.subTest(target=target), self.assertRaises(ValueError):
                w.follow(target)
        self.assertTrue(w.unfollow("@ADA")["changed"])
        self.assertTrue(self.watch().unfollow("study")["changed"])
        self.assertFalse(w.unfollow("study")["changed"])
        self.assertEqual(w.following(), [])

    def test_corrupt_or_future_state_is_never_overwritten(self):
        w = self.watch(record("study"))
        self.path.parent.mkdir(parents=True)
        for bad in (b"\xff", b"{", b"[]", b'{"version":2,"following":{}}',
                    b'{"version":1,"following":{},"following":{}}', b'{"version":1,"following":{"lab":{}}}',
                    b'{"version":1,"following":{"lab":{"study":["status",1]}}}'):
            with self.subTest(bad=bad):
                self.path.write_bytes(bad)
                for action in (lambda: w.follow("study"), lambda: w.unfollow("lab"), lambda: w.updates(True), w.following):
                    with self.assertRaises(ValueError):
                        action()
                self.assertEqual(self.path.read_bytes(), bad)

    def test_failed_atomic_save_leaves_cursor_and_no_temporary_files(self):
        self.watch().follow("lab")
        before = self.path.read_bytes()
        w = self.watch(record("study"))
        for operation in ("os.fsync", "os.replace"):
            with patch(operation, side_effect=OSError), self.assertRaises(OSError):
                w.updates(True)
            self.assertEqual(self.path.read_bytes(), before)
            self.assertEqual(list(self.path.parent.iterdir()), [self.path])
            self.assertTrue(w.updates())

    def test_external_damage_during_save_is_preserved(self):
        w = self.watch(record("study"))
        w.follow("lab")
        with patch("os.fsync", side_effect=lambda fd: self.path.write_bytes(b"damaged")):
            with self.assertRaises(ValueError):
                w.follow("study")
        self.assertEqual(self.path.read_bytes(), b"damaged")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_concurrent_writer_cannot_replace_snapshot(self):
        w = self.watch(record("study"))
        w.follow("lab")
        self.path.with_suffix(".lock").mkdir()
        with self.assertRaises(ValueError):
            w.follow("study")
        self.assertEqual([row["target"] for row in w.following()], ["lab"])

    def test_invalidated_check_and_updated_solution(self):
        checks = [record("base"), record("one", by="Bob", about="base", result="holds"),
                  record("two", by="Chen", about="base", result="holds")]
        self.watch(*checks).follow("base")
        w = self.watch(*checks, record("objection", by="Dana", about="one", result="fails"))
        self.assertEqual([(r["id"], r["kind"]) for r in w.updates(True)], [("one", "invalidated")])
        self.assertFalse(w.updates())
        answers = [record("ask", question=True), record("answer", by="Bob", about="ask", result="holds")]
        self.watch(*answers).follow("ask")
        w = self.watch(*answers, record("revision", by="Bob", about="answer", result="replaces"))
        self.assertIn(("revision", "solve"), [(r["id"], r["kind"]) for r in w.updates()])

    def test_hiding_original_cannot_turn_check_into_solution(self):
        check = record("check", by="Bob", about="study", result="holds")
        self.watch(record("study"), check).follow("lab")
        changed = self.watch(record("study", hidden="隐私"), check)
        self.assertNotIn("solve", [r["kind"] for r in changed.updates()])

    def test_links_in_directory_or_file_are_refused_even_before_creation(self):
        w = self.watch()
        for part in (self.path.parents[1], self.path.parent, self.path):
            outside = self.root / ("outside-" + part.name)
            directory = part != self.path
            if directory:
                outside.mkdir()
            part.parent.mkdir(parents=True, exist_ok=True)
            try:
                part.symlink_to(outside, target_is_directory=directory)
            except (NotImplementedError, OSError) as error:
                self.skipTest(str(error))
            try:
                with self.assertRaises(ValueError):
                    w.follow("lab")
                with self.assertRaises(ValueError):
                    w.following()
                self.assertFalse(list(outside.iterdir()) if directory else outside.exists())
            finally:
                part.unlink()

    def test_hard_linked_file_is_not_read_or_replaced(self):
        self.watch().follow("lab")
        try:
            os.link(self.path, self.root / "other")
        except PermissionError:
            # Windows sandboxes can forbid creating hard links even within the temp directory.
            lstat = Path.lstat
            linked = SimpleNamespace(st_mode=self.path.stat().st_mode, st_nlink=2)
            mock = patch.object(Path, "lstat", lambda p: linked if p == self.path else lstat(p))
            mock.start()
            self.addCleanup(mock.stop)
        with self.assertRaises(ValueError):
            self.watch().following()
        with self.assertRaises(ValueError):
            self.watch().unfollow("lab")
