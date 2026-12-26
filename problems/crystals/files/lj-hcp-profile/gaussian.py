"""Independent 3-D Gaussian HCP certificate, Python 3.9+, integer endpoints.
x=(c/(2a))^2.  No data files, external packages or floating-point constants.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial, isqrt

if not __debug__:
    raise RuntimeError("enable assertions")
H = 10**60
L = Q("0.6664790024877772311734631736593136")
U = L + Q(1, 10**34)

def ceil(x):
    return -((-x)//1)

def out(lo, hi, digits):
    assert lo <= hi
    unit = 10**digits
    def fmt(n):
        a, b = divmod(abs(n),unit)
        return ('-' if n < 0 else '') + f'{a}.{b:0{digits}d}'
    return '['+fmt(lo*unit//1)+', '+fmt(ceil(hi*unit))+']'

def lattice(R):
    """s=(p+3qx)/3. Keep the ball at x=1/3, with both signs of k."""
    plane = [Counter(), Counter()]
    for e in (0,1):
        for i in range(-2*R,2*R+1):
            for j in range(-2*R,2*R+1):
                u,v = 3*i+e, 3*j+e
                p,r = divmod(u*u+u*v+v*v,3)
                assert r==0
                if p<=3*R*R:
                    plane[e][p] += 1
    assert plane[0][0]==1 and plane[0][3]==6 and plane[1][1]==3
    tab = [(p,k*k,n*(1 if k==0 else 2))
           for k in range(2*R+1) for p,n in plane[k%2].items()
           if 0 < p+k*k <= 3*R*R]
    assert min(p+q for p,q,n in tab)==2
    assert min(p+2*q for p,q,n in tab)==3
    assert sum(n for p,q,n in tab if p+2*q==3)==12
    return tab

def tail(R):
    d = Q(4,5)
    return 8/d**3/(R-d/2)**3

# x<1/3: divide squared distances by 3x, i.e. swap p and q, t=1/(3x).
# x>=1/3: t=3x. Both branches have t>=1.
R = 16
small = lattice(R)
S = 10**22

@lru_cache(maxsize=600)
def direct(t, inv=False, deriv=False):
    assert isinstance(t,Q) and t>=1
    a,b = t.numerator,t.denominator
    c = (3*b)**3
    A=B=A1=B1=A2=B2=0
    for p,q,n in small:
        if inv:
            p,q=q,p
        z = p*b+q*a
        f,g = S*n*c,z**3
        A += f//g
        B += f*c//(g*g)
        if deriv:  # absolute t-derivatives
            v = q*b
            A1 += 3*f*v//(g*z)
            B1 += 6*f*c*v//(g*g*z)
            A2 += 12*f*v*v//(g*z*z)
            B2 += 42*f*c*v*v//(g*g*z*z)
    def pair(y,m,j):
        err = tail(R)*factorial(m+j-1)/factorial(m-1)/t**j/R**(2*m-6)
        return Q(y,S),Q(y+len(small),S)+err
    sums = pair(A,3,0),pair(B,6,0)
    if not deriv:
        return sums
    return sums+(pair(A1,3,1),pair(B1,6,1),pair(A2,3,2),pair(B2,6,2))

def outside():
    limit = Q("8.561")
    for inv in [False,True]:
        (a,A),_ = direct(Q(16),inv)
        b = 2*Q(3,4)**6 if inv else Q(6)
        assert A**2<2*b*limit
        print('t>=16 inverse',inv,'J ceil x1e9',ceil(A*A/(2*b)*10**9))
    for inv,lo,hi in [(True,Q(1),Q(16)),(False,Q(1),Q('1.8')),(False,Q('2.19'),Q(16))]:
        todo = [(lo,hi)]
        done = []
        while todo:
            l,h = todo.pop()
            (_,A),(b,B) = direct(l,inv)
            (_,Y),(z,_) = direct(h,inv)
            delta = 42*B*((h-l)/l)**2/8
            if A*A<2*limit*(b-delta) and Y*Y<2*limit*(z-delta):
                done.append((l,h,max(A*A/(2*(b-delta)),Y*Y/(2*(z-delta)))))
            else:
                assert h-l>Q(1,2**20),(l,h)
                mid = (l+h)/2
                todo.extend([(mid,h),(l,mid)])
        assert done[0][0]==lo and done[-1][1]==hi
        assert all(h==l for (_,h,_),(l,_,_) in zip(done,done[1:]))
        print('t',lo,hi,'inverse',inv,'pieces',len(done),'J ceil x1e9',
              ceil(max(e for _,_,e in done)*10**9))

def curvature():
    # P''(x)=9*J*(Btt/B-2*Att/A-2*(At/A-Bt/B)^2), t=3x.
    lower=[]
    for i in range(1200,1460):
        l,h = Q(3*i,2000),Q(3*i+3,2000)
        u,v = direct(l,False,True),direct(h,False,True)
        a,b,c,d,e,f = [item[0] for item in v]
        A,B,C,D,E,F = [item[1] for item in u]
        t = max(abs(c/A-D/b),abs(C/a-d/B))
        z = f/B-2*E/a-2*t*t
        assert z>0
        lower.append(9*a*a*z/(2*B))
    p = min(lower)
    print('x in [0.60,0.73], 260 slabs, lower bound for curvature',out(p,p,10))
    assert p>30

def atan(n):
    v=sum(Q((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(46))
    return v,v+Q(1,93*n**93)
a,b=atan(5)
c,d=atan(239)
pi0,pi1=16*a-4*d,16*b-4*c
assert Q("3.14")<pi0<pi1<Q("3.15")

def poly(y,k):
    return sum(Q(1,factorial(i))*y**i for i in range(k+1))

# alpha=1/10, x in [0.66,0.68]. Dual derivative bound (1+2u)exp(-u).
assert 10*pi0**2/3*Q(4,5)>26 and poly(26,50)>10**11
assert poly(20,12)>201  # exp(u/5)>1+2u at u=100 and beyond
z=Q(1,10**11)
dual=8*z**4*(1+2*z/(1-z))/(1-z)**2+2*z**4/(1-z)
assert dual<Q(1,10**42)
R2=36
large=lattice(R2)
assert Q(R2**2,10)>129
assert 12*poly(129,6)/poly(129,210)<Q(1,10**43)

def power_bounds(y):
    assert 0<y<Q(1,10)
    v=poly(-y,37)
    low,high=(H*v)//1,ceil(H*(v+y**38/factorial(38)))
    l,h=[H],[H]
    for i in range(3*R2**2):
        l.append(l[-1]*low//H)
        h.append(-((-h[-1]*high)//H))
    return l,h

pl,ph=power_bounds(Q(1,30))
@lru_cache(None)
def gaussian(x):
    """Returns pairs for S3,S6,D S3,D S6. D=-2x d/dx."""
    assert Q('.66')<=x<=Q('.68')
    xl,xh=power_bounds(x/10)
    a,b=x.numerator,x.denominator
    v=30*b
    lo,hi=[0]*4,[0]*4
    for p,q,n in large:
        w=p*b+3*q*a
        # w/v=s/10. Build j! v^j P_j(w/v).
        val,poww=1,1
        emin,emax=pl[p]*xl[q]*n,ph[p]*xh[q]*n
        for j in range(1,7):
            poww*=w
            val=j*v*val+poww
            if j in [2,3,5,6]:
                m=3 if j<=3 else 6
                idx=(m==6)+2*(j==m)
                num=val*(3*b)**m
                den=H*factorial(j)*v**j*w**m
                if j==m:
                    num*=2*m*3*q*a
                    den*=w
                lo[idx]+=emin*num//den
                hi[idx]+=-((-emax*num)//den)
    # gamma integral 0..alpha, prefactor sqrt((pi/alpha)^3/(3*x)).
    g0=Q(isqrt((10*pi0)**3*H**2/(3*x)//1),H)
    g1=Q(isqrt((10*pi1)**3*H**2/(3*x)//1)+1,H)
    eps=Q(1,10**42)
    result=[]
    for i,m in enumerate((3,6,3,6)):
        u=Q(4,(2*m-3)*10**m*factorial(m-1))
        rem=Q(1,m*10**m*factorial(m-1)) if i<2 else Q(0)
        lower=Q(lo[i],H)+u*g0*(1-eps)-rem
        upper=Q(hi[i],H)+u*g1*(1+eps)-rem+tail(R2)*Q(1,10**43)
        assert 0<lower<upper
        result.append((lower,upper))
    return tuple(result)

def signs(x):
    (a,A),(b,B),(c,C),(d,D)=gaussian(x)
    return 2*c*b-A*D,2*C*B-a*d

def verify_digits():
    gl,gh=signs(L),signs(U)
    assert gl[1]<0<gh[0]
    print('G x1e32',*[out(u*10**32,v*10**32,14) for u,v in [gl,gh]])
    # Tangent at L: P(L)-10^(-64) < P(x*) <= P(L).
    (a0,A0),(b0,B0)=gaussian(L)[:2]
    assert A0*(-gl[0])/(4*L*b0*b0)<Q(1,10**30)
    low=-A0*A0/(2*b0)-Q(1,10**64)
    high=-a0*a0/(2*B0)
    assert Q('-8.6110704593713856049165582681121545903300')<low<high<Q('-8.6110704593713856049165582681121545903299')
    print('tangent at L, minimum',out(low,high,40))
    a,b=gaussian(U)[0][0],gaussian(U)[1][0]
    A,B=gaussian(L)[0][1],gaussian(L)[1][1]
    e0,e1=-A*A/(2*b),-a*a/(2*B)
    print('monotone root box',out(e0,e1,31))
    assert Q('-8.6110704593713856049165582682')<e0<e1<Q('-8.6110704593713856049165582681')
    z=Q('1.632763305')**2/4
    for x in [Q(2,3),z,Q(7997,12000),Q(15997,24000)]:
        (a,A),(b,B)=gaussian(x)[:2]
        u,v=-A*A/(2*b),-a*a/(2*B)
        print('x',x,'P',out(u,v,32),'G',out(*signs(x),32))
        if x==z:
            print('trial A',out(a,A,32),'B',out(b,B,32))
            t=Q('0.971274')**(-6)
            f,g=b*t*t/2-A*t,B*t*t/2-a*t
            print('fixed a=0.971274',out(f,g,30))
            assert e1<f<g<Q('-8.611070459')
        if x==Q(2,3):
            assert v<Q('-8.6110')
    assert signs(Q(7997,12000))[1]<0<signs(Q(15997,24000))[0]
    r=Q('1.63276330493770863796145041')
    s=Q('0.97127385936012007940938181')
    h=Q('0.97118271842830062061661503')
    u=Q(1,10**26)
    assert r*r<4*L<4*U<(r+u)**2
    a,b=gaussian(U)[0][0],gaussian(U)[1][0]
    A,B=gaussian(L)[0][1],gaussian(L)[1][1]
    assert s**6<b/A<B/a<(s+u)**6
    assert h**6<(L+Q(1,3))**3*b/A<(U+Q(1,3))**3*B/a<(h+u)**6
    print('26-place c/a, a, nearest boxes verified by exact powers')
    return low,high

def main():
    for r,tab in [(R,small),(R2,large)]:
        print('R',r,'points',sum(n for p,q,n in tab),'groups',len(tab))
    outside()
    curvature()
    result=verify_digits()
    print('PASS: Gaussian gap >= min(0.050,15*(x-x*)^2) plus scale penalty')
    return result

if __name__=='__main__':
    main()
