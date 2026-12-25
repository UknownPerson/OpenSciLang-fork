"""检查晶体课题的计算程序：晶格求和、能量下界的精确检查，以及应当被拒绝的证书。"""
import importlib.util, json, math, unittest
from fractions import Fraction as F
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent / "problems/crystals"
spec = importlib.util.spec_from_file_location("crystal", TOPIC / "tools/crystal.py")
crystal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(crystal)
FILES = TOPIC / "files/crystal-baseline"


def certificate():
    data = json.loads((FILES / "lower-bound-9.1773.json").read_text(encoding="utf-8"))
    return F(data["s"]), [F(x) for x in data["p"]]


class Energy(unittest.TestCase):
    def test_direct_summation(self):
        for name in ("fcc", "bcc"):
            cell, atoms = crystal.built_in(name)
            a12, a6 = crystal.sums(cell, atoms)
            size, s6, s12 = 24.0, 0.0, 0.0
            for m in crystal.points(cell, size):
                r2 = sum(sum(m[i] * cell[i][k] for i in range(3)) ** 2 for k in range(3))
                if 0 < r2 < size * size:
                    s6 += r2 ** -3
                    s12 += r2 ** -6
            volume = abs(crystal.dot(cell[0], crystal.cross(cell[1], cell[2])))
            self.assertAlmostEqual(a6, s6 / 2 + 2 * math.pi / (3 * volume * size ** 3), delta=2e-6)
            self.assertAlmostEqual(a12, s12 / 2, delta=1e-9)

    def test_reference_values(self):
        for name, energy in (("hcp-ideal", -8.611069732), ("fcc", -8.610200157), ("bcc", -8.237291910), ("sc", -5.690956954)):
            self.assertAlmostEqual(crystal.best(*crystal.built_in(name))[0], energy, delta=2e-9)
        self.assertAlmostEqual(crystal.best(*crystal.built_in("hcp", crystal.relaxed_hcp()))[0], -8.611070459, delta=2e-9)

    def test_same_arrangement_in_another_cell(self):
        cube = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]]
        self.assertAlmostEqual(crystal.best(*cube)[0], crystal.best(*crystal.built_in("fcc"))[0], delta=1e-11)

    def test_rigorous_upper_bound(self):
        cell, atoms = crystal.load(FILES / "hcp.json")
        a12, a6 = crystal.sums(*([[float(x) for x in v] for v in w] for w in (cell, atoms)))
        near, far = crystal.upper(cell, atoms, 5), crystal.upper(cell, atoms, 10)
        self.assertTrue(near > far > a12 - 2 * a6)


class Bound(unittest.TestCase):
    def test_valid(self):
        value = crystal.bound(*certificate())[0]
        self.assertTrue(F("-9.1773") < value < F("-9.1772"))

    def test_formula_against_integration(self):
        s, p = certificate()
        q, step = [float(x) for x in p], 0.02
        weight = [math.exp(-i * step) * (i * step) ** 2 * crystal.value(q, i * step) for i in range(5001)]
        for j in range(20):
            r = 0.3 + 0.25 * j
            simpson = sum((1 if i in (0, 5000) else 4 if i % 2 else 2) * i * step * math.sin(r * i * step) * w for i, w in enumerate(weight)) * step / 3 / r
            exact = sum(c * math.factorial(n + 3) * ((1 + 1j * r) ** (n + 4)).imag / r / (1 + r * r) ** (n + 4) for n, c in enumerate(q))
            self.assertAlmostEqual(simpson, exact, delta=1e-7)
            self.assertLessEqual(exact, (float(s) * r) ** -12 - 2 * (float(s) * r) ** -6 + 1e-9)

    def test_changed_certificates(self):
        s, p = certificate()
        for scale, changed, condition in ((s, [x * F(99, 100) for x in p], "B"), (F(111, 100), p, "B"), (s, [p[0] - F(1, 5), *p[1:]], "A")):
            with self.assertRaisesRegex(ValueError, rf"condition \({condition}\)"):
                crystal.bound(scale, changed)

    def test_rounding(self):
        self.assertEqual(crystal.decimal(F(-12345, 10000), digits=3), "-1.235")
        self.assertEqual(crystal.decimal(F(-12345, 10000), up=True, digits=3), "-1.234")


if __name__ == "__main__":
    unittest.main()
