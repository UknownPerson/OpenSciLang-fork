"""Independent exact-arithmetic re-check of the Fig. 5 branching constructions
and the replicate-averaging argument in record legacy-72d49cd9172a.

Standard library only. Inputs are this verifier's own Fig. 5 readings
(digitize_fig5.py, rounded to 0.1 pp), not the original author's values.
Rates r in mol per unit time on a common area; currents j = n_e * r (Faraday
constant omitted); FE = j / J.
"""
from fractions import Fraction as F

NE = {"H2": 2, "CO": 2, "HCOO": 2, "CH3OH": 6, "CH4": 8, "CH3COO": 8, "C2H4": 12, "C2H5OH": 12}
NC = {"H2": 0, "CO": 1, "HCOO": 1, "CH3OH": 1, "CH4": 1, "CH3COO": 2, "C2H4": 2, "C2H5OH": 2}
P = lambda s: F(s) / 100

# own readings (pp): panel -> condition -> (acetate, formate, methanol)
B5 = {("4:1", "6.8"): ("6.0", "78.0", "3.0"), ("4:1", "7.5"): ("15.8", "10.1", "7.1"),
      ("3:1", "6.8"): ("10.0", "60.1", "3.9"), ("3:1", "7.5"): ("29.9", "0", "5.1"),
      ("2:1", "6.8"): ("15.0", "20.0", "10.1"), ("2:1", "7.5"): ("27.9", "0", "10.1"),
      ("1:1", "6.8"): ("30.0", "18.0", "8.0"), ("1:1", "7.5"): ("32.0", "0", "6.0")}
A5 = {("4:1", "6.8"): "6.0", ("4:1", "7.5"): "16.0", ("3:1", "6.8"): "10.0", ("3:1", "7.5"): "30.1",
      ("2:1", "6.8"): "15.1", ("2:1", "7.5"): "28.1", ("1:1", "6.8"): "30.0", ("1:1", "7.5"): "32.1"}
C5 = {("4:1", "HCO3"): "6.0", ("1:1", "HCO3"): "32.1", ("4:1", "PO4"): "5.0",
      ("1:1", "PO4"): "20.0", ("4:1", "Cl"): "9.0", ("1:1", "Cl"): "12.1"}

targets = {}
for k, (x, y, z) in B5.items():
    targets[("5b",) + k] = (P(x), P(y), P(z))
for k, x in A5.items():
    _, y, z = B5[k]
    targets[("5a",) + k] = (P(x), P(y), P(z))
for k, x in C5.items():
    targets[("5c",) + k] = (P(x), F(1, 5), F(1, 20))
assert len(targets) == 22


def finish(r, co_star_after_meth, hcco, bound, f, m, red_to_eth, extra):
    """Add CO/CH4 already in r; check balances and return result dict."""
    co2 = f + m + co_star_after_meth
    carbon_out = sum(NC[p] * v for p, v in r.items())
    assert co2 == carbon_out, "carbon"
    J = sum(NE[p] * v for p, v in r.items())
    # pathway electrons: CO2->HCOO 2, CO2->CO* 2, CO*->CH3OH +4, 2CO*->HCCO* +3,
    # HCCO*->H2CCO* +1, H2CCO*->EtOH +4, HCCO*->C2H4 +5, CO*->CH4 +6, HER 2
    path = (2 * f + 2 * (m + co_star_after_meth) + 4 * m + 3 * hcco + 1 * bound
            + 4 * r["C2H5OH"] + 5 * r["C2H4"] + 6 * r["CH4"] + 2 * r["H2"])
    assert path == J, "electrons"
    assert all(v >= 0 for v in r.values()), "negative rate"
    fe = {p: NE[p] * v / J for p, v in r.items()}
    assert sum(fe.values()) == 1
    assert fe["CH3COO"] / fe["C2H5OH"] == F(2, 3) * r["CH3COO"] / r["C2H5OH"]
    return dict(r=r, J=J, fe=fe, co2=co2, **extra)


