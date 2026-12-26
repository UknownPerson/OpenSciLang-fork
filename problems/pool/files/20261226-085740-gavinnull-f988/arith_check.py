"""Independent arithmetic for Meng et al. (2021) Eqs. (1)-(2), (8), (12) and Fig. 3 labels. Exact fractions."""
from fractions import Fraction as F
import math
import statistics as st

# Eqs. (1)-(2) as printed: Y* = muX - (Y + muY) C_Y ; C_Y = rho sX sY (sigma read as sample SD)
Y = [F("0.17"), F("0.25"), F("0.33")]
X = Y[:]
mu = sum(Y) / 3
s = F("0.08")
assert sum((y - mu) ** 2 for y in Y) / 2 == s ** 2
c_print, c_ols = 1 * s * s, 1 * s / s
eq1_unit = [mu - (y + mu) * 1 for y in Y]
eq12 = [mu - (y + mu) * c_print for y in Y]
ols = [mu + (y - mu) * c_ols for y in Y]
print("C printed", c_print, float(c_print), "C_OLS", c_ols, "ratio", c_ols / c_print)
print("Eq1 gain 1:", [float(v) for v in eq1_unit], "mean", float(sum(eq1_unit) / 3))
print("Eq1+2:", [float(v) for v in eq12], "mean", float(sum(eq12) / 3),
      "SD", float(st.stdev([float(v) for v in eq12])), "corr", st.correlation([float(v) for v in X], [float(v) for v in eq12]))
print("OLS form returns X:", ols == X)
# percent units: printed gain scales by 100^2, OLS gain invariant
print("printed gain in percent units", (1 * 8 * 8), "vs fraction", float(c_print), "ratio", 8 * 8 / c_print)

# Eq. (8) on a 5x5 block (coarse SM 35 %), then the sm_tvdi.pro rule: SM>60 or <0 -> mean of the rest
tv = [F(1, 20)] + [F(13, 20)] * 24
w = [1 - t for t in tv]
mw = sum(w) / 25
sm = [35 * x / mw for x in w]
rest = [v for v in sm if 0 <= v <= 60]
rep = [sum(rest) / len(rest) if (v > 60 or v < 0) else v for v in sm]
print("Eq8 mean", float(sum(sm) / 25), "wet cell", float(sm[0]), "after rule", float(sum(rep) / 25),
      "change", sum(rep) / 25 - 35, float(sum(rep) / 25 - 35))

# Fig. 3: if y = a x + b is OLS on the same pairs as Bias = mean(y - x), then xbar = (b - Bias)/(1 - a)
for p, a, b, bias, ub in [("a", "0.727", "0.03", "-0.057", "0.056"), ("b", "0.766", "0.027", "-0.063", "0.036"),
                          ("c", "0.896", "0.01", "-0.027", "0.048")]:
    a, b, bias, ub = map(F, (a, b, bias, ub))
    xbar = (b - bias) / (1 - a)
    print(f"Fig3{p}: implied xbar={float(xbar):.4f}, ybar=xbar+bias={float(xbar + bias):.4f}, "
          f"RMSE=sqrt(ub^2+bias^2)={math.sqrt(ub ** 2 + bias ** 2):.6f}")

# Medians vs means (Fig. 4 text distinguishes box medians from 'mean R > 0.64')
A = [0.50, 0.54, 0.56, 0.58, 0.60]
B = [0.50, 0.54, 0.56, 0.84, 0.86]
print("A median/mean", st.median(A), round(st.mean(A), 3), "B median/mean", st.median(B), round(st.mean(B), 3))

# Grid control
print("cols", (F("135.15") - F("73.45")) / F("0.05"), "rows", (F("53.55") - F("18.10")) / F("0.05"),
      "float32 bytes", 1234 * 709 * 4, "months Jul2002-Dec2018", 6 + 16 * 12)
