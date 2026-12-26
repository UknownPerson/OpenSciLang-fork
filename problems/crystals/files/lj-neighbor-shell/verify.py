"""Exact Python part of the shell certificate. Run angles.cpp as well."""
from math import factorial, comb, lcm
from fractions import Fraction as Q
from pathlib import Path
import json


def clear(values):
    den = lcm(*(v.denominator for v in values))
    nums = [int(v * den) for v in values]
    while nums and not nums[-1]:
        nums.pop()
    return nums, den


def times(p):
    return [a+b for a,b in zip([0]+p,p+[0])]


def form(p):
    # y=(r/s)^2. poly is Im(1+i*sqrt(y))^j / sqrt(y).
    # total / (den*(1+y)^top) is h(sqrt(y)).
    nums, den = clear(p)
    top = len(nums)+3
    total = [0]
    prev, poly = [0], [1]
    for j in range(1,top+1):
        total = times(total)
        if j >= 4:
            coeff = factorial(j-1)*nums[j-4]
            for i,v in enumerate(poly):
                total[i] += coeff*v
        tmp = times(prev)
        poly, prev = [2*(poly[i] if i<len(poly) else 0)-v for i,v in enumerate(tmp)], poly
    return nums,den,top,total


def constraint(data, s, bonus=Q(0)):
    # s^12 y^6 times (1+y)^top times the denominator
    nums,den,top,total = data
    a,b = s.numerator,s.denominator
    c,d = bonus.numerator,bonus.denominator
    g=[0]*(top+7)
    for i in range(top+1):
        p=comb(top,i)*den
        g[i] += p*b**12*d
        g[i+3] -= 2*p*(a*b)**6*d
        g[i+6] += (p*c-total[i]*d)*a**12
    while g and not g[-1]:g.pop()
    return g


