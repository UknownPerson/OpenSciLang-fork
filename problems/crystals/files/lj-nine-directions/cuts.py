"""Check all azimuth thresholds actually used by polar.cpp.
Supply a transcript from a build with -DEXPORT_CUTS. No C++ trig table,
trigonometric library, binary search or floating point needed here.
"""
import sys
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import factorial
from pathlib import Path


def require(b):
    if not b:
        raise ValueError("invalid threshold or incomplete transcript")


def atan(q, n):
    return sum(F((-1)**j,(2*j+1)*q**(2*j+1)) for j in range(n))


Q, PI = 10**15, 3141592653589793
require(PI < Q*(16*atan(5,16)-4*atan(239,17)))
require(PI+1 > Q*(16*atan(5,17)-4*atan(239,16)))
require(4**33*Q < factorial(33))
DEN = Q**32*factorial(32)
POLY = [(-1)**j*(DEN//(Q**(2*j)*factorial(2*j))) for j in range(16,-1,-1)]
H = 180000


@lru_cache(None)
def co(t):
    # Half-millidegrees. Fold to [0,180]. Error < 4 in units of 1/Q:
    # 2 from pi and radian rounding, 1 from the Taylor tail, 1 from flooring.
    t = abs((t+2*H)%(4*H)-2*H)
    x2 = (PI*t//(2*H))**2
    y = 0
    for a in POLY:
        y = y*x2+a
    return y*Q//DEN


def dot4(x,y,z):
    # 4 times the scalar product from product-to-sum identities.
    u,v,w = 2*(x-y),2*(x+y),2*z
    return 2*co(u)+2*co(v)+co(u+w)+co(u-w)-co(v+w)-co(v-w)


def verify(row):
    x,y,u,v,l,h,f = row
    require(0<=x<=y<=H and 0<=u<=v<=H)
    require(0<=l<=H+1 and 0<=f<=H+1 and -1<=h<=H)
    def threshold(t):
        # 1000 times 4 * (t/1000) * cos((y-x)/2) * cos((v-u)/2).
        return 2*t*(co((y-x)+(v-u))+co((y-x)-(v-u)))
    # 8 terms on left, 4 on right. The uncertainty is strictly below 48.
    def values(z):
        return [dot4(i,j,z) for i,j in product((x,y),(u,v))]
    if l:
        require(min(values(min(l,H))) > 4*530*(Q//1000)+48)
    if h<H:
        require(1000*max(values(max(0,h))) < threshold(469)-48000)
    if f:
        require(1000*min(values(min(f,H))) > threshold(-104)+48000)
    return int(l>0)+int(h<H)+int(f>0)


def arc_check(l,h,f):
    # The Boolean predicates on a directed difference change only at these
    # breakpoints. Compare their exact values there AND on every open cell.
    T=2*H
    intervals = [(d+l,d+h,1) for d in (0,-T)]
    intervals += [(d+T-h,d+T-l,1) for d in (0,-T)]
    intervals += [(d+f,d+T-f,2) for d in (0,-T)]
    intervals = [r for r in intervals if r[0]<=r[1]]
    ends={-T,-H,0,H,T}
    for a,b,_ in intervals:
        ends.update((a,b))
    for v in (l,h,f):
        if 0<=v<=H:
            ends.update((v,-v,T-v,v-T))
    knots=sorted(ends)
    for z in [2*t for t in knots]+[u+v for u,v in zip(knots,knots[1:])]:
        # z is twice the true directed difference, so all tests are integral.
        k=min(abs(z),2*T-abs(z))
        truth=int(2*l<=k<=2*h)+2*int(2*f<=k<=2*H)
        signed=0
        for a,b,flag in intervals:
            if 2*a<=z<=2*b:
                signed |= flag
        require(signed==truth)
        # The nonnegative construction keeps only the unshifted three arcs.
        if z>=0:
            check=int(2*l<=z<=2*h or 2*(T-h)<=z<=2*(T-l))
            check+=2*int(2*f<=z<=2*(T-f))
            require(check==truth)


def run(path):
    with Path(path).open(encoding="utf-8-sig") as f:
        head = next(f).split()[0]
        require(head in ("bands=6000","bands=5000"))
        require("controls retained" in next(f))
        for word in ("000","100","110","1110","11111"):
            line=next(f).strip()
            require(line.startswith(word+" ") and line.endswith(" unresolved=0"))
        require(next(f).strip()=="excluded 10 for pair dots in [469,530]/1000 U [-1000,-104]/1000")
        seen=set()
        checked=0
        for line in f:
            fields=line.split()
            require(len(fields)==8 and fields[0]=="cut")
            row=tuple(map(int,fields[1:]))
            require(row[:4] not in seen)
            seen.add(row[:4])
            checked+=verify(row)
            arc_check(*row[4:])
    require((57994,62031,57994,62031) in seen)
    expected={"bands=6000":(2257,6248),"bands=5000":(5789,16063)}
    require((len(seen),checked)==expected[head])
    print(head,"band pairs",len(seen),"certified one-sided cuts",checked,"directed arcs passed")


if __name__=="__main__":
    require(co(2*57994)-4 > 530*(Q//1000) and co(2*62031)+4 < 469*(Q//1000))
    require(co(2*95969)-4 > -104*(Q//1000))
    require(len(sys.argv)>1)
    for path in sys.argv[1:]:
        run(path)
    try:
        # Deliberately raise the close lower cut beyond the actual limit.
        verify((57994,62031,57994,62031,70000,180000,0))
    except ValueError:
        print("rejected false 70-degree lower cut")
    else:
        raise ValueError("missed negative control")
