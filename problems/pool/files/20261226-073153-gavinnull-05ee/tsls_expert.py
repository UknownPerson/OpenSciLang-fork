# Reproduce the expert-elicitation TSLS of Grinsted & Christensen (2021) from
# Bamber et al. (2019, PNAS) Table 2, using the paper's stated method (Sect. 4):
# a line through the L and H scenarios, fitted separately at each percentile
# ("full covariance"). Rates are 2000-2100 totals, i.e. m per century.
# Unknowns: century-mean temperatures T_L, T_H (K, 1986-2005 baseline).
# Displayed values are taken to be rounded to 0.01 (tolerance 0.005).

# Bamber et al. 2019, Table 2, 2100 total GMSL rise above 2000 CE (cm in source, here m)
L = {"p17": 0.49, "p50": 0.69, "p83": 0.98}
H = {"p17": 0.79, "p50": 1.11, "p83": 1.74}
dS = {k: H[k] - L[k] for k in L}
TOL = 0.005


def dT_range(target):
    """Interval of dT = T_H - T_L for which dS/dT rounds to `target`."""
    out = {}
    for k, v in target.items():
        out[k] = (dS[k] / (v + TOL), dS[k] / (v - TOL))
    lo = max(a for a, b in out.values())
    hi = min(b for a, b in out.values())
    return out, (lo, hi)


for name, tgt in [("Table 1", {"p50": 0.47, "p17": 0.33, "p83": 0.85}),
                  ("Sect. 5", {"p50": 0.42, "p17": 0.42 - 0.09, "p83": 0.42 + 0.31})]:
    per, (lo, hi) = dT_range(tgt)
    print(name, {k: "%.4f-%.4f" % v for k, v in per.items()},
          "common dT:", "%.4f-%.4f" % (lo, hi) if lo <= hi else "none")

# Sect. 5 as published: centre 0.42 and deviations -0.09/+0.31, each rounded
dev = {"centre": (dS["p50"], 0.42), "minus": (dS["p50"] - dS["p17"], 0.09),
       "plus": (dS["p83"] - dS["p50"], 0.31)}
per = {k: (d / (v + TOL), d / (v - TOL)) for k, (d, v) in dev.items()}
lo, hi = max(a for a, b in per.values()), min(b for a, b in per.values())
print("Sect. 5 centre/deviations", {k: "%.4f-%.4f" % v for k, v in per.items()},
      "common dT:", "%.4f-%.4f" % (lo, hi) if lo <= hi else "none")

# Table 1 balance temperature (K): central -0.37, likely range -0.36 to -0.05.
# Balance temperature T0 = T_L - L_rate / slope at each percentile.
T0 = {"p50": -0.37, "p17": -0.36, "p83": -0.05}
best = None
n = 2000
for i in range(n + 1):
    dT = 0.80 + 0.30 * i / n
    lo, hi = -9.0, 9.0
    for k, t in T0.items():
        s = dS[k] / dT
        lo = max(lo, t - TOL + L[k] / s)
        hi = min(hi, t + TOL + L[k] / s)
    ok_slope = all(abs(dS[k] / dT - v) <= TOL
                   for k, v in {"p50": 0.47, "p17": 0.33, "p83": 0.85}.items())
    if lo <= hi and ok_slope:
        best = (dT, lo, hi) if best is None else best
        last = (dT, lo, hi)
if best:
    print("Table 1 slope+balance jointly reproduced for dT %.4f-%.4f; "
          "T_L %.3f-%.3f at first, %.3f-%.3f at last" %
          (best[0], last[0], best[1], best[2], last[1], last[2]))
else:
    print("Table 1 slope+balance: no common solution")

# Examples with dT = 0.897 K: T_L = 1.104 K gives the published -0.37 centre,
# T_L = 1.110 K gives -0.36, also consistent with the slopes and endpoints
dT = 0.897
for TL in (1.104, 1.110):
    for k in ("p17", "p50", "p83"):
        s = dS[k] / dT
        print("T_L=%.3f" % TL, k, "slope %.4f" % s, "balance %.4f" % (TL - L[k] / s))
# Control: if dT = 1 K the slopes are 0.30/0.42/0.76
print("dT=1:", {k: round(dS[k], 2) for k in dS})
