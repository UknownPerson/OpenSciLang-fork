"""Four cells suffice for the 120 s counterexample. Standalone, Python 3.9+.
Data: J. Kmec, M. Šír, T. Fürst, R. Vodák (2023), Zenodo 7657002 v4,
https://doi.org/10.5281/zenodo.7657002, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
The numbers below are a subset of the archived doubles, in round-trip notation.
Member paths and digests are listed under field.bin and f404.bin in ranges.tsv.
kmec_labels.py checks them against the CSV subset or the original MAT data.
"""
from decimal import Decimal as D, localcontext

# (row,column) -> randomPerm from Fig3 (d), S60, P60 [Pa], S120, P120 [Pa]
# Fig4_initialsaturation_0.0400.mat, intrinsicpermeability_(d), one-based.
CELLS = {
    (200, 82): (0.34875806548557076, 0.045401205930318086, -702.9218325429433, 0.05, -697.3063259059268),
    (199, 82): (0.344853664859382, 0.04012443394488438, -710.2450961848924, 0.040702767164844174, -709.3890837096627),
    (200, 81): (0.30901598309258776, 0.04525962773127645, -703.1051022152265, 0.049787024040207975, -697.5528981903362),
    (200, 83): (0.3757362551994904, 0.04549597390614752, -702.7995293417173, 0.05, -697.3063251793882),
}
CENTER = (200, 82)
SRC = "2.293577981651376e-10"   # PorousMediaFlow.m L31, m^2
PAPER = "2.294e-10"             # HESS Table 1, m^2


def demonstration(number):
    # Work in pressure gradients (Pa/m) and conductance per gradient (m^2/(Pa s)).
    h, por, visc, k0 = map(number, (".0025", ".35", ".0009", SRC))
    initial, cap = number(".04"), number(".05")
    m = number(523)/623
    data = {place: tuple(number(str(v)) for v in row) for place, row in CELLS.items()}
    factor = 1/(por*h)
    flow = []
    for minute in range(3):
        mobility, pressure = {}, {}
        for place, row in data.items():
            s = row[2*minute-1] if minute else initial
            pressure[place] = row[2*minute] if minute else number(0)  # uniform initially
            # All four raw randomPerm values are positive.
            kr = s**number(".8") * (1-(1-s**(1/m))**m)**2
            mobility[place] = k0*(1+row[0])*kr/visc

        # Three signed inward fluxes. Only the upper face has a gravity term.
        def inward(place):
            drive = (pressure[place]-pressure[CENTER])/h
            if place[0] == 199:
                drive += 9810
            return (mobility[place]*mobility[CENTER])**number(".5") * drive

        top, left, right = [inward(key) for key in ((199,82), (200,81), (200,83))]
        u = top + left + right
        flow.append(u)
        if number is D:
            print(f"t={60*minute:3d} s  top,left,right (all INWARD), u [m/s]",
                  *(f"{x:.13e}" for x in (top, left, right, u)))
            if minute:
                trial = data[CENTER][2*minute-1] + u*factor/64000
                b = mobility[CENTER]*(9810 + pressure[CENTER]/h)
                source = max(trial + b*factor/64000, min(trial, cap))
                default = max(trial + b*factor/64000, min(trial, number("1.05")))
                if source != min(cap,trial) or default != trial:
                    raise ValueError("unexpected one-step comparison")
                print(f"  +15.625 us: T={trial:.17f} R(.05)={source:.17f} R(1.05)={default:.17f}")
    first, second = (30*factor*(a+b) for a,b in zip(flow, flow[1:]))
    estimate = initial + first + second
    s60, s120 = data[CENTER][1], data[CENTER][3]
    restarted = s60 + second
    printed = initial + (first+second)*number(PAPER)/k0
    if not (s120 == cap and estimate < cap < restarted and printed > cap):
        raise ValueError("cap and precision controls failed")
    if number is D:
        for label, value in (
            ("60s estimate", initial+first), ("60s archive", s60),
            ("60-120s increment", second), ("120s archive", s120),
            ("120s cumulative trial", estimate), ("threshold shortfall", cap-estimate),
            ("120s reset trial", restarted), ("120s Table 1 trial", printed),
            ("kappa at crossing [m^2]", k0*(cap-initial)/(first+second)),
            ("per-depth shortfall [m^2]", (cap-estimate)*por*h*h),
            ("initial zero-flux step scale [S]", flow[0]*factor/64000),
        ):
            print(f"{label}: {value:.16g}")
    return estimate


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 55
        decimal = demonstration(D)
        binary = demonstration(float)
        print("binary64:", repr(binary))
        print("absolute difference from 55-digit arithmetic:",
              f"{abs(D.from_float(binary)-decimal):.6g}")
        if abs(D.from_float(binary)-decimal) > D("1e-14"):
            raise ValueError("precision cross-check failed")
