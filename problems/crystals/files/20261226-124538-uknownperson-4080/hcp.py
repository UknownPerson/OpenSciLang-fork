"""Inverse powers by smooth radial completion, then all HCP shapes by convex bounds."""
from math import comb,factorial,isqrt
from fractions import Fraction as F
from functools import lru_cache
from collections import Counter
from itertools import product
from audit import pretty

B=F('1.632763305')
U=10**32
ELO,EHI=F('-8.6110704593715'),F('-8.6110704593713')

# #232 lj-hcp-profile, lines 17-27. Only for the explicitly marked cross-checks.
REF232=(F('-8.6110704593713856049165582681121545903300'),
        F('-8.6110704593713856049165582681121545903299'))

def pi_interval():
    # pi/4 = atan(1/2) + atan(1/3)
    def partial(n):
        return 4*sum(F((-1)**k,(2*k+1)*m**(2*k+1)) for m in (2,3) for k in range(n))
    return partial(60),partial(61)
PIL,PIH=pi_interval()
assert PIL>F('3.14') and 4*PIH<13 and 2*PIL/F('1.7')>F('3.6')

def root(x):
    return isqrt(x.numerator*U*U//x.denominator)

@lru_cache(None)
def groups(radius):
    # Horizontal length squared p/3, vertical length squared b^2*k^2/4.
    table=[]
    for e in (0,1):
        c=Counter()
        for i,j in product(range(-2*radius,2*radius+1),repeat=2):
            p=3*(i*i+i*j+j*j+e*(i+j))+e
            if p<=3*radius**2: c[p]+=1
        for k in range(e,2*radius+1,2):
            for p,n in c.items():
                if p+k and 4*p+3*k*k*F(8,5)**2<=12*radius**2:
                    table.append((p,k,n*(2 if k else 1)))
    return table

def geometry(a,b,r):
    assert 1<=a<=F('1.1') and F('1.6')<=b<=F('1.7')
    for p,k,m in groups(r):
        s=a*a*p/3+b*b*k*k/4
        if s<=r*r: yield s,m,p,k

def coefficients(p,R,K):
    # Polynomial P(1-t^2) in the completion of r^(-p) at r=R.
    c=[F(1)]
    for j in range(1,K):
        c.append(c[-1]*F(p+2*j-2,2*j))
    integ=F(1,p-3)
    beta=F(1,3)
    poly=[F(0)]*(2*K)
    for j,v in enumerate(c):
        integ+=v*beta
        beta*=F(2*j+2,2*j+5)
        for h in range(j+1):
            poly[2*h+1]+=v*comb(j,h)*(-1)**h
    # L1 norm of K-th derivative of t*P(1-t^2), via its squared L2 norm.
    w=[poly[n]*factorial(n)/factorial(n-K) for n in range(K,2*K)]
    sq=sum(x*y/(i+j+1) for i,x in enumerate(w) for j,y in enumerate(w))
    outer=F(factorial(p+K-3),factorial(p-2))
    bound=isqrt(sq.numerator//sq.denominator)+1+outer
    err=F(2*13*30,R**(p-3))*bound/(F('3.6')*R)**(K+1)
    return c,integ,err

@lru_cache(None)
def moments(a=F(1),b=B,full=True,R=24,K=16):
    assert K>=12 and K%2==0 and R>=10
    powers=range(6,29) if full else (6,12)
    # Enclose separate sums of r^-p, and of (1-r^2/R^2)^j including the origin.
    lo=[0]*29
    hi=[0]*29
    vl=[U]*K
    vh=[U]*K
    n=0
    for s,m,_,_ in geometry(a,b,R):
        n+=m
        inv=root(1/s)
        z=((1-s/R**2)*U)//1
        l=h=U
        for j in range(K):
            vl[j]+=m*l
            vh[j]+=m*h
            l=l*z//U
            h=-(-h*(z+1)//U)
        l=h=U
        for j in range(1,max(powers)+1):
            l=l*inv//U
            h=-(-h*(inv+1)//U)
            lo[j]+=m*l
            hi[j]+=m*h
    den=root(F(16,3)/(a**4*b**2))
    dl,dh=F(den,U),F(den+1,U)
    assert dh<2
    res={}
    for p in powers:
        c,integral,err=coefficients(p,R,K)
        low=F(lo[p],U)-sum(x*y for x,y in zip(c,vh))/(U*R**p)
        high=F(hi[p],U)-sum(x*y for x,y in zip(c,vl))/(U*R**p)
        low+=4*PIL*dl*integral/R**(p-3)-err
        high+=4*PIH*dh*integral/R**(p-3)+err
        res[p]=F((low*U)//1,U),F(-(-high*U//1),U)
        assert 0<res[p][0]<=res[p][1] and res[p][1]-res[p][0]<F(1,10**13)
    if full:
        print('R,K,sites',R,K,n)
        for p in (6,7,12,13):
            print('A',p,pretty(res[p][0],16),pretty(res[p][1],16,True))
    return res

def certify(axis):
    # At each knot, bound the omitted sixth moment from above using moments().
    # The omitted twelfth moment at x=1 supplies a uniform lower bound L/x^6.
    near=[]
    for s,m,p,k in geometry(F(1),B,10):
        v,w=F(p,3),B**2*k*k/4
        if axis=='horizontal': v,w=w,v
        near.append((v,w,m))
    @lru_cache(None)
    def finite(x):
        A=B12=Bp=0
        for v,w,m in near:
            s=v+w*x
            a=s.numerator
            b=s.denominator
            A+=m*b**3*U//a**3
            B12+=m*b**6*U//a**6
            Bp+=(-6*m*w.numerator*b**7*U)//(w.denominator*a**7)
        return F(A,U),F(B12,U),F(Bp,U)
    knots=[F(1),F('1.000001'),F('1.0001'),F('1.005')]
    far={}
    for h in knots:
        sums=moments() if h==1 else (moments(h,B,False) if axis=='horizontal' else moments(F(1),h*B,False))
        far[h*h]=sums[6][1]-finite(h*h)[0]
    width=F(len(near),U)
    L=max(F(0),moments()[12][0]-finite(F(1))[1]-width)
    far[F(64)]=far[knots[-1]**2]
    cover=[]
    def check(left,right,depth,lo,hi):
        C=(far[hi]-far[lo])/(hi-lo)
        def upper(x):
            return (finite(x)[0]+width+far[lo]+(x-lo)*C)**2
        _,v,w=finite(left)
        v+=L/left**6
        w-=6*L/left**7
        y=v+w*(right-left)
        if y>0:
            bnd=max(upper(left)/(2*v),upper(right)/(2*y))
            if bnd<=-ELO:
                cover.append((left,right,bnd,depth))
                return
        assert depth<36,(axis,left,right)
        mid=(left+right)/2
        check(left,mid,depth+1,lo,hi)
        check(mid,right,depth+1,lo,hi)
    for l,r in zip(sorted(far),sorted(far)[1:]):
        check(l,r,0,l,r)
    assert cover[0][0]==1 and cover[-1][1]==64
    assert all(a[1]==b[0] for a,b in zip(cover,cover[1:]))
    keep=F(6) if axis=='vertical' else 2/B**12
    cap=(finite(F(64))[0]+width+far[F(64)])**2/(2*keep)
    assert cap<4
    print(axis,len(cover),'max depth',max(x[3] for x in cover),'ratio <=',
          pretty(max(x[2] for x in cover),14,True),'x>=64 <=',pretty(cap,8,True))

if __name__=='__main__':
    m=moments()
    trial=-m[6][0]**2/(2*m[12][1])
    print('trial <=',pretty(trial,15,True))
    assert trial<EHI
    for axis in ('vertical','horizontal'):
        certify(axis)
    print('HCP in [-8.6110704593715, -8.6110704593713]')
    other=moments(R=32,K=12)
    assert all(max(m[p][0],other[p][0])<min(m[p][1],other[p][1]) for p in m)
    print('overlap check: all 23 powers 6..28')
