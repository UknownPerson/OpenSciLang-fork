"""Exact verification of a finite non-periodic witness. Python 3.9+, standard library."""
from pathlib import Path
from math import isqrt,comb
from fractions import Fraction as F
from collections import Counter
from itertools import product,combinations
from audit import pretty,pot
from hcp import ELO,EHI
D=10**10
W=10**20
def read(name):
    lines=(Path(__file__).parent/name).read_text(encoding='ascii').splitlines()
    den,disp,cut=map(int,lines[0].split())
    pts=[tuple(map(int,s.split())) for s in lines[1:]]
    assert all(len(p)==3 for p in pts)
    return F(den,10**9),F(disp,10**9),cut,pts

def norm(x):
    return sum(v*v for v in x)
def diff(x,y):
    return tuple(u-v for u,v in zip(x,y))
def root(s):
    return isqrt(s.numerator*W**2//s.denominator)
def shells(R):
    # q = 12 times squared radius
    out=Counter()
    for par in (0,1):
        plane=Counter()
        for i,j in product(range(-2*R,2*R+1),repeat=2):
            p=3*(2*i+j+par)**2+(3*j+par)**2
            if p<=12*R*R: plane[p]+=1
        for k in range(par,2*R+1,2):
            for p,m in plane.items():
                q=p+8*k*k
                if 0<q<=12*R*R: out[q]+=m*(1 if k==0 else 2)
    return out

def geometry(counts):
    name,target="step2.dat",F("0.9822")
    d,h,cut,pts=read(name)
    assert F(98,100)<target<d<1 and 0<h<F(1,10) and 12<=cut<12*36
    inner=pts+[(0,0,0)]
    assert min(map(norm,pts))>(99*D//100)**2
    assert max(pot(F('0.99')**2),pot(F('4.85')**2))<pot(25)
    assert max(map(norm,inner))<(485*D//100)**2
    minimum,i,j=min((norm(diff(inner[i],inner[j])),i,j) for i,j in combinations(range(len(inner)),2))
    print(name,'d0, h, cut, core:',d,h,cut,len(pts))
    print('core min numerator / 10^20, labels',minimum,i+1,j+1)
    assert (i+1,j+1)==(241,243) and minimum>=(D*target)**2
    assert len(pts)==sum(m for q,m in counts.items() if q<=cut)
    assert [counts[q] for q in (12,24,32)]==[12,6,2]
    # interval coordinates for exterior with reference radius <= 6
    ring=Counter()
    mixed=None
    for i,j,k in product(range(-12,13),repeat=3):
        a,b=2*i+j+(k%2),3*j+(k%2)
        q=3*a*a+b*b+8*k*k
        if not cut<q<=12*36: continue
        ring[q]+=1
        # Each absolute component = d*sqrt(t/12)+h*sqrt(t/q).
        lo=[];hi=[]
        for v,w in zip((a,b,k),(3,1,8)):
            t=w*v*v
            z=root(d*d*t/12)+root(h*h*t/q)
            l,u=(z,z+2) if v>=0 else (-z-2,-z)
            lo.append(l);hi.append(u)
        for x in inner:
            s=sum(max(0,l-y*(W//D),y*(W//D)-u)**2 for y,l,u in zip(x,lo,hi))
            if mixed is None or s<mixed: mixed=s
    assert ring=={q:m for q,m in counts.items() if cut<q<=12*36}
    print('ring, mixed lower numerator / 10^40',sum(ring.values()),mixed)
    assert mixed>=(W*target)**2
    assert F(minimum,D*D)<min(d*d,F(mixed,W*W))
    assert minimum==96471685711212530225
    assert 6*d+h-F("4.85")>1>d
    floor=isqrt(minimum*10**20)
    print('exact global minimum in',pretty(F(floor,10**20),20),pretty(F(floor+1,10**20),20))
    assert minimum<(D*F('0.98220001'))**2
    return d,h,cut,pts,F(minimum,D*D)

M=10**32
def shell_labels(q):
    labels=[]
    for u in range(-isqrt(q//3),isqrt(q//3)+1):
        for k in range(-isqrt(q//8),isqrt(q//8)+1):
            rem=q-3*u*u-8*k*k
            if rem<0 or isqrt(rem)**2!=rem: continue
            for v in sorted({isqrt(rem),-isqrt(rem)}):
                e=k%2
                if (v-e)%3==0 and (u-e-(v-e)//3)%2==0:
                    labels.append((u,v,k))
    return sorted(labels)

# r in [v/W,(v+1)/W]. Enclose the two moments independently.
def radial_moments(v,n):
    def lower(j): return n*W**j*M//(v+1)**j
    def upper(j): return n*W**j*M//v**j+1
    return (lower(6),upper(6),lower(12),upper(12))

def add(x,y):
    return tuple(i+j for i,j in zip(x,y))

def energy(data,n,x=F(1)):
    a,b,c,d=data
    l=(c*x*x/2-b*x)/M
    h=(d*x*x/2-a*x)/M
    print(n,'neighbors, half:',pretty(l,18),pretty(h,18,True))
    return l,h

def control_cases(points,a,h,delta2,outer,edge):
    # Bounds hold for ANY choice on the edge shell, even after changing the centre.
    eta=F('0.000005')
    t=1-F(1,10**10)
    d=F('0.9822')
    assert (F('0.993')-eta)**2>delta2>t*t*delta2>d*d
    assert a*a*257/12>(F('4.52')-h)**2
    cores=[F(norm(p),D**2) for p in points]
    assert F('.993')**2<min(cores) and max(cores)<F('4.52')**2
    assert max(map(pot,cores))<pot(F('4.52')**2)
    assert sum(s<1 for s in cores)==12
    assert min(F('.993')-eta,t*F('.993'))>F('.99')
    assert max(F('4.52')+eta,t*F('4.52'))<F('4.85')
    # At the cutoff, shells on either side cannot cross after shifting the centre.
    r=lambda q: F(root(a*a*q/12),W)+h
    assert r(11320)>30+eta
    assert min(r(11320)-r(11319),r(11321)-r(11320))>2*eta+F(1,W)
    # Derivative of the complete core under a uniform outward shift.
    deriv=sum((6*M*((F(root(s)+1,W)+F('.007'))**-7-F(root(s),W)**-13))//1
              for s in cores)
    print('core outward derivative on [0,0.007] >=',pretty(F(deriv,M),12))
    assert deriv>M
    def sumcore(z):
        return sum((M*pot(s+z*z-2*z*F(p[2],D))/2)//1 for p,s in zip(points,cores))
    core=sumcore(0)
    scaled=sum((M*pot(s*t*t)/2)//1 for s in cores)
    moved=sumcore(eta)
    # Reflection in z cancels the linear term on complete shells.
    R=F('4.52')
    err=21*eta**2*(1-eta/R)**-8*F(outer[1],M)/R**2
    assert err<F('0.000000000003')
    print('full-shell translation error <=',pretty(err,18,True))
    for j in range(22,26):
        n=171822+j
        full=add(outer,radial_moments(edge,j))
        for label,c,e in [('original',core,0),('moved',moved,err+6*j*eta/30**7)]:
            if label=='original' and j<23: continue
            if label=='moved' and j>24: continue
            lo=F(c,M)+F(full[2]-2*full[1],2*M)-e
            hi=F(c+len(points),M)+F(full[3]-2*full[0],2*M)+e
            passed=(n>=171847 if label=='original' else n>=171845)
            assert lo<=hi and (hi<ELO if passed else lo>EHI)
            print(label,n,pretty(lo,18),pretty(hi,18,True))
        if j not in (23,24): continue
        lo=F(scaled,M)+(full[2]*t**-12/2-full[1]*t**-6)/M
        hi=F(scaled+len(points),M)+(full[3]*t**-12/2-full[0]*t**-6)/M
        assert lo<=hi and (hi<ELO if n==171846 else lo>EHI)
        print('scaled',n,pretty(lo,18),pretty(hi,18,True))

def witness(R=48):
    assert R>=48
    counts=shells(R)
    a,h,cut,points,delta2=geometry(counts)
    assert (a,h,cut)==(F('0.982200010'),F('0.012'),256)
    data=(0,0,0,0)
    for p in points:
        s=F(norm(p),D*D)
        i,j=M//s**3,M//s**6
        data=add(data,(i,i+1,j,j+1))
    n=len(points)
    coredata=data
    for q,m in sorted(counts.items()):
        if q<=cut: continue
        v=root(a*a*q/12)+int(h*W)
        assert v>W and F(int(h*W),W)==h
        if q==11320:
            assert v>5*W
            order=shell_labels(q)
            outer=tuple(x-y for x,y in zip(data,coredata))
            control_cases(points,a,h,delta2,outer,v)
            assert n==171822 and len(order)==m==72
            print('q=11320, positions 24..26:',order[23:26])
            assert order[23:26]==[(-22,34,33),(-14,70,-27),(-14,70,27)]
            assert energy(add(data,radial_moments(v,24)),n+24)[0]>EHI
            assert energy(add(data,radial_moments(v,25)),n+25)[1]<ELO
        data=add(data,radial_moments(v,m))
        n+=m
        if q in (12*14**2,12*24**2,12*36**2,12*48**2):
            print('reference R', isqrt(q//12))
            l,b=energy(data,n)
            if q<=12*24**2: assert l>EHI
            else: assert b<ELO
            if q==12*48**2:
                assert n==655246 and b<F('-8.6112379')
                at48=data
    assert n==sum(counts.values())
    return a,h,delta2,at48,data,n

if __name__=='__main__':
    witness()
