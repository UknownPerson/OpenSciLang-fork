#!/usr/bin/env python3
"""独立重算：每个字前一个字是“在”“于”“往”的比例，并在出现 >=MIN 次的字中排名。
用法：python prev_rank.py corpus.json
只用标准库。出现次数的数法与 usage.py 相同：每个非“□”的字位算一次。"""
import json, math, sys
from collections import Counter, defaultdict

MIN = 20
LOC = {"在", "于", "往"}
TARGET = "[tq26t]"
SAME = 0.6  # 与 reliability.py 相同的“重复卜辞”标准


def wilson_low(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    d = 1 + z * z / n
    return (p + z * z / 2 / n - z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n)) / d


def occ_table(pieces):
    occ = defaultdict(list)  # 字 -> [(片号, 卜辞序号, 卜辞, 位置)]
    for piece, lines in pieces:
        for li, line in enumerate(lines):
            for i, ch in enumerate(line):
                if ch != "□":
                    occ[ch].append((piece, li, tuple(line), i))
    return occ


def prev(line, i):
    return line[i - 1] if i > 0 else "^"


def rank(occ, sets, denom="all", minimum=MIN, single=False):
    """返回 [(比例, k, n, 字)] 按比例降序。denom=all: 分母为全部出现；known: 去掉前字残缺或句首。"""
    rows = []
    for ch, v in occ.items():
        if len(v) < minimum or (single and len(ch) != 1):
            continue
        ps = [prev(l, i) for _, _, l, i in v]
        k = sum(p in sets for p in ps)
        n = len(ps) if denom == "all" else sum(p not in ("□", "^") for p in ps)
        if n:
            rows.append((k / n, k, n, ch))
    rows.sort(key=lambda r: (-r[0], -r[2]))
    return rows


def dedup(v, ch):
    """每片只留一条；用字六成以上相同的卜辞只留一条。与 reliability.py 相同：比较用字时去掉该字本身和“□”。"""
    keep = []
    for row in v:
        w = set(row[2]) - {"□", ch}
        if not any(row[0] == o[0] or len(w & o[4]) >= SAME * len(w | o[4]) for o in keep):
            keep.append((*row, w))
    return [r[:4] for r in keep]


def exact(v):
    """只去掉文字完全相同的卜辞：同一串字只保留第一次出现的那条卜辞（其中的几个位置都保留）。"""
    first = {}
    return [r for r in v if first.setdefault(r[2], r[:2]) == r[:2]]


def show(rows, top=8, mark=TARGET):
    tr = next((r for r in rows if r[3] == mark), None)
    pos = 1 + sum(r[0] > tr[0] for r in rows) if tr else None
    tie = sum(r[0] == tr[0] for r in rows) - 1 if tr else 0
    print(f"  字数 {len(rows)}；比例严格高于 {mark} 的字 {pos - 1 if tr else '-'} 个，{mark} 排第 {pos}" + (f"（与 {tie} 个字比例相同，并列）" if tie else ""))
    for j, (r, k, n, ch) in enumerate(rows[:top]):
        print(f"   {j+1:>2}. {ch}  {k}/{n} = {r:.3f}  Wilson下界 {wilson_low(k, n):.3f}")
    return pos


