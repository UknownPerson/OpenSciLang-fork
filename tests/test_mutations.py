"""自动注入只改一个运算符，不改方法和手工变体。"""
import sys
import unittest
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import formulae  # noqa: E402
import mutations  # noqa: E402


def method(text):
    return dict(expression=text, variables={"x": {}})


class Mutations(unittest.TestCase):
    def expressions(self, text, existing=()):
        rows = mutations.generate(method(text), existing)
        expressions = [row["expression"] for row in rows]
        parsed = {formulae.parse(expr, {"x"}) for expr in expressions}
        self.assertEqual(len(parsed), len(rows))
        self.assertNotIn(formulae.parse(text, {"x"}), parsed)
        return expressions

    def test_precision_and_power(self):
        decimal = "1.0000000000000000000100"
        text = f"  x**2\t+ {decimal}*x/2  "
        self.assertEqual(self.expressions(text), [
            f"  x**2\t- {decimal}*x/2  ",
            f"  x**2\t+ {decimal}/x/2  ",
            f"  x**2\t+ {decimal}*x*2  ",
        ])
        manual = [dict(name="near", expression="x**2 - 1.0*x/2")]
        self.assertEqual(len(self.expressions(text, manual)), 3)

    def test_signs(self):
        self.assertEqual(self.expressions("-x-+2"), ["+x-+2", "-x++2", "-x--2"])

    def test_chained_boundaries(self):
        self.assertEqual(self.expressions("0<=x<1"), ["0<x<1", "0<=x<=1"])
        self.assertEqual(self.expressions("1>x>=0"), ["1>=x>=0", "1>x>0"])

    def test_logic(self):
        self.assertEqual(self.expressions("x==0 or x!=1 and not False"), [
            "x!=0 or x!=1 and not False",
            "x==0 and x!=1 and not False",
            "x==0 or x==1 and not False",
            "x==0 or x!=1 or not False",
        ])

    def test_skip_overlong_candidate_and_continue(self):
        text = "x<" + " " * (formulae.MAX_LENGTH - 5) + "x+1"
        self.assertEqual(self.expressions(text), [text.replace("+", "-")])

    def test_manual_names_and_parsed_duplicates(self):
        source = method("x + .500 - 2 * x")
        manual = [dict(name="auto-1", expression="((x-0.5) - 2*x)"),
                  dict(name="auto-3", expression="x", equivalent="manual note")]
        before = deepcopy((source, manual))
        self.assertEqual(mutations.generate(source, manual), [
            dict(name="auto-2", expression="x + .500 + 2 * x"),
            dict(name="auto-4", expression="x + .500 - 2 / x"),
        ])
        self.assertEqual((source, manual), before)

    def test_deterministic_limit_including_manual_entries(self):
        source = method("+".join(["x"] * 22))
        rows = mutations.generate(source)
        self.assertEqual(rows, mutations.generate(source))
        self.assertEqual(len(rows), 16)
        self.assertEqual(len({row["name"] for row in rows}), 16)
        self.assertEqual(len({row["expression"] for row in rows}), 16)
        self.assertEqual(mutations.generate(source, rows[:15]), rows[15:])
        self.assertEqual(mutations.generate(source, rows), [])
        manual = [dict(name=str(i), expression="x") for i in range(15)]
        self.assertEqual(mutations.generate(source, manual), rows[:1])

    def test_no_candidates(self):
        for text in ("x", "x**2", "not True", "max(abs(x), .123)"):
            with self.subTest(text=text):
                self.assertEqual(self.expressions(text), [])
        self.assertEqual(self.expressions("x+1", (dict(name="sub", expression="x - 1.0"),)), [])

    def test_invalid_method(self):
        for source in (None, {}, method(None), method("y+1"), method("x**9"), method("x // 2"),
                       method("__import__(x)"), dict(expression="x", variables="x")):
            with self.subTest(source=source), self.assertRaises(ValueError):
                mutations.generate(source)

    def test_invalid_existing(self):
        for manual in (None, {}, "x", [None], [{}], [dict(name="a", expression="x +")]):
            with self.subTest(manual=manual), self.assertRaises(ValueError):
                mutations.generate(method("x+1"), manual)
