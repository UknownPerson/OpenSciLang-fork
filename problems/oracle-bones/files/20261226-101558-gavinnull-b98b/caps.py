#!/usr/bin/env python3
"""各档原题（每组 1/2/4/8 条）的完整题与缩至 1x1 的答对数，两组合计。用法：python3 caps.py 仓库根目录"""
import random, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "problems/oracle-bones/tools"))
sys.path.insert(0, str(root / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reliability as R
from depth import scores, cut, first

sys.stdout.reconfigure(encoding="utf-8")
for dec in (False, True):
    occ = R.examples(dec)
    for size in R.SIZES:
        full = one = 0
        for number in (1, 2):
            qs, ans, chars = R.make(random.Random(f"{number}-{size}-{dec}"), occ, size)
            full += sum(R.combined(q) == k for q, k in zip(qs, ans))
            one += sum(first(scores(*cut(q, 1, 1))) == k for q, k in zip(qs, ans))
        print("deciphered" if dec else "undeciphered", size, chars, "1x1", one, "full", full, flush=True)
