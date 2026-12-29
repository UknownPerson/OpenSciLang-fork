"""Offline checks for the candidate data and its opt-in discovery index."""
import json
import sys
import unittest
from argparse import Namespace
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "topic-bank"
INDEX = BANK / "index.json"
# Rows in the two guides, in beginner / intermediate / hard order.
TOTALS = {"asteroid": (5, 9, 5), "storm-surge": (6, 11, 2), "tectonics": (13, 12, 1)}
LEVELS = ("入门", "中等", "困难")


class TopicBankTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.domains = {p.stem: json.loads(p.read_text(encoding="utf-8"))
                       for p in (BANK / "by-domain").glob("*.json")}
        cls.index = json.loads(INDEX.read_text(encoding="utf-8"))

    def test_snapshot(self):
        self.assertEqual(self.domains.keys(), TOTALS.keys())
        seen = set()
        for key, domain in self.domains.items():
            self.assertEqual(domain["domain_key"], key)
            rows = domain["topics"]
            self.assertEqual(domain["count"], len(rows), key)
            counts = Counter(row["difficulty"] for row in rows)
            self.assertEqual(counts, Counter(dict(zip(LEVELS, TOTALS[key]))), key)
            for row in rows:
                tid = row["id"]
                self.assertRegex(tid, r"^osl-[0-9a-f]{12}$")
                self.assertNotIn(tid, seen)
                seen.add(tid)
                self.assertEqual((row["domain_key"], row["domain"]), (key, domain["domain"]), tid)
                for field in ("name_zh", "one_line", "anchor", "data", "verify", "deliverable",
                              "risk", "checked", "heat", "value"):
                    self.assertTrue(row[field].strip(), (tid, field))
        self.assertEqual(len(seen), 64)

    def test_source_links(self):
        self.assertEqual(Counter(r["domain_key"] for r in self.index), {k: 2 for k in TOTALS})
        self.assertEqual(len({r["topic_id"] for r in self.index}), len(self.index))
        for item in self.index:
            rows = self.domains[item["domain_key"]]["topics"]
            titles = {r["id"]: r["name_zh"] for r in rows}
            self.assertEqual(item["title"].split(" / ")[0], titles[item["topic_id"]])
            self.assertTrue(item["observation"].strip())
            url = urlsplit(item["url"])
            self.assertEqual(url.scheme, "https")
            self.assertTrue(url.hostname)

    def test_explore_reads_each_card_without_truncation(self):
        with patch.object(sys, "path", [str(ROOT / "tools"), *sys.path]):
            from community import frontier
        args = Namespace(lang=None, question=None, compare=None, limit=6, seed="17", sources=INDEX)
        cards = frontier.explore(args, None)["materials"]
        expected = [{k: row[k] for k in ("title", "url", "observation")} for row in self.index]
        self.assertCountEqual(cards, expected)


if __name__ == "__main__":
    unittest.main()
