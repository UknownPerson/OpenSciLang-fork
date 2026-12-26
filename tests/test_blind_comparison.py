"""Synthetic blind readings only. 仅使用合成盲读数据。"""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "problems/paper-check/tools"))
from comparison import compare  # noqa: E402


def reply(reader, outcome="answered", **fields):
    fields.setdefault("text", "Private answer " + reader)
    return dict(reader=reader, outcome=outcome, model="Private model", **fields)


class BlindComparison(unittest.TestCase):
    def test_anonymous_groups_and_denominators(self):
        rows = [
            reply("C", conclusion="反例", method="私有方法", minutes=7),
            reply("A", conclusion=" 同意 ", method="私有方法", minutes=4, text="private\n  text"),
            reply("E", conclusion="  ", method="other", minutes=None),
            reply("B", conclusion="同意", text="private text "),
            reply("D", conclusion="同意", method="Other", session="private session"),
        ]
        original = deepcopy(rows)
        report = compare(rows)
        self.assertEqual(rows, original)
        self.assertEqual(report, compare(rows[::-1]))
        self.assertEqual(json.loads(json.dumps(report)), {
            "total": 5,
            "outcomes": {"answered": 5, "inconclusive": 0, "unavailable": 0, "error": 0},
            "conclusions": {"classified": 4, "unclassified": ["E"], "groups": [["A", "B", "D"], ["C"]],
                            "majority": ["A", "B", "D"], "minority": ["C"], "unanimous": False},
            "methods": {"classified": 4, "unclassified": ["B"], "groups": [["A", "C"], ["D"], ["E"]]},
            "duplicate_texts": [["A", "B"]],
            "minutes": {"reported": 2, "missing": 3, "total": 11},
        })

    def test_failures_contribute_to_time_and_outcomes_but_not_conclusions(self):
        rows = [reply(reader, outcome, conclusion="same", method="same", minutes=6, text="same")
                for reader, outcome in zip("ABCDE", ("answered", "answered", "inconclusive", "error", "unavailable"))]
        report = compare(rows)
        self.assertEqual(report["outcomes"], dict(answered=2, inconclusive=1, unavailable=1, error=1))
        self.assertEqual(report["conclusions"], dict(classified=2, unclassified=[], groups=[["A", "B"]],
                                                      majority=[], minority=[], unanimous=False))
        self.assertEqual(report["methods"]["groups"], [["A", "B"]])
        self.assertEqual(report["duplicate_texts"], [["A", "B"]])
        self.assertEqual(report["minutes"], dict(reported=5, missing=0, total=30))

    def test_legacy_and_no_answers(self):
        for outcome, missing in (("answered", ["A", "B"]), ("error", [])):
            with self.subTest(outcome=outcome):
                report = compare([reply("A", outcome), reply("B", outcome)])
                for field in ("conclusions", "methods"):
                    self.assertEqual(report[field]["classified"], 0)
                    self.assertEqual(report[field]["unclassified"], missing)
                    self.assertEqual(report[field]["groups"], [])
                self.assertFalse(report["conclusions"]["unanimous"])
                self.assertEqual(report["minutes"], dict(reported=0, missing=2, total=None))

    def test_ties_plurality_and_single_reader_have_no_majority(self):
        for labels in ("x", "xy", "xxyy", "xxyz", "xxyzq", "xx  "):
            with self.subTest(labels=labels):
                rows = [reply(reader, conclusion=label) for reader, label in zip("ABCDE", labels)]
                result = compare(rows)["conclusions"]
                self.assertEqual(result["majority"], [])
                self.assertEqual(result["minority"], [])
                self.assertFalse(result["unanimous"])

    def test_unanimity_requires_all_readers(self):
        pair = [reply("A", conclusion="x"), reply("B", conclusion="x")]
        self.assertTrue(compare(pair)["conclusions"]["unanimous"])
        for extra in (reply("C"), reply("C", "error", conclusion="x")):
            result = compare(pair + [extra])["conclusions"]
            self.assertFalse(result["unanimous"])
            self.assertEqual(result["majority"], ["A", "B"])
            self.assertEqual(result["minority"], [])

    def test_invalid_inputs(self):
        for rows in ([], [reply("private name")], [reply("A"), reply("A")], [reply("A", "unknown")]):
            with self.assertRaises(ValueError):
                compare(rows)
        for value in (0, -1, True, 1.5, "6"):
            with self.assertRaises(ValueError):
                compare([reply("A", minutes=value)])
