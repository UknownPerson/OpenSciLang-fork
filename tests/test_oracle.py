"""检查甲骨文课题的可靠性检验程序：题目不含重复的卜辞，字的出现次数相近，结果可以重复。"""
import importlib.util, random, sys, unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "problems/oracle-bones/tools"


def load():
    before = set(sys.modules)
    sys.path.insert(0, str(TOOLS))
    try:
        spec = importlib.util.spec_from_file_location("reliability", TOOLS / "reliability.py")
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.remove(str(TOOLS))
        for name in set(sys.modules) - before - {"lib"}:
            del sys.modules[name]


class Reliability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = load()
        cls.occ = {d: cls.r.examples(d) for d in (True, False)}

    def test_characters(self):
        self.assertEqual({d: len(o) for d, o in self.occ.items()}, {True: 1049, False: 528})

    def test_no_repeats_in_a_question(self):
        for occ in self.occ.values():
            for size in (1, 8):
                questions, answers, _ = self.r.make(random.Random(5), occ, size, 40)
                for q, a in zip(questions, answers):
                    lines = [line for g in [q["given"], *q["choices"]] for line, _ in g]
                    self.assertEqual(len(lines), 6 * size)
                    self.assertTrue(all(line[i] == "◎" for g in [q["given"], *q["choices"]] for line, i in g))
                    sets = [self.r.words(line) for line in lines]
                    self.assertFalse(any(self.r.alike(x, y) for i, x in enumerate(sets) for y in sets[:i]))
                    self.assertIn(a, range(5))

    def test_similar_frequency(self):
        occ = {"甲": [("H1", ["◎", "一"], {"一"})] * 3, "乙": [("H2", ["◎", "二"], {"二"})] * 4}
        self.assertEqual([c for c, v in occ.items() if 2 <= len(v) < 4], ["甲"])
        with self.assertRaises(ValueError):  # 只有一个字符合条件，无法组成五组
            self.r.make(random.Random(0), occ, 1, 1)

    def test_same_questions_again(self):
        first, again = (self.r.make(random.Random("1-2-True"), self.occ[True], 2, 10) for _ in range(2))
        self.assertEqual(first, again)

    def test_controls(self):
        """答案的位置均匀分布；知道答案时全对，两组用例相同时方法能选对。"""
        questions, answers, _ = self.r.make(random.Random(7), self.occ[True], 4, 500)
        self.assertTrue(all(60 <= answers.count(k) <= 140 for k in range(5)))
        for q, a in list(zip(questions, answers))[:50]:
            q["choices"][a] = q["given"]
            self.assertEqual(self.r.combined(q), a)


if __name__ == "__main__":
    unittest.main()
