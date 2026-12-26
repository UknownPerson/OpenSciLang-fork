"""独立复核：前后各两个字的方法在 exam.make 题目上的正确率。
自写打分，不调用 usage.features / similarity；题目只用 exam.make 生成。
用法：在仓库最上层运行  python problems/oracle-bones/files/20261226-102205-gavinnull-fa72/check.py（约 1 分钟）
"""
import math, random, sys
from collections import Counter
sys.path.insert(0, "problems/oracle-bones/tools")
import exam
from usage import corpus

DATA = corpus()
exam.corpus = lambda: DATA
OFF = {-2: 0.5, -1: 1.0, 1: 1.0, 2: 0.5}


def bag(contexts, off=OFF):
    b = Counter()
    for line, i in contexts:
        for d, wt in off.items():
            j = i + d
            tok = line[j] if 0 <= j < len(line) else ("<" if j < 0 else ">")
            if tok != "□":
                b[(d, tok)] += wt
    return b


def cos(a, b, w, tf):
    va = {k: tf(v) * w(k) for k, v in a.items()}
    vb = {k: tf(v) * w(k) for k, v in b.items()}
    dot = sum(x * vb.get(k, 0) for k, x in va.items())
    na = math.sqrt(sum(x * x for x in va.values()))
    nb = math.sqrt(sum(x * x for x in vb.values()))
    return dot / (na * nb) if na and nb else 0.0


def pick(q, off=OFF, idf=True, tf=math.sqrt):
    bags = [bag(g, off) for g in [q["given"], *q["choices"]]]
    df = Counter(k for b in bags for k in b)
    w = (lambda k: math.log(1 + len(bags) / df[k])) if idf else (lambda k: 1.0)
    s = [cos(bags[0], b, w, tf) for b in bags[1:]]
    return s.index(max(s)), s


def make_dedup(rng, n=60):
    """与 exam.make 相同，但每个字只保留文字不重复的卜辞（隐字后的整条文字）。"""
    occ = {}
    for _, lines in DATA:
        for line in lines:
            for ch in set(line):
                if len(ch) == 1 and ch != "□":
                    hidden = ["◎" if c == ch else c for c in line]
                    occ.setdefault(ch, {}).setdefault("".join(hidden), [hidden, hidden.index("◎")])
    occ = {c: list(v.values()) for c, v in occ.items()}
    pool = sorted(c for c, v in occ.items() if 16 <= len(v) <= 160)
    qs, ans = [], []
    for ch in rng.sample(pool, n):
        ctx = rng.sample(occ[ch], 16)
        choices = [ctx[8:]] + [rng.sample(occ[c], 8) for c in rng.sample([c for c in pool if c != ch], 4)]
        order = list(range(5))
        rng.shuffle(order)
        qs.append({"given": ctx[:8], "choices": [choices[k] for k in order]})
        ans.append(order.index(0))
    return qs, ans, len(pool)


def occ_table(dedup):
    occ = {}
    for _, lines in DATA:
        for line in lines:
            for ch in set(line):
                if len(ch) == 1 and ch != "□":
                    hidden = ["◎" if c == ch else c for c in line]
                    occ.setdefault(ch, {}).setdefault("".join(hidden) if dedup else len(occ.get(ch, ())), [hidden, hidden.index("◎")])
    return {c: list(v.values()) for c, v in occ.items()}


OCC = occ_table(False)
OCC_D = occ_table(True)
SHARED = sorted(c for c in OCC if 16 <= len(OCC[c]) <= 160 and 16 <= len(OCC_D[c]) <= 160)


def make_paired(seed, occ, n=60):
    """配对出题：字、干扰字和选项顺序只由 rc 决定，两种字表相同；用例由 rx 抽取。字池限于两种字表共同的字。"""
    rc, rx = random.Random(seed), random.Random(10**6 + seed)
    qs, ans = [], []
    for ch in rc.sample(SHARED, n):
        others = rc.sample([c for c in SHARED if c != ch], 4)
        order = list(range(5))
        rc.shuffle(order)
        ctx = rx.sample(occ[ch], 16)
        choices = [ctx[8:]] + [rx.sample(occ[c], 8) for c in others]
        qs.append({"given": ctx[:8], "choices": [choices[k] for k in order]})
        ans.append(order.index(0))
    return qs, ans


def run(seeds):
    r = Counter()
    for seed in seeds:
        qs, ans = exam.make(random.Random(seed))
        ctl = random.Random(10_000 + seed)
        for qi, (q, a) in enumerate(zip(qs, ans)):
            p, s = pick(q)
            r["main"] += p == a
            r["ties_at_max"] += s.count(max(s)) > 1
            r["no_idf_raw_tf"] += pick(q, idf=False, tf=lambda v: v)[0] == a
            r["only_pm1"] += pick(q, off={-1: 1.0, 1: 1.0})[0] == a
            r["random_guess"] += ctl.randrange(5) == a
            # 负对照：把“已知组”换成另一份题里别的字的用例，答案不应再被选中
            other = qs[(qi + 1) % len(qs)]["given"]
            r["neg_swap_given"] += pick({"given": other, "choices": q["choices"]})[0] == a
            # 重复卜辞：已知组与正确组之间是否有文字完全相同的卜辞
            g = {"".join(l) for l, _ in q["given"]}
            dup = any("".join(l) in g for l, _ in q["choices"][a])
            r["dup_q"] += dup
            r["dup_q_right"] += dup and p == a
            r["nodup_right"] += (not dup) and p == a
        qs2, ans2, npool = make_dedup(random.Random(seed))
        r["dedup_pool"] = npool
        r["dedup_main"] += sum(pick(q)[0] == a for q, a in zip(qs2, ans2))
        # 控制字池的配对比较：只差在是否去掉完全同文卜辞
        r["shared_pool"] = len(SHARED)
        res = {}
        for key, occ in (("paired_orig", OCC), ("paired_dedup", OCC_D)):
            qs3, ans3 = make_paired(seed, occ)
            res[key] = [pick(q)[0] == a for q, a in zip(qs3, ans3)]
            r[key] += sum(res[key])
        # 不一致的题：只有原字表答对 / 只有去重字表答对
        r["only_orig_right"] += sum(o and not d for o, d in zip(res["paired_orig"], res["paired_dedup"]))
        r["only_dedup_right"] += sum(d and not o for o, d in zip(res["paired_orig"], res["paired_dedup"]))
    return r


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name, seeds in (("1-20", range(1, 21)), ("21-40", range(21, 41))):
        print(name, dict(run(seeds)))
