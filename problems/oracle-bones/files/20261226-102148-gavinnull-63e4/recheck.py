#!/usr/bin/env python3
"""独立重做 usage-by-frequency 的检验（不调用 reliability.py / usage.py 的函数，只读 corpus.json）。
在仓库根目录运行 python3 problems/oracle-bones/files/20261226-102148-gavinnull-63e4/recheck.py ...

  python3 recheck.py counts           统计出现次数
  python3 recheck.py run SEED [N]      用自己的随机种子生成题目，比较三种方法和对照（每格 N 题，默认 600）
  python3 recheck.py nodedup SEED [N]  对照：不去重、不排除同片（接近原记录 5bd7 之前的做法）
"""
import json, math, random, sys
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "corpus.json"
HID = "◎"


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def is_target(tok, deciphered):
    if tok == "□":
        return False
    return len(tok) == 1 if deciphered else tok.startswith("[")


def counts(corpus):
    c = Counter(t for _, lines in corpus for line in lines for t in line if t != "□")
    for deciphered in (True, False):
        n = [v for t, v in c.items() if is_target(t, deciphered)]
        bins = Counter("1" if v == 1 else "2" if v == 2 else "3-15" if v < 16 else "16+" for v in n)
        print("deciphered" if deciphered else "undeciphered", len(n), dict(sorted(bins.items())))


def toks(line):
    return frozenset(line) - {"□", HID}


def dup(a, b):
    # 用字六成以上相同（交集 >= 0.6 * 并集）视为重复
    return len(a & b) >= 0.6 * len(a | b)


def usages(corpus, deciphered, dedup=True):
    raw = {}
    for piece, lines in corpus:
        for line in lines:
            seen = set()
            for t in line:
                if t in seen or not is_target(t, deciphered):
                    continue
                seen.add(t)
                h = tuple(HID if x == t else x for x in line)
                raw.setdefault(t, []).append((piece, h, toks(h)))
    if not dedup:
        return raw
    out = {}
    for t, rows in raw.items():
        kept = []
        for r in rows:
            if all(r[0] != k[0] and not dup(r[2], k[2]) for k in kept):
                kept.append(r)
        out[t] = kept
    return out


def clash(r, others, dedup):
    if not dedup:
        return False
    return any(r[0] == k[0] or dup(r[2], k[2]) for k in others)


def build(rng, occ, size, n, dedup=True):
    pool = sorted(t for t, rows in occ.items() if 2 * size <= len(rows) < 4 * size)
    qs = []
    order = []
    while len(qs) < n:
        if not order:
            order = rng.sample(pool, len(pool))
        t = order.pop()
        # 本字取 2*size 条，互不重复（去重后的用例两两已不重复）
        mine = rng.sample(occ[t], 2 * size)
        used = list(mine)
        groups = [mine[size:]]
        for o in rng.sample(pool, len(pool)):
            if o == t:
                continue
            g = []
            for r in rng.sample(occ[o], len(occ[o])):
                if not clash(r, used + g, dedup):
                    g.append(r)
                    if len(g) == size:
                        break
            if len(g) == size:
                groups.append(g)
                used += g
            if len(groups) == 5:
                break
        perm = rng.sample(range(5), 5)
        qs.append((t, [r[1] for r in mine[:size]], [[r[1] for r in groups[k]] for k in perm], perm.index(0)))
    return qs, len(pool)


def ctx(lines):
    f = Counter()
    for line in lines:
        i = line.index(HID)
        for d, w in ((-2, .5), (-1, 1), (1, 1), (2, .5)):
            j = i + d
            c = line[j] if 0 <= j < len(line) else ("<s>" if j < 0 else "</s>")
            if c != "□":
                f[(d, c)] += w
    return f


def bag(lines):
    f = Counter()
    for line in lines:
        for c in toks(line):
            f[c] += 1
    return f


def cos_scores(bags):
    # 题内 idf：log(1 + 6/df)，计数取平方根，余弦相似度
    df = Counter(k for b in bags for k in b)
    w = {k: math.log(1 + len(bags) / v) for k, v in df.items()}
    vec = [{k: math.sqrt(v) * w[k] for k, v in b.items()} for b in bags]
    norm = [math.sqrt(sum(x * x for x in v.values())) for v in vec]
    out = []
    for v, nv in zip(vec[1:], norm[1:]):
        dot = sum(x * v[k] for k, x in vec[0].items() if k in v)
        out.append(dot / (norm[0] * nv) if norm[0] and nv else 0.0)
    return out


def argmax(s):
    return max(range(len(s)), key=lambda i: (s[i], -i))


def evaluate(qs, rng):
    right = Counter()
    for t, given, choices, ans in qs:
        a = cos_scores([ctx(g) for g in [given, *choices]])
        b = cos_scores([bag(g) for g in [given, *choices]])
        right["ctx"] += argmax(a) == ans
        right["whole"] += argmax(b) == ans
        right["both"] += argmax([x + y for x, y in zip(a, b)]) == ans
        right["random"] += rng.randrange(5) == ans
        # 负对照：题干换成随机另一题的题干（与本题无关），正确率应约 20%
        other = qs[rng.randrange(len(qs))]
        if other[0] != t:
            s = [x + y for x, y in zip(cos_scores([ctx(g) for g in [other[1], *choices]]),
                                         cos_scores([bag(g) for g in [other[1], *choices]]))]
            right["neg_n"] += 1
            right["neg"] += argmax(s) == ans
    return right


def run(seed, n, dedup=True):
    corpus = load()
    res = {}
    for deciphered in (True, False):
        occ = usages(corpus, deciphered, dedup)
        for size in (1, 2, 4, 8):
            rng = random.Random(f"recheck-{seed}-{size}-{deciphered}-{dedup}")
            qs, chars = build(rng, occ, size, n, dedup)
            r = evaluate(qs, rng)
            key = f"{'dec' if deciphered else 'und'}-{size}"
            res[key] = dict(chars=chars, n=n, **r)
            print(key, json.dumps(res[key], ensure_ascii=False), flush=True)
    return res


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    if cmd == "counts":
        counts(load())
    else:
        run(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 600, dedup=(cmd == "run"))
