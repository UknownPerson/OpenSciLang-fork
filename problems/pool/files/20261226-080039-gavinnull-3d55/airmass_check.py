"""Independent recomputation of Eq. (5) air masses, López-Solano et al. (2018) ACP 18:3885."""
from math import sin, asin, cos, radians, degrees, sqrt

R = 6370.0

def m(sza, h, R=R):
    # Eq. (5) literally: 1/cos(arcsin(k sin SZA)), k = R/(R+h)
    return 1.0 / cos(asin(R / (R + h) * sin(radians(sza))))

def pct(a, b, base):
    return 100.0 * (a - b) / base

print("== SZA 70 deg ==")
mo, mR, ma0 = m(70, 22), m(70, 5), m(70, 0)
print(f"mo={mo:.9f} mR={mR:.9f} m(h=0)={ma0:.9f}")
print(f"(mR-mo)/mR={pct(mR,mo,mR):.6f}%  /mo={pct(mR,mo,mo):.6f}%  /mean={pct(mR,mo,(mR+mo)/2):.6f}%")
print(f"sea-level aerosol (m0-mR)/m0={pct(ma0,mR,ma0):.6f}%  /mR={pct(ma0,mR,mR):.6f}%")
print(f"mo/mR-1={100*(mo/mR-1):.6f}%")

print("== sensitivity: Earth radius ==")
for RR in (6356.8, 6371.0, 6378.1):
    a, b = m(70, 22, RR), m(70, 5, RR)
    print(f"R={RR}: (mR-mo)/mR={pct(b,a,b):.4f}%")

print("== sensitivity: SZA +-0.5 deg ==")
for z in (69.5, 70.5):
    a, b = m(z, 22), m(z, 5)
    print(f"SZA={z}: (mR-mo)/mR={pct(b,a,b):.4f}%")

# domain edge: mo = 3.5 (paper's ozone air-mass filter)
lo, hi = 0.0, 89.0
for _ in range(200):
    mid = (lo + hi) / 2
    if m(mid, 22) < 3.5: lo = mid
    else: hi = mid
zmax = lo
a, b, c = m(zmax, 22), m(zmax, 5), m(zmax, 0)
print("== domain edge mo=3.5 ==")
print(f"SZA={zmax:.6f} mo={a:.6f} mR={b:.6f} m0={c:.6f}")
print(f"(mR-mo)/mR={pct(b,a,b):.4f}%  (m0-mR)/m0={pct(c,b,c):.4f}%  (m0-mo)/m0={pct(c,a,c):.4f}%")

# where does |mR-mo|/mR first exceed 1%?
lo, hi = 0.0, 70.0
for _ in range(200):
    mid = (lo + hi) / 2
    if pct(m(mid, 5), m(mid, 22), m(mid, 5)) < 1.0: lo = mid
    else: hi = mid
print(f"(mR-mo)/mR reaches 1% at SZA={lo:.4f} deg, mo={m(lo,22):.4f}")

print("== table ==")
for z in (0, 30, 50, 60, 65, 70, 72):
    a, b, c = m(z, 22), m(z, 5), m(z, 0)
    print(f"{z:3d} mo={a:.6f} mR={b:.6f} m0={c:.6f} (mR-mo)/mR={pct(b,a,b):.4f}% (m0-mR)/m0={pct(c,b,c):.4f}%")
