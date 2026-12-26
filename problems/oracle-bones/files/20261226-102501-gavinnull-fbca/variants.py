"""灵敏度检查：换几种合理的切分/判定方式，看 137/44/32 能否复现。
用法：python -I -X utf8 variants.py problems/oracle-bones/data/corpus.json
"""
import json, re, sys

ANIMALS = set("牛牢犬廌雞彘羊豚牝豖牡豕馬")
corpus = json.load(open(sys.argv[1], encoding="utf-8"))

def chars(line):
    """把一行拼成字串后按字重新切分，[编号] 算一个字（父记录描述的做法）。"""
    return re.findall(r"\[[^\]]+\]|.", "".join(line))

def count(split, lo, hi, unclear, first_after=1):
    tot = ani = unc = 0
    mids = []
    for piece, lines in corpus:
        for line in lines:
            toks = split(line)
            for i, t in enumerate(toks):
                if t != "叀":
                    continue
                j = next((j for j in range(i + first_after, len(toks)) if toks[j] == "用"), None)
                if j is None or not (lo <= j - i - 1 <= hi):
                    continue
                m = toks[i + 1:j]
                tot += 1
                a = bool(set("".join(m)) & ANIMALS)
                ani += a
                unc += any(unclear(x) for x in m)
                mids.append((piece, "".join(m)))
    return tot, ani, unc, mids

std = lambda x: x == "□" or x.startswith("[")
nonbmp = lambda x: std(x) or any(ord(c) > 0xFFFF for c in x)

base = count(lambda l: l, 1, 4, std)
print("分词单位, 隔1-4, □/[编号]           ", base[:3])
ch = count(chars, 1, 4, std)
print("按字重切, 隔1-4, □/[编号]           ", ch[:3])
print("按字重切, 隔1-4, 另算BMP外的字为不清 ", count(chars, 1, 4, nonbmp)[:3])
print("分词单位, 隔1-4, 另算BMP外的字为不清 ", count(lambda l: l, 1, 4, nonbmp)[:3])
print("分词单位, 隔0-3                     ", count(lambda l: l, 0, 3, std)[:3])
print("分词单位, 隔0-4                     ", count(lambda l: l, 0, 4, std)[:3])
print("按字重切, 隔0-3                     ", count(chars, 0, 3, std)[:3])
b = set(base[3]); c = set(ch[3])
print("按字重切后丢掉的：", sorted(b - c))
print("按字重切后多出的：", sorted(c - b))
