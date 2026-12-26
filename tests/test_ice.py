"""检查水分子课题的计算程序：能量、受力、冰的识别，以及应当被拒绝的结构。"""
import importlib.util, math, random, shutil, subprocess, tempfile, unittest
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent / "problems/ice"
spec = importlib.util.spec_from_file_location("water", TOPIC / "tools/water.py")
water = importlib.util.module_from_spec(spec)
spec.loader.exec_module(water)
FILES = TOPIC / "files/ice-baseline"


def molecule(o, seed=0):
    r = random.Random(seed)
    u, v = ([r.gauss(0, 1) for _ in range(3)] for _ in range(2))
    return water.rigid([o, [a + b for a, b in zip(o, u)], [a + b for a, b in zip(o, v)]])[0]


def crystal(kind, radius):
    """完整冰晶体的一个球形部分。氢原子的方向不影响冰的识别。"""
    a = 2.75 * math.sqrt(8 / 3)
    if kind == "Ih":
        cell, base = (a, a * math.sqrt(3), 22 / 3), [(x, y + t, z) for x, y in ((0, 0), (.5, .5)) for t, z in ((0, 1 / 16), (0, 7 / 16), (1 / 3, -1 / 16), (1 / 3, 9 / 16))]
    else:
        cell, base = (a * math.sqrt(2),) * 3, [(x + t, y + t, z + t) for x, y, z in ((0, 0, 0), (0, .5, .5), (.5, 0, .5), (.5, .5, 0)) for t in (0, .25)]
    grid = [[(m + f) * c for m, f, c in zip((i, j, k), b, cell)] for i in range(-3, 4) for j in range(-3, 4) for k in range(-3, 4) for b in base]
    return [molecule(p, i) for i, p in enumerate(grid) if water.dot(p, p) < radius ** 2]


class Energy(unittest.TestCase):
    def test_far_pair_is_a_dipole_interaction(self):
        up, down = ([[0, 0, z], [.7569503, 0, z + .5858823], [-.7569503, 0, z + .5858823]] for z in (0.0, 60.0))
        for model, (q, d, _, _) in water.MODELS.items():
            dipole = 2 * q * (water.OH * math.cos(water.ANGLE / 2) - d)
            self.assertAlmostEqual(water.energy([up, down], model) / (-2 * water.COULOMB * dipole ** 2 / 60 ** 3), 1, delta=2e-3)

    def test_reference_values(self):
        """剑桥团簇数据库中的能量。"""
        for n, expected in ((6, -197.78053), (12, -492.90824), (20, -872.98875)):
            _, mols = next(water.read(FILES / f"n{n}.xyz"))
            self.assertAlmostEqual(water.report(mols)["energy"], expected, delta=3e-4)

    def test_forces(self):
        mols = [molecule(p, i) for i, p in enumerate(([0, 0, 0], [2.9, 0, 0], [0, 3.1, .4]))]
        _, g = water.gradient(mols, "tip4p-ice")
        for i in range(18):
            step = [1e-5 if k == i else 0.0 for k in range(18)]
            slope = (water.energy(water.moved(mols, step), "tip4p-ice") - water.energy(water.moved(mols, [-x for x in step]), "tip4p-ice")) / 2e-5
            self.assertAlmostEqual(slope, g[i], delta=1e-4 * max(1, abs(g[i])))

    def test_relax(self):
        _, mols = next(water.read(FILES / "n6.xyz"))
        r = random.Random(1)
        shaken = water.moved(mols, [r.gauss(0, .03) for _ in range(36)])
        self.assertGreater(water.energy(shaken), -197.5)
        self.assertAlmostEqual(water.energy(water.relax(shaken)[0]), -197.78053, delta=3e-4)


class Ice(unittest.TestCase):
    def test_crystals(self):
        for kind in ("Ih", "Ic"):
            kinds, core = water.ice(crystal(kind, 8.5))
            self.assertGreaterEqual(kinds.count(kind), 25)
            self.assertEqual(set(kinds), {kind, ""})
            self.assertEqual(len(core), kinds.count(kind))

    def test_disorder_is_not_ice(self):
        r = random.Random(2)
        mols = [molecule([x + r.gauss(0, .5) for x in m[0]], i) for i, m in enumerate(crystal("Ih", 8.5))]
        self.assertLess(len(water.ice(mols)[1]), water.CORE)


class Check(unittest.TestCase):
    def test_invalid_structures(self):
        _, good = next(water.read(FILES / "n6.xyz"))
        self.assertEqual(water.report(good)["errors"], [])
        stretched = [[m[0], [o + 1.1 * (h - o) for o, h in zip(m[0], m[1])], m[2]] for m in good]
        overlap = good[:-1] + [[[x + .5 for x in p] for p in good[0]]]
        split = good[:-1] + [[[x + 50 for x in p] for p in good[-1]]]
        for mols, text in ((stretched, "shape"), (overlap, "apart"), (split, "connected")):
            self.assertIn(text, " ".join(water.report(mols)["errors"]))

    @unittest.skipUnless(shutil.which("g++"), "需要 g++")
    def test_search_program(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["g++", "-O2", "-ffast-math", "-std=c++17", "-o", f"{d}/search", str(TOPIC / "tools/search.cpp")], check=True)
            for model in water.MODELS:
                subprocess.run([f"{d}/search", "--n", "6", "--minutes", "0.03", "--model", model, "--out", f"{d}/a.xyz"], check=True, stdout=subprocess.DEVNULL)
                named, mols = next(water.read(f"{d}/a.xyz"))
                r = water.report(mols, named)
                self.assertEqual((named, r["n"], r["errors"]), (model, 6, []))
                self.assertAlmostEqual(r["energy"], float(Path(f"{d}/a.xyz").read_text().split("E=")[1].split()[0]), delta=1e-4)


if __name__ == "__main__":
    unittest.main()
