"""给 reliability.py 用：从标准输入读题，按整条卜辞用字（不计位置）作答。"""
import json, math, sys
from collections import Counter

def bag(group):
    c = Counter()
    for line, _ in group:
        c.update(set(line) - {"□", "◎"})
    return c

def cos(bags):
    n = len(bags)
    df = Counter(k for b in bags for k in b)
    w = {k: math.log(1 + n / v) for k, v in df.items()}
    vec = [{k: math.sqrt(v) * w[k] for k, v in b.items()} for b in bags]
    nm = [math.sqrt(sum(x * x for x in v.values())) for v in vec]
    return [sum(x * v.get(k, 0) for k, x in vec[0].items()) / (nm[0] * m) if nm[0] and m else 0.0 for v, m in zip(vec[1:], nm[1:])]

qs = json.load(sys.stdin)
out = []
for q in qs:
    s = cos([bag(g) for g in [q["given"], *q["choices"]]])
    out.append(s.index(max(s)))
print(json.dumps(out))
