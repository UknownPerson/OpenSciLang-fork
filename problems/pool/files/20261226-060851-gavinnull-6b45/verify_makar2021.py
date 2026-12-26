"""Independent checks of Makar et al. (2021, ACP 21, 12291-12316). Pure standard library.

Usage: python verify_makar2021.py fig4b_points.txt
All inputs are numbers printed in the paper (page numbers in comments) or the
digitized Fig. 4(b) points produced by digitize_fig4b.py.
"""
import math
import sys

LN100 = math.log(100.0)
H = {"cars": 1.5, "mid": 1.9, "trucks": 4.11}                  # p. 12296
E3 = {"cars": (2.4, 1.8), "mid": (6.2, 2.2), "trucks": (14.8, 20.4)}  # Eq. (3): (I(2 m), I(4 m))
P4 = {"cars": 2.43, "mid": 15.58, "trucks": 20.43}             # Eq. (4)/(8) prefactors
K4 = {"cars": 2.40e-2, "mid": 1.18e-1, "trucks": 3.61e-2}      # Eq. (4)/(8) exponents
L = {"cars": 13.56, "mid": 6.25, "trucks": 11.28}              # mixing lengths, p. 12296

print("== 1. Eq. (3) two-point inversion vs printed Eq. (4) ==")
PT, KT = {}, {}
for q, h in H.items():
    i2, i4 = E3[q]
    d2, d4 = (2 - h) ** 2, (4 - h) ** 2
    k = math.log(i2 / i4) / (d4 - d2)
    p = i2 * math.exp(k * d2)
    # rounding band of the 1-decimal Eq. (3) coefficients (+/-0.05)
    ks = [math.log(a / b) / (d4 - d2) for a in (i2 - .05, i2 + .05) for b in (i4 - .05, i4 + .05)]
    PT[q], KT[q] = p, k
    e2 = P4[q] * math.exp(-K4[q] * d2)
    e4 = P4[q] * math.exp(-K4[q] * d4)
    print(f"{q:6s} k_Eq3={k:.6f} [{min(ks):.5f},{max(ks):.5f}] k_print={K4[q]:.4f} k_Eq3/2={k/2:.6f} "
          f"P_Eq3={p:.4f} P_print={P4[q]} P_Eq3*sqrt(2pi)={p*math.sqrt(2*math.pi):.3f}")
    print(f"       printed Eq.(4) at 2 m, 4 m = {e2:.3f}, {e4:.3f}  (Eq. 3: {i2}, {i4}; "
          f"{(e2/i2-1)*100:+.1f}%, {(e4/i4-1)*100:+.1f}%)")
    print(f"       1% heights: h+sqrt(ln100/k_Eq3)={h+math.sqrt(LN100/k):.2f}  h+sqrt(ln100/k_print)="
          f"{h+math.sqrt(LN100/K4[q]):.2f}  sqrt(ln100/k_print)={math.sqrt(LN100/K4[q]):.2f}  printed l={L[q]}")

print("\n== 2. Fig. 4(b): ln K vs -(z-h)^2 for single-class curves ==")
print("Eq. (8): K = 0.4*l*sqrt(E), so a single-class K decays as exp(-(k_E/2)(z-h)^2); k_E = 2*slope.")
pts = {}
for line in open(sys.argv[1], encoding="ascii"):
    if line.startswith("#") or not line.strip():
        continue
    s, z, k, _ = line.split()
    pts.setdefault(s, []).append((float(z), float(k)))