def m12(x, y, z, surface):
    a, f, m, e = x / 8, y / 2, z / 6, F(1, 800)
    B = a + 2 * e
    if surface:   # M2: no desorption, direct OH- attack vs reduction, molar odds a : 2e
        acet, eth = B * a / (a + 2 * e), B * 2 * e / (a + 2 * e)
    else:         # M1: reduction vs desorption odds e : (a+e); capture a/(a+e) of desorbed
        red, des = B * e / (a + 2 * e), B * (a + e) / (a + 2 * e)
        acet, eth = des * a / (a + e), red + des * e / (a + e)
    q = F(4, 5)
    hcco = B / q
    coupled = 2 * hcco
    after = coupled / F(4, 5)
    unc = after - coupled
    r = {"HCOO": f, "CH3OH": m, "CH3COO": acet, "C2H5OH": eth, "C2H4": hcco - B,
         "CO": unc / 2, "CH4": unc / 2}
    r["H2"] = (1 - sum(NE[p] * v for p, v in r.items())) / 2
    return finish(r, after, hcco, B, f, m, eth, {})


def m34(x, y, z, odds, q, her_fe, scale):
    a, f, m = x / 8, y / 2, z / 6
    eth = a / odds
    bound = a + eth
    hcco = bound / q
    r = {"HCOO": f, "CH3OH": m, "CH3COO": a, "C2H5OH": eth, "C2H4": hcco - bound, "H2": her_fe / 2}
    resid = 1 - sum(NE[p] * v for p, v in r.items())
    n = resid / 5                       # equimolar CO/CH4: 5 electrons per carbon
    r["CO"] = r["CH4"] = n / 2
    after = 2 * hcco + n
    r = {p: v * scale for p, v in r.items()}
    out = finish(r, after * scale, hcco * scale, bound * scale, f * scale, m * scale, eth * scale,
                 {"q": q, "formate_branch": f / (f + m + after)})
    return out


res = {}
for key, (x, y, z) in targets.items():
    M1, M2 = m12(x, y, z, False), m12(x, y, z, True)
    assert M1["r"] == M2["r"] and M1["fe"] == M2["fe"]
    M3 = m34(x, y, z, 4, F(3, 4) + x / 2, (1 - x) / 20, 1)
    M4 = m34(x, y, z, 6, F(5, 6), F(1, 20), 1 / x)
    assert M4["J"] == 1 / x and M4["r"]["CH3COO"] == F(1, 8)
    assert M4["r"]["C2H5OH"] == F(1, 48) and M4["r"]["C2H4"] == F(7, 240)
    for M in (M1, M3, M4):
        assert M["fe"]["CH3COO"] == x
    res[key] = (M1, M3, M4)
    print(f"{'/'.join(key):14s} x={float(x):.3f}  H2 FE M1={float(M1['fe']['H2']):.3f}"
          f"  CO+CH4 FE M3={float(M3['fe']['CO'] + M3['fe']['CH4']):.3f}"
          f"  M4={float(M4['fe']['CO'] + M4['fe']['CH4']):.3f}")
print("22/22 targets: M1==M2 terminal vectors; carbon, electron, FE-sum and acetate/ethanol checks exact")

worked = m12(F(299, 1000), F(0), F(51, 1000), False)
assert worked["r"]["C2H5OH"] == F(1, 400) and worked["r"]["CH3COO"] / worked["r"]["C2H5OH"] == F(299, 20)
print("worked example 3:1 pH 7.5 (author values): ethanol 1/400, molar ratio 299/20, FE ratio",
      worked["fe"]["CH3COO"] / worked["fe"]["C2H5OH"])

