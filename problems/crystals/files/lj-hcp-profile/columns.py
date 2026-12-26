"""HCP column Fourier certificate (adapted from our team's independent check). Python 3.9+, integers and rationals only."""
from fractions import Fraction as Q
from collections import Counter
from math import comb, factorial, isqrt, prod
from functools import lru_cache
if not __debug__:
    raise RuntimeError('run without -O')

def show(lo,hi,d=18):
    def fmt(t):
        return ('-' if t<0 else '')+str(abs(t)//10**d)+'.'+str(abs(t)%10**d).zfill(d)
    assert lo<=hi
    return '['+fmt(lo*10**d//1)+', '+fmt(-(-hi*10**d//1))+']'

IDEAL=Q(2,3)
R=13
# Ideal centered prism cover. T bounds the omitted sum of r^-6.
T=18*(Q(1,3*(R-2)**3)+Q(1,2*(R-2)**4)+Q(1,5*(R-2)**5))
S=10**17
def shells():
    t=Counter()
    for k in range(-2*R,2*R+1):
        for Y in range(-4*R,4*R+1):
            if (Y-k%2)%3: continue
            j=(Y-k%2)//3
            for X in range(-2*R,2*R+1):
                if (X-j-k)%2: continue
                p=3*X*X+Y*Y
                if 0<p+8*k*k<=12*R*R:
                    t[p,12*k*k]+=1
    assert min(p+q*IDEAL for p,q in t)==12
    assert t[12,0]==6 and t[4,12]==6
    assert sum(n for (p,q),n in t.items() if p+q*IDEAL==12)==12
    return t
tab=shells()

@lru_cache(None)
def rough(x,m,j=0):
    # absolute jth derivatives in x = Delta^2
    assert type(x) is Q and type(T) is Q
    a,b=x.numerator,x.denominator
    c=prod(range(m,m+j))
    factor=S*c*(12*b)**m*b**j
    v=sum(n*factor*q**j//(p*b+q*a)**(m+j) for (p,q),n in tab.items())
    tail=T*min(Q(1),x/IDEAL)**(-m)*Q(R)**(6-2*m)*c/x**j
    return Q(v,S),Q(v+len(tab),S)+tail

def outer(l,h):
    todo=[(l,h)]
    ok=[]
    while todo:
        a,b=todo.pop()
        t=(a+b)/2
        # B lies above the tangent of the retained part (or of all B).
        w=rough(t,6)[0]
        m,M=rough(t,6,1)
        lower=[w+(t-a)*m,w-(b-t)*M]
        if min(lower)>0:
            upper=max(rough(x,3)[1]**2/(2*z) for x,z in zip([a,b],lower))
            if upper<Q('8.561'):
                ok.append((a,b,upper))
                continue
        assert b-a>Q(1,10**6),(a,b)
        todo.extend([(t,b),(a,t)])
    assert ok[0][0]==l and ok[-1][1]==h
    assert all(r[1]==s[0] for r,s in zip(ok,ok[1:]))
    print('exterior',l,h,len(ok),'J upper <=',-(-max(r[2] for r in ok)*10**9//1),'/1e9')

def global_check():
    d,e=Q(1,16),Q(2)
    print('ideal prism',R,sum(tab.values()),len(tab),'T',show(T,T,10))
    for x,B in [(d,2/(4*d)**6),(e,Q(6))]:
        v=rough(x,3)[1]**2/(2*B)
        assert v<Q('8.561')
        print('noncompact from',x,'J <=',show(v,v,10))
    l,h=Q('0.60'),Q('0.73')
    outer(d,l)
    outer(h,e)
    # F = 2 A' B - A B'. Uniform upper bound on its derivative.
    def fp(a,b):
        return (2*rough(a,3,2)[1]*rough(a,6)[1]
                +rough(a,3,1)[1]*rough(a,6,1)[1]
                -rough(b,3)[0]*rough(b,6,2)[0])
    print('single-box Fprime upper',show(fp(l,h),fp(l,h),6))
    bounds=[fp(Q(i,1000),Q(i+1,1000)) for i in range(600,730)]
    z=max(bounds)
    print('130 closed slabs Fprime upper',show(z,z,6))
    assert z<0
    assert T<Q('0.006') and type(z) is Q



# High precision column calculation. Endpoints internally in units of 1/H.
H=10**56
class I:
    __slots__=('l','h')
    def __init__(self,l,h):
        assert type(l) is int and type(h) is int and l<=h
        self.l,self.h=l,h
    def __add__(a,b):
        return I(a.l+b.l,a.h+b.h)
    def __neg__(a):
        return I(-a.h,-a.l)
    def __sub__(a,b):
        return a+(-b)
    def __mul__(a,b):
        if type(b) is int:
            return I(a.l*b,a.h*b) if b>=0 else I(a.h*b,a.l*b)
        t=(a.l*b.l,a.l*b.h,a.h*b.l,a.h*b.h)
        return I(min(t)//H,-(-max(t)//H))
    def by(a,n):
        assert n>0
        return I(a.l//n,-(-a.h//n))
    def __truediv__(a,b):
        assert b.l>0
        return a*I(H*H//b.h,-(-H*H//b.l))
    def bounds(a):
        return Q(a.l,H),Q(a.h,H)
    def out(a,d=27):
        return show(*a.bounds(),d)
def fix(x):
    assert isinstance(x,(int,Q))
    return I(x*H//1,-(-x*H//1))
def root(x):
    assert isinstance(x,(int,Q))
    b=isqrt(x*H**2//1)
    return I(b,b+1)
zero,one=fix(0),fix(1)

# pi = 6 asin(1/2); ratio between successive terms below 1/4
p=sum(Q(3*comb(2*j,j),(2*j+1)*16**j) for j in range(105))
pi=fix(p)+I(0,1)
assert 4*H<4**105 and Q('3.14')<pi.bounds()[0]<pi.bounds()[1]<Q('3.15')
K,N=22,80
bern=[Q(1)]
for j in range(1,2*K+1):
    bern.append(-sum(comb(j+1,i)*bern[i] for i in range(j))/(j+1))

def hz(s,a=Q(1)):
    # Euler-Maclaurin at N+a; use a polynomial majorant on [0,1].
    def power(x):
        return root(x**(-int(2*s)))
    u=N+a
    b=sum((power(i+a) for i in range(N)),zero)
    c=u/(s-1)+Q(1,2)
    for j in range(1,K+1):
        t=prod(s+i for i in range(2*j-1))/(factorial(2*j)*u**(2*j-1))
        c+=bern[2*j]*t
    cap=sum(comb(2*K,i)*abs(v) for i,v in enumerate(bern))
    err=power(u)*fix(t*cap)
    assert err.h<H//10**47
    return b+power(u)*fix(c)+I(-err.h,err.h)

def polynomials(m):
    a=[Q(1)]
    for j in range(1,m):
        a=[((2*j-1-i)*v+(a[i-1] if i else 0))/(2*j)
           for i,v in enumerate(a+[Q(0)])]
    b=[(1+i)*v-(a[i-1] if i else 0) for i,v in enumerate(a+[Q(0)])]
    return a,b
def poly(a,x):
    t=zero
    for v in reversed(a):
        t=t*x+v
    return t
def negexp(w):
    # Horner expansion through 40, then nine squarings.
    assert 0<w.l<=w.h<=256*H
    z=-w.by(512)
    t=one
    for j in range(40,0,-1):
        t=one+(z*t).by(j)
    assert factorial(41)*2**41>H
    t=I(t.l-1,t.h)
    for _ in range(9):
        t=t*t
    return t

M=80
def planar():
    # n = 3 |rho|^2 k^2. All columns with n < M^2, positive Fourier modes.
    cnt=Counter()
    for e in (0,1):
        for i in range(-M,M+1):
            for j in range(-M,M+1):
                q=3*(i*i+j*j+i*j+e*(i+j))+e
                if 0<q<M*M: cnt[e,q]+=1
    assert cnt[0,3]==6 and cnt[1,1]==3
    weights={3:Counter(),6:Counter()}
    for (e,q),v in cnt.items():
        for k in range(1,isqrt((M*M-1)//q)+1):
            for m in weights:
                weights[m][q*k*k]+=v*(-1)**(e*k)*k**(2*m-1)
    return weights
weights=planar()

def constants(m):
    s=Q(2*m-1,2)
    L=(hz(s,Q(1,3))-hz(s,Q(2,3)))*root(Q(1,3)**(2*m-1))
    Z=hz(s)*L*6
    Ztotal=Z*(one+root(3**(2*m-1))).by(2)
    a,b=polynomials(m)
    P,Qp=([fix(v) for v in f] for f in (a,b))
    # Bound each Fourier remainder including D=y*d/dy.
    assert Q('3.14')**2>Q('2.1')**2*3*Q('0.68')
    assert Q('3.15')**2<16*Q('0.66')
    assert sum(Q('1.68')**j/factorial(j) for j in range(10))>5
    C=max(sum(abs(v)*5**j*factorial(j) for j,v in enumerate(f)) for f in (a,b))
    assert Q(M+2,M+1)**3/5<Q(1,4)
    err=4*2**(2*m-1)*C*50*(M+1)**3*Q(4,3)/5**M
    assert err<Q(1,10**33),err
    w={n:root(Q(3,n)**(2*m-1))*(2*v) for n,v in weights[m].items()}
    return hz(Q(2*m))*2,Ztotal*P[0],P,Qp,fix(err).h,w
cc={m:constants(m) for m in (3,6)}
modes={n:root(Q(n,3)) for n in weights[3]}
assert modes.keys()==weights[6].keys()

def columns(left,right=None):
    if right is None: right=left
    assert type(left) is Q and type(right) is Q
    assert Q('0.66')<=left<=right<=Q('0.68')
    y=I(root(1/(4*right)).l,root(1/(4*left)).h)
    scale=pi*y
    wave={}
    for n,r in modes.items():
        w=scale*r*2
        wave[n]=(w,negexp(w))
    def calc(m):
        axial,base,a,b,err,amp=cc[m]
        z=axial*I(fix((4*right)**(-m)).l,fix((4*left)**(-m)).h)
        u=v=base
        for n,(w,ex) in wave.items():
            factor=ex*amp[n]
            u=u+factor*poly(a,w)
            v=v+factor*poly(b,w)
        tail=I(-err,err)
        return z+scale*u+tail,z*(2*m)+scale*v+tail
    A,DA=calc(3)
    B,DB=calc(6)
    g=DA*B*2-A*DB
    return A,B,g,-(A*A)/(B*2)


def curvature(l,h):
    a,A=rough(h,3)[0],rough(l,3)[1]
    b,B=rough(h,6)[0],rough(l,6)[1]
    t=max(abs(rough(h,3,1)[0]*b-A*rough(l,6,1)[1]),
          abs(rough(l,3,1)[1]*B-a*rough(h,6,1)[0]))
    return a*a*rough(h,6,2)[0]/(2*B*B)-A*rough(l,3,2)[1]/b-t*t/b**3

def sixth(z):
    def lower(n):
        a,b=0,2*H
        while b>a+1:
            c=(a+b)//2
            if c**6<=n*H**5: a=c
            else: b=c
        assert a**6<=n*H**5<b**6
        return a
    return I(lower(z.l),lower(z.h)+1)

def cut40(x):
    # In-plane side 1. Count the closed ball, excluding the central atom.
    assert Q('.66') <= x <= Q('.68')
    assert 51**2 * x > 1600 and 3*(Q(49)-Q(1,3))**2/4 > 1600
    a,b=x.numerator,x.denominator
    cnt=Counter()
    for k in range(-50,51):
        e=k%2
        for i in range(-48,49):
            for j in range(-48,49):
                v=3*(i*i+j*j+i*j+e*(i+j))+e
                s=v*b+3*a*k*k
                if 0<s<=1600*3*b: cnt[s]+=1
    return cnt, b

def rc40(x,A,B):
    # Only the following specified ratio, not the optimum or ideal ratio.
    assert x==Q('1.632763305')**2/4
    cnt,b=cut40(x)
    assert (sum(cnt.values()),cnt[1600*3*b])==(379326,6)
    ic,ib=cut40(IDEAL)
    assert (sum(ic.values()),ic[1600*3*ib])==(379314,42)
    print('RC40 ideal c/a=sqrt(8/3) count and boundary',sum(ic.values()),ic[1600*3*ib])
    def approx(m):
        t=sum(v*H*(3*b)**m//s**m for s,v in cnt.items())
        return I(t,t+len(cnt))
    aa,bb=approx(3),approx(6)
    dens=root(4/(3*x))
    ac=aa+(pi*dens*4).by(3*40**3)
    est=-(ac*ac)/(bb*2)
    print('RC40 specified c/a=1.632763305 count and boundary',sum(cnt.values()),cnt[1600*3*b])
    print('RC40 excess C6, deficit C12',(ac-A).out(22),(B-bb).out(22))
    print('RC40 estimate',est.out(21))
    assert ac.l>A.h and bb.h<B.l
    return est

def main():
    global_check()
    z=min(curvature(Q(j,1000),Q(j+1,1000)) for j in range(600,730))
    assert type(z) is Q and z>29
    print('profile curvature lower, 130 slabs',show(z,z,8))
    stronger=min(curvature(Q(j,2000),Q(j+1,2000)) for j in range(1200,1460))
    assert stronger>30
    print('profile curvature lower, 260 slabs',show(stronger,stronger,12))
    print('Fourier modes',len(modes),'tail ceil x 1e56',cc[3][4],cc[6][4])
    assert hz(Q(2)).l<=(pi*pi).by(6).h and hz(Q(2)).h>=(pi*pi).by(6).l
    x0=Q('1.632763305')**2/4
    for x in [IDEAL,x0,IDEAL-Q(1,4000),IDEAL-Q(1,8000)]:
        A,B,g,E=columns(x)
        for m,v in [(3,A),(6,B)]:
            assert rough(x,m)[0]<v.bounds()[0]<v.bounds()[1]<rough(x,m)[1]
        print('x',x,'G',g.out(20),'profile',E.out(26))
        if x==IDEAL:
            assert E.h<fix(Q('-8.6110')).l and g.l>0
            ideal=E
        elif x==x0:
            print('trial C6 and C12',A.out(23),B.out(23))
            est=rc40(x,A,B)
            print('RC40 estimate minus true profile',(est-E).out(22))
            r,s=(est-E).bounds()
            assert Q('-0.0000000425589356203927')<r<s<Q('-0.0000000425589356203926')
            assert est.h<E.l
            v=Q('0.971274')**(-6)
            example=B*fix(v*v/2)-A*fix(v)
            print('rounded-threshold control (fixed a=0.971274)',example.out(24))
            assert example.h<fix(Q('-8.611070459')).l
        elif x< x0:
            assert g.h<0
        else:
            assert g.l>0
    l=Q('0.6664790024877772311734631736593136')
    h=l+Q(1,10**34)
    Al,Bl,gl,El=columns(l)
    gh=columns(h)[2]
    print('root bracket',show(l,h,34))
    print('G signs scaled x1e32',(gl*10**32).out(12),(gh*10**32).out(12))
    assert gl.h<0<gh.l
    A,B,G,E=columns(l,h)
    assert G.l<0<G.h
    ratio=I(root(4*l).l,root(4*h).h)
    a=sixth(B/A)
    dist=a*I(root(l+Q(1,3)).l,root(h+Q(1,3)).h)
    print('optimum E',E.out(28),'raw width x1e56',E.h-E.l)
    print('optimal c/a',ratio.out(26),'a',a.out(26))
    print('nearest distance',dist.out(26),'ideal minus relaxed',(ideal-E).out(26))
    # Guard lower and upper rounding of every published parameter.
    for box,lo in [(ratio,'1.63276330493770863796145041'),
                   (a,'0.97127385936012007940938181'),
                   (dist,'0.97118271842830062061661503'),
                   (ideal-E,'0.00000072723483960745040975')]:
        p,q=box.bounds()
        assert Q(lo)<p<=q<Q(lo)+Q(1,10**26)
    assert E.h<example.l and E.h<fix(Q('-8.611')).l
    assert E.h-E.l<10**26
    for v,left,right in [(E,'-8.611070459371387','-8.611070459371385'),
                         (ratio,'1.63276329','1.63276332'),
                         (a,'0.9712738','0.9712740'),
                         (dist,'0.9711826','0.9711829'),
                         (a*a,'0.943','0.944')]:
        assert Q(left)<v.bounds()[0]<v.bounds()[1]<Q(right)
    assert IDEAL-Q(1,4000)<l<h<IDEAL-Q(1,8000)
    assert Q('-8.6110704593713856049165582682') < E.bounds()[0]
    assert E.bounds()[1] < Q('-8.6110704593713856049165582681')
    # Near a stationary value, preserve the correlation of A and B.
    # P'(l)=A(l) G(l)/(4l B(l)^2). Convexity gives a one-sided linear error.
    t=Al.bounds()[1]*(-gl.bounds()[0])/(4*l*Bl.bounds()[0]**2)
    assert 0<t<Q(1,10**30) and h-l==Q(1,10**34)
    low=El.bounds()[0]-t*(h-l)
    high=El.bounds()[1]
    assert Q('-8.6110704593713856049165582681121545903300') < low < high < Q('-8.6110704593713856049165582681121545903299')
    print('tangent at L, minimum',show(low,high,40))
    print('PASS: column gap >= min(0.050,15*(x-x*)^2) plus scale penalty')
    return low,high

if __name__=='__main__':
    main()
