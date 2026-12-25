"""Unit-scale regressions from UknownPerson's OpenSciLang work (Apache-2.0).

See docs/science/units.md for source paths and revision.
"""
import json
import unittest
from fractions import Fraction

from tools.science.units import EXAMPLE, run


def convert(value, source, target):
    return run({"value": value, "from": source, "to": target})["value"]


class UnitTests(unittest.TestCase):
    def test_example_and_json(self):
        data = json.loads(json.dumps(EXAMPLE))
        result = run(data)
        self.assertEqual(data, EXAMPLE)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), {
            "value": "2500", "unit": "J/m^2", "factor": "1000",
            "dimension": {"kg": 1, "s": -2},
        })

    def test_archived_scales(self):
        # cSt supplies kinematic viscosity. Dynamic viscosity also needs density.
        self.assertEqual(convert("26.192", "cSt", "mm^2/s"), "3274/125")
        product = Fraction("843.6") * Fraction("26.192")
        actual = convert(str(product), "kg*cSt/m^3", "Pa*s")
        self.assertEqual(Fraction(actual), Fraction(".0220955712"))
        self.assertEqual(convert(1, "mW/(mm*µK)", "W/(m*K)"), "1000000")
        self.assertEqual(convert(1, "mV/(K*mΩ)", "A/K"), "1")
        self.assertEqual(convert(1, "mW/K", "W/deltaC"), "1/1000")

    def test_dimensions(self):
        for left, right in [("Hz", "1/s"), ("N", "kg·m·s^-2"), ("MPa", "N/mm^2"),
                            ("V", "J/(s*A)"), ("Ohm", "V/A"), ("J/(kg*K)", "m^2/(s^2*K)")]:
            with self.subTest(left=left):
                self.assertTrue(run({"check": [left, right]})["compatible"])
                self.assertEqual(convert(1, left, right), "1")
        self.assertEqual(run({"check": ["m", "s"]}),
                         {"compatible": False, "dimensions": [{"m": 1}, {"s": 1}]})
        for a, b in [("cSt", "Pa*s"), ("m", "m^2"), ("mg", "mL"), ("ms", "m*s"),
                     ("mol", "cd"), ("1", "K")]:
            with self.subTest(a=a), self.assertRaises(ValueError):
                convert(0, a, b)

    def test_exact_scale_and_inverse(self):
        for source, target, expected in [
            ("km/h", "m/s", "5/18"), ("mL", "cm^3", "1"), ("g/cm^3", "kg/m^3", "1000"),
            ("mm^-2", "m^-2", "1000000"), ("atm", "bar", "4053/4000"), ("d", "min", "1440"),
            ("mm/m", "%", "1/10"), ("μm", "nm", "1000"), ("GPa", "kPa", "1000000"),
        ]:
            with self.subTest(source=source):
                self.assertEqual(convert(1, source, target), expected)
                self.assertEqual(convert(expected, target, source), "1")
        self.assertEqual(run({"check": ["m/m", "1"]})["dimensions"], [{}, {}])
        self.assertEqual(convert("+.1234567890123456789E1", "m", "m"),
                         "1234567890123456789/1000000000000000000")

    def test_intervals_without_offset(self):
        self.assertEqual(convert(0, "deltaC", "deltaF"), "0")
        self.assertEqual(convert("-1.8", "deltaF", "deltaK"), "-1")
        self.assertEqual(convert("1", "deltaF", "K"), "5/9")
        self.assertEqual(convert(5, "W/deltaF", "W/K"), "9")
        self.assertEqual(convert(1, "deltaC/min", "deltaF/h"), "108")

    def test_reject_ambiguous_or_malformed_units(self):
        for unit in [None, [], 1, "", " m", "m s", "m/s/s", "W/m*K", "W/m·K", "W/(m/K)",
                     "m/", "m/()", "m/(s", "m**2", "m²", "m^0", "m^1.5", "m^+2", "m^01",
                     "mkg", "kkm", "kmin", "C", "F", "°C", "°F", "degC", "degF/s", "K/°C",
                     "m^13", "m^-13", "m^9*s^8", "m^999999999", "m" * 97, "m\n", "m^２"]:
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                run({"check": [unit, unit]})

    def test_bounded_numbers(self):
        self.assertEqual(convert("1e-100", "m", "m"), "1/1" + "0" * 100)
        self.assertEqual(convert(10**64 - 1, "m", "m"), "9" * 64)
        for value in [None, True, {}, [], 0.5, float("nan"), float("inf"), "", "NaN",
                      "-Infinity", "1/0", " 1", "1,000", "1_000", "９", "1e-101", "1e999999999",
                      "9" * 65, 10**64, -(10**64)]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                convert(value, "m", "m")

    def test_strict_request(self):
        for data in [None, [], {}, {"check": "ms"}, {"check": ["m"]}, {"check": ["m"] * 3},
                     {"from": "m", "to": "m"}, dict(EXAMPLE, check=["m", "s"]), dict(EXAMPLE, x=1)]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                run(data)


if __name__ == "__main__":
    unittest.main()
