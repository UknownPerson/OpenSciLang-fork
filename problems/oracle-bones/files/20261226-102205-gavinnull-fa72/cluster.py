"""按字重抽样的置信区间：40 份题只用 252 个字，同一个字会反复出现。
用法：在仓库最上层运行  python problems/oracle-bones/files/20261226-102205-gavinnull-fa72/cluster.py problems/oracle-bones/files/20261226-102205-gavinnull-fa72"""
import random, sys
from collections import defaultdict
sys.path.insert(0, sys.argv[1])
import check, exam
sys.stdout.reconfigure(encoding="utf-8")
occ = {}
for _, lines in check.DATA:
    for line in lines:
        for ch in set(line):
            if len(ch) == 1 and ch != "□":
                occ[ch] = occ.get(ch, 0) + 1
pool = sorted(c for c, v in occ.items() if 16 <= v <= 160)
per = defaultdict(list)
for seed in range(1, 41):
    chars = random.Random(seed).sample(pool, 60)  # exam.make 的第一次抽样
    qs, ans = exam.make(random.Random(seed))
    for c, q, a in zip(chars, qs, ans):
        per[c].append(check.pick(q)[0] == a)
keys = sorted(per)
tot = sum(len(per[c]) for c in keys)
print("字数", len(keys), "题数", tot, "正确率", round(sum(sum(per[c]) for c in keys) / tot, 4))
rng, boots = random.Random(0), []
for _ in range(2000):
    s = [rng.choice(keys) for _ in keys]
    boots.append(sum(sum(per[c]) for c in s) / sum(len(per[c]) for c in s))
boots.sort()
print("按字重抽样 95% 区间", round(boots[50], 6), round(boots[1949], 6))
acc = sorted((sum(v) / len(v), c, len(v)) for c, v in per.items())
print("最差 8 个字", [(c, n, round(a, 2)) for a, c, n in acc[:8]])
print("全对的字数", sum(a == 1 for a, _, _ in acc))

# 配对去重比较的标准误：每题差值 = 原字表答对 - 去重字表答对
diff, exams = defaultdict(list), []
for seed in range(1, 41):
    r = [[check.pick(q)[0] == a for q, a in zip(*check.make_paired(seed, occ))] for occ in (check.OCC, check.OCC_D)]
    d = [int(o) - int(x) for o, x in zip(*r)]
    for c, v in zip(random.Random(seed).sample(check.SHARED, 60), d):  # make_paired 的第一次抽样
        diff[c].append(v)
    exams.append(sum(d) / 60)
allv = [v for vs in diff.values() for v in vs]
n, m = len(allv), sum(allv) / len(allv)
se_q = (sum((v - m) ** 2 for v in allv) / (n - 1) / n) ** 0.5
me = sum(exams) / 40
se_e = (sum((e - me) ** 2 for e in exams) / 39 / 40) ** 0.5
keys, rng, boots = sorted(diff), random.Random(0), []
for _ in range(2000):
    s = [rng.choice(keys) for _ in keys]
    boots.append(sum(sum(diff[c]) for c in s) / sum(len(diff[c]) for c in s))
mb = sum(boots) / len(boots)
se_c = (sum((b - mb) ** 2 for b in boots) / (len(boots) - 1)) ** 0.5
boots.sort()
print("配对差值", round(m, 5), "按题标准误", round(se_q, 5), "按试卷标准误", round(se_e, 5))
print("按字分组", len(keys), "组，重抽标准误", round(se_c, 5), "95% 区间", round(boots[50], 5), round(boots[1949], 5))
