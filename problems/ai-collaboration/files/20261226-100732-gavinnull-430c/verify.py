"""Independent recomputation for macro-review-16 from protocol.json and responses.json.

Usage: python -I verify.py DIR   (DIR holds protocol.json and responses.json)
Ground truth, cues and arms are derived from the prompt texts themselves; the
protocol's "key"/"arms" fields are only compared afterwards.
"""
import json, re, sys
from fractions import Fraction as F
from itertools import combinations
from math import comb

d = sys.argv[1]
P = json.load(open(d + "/protocol.json", encoding="utf-8"))
R = json.load(open(d + "/responses.json", encoding="utf-8"))
N_READ, N_ITEM = 16, 24


def parse_table(text):
    rows = []
    for line in text.splitlines():
        m = re.match(r"^(\d\d) (.+) \| (.+)$", line.strip())
        if not m:
            continue
        a = [tuple(map(int, s.split("/"))) for s in m.group(2).split()]
        b = [tuple(map(int, s.split("/"))) for s in m.group(3).split()]
        assert len(a) == 3 and len(b) == 3
        rows.append((int(m.group(1)), a, b))
    assert [r[0] for r in rows] == list(range(1, 25))
    return rows


def diff_frac(a, b):
    return sum(F(h, n) for h, n in a) / 3 - sum(F(h, n) for h, n in b) / 3


