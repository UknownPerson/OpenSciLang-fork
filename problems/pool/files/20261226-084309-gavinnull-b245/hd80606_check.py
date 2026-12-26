# Independent check of HD 80606 b RV numbers.
# Inputs: Moutou et al. 2009 (A&A 498, L5; arXiv:0902.4457) Table 1;
# Ananyeva et al. 2023 (Atmosphere 14, 353) Table A2 row 125;
# NASA Exoplanet Archive "ps" table, Stassun et al. 2017 row.
# Standard library only. Run: python hd80606_check.py
from math import sin, cos, tan, atan, sqrt, pi, radians
import random

GM_SUN = 1.3271244e20      # m^3 s^-2, IAU 2015 B3 nominal
GM_JUP = 1.2668653e17      # m^3 s^-2, IAU 2015 B3 nominal
DAY = 86400.0

# Moutou et al. 2009 Table 1 central values
P, K, e, w_deg, i_deg, Ms = 111.436, 472.0, 0.934, 300.6, 89.6, 0.98
T0, Tt, Te = 2454424.857, 2454876.27, 2454424.736   # periastron, transit, eclipse (BJD)
w, inc = radians(w_deg), radians(i_deg)

# 1) Constant of Ananyeva eq. (2) vs. the value implied by IAU GM
c_iau = (2*pi*GM_SUN/DAY)**(1/3) * GM_JUP/GM_SUN
print("1) K constant from IAU GM: %.3f (eq. 2 uses 203.25)" % c_iau)

def msini_small(P, K, e, Ms, c=203.25):
    """m sin i [MJ], planet mass neglected in (M*+m)."""
    return K*sqrt(1-e*e)*Ms**(2/3)*P**(1/3)/c

def K_exact(m, P, e, Ms, inc):
    """Keplerian K [m/s] for true planet mass m [MJ], keeping M*+m."""
    n = 2*pi/(P*DAY)
    mu = GM_SUN*Ms + GM_JUP*m
    return (mu*n)**(1/3)*GM_JUP*m/mu*sin(inc)/sqrt(1-e*e)

def m_exact(P, K, e, Ms, inc):
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = (lo+hi)/2
        lo, hi = (mid, hi) if K_exact(mid, P, e, Ms, inc) < K else (lo, mid)
    return (lo+hi)/2

# 2) Inversions at fixed P, K
for c, tag in ((203.25, "eq.2 const"), (c_iau, "IAU const ")):
    print("2) %s m sin i: e=0.934,M=0.98 %.3f | e=0,M=0.98 %.3f | e=0.934,M=1.15 %.3f MJ" % (
        tag, msini_small(P, K, e, Ms, c), msini_small(P, K, 0, Ms, c), msini_small(P, K, e, 1.15, c)))
for ee in (e, 0.0):
    m = m_exact(P, K, ee, Ms, inc)
    print("3) with M*+m, i=89.6: e=%.3f  m=%.3f  m sin i=%.3f MJ" % (ee, m, m*sin(inc)))

# 4) Forward K from Table A2 row 125 (mass column read as m sin i)
Pa, ma, Ma = 111.4367, 4.380, 1.15
k0 = 203.25*ma*Ma**(-2/3)*Pa**(-1/3)
print("4) A2 circular K = %.2f; e=0.934: %.2f; e=0.934 & sin(89.29): %.2f; e=0.930 (archive) & sin(89.29): %.2f m/s"
      % (k0, k0/sqrt(1-e*e), k0/sqrt(1-e*e)*sin(radians(89.29)), k0/sqrt(1-0.93**2)*sin(radians(89.29))))
for ee in (0.925, 0.930, 0.934, 0.935):
    print("   e=%.3f -> m sin i from K=472, M=1.15, P=111.4367: %.3f MJ" % (ee, msini_small(Pa, 472, ee, Ma)))

# 5) Times of RV extrema, v_r = K[cos(nu+w) + e cos w]: max at nu=-w, min at nu=pi-w
def mean_anom(nu, e):
    E = 2*atan(sqrt((1-e)/(1+e))*tan(nu/2))
    return (E - e*sin(E)) % (2*pi)

def t_after_peri(nu, P, e):
    return mean_anom(nu % (2*pi), e)/(2*pi)*P

def short_interval(P, e, w):
    dt = (t_after_peri(pi-w, P, e) - t_after_peri(-w, P, e)) % P   # max -> min
    return min(dt, P-dt), dt

si, dt = short_interval(P, e, w)
print("5) max->min %.3f d; short interval %.3f d; circular P/2 = %.3f d" % (dt, si, P/2))
print("   max at T0%+.3f d, min at T0%+.3f d" % (
    (t_after_peri(-w, P, e)+P/2) % P - P/2, (t_after_peri(pi-w, P, e)+P/2) % P - P/2))

# 6) Convention check: transit at nu = 90-w, eclipse at nu = 270-w (star's omega)
def wrap(x): return (x+P/2) % P - P/2
print("6) transit  pred T0%+.3f d, Table 1 T0%+.3f d" % (wrap(t_after_peri(pi/2-w, P, e)), wrap(Tt-T0)))
print("   eclipse  pred T0%+.3f d, Table 1 T0%+.3f d" % (wrap(t_after_peri(3*pi/2-w, P, e)), wrap(Te-T0)))

# 7) Brute-force grid control (Kepler equation by Newton)
def kepler_E(M, e):
    E = pi if e > 0.8 else M
    for _ in range(100):
        E -= (E - e*sin(E) - M)/(1 - e*cos(E))
    return E

def rv(t):
    E = kepler_E((2*pi*t/P) % (2*pi), e)
    nu = 2*atan(sqrt((1+e)/(1-e))*tan(E/2))
    return K*(cos(nu+w) + e*cos(w))

N = 400000
vals = [rv(P*j/N) for j in range(N)]
jmax = max(range(N), key=vals.__getitem__); jmin = min(range(N), key=vals.__getitem__)
d = abs(jmax-jmin)*P/N
print("7) grid: half peak-to-trough %.3f m/s, short interval %.3f d (step %.1e d)" % (
    (vals[jmax]-vals[jmin])/2, min(d, P-d), P/N))

# 8) Spread of the short interval from Table 1 1-sigma errors (independent Gaussians assumed)
random.seed(1)
s = sorted(short_interval(random.gauss(P, .003), random.gauss(e, .003),
                          radians(random.gauss(w_deg, .4)))[0] for _ in range(20000))
print("8) short interval 16/50/84%%: %.3f %.3f %.3f d" % (s[3200], s[10000], s[16800]))

# 9) Controls: e=0.6 ratio to circular must be sqrt(1-e^2)=0.8; the wrong (1-e^2) path gives 0.64
r_ok = msini_small(P, K, .6, Ms)/msini_small(P, K, 0, Ms)
r_bad = (1-.6**2)
print("9) e=0.6 ratio %.6f (expect 0.8); wrong path %.2f; wrong-path mass at e=0.934: %.3f MJ" % (
    r_ok, r_bad, msini_small(P, K, 0, Ms)*(1-e*e)))
