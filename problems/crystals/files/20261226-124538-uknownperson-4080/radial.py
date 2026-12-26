"""#230 fixed b. Both the radius-40 surrogate and the infinite crystal, all rational."""
from math import comb
from fractions import Fraction as F
from audit import pretty
from hcp import B,PIL,PIH,root,U,moments,geometry,ELO,EHI,REF232
M=F(1,3)+B*B/4
P=(root(M),root(M)+1)
assert 1 < 1/M < F('1.0001')**2
assert 6*36-42*4/F('1.3')**2>100 and 13>7*F('1.001')**6
def cutoff():
    lo,hi=[0]*29,[0]*29
    N=0
    for s,m,_,_ in geometry(F(1),B,40):
        t=root(1/s)
        l=h=U
        N+=m
        for j in range(1,29):
            l=l*t//U
            h=-(-h*(t+1)//U)
            lo[j]+=m*l
            hi[j]+=m*h
    print('reference a=1, R=40, sites',N)
    assert N==379326
    d=root(F(16,3)/B**2)
    C=(4*PIL*d/(U*3*40**3),4*PIH*(d+1)/(U*3*40**3))
    return {p:(F(lo[p],U),F(hi[p],U)) for p in range(6,29)},C

def sixth(x):
    i,j=0,2*U
    assert 0<x<64
    while j>i+1:
        k=(i+j)//2
        if k**6*x.denominator<=U**6*x.numerator: i=k
        else: j=k
    return F(i,U)

def show(label,pair,digits=15):
    l,h=pair
    assert l<=h
    print(label,pretty(l,digits),pretty(h,digits,True))

def evaluate(A,C,d,c):
    dl,du=d
    yl,yh=F(P[0],U)/du,F(P[1],U)/dl
    assert 0<=c<=F('0.012') and dl>=F('0.97') and 13*c<dl
    def power(p):
        # Terms through j=15 give a lower bound, through j=14 an upper.
        l=h=F(0)
        for j in range(16):
            a,b=A[p+j]
            k=comb(p+j-1,j)*(-c)**j
            x,y=k*yl**(p+j)*a,k*yh**(p+j)*b
            l+=min(x,y)
            if j<15: h+=max(x,y)
        return l,h
    a,b=power(6)
    g,h=power(12)
    u,v=power(7)
    s,t=power(13)
    value=(g/2-b-C[1]*yh**6,h/2-a-C[0]*yl**6)
    derivative=(6*(u-t),6*(v-s))
    scale=(12*(a-h),12*(b-g)) if not c else None
    return value,derivative,scale

def solve(cut):
    if cut:
        A,C=cutoff()
        cl,ch=F('.0117116476'),F('.0117116477')
        left,right=F('.9770948470872'),F('.9770948470873')
        tl,th=F('.0060526254'),F('.0060526266')
    else:
        A,C=moments(),(F(0),F(0))
        cl,ch=F('.0117116251'),F('.0117116253')
        left,right=F('.9770948370367'),F('.9770948370369')
        tl,th=F('.0060526143'),F('.0060526146')
    shells={}
    for s,n,_,_ in geometry(F(1),B,2):
        shells[s]=shells.get(s,0)+n
    assert sorted(shells.items())[:3]==[(M,6),(F(1),6),(M+1,6)]
    assert sorted(shells)[3]/M>F('2.6')
    assert (A[6][1]-6-6/M**3)*(M/F('.97')**2)**3<4
    a,b=A[6][0]+C[0],A[6][1]+C[1]
    g,h=A[12]
    d=(sixth(M**3*g/b),sixth(M**3*h/a)+F(1,U))
    ref=(-b*b/(2*g),-a*a/(2*h))
    print('model', 'cutoff' if cut else 'infinite')
    show('d0',d)
    show('2e(b)',[2*x for x in ref])
    f,der,scale=evaluate(A,C,d,F(0))
    show("sum V'",[2*x for x in der],10)
    show("sum r V' (without correction)",scale,10)
    if cut:
        show('2 x continuum half tail',(-2*C[1]*M**3/d[0]**6,-2*C[0]*M**3/d[1]**6),12)
    display=(F('.971182719'),)*2
    _,dg,ds=evaluate(A,C,display,F(0))
    show("at printed d0: sum V'",[2*x for x in dg],12)
    show("at printed d0: sum r V' (raw)",ds,12)
    shown=evaluate(A,C,display,F('.011712'))[0]
    show("at printed d0, c=0.011712, 2F",[2*x for x in shown])
    assert evaluate(A,C,d,cl)[1][1]<0<evaluate(A,C,d,ch)[1][0]
    def minimum(bounds,c):
        assert c<1-bounds[1]
        v,r,_=evaluate(A,C,bounds,c)
        return v[0]-max(map(abs,r))**2/200,v[1]
    assert ch<1-d[1] and th<1-right
    show('c0',(cl,ch),10)
    opt=minimum(d,(cl+ch)/2)
    check98=minimum((F('.98'),)*2,F('.003270'))
    show('min 2F at d=0.98',[2*x for x in check98],10)
    assert check98[0]>EHI
    show('min 2F at d0',[2*x for x in opt])
    print('crossing: endpoints')
    lo=minimum((left,left),(tl+th)/2)
    hi=minimum((right,right),(tl+th)/2)
    show('d',(left,right),13)
    show('left half',lo,16)
    show('right half',hi,16)
    low,high=ref if cut else (ELO,EHI)
    assert lo[1]<low<high<hi[0]
    assert evaluate(A,C,(left,right),tl)[1][1]<0<evaluate(A,C,(left,right),th)[1][0]
    show('c at crossing',(tl,th),10)

    # At common HCP baseline, separate the effect of the objective from that of the baseline.
    def certify(label,T,l,h,c,baseline):
        L,H=F(l),F(h)
        assert F('.97')<L<H<1-F(c)
        def side(z):
            v,g,_=evaluate(T,C,(z,z),F(c))
            return v[0]-max(map(abs,g))**2/200-baseline[1],v[1]-baseline[0]
        gapl,gaph=side(L),side(H)
        assert gapl[1]<0<gaph[0]
        print(label,l,h,'sign bounds',pretty(gapl[1],21,True),pretty(gaph[0],21))
        return L,H
    if cut:
        orig=certify('40 vs own',A,'.977094847087240758','.977094847087240759','.006052626',ref)
        certify('40 vs independent',A,'.9770948529874','.9770948529876','.00605262',(ELO,EHI))
        common=certify('40 vs #232',A,'.977094852987515040','.977094852987515071','.00605262',REF232)
        return orig,common
    tight=moments(R=40,K=20)
    assert all(max(tight[j][0],A[j][0])<min(tight[j][1],A[j][1]) for j in A)
    return certify('infinite vs #232',tight,'.977094837036782750','.977094837036782751','.006052614415',REF232)

if __name__=='__main__':
    original,common=solve(True)
    exact=solve(False)
    for name,r,l in [('net',original,exact),('objective',common,exact),('baseline',common,original)]:
        show(name,(r[0]-l[1],r[1]-l[0]),18)