def ols(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
    a0 = my - b * mx
    r2 = 1 - sum((c - a0 - b * a) ** 2 for a, c in zip(x, y)) / sum((c - my) ** 2 for c in y)
    return b, r2


def amp_rmse(data, h, a):
    """Least-squares peak amplitude for K = A exp(-a (z-h)^2) and RMSE in K."""
    g = [(k, math.exp(-a * (z - h) ** 2)) for z, k in data]
    A = sum(k * w for k, w in g) / sum(w * w for k, w in g)
    return A, math.sqrt(sum((k - A * w) ** 2 for k, w in g) / len(g))


amp = {}
for q, h in H.items():
    data = [(z, k) for z, k in pts[q] if k >= 1.0]  # drop tail points below 1 m2/s (pixel quantization)
    b, r2 = ols([-(z - h) ** 2 for z, _ in data], [math.log(k) for _, k in data])
    amp[q] = amp_rmse(data, h, K4[q] / 2)[0]
    print(f"{q:6s} n={len(data)} z={data[0][0]}-{data[-1][0]} m slope={b:.5f} R2={r2:.5f} 2*slope={2*b:.5f} "
          f"2*slope/k_print={2*b/K4[q]:.3f} 2*slope/k_Eq3={2*b/KT[q]:.3f}")
    print(f"       RMSE(K) with exponent in K = k_print/2: {amp_rmse(data, h, K4[q]/2)[1]:.3f}; "
          f"= k_Eq3/2: {amp_rmse(data, h, KT[q]/2)[1]:.3f}; = k_print (sqrt ignored): {amp_rmse(data, h, K4[q])[1]:.3f}")

print("\n== 3. Fig. 4(b) combined curve: mid-sized prefactor 15.58 vs 6.2146 ==")
print("P_m*F_m is fixed by the mid-only peak, so P_m enters only through the lbar weights.")


def comb_res(pm, data):
    P = dict(P4, mid=pm)
    F = {q: (amp[q] / (0.4 * L[q])) ** 2 / P[q] for q in H}  # single-class curves use l_q
    lbar = sum(L[q] * F[q] for q in H) / sum(F.values())
    res = [k - 0.4 * lbar * math.sqrt(sum(P[q] * F[q] * math.exp(-K4[q] * (z - H[q]) ** 2) for q in H))
           for z, k in data]
    return F, lbar, res


rmse = lambda r: math.sqrt(sum(x * x for x in r) / len(r))
for pm in (15.58, PT["mid"]):
    F, lbar, res = comb_res(pm, pts["combined"])
    print(f"P_m={pm:.4f}: F={ {q: round(v, 3) for q, v in F.items()} } lbar={lbar:.3f} "
          f"RMSE={rmse(res):.3f} max|res|={max(map(abs, res)):.3f} positive={sum(r > 0 for r in res)}/{len(res)}")
c = pts["combined"]
best = lambda data: min((rmse(comb_res(p / 100, data)[2]), p / 100) for p in range(500, 6000))
print(f"best-fit P_m (all points): {best(c)[1]:.2f}, RMSE={best(c)[0]:.3f}")
for fit, test in ((c[0::2], c[1::2]), (c[1::2], c[0::2])):
    pb = best(fit)[1]
    print(f"fit on alternate points: P_m={pb:.2f}, held-out RMSE={rmse(comb_res(pb, test)[2]):.3f}")

print("\n== 4. Lowest model layer [0, 49.8 m] mean of Eq. (8), fleet 89.9/4.8/5.3 % (p. 12296) ==")


def layer_mean(F, P, K, Lq, top=49.8, n=20000):
    lbar = sum(Lq[q] * F[q] for q in H) / sum(F.values())
    dz = top / n
    return sum(0.4 * lbar * math.sqrt(sum(P[q] * F[q] * math.exp(-K[q] * ((i + .5) * dz - H[q]) ** 2)
                                          for q in H)) for i in range(n)) / n


fleet = {"cars": .899, "mid": .048, "trucks": .053}
only_mid = {"cars": 0.0, "mid": 1.0, "trucks": 0.0}
for lab, F in (("fleet", fleet), ("mid only", only_mid)):
    print(f"{lab}: printed/Eq.(3)-consistent (l fixed) = {layer_mean(F, P4, K4, L)/layer_mean(F, PT, KT, L):.3f}")

print("\n== 5. Eq. (13), p. 12301 ==")
fc, tke, rho, hveh = 3.08, 2.43 * 3.08, 1.225, 1.5
e13 = tke * rho * hveh * fc  # lane volume / lane area = vehicle height if both use the same length x width
print(f"TKE=2.43*3.08={tke:.4f} (text 7.48); Eq.(13) with volume/area=1.5 m -> {e13:.2f} kg s-3 (text 84.8; ratio {84.8/e13:.3f})")
print(f"10x VKT (F_c=30.8): Eq.(13) -> {2.43*30.8*rho*hveh*30.8:.1f} = {2.43*30.8*30.8/(2.43*3.08*3.08):.0f}x; text 848 = 10x")

print("\n== 6. Table 1 (p. 12295): h_q + sqrt(ln100/slope) ==")
T1 = [("Rao 80.5", 2.0, 2.2452, 3.53), ("Rao 48.3", 2.0, 1.0230, 4.22), ("Kim lead car", 1.5, 4.6431, 2.50),
      ("Kim lead truck", 4.0, 3.6143, 5.13), ("Kim foll car", 1.5, 0.073529, 9.41), ("Kim 2nd car", 1.5, 0.47337, 4.60),
      ("Kim 2nd truck", 4.0, 0.04070, 14.64), ("Woodward pr", 1.5, 0.01916, 17.01), ("Woodward pl", 1.5, 0.01155, 21.46),
      ("Woodward tr", 1.5, 0.012489, 20.70), ("Woodward tl", 1.5, 0.0098094, 23.16), ("Zhang VS1", 1.6, 0.0029165, 41.24),
      ("Zhang VS2", 1.6, 0.005158, 31.38), ("Zhang VS3", 1.6, 0.007298, 26.62), ("Zhang VS4", 1.6, 0.005411, 30.67),
      ("Zhang VS5", 1.6, 0.003478, 37.89)]
for lab, h, s, l in T1:
    c = h + math.sqrt(LN100 / s)
    print(f"{lab:15s} computed={c:7.3f} printed={l:6.2f} diff={l-c:+.3f}")

print("\n== 7. Relative changes, Table 2 North America (p. 12305) vs Abstract / Sec. 3.3 ==")
for lab, a, b in (("NO2 RMSE", 7.089, 5.665), ("NO2 MGE", 4.226, 3.542), ("NO2 IOA", 0.459, 0.546),
                  ("PM2.5 RMSE", 7.933, 7.300), ("O3 RMSE", 13.095, 13.035), ("O3 |MB|", 0.097, 0.080)):
    print(f"{lab:10s} |d|/NoVIT={abs(a-b)/a*100:6.2f}%  |d|/VIT={abs(a-b)/b*100:6.2f}%")

print("\n== 8. IOA vs (1+COE)/2, Tables 2 and 3 ==")
pairs = {"T2 NO2": [(-0.083, .459), (.092, .546), (-.238, .381), (-.029, .486), (-.017, .492), (.142, .571)],
         "T2 PM2.5": [(-.203, .399), (-.143, .429), (-.431, .285), (-.281, .360), (-.188, .406), (-.146, .427)],
         "T2 O3": [(.239, .619), (.242, .621), (.144, .572), (.153, .577), (.229, .615), (.232, .616)],
         "T3 NO2": [(.059, .530), (.121, .560), (.348, .674), (.350, .675)],
         "T3 PM2.5": [(-.077, .462), (-.061, .467), (-.463, .269), (-.234, .383)],
         "T3 O3": [(.146, .573), (.146, .573), (.190, .595), (.191, .596)]}
bad = [(g, c, i) for g, ps in pairs.items() for c, i in ps if abs(i - (1 + c) / 2) > 0.00075]
print(f"{sum(map(len, pairs.values()))} pairs, outside rounding bound 0.00075: {bad}")
