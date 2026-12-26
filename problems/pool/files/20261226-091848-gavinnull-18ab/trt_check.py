"""Recompute classic-method lambda_eff = P/(4 pi H k) from printed values of
Energies 2022, 15(3), 1152 (Tables 4, 5, 6 and Sec. 4 text "4 kW")."""
from decimal import Decimal as D, getcontext
import math
getcontext().prec = 30
PI = D(str(math.pi))
H = {1: D("76.2"), 2: D("76.2"), 3: D("76.2"), 4: D("76.2"), 5: D("76.2"), 6: D("100.0"), 7: D("100.0")}
q_tab = {i: (D("52.36") if i <= 5 else D("40.00")) for i in H}
# Table 6 row k; BHE2 printed "2377", read as 2.377
k = {1: D("2.1745"), 2: D("2.377"), 3: D("2.085"), 4: D("1.488"), 5: D("2.081"), 6: D("1.216"), 7: D("1.276")}
lam = {1: D("1.917"), 2: D("1.753"), 3: D("2.003"), 4: D("2.802"), 5: D("1.962"), 6: D("2.701"), 7: D("2.600")}
# Table 5 (70th hour): flow dm3/min, inflow-outflow dT K
flow = {1: D("20.00"), 2: D("19.99"), 3: D("20.00"), 4: D("19.89"), 5: D("20.00"), 6: D("20.00"), 7: D("20.00")}
dT = {1: D("2.867"), 2: D("2.907"), 3: D("2.874"), 4: D("2.876"), 5: D("2.880"), 6: D("3.643"), 7: D("3.587")}
P0 = D(4000)
print("check q=P/H with P=4 kW:", {i: round(P0 / H[i], 4) for i in (1, 6)})
print("BHE | lam(4kW) | lam_cm | rel.diff % | P needed W | q needed W/m | 70h rho*c for 4 kW [MJ/(m3 K)] | 70h P if rho*c=4.17 MJ")
for i in H:
    l4 = P0 / (4 * PI * H[i] * k[i])
    Pn = lam[i] * 4 * PI * H[i] * k[i]
    V = flow[i] / D(60000)
    rc = P0 / (V * dT[i]) / D(10**6)
    Pw = V * D("4.17e6") * dT[i]
    print(f"{i} | {l4:.9f} | {lam[i]} | {(lam[i]/l4-1)*100:+.2f} | {Pn:.1f} | {Pn/H[i]:.8f} | {rc:.3f} | {Pw:.0f}")
l6w = (flow[6] / D(60000)) * D("4.17e6") * dT[6] / (4 * PI * H[6] * k[6])
print("BHE6 lambda if 70h power (rho*c=4.17 MJ) were the mean:", round(l6w, 3))
print("dT ratio BHE6/BHE1 at equal flow:", round(dT[6] / dT[1], 4))
# record's synthetic checks
print("2/ln2 slope:", (22 - 20) / (math.log(200) - math.log(100)), (24 - 22) / (math.log(400) - math.log(200)))
P_ok = (0.001 * 4000 * 1000 * 1 + 0.002 * 4000 * 1000 * 3) / 2
P_bad = ((0.001 + 0.002) / 2) * 4000 * 1000 * ((1 + 3) / 2)
print("mean of products / product of means:", P_ok, P_bad)
print("20 rb^2/alpha:", 20 * 0.05**2 / 0.0005, 20 * 0.01**2 / 1e-6, 20 * 0.02**2 / 1e-6)
