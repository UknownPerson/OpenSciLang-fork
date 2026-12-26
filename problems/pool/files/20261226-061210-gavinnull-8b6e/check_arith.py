# Re-derivation of printed-number checks for Jeong et al. (2025), Ocean Sci. 21, 2085-2099.
# Inputs are the values printed in Sect. 3.1, 3.2, 3.3, 4 and Table 3. Python stdlib only.
import math

H = 0.005  # half unit in the last printed digit (two decimals)


def box(v, h=H):
    return f"[{v - h:.3f}, {v + h:.3f}]"


print("== Sect. 3.3 budget: Sum = STERO + BARY + GIA ==")
stero, bary, gia, s = 0.73, 1.85, -0.11, 2.57
lo = (stero - H) + (bary - H) + (gia - H)
hi = (stero + H) + (bary + H) + (gia + H)
print(f"components sum {stero + bary + gia:.2f}, rounding range [{lo:.3f}, {hi:.3f}]; printed Sum {s} range {box(s)}")
print(f"STERO+BARY = {stero + bary:.2f}; GIA/Sum = {gia / s:+.4f} = {100 * gia / s:+.2f} % (text: '0.04 %')")
q_hi = math.sqrt(0.345 ** 2 + 0.025 ** 2 + 0.005 ** 2)
print(f"quadrature of component errors: {math.hypot(0.34, 0.02):.4f}, upper rounding bound {q_hi:.4f} (printed 0.35)")

print("== Sect. 3.3 VLM_local ==")
obs, eo, es = 5.27, 0.46, 0.35
d = s - obs
print(f"Sum - OBS = {d:+.2f}, rounding range [{d - 2 * H:+.3f}, {d + 2 * H:+.3f}]; printed VLM_local -2.67 range {box(-2.67)}")
print(f"same pair printed earlier in Sect. 3.3: '2.70 +/- 0.58'; quadrature sqrt(0.46^2+0.35^2) = {math.hypot(eo, es):.4f}")
# Var(b1 - b2) = s1^2 + s2^2 - 2 rho s1 s2 ; rho = correlation of the two trend estimates
for rho in (-0.5, -0.12, 0.0, 0.3, 0.7):
    print(f"  rho(trend estimates) = {rho:+.2f} -> SE(diff) = {math.sqrt(eo**2 + es**2 - 2 * rho * eo * es):.3f}")
rho_lo = (0.465 ** 2 + 0.355 ** 2 - 0.595 ** 2) / (2 * 0.465 * 0.355)
rho_hi = (0.455 ** 2 + 0.345 ** 2 - 0.605 ** 2) / (2 * 0.455 * 0.345)
print(f"  SE 0.60 (0.595-0.605) needs rho in [{rho_hi:+.3f}, {rho_lo:+.3f}] (negative, not reported in the paper)")
tot = 0.22 + 0.28 - 2.67
print(f"VLM_total check: 0.22 + 0.28 - 2.67 = {tot:+.2f}, quadrature {math.sqrt(0.14**2 + 0.64**2 + 0.60**2):.4f} (printed -2.17 +/- 0.89)")
print(f"with Sum - OBS instead: {0.22 + 0.28 + d:+.2f} +/- {math.sqrt(0.14**2 + 0.64**2 + math.hypot(eo, es)**2):.4f}")

print("== Sect. 4 vs Sect. 3.3 ==")
print(f"OBS - Satellite = {5.27 - 2.76:.2f} +/- {math.hypot(0.46, 0.41):.4f} (Sect. 3.3 prints 2.51 +/- 0.62; Sect. 4 prints 'approximately 2.67')")

print("== Sect. 3.2 Taylor statistics ==")
# centred RMSE^2 = so^2 + sm^2 - 2 r so sm ; minimum over sm >= 0:
#   r > 0: so^2 (1 - r^2) at sm = r so ; r <= 0: so^2 at sm = 0
def crmse(so, sm, r):
    return math.sqrt(so * so + sm * sm - 2 * r * so * sm)


def max_so(rmse, r):
    return rmse / math.sqrt(1 - r * r) if r > 0 else rmse


v = [crmse(a, b, c) for a in (0.155, 0.165) for b in (0.095, 0.105) for c in (0.705, 0.715)]
print(f"Satellite: so=0.16, sm=0.10, r=0.71 -> centred RMSE {crmse(0.16, 0.10, 0.71):.4f} (rounding range {min(v):.4f}-{max(v):.4f}); text 0.04")
print(f"  RMSE 0.04 (<=0.045) with r 0.71 (rounding range 0.705-0.715, upper bound used) needs so <= {max_so(0.045, 0.715):.4f} m for any sm")
for name, r, rm in (("HYCOM full period", -0.08, 0.10), ("HYCOM-S 2018-2022", -0.39, 0.12)):
    print(f"  {name}: r={r}, RMSE={rm} -> needs so(paired sample) <= {max_so(rm + H, r + H):.3f} m")
print("  so reported in the paper: 0.16 m (daily, whole I-ORS record); no SD is reported for the 2018-2022 subset")

print("== Sect. 3.1 / Table 3 integer counts ==")
tot_pts, nan, rem, good = 1_011_584, 165_702, 886_128, 793_034
bad = 1725 + 2052 + 33_383 + 56_024
print(f"Table 3 bad flags sum {bad:,} (text 93,184); 1,011,584 - 165,702 = {tot_pts - nan:,} (text 886,128)")
print(f"793,034 + 93,184 = {good + bad:,}; + NaN = {good + bad + nan:,}; 20-yr 10-min grid 2003-2022 = {7305 * 144:,}")
