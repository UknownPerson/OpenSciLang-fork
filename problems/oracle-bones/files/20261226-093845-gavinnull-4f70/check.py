"""独立复核 20261225-064600-uknownperson-b476。在仓库根目录运行：
  python problems/oracle-bones/files/20261226-093845-gavinnull-4f70/check.py
约 1 分钟。只读取 corpus.json，并调用 exam.make 生成原试卷；评分不调用 usage.py 的函数。
A. 用 exam.make 重做编号 1-20、21-40 的原试卷，评分程序按 usage.py 的公式自行编写。
B. 去重实验：同一组字、同一组干扰字，只换用例表（配对设计），比较多种去重规则与随机删减对照。
   各规则的字池不同（该规则下仍不少于 16 条的字），规则之间不宜直接比较。
C. b476 规则，编号 41-200，三种方法各自的下降。
D. 固定同一字池，比较两条规则单独和合用的作用，另做真正先后两步的去重，以及放回短卜辞的对照。
"""
import json, math, random, sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "problems/oracle-bones/tools")
import exam

DATA = json.load(open("problems/oracle-bones/data/corpus.json", encoding="utf-8"))
exam.corpus = lambda: DATA


def nb(groups):                           # 前后各两个字；相邻 1，隔一字 0.5；残缺不计
    out = []
    for g in groups:
        f = Counter()
        for line, i in g:
            for d in (-2, -1, 1, 2):
                j = i + d
                t = "^" if j < 0 else "$" if j >= len(line) else line[j]
                if t != "□":
                    f[d, t] += 1.0 if d in (-1, 1) else 0.5
        out.append(f)
    return out


def bag(groups):                          # 整条卜辞中出现的字（每条只计一次），不计 □ 和 ◎
    return [Counter(t for line, _ in g for t in set(line) - {"□", "◎"}) for g in groups]


def cos(feats):                           # 六组共同计算 idf = ln(1 + 6/df)，词频取平方根，余弦
    df = Counter(k for f in feats for k in f)
    vs = [{k: math.sqrt(v) * math.log(1 + len(feats) / df[k]) for k, v in f.items()} for f in feats]
    n = [math.sqrt(sum(x * x for x in v.values())) for v in vs]
    q = vs[0]
    return [sum(x * v[k] for k, x in q.items() if k in v) / (n[0] * m) if n[0] and m else 0.0
            for v, m in zip(vs[1:], n[1:])]


def answers(q):
    groups = [q["given"]] + q["choices"]
    a, b = cos(nb(groups)), cos(bag(groups))
    return [s.index(max(s)) for s in (a, b, [x + y for x, y in zip(a, b)])]


def tally(papers):
    r = [0, 0, 0]
    for qs, ans in papers:
        for q, a in zip(qs, ans):
            for k, g in enumerate(answers(q)):
                r[k] += g == a
    return r


# ---------- A ----------
print("A. 原试卷（相邻、整条、结合）")
for lo in (1, 21):
    print(f"  编号 {lo}-{lo + 19}", tally(exam.make(random.Random(s)) for s in range(lo, lo + 20)), flush=True)

# ---------- B ----------
occ = {}                                  # 字 -> [(片号, 隐去后的整条)]，与 exam.make 同序
for p, lines in DATA:
    for line in lines:
        for ch in dict.fromkeys(line):
            if len(ch) == 1 and ch != "□":
                occ.setdefault(ch, []).append((p, ["◎" if t == ch else t for t in line]))


def dedup(rows, piece=True, jac=None, exact=False, small=0, cross=False):
    out, sets, seen_p, seen_t = [], [], set(), set()
    for p, line in rows:                  # cross=True：相似度只与其他片已保留的卜辞比较
        s = set(line) - {"□", "◎"}
        key = tuple(line)
        if piece and p in seen_p:
            continue
        if exact and key in seen_t:
            continue
        if jac is not None and len(s) >= small and any(len(s & t) >= jac * len(s | t) for q, t in sets
                                                       if len(t) >= small and not (cross and q == p)):
            continue
        out.append((p, line)); sets.append((p, s)); seen_p.add(p); seen_t.add(key)
    return out


