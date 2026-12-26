"""Direct check of the moved centre, complementary to the Taylor bound in witness.py.
Neighbour-to-neighbour separation is proved in witness.py. Only the centre changes.
"""
from collections import Counter
from math import isqrt
from hashlib import sha256
from pathlib import Path
from fractions import Fraction as F
from audit import pretty
from hcp import ELO, EHI

D, V, U = 10**10, 10**30, 10**32
Q, CAP = 11320, 12*48**2
raw = Path(__file__).with_name("step2.dat").read_bytes().replace(b"\r\n", b"\n")
assert sha256(raw).hexdigest()=="c43e078448417ec37d1df5b8ddeda62c9a8897ddbdf750aa34293604625a6f8b"
header,*pts=[tuple(map(int,row.split())) for row in raw.splitlines()]
assert header == (982200010,12000000,256) and len(pts)==574
A,H=(v*(V//10**9) for v in header[:2])
delta=96471685711212530225
assert delta>(9822*(D//10000))**2

def labels():
    planes=[Counter(),Counter()]
    last=[]
    for u in range(-96,97):
        for v in range(-166,167):
            e=v%3
            if e==2 or (u-e-(v-e)//3)%2: continue
            p=3*u*u+v*v
            if p<=CAP: planes[e][p]+=1
            if p<=Q:
                k=isqrt((Q-p)//8)
                if p+8*k*k==Q and k%2==e:
                    last.extend((u,v,z) for z in {k,-k})
    rows=sorted((p+8*k*k,-k,n) for k in range(-58,59)
                for p,n in planes[k%2].items() if 256<p+8*k*k<=CAP)
    assert len(last)==len(set(last))==72 and len(rows)==65155
    assert Counter(k for u,v,k in last)=={-j:n for q,j,n in rows if q==Q}
    assert len({q for q,j,n in rows})==5147 and sum(n for q,j,n in rows)==654672
    print("outer: 5147 shells, 65155 height groups, 654672 sites")
    return rows,sorted(last)

def squared(q,k,z):
    # Original position = scale * X. Bound horizontal and vertical parts separately.
    scale=A+isqrt(12*H*H//q)
    p=q-8*k*k
    left=p*scale**2//(12*V)
    right=p*(scale+1)**2//(12*V)+1
    a=isqrt(2*k*k*scale**2//3)
    b=isqrt(2*k*k*(scale+1)**2//3)+1
    if k<0: a,b=-b,-a
    a,b=a-z,b-z
    lo=left+(0 if a*b<=0 else min(a*a,b*b)//V)
    hi=right+max(a*a,b*b)//V+1
    assert hi>=lo and lo>V*452**2//100**2
    return lo,hi

def ticks(s,n=1):
    # floor(U*n*phi(sqrt(s/V)))
    return U*n*V**3*(V**3-2*s**3)//(2*s**6)

def add(a,b):
    return a[0]+b[0],a[1]+b[1]

def bounds(label,I):
    print(label,pretty(F(I[0],U),22),pretty(F(I[1],U),22,True))

def solve(rows,last,offset):
    z=offset*(V//D)
    core=[(x*x+y*y+(w-offset)**2)*(V//D**2) for x,y,w in pts]
    assert min(core)>delta*(V//D**2)
    scores=[ticks(s) for s in core]
    assert max(scores)+1<ticks(V*452**2//100**2)
    base=(sum(scores),sum(scores)+len(scores))
    n=len(core)
    prev=-1
    prevq=0
    edge={}
    for q,minus_k,count in rows:
        k=-minus_k
        l,h=squared(q,k,z)
        if z or q!=prevq: assert l>prev
        prev,prevq=h,q
        if q<Q:
            base=add(base,(ticks(l,count),ticks(h,count)+1))
            n+=count
        if q==Q: edge[k]=ticks(l),ticks(h)+1
    assert n==171822
    height=sorted(last,key=lambda item:(-item[2],item[0],item[1]))
    def take(points,j):
        values=base
        for u,v,k in points[:j]: values=add(values,edge[k])
        return values
    if offset!=50000:
        control=take(height,23)
        bounds("control z="+str(F(offset,D)),control)
        assert F(control[0],U)>EHI
        return
    assert min(core)==98678561610969816923*(V//D**2)
    assert height[21:24]==[(4,88,21),(42,-50,21),(46,-38,21)]
    print("min centre r^2 * 10^20 =",min(core)//(V//D**2))
    print("optimal boundary k counts",sorted(Counter(k for u,v,k in height).items(),reverse=True))
    for j in (22,23,24):
        best,worst=take(height,j),take(height[::-1],j)
        full=best[0],worst[1]
        bounds("all boundary choices "+str(n+j),full)
        if j==22: assert F(full[0],U)>EHI
        else: assert F(full[1],U)<ELO
        low=F(pretty(F(full[0],U),18))
        high=F(pretty(F(full[1],U),18,True))
        margin=low-EHI if j==22 else ELO-high
        print("18-decimal guaranteed margin",pretty(margin,18))
        assert margin>0
    best,old=take(height,23),take(last,23)
    bounds("optimal 171845",best)
    bounds("lexicographic 171845",old)
    bounds("lex minus optimal",(old[0]-best[1],old[1]-best[0]))
    assert best[1]<old[0] and F(old[1],U)<ELO
    assert F(take(last,24)[1],U)<ELO

if __name__=="__main__":
    groups,boundary=labels()
    for z in (50000,0,5000,500000):
        solve(groups,boundary,z)
