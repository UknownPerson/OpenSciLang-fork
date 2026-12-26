"""独立重数“叀 …… 用”：叀 之后隔 1–4 个字（按资料的分词单位计）出现“用”。
用法：python -I hui_yong.py problems/oracle-bones/data/corpus.json
"""
import json, sys
from collections import Counter

ANIMALS = set("牛牢犬廌雞彘羊豚牝豖牡豕馬")  # 与原记录相同的 13 个字，便于比较
EXTRA = set("宰羖豭牡牝豝麑鹿兕象虎雉鳥魚羌")  # 灵敏度检查用的其他候选字

corpus = json.load(open(sys.argv[1], encoding="utf-8"))

def unclear(tok):
    return tok == "□" or tok.startswith("[")

rows = []      # (片号, 行号, 叀位置, 中间)
gap = Counter()  # 叀 到第一个 用 的间隔字数（不限 1–4）
multi = Counter()
for piece, lines in corpus:
    for k, line in enumerate(lines):
        for t in line:
            if len(t) > 1 and not t.startswith("["):
                multi[t] += 1
        for i, t in enumerate(line):
            if t != "叀":
                continue
            j = next((j for j in range(i + 1, len(line)) if line[j] == "用"), None)
            if j is not None:
                gap[j - i - 1] += 1
                if 1 <= j - i - 1 <= 4:
                    rows.append((piece, k, i, line[i + 1:j], line))

n = len(rows)
ani = [r for r in rows if set(r[3]) & ANIMALS]
unc = [r for r in rows if any(unclear(t) for t in r[3])]
unc_only = [r for r in unc if not set(r[3]) & ANIMALS]
print("总数", n, "带动物字", len(ani), "含□或[编号]", len(unc), "其中不带动物字", len(unc_only))
print("只含□", sum(1 for r in rows if "□" in r[3] and not any(t.startswith("[") for t in r[3])),
      "只含[编号]", sum(1 for r in rows if "□" not in r[3] and any(t.startswith("[") for t in r[3])),
      "两者都有", sum(1 for r in rows if "□" in r[3] and any(t.startswith("[") for t in r[3])))
c = Counter(a for r in ani for a in set(r[3]) & ANIMALS)
print("各动物字（每处计一次）", sorted(c.items(), key=lambda x: -x[1]))
print("叀 到第一个 用 的间隔分布（0–8）", [(g, gap[g]) for g in range(9)], "间隔>8", sum(v for g, v in gap.items() if g > 8))
# 中间的另一个 叀 —— 两个 叀 共用一个 用
print("中间又有 叀 的", sum(1 for r in rows if "叀" in r[3]))
# 去重：同一片中“中间”相同的只计一次；整条卜辞相同的只计一次
print("按 (片号, 中间) 去重", len({(r[0], tuple(r[3])) for r in rows}),
      "带动物字", len({(r[0], tuple(r[3])) for r in ani}),
      "含不清", len({(r[0], tuple(r[3])) for r in unc}))
print("按 中间 字串去重（全资料）", len({tuple(r[3]) for r in rows}))
# 灵敏度：扩大动物字集合
ext = [r for r in rows if set(r[3]) & (ANIMALS | EXTRA)]
print("扩大动物字集合后", len(ext), "多出的：", [("".join(r[3]), r[0]) for r in ext if not set(r[3]) & ANIMALS])
# 多字分词单位里藏着动物字的情况
print("多字分词单位中含动物字的：", {t: v for t, v in multi.items() if set(t) & (ANIMALS | EXTRA)})
print()
for r in rows:
    tag = ("A" if set(r[3]) & ANIMALS else "-") + ("U" if any(unclear(t) for t in r[3]) else "-")
    print(tag, r[0], "".join(r[3]), "|", "".join(r[4]))
