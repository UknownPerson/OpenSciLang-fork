"""Independent recomputation of the solar-system check in Jiang et al. 2024 (Galaxies 12, 86), §3.
Inputs: JPL approx_pos Table 1 semi-major axes; NASA 'Solar System Temperatures' mean temperatures."""
import math
from itertools import product

AU = 149597870700.0
A_ALB, K = 0.306, 1.13
PLANETS = [  # name, a [au] (JPL Table 1, J2000), NASA mean T [C], NASA mean T [F]
    ("Mercury", 0.38709927, 167, 333), ("Venus", 0.72333566, 464, 867),
    ("Earth", 1.00000261, 15, 59), ("Mars", 1.52371034, -65, -85),
    ("Jupiter", 5.20288700, -110, -166), ("Saturn", 9.53667594, -140, -220),
    ("Uranus", 19.18916464, -195, -320), ("Neptune", 30.06992276, -200, -330)]


def model_K(a_au, T=5772.0, R=6.957e8):
    return K * T * (1 - A_ALB) ** 0.25 * math.sqrt(R / (2 * a_au * AU))


def table(T=5772.0, R=6.957e8):
    rows = []
    for n, a, c, f in PLANETS:
        m = model_K(a, T, R)
        d = abs(m - (c + 273.15))
        mf = (m - 273.15) * 9 / 5 + 32
        rows.append(dict(n=n, mC=m - 273.15, D=d,
                         pC=100 * d / abs(c), pK=100 * d / (c + 273.15),
                         pKm=100 * d / m, pCm=100 * d / abs(m - 273.15),
                         pF=100 * abs(mf - f) / abs(f)))
    return rows


def span(rows, key, drop=("Venus",)):
    v = [(r[key], r["n"]) for r in rows if r["n"] not in drop]
    return min(v), max(v)


print("== main case: T=5772 K, R=6.957e8 m ==")
B = model_K(1.0)
print("model T at 1 au [K]:", round(B, 4), " implied k for Earth 288.15 K at a=1.00000261:",
      round(K * 288.15 / model_K(1.00000261), 4))
rows = table()
print("planet    model_C   |D|_K   %C(NASA)  %K(NASA)  %K(model) %C(model) %F(NASA)")
for r in rows:
    print(f"{r['n']:8s} {r['mC']:8.2f} {r['D']:7.3f} {r['pC']:9.4f} {r['pK']:9.4f} "
          f"{r['pKm']:9.4f} {r['pCm']:9.4f} {r['pF']:9.4f}")
for key in ("pC", "pK", "pKm", "pCm", "pF"):
    lo, hi = span(rows, key)
    print(f"{key:4s} excl. Venus: min {lo[0]:.4f} ({lo[1]})  max {hi[0]:.4f} ({hi[1]})")
lo, hi = span(rows, "pK", drop=("Venus", "Earth"))
print("pK excl. Venus+Earth: min", round(lo[0], 4), lo[1])
lo, hi = span(rows, "pC", drop=())
print("pC incl. Venus: max", round(hi[0], 4), hi[1])

print("\n== habitable zone of the Sun (100 C inner, 0 C outer) ==")
inner, outer = (B / 373.15) ** 2, (B / 273.15) ** 2
print("inner", round(inner, 5), "outer", round(outer, 5), "width", round(outer - inner, 5),
      "midpoint", round((inner + outer) / 2, 5))

print("\n== sensitivity of endpoints (excl. Venus) to solar T and R ==")
for T, R in product((5770, 5772, 5778, 5780), (6.957e8, 6.96e8)):
    rows = table(T, R)
    (cl, cln), (ch, chn) = span(rows, "pC")
    (kl, kln), (kh, khn) = span(rows, "pK")
    print(f"T={T} R={R:.4e}: C-denom {cl:.3f}({cln})-{ch:.3f}({chn}) -> round {round(cl)}-{round(ch)}, "
          f"trunc {int(cl)}-{int(ch)} | K-denom {kl:.3f}({kln})-{kh:.3f}({khn})")
