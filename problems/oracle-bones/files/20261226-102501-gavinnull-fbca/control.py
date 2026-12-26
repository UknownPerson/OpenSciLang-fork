"""对照：“叀……用”中间带动物字的比例，和其他同长度片段相比高不高。
用法：python -I -X utf8 control.py problems/oracle-bones/data/corpus.json
"""
import json, sys
from collections import Counter

ANIMALS = set("牛牢犬廌雞彘羊豚牝豖牡豕馬")
corpus = json.load(open(sys.argv[1], encoding="utf-8"))
has = lambda m: bool(set("".join(m)) & ANIMALS)

target, lens = [], Counter()
before_yong, after_hui, allspans = [], [], Counter()
for piece, lines in corpus:
    for line in lines:
        n = len(line)
        for i, t in enumerate(line):
            if t == "叀":
                j = next((j for j in range(i + 1, n) if line[j] == "用"), None)
                if j is not None and 1 <= j - i - 1 <= 4:
                    target.append(has(line[i + 1:j])); lens[j - i - 1] += 1
                elif j is None:  # 同一行里没有“用”的 叀：取后面 1–4 字
                    for L in range(1, 5):
                        if i + L < n:
                            after_hui.append((L, has(line[i + 1:i + 1 + L])))
            if t == "用":  # “用”前 1–4 字，前面不是 叀
                for L in range(1, 5):
                    k = i - L
                    if k >= 1 and line[k - 1] != "叀" and "叀" not in line[k:i]:
                        before_yong.append((L, has(line[k:i])))
        for L in range(1, 5):  # 全资料所有长度为 L 的片段
            for s in range(0, n - L + 1):
                allspans[(L, has(line[s:s + L]))] += 1

def weighted(rate_by_len):
    tot = sum(lens.values())
    return sum(lens[L] * rate_by_len[L] for L in lens) / tot

def rates(pairs):
    c = Counter(pairs)
    return {L: c[(L, True)] / max(1, c[(L, True)] + c[(L, False)]) for L in range(1, 5)}

print("叀……用 中间带动物字：", sum(target), "/", len(target), f"= {sum(target)/len(target):.3f}", "长度分布", dict(lens))
r_all = {L: allspans[(L, True)] / (allspans[(L, True)] + allspans[(L, False)]) for L in range(1, 5)}
print(f"对照1 全资料同长度片段（按上面长度分布加权）：{weighted(r_all):.3f}")
print(f"对照2 “用”前同长度片段（前面不是叀）：{weighted(rates(before_yong)):.3f}  片段数 {len(before_yong)}")
print(f"对照3 同行无“用”的叀之后同长度片段：{weighted(rates(after_hui)):.3f}  片段数 {len(after_hui)}")
tok = Counter(t for _, ls in corpus for l in ls for t in l)
print("资料中 叀", tok["叀"], "惠", tok["惠"], "唯", tok["唯"], "隹", tok["隹"], "用", tok["用"])