def main(path):
    pieces = json.load(open(path, encoding="utf-8"))
    occ = occ_table(pieces)
    t = occ[TARGET]
    c = Counter(prev(l, i) for _, _, l, i in t)
    print(f"{TARGET}: {len(t)} 次, {len({p for p, *_ in t})} 片, HD {sum(p.startswith('HD') for p, *_ in t)} 次")
    print("  前一字:", dict(c.most_common()))

    print("\nA. 在/于/往，分母=全部出现，出现>=20 次的全部字（含未释读、合文）")
    show(rank(occ, LOC))
    print("\nB. 同上，分母去掉前字残缺/句首")
    show(rank(occ, LOC, denom="known"))
    print("\nC. 只限单个已释读字 + 目标字")
    rows = [r for r in rank(occ, LOC) if len(r[3]) == 1 or r[3] == TARGET]
    show(rows)
    print("\nD. 只数“在”“往”（记录的“待解决”）")
    show(rank(occ, {"在", "往"}))
    print("\nE. 按 Wilson 95% 下界排序（小样本校正）")
    rows = rank(occ, LOC)
    rows.sort(key=lambda r: -wilson_low(r[1], r[2]))
    pos = next(j + 1 for j, r in enumerate(rows) if r[3] == TARGET)
    print(f"  {TARGET} 排第 {pos}")
    for j, (r, k, n, ch) in enumerate(rows[:5]):
        print(f"   {j+1}. {ch} {k}/{n} 下界 {wilson_low(k, n):.3f}")

    print("\nF0. 同样是原始出现 >=20 次的 358 个字，每个字只去掉文字完全相同的卜辞后再排")
    pop = {ch: exact(v) for ch, v in occ.items() if len(v) >= MIN}
    for sets, name in ((LOC, "在/于/往"), ({"在", "往"}, "在/往")):
        print(f"  [{name}]")
        show(rank(pop, sets, minimum=1), top=4)

    print("\nF1. 同样是原始出现 >=20 次的 358 个字，每个字都去重（每片一条、六成相同只留一条）后再排")
    pop = {ch: dedup(v, ch) for ch, v in occ.items() if len(v) >= MIN}
    for sets, name in ((LOC, "在/于/往"), ({"在", "往"}, "在/往")):
        print(f"  [{name}]")
        show(rank(pop, sets, minimum=1), top=4)

    print("\nF2. 扩大比较范围：去重后 >=8 条的全部字")
    docc = {ch: dedup(v, ch) for ch, v in occ.items() if len(v) >= 8}
    for sets, name in ((LOC, "在/于/往"), ({"在", "往"}, "在/往")):
        print(f"  [{name}]")
        show(rank(docc, sets, minimum=8), top=6)
    print("  目标字去重后保留:", [(p, "".join(l), prev(l, i)) for p, _, l, i in docc[TARGET]])

    print("\nG. 门槛敏感性（A 的口径）")
    for m in (10, 15, 20, 25, 30, 50):
        rows = rank(occ, LOC, minimum=m)
        pos = next((j + 1 for j, r in enumerate(rows) if r[3] == TARGET), None)
        print(f"  门槛>={m}: {len(rows)} 个字，{TARGET} 排第 {pos}；第一名 {rows[0][3]} {rows[0][1]}/{rows[0][2]}")

    print("\nH. 对照：几个常见字的同一比例（A 口径）")
    for ch in ("河", "岳", "父", "商", "田", "王", "羌", "牛", "伐", "[yo5h3]"):
        v = occ.get(ch, [])
        k = sum(prev(l, i) in LOC for _, _, l, i in v)
        print(f"  {ch}: {k}/{len(v)} = {k/len(v):.3f}" if v else f"  {ch}: 无")

    print("\nI. 在 HD（花园庄）和《合集》分开看，A 口径")
    for tag, f in (("HD", lambda p: p.startswith("HD")), ("H", lambda p: not p.startswith("HD"))):
        sub = defaultdict(list)
        for ch, v in occ.items():
            sub[ch] = [r for r in v if f(r[0])]
        rows = rank(sub, LOC)
        pos = next((j + 1 for j, r in enumerate(rows) if r[3] == TARGET), None)
        tr = next((r for r in rows if r[3] == TARGET), None)
        print(f"  {tag}: 出现>=20 次的字 {len(rows)} 个；{TARGET} 排第 {pos} {tr[1:3] if tr else '(不足20次)'}；前三 {[(r[3], r[1], r[2]) for r in rows[:3]]}")


if __name__ == "__main__":
    for s in (sys.stdout,):
        s.reconfigure(encoding="utf-8")
    main(sys.argv[1])
