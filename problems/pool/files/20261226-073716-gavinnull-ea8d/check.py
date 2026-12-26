"""Independent check of Uchiyama et al. (2019) AMT 12, 6465, Table 4 (p. 6475).

Hypothesis H: the 'Sun and moon' row is the Sun rows plus the Moon rows with
five rows removed, every remaining difference e = tau_HSRL - tau_POM unchanged
and equally weighted. Then the removed block R has
  n_R = N_A + N_B - N_U,  S_R = S_A + S_B - S_U,  Q_R = Q_A + Q_B - Q_U,
with S = N * Bias and Q = sum(e^2). Whether R are cross-group duplicates or
any other five rows does not change these identities.
"""
from fractions import Fraction as F
from math import sqrt

# Table 4, units of 1e-4
SUN = (1192, 432, 866)
MOON = (702, 466, 838)
BOTH = (1889, 437, 839)
H = F(1, 2)  # half of the last displayed digit (in 1e-4 units)


def q(n, rmse, mode):
    r = F(rmse) / 10000
    if mode == "N":            # RMSE = sqrt(sum e^2 / N)
        return n * r * r
    if mode == "N-1":          # RMSE = sqrt(sum e^2 / (N-1))
        return (n - 1) * r * r
    raise ValueError(mode)


def removed(mode, dA=0, dB=0, dU=0, bA=0, bB=0, bU=0):
    (nA, bAa, rA), (nB, bBb, rB), (nU, bUu, rU) = SUN, MOON, BOTH
    n = nA + nB - nU
    s = (nA * (bAa + F(bA)) + nB * (bBb + F(bB)) - nU * (bUu + F(bU))) / 10000
    Q = q(nA, rA + F(dA), mode) + q(nB, rB + F(dB), mode) - q(nU, rU + F(dU), mode)
    return n, s, Q


def bias_sd_variant(d=0):
    # RMSE column read as SD about the bias (population): Q = N (SD^2 + Bias^2)
    # d=0: displayed centres; d=H: groups' SD and Bias at lower edge, merged at
    # upper edge (a valid, possibly loose, lower bound on Q_R under rounding)
    tot = 0
    for sign, (n, b, r) in ((1, SUN), (1, MOON), (-1, BOTH)):
        tot += sign * n * (((F(r) - sign * d) / 10000) ** 2 + ((F(b) - sign * d) / 10000) ** 2)
    return tot


print("Table 4 inputs (N, Bias, RMSE):", SUN, MOON, BOTH, "(x1e-4)")
for mode in ("N", "N-1"):
    n, s, Q = removed(mode)
    print(f"[{mode}] centre: n_R={n} S_R={float(s):.6f} Q_R={float(Q):.8f} "
          f"slack Q-S^2/n={float(Q - s * s / n):.8f} rms={sqrt(Q / n):.6f} mean={float(s / n):.6f}")
    # smallest Q_R allowed by RMSE rounding: groups at lower edge, merged at upper edge
    n, _, Qmin = removed(mode, dA=-H, dB=-H, dU=+H)
    n, _, Qmax = removed(mode, dA=+H, dB=+H, dU=-H)
    print(f"[{mode}] rounding: Q_R in [{float(Qmin):.7f}, {float(Qmax):.7f}], "
          f"max|e| >= sqrt(Qmin/5) = {sqrt(Qmin / 5):.7f}")
    # S_R range from Bias rounding
    smin = removed(mode, bA=-H, bB=-H, bU=+H)[1]
    smax = removed(mode, bA=+H, bB=+H, bU=-H)[1]
    print(f"[{mode}] rounding: S_R in [{float(smin):.5f}, {float(smax):.5f}], mean of removed in "
          f"[{float(smin / 5):.4f}, {float(smax / 5):.4f}]")
    # tightness: five equal values e* = sqrt(Qmin/5) need S_R = 5 e* inside the S_R range,
    # and the remaining blocks A-R, B-R (or just A-R if all five come from one group)
    # must keep nonnegative variance.
    estar = sqrt(Qmin / 5)
    print(f"[{mode}] tight? 5*e*={5 * estar:.5f} within S_R range: {float(smin) <= 5 * estar <= float(smax)}")

print("SD-about-bias reading, centres: Q_R =", f"{float(bias_sd_variant()):.6f}",
      " sqrt(Q_R/5) =", f"{sqrt(bias_sd_variant() / 5):.6f}")
print("SD-about-bias reading, rounding: Q_R >=", f"{float(bias_sd_variant(H)):.6f}",
      " max|e| >=", f"{sqrt(bias_sd_variant(H) / 5):.6f}")

# Negative control: plain union (no removal) cannot reproduce the merged row
nA, bA, rA = SUN; nB, bB, rB = MOON
nU = nA + nB
bias_u = (nA * bA + nB * bB) / nU / 10000
rmse_u = sqrt((nA * (rA / 1e4) ** 2 + nB * (rB / 1e4) ** 2) / nU)
print(f"plain union N={nU}: Bias={bias_u:.5f} RMSE={rmse_u:.5f} (table shows 0.0437, 0.0839)")

# Feasibility at the tight point: e = e* five times removed, check remaining blocks
# assuming the five removed rows are cross-group duplicates (in both A and B)
n, s, Q = removed("N", dA=-H, dB=-H, dU=+H)
for name, (N, b, r), d in (("Sun-R", SUN, -H), ("Moon-R", MOON, -H)):
    QA = N * ((F(r) + d) / 10000) ** 2 - Q
    SA = N * F(b) / 10000 - 5 * F(sqrt(Q / 5))
    print(f"{name}: n={N - 5} slack={float(QA - SA * SA / (N - 5)):.5f} (>=0 required)")
bu = (SUN[0] * F(SUN[1]) / 10000 + MOON[0] * F(MOON[1]) / 10000 - 5 * F(sqrt(Q / 5))) / BOTH[0]
print(f"implied merged Bias at tight point = {float(bu):.6f} (displays as {round(float(bu), 4)})")
ru = sqrt((SUN[0] * ((SUN[2] - 0.5) / 1e4) ** 2 + MOON[0] * ((MOON[2] - 0.5) / 1e4) ** 2 - float(Q)) / BOTH[0])
print(f"implied merged RMSE at tight point = {ru:.6f}")
