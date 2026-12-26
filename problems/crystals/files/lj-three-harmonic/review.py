"""Team cross-check. Independent arithmetic and proofs for the degree-16
angular certificate, the old finite-row comparison and the examples.
This script uses only Python 3.9+ and the two JSON inputs beside it.
"""
from fractions import Fraction as R
from math import comb, factorial, gcd, lcm, ceil, floor
from pathlib import Path
import json


def need(ok, detail):
    if not ok:
        raise ArithmeticError(detail)


def read(name):
    return json.loads(Path(__file__).with_name(name).read_text(encoding="utf8"))


def fixed(q,n=15,up=False):
    z=(ceil if up else floor)(q*10**n)
    return ("-" if z<0 else "")+str(abs(z)//10**n)+"."+str(abs(z)%10**n).zfill(n)


def trim(a):
    while len(a)>1 and not a[-1]:
        a.pop()
    return a


def plus(*terms):
    a=[0]*max(map(len,terms))
    for term in terms:
        for i,x in enumerate(term):
            a[i]+=x
    return trim(a)


def sc(a,k):
    return trim([v*k for v in a])


def mul(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y:
                    out[i+j]+=x*y
    return trim(out)


def power(a,n):
    b=[1]
    for _ in range(n):
        b=mul(b,a)
    return b


def val(p,x):
    t=0
    for a in reversed(p):
        t=t*x+a
    return t


def primitive(p):
    """Clear denominators, preserve signs, remove content."""
    z=lcm(*(x.denominator for x in p))
    a=trim([x.numerator*(z//x.denominator) for x in p])
    g=gcd(*a)
    return [x//g for x in a] if g>1 else a


def chain(p):
    """Primitive Sturm chain. Pseudo-division multiplies by POSITIVE factors."""
    a=primitive(p)
    b=primitive([i*a[i] for i in range(1,len(a))])
    rows=[a,b]
    while len(b)>1:
        r=a[:]
        while len(r)>=len(b):
            h=r[-1] if b[-1]>0 else -r[-1]
            f=abs(b[-1])
            m=len(r)-len(b)
            r=[x*f for x in r]
            for i,y in enumerate(b):
                r[m+i]-=h*y
            trim(r)
        r=primitive([-x for x in r])
        need(r!=[0], "nontrivial gcd in Sturm check")
        rows.append(r)
        a,b=b,r
    return rows


def sign_eval(p,x):
    if x is None:
        v=p[-1]
    else:
        u,vv=x.numerator,x.denominator
        v,d=p[-1],vv
        for j in reversed(range(len(p)-1)):
            v=v*u+p[j]*d
            d*=vv
    return (v>0)-(v<0)


def variations(rows,x):
    last=changes=0
    for p in rows:
        s=sign_eval(p,x)
        if s:
            changes+=int(last*s<0)
            last=s
    return changes


def sturm_positive(p):
    rows=chain(p)
    a,b=variations(rows,0),variations(rows,None)
    need(p[0]>0 and p[-1]>0 and a==b,("spectrum failed",a,b))
    return a,b


def derivative_cover(q):
    dq=[j*q[j] for j in range(1,len(q))]
    rows=chain(dq)
    def at(x):
        need(sign_eval(rows[0],x)!=0,"root at subdivision point")
        return variations(rows,x)
    stack=[(R(-1),R(1),at(-1),at(1))]
    out=[]
    while stack:
        l,h,vl,vh=stack.pop()
        if vl==vh:
            continue
        need(vl>vh,"sign variation ordering")
        if h-l<=R(1,2**70) and vl-vh==1:
            # Directed interval Horner on [l,h], not a derivative bound.
            bot=top=q[-1]
            for c in q[-2::-1]:
                corners=[l*bot,h*bot,l*top,h*top]
                bot,top=c+min(corners),c+max(corners)
            out.append((l,h,bot,top))
        else:
            mid=(l+h)/2
            vm=at(mid)
            stack.extend([(mid,h,vm,vh),(l,mid,vl,vm)])
    need(len(out)==at(-1)-at(1),"critical points lost")
    return out


def translate(a,u):
    """Power coefficients of a(x+u), integer shift."""
    b=[a[-1]]
    for c in a[-2::-1]:
        b=[u*b[0]+c]+[x+u*y for x,y in zip(b,b[1:])]+[b[-1]]
    return b


def centered(p,l,h):
    """Positive multiple of p((l+h)/2 + (h-l)*z/2) for -1<=z<=1."""
    mid,rad=(l+h)/2,(h-l)/2
    den=lcm(mid.denominator,rad.denominator)
    a=primitive(p)
    co=translate([v*den**(len(a)-1-j) for j,v in enumerate(a)],int(mid*den))
    return [v*int(rad*den)**j for j,v in enumerate(co)]


def positive(p,l,h):
    """Uniform interval proof by signed even/odd bounds about midpoints."""
    l,h=R(l),R(h)
    need(l<=h,"reversed bounds")
    todo=[(centered(p,l,h),0)]
    leaves=depth=0
    while todo:
        c,d=todo.pop()
        bound=c[0]-sum(map(abs,c[1::2]))+sum(min(v,0) for v in c[2::2])
        if bound>=0:
            leaves+=1
            depth=max(depth,d)
            continue
        need(c[0]>=0 and sum(c)>=0 and sum(c[::2])>=sum(c[1::2]),"negative endpoint/midpoint")
        need(d<60,"interval precision exhausted")
        half=[v<<(len(c)-1-j) for j,v in enumerate(c)]
        todo.extend([(translate(half,1),d+1),(translate(half,-1),d+1)])
    return leaves,depth


def legendre(q):
    # Rodrigues via Leibniz: P_l(t) = sum binom(l,j)^2 (t-1)^(l-j) (t+1)^j / 2^l.
    p=[0]
    for n,coef in enumerate(q):
        if coef:
            for j in range(n+1):
                p=plus(p,sc(mul(power([-1,1],n-j),power([1,1],j)),
                             R(comb(n,j)**2,2**n)*coef))
    need(val(p,1)==sum(q),"Legendre normalization")
    return p


def transform(p):
    """Derive H(r)=2t^3*S(t), t=4/(4+r^2), via the inverse B_j transform."""
    d=len(p)-1
    b=[c*R(factorial(j+3),2**j) for j,c in enumerate(p)]
    a=[sum(b[i]*comb(i,j) for i in range(j,d+1)) for j in range(d+1)]
    U0,U1=[1],[-2,4]
    S=[0]
    for c in a:
        S=plus(S,sc(U1,c))
        U0,U1=U1,plus(mul([-2,4],U1),sc(U0,-1))
    h0=sum(v*factorial(j+4) for j,v in enumerate(p))
    need(2*val(S,1)==h0,"diagonal normalization")
    # Direct complex exponential integral, represented as two rational numbers.
    for u in (R(1,2),R(39,80),R(1),R(13,8)):
        t=1/(1+u*u)
        x,y=1,0
        exact=0
        for j in range(len(p)+4):
            if j>=4:
                exact+=p[j-4]*factorial(j-1)*y/u
            x,y=t*(x-u*y),t*(y+u*x)
        need(exact==2*t**3*val(S,t),"scale/transform check")
    return h0,S

def T(r):
    return R(4)/(4+r*r)


def Qendpoint(q,radius):
    """t^d Q(1-2(1-t)/(radius^2*t))."""
    d=len(q)-1
    k=R(2)/radius**2
    p=[0]
    for j,w in enumerate(q):
        p=plus(p,[0]*(d-j)+sc(power([-k,1+k],j),w))
    return p


def certify(p,q,a,b,alpha):
    """Test the supplied certificate at all physical angles and frequencies."""
    need(len(p)==81 and len(q)>1 and q[0]>0 and min(q)>=0,"degree or coefficient")
    c=R(7,10)
    need(0<c<a<b<2*a and b*b<a*a+c*c,"short/long split")
    need(alpha==R(121,100) and alpha**2>alpha+R(1,4),"deletion inequality")
    print("Sturm variations p at zero and +infinity:",*sturm_positive(p))
    h0,S=transform(p)
    # V=(t/(4(1-t)))^6-2(t/(4(1-t)))^3, H=2t^3*S(t).
    # Tail L = 4096(1-t)^6*(V-H)/t^3, not divided by t at t=0.
    A=power([1,-1],6)
    L=plus([0,0,0,1],sc(power([1,-1],3),-128),sc(mul(A,S),-8192))
    Z=sc(A,4096)
    raw=[0]*3+L
    print("short slack >=",fixed(c**-12-2*c**-6-h0-alpha*sum(q),10))
    need(c**-12-2*c**-6>h0+alpha*sum(q),"short")
    print("tail t in [0,4/(4+4b^2)]: leaves, depth",positive(L,0,T(2*b)))
    need(val(L,T(R(39,40)))<0,"expected shell-free counterexample")
    need(val(L,T(2*b))>=0,"tail endpoint")
    print("negative control V-H at r=39/40:",fixed(val(raw,T(R(39,40)))/val(Z,T(R(39,40))),12))
    Q=legendre(q)
    degree=len(Q)-1
    extrema=derivative_cover(Q)
    print("Sturm isolation: critical intervals",len(extrema),"positive",sum(v>0 for _,_,_,v in extrema))
    lower=Qendpoint(Q,a)
    upper=Qendpoint(Q,b)
    # At fixed u, feasible t between 1/(1+b^2*(1-u)/2) and 1/(1+a^2*(1-u)/2).
    for i,(lo,hi) in enumerate(zip([c,a,b,2*a],[a,b,2*a,2*b])):
        l,h=T(hi),T(lo)
        reward=q[0] if i==1 else R(0)
        base=plus(raw,sc(Z,reward))
        checks=[]
        def cover(f,x,y):
            checks.append(positive(f,x,y))
        cover(base,l,h)
        def poly_end(angular):
            cover(plus([0]*degree+base,sc(mul(Z,angular),-alpha)),l,h)
        poly_end(upper)
        if hi<=2*a:
            poly_end(lower)
        else:
            cover(plus(base,sc(Z,-alpha*val(Q,-1))),l,h)
        for u,v,bot,top in extrema:
            if top<=0:
                continue
            tl=max(l,2/(2+b*b*(1-u)))
            th=min(h,2/(2+a*a*(1-v)))
            if tl<=th:
                cover(plus(base,sc(Z,-alpha*top)),tl,th)
        print("closed r",lo,hi,"reward",int(reward>0),"polys",len(checks),
              "leaves",sum(n for n,d in checks),"maxdepth",max(d for n,d in checks))
    C=(h0+sum(q))/2
    print("exact H(0)/2",h0/2,"Q(1)/2",sum(q)/2,"cost",C)
    print("lower endpoint",fixed(-C,12),"alpha",alpha)
    return C

def spectral_row(x):
    # Coefficients of -6 B_j, direct sum, with one integer denominator per j.
    u,v=x.numerator,x.denominator
    for j in range(81):
        f=factorial(j+3)
        s=sum(comb(j,i)*(2*u)**i*(-v)**(j-i)*(f//factorial(i+3))
              for i in range(j+1))
        yield R(-6*s,f*v**j)


def physical_row(x):
    # U_l(x) from the generating function 1/(1-2xz+z^2).
    u,v=x.numerator,x.denominator
    for ell in range(1,82):
        num=sum(comb(ell-j,j)*(2*u)**(ell-2*j)*(-v*v)**j for j in range(ell//2+1))
        yield R(num,v**ell)


def old_upper(obj):
    need(obj["d"]==80 and R(obj["s"])==2,"old family")
    rows=obj["dual"]
    e=[R(j+2) for j in range(81)]
    obs=[]
    for tag,t,w in rows:
        t,w=R(t),R(w)
        need(w>=0,"negative dual weight")
        if tag=="k":
            need(t>=0,"negative k")
            cols=spectral_row(t)
        else:
            need(tag=="x" and -1<t<1,"bad space row")
            cols=physical_row(t)
            tau=(1+t)/2
            obs.append((4*(1-tau)/tau,w/tau**3))
        for j,val_j in enumerate(cols):
            e[j]+=w*val_j
    need(len(rows)==81 and len(obs)==41,"row counts")
    M=sum(w*(y**-6-2*y**-3) for y,w in obs)/2
    delta=2*83**6*sum(abs(r) for r in e)
    need(delta<R(1,10**40) and M<0,"old LP residual")
    U=M/(1+delta)
    need(delta>0,"zero residual")
    print("exact dual residual: ceil(1e50 * delta)",ceil(delta*10**50))
    print("old upper rounded up",fixed(U,21,True))
    need(U<=R("-9.131675566769957437089"),"published upper bound")
    obs.sort()
    y0,m=obs[0]
    need(y0<obs[1][0],"first radial row multiplicity")
    angles=[1-y/(2*y0) for y,w in obs if y<=4*y0]
    cubic=legendre([249,726,1312,1024])
    need(cubic==mul(mul([-1,2],[11,32]),[37,40]),"cubic coefficients")
    need(len(angles)==5 and angles[0]==R(1,2),"angle count")
    need(all(-1<=u<=R(-37,40) or R(-11,32)<=u<=R(1,2) for u in angles),"cubic ranges")
    need(max(val(cubic,u) for u in angles)<=0 and m>R(3311,249),"cubic test")
    low=angles[-1]
    d1=(R(3,2)+low)/4
    d2=(R(-3,8)+(3*low**2-1)/2)/4
    need(min(d1,d2)>0,"degree 2 law")
    print("cubic cosines rounded down",*[fixed(t,9) for t in angles])
    print("degree 1,2 off-diagonal means >=",fixed(d1,9),fixed(d2,9))
    print("first-shell cubic ceiling",fixed(R(3311,249),10,True))
    return U,obs


def bands_check(obs,obj):
    limits=[(R("0.97"),R("0.98")),(R("1.55"),R("1.598")),(R("1.86"),R("1.915"))]
    a,b=limits[0]
    B=R("9.8")
    G=legendre([1,R(".45"),0,R(".8"),R(".15"),0,0,0,5,R("2.4")])
    need(sum(G)==B,"G(1)")
    for l,h in limits:
        need(a*a+l*l>b*b,"monotonicity")
        lo=max(-1,1-h*h/(2*a*a))
        hi=1-l*l/(2*b*b)
        print("G<=-1/250 on",lo,hi,"leaves/depth",positive(plus(sc(G,-1),[R(-1,250)]),lo,hi))
    need(val(G,R(1,2))<0 and 3*B+6*val(G,R(1,2))>=9,"tetrahedron")
    need(val(G,0)>0,"wrong-angle control")
    shells=[(R(x),R(w)) for x,w in obj["shells"]]
    L,tau=R(obj["R"]),R(obj["tau"])
    need(L==5 and L>2*b and len(shells)==48 and tau>0,"continuous tail")
    moment=lambda j:sum(w/x**j for x,w in shells)+tau*L**(3-j)/(j-3)
    ratio=moment(12)/moment(6)
    need(R("1.00258")**6<ratio<R("1.00259")**6,"c^6")
    mult=R("1.00326016176")
    print("c^6 in",fixed(ratio),fixed(ratio,15,True))
    for label,data in [("fixed",obs),("R5",[(x*x,w) for x,w in shells]),
                       ("rescaled",[(x*x,mult*w) for x,w in shells])]:
        count=[0]*3
        mass=extra=0
        for y,w in data:
            need(w>=0 and y>0,"distance mass")
            if y>4*b*b:
                continue
            seen=0
            for i,(l,h) in enumerate(limits):
                if l*l<=y<=h*h:
                    seen+=1
                    count[i]+=1
                    if not i:
                        mass+=w
            need(seen<=1,"band overlap")
            if not seen:
                extra+=w
        need(extra==0 and mass>B,"obstruction failed")
        print(label,"counts",count,"J",extra,"mass >=",fixed(mass,12),
              "required J >=",fixed((mass/B-1)/R("1.21"),12))
    return B


def review_controls(B):
    good=sturm_positive([1,-1,1])
    need(good[0]==good[1],"positive control")
    # One negative minimum between two positive endpoints.
    for check in [lambda:sturm_positive([99,-200,100]),
                  lambda:positive([99,-200,100],0,2),
                  lambda:positive([-1,1],0,1)]:
        try:
            check()
        except ArithmeticError:
            continue
        raise ArithmeticError("missed negative polynomial")
    need(positive([1,-2,1],0,2)[0]>0,"square")
    alpha=R(121,100)
    disc=R(1,4)+alpha-alpha**2
    need(disc==R(-41,10000),"discriminant")
    n,d=20,14
    need(n-d>B/2 and (n-B)**2+(B-n)*d<0,"alpha=1 does not fit pointwise step")
    print("deletion discriminant/B^2",disc,"pointwise failure at alpha=1, n=20 d=14 B=9.8")
    # Countermodel for the single-shell averages ONLY, not for R^3.
    # 19,000 disjoint regular 20-point simplices; two collinear packets.
    low,s=380000,400
    N=low+2*s
    orderedA=low*19+2*s*s
    orderedJ=2*s*(s-1)
    massT=low*19*18+2*s*s*(s-1)
    need((orderedA+massT)*N>=orderedA**2,"variance")
    moment_floor=low*(19-19*18)+2*s**3
    excess=orderedA-B*(N+alpha*orderedJ)
    need(moment_floor>0 and excess>0,"one-shell non-implication")
    need(R(39,40)-R(s-1,100000)>R(".97") and R(39,40)+R(s-1,100000)<R(".98"),"packets")
    slack=B*(orderedA+s*orderedJ)-(orderedA+massT)
    need(slack>=0,"averaged comparison")
    print("countermodel N, ordered A,J",N,orderedA,orderedJ,
          "angular floor",moment_floor,"averaged slack",slack,"excess",excess)
    # 26 actual collinear points: do NOT discard the penalty!
    pts=[R(i,5000)+off for off in (0,R(39,40)) for i in range(13)]
    diffs=[abs(x-y) for x in pts for y in pts if x!=y]
    good=sum(R(".97")<=v<=R(".98") for v in diffs)
    bad=sum(v<R(".97") for v in diffs)
    need(good>26*B and good-B*bad<=26*B and good+bad==len(diffs),"packet control")
    need(19+19*18*R(-7,16)<0,"deletion countermodel")
    print("controls passed, real packet counts",good,bad)


def main():
    cfg=read("certificate.json")
    sample=read("inputs.json")
    p,q=[list(map(R,cfg[k])) for k in ("p","q")]
    a,b=R(cfg["a"]),R(cfg["b"])
    need((a,b,R(cfg["s"]),len(q))==(R("0.96"),R("0.99"),2,17),"input family")
    U,obs=old_upper(sample['upper'])
    B=bands_check(obs,sample['r5'])
    review_controls(B)
    need(len(sample['rejected'])==2,'rejected spectra')
    for item,k in zip(sample['rejected'],('123709/7363','123707/7365')):
        need(item['k']==k,'rejected frequency')
        v=val(list(map(R,item['p'])),R(k))
        need(v<0,'expected a negative value')
        print('negative spectral control',k,fixed(v,16),fixed(v,16,True))
    old=certify(p,q,a,b,R(121,100))
    need(old==R(20554596772922367,2251799813685248) and -old-U>R("0.00360"),"cost")
    need(-old-U>=R("0.003600927096216550"),"improvement rounding")
    print("same-family gain >=",fixed(-old-U,18))
    print("verified exact claims and controls")


if __name__=="__main__":
    main()
