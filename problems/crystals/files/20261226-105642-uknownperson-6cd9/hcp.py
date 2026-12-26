"""Two interval covers for standard ABAB, Python 3.9+, no external data."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache

R, U, D = 16, 2**20, 10**12
d = F(49,50)
TAIL = 8/(d**3*(R-d/2)**3)


def ceil(x):
    return -((-x)//1)


def reference():
    # For a=1, c=8/5, P+Z is 225 times the squared radius.
    bins = Counter()
    for k in range(-20,21):
        for i in range(-20,21):
            for j in range(-20,21):
                x,y = 3*i+k%2, 3*j+k%2
                P,Z = 25*(x*x+x*y+y*y), 144*k*k
                if 0 < P+Z <= 225*R*R:
                    bins[P,Z] += 1
    assert min(p+z for p,z in bins) == 219
    assert sum(bins.values()) == 24668 and len(bins) == 1541
    return bins


def monotone(bins, stretch_c):
    # u=i/U in [0,1], stretch c or a by 1/sqrt(u).
    terms = [(p,z,n) if stretch_c else (z,p,n) for (p,z),n in bins.items()]

    @lru_cache(None)
    def sums(i):
        low12 = up6 = 0
        for a,b,n in terms:
            if i == 0 and b:
                continue
            v,w = ((225*i)**3,(a*i+b*U)**3) if i else (225**3,a**3)
            up6 += (n*D*v+w-1)//w
            low12 += n*D*v*v//(w*w)
        return up6,low12

    t = ceil(TAIL*D)
    todo, accepted = [(0,U)], []
    while todo:
        l,r = todo.pop()
        top, bottom = sums(r)[0]+t, sums(l)[1]
        assert bottom > 0
        # Upper bound on the magnitude of the optimal energy, in millionths.
        v = ceil(F(10**6*top**2,2*D*bottom))
        if v <= 8616000:
            accepted.append((l,r,v))
        else:
            assert r-l >= 2, (l,r,v)
            m = (l+r)//2
            todo.extend([(l,m),(m,r)])
    accepted.sort()
    assert accepted[0][0] == 0 and accepted[-1][1] == U
    assert all(a[1]==b[0] for a,b in zip(accepted,accepted[1:]))
    print("monotone", "c" if stretch_c else "a", "pieces", len(accepted),
          "max bound x 10^6", max(v for l,r,v in accepted))


def trial(bins):
    # a=0.972, c/a=1.633. All omitted distances exceed 16*0.972.
    E = 0
    for (p,z),n in bins.items():
        s = F(243,250)**2*(p+z*F(1633,1600)**2)/225
        w = 1/s**3
        E += ceil(D*n*w*(w-2)/2)
    print("trial upper x 10^12", E)
    assert E < -8609*10**9


def cartesian():
    # Independent horizontal coordinates X/2, Y/sqrt(12), denominator 300.
    bins = Counter()
    for k in range(-20,21):
        for j in range(-20,21):
            for i in range(-26,27):
                X,Y = 2*i+j+k%2, 3*j+k%2
                P,Z = 75*X*X+25*Y*Y, 192*k*k
                if 0 < P+Z <= 300*R**2:
                    bins[P,Z] += 1
    assert min(p+z for p,z in bins) == 292
    return bins


def chord(bins, stretch_c):
    # x>=1 is the squared stretch, not its reciprocal.
    C = 10**15

    @lru_cache(None)
    def bounds(x):
        u,v = x.numerator,x.denominator
        a = b = 0
        w = (300*v)**3
        for (p,z),n in bins.items():
            if not stretch_c:
                p,z = z,p
            den = (p*v+z*u)**3
            a += n*C*w//den
            b += n*C*w*w//(den*den)
        return F(a+len(bins),C)+TAIL, F(b,C), F(b+len(bins),C)+TAIL/R**6

    fixed = F(6) if stretch_c else 2*F(5,8)**12
    far = bounds(F(16))[0]**2/(2*fixed)
    assert far < F("8.616")
    todo, accepted = [(F(1),F(16))], []
    while todo:
        l,r = todo.pop()
        a,b,c = bounds(l)
        A,B,_ = bounds(r)
        err = F(42,8)*c*((r-l)/l)**2
        if min(b,B) > err:
            v = max(a*a/(2*(b-err)), A*A/(2*(B-err)))
            if v < F("8.616"):
                accepted.append((l,r,v))
                continue
        assert r-l > F(1,2**20)
        m = (l+r)/2
        todo.extend([(m,r),(l,m)])
    assert accepted[0][0] == 1 and accepted[-1][1] == 16
    assert all(a[1]==b[0] for a,b in zip(accepted,accepted[1:]))
    print("chord", "c" if stretch_c else "a", "pieces", len(accepted),
          "max, far bounds x 10^12", ceil(max(v for l,r,v in accepted)*D), ceil(far*D))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main, alt = reference(), cartesian()
    assert {(4*p,4*z):n for (p,z),n in main.items()} == {(3*p,3*z):n for (p,z),n in alt.items()}
    print("reference points, groups, min^2, tail6 x 10^12 upper",
          sum(main.values()), len(main), F(219,225), ceil(TAIL*D))
    trial(main)
    for flag in (True,False):
        monotone(main,flag)
        chord(alt,flag)
    print("HCP OK")
