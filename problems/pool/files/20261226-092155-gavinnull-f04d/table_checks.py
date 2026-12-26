"""Arithmetic checks on numbers printed in Guinaldo et al. (2023), Ocean Sci. 19, 629-647.
All inputs are transcribed from the publisher PDF (Tables 1-2 p. 636, Sects. 2.4.1, 3, 4.2, 5)."""
from datetime import date

# Table 1 (1 Jun-31 Aug) and Table 2 (31 Jul-13 Aug)
T1 = {"EC": dict(mean=17.6, max=18.7, amean=1.4, amax=2.2),
      "BB": dict(mean=20.3, max=21.8, amean=1.3, amax=2.4),
      "NWM": dict(mean=26.1, max=28.3, amean=2.6, amax=4.3)}
T2 = {"EC": dict(mean=18.5, amean=1.5, amax=2.1, max=19.2, weekly=0.7),
      "BB": dict(mean=21.5, amean=1.2, amax=2.0, max=22.2, weekly=0.2),
      "NWM": dict(mean=27.6, amean=3.1, amax=3.6, max=28.0, weekly=0.4)}
TEXT_PCT = {"EC": 70, "BB": 20, "NWM": 15}

print("1) Subset maximum vs full-summer maximum (same definition in both captions)")
for b in T1:
    gap_min = (T2[b]["max"] - 0.05) - (T1[b]["max"] + 0.05)
    agap_min = (T2[b]["amax"] - 0.05) - (T1[b]["amax"] + 0.05)
    print(f"  {b:3s} SST max T2-T1 = {T2[b]['max'] - T1[b]['max']:+.1f} (min after rounding {gap_min:+.2f});"
          f" anomaly max T2-T1 = {T2[b]['amax'] - T1[b]['amax']:+.1f} (min {agap_min:+.2f})")

print("2) Table 2 internal: (max SST - mean SST) vs (max anomaly - mean anomaly)")
print("   equal by construction if both maxima are spatial means of pixel-wise maxima"
      " with one climatology field (plot_sst_cartopy.py L102, L104)")
for b in T2:
    d1 = T2[b]["max"] - T2[b]["mean"]
    d2 = T2[b]["amax"] - T2[b]["amean"]
    print(f"  {b:3s} {d1:.1f} vs {d2:.1f}  (difference {d1 - d2:+.1f}; rounding allows up to +-0.2)")

print("3) Weekly variation percentage p = dA / (A_hw - dA)")
for b in T2:
    A, d = T2[b]["amean"], T2[b]["weekly"]
    p = d / (A - d) * 100
    lo = (d - 0.05) / ((A + 0.05) - (d - 0.05)) * 100
    hi = (d + 0.05) / ((A - 0.05) - (d + 0.05)) * 100
    alt = d / A * 100
    print(f"  {b:3s} p = {p:5.1f} % (rounding range {lo:5.1f}-{hi:5.1f} %), text {TEXT_PCT[b]} %;"
          f" dA/A_hw = {alt:4.1f} %")

print("4) Heatwave day counts")
def n(a, b):
    return (b - a).days + 1
s3 = [n(date(2022, 6, 15), date(2022, 6, 19)), n(date(2022, 7, 11), date(2022, 7, 25)),
      n(date(2022, 7, 31), date(2022, 8, 13))]
s44 = [s3[0], n(date(2022, 7, 12), date(2022, 7, 25)), s3[2]]
print(f"  Sect. 3 windows {s3} -> {sum(s3)} d (text: 33 d); with 12-25 July {s44} -> {sum(s44)} d")

print("5) Sect. 5 statements vs tables")
for lab, s5, ref in [("NWM Aug heatwave peak anomaly", 3.9, "T2 max anomaly 3.6 / T1 4.3"),
                     ("EC mean summer anomaly", 1.5, "T1 1.4 (T2 1.5)"),
                     ("EC max anomaly 'in August'", 2.2, "T1 2.2 / T2 2.1"),
                     ("BB mean SST anomaly", 1.2, "T1 1.3, abstract 1.3 (T2 1.2)"),
                     ("BB peak", 2.4, "T1 2.4")]:
    print(f"  {lab:32s} Sect. 5 = {s5}  vs  {ref}")

print("6) Latent heat of vaporization, COARE 3.0 form Lv = (2.501 - 0.00237 T) MJ/kg")
for t in (17.6, 20.3, 26.1, 28.3):
    lv = 2.501 - 0.00237 * t
    print(f"  T = {t:4.1f} C: Lv = {lv:.4f} MJ/kg; paper 2.26 differs by {(2.26 - lv) / lv * 100:+.2f} %")
print(f"  literal Eq. (4) factor at 26.1 C (rho 1025/1.20, g/kg, Lv): "
      f"{1025 / 1.20 * 1000 * 2.26 / (2.501 - 0.00237 * 26.1):.3e}")