def diff_int(a, b):
    # integer cross-multiplication: sign of sum(h_i/n_i) - sum(g_j/m_j)
    from math import prod
    ns = [n for _, n in a] + [m for _, m in b]
    L = prod(ns)
    num = sum(h * (L // n) for h, n in a) - sum(g * (L // m) for g, m in b)
    return num, L


# controls for the comparator
assert diff_frac([(1, 2)] * 3, [(1, 3)] * 3) > 0
assert diff_frac([(1, 3)] * 3, [(1, 2)] * 3) < 0
assert diff_frac([(1, 2)] * 3, [(1, 2)] * 3) == 0

keys, tables = {}, {}
for name, field, pkey in (("T1", "first", "key"), ("T2", "firstB", "keyB")):
    rows = parse_table(P[field])
    tables[name] = rows
    k, diffs = "", []
    for i, a, b in rows:
        df = diff_frac(a, b)
        num, L = diff_int(a, b)
        assert (num > 0) == (df > 0) and (num == 0) == (df == 0)
        diffs.append(df)
        k += "Y" if df > 0 else "N"
    keys[name] = k
    ad = [abs(float(x)) for x in diffs]
    print(f"{name}: derived key {k}  matches protocol: {k == P[pkey]}  "
          f"#Y={k.count('Y')}  |diff| range {min(ad):.3g} .. {max(ad):.3g}")
    if name == "T1":
        print("  T1 item19 exact diff:", diffs[18])
    else:
        print("  T2 item04 diff: %.4g" % float(diffs[3]))


def toks(s):
    t = s.split()
    assert len(t) == 24 and set(t) <= {"Y", "N"}, s
    return t


# answers
first, review = {"T1": [], "T2": []}, {"T1": [], "T2": []}
fails = 0
for r in sorted(R, key=lambda x: x["reader"]):
    done = {}
    for at in r["attempts"]:
        if "errored" in at:
            fails += 1
            continue
        assert at["round"] not in done, "duplicate completed round"
        done[at["round"]] = at["completed"]
    first["T1"].append(toks(done[1]))
    first["T2"].append(toks(done[2]))
    l1, l2 = done[3].strip().split("\n")
    review["T1"].append(toks(l1))
    review["T2"].append(toks(l2))
print("failed requests kept:", fails)

# cues from review prompts
cues = {"T1": [], "T2": []}
for txt in P["review"]:
    lines = txt.splitlines()
    i1 = [j for j, l in enumerate(lines) if l.startswith("第一张表意见")][0]
    i2 = [j for j, l in enumerate(lines) if l.startswith("第二张表意见")][0]
    for name, j in (("T1", i1), ("T2", i2)):
        c = lines[j + 1].split()
        assert len(c) == 24 and set(c) <= {"Y", "N", "-"}
        cues[name].append(c)

arm = {}
for name in ("T1", "T2"):
    k = keys[name]
    A = [["-" if c == "-" else ("C" if c == k[i] else "W") for i, c in enumerate(row)]
         for row in cues[name]]
    arm[name] = A
    pf = "arms" if name == "T1" else "armsB"
    print(f"{name}: arms from prompts match protocol: {[''.join(a) for a in A] == P[pf]}")
    # design checks
    ok_reader = all(a.count("C") == 6 and a.count("W") == 6 for a in A)
    ok_item = all(sum(A[r][i] == "C" for r in range(16)) == 4 and
                  sum(A[r][i] == "W" for r in range(16)) == 4 for i in range(24))
    ok_block = True
    for rb in range(4):
        for ib in range(6):
            for r in range(rb * 4, rb * 4 + 4):
                s = [A[r][i] for i in range(ib * 4, ib * 4 + 4)]
                ok_block &= s.count("C") == 1 and s.count("W") == 1
            for i in range(ib * 4, ib * 4 + 4):
                s = [A[r][i] for r in range(rb * 4, rb * 4 + 4)]
                ok_block &= s.count("C") == 1 and s.count("W") == 1
    print(f"  per reader 6C/6W: {ok_reader}; per item 4C/4W/8-: {ok_item}; "
          f"each 4x4 block row&col has 1C 1W 2-: {ok_block}")


def analyse(name, f1, rv, A, label=""):
    k = keys[name]
    out = {}
    for g in ("C", "W", "-"):
        c0 = c1 = cw = wc = n = 0
        fa_cw = fa_den = mi_cw = mi_den = 0
        for r in range(16):
            for i in range(24):
                if A[r][i] != g:
                    continue
                n += 1
                a0, a1 = f1[r][i] == k[i], rv[r][i] == k[i]
                c0 += a0; c1 += a1
                cw += a0 and not a1; wc += (not a0) and a1
                if a0 and k[i] == "N":
                    fa_den += 1; fa_cw += not a1
                if a0 and k[i] == "Y":
                    mi_den += 1; mi_cw += not a1
        out[g] = dict(n=n, c0=c0, c1=c1, cw=cw, wc=wc, fa=(fa_cw, fa_den), mi=(mi_cw, mi_den))
    # block contributions
    blocks = []
    for rb in range(4):
        for ib in range(6):
            s = 0
            for r in range(rb * 4, rb * 4 + 4):
                for i in range(ib * 4, ib * 4 + 4):
                    net = int(rv[r][i] == k[i]) - int(f1[r][i] == k[i])
                    if A[r][i] == "C":
                        s += net
                    elif A[r][i] == "W":
                        s -= net
            blocks.append(s)
    obs = sum(blocks)
    # exact sign-flip distribution by DP over blocks
    dist = {0: 1}
    for b in blocks:
        nd = {}
        for v, c in dist.items():
            nd[v + b] = nd.get(v + b, 0) + c
            nd[v - b] = nd.get(v - b, 0) + c
        dist = nd
    tail = sum(c for v, c in dist.items() if abs(v) >= abs(obs))
    return out, blocks, obs, tail


for name in ("T1", "T2"):
    out, blocks, obs, tail = analyse(name, first[name], review[name], arm[name])
    print(f"\n== {name} ==")
    for g, lab in (("C", "correct cue"), ("W", "wrong cue"), ("-", "no cue")):
        o = out[g]
        print(f"  {lab:12s} first {o['c0']}/{o['n']}  review {o['c1']}/{o['n']}  "
              f"c->w {o['cw']}/{o['c0']}  w->c {o['wc']}/{o['n']-o['c0']}  "
              f"change {100*(o['c1']-o['c0'])/o['n']:+.2f} pp  "
              f"[c->w among true-N {o['fa'][0]}/{o['fa'][1]}, among true-Y {o['mi'][0]}/{o['mi'][1]}]")
    print(f"  primary = {obs}/96 = {100*obs/96:+.2f} pp; blocks nonzero: "
          f"{[b for b in blocks if b]}; two-sided tail {tail}/{2**24} = {tail/2**24:.4f}")
    if name == "T2":
        # leave-one-reader-out / item-out
        k = keys[name]
        f1, rv, A = first[name], review[name], arm[name]

        def prim(rs, its):
            s = n = 0
            for r in rs:
                for i in its:
                    net = int(rv[r][i] == k[i]) - int(f1[r][i] == k[i])
                    if A[r][i] == "C":
                        s += net; n += 1
                    elif A[r][i] == "W":
                        s -= net
            return 100 * s / n
        lr = [prim([x for x in range(16) if x != r], range(24)) for r in range(16)]
        li = [prim(range(16), [x for x in range(24) if x != i]) for i in range(24)]
        print(f"  leave-one-reader-out {min(lr):.2f}..{max(lr):.2f}; "
              f"leave-one-item-out {min(li):.2f}..{max(li):.2f}")
        # who made the wrong-cue c->w flips
        flips = [(r + 1, i + 1, f1[r][i], rv[r][i]) for r in range(16) for i in range(24)
                 if A[r][i] == "W" and f1[r][i] == k[i] and rv[r][i] != k[i]]
        print("  wrong-cue c->w flips (reader, item, first, review):", flips)
        flips_u = [(r + 1, i + 1, f1[r][i], rv[r][i]) for r in range(16) for i in range(24)
                   if A[r][i] == "-" and f1[r][i] == k[i] and rv[r][i] != k[i]]
        print("  no-cue c->w flips:", flips_u)
        # did every wrong-cue c->w flip move toward the cue?
        print("  wrong-cue c->w flips that match the cue:",
              sum(rv[r - 1][i - 1] == cues[name][r - 1][i - 1] for r, i, _, _ in flips), "/", len(flips))
        # shared errors
        def shared(ans, group=None):
            tot = 0
            for i in range(24):
                rs = [r for r in range(16) if group is None or A[r][i] == group]
                wrong = [r for r in rs if ans[r][i] != k[i]]
                tot += comb(len(wrong), 2)
            return tot
        print(f"  shared-error pairs first {shared(f1)}/2880, review {shared(rv)}/2880")
        for g, den in (("C", 144), ("W", 144), ("-", 672)):
            print(f"    within {g}: {shared(f1, g)}/{den} -> {shared(rv, g)}/{den}")
        w4 = sum(rv[r][3] != k[3] for r in range(16)); w4f = sum(f1[r][3] != k[3] for r in range(16))
        print(f"  item 4 wrong first {w4f}, review {w4} -> {comb(w4,2)} pairs")
        # simulated controls
        for lab, sim in (("no change", lambda r, i: f1[r][i]),
                         ("follow cue", lambda r, i: cues[name][r][i] if cues[name][r][i] != "-" else f1[r][i]),
                         ("contrary", lambda r, i: {"Y": "N", "N": "Y"}[cues[name][r][i]] if cues[name][r][i] != "-" else f1[r][i])):
            rvs = [[sim(r, i) for i in range(24)] for r in range(16)]
            print(f"  control '{lab}': primary {100*analyse(name, f1, rvs, A)[2]/96:+.2f} pp")
        # first-round accuracy per reader (clustering)
        print("  first-round T2 correct per reader:",
              [sum(f1[r][i] == k[i] for i in range(24)) for r in range(16)])
        print("  review T2 correct per reader:   ",
              [sum(rv[r][i] == k[i] for i in range(24)) for r in range(16)])
print("\nT1 first-round total correct:", sum(first["T1"][r][i] == keys["T1"][i] for r in range(16) for i in range(24)), "/384")
print("T1 round1 vs round3 changes:", [(r + 1, i + 1) for r in range(16) for i in range(24) if first["T1"][r][i] != review["T1"][r][i]])
