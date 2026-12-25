#!/usr/bin/env python3
"""查询用例：一个字的上下文，以及与哪些已释读的字用法相近。只使用 Python 标准库。

  python3 problems/oracle-bones/tools/usage.py signs             列出未释读的字及其出现次数
  python3 problems/oracle-bones/tools/usage.py show 7b9lf        列出包含该字的全部卜辞
  python3 problems/oracle-bones/tools/usage.py piece H7008       列出该片的全部卜辞
  python3 problems/oracle-bones/tools/usage.py find 戎于          查找包含指定文字的卜辞
  python3 problems/oracle-bones/tools/usage.py near 7b9lf [个数]  列出用法最相近的已释读字，并用抽样检验稳定性
"""
import json, math, random, sys
from collections import Counter
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / "tools"))
from lib import saved, tr, use

ENGLISH = """Search the inscriptions: the contexts of a character, and deciphered characters used in similar ways. Standard library only.

  python3 problems/oracle-bones/tools/usage.py signs             list undeciphered characters and how often they occur
  python3 problems/oracle-bones/tools/usage.py show 7b9lf        list every inscription containing the character
  python3 problems/oracle-bones/tools/usage.py piece H7008       list every inscription on the piece
  python3 problems/oracle-bones/tools/usage.py find 戎于          find inscriptions containing the text
  python3 problems/oracle-bones/tools/usage.py near 7b9lf [N]    list deciphered characters with the most similar usage, with a stability check
"""
DATA = Path(__file__).resolve().parent.parent / "data" / "corpus.json"


def corpus():
    return json.loads(DATA.read_text(encoding="utf-8"))


def norm(name):
    return name if len(name) == 1 or name.startswith("[") else f"[{name}]"


def occurrences(pieces):
    """字 -> [(片号, 整条卜辞, 位置)]"""
    out = {}
    for piece, lines in pieces:
        for line in lines:
            for i, ch in enumerate(line):
                if ch != "□":
                    out.setdefault(ch, []).append((piece, line, i))
    return out


def features(contexts):
    """contexts: [(整条卜辞, 位置)]，返回前后各两个字的计数，不含残缺（□）。"""
    f = Counter()
    for line, i in contexts:
        for d in (-2, -1, 1, 2):
            j = i + d
            ch = line[j] if 0 <= j < len(line) else ("^" if j < 0 else "$")
            if ch != "□":
                f[(d, ch)] += 1 if abs(d) == 1 else 0.5
    return f


def weights(all_features):
    df = Counter(k for f in all_features for k in f)
    n = len(all_features)
    return {k: math.log(1 + n / v) for k, v in df.items()}


def similarity(a, b, w):
    va = {k: math.sqrt(v) * w.get(k, 1) for k, v in a.items()}
    vb = {k: math.sqrt(v) * w.get(k, 1) for k, v in b.items()}
    dot = sum(v * vb[k] for k, v in va.items() if k in vb)
    na = math.sqrt(sum(v * v for v in va.values()))
    nb = math.sqrt(sum(v * v for v in vb.values()))
    return dot / (na * nb) if na and nb else 0.0


def near(target, top=10, minimum=8, seed=0):
    occ = occurrences(corpus())
    feats = {c: features([(l, i) for _, l, i in v]) for c, v in occ.items() if len(v) >= minimum and len(c) == 1}
    w = weights(list(feats.values()))
    mine = [(l, i) for _, l, i in occ[target]]

    def rank(ctx):
        f = features(ctx)
        return sorted(((similarity(f, g, w), c) for c, g in feats.items() if c != target), reverse=True)

    full = rank(mine)[:top]
    rng, keep = random.Random(seed), Counter()
    for _ in range(20):
        half = rng.sample(mine, max(1, len(mine) // 2))
        keep.update(c for _, c in rank(half)[:top])
    return [(c, round(s, 3), keep[c]) for s, c in full]


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("signs", "show", "piece", "find", "near") or (sys.argv[1] != "signs" and len(sys.argv) < 3):
        sys.exit(tr(__doc__, ENGLISH))
    cmd = sys.argv[1]
    if cmd == "signs":
        occ = occurrences(corpus())
        rows = sorted(((len(v), c) for c, v in occ.items() if c.startswith("[")), reverse=True)
        print("  ".join(f"{c}×{n}" for n, c in rows if n >= 3))
        often = sum(n >= 3 for n, _ in rows)
        print(tr(f"共 {len(rows)} 个字未释读，其中 {often} 个出现 3 次以上。附有字形图的 8 个字见 problems/oracle-bones/README.md",
                 f"{len(rows)} undeciphered characters, {often} of which occur 3 times or more. Images of 8 of them are in problems/oracle-bones/README.md"))
        return
    if cmd == "piece":
        lines = dict(corpus()).get(sys.argv[2])
        if not lines:
            sys.exit(tr(f"资料中没有 {sys.argv[2]}", f"{sys.argv[2]} is not in the data"))
        return print("\n".join(f"{sys.argv[2]}「{''.join(l)}」" for l in lines))
    if cmd == "find":
        rows = [(p, "".join(l)) for p, lines in corpus() for l in lines if sys.argv[2] in "".join(l)]
        for p, l in rows[:200]:
            print(f"{p}「{l}」")
        return print(tr(f"共 {len(rows)} 条，{len({p for p, _ in rows})} 片", f"{len(rows)} inscriptions on {len({p for p, _ in rows})} pieces") + (tr("，只列出前 200 条", "; only the first 200 are listed") if len(rows) > 200 else ""))
    target = norm(sys.argv[2])
    if cmd == "show":
        rows = occurrences(corpus()).get(target)
        if not rows:
            sys.exit(tr(f"资料中没有 {target}", f"{target} is not in the data"))
        for piece, line, i in rows:
            print(f"{piece}「{''.join(line)}」")
        n, m = len(rows), len({r[0] for r in rows})
        print(tr(f"共 {n} 次，{m} 片。引用时请照录原文，可以节选。\n□ 表示残缺；[7b9lf] 表示未释读的字。\n查看图片：",
                 f"{n} occurrences on {m} pieces. Quote the original text exactly; excerpts are allowed.\n□ marks a damaged character; [7b9lf] marks an undeciphered one.\nView the image: ")
              + f"python3 problems/oracle-bones/tools/picture.py {rows[0][0]} {target.strip('[]')}")
    else:
        print(tr("字  相似度  稳定性（用一半用例重复计算 20 次，仍排在前列的次数；低于 15 次不宜作为依据）",
                 "character  similarity  stability (times it stays near the top in 20 runs on half of the examples; below 15, do not use it as evidence)"))
        for c, s, k in near(target, int(sys.argv[3]) if len(sys.argv) > 3 else 10):
            print(c, f"{s:.3f}", f"{k}/20")


if __name__ == "__main__":
    # Windows 的默认编码无法输出部分汉字
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    use(saved())
    main()
