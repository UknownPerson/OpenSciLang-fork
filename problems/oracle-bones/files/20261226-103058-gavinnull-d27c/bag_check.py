"""独立重做：整条卜辞用字（不计位置）与前后两字方法，在旧测试 exam.make 的 40 份试卷上比较。
用法（在仓库根目录运行，各约 5 秒）：
  python problems/oracle-bones/files/20261226-103058-gavinnull-d27c/bag_check.py 1    （或 21）
自写相似度（未调用 usage.similarity / weights / features），题目仍由 exam.make 生成。"""
import math, random, sys
from collections import Counter
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "problems/oracle-bones/tools"))
import exam
from usage import corpus

DATA = corpus()
exam.corpus = lambda: DATA  # 只读一次资料，题目与原程序相同


def bag(group):
    """每条卜辞中出现过的字各计 1 次，去掉残缺 □ 和隐去的 ◎。"""
    c = Counter()
    for line, _ in group:
        c.update(set(line) - {"□", "◎"})
    return c


def near2(group):
    """前后各两个字：紧邻计 1，隔一字计 0.5；越界记作 ^ / $；残缺不计。"""
    c = Counter()
    for line, i in group:
        for d in (-2, -1, 1, 2):
            j = i + d
            t = line[j] if 0 <= j < len(line) else ("^" if j < 0 else "$")
            if t != "□":
                c[(d, t)] += 1.0 if abs(d) == 1 else 0.5
    return c


def cos(bags, sqrt=True, idf=True):
    n = len(bags)
    df = Counter(k for b in bags for k in b)
    w = {k: (math.log(1 + n / v) if idf else 1.0) for k, v in df.items()}
    vec = [{k: (math.sqrt(v) if sqrt else v) * w[k] for k, v in b.items()} for b in bags]
    norm = [math.sqrt(sum(x * x for x in v.values())) for v in vec]
    out = []
    for v, nv in zip(vec[1:], norm[1:]):
        dot = sum(x * v[k] for k, x in vec[0].items() if k in v)
        out.append(dot / (norm[0] * nv) if norm[0] and nv else 0.0)
    return out


def argmax(s):
    return s.index(max(s))


start = int(sys.argv[1])
right, both, diff = Counter(), Counter(), Counter()
dup_q = dup_right = ties = 0
ctl = random.Random(12345)
# 被隐去的字：exam.make 的第一次随机调用是 rng.sample(pool, 60)，用同一种子重抽即得
lines_with = Counter(ch for _, ls in DATA for l in ls for ch in set(l) if len(ch) == 1 and ch != "□")
pool = sorted(c for c, v in lines_with.items() if 16 <= v <= 160)
ALL = {tuple(l) for _, ls in DATA for l in ls}
for seed in range(start, start + 20):
    qs, ans = exam.make(random.Random(seed))
    hidden = random.Random(seed).sample(pool, 60)
    for ch, q, a in zip(hidden, qs, ans):
        assert all(tuple(ch if c == "◎" else c for c in l) in ALL for l, _ in q["given"])
        groups = [q["given"], *q["choices"]]
        sb = cos([bag(g) for g in groups])
        sn = cos([near2(g) for g in groups])
        r = {
            "bag": argmax(sb) == a,
            "near": argmax(sn) == a,
            "sum": argmax([x + y for x, y in zip(sb, sn)]) == a,
            "bag_raw_noidf": argmax(cos([bag(g) for g in groups], sqrt=False, idf=False)) == a,
            "random_guess": ctl.randrange(5) == a,  # 阴性对照
        }
        right.update(k for k, v in r.items() if v)
        both[(r["near"], r["bag"])] += 1
        diff[ch] += r["near"] - r["bag"]
        ties += sb.count(max(sb)) > 1
        # 同文卜辞：给定组与正确组中有完全相同的（隐去后）卜辞
        given = {tuple(l) for l, _ in q["given"]}
        if any(tuple(l) in given for l, _ in q["choices"][a]):
            dup_q += 1
            dup_right += r["bag"]
print(f"seeds {start}-{start + 19}: 1200 questions")
for k, v in right.items():
    print(f"  {k}: {v} ({v / 1200:.1%})")
print(f"  (near ok, bag ok) counts: {dict(both)}")
print(f"  near wrong & bag right: {both[(False, True)]}; near right & bag wrong: {both[(True, False)]}")
print(f"  bag top-score ties: {ties}")
print(f"  questions whose correct group repeats an identical given line: {dup_q}; bag right on them: {dup_right}")
keys = sorted(diff)
boot = random.Random(7)
bs = sorted(sum(diff[boot.choice(keys)] for _ in keys) for _ in range(5000))
print(f"  pool {len(pool)} chars, {len(keys)} distinct hidden; near minus bag = {sum(diff.values())}, "
      f"bootstrap over hidden chars 95% CI [{bs[124]}, {bs[4874]}]")