base = sorted(c for c, v in occ.items() if 16 <= len(v) <= 160)
rules = {
    "片内一条+六成(b476)": dict(piece=True, jac=0.6),
    "片内一条+五成": dict(piece=True, jac=0.5),
    "片内一条+八成": dict(piece=True, jac=0.8),
    "仅片内一条": dict(piece=True),
    "仅六成(不限片)": dict(piece=False, jac=0.6),
    "仅全同文": dict(piece=False, exact=True),
    "片内一条+六成，只比较不少于4字的卜辞": dict(piece=True, jac=0.6, small=4),
}
tables = {k: {c: dedup(occ[c], **kw) for c in base} for k, kw in rules.items()}
ref = tables["片内一条+六成(b476)"]
rr = random.Random(12345)                 # 对照：随机删到与 b476 规则相同的条数
tables["随机删减(同条数)"] = {c: rr.sample(occ[c], len(ref[c])) for c in base}
full = {c: occ[c] for c in base}
kept = Counter(min(len(set(l) - {"□", "◎"}), 6) for c in base for _, l in ref[c])
allc = Counter(min(len(set(l) - {"□", "◎"}), 6) for c in base for _, l in occ[c])
print("B. b476 规则下按可比字数（不计 □ ◎，6 表示 ≥6）的保留比例：",
      " ".join(f"{k}字 {kept[k]}/{allc[k]}" for k in sorted(allc)))
print("B. 基础字数（16-160 次）", len(base), " 按 b476 规则去重后仍不少于 16 条", sum(len(ref[c]) >= 16 for c in base))


def paired(tab, pool, seed, n=60):        # 字和干扰字由 seed 决定；用例按题另设种子抽取
    rc, qs, ans = random.Random(seed), [], []
    for qi, ch in enumerate(rc.sample(pool, n)):
        others = rc.sample([c for c in pool if c != ch], 4)
        order = rc.sample(range(5), 5)
        re = random.Random(seed * 1000 + qi)
        ctx = [[l, l.index("◎")] for _, l in re.sample(tab[ch], 16)]
        groups = [ctx[8:]] + [[[l, l.index("◎")] for _, l in re.sample(tab[c], 8)] for c in others]
        qs.append({"given": ctx[:8], "choices": [groups[k] for k in order]})
        ans.append(order.index(0))
    return qs, ans


print("B. 每行：规则、字数、用例条数 全->去重；不去重 与 去重 两组试卷 1-20 | 21-40（相邻、整条、结合）；结合法 40 份逐份差值的均值±标准误")
for name, tab in tables.items():
    pool = [c for c in base if len(tab[c]) >= 16]
    res = {(s, k): tally([paired(t, pool, s)]) for s in range(1, 41) for k, t in ((0, full), (1, tab))}
    row = [[sum(res[s, k][m] for s in range(lo, lo + 20)) for m in range(3)] for lo in (1, 21) for k in (0, 1)]
    per = [res[s, 1][2] - res[s, 0][2] for s in range(1, 41)]
    m = sum(per) / 40
    se = math.sqrt(sum((x - m) ** 2 for x in per) / 39 / 40)
    tot_f = row[0][2] + row[2][2]
    tot_d = row[1][2] + row[3][2]
    print(f"  {name}: 字 {len(pool)}，用例 {sum(len(full[c]) for c in pool)}->{sum(len(tab[c]) for c in pool)}；"
          f"不去重 {row[0]}|{row[2]}，去重 {row[1]}|{row[3]}；结合 {tot_f}->{tot_d}/2400 "
          f"({tot_f / 24:.1f}%->{tot_d / 24:.1f}%)；每份差 {m:+.2f}±{se:.2f} 题/60", flush=True)

# ---------- C ----------
# 补充：b476 规则，另用编号 41-200（160 份，9600 题）估计三种方法各自的下降，配对设计同上
pool = [c for c in base if len(ref[c]) >= 16]
d = [[], [], []]
for s in range(41, 201):
    a, b = tally([paired(full, pool, s)]), tally([paired(ref, pool, s)])
    for m in range(3):
        d[m].append(b[m] - a[m])
