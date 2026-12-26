"""Alternative exact certificate check. No imports from the first verifier.
Use prefix sums of shifted power coefficients. Eliminate the angle with a
homogeneous substitution instead of finding critical points.
"""
import json
from itertools import accumulate, zip_longest
from math import comb, factorial, lcm
from fractions import Fraction as F
from pathlib import Path

def need(ok,msg):
    if not ok:
        raise ArithmeticError(msg)

def plus(x,y):
    return [a+b for a,b in zip_longest(x,y,fillvalue=0)]

def times(p,z):
    return [t*z for t in p]

def product(x,y):
    z=[0]*(len(x)+len(y)-1)
    for i,a in enumerate(x):
        if a:
            for j,b in enumerate(y):
                z[i+j]+=a*b
    return z

def shift(p,a):
    # In place triangular Taylor transform on a copy.
    d=p[:]
    for i in range(len(p)-1,0,-1):
        for j in range(i-1,len(p)-1):
            d[j]+=a*d[j+1]
    return d

def shifted(p,a,h):
    # Clear denominators in p(a+h*x).
    f=lcm(*(z.denominator for z in p))
    g=lcm(a.denominator,h.denominator)
    v=[int(f*z)*g**(len(p)-1-i) for i,z in enumerate(p)]
    return [c*int(g*h)**i for i,c in enumerate(shift(v,int(a*g)))]

def positive(p,a,b):
    # On [0,1], nonnegative prefix sums imply p >= 0 by summation by parts.
    todo=[(shifted(p,a,b-a),0)]
    leaves=0
    while todo:
        q,d=todo.pop()
        if min(accumulate(q))>=0:
            leaves+=1
            continue
        need(q[0]>=0 and sum(q)>=0 and d<36,'endpoint negative or inconclusive')
        half=[c<<(len(q)-1-i) for i,c in enumerate(q)]
        todo.extend(((half,d+1),(shift(half,1),d+1)))
    return leaves

def half_line(p,a,cut):
    need(min(shifted(p,cut,1))>=0,'unproved tail')
    return positive(p,a,cut)+1

def direct_legendre(q):
    p=[0]*len(q)
    for ell,value in enumerate(q):
        for k in range(ell//2+1):
            p[ell-2*k]+=value*(-1)**k*comb(ell,k)*comb(2*ell-2*k,ell)/2**ell
    return p

def homogeneous(poly,L,U):
    # Coefficients in z of (1+z)^m Q((L+U*z)/(1+z)), themselves in y.
    rows=[[poly[-1]]]
    for c in reversed(poly[:-1]):
        n=len(rows)
        out=[[c*comb(n,i)] for i in range(n+1)]
        for j,r in enumerate(rows):
            out[j]=plus(out[j],product(L,r))
            out[j+1]=plus(out[j+1],product(U,r))
        rows=out
    return rows

def prove_box(base,penalty,P,lo,hi,L,U,level=0):
    count=0
    for i,row in enumerate(homogeneous(P,L,U)):
        r=plus(times(base,comb(len(P)-1,i)),product(penalty,row))
        try:
            count+=positive(r,lo,hi)
        except ArithmeticError:
            need(level<9,'angular subdivision exhausted')
            M=times(plus(L,U),F(1,2))
            a,x=prove_box(base,penalty,P,lo,hi,L,M,level+1)
            b,y=prove_box(base,penalty,P,lo,hi,M,U,level+1)
            return a+b,x+y
    return 1,count

def run():
    data=json.loads(Path(__file__).with_name('certificate.json').read_text(encoding='utf8'))
    p,q=[list(map(F,data[k])) for k in ('p','q')]
    a,b=[F(data[k]) for k in ('a','b')]
    need(F(data['s'])==2 and len(p)==81 and len(q)==17,'family')
    need((a,b)==(F(24,25),F(99,100)) and q[0]>0 and min(q)>=0,'angular input')
    n=half_line(p,0,256)
    print('frequency prefix leaves',n)
    # R_0=0, R_1=1, R_{j+1}=2 R_j - (1+y) R_{j-1}
    R=[[0],[1]]
    for i in range(1,84):
        R.append(plus(times(R[-1],2),product([-1,-1],R[-2])))
    H=[0]
    for j,c in enumerate(p):
        H=plus(product(H,[1,1]),times(R[j+4],c*factorial(j+3)))
    coef=[comb(84,i) for i in range(85)]
    Y=[0]*6+times(coef,4096)
    G=plus(product(coef,[1,0,0,-128]),[0]*6+times(H,-4096))
    short=F(7,10)
    alpha=F(121,100)
    need(a*a+short**2>b*b and short<a and b<2*a,'pieces')
    need(short**-12-2*short**-6>=H[0]+alpha*sum(q),'short bound')
    P=direct_legendre(q)
    need(sum(P)==sum(q),'Legendre normalisation')
    tail=half_line(G,b*b,1024)
    print('far prefix leaves',tail)
    K=times(Y,-alpha)
    edges=[short**2/4,a*a/4,b*b/4,a*a,b*b]
    for i,(left,right) in enumerate(zip(edges,edges[1:])):
        base=plus(G,times(Y,q[0])) if i==1 else G
        count=positive(base,left,right)
        L=[1,-2/a**2] if i<3 else [-1]
        U=[1,-2/b**2]
        boxes,total=prove_box(base,K,P,left,right,L,U)
        print('radial piece',i+1,'angular pieces',boxes,'prefix leaves',count+total)
    val=(H[0]+sum(q))/2
    need(val==F(20554596772922367,2251799813685248),'exact cost')
    need(val<=F('9.128074639674'),'energy rounding')
    print('prefix check passed, E/N >= -9.128074639674')

if __name__=='__main__':
    run()
