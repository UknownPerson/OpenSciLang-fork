"""Rational witness generation and high precision simplex exchanges."""
from decimal import Decimal as D, getcontext
from pathlib import Path
from fractions import Fraction as Q
from math import comb, factorial
import json
from verify import row, split, bern, clear, gap
getcontext().prec=67


def dec(q):
    return D(q.numerator)/q.denominator


def scaled(pair, d, s):
    kind, x = pair
    v,b = row(kind, x, d, s)
    m = max(map(abs, v))
    return [dec(a/m) for a in v], dec(b/m), m


def inverse(a):
    n=len(a)
    r=[list(v)+[D(i==j) for j in range(n)] for i,v in enumerate(a)]
    for j in range(n):
        p=max(range(j,n),key=lambda i:abs(r[i][j]))
        r[p],r[j]=r[j],r[p]
        m=r[j][j]
        r[j]=[u/m for u in r[j]]
        for i in range(n):
            if i!=j:
                t=r[i][j]
                r[i]=[x-t*y for x,y in zip(r[i],r[j])]
    return [a[n:] for a in r]


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


class Basis:
    """T = A^{-1}, primal = T b, dual = -T^T c for active rows A."""
    def __init__(self,pts,s):
        self.d=len(pts)-1
        self.s=s
        self.pts=pts[:]
        self.c=[D(j+2) for j in range(len(pts))]
        self.rebuild()

    def rebuild(self):
        vs=[scaled(p,self.d,self.s) for p in self.pts]
        self.m=[v[2] for v in vs]
        self.b=[v[1] for v in vs]
        self.t=inverse([v[0] for v in vs])
        self.w=[-dot(a,self.c) for a in zip(*self.t)]
        self.y=[dot(a,self.b) for a in self.t]
        if min(self.w)<=0:
            raise ValueError(('nonpositive active',min(self.w)))

    def pivot(self,new):
        a, b, m=scaled(new,self.d,self.s)
        violation=dot(a,self.y)-b
        if violation<=0:
            raise ValueError(('not a violation',new,violation))
        h=[dot(a,v) for v in zip(*self.t)]
        # Minimum ratio keeps the new multipliers nonnegative.
        width,i=min((w/t,j) for j,(w,t) in enumerate(zip(self.w,h)) if t>0)
        q=h[i]
        h[i]-=1
        for j,v in enumerate(self.t):
            z=v[i]/q
            self.y[j]-=z*violation
            self.t[j]=[x-z*u for x,u in zip(v,h)]
        self.w=[w-width*t for w,t in zip(self.w,h)]
        self.w[i]=width
        self.pts[i]=new
        self.b[i], self.m[i]=b,m
        return violation

    def dual(self):
        return dict(d=self.d,s=str(self.s),dual=[[k,str(x),str(w/dec(m))] for (k,x),w,m in zip(self.pts,self.w,self.m)])


def polynomial(v, precision=144):
    a=[int(round(t*(1<<precision))) for t in v]
    n=len(v)
    return [Q((1<<i)*sum(comb(j,i)*(-1)**(j-i)*a[j] for j in range(i,n)),
              (1<<precision)*factorial(i+3)) for i in range(n)]


def badpoints(p):
    """Return dyadic witnesses in the compact coordinate."""
    while p and not p[-1]:
        p.pop()
    if not p:
        return
    if p[-1]<0:
        yield Q(1)
    todo=[(bern(p),0,0)]
    while todo:
        v,j,k=todo.pop()
        if min(v)>=0: continue
        if v[0]<0 or v[-1]<0:
            yield Q(j+(v[0]>=0),1<<k)
            continue
        if k>95: raise ValueError("unresolved subdivision")
        a,b=split(v)
        if a[-1]<0:
            yield Q(2*j+1,2<<k)
        else:
            todo.extend([(b,2*j+1,k+1),(a,2*j,k+1)])


def oracle(y,s):
    p=polynomial(y)
    formp=clear(p)
    for t in badpoints(formp[0]):
        yield ('inf',Q(0)) if t==1 else ('k',t/(1-t))
    for t in badpoints(gap(*formp,s)):
        yield 'x', 1-2*t


def refine(points, s, safe):
    B = Basis(points, s)
    it = 0
    for power in (2, 5, 8, 11, 14):
        eps = D(10)**(-power)
        while it <= 4000:
            y = [x+eps*(z-x) for x,z in zip(B.y, safe)]
            new = list(dict.fromkeys(oracle(y, s)))
            if not new:
                B.rebuild()
                print('mix 1e-%d after %d pivots' % (power, it), flush=True)
                break
            n = 0
            for pt in new:
                a, b, _ = scaled(pt, B.d, s)
                if dot(B.y, a) > b and dot(B.y, a)*(1-eps)+dot(safe,a)*eps > b:
                    B.pivot(pt)
                    n += 1
            if not n:
                raise ValueError('no progress')
            it += n
            if it % 500 < n:
                B.rebuild()
        else:
            raise ValueError('pivot limit reached')
    # Small outward shift for the separate crystal.py subdivision.
    p = [v*(1+Q(1,10**19)) for v in polynomial(y)]
    return dict(s=str(s), p=list(map(str,p))), B.dual()


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    def read(name):
        return json.loads((here/name).read_text(encoding='utf8'))
    seed = read('seed.json')
    pts = [(kind, Q(x)) for kind, x in seed['active']]
    safe = [D(v)/(1<<45) for v in seed['vector']]
    primal, dual = refine(pts, Q(2), safe)
    if primal != read('lower.json') or dual != read('upper.json'):
        raise ValueError('certificates differ')
    print('Both certificates reproduced')