print("C. 编号 41-200，b476 规则，去重减不去重，每份（60 题）平均差±标准误，换算为百分点：")
for name, x in zip(("相邻", "整条", "结合"), d):
    m = sum(x) / len(x)
    se = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))
    print(f"  {name}: {m:+.2f}±{se:.2f} 题/60 = {m / 0.6:+.1f}±{se / 0.6:.1f} 个百分点")
g = [x - y for x, y in zip(d[2], d[0])]
m = sum(g) / len(g)
se = math.sqrt(sum((v - m) ** 2 for v in g) / (len(g) - 1) / len(g))
print(f"  结合与相邻之差的变化（去重后减去重前）: {m / 0.6:+.1f}±{se / 0.6:.1f} 个百分点")

# ---------- D ----------
# 两条规则各自的作用：固定为 b476 规则下的 219 个字（pool 同 C），编号 1-200，只比较结合法
D = {
    "不去重": full,
    "仅片内一条": tables["仅片内一条"],
    "仅六成(不限片)": tables["仅六成(不限片)"],
    "仅六成(只比其他片)": {c: dedup(occ[c], piece=False, jac=0.6, cross=True) for c in base},
    "片内一条+六成(b476)": ref,
}
# b476 规则中，被六成删去的卜辞不登记其片号，同片后面的卜辞仍可保留，所以它不是“仅片内一条”的子集。
# 另做真正的先后两步：先片内一条，再对其结果按六成删。
D["先片内一条再六成"] = {c: dedup(tables["仅片内一条"][c], piece=False, jac=0.6) for c in pool}
# 短卜辞对照：把 b476 规则删去的可比字数 < 4 的卜辞放回（保持语料顺序和重复）
short = lambda l: len(set(l) - {"□", "◎"}) < 4
D["b476+放回短卜辞"] = {c: [r for r in occ[c] if id(r[1]) in {id(x) for _, x in ref[c]} or short(r[1])] for c in pool}
extra = {c: [r for r in ref[c] if id(r[1]) not in {id(x) for _, x in tables["仅片内一条"][c]}] for c in pool}
print("D. b476 规则保留、但“仅片内一条”未保留的用例", sum(map(len, extra.values())), "条，涉及",
      sum(1 for v in extra.values() if v), "个字")
print("D. 219 个字上可比字数 < 4 的用例：不去重", sum(short(l) for c in pool for _, l in full[c]),
      " b476 规则", sum(short(l) for c in pool for _, l in ref[c]))
res = {k: [tally([paired(t, pool, s)])[2] for s in range(1, 201)] for k, t in D.items()}
print(f"D. 固定 {len(pool)} 个字，编号 1-200，结合法答对题数（1-40 | 1-200，共 12000 题）与逐份差值（百分点）：")
for k in D:
    print(f"  {k}: 用例 {sum(len(D[k][c]) for c in pool)}，{sum(res[k][:40])} | {sum(res[k])}")
for a, b in (("仅片内一条", "不去重"), ("片内一条+六成(b476)", "仅片内一条"), ("仅六成(只比其他片)", "不去重"),
             ("仅六成(不限片)", "不去重"), ("片内一条+六成(b476)", "不去重"),
             ("先片内一条再六成", "仅片内一条"), ("先片内一条再六成", "不去重"),
             ("b476+放回短卜辞", "片内一条+六成(b476)")):
    x = [p - q for p, q in zip(res[a], res[b])]
    m = sum(x) / len(x)
    se = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))
    print(f"  {a} 减 {b}: {m / 0.6:+.2f}±{se / 0.6:.2f}")
own = [c for c in base if len(D["仅片内一条"][c]) >= 16]
x = [tally([paired(D["仅片内一条"], own, s)])[2] - tally([paired(full, own, s)])[2] for s in range(1, 201)]
m = sum(x) / len(x)
se = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))
print(f"  对照：仅片内一条用自己的 {len(own)} 个字，编号 1-200，减不去重: {m / 0.6:+.2f}±{se / 0.6:.2f}")
