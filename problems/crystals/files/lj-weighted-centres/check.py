"""Rational check of the two neighbourhood inequalities for the 3D LJ energy.

This program uses the established 10-direction lemma of lj-neighbor-shell.
It does not re-prove that lemma or use any floating point search code.
"""
from fractions import Fraction as Q
from math import factorial, comb, lcm
from pathlib import Path
import json


D,C,U,T,W,B = map(Q,('.91','1.07','1.375','1.42','1.44','.987'))
J,K,FAR = map(Q,('.910722','1.092018','2.209058'))
G,R,E = map(Q,('1.007','1.35','1.50'))
AUX = Q(1,6)


def need(ok, message):
    if not ok: raise ValueError(message)


def add(*p):
    v=[0]*max(map(len,p))
    for row in p:
        for i,x in enumerate(row):
            v[i]+=x
    return v


def mul(p,q):
    v=[0]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        if x:
            for j,y in enumerate(q):
                v[i+j]+=x*y
    return v


def scale(p,k):
    return [x*k for x in p]


def evaluate(p,t):
    v=0
    for c in reversed(p):v=v*t+c
    return v


def shift(p,j):
    return [0]*j+p


def cosine(deg):
    # Machin and alternating series. Only used for 0..96 degrees.
    def atan(n,m):
        return sum(Q((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(m))
    pilo=16*atan(5,10)-4*atan(239,11)
    pihi=16*atan(5,11)-4*atan(239,10)
    def series(a,n):
        return sum((-1)**i*a**(2*i)/factorial(2*i) for i in range(n))
    need(0<=deg<=96 and 3<pilo<pihi<Q(22,7),'pi range')
    return series(deg*pihi/180,10),series(deg*pilo/180,11)


def geometry_checks():
    # The Legendre comparison is only an elementary bound for the second graph.
    co=cosine(57)
    need(co[1]<Q('.545'),'cos 57')
    need(0<(1-J/2)<=co[0],'small angle')
    need(0<cosine(63)[0] and cosine(63)[1]<=1-K/2,'upper close angle')
    need(1-FAR/2<=cosine(96)[0]<cosine(96)[1]<0,'far angle')
    need(2-2*cosine(72)[0]<Q('1.382'),'pentagonal chord')
    # Legendre polynomials via the usual recurrence, coefficients low first.
    leg=[[Q(1)],[0,Q(1)]]
    for j in range(1,5):
        leg.append(scale(add(scale(shift(leg[j],1),2*j+1),
                             scale(leg[j-1],-j)),Q(1,j+1)))
    z=mul([Q('.84'),1],[Q('.23'),1])
    poly=mul([Q('-.545'),1],mul(z,z))
    rem=poly[:];coeff=[0]*6
    for j in reversed(range(6)):
        coeff[j]=rem[j]/leg[j][j]
        rem=add(rem,scale(leg[j],-coeff[j]))
    need(not any(rem) and min(coeff)>0 and sum(coeff)==sum(poly)<15*coeff[0],
         'Legendre bound')
    # a,b,z bound all primary and auxiliary radii.
    need(0<D<G<C<R<U<T<W<E,'cut order')
    a,b,z=Q('.948'),Q('.995'),Q('1.017')
    need(D<a<b<G and z<2*a and z*z-a*a<D*D,'auxiliary monotonicity')
    u=1-D*D/(2*z*z)
    need(1-(D/(2*z))**2<Q(17,19)**2,'extended neighbour cap')
    need(co[0]>Q('.544') and Q('.544')**2+(1-u*u)/2>u,'greedy colouring')
    diff=z*z-a*a
    need((b*b+z*z)/2-D*D/4+(diff/D)**2<D*D,'5 mixed small-angle centres')
    need(z*z-Q(1,4)+diff**2<D*D,'5 extended centres from 1')
    need(Q('1.382')*(z*z-Q('1.35')**2/4)+(diff/Q('1.35'))**2<D*D,
         '4 extended centres from 1.35')
    need(3*(T*T*(1/FAR-Q(1,4))-(diff/(2*T))**2)>C*C,'extended lens')
    need(4*B*B<=T*T+U*U and 4*b*b<=W*W+U*U,'main lens diameters')
    need(4*z*z<=Q('1.50')**2+U*U,'extended diameter')
    need((a*a+G**2)*K/2>Q('1.021')**2,
         'mixed upper-close exclusion')
    need(z*z*J<1 and b*b*FAR<E**2 and 1/FAR>Q(1,4),'mixed cutoffs')
    need((1-Q('.55')**2)**2<=Q(1,2),'outer weight')
    need(9+5+27*AUX==Q(37,2),'short pair cost')
    print('geometry: angles, Legendre <15, lens counts and six colours passed')


def read_layer(row):
    a,m,b,Y,c=row
    a,m,b,Y=(Q(x,10000) for x in (a,m,b,Y))
    c=Q(c)
    need(Q('.948')<=a<m<B and m<b<=Q('.995') and G<Y<=Q('1.017') and c>0,
         'radii or multiplier')
    A,M,Z=a*a,m*m,b*b
    need(Z*J<A*K and M*K<=Q('1.021')**2 and M*FAR>W**2,'transition order')
    u,v=M-A,Z-M
    need(2*(1-J/2)*v*max(u,v)**2<=J*A*v*v,'asymmetric spokes')
    need((B*B-M)/v>=Q('.55'),'mean squared radius')
    k=2*(1-J/2)*Y/(m+b)
    need(k<1,'secant slope')
    # For the mixed chord X + Y^2 - 2 cos(57 deg) Y sqrt(X), replace
    # cos by 1-J/2 and take a secant between M and Z.
    offset,slope=Y*Y-k*m*b,1-k
    need(0<offset+slope*M<offset+slope*Z<1,'mixed chord breakpoints')
    return A,M,Z,Y,c,offset,slope


def half(t,M,end,j):
    # Polynomial in physical squared distance X, active at t. Capped at the vertex.
    if (t-j*M)*(end-M)<=0:return [Q(1)]
    if (t-j*end)*(end-M)>=0:return [Q(0)]
    line=[-M/(end-M),1/(j*(end-M))]
    return add([Q(1)],scale(mul(line,line),-1))


def layer_poly(t,layer):
    # Coefficients of lambda*g(sqrt(X)) in X, on the piece selected by t.
    A,M,Z,Y,c,offset,slope=layer
    if t<=D**2:
        return [-c*Q(37,2)]
    prize=half(t,M,A if t<M else Z,Q(1))
    if G**2<t<Y**2:
        prize[0]+=AUX
    if t<=R**2:
        short=half(t,M,Z,J)
        ordinary=half(t,M,A,K)
        mixed=half(t,offset+slope*M,offset+slope*Z,Q(1))
        pen=scale(add(mul(short,short),mul(ordinary,ordinary),scale(mixed,AUX)),-Q(5,2))
    elif t<=T**2:
        pen=[-2]
    elif t<=W**2:
        pen=[Q(-3,2)]
    elif t<=E**2:
        far=half(t,M,Z,FAR)
        pen=add(scale(mul(far,far),AUX-1),[-2*AUX])
    elif t<=Y*Y*FAR:
        pen=[-AUX]
    else:
        pen=[0]
    if C*C<=t<=U*U:
        pen[0]-=2
    return scale(add(prize,pen),c)


def all_breaks(layers):
    out={t*t for t in (0,D,C,R,U,T,W,G,E)}
    for A,M,Z,Y,c,offset,slope in layers:
        out.update((A,M,Z,M*J,Z*J,A*K,M*K,M*FAR,Z*FAR,Y*Y,Y*Y*FAR,
                    offset+slope*M,offset+slope*Z))
    return sorted(out)


def integer(p):
    scale0=lcm(*(x.denominator for x in p))
    z=[int(x*scale0) for x in p]
    while len(z)>1 and z[-1]==0:z.pop()
    return z


def transform(coeff,L,H):
    # Homogeneous Horner evaluation at (L+H*x)/(1+x) or L+x.
    # Coefficients divided by C(n,i) are Bernstein ordinates up to a common scale.
    p=integer(coeff);n=len(p)-1
    den=lcm(L.denominator,H.denominator if H is not None else 1)
    a=int(L*den);b=int(H*den) if H is not None else den
    poly=[p[-1]];powers=1
    for j,k in enumerate(reversed(p[:-1]),1):
        poly=add(scale(poly,a),shift(scale(poly,b),1))
        powers*=den
        v=k*powers
        if H is None:poly[0]+=v
        else:
            for i in range(j+1):poly[i]+=v*comb(j,i)
    bins=[comb(n,i) for i in range(n+1)]
    l=lcm(*bins)
    return [a*(l//c) for a,c in zip(poly,bins)]


def positive(coeff,L=Q(0),H=None):
    stack=[(transform(coeff,L,H),0,0)]
    leaves=depth=0
    while stack:
        c,k,j=stack.pop()
        if min(c)>=0:
            leaves+=1;depth=max(depth,j);continue
        if min(c[0],c[-1])<0 or j>70:
            u=Q(k+int(c[0]>=0),2**j)
            x=L+(H-L)*u if H is not None else (L+u/(1-u) if u<1 else 'inf')
            raise ValueError('negative or inconclusive at '+str(x))
        a=[];b=[]
        while c:
            a.append(c[0]<<(len(c)-1))
            b.append(c[-1]<<(len(c)-1))
            c=[x+y for x,y in zip(c,c[1:])]
        stack.extend(((a,2*k,j+1),(b[::-1],2*k+1,j+1)))
    return leaves,depth


def numerator(s,p):
    # y=(r/s)^2. Use the binomial imaginary part directly.
    d=len(p)+3
    den=[comb(d,i) for i in range(d+1)]
    parts=[]
    for j,c in enumerate(p):
        k=j+4
        imag=[(-1)**l*comb(k,2*l+1) for l in range((k+1)//2)]
        parts.append(scale(mul(imag,[comb(d-k,i) for i in range(d-k+1)]),factorial(k-1)*c))
    num=add(*parts)
    h0=sum(factorial(i+4)*x for i,x in enumerate(p))
    need(h0==num[0] and h0>0,'origin check')
    difference=add(den,scale(shift(den,3),-2*s**6),scale(shift(num,6),-s**12))
    return difference,scale(shift(den,6),s**12),h0


def outward(x,digits=12):
    z=-(-x*10**digits//1)
    return f'{z//10**digits}.{z%10**digits:0{digits}d}'


def check(data,degree,claim):
    s=Q(data['s']);p=list(map(Q,data['p']))
    need(s==2 and len(p)==degree+1 and p[-1]>0,'spectrum')
    layers=[read_layer(row) for row in data['layers']]
    need(len(layers)==9,'expected nine layers')
    # Six points only: the long pair and the four corners of its square.
    # Each corner has q_i+f_i = 2. Account also for the chance of retaining
    # BOTH main spokes. This is before lambda and before halving the count.
    X=Q('.98')**2
    amounts=[]
    for layer in layers:
        A,M,Z=layer[:3]
        need(A<M<X<Z,'square spokes must lie on the falling branch')
        p0=1-((X-M)/(Z-M))**2
        need(0<p0<1 and p0==evaluate(half(X,M,Z,Q(1)),X),'square probability')
        amounts.append(4*Q(1,2)*p0*p0)
    need(Q('1.33766')<min(amounts)<=max(amounts)<Q('1.76137')<2,
         'retention-weighted square sum')
    print('square: 1.33766 < 2*P(0.98^2)^2 < 1.76137 in all nine layers')
    na,da=positive(p)
    base,den,h0=numerator(s,p)
    edges=all_breaks(layers);count=md=0
    def g(t):return add(*(layer_poly(t,row) for row in layers))
    for lo,hi in zip(edges,edges[1:]+[None]):
        poly=g((lo+hi)/2 if hi is not None else lo+1)
        # At a discontinuity the actual conservative polynomial is the smaller
        # of the one-sided corrections. Check it directly, as well as both sides.
        val=evaluate(g(lo),lo)
        y=lo/s**2
        need(evaluate(base,y)+val*evaluate(den,y)>=0,'jump endpoint')
        bonus=[z*s**(2*i) for i,z in enumerate(poly)]
        k,j=positive(add(base,mul(den,bonus)),y,None if hi is None else hi/s**2)
        count+=k;md=max(md,j)
    price=5*sum(layer[4] for layer in layers)
    cost=h0/2+price
    print('degree, scale, layers, distance pieces:',len(p)-1,s,len(layers),len(edges))
    print('Bernstein leaves (spectrum, space):',na,count,'depths:',da,md)
    print('h(0)/2 <=',outward(h0/2),'price <=',outward(price))
    t=Q('.975')**2
    need(evaluate(base,t/s**2)<0,'negative control without correction')
    need(evaluate(g(t),t)>0 and
         evaluate(base,t/s**2)+evaluate(g(t),t)*evaluate(den,t/s**2)>0,
         'positive control at 0.975')
    print('control at 0.975: uncorrected fails, corrected passes')
    # Keep this polynomial fixed. The tests distinguish the two new
    # features from simply re-running the two-point or one-layer search.
    t=Q('1.01346')**2
    margin=evaluate(base,t/s**2)/evaluate(den,t/s**2)+evaluate(g(t),t)
    need(all(G**2<t<row[3]**2 for row in layers),'auxiliary test radius')
    need(0<margin<Q(1,10**7) and margin-AUX*price/5<Q('-.0022'),'auxiliary control')
    t=Q('1.45')**2
    raw=evaluate(base,t/s**2)/evaluate(den,t/s**2)
    far4=-2*sum(row[4]*evaluate(half(t,row[1],row[2],FAR),t)**2 for row in layers)
    need(raw+far4<Q('-.008') and raw+evaluate(g(t),t)>Q('.002'),'far control')
    print('fixed spectrum: no auxiliary credit fails at 1.01346, four main centres fail at 1.45')
    print('exact cost:',cost)
    need(cost<=Q(claim),'bound not attained')
    print('using lj-neighbor-shell: E/N >= -'+outward(cost))
    return cost


def controls():
    need(positive([1,-2,1])[0]>0,'square control')
    for p in ([1,-3,1],[1,-1]):
        try:positive(p)
        except ValueError:pass
        else:raise ValueError('negative polynomial accepted')
    try:
        read_layer([9540,9750,9950,10180,'1'])
    except ValueError:
        pass
    else:
        raise ValueError('invalid band accepted')
    # +/- 1/sqrt(5) and -1 are the inner products in a regular icosahedron.
    need(0<cosine(Q(127,2))[1]**2<Q(1,5)<cosine(63)[0]**2 and
         cosine(Q(127,2))[0]>0 and cosine(96)[0]**2<Q(1,5),'icosahedral control')
    print('polynomial and auxiliary-band controls passed')
    # Four centres in a square on the perpendicular bisector of an edge.
    r=Q('1.45')
    radius=Q('.98')
    rho2=radius**2-r**2/4
    cos_theta=1-r**2/(2*radius**2)
    need(W<r<E and cosine(96)[1]<cos_theta<cosine(63)[0],'angle control')
    need(D**2<2*rho2<C**2<4*rho2<U**2 and D<radius<C,'square control')
    # Each centre has one opposite centre in [C,U], and no short neighbour.
    need(4*Q(1,1+1)==2 and 4*Q(1,1)>2,'midrange control')
    print('square: sum of reciprocal denominators only, 4 without midrange, 2 with it')

if __name__=='__main__':
    geometry_checks()
    controls()
    for name,degree,claim in [('solution.json',80,'9.109474015'),
                              ('solution96.json',96,'9.109469744')]:
        check(json.loads(Path(__file__).with_name(name).read_text(encoding='utf-8')),
              degree,claim)
