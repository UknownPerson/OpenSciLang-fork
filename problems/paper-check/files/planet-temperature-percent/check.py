from math import sqrt

if not __debug__:
    raise SystemExit("run without -O or -OO")

AU, RSUN, TSUN = 149597870.7, 695700.0, 5772.0  # km, km, K (IAU 2015 nominal Sun)
ALBEDO, K = 0.306, 1.13                         # Section 2.6

def t_surf(a, T=TSUN, R=1.0, k=K, albedo=ALBEDO):
    """Eq. (1) in K; a in au, T in K, R in solar radii."""
    if not (a > 0 and T > 0 and R > 0 and k > 0 and 0 <= albedo < 1):
        raise ValueError("outside the domain of Eq. (1)")
    return k*T*(1-albedo)**.25*sqrt(R*RSUN/(2*a*AU))

def orbit(t, T=TSUN, R=1.0):
    """Distance (au) where Eq. (1) gives surface temperature t (K)."""
    return (t_surf(1.0, T, R)/t)**2

# JPL approximate elements, Table 1, a (au); NASA mean temperature (deg C)
planets = {"Mercury": (0.38709927, 167), "Venus": (0.72333566, 464),
           "Earth": (1.00000261, 15), "Mars": (1.52371034, -65),
           "Jupiter": (5.20288700, -110), "Saturn": (9.53667594, -140),
           "Uranus": (19.18916464, -195), "Neptune": (30.06992276, -200)}
scales = {"C": lambda t: t-273.15, "K": lambda t: t,
          "F": lambda t: 1.8*(t-273.15)+32}
spread = {}
for s, f in scales.items():
    gap = {n: abs(f(t_surf(a))-f(c+273.15))/abs(f(c+273.15))
           for n, (a, c) in planets.items() if n != "Venus"}
    spread[s] = min(gap.values()), max(gap.values())
    print(s, {n: round(100*g, 1) for n, g in gap.items()})
assert [int(100*g) for g in spread["C"]] == [6, 37]     # Uranus, Mars
assert spread["K"][0] < .005 and spread["K"][1] < .31   # Earth, Saturn
assert spread["F"][0] < .04                             # Earth

venus = t_surf(planets["Venus"][0])
assert 273.15 < venus < 373.15                          # flagged "In HZ"
k_venus = (464+273.15)/t_surf(planets["Venus"][0], k=1)
need = 1-(1-ALBEDO)*(k_venus/3.17)**4
print("Venus", venus-273.15, "C; k at A=0.306:", k_venus, "; A for k=3.17:", need)
assert abs(k_venus-2.47) < .01 and .74 < need < .75

inner, outer = orbit(373.15), orbit(273.15)
print("Sun HZ", inner, outer, "width", outer-inner, "mid", (inner+outer)/2)
assert round(outer-inner, 2) == .51 and round((inner+outer)/2, 2) == .85
assert round((15+273.15)/t_surf(1.00000261, k=1), 2) == K

# Boundaries scale as R*T^2: +1% in T moves both by +2.01%, +1% in R by +1%.
assert abs(orbit(373.15, 1.01*TSUN)/inner-1.0201) < 1e-12
assert abs(orbit(273.15, R=1.01)/outer-1.01) < 1e-12
for bad in ((0,), (1, -1), (1, TSUN, 0)):
    try:
        t_surf(*bad)
    except ValueError:
        continue
    raise AssertionError(bad)
