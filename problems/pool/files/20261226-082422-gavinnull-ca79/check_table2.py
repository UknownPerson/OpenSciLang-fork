"""Recompute the Table 2 rankings of Smirnov et al., Sensors 23 (2023) 7329.

Inputs are transcribed by hand from the published PDF, p. 9, Table 2
(columns L, S12^Glycerol, S12^(Glycerol-H2O), Delta-alpha).  The figure
values at the bottom were read from the embedded raster images of
Figures 6 and 7 (p. 11); see the record for the pixel calibration.
Exact rational arithmetic; standard library only.
"""
from fractions import Fraction as F

# row: (L mm, S12 glycerol dB, D = S12^(Gly-H2O) dB, printed Delta-alpha dB/mm)
T2 = {
    1: (45, "94", "8", "0.18"),
    2: (16, "58", "7", "0.44"),
    3: (16, "67", "12.7", "0.8"),
    4: (37, "75", "29.3", "0.8"),
    5: (16, "53", "8", "0.5"),
    6: (16, "66", "8", "0.5"),
    7: (16, "68", "17.5", "1.1"),
    8: (16, "77", "22.2", "1.4"),
    9: (16, "61", "25", "1.6"),
    10: (16, "56", "18", "1.13"),
    11: (37, "57", "18.3", "0.5"),
}
L = {i: F(r[0]) for i, r in T2.items()}
G = {i: F(r[1]) for i, r in T2.items()}
D = {i: F(r[2]) for i, r in T2.items()}
P = {i: F(r[3]) for i, r in T2.items()}
A = {i: D[i] / L[i] for i in T2}


def top2(x):
    s = sorted(x, key=x.get, reverse=True)
    return s[0], s[1]


def f(q, n=4):
    return f"{float(q):.{n}f}"


# 1. rankings by D and by D/L
a, b = top2(D)
print(f"max D: #{a} {f(D[a],1)} dB; runner-up #{b} {f(D[b],1)} dB")
a, b = top2(A)
print(f"max D/L: #{a} {f(A[a])} dB/mm; runner-up #{b} {f(A[b])} dB/mm")
a, b = top2(P)
print(f"max printed Delta-alpha: #{a} {P[a]}; runner-up #{b} {P[b]}")

# 2. printed Delta-alpha vs D/L (rounding consistency)
for i in T2:
    dec = len(T2[i][3].split(".")[1])
    ok = abs(A[i] - P[i]) <= F(1, 2 * 10**dec)
    print(f"#{i:2d} D/L={f(A[i])} printed={T2[i][3]:>5} {'ok' if ok else 'MISMATCH'}")

# 3. implied water insertion loss for the two modes
for i in (4, 9):
    print(f"#{i}: S12^H2O = S12^Gly - D = {f(G[i] - D[i], 1)} dB")


# 4. worst-case margins with every D shifted by +-e (winner down, others up)
def margin(win, e, per_mm):
    v = lambda i, s: (D[i] + s) / (L[i] if per_mm else 1)
    return v(win, -e) - max(v(i, e) for i in T2 if i != win)


for e in (F(1, 10), F(2, 10), F(1, 1)):
    print(f"e={f(e,1)} dB: raw margin #4 = {f(margin(4, e, False),2)} dB, "
          f"per-mm margin #9 = {f(margin(9, e, True))} dB/mm")
# shift needed to flip each ranking
print("raw: #4 loses first place when e >", f((D[4] - D[9]) / 2, 2), "dB")
others = [i for i in T2 if i != 9]
e_flip = min((D[9] * L[i] - D[i] * L[9]) / (L[i] + L[9]) for i in others)
print("per-mm: #9 loses first place when e >", f(e_flip, 3), "dB")

# 5. contact-length sensitivity: L9 at which #9 ties the runner-up
r = max(others, key=lambda i: A[i])
print(f"per-mm tie with #{r} needs L9 = {f(D[9] / A[r], 2)} mm "
      f"(+{f(100 * (D[9] / A[r] / L[9] - 1), 1)} %)")
print(f"raw tie needs D9 = {f(D[4],1)}, i.e. +{f(D[4]-D[9],1)} dB")

# 6. figure read-outs (dB), Fig. 6 = #9 at 57.5 MHz, Fig. 7 = #4 at 49.5 MHz
FIG = {
    "Fig6 #9 marker lines": (F("-34.53"), F("-60.38")),
    "Fig6 #9 curves at 57.5 MHz": (F("-34.8"), F("-60.1")),
    "Fig7 #4 marker lines": (F("-47.26"), F("-74.22")),
    "Fig7 #4 curves at 49.5 MHz": (F("-47.3"), F("-76.4")),
}
for k, (w, g) in FIG.items():
    print(f"{k}: H2O {f(w,1)}, glycerol {f(g,1)}, difference {f(w-g,1)} dB")
print("Fig 6 and Fig 7 both carry the printed label 'Delta S12 = 29.3 dB'")
