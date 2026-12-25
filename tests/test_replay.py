"""仅用手写的算例测试回放和错误注入。"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import replay  # noqa: E402


def case(name, x, expected=None, kind="example", **options):
    if expected is not None:
        options["expected"] = expected
    return dict(name=name, kind=kind, inputs={"x": x}, **options)


class Replay(unittest.TestCase):
    def check(self, cases, mutations=(), *, expression="x", domain="x >= 0", output="rational", variables=("x",)):
        method = dict(name="test", description="test",
                      variables={name: dict(type="rational", unit="1", description="input") for name in variables},
                      expression=expression, domain=domain, output=dict(type=output, unit="1"))
        doc = dict(method={"ref": "other"})
        if cases:
            doc["cases"] = cases
        if mutations:
            doc["mutations"] = list(mutations)
        report = replay.run(doc, method)
        self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), report)
        return report

    def test_no_cases(self):
        for r in (replay.run({"statement": "a claim"}, None), self.check([])):
            self.assertIs(r["passed"], False)
            self.assertIs(r["baseline_passed"], False)
            self.assertIs(r["controls"], False)
            self.assertEqual((r["cases"], r["mutations"], r["rate"]), ([], [], None))
            self.assertFalse(any(r["summary"].values()))

    def test_auto_mutations_are_local_and_scored(self):
        method = dict(expression="x + 2", domain="x >= 0", output={"type": "rational"}, variables={"x": {}})
        doc = {"cases": [case("pos", 4, 6, "positive"), case("neg", 1, 3, "negative")]}
        original = json.dumps(doc)
        self.assertEqual(replay.run(doc, method)["mutations"], [])
        r = replay.run(doc, method, auto_mutate=True)
        self.assertGreater(r["summary"]["generated"], 0)
        self.assertEqual(r["summary"]["generated"], len(r["mutations"]))
        self.assertTrue(all(m["generated"] and m["expression"] != "x + 2" for m in r["mutations"]))
        self.assertIn("x - 2", [m["expression"] for m in r["mutations"] if m["status"] == "detected"])
        self.assertEqual(json.dumps(doc), original)
        with self.assertRaises(ValueError):
            replay.run({"cases": doc["cases"][:1]}, method, auto_mutate=True)
        doc["cases"][0]["expected"] = 7
        failed = replay.run(doc, method, auto_mutate=True)
        self.assertFalse(failed["passed"])
        self.assertTrue(all(m["status"] == "skipped" for m in failed["mutations"]))

    def test_domain_before_expression(self):
        r = self.check([case("zero", 0, kind="invalid"), case("half", 2, "2/4", "positive"),
                        case("one", 1, 1, "negative")],
                       [dict(name="square", expression="1 / (x * x)")], domain="x > 0", expression="1 / x")
        self.assertTrue(r["passed"])
        self.assertEqual(r["cases"][0], dict(name="zero", kind="invalid", inputs={"x": 0},
                                            expected=None, actual=None, passed=True, error=None))
        self.assertEqual(r["cases"][1]["actual"], "1/2")
        self.assertEqual(r["mutations"][0]["detected_by"], ["half"])

    def test_wrong_domain_or_kind(self):
        for domain, sample in [("x >= 0", case("inside", 0, kind="invalid")),
                               ("x > 0", case("outside", 0, 0)),
                               ("1 / x > 0", case("undefined", 0, kind="invalid")),
                               ("x", case("number", 1, 1))]:
            with self.subTest(domain=domain):
                r = self.check([sample], domain=domain)
                self.assertFalse(r["passed"])
                self.assertIsNone(r["cases"][0]["actual"])
                self.assertTrue(r["cases"][0]["error"])

    def test_only_outside_domain(self):
        r = self.check([case("outside", -1, kind="invalid")], [dict(name="shift", expression="x + 1")])
        self.assertTrue(r["passed"])
        self.assertEqual(r["mutations"][0]["status"], "skipped")
        self.assertIsNone(r["rate"])

    def test_controls_require_disjoint_normalized_inputs(self):
        positive = case("half", "2/4", "1/2", "positive")
        negative = case("one", 1, 1, "negative")
        for cases in ([positive], [negative], [positive, case("example", 1, 1)],
                      [positive, case("same", "0.50", "1/2", "negative")],
                      [positive, negative, case("also-one", "3/3", 1, "positive")]):
            with self.subTest(cases=cases):
                r = self.check(cases)
                self.assertTrue(r["passed"])
                self.assertIs(r["controls"], False)
        self.assertIs(self.check([positive, negative])["controls"], True)

    def test_controls_match_values_by_variable_name(self):
        positive = dict(name="first", kind="positive", inputs={"x": "1/2", "y": 1}, expected="3/2")
        for inputs, distinct in [({"y": "2/2", "x": "0.5"}, False), ({"y": "0.5", "x": 1}, True)]:
            with self.subTest(inputs=inputs):
                negative = dict(name="second", kind="negative", inputs=inputs, expected="3/2")
                r = self.check([positive, negative], expression="x + y", variables=("x", "y"))
                self.assertTrue(r["passed"])
                self.assertIs(r["controls"], distinct)

    def test_boolean_controls_need_both_truth_values_among_controls(self):
        r = self.check([case("one", 1, True, "positive"), case("two", 2, True, "negative"),
                        case("zero", 0, False, "boundary")], expression="x > 0", output="boolean")
        self.assertTrue(r["passed"])
        self.assertIs(r["controls"], False)

    def test_tolerance_around_expected_and_exact_fractions(self):
        r = self.check([case("edge", "0.30", "2/10", "boundary", tolerance="0.1")],
                       [dict(name="lower", expression="x - 1 / 5"),
                        dict(name="above", expression="x + 1 / 100")])
        self.assertTrue(r["passed"])
        row = r["cases"][0]
        self.assertEqual((row["inputs"]["x"], row["expected"], row["actual"], row["tolerance"]),
                         ("3/10", "1/5", "3/10", "1/10"))
        self.assertEqual([m["status"] for m in r["mutations"]], ["survived", "detected"])
        self.assertEqual(r["rate"], "1/2")

    def test_boolean_and_output_types(self):
        r = self.check([case("no", 0, False, "negative"), case("yes", 1, True, "positive")],
                       [dict(name="inverse", expression="x <= 0"), dict(name="numeric", expression="x")],
                       expression="x > 0", output="boolean")
        self.assertTrue(r["passed"])
        self.assertIs(r["controls"], True)
        self.assertIs(r["cases"][0]["actual"], False)
        self.assertEqual(r["mutations"][0]["detected_by"], ["no", "yes"])
        self.assertEqual(r["mutations"][1]["status"], "invalid")
        for expression, output, expected in [("x", "boolean", True), ("x > 0", "rational", 1),
                                             ("x / 2", "integer", 1)]:
            with self.subTest(output=output):
                r = self.check([case("one", 1, expected)], expression=expression, output=output)
                self.assertFalse(r["passed"])
                self.assertTrue(r["cases"][0]["error"])

    def test_survivor_is_not_declared_equivalent(self):
        r = self.check([case("one", 1, 1, "positive"), case("zero", 0, 0, "negative")],
                       [dict(name="square", expression="x * x")])
        self.assertTrue(r["passed"])
        self.assertEqual(r["mutations"][0]["status"], "survived")
        self.assertEqual(r["summary"]["equivalent"], 0)
        self.assertEqual(r["rate"], 0)

    def test_invalid_overrides_earlier_detection(self):
        r = self.check([case("one", 1, 1, "positive"), case("zero", 0, 0, "negative")],
                       [dict(name="broken", expression="2 / x"),
                        dict(name="fraction", expression="x / 2"),
                        dict(name="changed", expression="x + 1"),
                        dict(name="same", expression="x + 0", equivalent="identity")], output="integer")
        self.assertTrue(r["passed"])
        self.assertEqual(r["summary"], dict(detected=1, survived=0, equivalent=1, invalid=2, conflicts=0))
        self.assertEqual(r["rate"], 1)
        self.assertEqual(r["mutations"][0]["detected_by"], [])
        self.assertIn("zero", r["mutations"][0]["error"])
        self.assertEqual(r["mutations"][2]["detected_by"], ["one", "zero"])

    def test_equivalence_compares_actual_even_with_tolerance(self):
        r = self.check([case("zero", 0, 0, "negative"), case("one", 1, 0, "positive", tolerance=1)],
                       [dict(name="constant", expression="0", equivalent="claimed identical")])
        self.assertTrue(r["baseline_passed"])
        self.assertFalse(r["passed"])
        self.assertEqual(r["mutations"][0]["status"], "conflict")
        self.assertEqual(r["mutations"][0]["conflicts"], ["one"])
        self.assertEqual(r["summary"]["conflicts"], 1)
        self.assertIsNone(r["rate"])

    def test_undefined_equivalent_is_itself_a_conflict(self):
        r = self.check([case("zero", 0, 0, "negative"), case("one", 1, 1, "positive")],
                       [dict(name="cancel", expression="x * x / x", equivalent="cancellation")])
        self.assertTrue(r["baseline_passed"])
        self.assertFalse(r["passed"])
        self.assertEqual(r["mutations"][0]["status"], "invalid")
        self.assertEqual(r["mutations"][0]["detected_by"], [])
        self.assertEqual(r["mutations"][0]["conflicts"], ["zero"])
        self.assertIn("zero", r["mutations"][0]["error"])
        self.assertEqual(r["summary"]["invalid"], 1)
        self.assertEqual(r["summary"]["conflicts"], 1)
        self.assertIsNone(r["rate"])

    def test_error_does_not_hide_separate_counterexample(self):
        r = self.check([case("zero", 0, 0, "negative"), case("one", 1, 1, "positive"),
                        case("two", 2, 2), case("three", 3, 3)],
                       [dict(name="broken", expression="2 / (x * (x - 2))", equivalent="claimed identical")])
        self.assertFalse(r["passed"])
        mutation = r["mutations"][0]
        self.assertEqual(mutation["status"], "invalid")
        self.assertEqual(mutation["detected_by"], [])
        self.assertEqual(mutation["conflicts"], ["zero", "one", "two", "three"])
        self.assertIn("zero", mutation["error"])
        self.assertIn("two", mutation["error"])
        self.assertEqual(r["summary"]["conflicts"], 1)

    def test_failed_baseline_suppresses_score_but_checks_equivalence(self):
        r = self.check([case("wrong", 2, 1, "negative"), case("undefined", 0, 1), case("good", 1, 1, "positive")],
                       [dict(name="ordinary", expression="0"),
                        dict(name="false-claim", expression="2 / x", equivalent="claimed identical")],
                       expression="1 / x")
        self.assertFalse(r["passed"])
        self.assertEqual([c["passed"] for c in r["cases"]], [False, False, True])
        self.assertEqual(r["cases"][0]["actual"], "1/2")
        self.assertTrue(r["cases"][1]["error"])
        self.assertEqual([m["status"] for m in r["mutations"]], ["skipped", "conflict"])
        self.assertEqual(r["mutations"][1]["conflicts"], ["wrong", "good"])
        self.assertEqual(r["summary"]["conflicts"], 1)
        self.assertEqual(r["summary"]["detected"] + r["summary"]["survived"], 0)
        self.assertIsNone(r["rate"])


if __name__ == "__main__":
    unittest.main()
