"""Finite FCC checks, then a separate replication of the radius-40 approximation."""
from collections import Counter
from fractions import Fraction as F
from math import fsum, pi, sqrt

from witness import shell_counts, potential


def finite():
    counts = shell_counts(10000)
    d, G = F(".684"), 10**15
    print("finite FCC neighbours", sum(counts.values()))
    for step in (d,F(1,2)):
        for R in (2,3,4):
            a = R-d/2
            assert a**6 >= F(11,5)
            bound = 8*(2/a**3-1/(3*a**9))/d**3
            terms = {q:(G*n*potential(step**2*q))//1 for q,n in counts.items()
                     if step**2*q > R**2}
            lo = sum(terms.values())
            hi = lo+len(terms)
            if step == d:
                assert lo > -bound*G
                if R == 2:
                    # Failed smaller cutoff from the original search.
                    prev = sum(t for q,t in terms.items() if q <= 6400)
                    print("Q=6400 lower x 10^15", prev)
                    assert prev > -F("4.807")*G and hi < -F("4.807084")*G
                if R == 4:
                    assert hi < -F(".569112")*G
            else:
                assert hi < -bound*G
            print("step", step, "R", R, "tail x 10^15", lo, hi)


def hcp40():
    # Integer cut at unscaled radius 40, c/a = 1.632763305.
    b = 1632763305
    D = 36*10**18
    counts = Counter()
    planes = []
    for e in (0,1):
        p = Counter()
        for i in range(-48,49):
            for j in range(-48,49):
                x,y = 3*i+e, 3*j+e
                p[x*x+x*y+y*y] += 1
        planes.append(p)
    for k in range(-49,50):
        for p,c in planes[k%2].items():
            s = 4*10**18*p+9*k*k*b*b
            if 0 < s <= 1600*D:
                counts[s] += c
    return [(s/D,m) for s,m in counts.items()]


def numeric():
    print("FLOAT only: tails at R=1.5, 2, 3, 4, 6, 10")
    for name,points,rho in [("FCC",list(shell_counts(1600).items()),sqrt(2)),
                            ("HCP",hcp40(),4/(sqrt(3)*1.632763305))]:
        c = 4*pi*rho/(3*40**3)
        a = fsum(m/s**3 for s,m in points)+c
        b = fsum(m/s**6 for s,m in points)
        opt = (b/a)**(1/6)
        number = sum(m for s,m in points)
        assert number == (379016 if name=="FCC" else 379326)
        print(name, number, "energy %.9f"%(-a*a/(2*b)),
              "nearest %.6f"%(opt*sqrt(min(s for s,m in points))))
        for t in ([opt,.684,.5] if name=="FCC" else [opt]):
            result = []
            for R in (1.5,2,3,4,6,10):
                tr = fsum(m*(1/(t*t*s)**6-2/(t*t*s)**3) for s,m in points if t*t*s>R*R)
                result.append("%.6f"%(tr-2*c/t**6))
            print("scale %.6f"%t, *result)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    finite()
    numeric()
    print("controls OK")
