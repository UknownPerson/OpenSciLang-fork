"""独立复核 zhou-bu-rong：逐条扫描 corpus.json，不跨条、不补字。
用法（仓库根目录）：python3 problems/oracle-bones/files/20261226-122413-gavinnull-7de1/scan.py
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
ROOT = Path(__file__).resolve().parents[2]
corpus = json.loads((ROOT / "data" / "corpus.json").read_text(encoding="utf-8"))
items = [(pid, line) for pid, lines in corpus for line in lines]


def text(line):
    return "".join(line)


def find_seq(seq):
    n = len(seq)
    return [(pid, line) for pid, line in items
            if any(line[i:i + n] == seq for i in range(len(line) - n + 1))]


def show(title, seq):
    hits = find_seq(seq)
    print(f"{title} {''.join(seq)}: {len(hits)} 条 / {len({p for p, _ in hits})} 片")
    for pid, line in hits:
        print(f"  {pid}「{text(line)}」")


# 1. 帚的总数、所在片数、后一项分布
zhou = [(pid, line, i) for pid, line in items for i, t in enumerate(line) if t == "帚"]
print(f"帚：{len(zhou)} 处，{len({p for p, _, _ in zhou})} 片")
nxt = Counter(line[i + 1] if i + 1 < len(line) else "<条末>" for _, line, i in zhou)
print("帚后一项（前 15）：", nxt.most_common(15))

# 2. 帚后紧跟否定/虚词的情况
NEG = ["不", "弗", "勿", "亡", "毋", "弜", "其", "允"]
for w in NEG:
    show("帚+", ["帚", w])

# 3. 戎前一项分布，以及否定词 + 戎
rong_prev = Counter(line[i - 1] if i > 0 else "<条首>"
                    for _, line in items for i, t in enumerate(line) if t == "戎")
print("戎前一项：", rong_prev.most_common())
for seq in (["不", "戎"], ["弗", "戎"], ["戎", "不"], ["勿", "戎"], ["戎", "于"]):
    show("序列", seq)

# 4. 帚 Y / 帚好 Y / 帚不 Y / 帚好不 Y 四格（Y = 帚不 后的那一项）
def cells(y):
    return {k: sorted({p for p, _ in find_seq(s)}) for k, s in
            (("帚Y", ["帚", y]), ("帚好Y", ["帚", "好", y]),
             ("帚不Y", ["帚", "不", y]), ("帚好不Y", ["帚", "好", "不", y]))}

for y in ("往", "戎"):
    print("Y =", y, cells(y))

# 5. 一般化：语料中所有 “帚 X 不 Y”（X、Y 各一项），看是否同时有 帚Y、帚XY、帚不Y
combos = Counter()
for pid, line in items:
    for i in range(len(line) - 3):
        if line[i] == "帚" and line[i + 2] == "不":
            combos[(line[i + 1], line[i + 3])] += 1
print("帚X不Y 组合：", len(combos))
for (x, y), c in sorted(combos.items()):
    have = [bool(find_seq(s)) for s in (["帚", y], ["帚", x, y], ["帚", "不", y])]
    print(f"  X={x} Y={y} 次数={c} 帚Y={have[0]} 帚XY={have[1]} 帚不Y={have[2]}")

# 6. 对照：单字主语 + 不 + 动词 的常见程度（王不、沚不 等），以及 “不往” 前一项
for w in ("王", "沚", "子", "帚好"):
    seq = list(w) if w != "帚好" else ["帚", "好"]
    print(f"{w}不：{len(find_seq(seq + ['不']))} 条")
bw_prev = Counter(line[i - 2] if i > 1 else "<条首>"
                  for _, line in items for i in range(1, len(line))
                  if line[i] == "往" and line[i - 1] == "不")
print("“不往”前一项：", bw_prev.most_common())

if "--piece" in sys.argv:
    for pid in sys.argv[sys.argv.index("--piece") + 1:]:
        for p, line in items:
            if p == pid:
                print(pid, text(line))
