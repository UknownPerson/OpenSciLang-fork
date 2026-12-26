#!/usr/bin/env python3
"""旧的测试程序，仅供重复 2026 年 12 月 26 日之前的结果。新的研究请使用 reliability.py。

隐去一个已释读的字，从五组用例中选出属于同一个字的一组。没有去除重复的卜辞，只使用出现 16 至 160 次的字，正确率偏高。

  python3 problems/oracle-bones/tools/exam.py                  测试内置方法
  python3 problems/oracle-bones/tools/exam.py 程序.py           测试自定义方法

程序从标准输入读取题目（JSON 列表），向标准输出写入答案（JSON 列表，每题为 0 到 4 的编号）。
每题的格式：{"given": [[整条卜辞, 位置], ...], "choices": [五组同样格式的例子]}，被隐去的字写作 ◎。随机选择的正确率约为 20%。
"""
import json, random, subprocess, sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / "tools"))
from lib import saved, tr, use
from usage import corpus, features, similarity, weights

ENGLISH = """Earlier test program, kept only to repeat results from before 26 December 2026. Use reliability.py for new research.

One deciphered character is hidden, and the method picks the group of examples of the same character from five groups. Duplicate inscriptions are not removed and only characters that occur 16 to 160 times are used, so scores are too high.

  python3 problems/oracle-bones/tools/exam.py                  test the built-in method
  python3 problems/oracle-bones/tools/exam.py program.py       test your own method

The program reads the questions from standard input (a JSON list) and writes the answers to standard output (a JSON list of numbers from 0 to 4).
Each question is {"given": [[inscription, position], ...], "choices": [five groups in the same format]}, with the hidden character written as ◎. Random choice scores about 20%.
"""


def make(rng, n=60):
    occ = {}
    for _, lines in corpus():
        for line in lines:
            for ch in set(line):
                if len(ch) == 1 and ch != "□":
                    hidden = ["◎" if c == ch else c for c in line]
                    occ.setdefault(ch, []).append([hidden, hidden.index("◎")])
    pool = sorted(c for c, v in occ.items() if 16 <= len(v) <= 160)
    qs, ans = [], []
    for ch in rng.sample(pool, n):
        ctx = rng.sample(occ[ch], 16)
        choices = [ctx[8:]] + [rng.sample(occ[c], 8) for c in rng.sample([c for c in pool if c != ch], 4)]
        order = list(range(5))
        rng.shuffle(order)
        qs.append({"given": ctx[:8], "choices": [choices[k] for k in order]})
        ans.append(order.index(0))
    return qs, ans


def builtin(q):
    bags = [features(c) for c in [q["given"], *q["choices"]]]
    w = weights(bags)
    s = [similarity(bags[0], b, w) for b in bags[1:]]
    return s.index(max(s))


if __name__ == "__main__":
    # Windows 的默认编码无法输出部分汉字
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    use(saved())
    if len(sys.argv) > 1 and sys.argv[1].startswith("-"):
        sys.exit(tr(__doc__, ENGLISH))
    seed = random.SystemRandom().randrange(10**6)
    qs, ans = make(random.Random(seed))
    if len(sys.argv) > 1:
        r = subprocess.run([sys.executable, sys.argv[1]], input=json.dumps(qs), capture_output=True, text=True, timeout=300)
        if r.returncode:
            sys.exit(r.stderr[-800:])
        got = json.loads(r.stdout)
    else:
        got = [builtin(q) for q in qs]
    right = sum(a == b for a, b in zip(got, ans))
    print(tr(f"60 题中答对 {right} 题（{right / 60:.0%}），随机选择约为 20%。题目编号：{seed}", f"{right} of 60 correct ({right / 60:.0%}); random choice scores about 20%. Test number: {seed}"))
