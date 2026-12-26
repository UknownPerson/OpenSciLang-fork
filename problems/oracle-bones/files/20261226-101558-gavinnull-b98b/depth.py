#!/usr/bin/env python3
"""独立复核：固定 reliability.py 的每组 8 条题目，只改变题干/选项保留的条数，用内置组合方法重新评分。
用法：PYTHONHASHSEED=0 python3 depth.py 仓库根目录 > out.json
"""
import json, random, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "problems/oracle-bones/tools"))
sys.path.insert(0, str(root / "tools"))
import reliability as R  # 只调用 examples/make/neighbours/whole/weights/similarity

SETTINGS = [(1, 1), (1, 2), (6, 1), (8, 1), (1, 8), (8, 8),
            (1, 3), (6, 2), (1, 4), (6, 3), (1, 5), (6, 4),
            (2, 2), (7, 1), (3, 2), (3, 3), (8, 2), (3, 4), (8, 3)]


def scores(given, choices):
    out = None
    for count in (R.neighbours, R.whole):
        bags = [count(c) for c in [given, *choices]]
        w = R.weights(bags)
        s = [R.similarity(bags[0], b, w) for b in bags[1:]]
        out = s if out is None else [x + y for x, y in zip(out, s)]
    return out


def cut(q, a, b, mode="head", rng=None):
    if mode == "head":
        return q["given"][:a], [c[:b] for c in q["choices"]]
    if mode == "tail":
        return q["given"][-a:], [c[-b:] for c in q["choices"]]
    return rng.sample(q["given"], a), [rng.sample(c, b) for c in q["choices"]]


def first(s):
    return s.index(max(s))


def split(s, k):
    m = max(s)
    tied = [i for i, x in enumerate(s) if m - x <= 1e-12]
    return 1 / len(tied) if k in tied else 0.0


def run(number, deciphered):
    occ = R.examples(deciphered)
    qs, ans, chars = R.make(random.Random(f"{number}-8-{deciphered}"), occ, 8)
    # 目标字：给定用例中被隐去的字，需回到 occ 中查找（用整条卜辞匹配）
    index = {}
    for ch, rows in occ.items():
        for _, line, _ in rows:
            index.setdefault(tuple(line), set()).add(ch)
    targets = []
    for q in qs:
        cand = set.intersection(*(index[tuple(l)] for l, _ in q["given"]))
        targets.append(sorted(cand)[0] if len(cand) == 1 else "?")
    out = {"set": number, "deciphered": deciphered, "chars": chars, "correct": {}, "per_q": {}}
    for a, b in SETTINGS:
        key = f"{a}x{b}"
        hits = [first(scores(*cut(q, a, b))) == k for q, k in zip(qs, ans)]
        out["per_q"][key] = [int(h) for h in hits]
        out["correct"][key] = sum(hits)
    for key, mode in (("tail", "tail"),):
        out[key] = {f"{a}x{b}": sum(first(scores(*cut(q, a, b, mode))) == k for q, k in zip(qs, ans))
                    for a, b in [(1, 2), (6, 1)]}
    out["tie_split"] = {f"{a}x{b}": round(sum(split(scores(*cut(q, a, b)), k) for q, k in zip(qs, ans)), 2)
                        for a, b in [(1, 2), (6, 1)]}
    # 随机抽取保留哪些用例，重复 5 次
    rng = random.Random(f"rand-{number}-{deciphered}")
    out["random_subsets"] = {f"{a}x{b}": [] for a, b in [(1, 2), (6, 1)]}
    for _ in range(5):
        for a, b in [(1, 2), (6, 1)]:
            out["random_subsets"][f"{a}x{b}"].append(
                sum(first(scores(*cut(q, a, b, "rand", rng))) == k for q, k in zip(qs, ans)))
    # 对照：置换答案向量（保留各位置的答案频数），种子与原记录 paired.py 相同
    fake = list(ans)
    random.Random(f"shuffled-{number}-8-{deciphered}").shuffle(fake)
    out["shuffled"] = {f"{a}x{b}": sum(first(scores(*cut(q, a, b))) == k for q, k in zip(qs, fake))
                       for a, b in [(1, 1), (1, 2), (6, 1), (8, 1), (1, 8), (8, 8)]}
    out["targets"] = targets
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    res = [run(n, d) for n in (1, 2) for d in (False, True)]
    json.dump(res, sys.stdout, ensure_ascii=False)
