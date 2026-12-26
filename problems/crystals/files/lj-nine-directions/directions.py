"""Exact finite witnesses for a two-window code in R^3. Python 3.9+, stdlib.
Run with python -I -B directions.py. No input and no floating-point tests.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import factorial


def need(ok):
    if not ok:
        raise ValueError("certificate mismatch")


def atan_inv(n):
    t = sum(F((-1)**j, (2*j+1)*n**(2*j+1)) for j in range(24))
    return t, t + F(1, 49*n**49)


# Machin's identity, alternating series. Angles below are in microdegrees.
l5, u5 = atan_inv(5)
l239, u239 = atan_inv(239)
S = 10**24
pi0 = 3141592653589793238462643
need(pi0 < S*(16*l5-4*u239) < S*(16*u5-4*l239) < pi0+1)
U = 10**6


def signed_square(t):
    return t*abs(t)


@lru_cache(None)
def cs(alpha):
    """Enclose cos(alpha) by exact fractions."""
    need(0 <= alpha <= 180*U)
    x = (alpha*pi0)//(180*U)   # true radians minus x/S in [0,2/S]
    # Exact common denominator S^40 * 40! for Taylor through degree 40.
    den = S**40*factorial(40)
    y = sum((-1)**j * x**(2*j) * (den//(S**(2*j)*factorial(2*j)))
            for j in range(21))
    # Remainder at x/S <= 4^41/41! by Taylor's theorem.
    err = F(2,S)+F(4**41,factorial(41))
    return F(y,den)-err, F(y,den)+err


@lru_cache(None)
def bounds(alpha):
    return tuple(signed_square(t) for t in cs(alpha))


def brackets(z, lo):
    """The represented angle lies strictly between lo and lo+1 ticks."""
    need(bounds(lo)[0] > z > bounds(lo+1)[1])


def ok(z, a, b, c):
    return bounds(b)[1] <= z <= bounds(a)[0] or z <= bounds(c)[0]


def family(a, b, c, d, e, f, g, h, i):
    signs = (-1,1)
    return ([(a,s*b,0) for s in signs] + [(c,0,s*d) for s in signs]
            + [(e,s*f,t*g) for s,t in product(signs,repeat=2)]
            + [(-h,s*i,0) for s in signs])


def dot(p, q):
    return sum(x*y for x,y in zip(p,q))


def pairs(points):
    return Counter(F(signed_square(dot(p,q)),dot(p,p)*dot(q,q))
                   for p,q in combinations(points,2))


def certify(name, values, expected, window, counts):
    pos = [v for v in values if v > 0]
    neg = [v for v in values if v < 0]
    need(0 not in values and max(values) < 1 and min(values) >= -1)
    need((sum(values[v] for v in pos),sum(values[v] for v in neg)) == counts)
    need(all(ok(v,*window) for v in values))
    extrema = (max(pos),min(pos),max(neg))
    for z,l in zip(extrema,expected):
        brackets(z,l)
    print(name, "pairs", *counts, "min-near max-near min-far (floor, microdeg)", *expected)
    return extrema


def ico():
    # In Z[phi], phi^2=1+phi. A value is (constant, coefficient of phi).
    def mul(u,v):
        a,b = u
        c,d = v
        return a*c+b*d,a*d+b*c+b*d
    def inner(x,y):
        return tuple(map(sum,zip(*(mul(a,b) for a,b in zip(x,y)))))
    v = []
    for s,t in product((-1,1),repeat=2):
        q = [(0,0),(s,0),(0,t)]
        v += [q[j:]+q[:j] for j in range(3)]
    need(all(inner(x,x)==(2,1) for x in v))
    mult = Counter(inner(x,y) for x,y in combinations(v,2))
    need(mult == {(0,1):30,(0,-1):30,(-2,-1):6})
    need(mul((2,1),(2,1)) == tuple(5*k for k in mul((0,1),(0,1))))
    return Counter({F(1,5):30,F(-1,5):30,F(-1):6})


def side_checks():
    # The cubic, the C++ trigonometric error budget, and rational chord tests.
    need(cs(58*U)[1] < F(53,100) and cs(96*U)[1] < -F(1,10))
    def cubic(t):
        return (10*t+1)*(5*t+4)**2
    need(cubic(1)==891 and cubic(F(53,100)) < 279)
    need(10*891+20*279 < (16+F(425,3))*100)
    need(F(3141592653,10**9) < F(pi0,S) < F(pi0+1,S) < F(3141592654,10**9))
    need(F(1571,1000)**20*10**9 < factorial(20))
    need(2*10**18 < 2**63 and 1571**2*10**12 < 2**63)
    lo,hi,end = map(F,("0.969620","1.030076","1.486290"))
    need(lo**2 >= 2*(1-cs(58*U)[0]))
    need(hi**2 <= 2*(1-cs(62*U)[1]))
    need(end**2 >= 2*(1-cs(96*U)[0]))
    need(2-2*cs(72*U)[0] < F(1382,1000))
    a,b,l,u,L,delta,c = map(F,("0.96","0.99","0.96","0.9888","1.472","0.91","1.32"))
    need(delta<a<b and delta<l<u<c<L and a*a+delta**2>b*b)
    need(l>=lo*b and u<=hi*a and L>=end*b)
    need(1-(delta/(2*b))**2<=F(81,100))
    for r,k in ((delta,1),(c,F(1382,1000))):
        need(k*(b*b-r*r/4)+((b*b-a*a)/r)**2<delta**2)
    # A and B always denote DOT lower and upper bounds in this helper.
    A,B,C = map(F,("0.469","0.530","-0.104"))
    need(tuple(2*(1-t) for t in (B,A,C)) == (F(47,50),F(531,500),F(276,125)))
    need(l*l >= F(47,50)*b*b and u*u <= F(531,500)*a*a and L*L >= F(276,125)*b*b)
    for dot_limit,deg in zip((B,A,C),(57994545,62030596,95969555)):
        brackets(signed_square(dot_limit),deg)
    for l0,h0,f0 in [(58*U,62*U,96*U),(57995000,62030000,95970000),
                     (57994546,62030596,95969556)]:
        need(cs(l0)[1] < B and cs(h0)[0] > A and cs(f0)[1] < C)
    need(cs(57994000)[0] > B and cs(62031000)[1] < A and cs(95969000)[0] > C)
    need(B**2<A and 2*(1+C)<4*A)
    need((B-A*A)/(1-A*A)<cs(66500000)[0])
    need((A-B*B)/(1-B*B)>cs(75000000)[1])
    need((C-A*A)/(1-A*A)<cs(114500000)[0])
    print("floor(acos in microdegrees), near start/end, far start: 57994545 62030596 95969555")
    print("closed subwindows, polar outer bands, cubic and squared chord factors 47/50 531/500 276/125 passed")


def in_dots(z):
    return (-1<=z<=signed_square(F("-0.104")) or
            signed_square(F(".469"))<=z<=signed_square(F(".530")))


def endpoint_controls():
    # Signed squares preserve the ordering, even across zero.
    t = (F("-1"),F("-.104"),F(".469"),F(".530"))
    need(all(in_dots(signed_square(x)) for x in t))
    e=F(1,10**10)
    need(not any(in_dots(signed_square(x)) for x in
                 (t[1]+e,t[2]-e,t[3]+e,F(0),F(1))))
    # The separate Cartesian proof's nine integer rays.
    v=[(20,-56,80),(-33,-94,8),(10,40,91),(6,86,-51),(4,2,-100),
       (83,26,-49),(-52,81,27),(-76,34,-55),(89,5,46)]
    g=pairs(v)
    need(sum(g.values())==36 and sum(g[z] for z in g if z>0)==13)
    need(all(in_dots(z) and ok(z,58*U,62*U,96*U) for z in g))
    print("closed endpoints and gap controls passed; integer nine: 13 near, 23 far")


def original_bad(z):
    # Return True only on a strict, certified violation in [58,62] U [96,180].
    if ok(z,58*U,62*U,96*U):
        return False
    need(z>bounds(58*U)[1] or bounds(96*U)[1]<z<bounds(62*U)[0])
    return True


def nine():
    # Independent rational interval check of the positive controls, in degrees.
    controls = [
        [(60.5,0),(60.5,119),(60.5,241),(112.5,327),(112.5,33),
         (119,259),(119,101),(145.5,180)],
        [(61.5,0),(58.5,72.5),(61.5,145),(58.5,213.5),(108.5,35.5),
         (112,181.5),(115.5,329),(149.5,252.5)],
        [(58.25,0),(58.25,69.75),(61.75,142.5),(58.25,215),(61.75,287.5),
         (108.5,329),(108.5,100.75),(110.25,35)]]
    def mul(x,y):
        t=[a*b for a in x for b in y]
        return min(t),max(t)
    # All listed integers and quarters are exact in binary. Convert to Fraction
    # before any computation; no double-precision evaluation of angles.
    def angle(x):
        return cs(int(F(x)*U))
    for d,row in enumerate(controls,3):
        coords=[(F(x),F(y)) for x,y in row+[(0,0)]]
        visits=[0]*9
        for i,j in combinations(range(9),2):
            x,p = coords[i]
            y,q = coords[j]
            z = min(abs(p-q),360-abs(p-q))
            c = mul(angle(x),angle(y))
            s = mul(mul(angle(abs(90-x)),angle(abs(90-y))),angle(z))
            if c[0]+s[0] > angle(62)[1] and c[1]+s[1] < angle(58)[0]:
                visits[i]+=1
                visits[j]+=1
            else:
                need(c[1]+s[1] < angle(96)[0])
        need(max(visits)==visits[-1]==d)
        print("N=9 max degree",d,"near pairs",sum(visits)//2)


def boundary():
    # Separate perturbations of one endpoint of the nine-point theorem.
    C = pairs([
        (3361744,-159447,2161771),
        (1125213,3295587,1967994),
        (-2784515,2056743,2004068),
        (-2619746,-2054755,2216961),
        (1053637,-3265352,2056047),
        (3275440,2063854,-1005981),
        (3213101,-2050795,-1212526),
        (-3882627,-204267,-939936),
        (1333878,168898,-3767259),
        (-28323,205705,3994607)])
    D = pairs([
        (3419327,-153,2075620),
        (1185556,3297505,1928968),
        (-2559995,2297159,2041931),
        (-2868034,-1843443,2091912),
        (1032896,-3250392,2089994),
        (3172084,-2114477,-1211143),
        (-3794271,497602,-1164432),
        (-990959,3529769,-1599603),
        (1645959,958617,-3517367),
        (0,0,4000000)])
    E = pairs([
        (3358938,-108820,2169261),
        (1110493,3334203,1910470),
        (-2801684,2083183,1952156),
        (-2630022,-2023945,2233076),
        (1054817,-3228196,2113317),
        (3267687,2055163,-1048107),
        (3218227,-2062791,-1178097),
        (-3873374,-228376,-972016),
        (1318940,103319,-3774881),
        (-44170,271101,3990558)])
    for label, values in zip("CDE",(C,D,E)):
        n1=sum(m for z,m in values.items() if original_bad(z))
        n2=sum(m for z,m in values.items() if not in_dots(z))
        need(n1>=n2>0)
        print(label,"violating pairs (original, enlarged)",n1,n2)
    certify("C10",C,(57878700,61999951,96000048),(57878700,62*U,96*U),(19,26))
    certify("D10",D,(58000049,62536197,96000043),(58*U,62536198,96*U),(19,26))
    certify("E10",E,(58000042,61999954,95246665),(58*U,62*U,95246665),(19,26))


def main():
    side_checks()
    endpoint_controls()
    nine()
    boundary()
    A = pairs(family(17,27,5,3,1,17,28,7,15))
    B = pairs(family(361,500,1633,1000,622,6135,10000,9,20))
    I = ico()
    ea = certify("A10", A, (57212627,62920262,111261266),
                 (57*U,63*U,96*U), (21,24))
    need(ea == (F(20449,69733),F(56644,273333),F(-1225,9316)))
    eb = certify("B10", B, (60052410,62975491,108341431),
                 (60*U,63*U,108*U), (21,24))
    ei = certify("I12", I, (63434948,63434948,116565051),
                 (57*U,63500000,96*U), (30,36))
    # Negative controls use a strict opposite inequality, not an undecided test.
    need(ea[0] > bounds(60*U)[1])         # A fails minimum close angle 60
    need(eb[1] < bounds(62970000)[0] and eb[1] > bounds(96*U)[1])
    need(ei[1] < bounds(63434948)[0] and ei[1] > bounds(96*U)[1])
    need(ei[1] > bounds(63434949)[1])
    need(0 < bounds(63*U)[0] and 0 > bounds(96*U)[1])  # perpendicular
    print("rejected: A at 60, B at 62.97, I at 63.434948, right angle")
    print("all exact checks passed")


if __name__ == "__main__":
    main()
