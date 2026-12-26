"""Exact constructions and direct geometric checks, Python 3.9+.
The integer coordinate P represents P/(D*sqrt(2)). No coordinate files are inputs.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, isqrt, lcm

ORIGIN = (0, 0, 0)
UNIT = 10**12


def shell_counts(Q):
    """Count even-sum triples by their sorted absolute components."""
    counts = Counter()
    for i in range(isqrt(2*Q)+1):
        for j in range(i+1):
            for k in range(j+1):
                s = i*i + j*j + k*k
                if 0 < s <= 2*Q and s % 2 == 0:
                    perm = 1 if i == k else 3 if i == j or j == k else 6
                    counts[s//2] += perm * 2**sum(t>0 for t in (i,j,k))
    assert [counts[q] for q in range(1,5)] == [12,6,24,12]
    return counts


def multipliers(counts):
    m = {1: F(1)}
    for q in sorted(counts)[1:]:
        m[q] = max([F(0)] + [m[p]*F(q-p-1, q-p+1) for p in m if (q-p-1)**2 <= 4*p])
        assert 0 <= m[q] and q*m[q]**2 <= 1
    return m


def potential(s):
    """V at squared distance s."""
    w = 1/F(s)**3
    return w*(w-2)


def shell_bounds(counts, m, d, h):
    assert d > 0 and 0 <= h <= d/5
    lo = sum((UNIT*n*potential(q*(d+h*m[q])**2)/2)//1 for q,n in counts.items())
    return lo, lo+len(counts)  # lo <= 10^12 S/2 < hi


def norm(x):
    return sum(a*a for a in x)


def dist(x, y):
    return sum((a-b)**2 for a,b in zip(x,y))


def signed(Q, d, h, counts):
    """Independent signed enumeration and forward propagation over occupied shells."""
    limit = isqrt(2*Q)
    vectors = {z:norm(z)//2 for z in product(range(-limit,limit+1), repeat=3)
               if z != ORIGIN and sum(z)%2 == 0 and norm(z) <= 2*Q}
    assert Counter(vectors.values()) == counts
    m = {q:F(int(q==1)) for q in counts}
    for p in sorted(m):
        for a in range(isqrt(4*p)+1):
            q = p+1+a
            if q in m:
                m[q] = max(m[q], m[p]*a/(a+2))
    assert m == multipliers(counts)
    factors = {q:d+h*m[q] for q in m}
    D = lcm(1000, *(f.denominator for f in factors.values()))
    k = {q:int(D*f) for q,f in factors.items()}
    assert all(F(k[q],D) == factors[q] for q in k)
    pts = [ORIGIN]+[tuple(a*k[q] for a in z) for z,q in vectors.items()]
    assert len(set(pts)) == sum(counts.values())+1
    return pts, D


def bracket(x):
    return (x*UNIT)//1, -((-x*UNIT)//1)


def central(pts, D):
    hist = Counter(map(norm, pts[1:]))
    # Aggregate exact rational energies using the shifted square form.
    return sum(n*((F(2*D**2,s)**3-1)**2-1) for s,n in hist.items())/2


def small(pts, D, d, M):
    assert len(pts) == 369 and D == 600000
    assert min(map(norm,pts[1:])) == 2*(D*F(".993"))**2
    hist = Counter(dist(x,y) for x,y in combinations(pts,2))
    assert len(hist) == 1193 and sum(hist.values()) == comb(369,2)
    assert min(hist) == 2*(D*d)**2 and hist[min(hist)] == 24
    E = sum(n*potential(F(s,2*D**2)) for s,n in hist.items())
    assert M < -F("8.622") and E/369 > -8
    print("small D, pairs, contacts, squared distances", D, sum(hist.values()), 24, len(hist))
    for name, x in (("S",2*M), ("S/2",M), ("E",E), ("E/369",E/369)):
        print(name, "x 10^12", *bracket(x))
    # If the 4th shell is left at its unshifted position, this unit edge fails.
    assert 0 < 2*d-F(".993") < d
    print("without fourth-shell shift: short edge", 2*d-F(".993"))


def check_boxes(pts, D, d):
    """Every point pair in non-touching boxes has squared distance > 9/8."""
    W = 3*D//2
    target = 2*(D*d)**2
    assert D%2 == 0 and target.denominator == 1 and target < W*W
    target = int(target)
    table = defaultdict(list)
    minimum, short, equal, tested = W*W, 0, 0, 0
    for x,y,z in pts:
        a,b,c = x//W, y//W, z//W
        for key in product(range(a-1,a+2), range(b-1,b+2), range(c-1,c+2)):
            for u,v,w in table.get(key, ()):
                s = (x-u)**2+(y-v)**2+(z-w)**2
                tested += 1
                minimum = min(minimum,s)
                short += s < target
                equal += s == target
        table[a,b,c].append((x,y,z))
    assert minimum < W*W
    print("pairs, tested, short, equal, min^2", comb(len(pts),2), tested,
          short, equal, F(minimum,2*D**2))
    return short, equal


def large(pts, D, d, M):
    assert len(pts) == 19381 and M < -F("8.617")
    assert min(map(norm,pts[1:])) == 2*(D*F(".994"))**2
    print("large D", D, "S/2 x 10^12", *bracket(M))
    assert check_boxes(pts,D,d) == (0,156)
    # Round sqrt(2) times the coordinates to 6 places, ties to even.
    # All arithmetic, including the rounding itself, is rational.
    B = 10**6
    rounded = [tuple(round(F(a*B,D)) for a in p) for p in pts]
    assert check_boxes(rounded,B,d) == (696,156)
    bad = central(rounded,B)
    print("rounded S/2 x 10^12", *bracket(bad))
    assert bad < -F("8.617")  # good energy alone cannot certify feasibility


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    assert potential(1) == -1 and potential(F(1,4)) == 3968
    for Q, params in [(15, [(972,21)]), (220, [(970,0),(970,20),(975,16),(980,12),
                                                (970,23),(981,13),(982,12)])]:
        counts = shell_counts(Q)
        m = multipliers(counts)
        print("Q, shells, neighbours", Q, len(counts), sum(counts.values()))
        for a,b in params:
            d,h = F(a,1000), F(b,1000)
            lo,hi = shell_bounds(counts,m,d,h)
            print("1000d, 1000h, shell bounds x 10^12", a,b,lo,hi)
            if a == 982 or b == 0:
                assert lo > -8611*10**9
            if a == 970 and b == 23:
                assert hi < -8756*10**9
            if a in (972,981):
                pts,D = signed(Q,d,h,counts)
                M = central(pts,D)
                assert lo <= UNIT*M < hi
                (small if Q == 15 else large)(pts,D,d,M)
    print("witness OK")
