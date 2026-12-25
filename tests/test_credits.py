"""Regression tests for contributor credits and offline archive restoration."""
import hashlib
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import restore_legacy as archive


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global credits
        import credits

    def test_source_counts(self):
        data = archive.load()
        self.assertEqual(len(data["files"]), 1965)
        self.assertEqual(sum(len(z["parts"]) > 1 for z in data["files"].values()), 209)
        self.assertEqual(set(credits.CREDITS["people"]),
                         {p for z in data["files"].values() for p in z["parts"]})
        self.assertEqual(data["revision"], credits.CREDITS["revision"])

    def test_editor_credits(self):
        edited = [r for r in credits.CREDITS["records"].values() if r.get("edits")]
        self.assertEqual(len(edited), 68)
        count = 0
        for record in edited:
            seen = set()
            for person, groups in record["edits"].items():
                self.assertNotEqual(person, record["author"])
                for sha, lines in groups.items():
                    self.assertRegex(sha, "^[0-9a-f]{40}$")
                    self.assertFalse(seen.intersection(lines))
                    seen.update(lines)
                    count += len(lines)
        self.assertEqual(count, 377)

    def test_all_joint_references(self):
        groups = [commits for r in credits.CREDITS["records"].values()
                  for commits in r.get("joint", {}).values()]
        self.assertEqual(sum(map(len, groups)), 275)
        self.assertEqual(sum(len(group) > 1 for group in groups), 57)
        for group in groups:
            self.assertEqual(len(group), len(set(group)))
            self.assertEqual(credits.references(group).count("/commit/"), len(group))

    def test_wrong_source_or_hidden(self):
        key, data = next((k, v) for k, v in credits.CREDITS["records"].items() if v.get("edits"))
        fields = {"moved_by": "UknownPerson", "source": "https://example.org", "by": data["author"]}
        item = SimpleNamespace(id=key, hidden=False, get=fields.get)
        self.assertEqual(credits.record_credit(item), [])
        item.hidden = True
        self.assertEqual(credits.record_credit(item), [])

    def test_published_credits(self):
        import lib
        records = {}
        for key, meta in credits.CREDITS["records"].items():
            group = "pool" if key.startswith("legacy-") else "paper-check"
            path = f"problems/{group}/entries/{key}.md"
            record = lib.Entry(path, (archive.ROOT / path).read_text(encoding="utf-8"))
            if record.hidden:
                self.assertFalse(credits.record_credit(record))
                continue
            self.assertEqual(credits.provenance(record), meta, key)
            self.assertTrue(credits.record_credit(record))
            records[key] = record
        if "five-specimen-average" in records:
            self.assertFalse(records["five-specimen-average"].get("moved_by"))

    def test_archived_content_is_separate(self):
        import build
        import lib
        import check
        world = lib.world(archive.ROOT)
        self.assertNotIn("engineering", lib.problems(archive.ROOT))
        item = world.entries["archive-silhouette-my-1"]
        self.assertTrue(lib.archived(item.problem))
        page, body = build.entry_page(world, item)
        self.assertTrue(page.startswith("archive/pages/"))
        self.assertTrue(check.GENERATED.fullmatch(page))
        self.assertIn("../../problems/engineering/files/", body)
        self.assertNotIn("contribute.yml", body)
        self.assertNotIn("problems/engineering/README", build.front(world)[1])
        files = lib.read_files(archive.ROOT)
        name = "problems/engineering/entries/new-work.md"
        added = {name: files[item.path].replace("by: Silhouette-my", "by: demo")}
        errors = check.entries(files, added, "demo")[0]
        self.assertTrue(any("只读" in e or "归档" in e or "read-only" in e for e in errors))

    def test_mixed_file(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "a").write_bytes(b"one\r\nthree")
            (root / "b").write_bytes(b"two\n")
            raw = b"one\r\ntwo\nthree"
            spec = {"runs": [("1", 1), ("2", 1), ("1", 1)], "parts": {"A": "a", "B": "b"},
                    "bytes": len(raw), "git": hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()}
            commits = {"1": ["A"], "2": ["B"]}
            self.assertEqual(archive.reconstruct(root, commits, spec), raw)
            (root / "b").write_bytes(b"bad\n")
            with self.assertRaises(ValueError):
                archive.reconstruct(root, commits, spec)
            (root / "b").write_bytes(b"two\nextra")
            with self.assertRaises(ValueError):
                archive.reconstruct(root, commits, spec)

    def test_unsafe_names(self):
        for name in ["../outside", "foo/../../bad", "C:/outside", "/absolute", "a/.git/hook", "path//file"]:
            with self.assertRaises(ValueError):
                archive.inside(Path.cwd(), name)