def bern(p,L=Q(0),H=None):
    # Polynomial on [L,H] in homogeneous Bernstein coordinates.
    if not p:return [0]
    n=len(p)-1
    binom=[comb(n,j) for j in range(n+1)]
    common=lcm(*binom)
    if not L and H is None:
        return [u*(common//f) for u,f in zip(p,binom)]
    d=lcm(L.denominator, H.denominator if H is not None else 1)
    a=int(L*d)
    step=int((H-L)*d) if H is not None else d
    powers=[a**k for k in range(n+1)]
    norm=[p[i]*d**(n-i) for i in range(n+1)]
    q=[(common//binom[j])*step**j*sum(comb(i,j)*norm[i]*powers[i-j] for i in range(j,n+1)) for j in range(n+1)]
    if H is None:return q
    return [sum(comb(k,j)*q[j] for j in range(k+1)) for k in range(n+1)]


def split(v):
    n=len(v)-1
    left,right=[],[]
    for j in range(n+1):
        left.append(v[0]<<(n-j))
        right.append(v[-1]<<(n-j))
        v=[a+b for a,b in zip(v,v[1:])]
    return left, right[::-1]


def checkpoly(p,L=Q(0),H=None):
    todo=[(bern(p,L,H),0,0)]
    count,md=0,0
    while todo:
        v,i,depth=todo.pop()
        if min(v)>=0:
            count += 1
            md=max(md,depth)
            continue
        if min(v[0],v[-1])<0 or depth>64:
            t=Q(i+(v[0]>=0),1<<depth)
            x=(float('inf') if t==1 else float(L+t/(1-t))) if H is None else float(L+t*(H-L))
            raise ValueError('negative or undecided near %.12g'%x)
        a,b=split(v)
        todo.extend([(b,2*i+1,depth+1),(a,2*i,depth+1)])
    return count,md


def require(condition, why):
    if not condition:
        raise ValueError(why)


def arctan(n, terms):
    return sum(Q((-1)**i, n**(2*i+1)*(2*i+1)) for i in range(terms))


# Machin's identity and alternating series. The upper endpoint also
# checks the fixed-point approximation used in angles.cpp.
PI0, PI1 = Q(3141592653, 10**9), Q(3141592654, 10**9)


def cos_bounds(degrees):
    def series(x, terms):
        return sum((-1)**j*x**(2*j)/factorial(2*j) for j in range(terms))
    require(0 <= degrees <= 150, "angle range")
    return (series(PI1*degrees/180, 12), series(PI0*degrees/180, 13))


def check_angles():
    low = 16*arctan(5, 12)-4*arctan(239, 13)
    high = 16*arctan(5, 13)-4*arctan(239, 12)
    require(PI0 < low < high < PI1, "pi")
    c57, c63, c96 = map(cos_bounds, (57, 63, 96))
    require(0 < c63[0] < c57[1] < Q(545, 1000) and c96[1] < Q(-13, 125),
            "inner product ranges")

    # A positive Legendre combination. Coefficients of 2*F in
    # ascending monomial order, both by expansion and by factorization.
    f = [2*1983-3550, 2*4395-3*1250, 3*3550, 5*1250]
    require(f == [2*13*16, 2*(125*16+13*40), 2*(125*40+13*25),
                  2*125*25], "Legendre expansion")
    x = Q(545, 1000)
    require(sum(f) == 2*11178 and (125*x+13)*(5*x+4)**2 < 3670, "caps")
    require(2*(16*9+2*3) == 300 and 1983*34**2 > 106*11178+300*3670,
            "weighted edge count")

    # (t-uv)/sqrt((1-u^2)(1-v^2)) decreases in both variables.
    def ratio(t, u):
        return (t-u*u)/(1-u*u)
    require(c57[1]**2 < c63[0], "monotonicity")
    require(ratio(c57[1], c63[0]) < cos_bounds(64)[0], "minimum azimuth")
    require(ratio(c63[0], c57[1]) > cos_bounds(78)[1], "close azimuth")
    require(ratio(c96[1], c63[0]) < cos_bounds(111)[0], "far azimuth")
    require(2-2*cos_bounds(72)[0] < Q(1382, 1000), "five projections")

    # Seven-direction positive control in the C++ program.
    c72, c144 = map(cos_bounds, (72, 144))
    require(c63[1] < (1+3*c72[0])/4 < (1+3*c72[1])/4 < c57[0],
            "adjacent pentagon vertices")
    require((1+3*c144[1])/4 < c96[0] and Q(-1, 2) < c96[0],
            "pentagon diagonals and south pole")
    print("Legendre, trigonometric and control inequalities passed")
    return c57, c63, c96


D, MID = Q("0.91"), Q("1.32")


def check_shell(row, cosines):
    a, b, lo, hi, cut, w = row
    c57, c63, c96 = cosines
    require(w > 0 and D < lo < hi < MID < cut and D < a < b, "shell order")
    require(a*a+D*D > b*b, "monotone cosine law")
    require(lo*lo >= 2*b*b*(1-c57[0]), "lo")
    require(hi*hi <= 2*a*a*(1-c63[1]), "hi")
    require(cut*cut >= 2*b*b*(1-c96[0]), "cut")
    # Area packing of caps gives K <= 20.
    require(1-(D/(2*b))**2 <= Q(9,10)**2, "cap bound")
    for r, c in [(D, 1), (MID, Q("1.382"))]:
        require(c*(b*b-r*r/4)+((b*b-a*a)/r)**2 < D*D, "common centers")


def bonus(rows, r):
    value = Q(0)
    for a, b, lo, hi, cut, w in rows:
        if a <= r <= b:
            value += w
        if r < D:
            value -= 15*w
        elif r < lo or hi < r < MID:
            value -= 5*w/2
        elif MID <= r < cut:
            value -= 2*w
    return value


def verify(data, cosines):
    s = Q(data["s"])
    p = list(map(Q, data["p"]))
    rows = [tuple(map(Q, row)) for row in data["shells"]]
    require(s == 2 and len(p) == 81 and p[-1] > 0, "parameters")
    for row in rows:
        check_shell(row, cosines)
    edges = sorted({Q(0), D, MID} | {x for row in rows for x in row[:-1]})
    spec = form(p)
    na, da = checkpoly(spec[0])
    nb, db = 0, 0
    for left, right in zip(edges, edges[1:]+[None]):
        v = bonus(rows, (left+right)/2 if right else left+1)
        if left:
            require(bonus(rows, left) >= v, "left endpoint")
        if right:
            require(bonus(rows, right) >= v, "right endpoint")
        poly = constraint(spec, s, v)
        n, depth = checkpoly(poly, (left/s)**2, (right/s)**2 if right else None)
        nb += n
        db = max(db, depth)
    h0 = sum(x*factorial(i+4) for i,x in enumerate(p))
    require(h0 == Q(spec[3][0], spec[1]), "origin")
    price = 5*sum(row[-1] for row in rows)
    print("shells, distance pieces:", len(rows), len(edges))
    print("Bernstein leaves (spectrum, space):", na, nb)
    print("maximum depths:", da, db)
    cost = h0/2+price
    for name, x in [("h(0)/2", h0/2), ("price", price), ("total cost", cost)]:
        upper = -(-x*10**12//1)
        print("%s <= %d.%012d" % (name, upper//10**12, upper%10**12))
    # Negative control at a specific radius. With the entire correction
    # removed, the polynomial for V-h must be strictly negative here.
    y = (Q("0.975")/s)**2
    gap = sum(c*y**i for i,c in enumerate(constraint(spec, s)))
    require(gap < 0, "negative control has the wrong sign")
    print("unmodified V-h strictly negative at r=0.975")
    require(cost <= Q("9.115582910"), "claimed lower bound")
    print("conditional on angular exclusion: E/N >= -9.115582910")


if __name__ == "__main__":
    angles = check_angles()
    src = Path(__file__).with_name("data.json")
    verify(json.loads(src.read_text(encoding="utf-8"), parse_float=Q), angles)
