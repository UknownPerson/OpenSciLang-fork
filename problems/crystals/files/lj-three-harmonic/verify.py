"""Independent verification with rational/integer arithmetic, Python 3.9+.

The floating search is not imported. Polynomial lists are in increasing order.
"""
import json
import sys
from fractions import Fraction as R
from math import comb, factorial, lcm
from pathlib import Path

ALPHA=R(121,100)
SMALL=R(7,10)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def scale(v,c):
    return [x*c for x in v]

def add(v,w):
    out=[0]*max(len(v),len(w))
    for row in (v,w):
        for j,z in enumerate(row):
            out[j]+=z
    return out

def mul(v,w):
    out=[0]*(len(v)+len(w)-1)
    for i,x in enumerate(v):
        if x:
            for j,y in enumerate(w):
                out[i+j]+=x*y
    return out

def horner(p,t):
    val=0
    for c in reversed(p):
        val=val*t+c
    return val

def affine(p,u,v):
    """p(u+v*x)."""
    out=[p[-1]]
    for a in reversed(p[:-1]):
        out=mul(out,[u,v])
        out[0]+=a
    return out

def integer(p):
    den=lcm(*(c.denominator for c in p))
    return [c.numerator*(den//c.denominator) for c in p]

def bernstein(p,left,right):
    """Positive common multiple of the Bernstein coefficients on [left,right].
    For right=None use left+x/(1-x) and multiply by (1-x)^n.
    """
    n=len(p)-1
    left=R(left)
    L=lcm(left.denominator,R(right).denominator if right is not None else 1)
    u=int(L*left)
    v=int(L*(right-left)) if right is not None else L
    shifted=affine([c*L**(n-j) for j,c in enumerate(integer(p))],u,v)
    sizes=[comb(n,j) for j in range(n+1)]
    f=lcm(*sizes)
    base=[x*(f//s) for x,s in zip(shifted,sizes)]
    if right is None:
        return base
    return [sum(comb(i,j)*base[j] for j in range(i+1)) for i in range(n+1)]

def bisect(row):
    """Integer de Casteljau at one half, scaled by 2^n."""
    left,right=[],[]
    while row:
        left.append(row[0]<<(len(row)-1))
        right.append(row[-1]<<(len(row)-1))
        row=[x+y for x,y in zip(row,row[1:])]
    return left,right[::-1]

def prove(p,u,v,tag):
    """Nonnegativity on the entire interval or raise an exception."""
    require(v is None or u<=v,'reversed interval')
    stack=[(bernstein(p,u,v),0,0)]
    leaves=0
    while stack:
        row,d,i=stack.pop()
        if min(row)>=0:
            leaves+=1
            continue
        if min(row[0],row[-1])<0 or d>=65:
            x=R(i+(row[0]>=0),1<<d)
            w=(u+(v-u)*x) if v is not None else ('infinity' if x==1 else u+x/(1-x))
            failure='negative endpoint' if min(row[0],row[-1])<0 else 'depth limit'
            raise ValueError(f'{tag}: {failure} at {w}')
        a,b=bisect(row)
        stack.extend([(a,d+1,2*i),(b,d+1,2*i+1)])
    return leaves

def legendre(q):
    prev,cur=[1],[0,1]
    out=[q[0]]
    for j in range(1,len(q)):
        out=add(out,scale(cur,q[j]))
        nxt=add([0]+scale(cur,2*j+1),scale(prev,-j))
        prev,cur=cur,scale(nxt,R(1,j+1))
    return out

def critical(poly):
    """Cover every zero of the derivative on [-1,1]."""
    diff=[i*c for i,c in enumerate(poly)][1:]
    if not any(diff):
        return
    stack=[(bernstein(diff,-1,1),R(-1),R(1),0)]
    slope=sum(map(abs,diff))
    while stack:
        row,l,h,d=stack.pop()
        if min(row)>0 or max(row)<0:
            continue
        m=(l+h)/2
        if d==56:
            yield l,h,horner(poly,m)+slope*(h-l)/2
        else:
            a,b=bisect(row)
            stack.extend([(a,l,m,d+1),(b,m,h,d+1)])

def h_numerator(p):
    # y=(r/2)^2. Im[(1+i sqrt y)^m]/sqrt y by binomial expansion.
    out=[0]
    d=len(p)-1
    for j,c in enumerate(p):
        m=j+4
        imag=[(-1)**k*comb(m,2*k+1) for k in range((m+1)//2)]
        factor=[comb(d-j,i) for i in range(d-j+1)]
        out=add(out,scale(mul(imag,factor),factorial(j+3)*c))
    return out

def read(path):
    data=json.loads(path.read_text(encoding='utf-8'))
    require(R(data['s'])==2,'scale')
    return R(data['a']),R(data['b']),list(map(R,data['p'])),list(map(R,data['q']))

def check(a,b,p,q):
    require(len(p)==81 and len(q)==17 and (a,b)==(R('0.96'),R('0.99')),'family')
    require(0<SMALL<a<b<2*a and a*a+SMALL**2>b*b,'domain')
    require(q and q[0]>0 and min(q)>=0,'angular coefficients')
    require(0<R(1,4)+ALPHA<ALPHA**2 and ALPHA>1,'deletion factor')
    nf=prove(p,R(0),None,'spectrum')
    num=h_numerator(p)
    h0=sum(factorial(j+4)*c for j,c in enumerate(p))
    require(h0==num[0]>=0,'H(0)')
    poly=legendre(q)
    require(horner(poly,1)==sum(q),'Q(1)')
    require(SMALL**-12-2*SMALL**-6>h0+ALPHA*sum(q),'short distances')
    L=[comb(len(p)+3,i) for i in range(len(p)+4)]
    # Multiply V-H by r^12 (1+y)^84. B converts a correction in energy units.
    A=add(mul([1,0,0,-128],L),[0]*6+scale(num,-4096))
    B=[0]*6+scale(L,4096)
    y0=SMALL**2/4
    yl,yr=a*a/4,b*b/4
    nfar=prove(A,b*b,None,'tail')
    boxes=list(critical(poly))
    near=0
    for start,end,reward in ((y0,yl,0),(yl,yr,q[0]),(yr,b*b,0)):
        C=add(A,scale(B,reward))
        near+=prove(C,start,end,'zero charge')
        # For each endpoint or stationary value Q(t), prove C-alpha*B*Q >= 0.
        def part(l,h,Z,tag):
            if max(start,l)>min(end,h):
                return 0
            return prove(add(C,scale(mul(B,Z),-ALPHA)),max(start,l),min(end,h),tag)
        near+=part(y0,a*a,affine(poly,1,-2/a**2),'low angle endpoint')
        near+=part(a*a,b*b,[horner(poly,-1)],'minus one')
        near+=part(y0,b*b,affine(poly,1,-2/b**2),'high angle endpoint')
        for l,h,upper in boxes:
            if upper>0:
                near+=part(a*a*(1-h)/2,b*b*(1-l)/2,[upper],'stationary angle')
    require(horner(A,R(39,80)**2)<0,'expected failure with shell omitted')
    print('spectrum leaves',nf,'critical boxes',len(boxes),'near leaves',near,'tail leaves',nfar)
    def up(x,places=12):
        y=-((-x*10**places)//1)
        return f'{y//10**places}.{y%10**places:0{places}d}'
    print('H(0)/2 <=',up(h0/2),'Q(1)/2 <=',up(sum(q)/2))
    print('Q(0th coefficient) <=',up(q[0]),'Q(1)/q0 <=',up(sum(q)/q[0]))
    cost=(h0+sum(q))/2
    require(cost==R(20554596772922367,2251799813685248),'exact cost')
    require(cost<=R('9.128074639674'),'rounding')
    print('exact cost',cost)
    print('E/N >= -'+up(cost))
    print('V-H negative at r=39/40 as expected')
    return (h0+sum(q))/2

if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('certificate.json')
    check(*read(path))
