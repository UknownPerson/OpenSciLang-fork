#!/usr/bin/env python3
"""汇总 depth.py 的输出：两组合计、逐题翻转、逐字变化、删一字敏感性、按目标字的整群自助区间、等条数配对。"""
import json, random, sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")
res = json.load(open(sys.argv[1], encoding="utf-8-sig"))


def pair(rows, left, right):
    win = loss = 0
    by = defaultdict(lambda: [0, 0])
    for r in rows:
        for t, x, y in zip(r["targets"], r["per_q"][left], r["per_q"][right]):
            win += y > x
            loss += x > y
            by[t][0] += y - x
            by[t][1] += 1
    n = sum(v[1] for v in by.values())
    drop = [100 * (win - loss - d) / (n - m) for d, m in by.values()]
    # 整群自助：按目标字重抽
    keys = list(by)
    rng = random.Random(0)
    boots = []
    for _ in range(4000):
        s = [by[rng.choice(keys)] for _ in keys]
        boots.append(100 * sum(d for d, _ in s) / sum(m for _, m in s))
    boots.sort()
    return dict(won=win, lost=loss, net=win - loss, pp=round(100 * (win - loss) / n, 2),
                chars_up=sum(d > 0 for d, _ in by.values()), chars_down=sum(d < 0 for d, _ in by.values()),
                per_char={k: v[0] for k, v in sorted(by.items())} if len(by) <= 12 else None,
                drop_one_pp=[round(min(drop), 2), round(max(drop), 2)],
                boot95_pp=[round(boots[100], 2), round(boots[3899], 2)])


for dec in (False, True):
    rows = [r for r in res if r["deciphered"] == dec]
    print("== deciphered" if dec else "== undeciphered", [r["chars"] for r in rows])
    tot = {k: sum(r["correct"][k] for r in rows) for k in rows[0]["correct"]}
    print("by set:", {k: [r["correct"][k] for r in rows] for k in rows[0]["correct"]})
    print("total /1200:", tot)
    for k in ("tail", "tie_split", "shuffled"):
        print(k, {s: round(sum(r[k][s] for r in rows), 2) for s in rows[0][k]},
              "by set:", {s: [r[k][s] for r in rows] for s in rows[0][k]})
    print("random_subsets totals:", {s: [a + b for a, b in zip(*(r["random_subsets"][s] for r in rows))] for s in rows[0]["random_subsets"]})
    for left, right in [("1x2", "6x1"), ("1x1", "1x8"), ("1x8", "8x8"), ("8x1", "1x8"),
                        ("1x3", "6x2"), ("1x4", "6x3"), ("1x5", "6x4"),
                        ("7x1", "2x2"), ("8x1", "3x2"), ("8x2", "3x3"), ("8x3", "3x4")]:
        print(f"{left}->{right}", pair(rows, left, right))
