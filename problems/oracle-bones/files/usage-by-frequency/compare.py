"""在 reliability.py 的题目上比较三种方法，并以随机选择作为对照。在仓库根目录运行：

  python3 problems/oracle-bones/files/usage-by-frequency/compare.py 1        第 1 组题目
  python3 problems/oracle-bones/files/usage-by-frequency/compare.py 2        第 2 组题目
"""
import json, random, sys
from collections import Counter

sys.path.insert(0, "problems/oracle-bones/tools")
import reliability as r

data = r.corpus()
r.corpus = lambda: data


def best(scores):
    return scores.index(max(scores))


def run(number):
    rows = []
    for deciphered in (True, False):
        occ = r.examples(deciphered)
        for size in r.SIZES:
            questions, answers, chars = r.make(random.Random(f"{number}-{size}-{deciphered}"), occ, size)
            right, change, chance = Counter(), Counter(), random.Random(0)
            for q, a in zip(questions, answers):
                near, whole = r.scores(q, r.neighbours), r.scores(q, r.whole)
                got = {"neighbours": best(near), "whole": best(whole),
                       "combined": best([x + y for x, y in zip(near, whole)]), "random": chance.randrange(5)}
                right.update(k for k, v in got.items() if v == a)
                change[got["neighbours"] == a, got["combined"] == a] += 1
            low, high = r.interval(right["combined"], chars, len(questions))
            rows.append(dict(set=number, deciphered=deciphered, examples=size, characters=chars, questions=len(questions), **right,
                             gained=change[False, True], lost=change[True, False], low=round(low, 3), high=round(high, 3)))
            print(json.dumps(rows[-1]), flush=True)
    return rows


if __name__ == "__main__":
    run(int(sys.argv[1]))
