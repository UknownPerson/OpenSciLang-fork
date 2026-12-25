"""只用内置测试数据检查 claim.json 表达式。"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import formulae as f  # noqa: E402


class Numbers(unittest.TestCase):
    def test_exact(self):
        for value, want in [(0, 0), (-12, -12), ("+32", 32), ("-10/15", Fraction(-2, 3)),
                            ("0.1000", Fraction(1, 10)), ("-.125", Fraction(-1, 8))]:
            with self.subTest(value=value):
                got = f.number(value)
                self.assertIs(type(got), Fraction)
                self.assertEqual(got, want)

    def test_invalid(self):
        for value in [True, False, 0.1, 1.0, None, [], {}, "", ".", "1/0", "1/-2", "1.2/3",
                      "1 2", " 1", "1\n", "１", "1_000", "1e999999999", "NaN", "Infinity"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                f.number(value)

    def test_limits(self):
        limit = (1 << f.MAX_BITS) - 1
        self.assertEqual(f.number(-limit), -limit)
        self.assertEqual(f.number(f"1/{limit}"), Fraction(1, limit))
        self.assertEqual(f.number("0" * f.MAX_NUMBER), 0)
        for value in [limit + 1, str(-limit - 1), f"1/{limit + 1}", "0" * (f.MAX_NUMBER + 1)]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                f.number(value)


class Formulae(unittest.TestCase):
    def calc(self, text, **inputs):
        return f.evaluate(f.parse(text, inputs.keys()), inputs)

    def test_arithmetic(self):
        expr = f.parse("max(-x, min(+x, 2, 3)) + abs(x - 1) * 3 / 2", {"x": {}})
        for x, want in [(Fraction(-1, 2), Fraction(11, 4)), (Fraction(3), 5)]:
            got = f.evaluate(expr, {"x": x})
            self.assertIs(type(got), Fraction)
            self.assertEqual(got, want)
        self.assertEqual(self.calc("1 / 2 / 3"), Fraction(1, 6))

    def test_decimal_source_precision(self):
        self.assertIs(self.calc("0.1 + .2 == 3/10"), True)
        self.assertEqual(self.calc("  1.00000000000000000001 - 1 "), Fraction(1, 10**20))
        self.assertIs(self.calc("x1a < 1.0 and .5 <= x1a", x1a=Fraction(1, 2)), True)

    def test_booleans_and_comparisons(self):
        expr = "not (x < 0 or x >= 2) and 0 <= x < 2 != 1 == 1 > 0"
        for x, want in [(-1, False), (0, True), (1, True), (2, False)]:
            self.assertIs(self.calc(expr, x=Fraction(x)), want)
        self.assertIs(self.calc("True or False and False"), True)
        self.assertIs(self.calc("1 < 3 < 2"), False)

    def test_short_circuit(self):
        self.assertIs(self.calc("x != 0 and 1/x > 0", x=Fraction(0)), False)
        self.assertIs(self.calc("x == 0 or 1/x > 0", x=Fraction(0)), True)
        self.assertIs(self.calc("1 > 2 > 1/0"), False)
        for text in ["1/0", "True and 1/(x-x) > 0", "1 < 2 < 1/0"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.calc(text, x=Fraction(1))

    def test_no_implicit_conversions(self):
        for text in ["True + 1", "-False", "abs(True)", "min(0, True)", "x == False",
                     "1 < (x > 2)", "not x", "True or 1", "0 and False"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                f.parse(text, {"x"})

    def test_reject_unsupported_syntax_even_when_unreachable(self):
        for text in ["", " ", "1+", "x\n", "x # note", "x\x00", "ｘ", "y", "None", "...",
                     "1j", "1e10", "0x10", "1_000", "x<1and x>0", "x<0.5or x>1",
                     "x // 2", "x % 2", "x ^ 2", "x << 1",
                     "x is x", "x in (x,)", "x if x else x", "(x := 1)", "x.numerator",
                     "x.__class__", "x[0]", "x()", "(lambda: 1)()", "abs(x)(1)", "__import__(x)",
                     "abs()", "abs(x, x)", "min(x)", "max()", "max(x, *x)", "abs(x=x)",
                     "max(x, x, key=x)", "min(x, (x for x in x))", "True or y > 0",
                     "False and x.real == 0", "1 > 2 > unknown(x)"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                f.parse(text, {"x"})

    def test_argument_errors(self):
        for text, names in [(None, set()), (1, {}), ("x", None), ("x", "xyz")]:
            with self.assertRaises(ValueError):
                f.parse(text, names)
        expr = f.parse("x", {"x"})
        for inputs in [None, {}, {"x": 1}, {"x": "1/2"}, {"x": True}, {"x": 1.0}]:
            with self.assertRaises(ValueError):
                f.evaluate(expr, inputs)
        with self.assertRaises(ValueError):
            f.evaluate("x", {})

    def test_power(self):
        self.assertEqual(self.calc("-2**2"), -4)
        self.assertEqual(self.calc("x**0", x=Fraction(2)), 1)
        self.assertEqual(self.calc(f"(1/2)**{f.MAX_POWER}"), Fraction(1, 2**f.MAX_POWER))
        for exponent in ["x", "True", "2.0", "-1", "1+1", "2**3", str(f.MAX_POWER + 1)]:
            with self.subTest(exponent=exponent), self.assertRaises(ValueError):
                f.parse(f"x**({exponent})", {"x"})

    def test_intermediate_limits(self):
        large = Fraction(1 << (f.MAX_BITS - 1))
        self.assertEqual(self.calc("x/x", x=large), 1)
        for text in ["(x+x)-x", "(-x-x)+x", "x*2/2", "1/x/2*2", "(1/x)**2", "x**8"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.calc(text, x=large)
        with self.assertRaises(ValueError):
            self.calc("x-x", x=large * 2)
        with self.assertRaises(ValueError):
            f.parse("True or 0 < " + str(1 << f.MAX_BITS), {})

    def test_syntax_limits(self):
        for make, limit in [(lambda n: "1".ljust(n), f.MAX_LENGTH),
                            (lambda n: "(" * n + "1" + ")" * n, f.MAX_DEPTH),
                            (lambda n: "-" * (n - 1) + "1", f.MAX_DEPTH),
                            (lambda n: "min(" + ",".join(["1"] * (n - 1)) + ")", f.MAX_NODES)]:
            f.parse(make(limit), {})
            with self.assertRaises(ValueError):
                f.parse(make(limit + 1), {})


if __name__ == "__main__":
    unittest.main()