print("\npH pairs (6.8 -> 7.5)")
for panel in ("5a", "5b"):
    for cat in ("4:1", "3:1", "2:1", "1:1"):
        lo, hi = res[(panel, cat, "6.8")], res[(panel, cat, "7.5")]
        x68, x75 = targets[(panel, cat, "6.8")][0], targets[(panel, cat, "7.5")][0]
        t = x68 / x75
        m3ok = (hi[1]["formate_branch"] < lo[1]["formate_branch"] and hi[1]["r"]["H2"] < lo[1]["r"]["H2"]
                and 1 - hi[1]["q"] < 1 - lo[1]["q"])
        m4ok = (hi[2]["r"]["H2"] < lo[2]["r"]["H2"] and hi[2]["r"]["HCOO"] < lo[2]["r"]["HCOO"])
        # 9/10 rerun at pH 7.5
        y, z = targets[(panel, cat, "7.5")][1:]
        M4b = m34(x75, y, z, 6, F(5, 6), F(1, 20), F(9, 10) / x75)
        assert M4b["fe"] == hi[2]["fe"] and M4b["r"]["CH3COO"] == F(9, 80)
        print(f"  {panel} {cat}: threshold t*={t} ({float(t):.4f}); M3 falls={m3ok}; M4 HER&formate current fall={m4ok};"
              f" M4x0.9 acetate 9/80")

print("\nReplicate averaging (synthetic demonstration from the record, equal area and duration)")
J68, x68 = [F(1)] * 3, [F("0.3002")] * 3
x75 = [F("0.2206"), F("0.3206"), F("0.4206")]
mean = lambda v: sum(v) / len(v)
for J75 in ([F(3, 2), F(1), F(1, 2)], [F(1, 2), F(1), F(3, 2)]):
    j68 = mean([J * x for J, x in zip(J68, x68)])
    j75 = mean([J * x for J, x in zip(J75, x75)])
    pooled68 = sum(J * x for J, x in zip(J68, x68)) / sum(J68)
    pooled75 = sum(J * x for J, x in zip(J75, x75)) / sum(J75)
    print(f"  J75={[str(v) for v in J75]}: meanJ ratio={mean(J75) / mean(J68)}, mean x {mean(x68)} -> {mean(x75)},"
          f" mean j_ac {j68} -> {j75}; charge-weighted FE {pooled68} -> {pooled75}")
    assert mean(J75) * pooled75 == j75   # charge-weighted FE makes the threshold exact

print("\nFlip condition at equal mean current: |cov| <= CV_J*Jbar*sd_x, so a reversal needs"
      " CV68*sd68 + CV75*sd75 >= x75 - x68")
for panel, d in (("5a", A5), ("5b", {k: v[0] for k, v in B5.items()})):
    print("  " + panel + " " + ", ".join(f"{c}: {float(P(d[(c, '7.5')]) - P(d[(c, '6.8')])):.3f}"
                                      for c in ("4:1", "3:1", "2:1", "1:1")))
cv, sd = F(1, 10), F(2, 100)   # assumed illustration only; the paper reports no dispersion
k = cv * sd
for c in ("4:1", "3:1", "2:1", "1:1"):
    a68, a75 = P(A5[(c, "6.8")]), P(A5[(c, "7.5")])
    print(f"  5a {c} with assumed CV_J=0.10, sd_x=0.02: indeterminate band t in "
          f"[{float((a68 - k) / (a75 + k)):.4f}, {float((a68 + k) / (a75 - k)):.4f}] around {float(a68 / a75):.4f}")

print("\nReversal far from the threshold (4:1-like means, t*=3/8; illustrative replicates)")
J68, x68 = [F(1, 2), F(1), F(3, 2)], [F(0), F(6, 100), F(12, 100)]
x75 = [F(6, 100), F(16, 100), F(26, 100)]
for J75 in ([F(9, 10), F(6, 10), F(3, 10)], [F(3, 10), F(6, 10), F(9, 10)]):
    j68 = mean([J * x for J, x in zip(J68, x68)])
    j75 = mean([J * x for J, x in zip(J75, x75)])
    print(f"  J75={[str(v) for v in J75]}: meanJ ratio={mean(J75) / mean(J68)}, mean x {mean(x68)} -> {mean(x75)},"
          f" mean j_ac {j68} -> {j75}")
