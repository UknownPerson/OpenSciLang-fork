"""Independent Cartesian proof of the nine-direction theorem.
Closed unit-vector dot window [-1,-104/1000] U [469/1000,530/1000].
Standard Python 3.10+. No input data. Run as python -I -B cartesian.py.
Graph and face routines adapted from our team's separate Cartesian check.
No edge-count, mirror or weighted-angle filter. The exceptional graph uses
the two-endpoint concavity argument in the accompanying proof.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import chain, combinations, permutations, product
from math import factorial, isqrt


def bits(u):
    while u:
        b=u&-u
        yield b.bit_length()-1
        u^=b

def canonical(g):
    # Split ordered cells by neighbour counts. Individualize a vertex if needed.
    def refine(cells):
        while True:
            out=[]
            for mask in cells:
                if not mask&(mask-1):
                    out.append(mask)
                    continue
                classes={}
                for v in bits(mask):
                    key=tuple((g[v]&m).bit_count() for m in cells)
                    classes[key]=classes.get(key,0)|(1<<v)
                out.extend(classes[k] for k in sorted(classes))
            if len(out)==len(cells):break
            cells=out
        if len(out)==len(g):
            ids=[m.bit_length()-1 for m in out]
            return tuple(sum(1<<i for i,m in enumerate(out) if g[v]&m) for v in ids)
        _,p=min((m.bit_count(),i) for i,m in enumerate(out) if m&(m-1))
        forms=[]
        visited=[]
        for v in bits(out[p]):
            if any(g[v]==g[w] for w in visited):
                continue
            visited.append(v)
            forms.append(refine(out[:p]+[1<<v,out[p]^(1<<v)]+out[p+1:]))
        return min(forms)
    return refine([(1<<len(g))-1])

def valid_link(g,m):
    d=m.bit_count()
    if d<3:return True
    val=[(g[i]&m).bit_count() for i in bits(m)]
    if d==3:return sum(val)<=4
    if d==4:return sorted(val)==[1,1,2,2]
    return d==5 and val.count(2)==5

def expand(g):
    # New vertex is one of minimum degree in the enlarged graph.
    n=len(g)
    elig=[v for v in range(n) if g[v].bit_count()<5]
    for d in range(min(5,len(elig),min(v.bit_count() for v in g)+1)+1):
        mandatory=sum(1<<v for v in range(n) if g[v].bit_count()<d)
        if mandatory.bit_count()>d:continue
        for added in combinations(elig,d):
            m=sum(1<<v for v in added)
            if mandatory&~m: continue
            if not valid_link(g,m): continue
            # An independent four among nonneighbours would make five.
            if any(not (g[a]>>b|g[a]>>c|g[a]>>e|g[b]>>c|g[b]>>e|g[c]>>e)&1
                      for a,b,c,e in combinations(bits(((1<<n)-1)^m),4)):continue
            # Nonadjacent neighbours cannot share another nonneighbour.
            if any(not (g[a]>>b)&1 and (g[a]&g[b]&~m) for a,b in combinations(added,2)): continue
            h=tuple(z|((m>>i&1)<<n) for i,z in enumerate(g))+(m,)
            if all(valid_link(h,h[i]) for i in added):
                yield h


def generate():
    catalog={(0,)}
    levels=[]
    for n in range(2,11):
        catalog={canonical(h) for g in catalog for h in expand(g)}
        levels.append(len(catalog))
        if n==9:
            masks=tuple(sum(1<<j for j in range(n) if j!=i and dot(V[i],V[j])>0) for i in range(n))
            require(canonical(masks) in catalog)
    require(levels==[2,4,9,17,41,85,178,296,366])
    print("graph counts (2 to 10 vertices)",*levels,flush=True)
    for g in catalog:
        require(all(not ((g[i]>>i)&1) and g[i] < 1<<10 for i in range(10)))
        require(all(((g[i]>>j)&1)==((g[j]>>i)&1) for i,j in combinations(range(10),2)))
    return sorted(catalog)


Q=1<<20
R=1<<26
LO,HI,FAR=469,530,-104
E=6*Q
def require(ok):
    if not ok: raise ArithmeticError("check failed")
def unit(v):
    # Each component rounded toward zero with error <1 in Q units.
    n=sum(x*x for x in v)
    return tuple((1 if x>0 else -1)*isqrt(x*x*Q*Q//n) for x in v)
class Box:
    __slots__='bounds','corners','m','kids'
    def __init__(self,bounds):
        self.bounds=bounds
        self.corners=[unit(v) for v in product(*[(a,b) if a<b else (a,) for a,b in bounds])]
        x,y,z=unit(tuple(a+b for a,b in bounds))
        self.m=(min(x*u+y*v+z*w for u,v,w in self.corners)-E)//Q
        require(self.m>0)
        self.kids=None
    def split(self):
        if self.kids is None:
            intervals=[]
            for a,b in self.bounds:
                if a==b:
                    intervals.append([(a,b)])
                else:
                    k=(a+b)//2
                    require(a<k<b)
                    intervals.append([(a,k),(k,b)])
            self.kids=[Box(w) for w in product(*intervals)]
        return self.kids

def relation(p,q):
    # bit 1 = near not excluded, bit 2 = far not excluded
    lo=2*Q*Q; hi=-lo
    for x,y,z in p.corners:
        for u,v,w in q.corners:
            d=x*u+y*v+z*w
            if d<lo: lo=d
            if d>hi: hi=d
    f=p.m*q.m
    return int(1000*(hi+E)>=LO*f and 1000*(lo-E)<=HI*Q*Q)+2*int(1000*(lo-E)<=FAR*f)

P=Box(((0,0),(0,0),(R,R)))
def sideways(k,a,b,z):
    x,y=(R,R),(a,b)
    for _ in range(k): x,y=(-y[1],-y[0]),x
    return Box((x,y,z))
def band(k,a,b):
    small=0 if a<=0<=b else min(abs(a),abs(b))
    large=max(abs(a),abs(b))
    # z = dot * sqrt(R^2+t^2)/sqrt(1-dot^2)
    z0=isqrt(LO*LO*(R*R+small*small)//(1000000-LO*LO))
    z1=isqrt(HI*HI*(R*R+large*large)//(1000000-HI*HI))+1
    return sideways(k,a,b,(z0,z1))
def anchor():
    return band(0,0,0)
def near(n):
    for k in range(4):
        for a in range(-R,R,2*R//n):
            yield band(k,a,a+2*R//n)
def far(n):
    step=2*R//n
    for a in range(-R,R,step):
        for b in range(-R,R,step):
            yield Box(((a,a+step),(b,b+step),(-R,-R)))
            if b<0:
                for k in range(4): yield sideways(k,a,a+step,(b,b+step))
def build(n,r):
    q=anchor()
    allnear=[q]+[a for a in near(n) if relation(q,a)&3]
    allfar=[a for a in far(r) if relation(P,a)&2 and relation(q,a)&3]
    boxes=allnear+allfar
    s=len(allnear)
    t=len(boxes)
    nn,ff=[0]*t,[0]*t
    for i,a in enumerate(boxes):
        require(not relation(a,a))
        for j in range(i):
            code=relation(a,boxes[j])
            if code&1:
                nn[i]|=1<<j;nn[j]|=1<<i
            if code&2:
                ff[i]|=1<<j;ff[j]|=1<<i
    BOTH=[x&y for x,y in zip(nn,ff)]
    print('size',s,t-s,'ambiguous pairs',sum(u.bit_count() for u in BOTH)//2,flush=True)
    return boxes,s,nn,ff


def setup(g):
    # Permute labels so first is a max-degree vertex, second a neighbour.
    a,b=max(((i,j) for i,m in enumerate(g) for j in bits(m)),
           key=lambda ij:(g[ij[0]].bit_count(),(g[ij[0]]&g[ij[1]]).bit_count(),g[ij[1]].bit_count()))
    others=sorted(set(range(len(g)))-{a,b},key=lambda i:((g[i]>>a)&1,(g[i]>>b)&1,g[i].bit_count()),reverse=True)
    order=[a,b]+others
    return [[1 if g[i]>>j&1 else 2 for j in order] for i in order]

@lru_cache(maxsize=120000)
def rel(a,b):
    return relation(a,b)
def supported(a,b,r):
    return (rel(a,b) if id(a)<id(b) else rel(b,a))&r
def restrict(x,y,r):
    out=[]
    for a in x:
        for b in y:
            if supported(a,b,r):
                out.append(a)
                break
    return out

def prune(D,G,changed,stats):
    while changed:
        j=changed.pop()
        for i in range(len(G)):
            if j==i:continue
            r=G[i][j]
            y=D[j]
            x=D[i]
            out=restrict(x,y,r)
            if len(out)<len(x):
                if not out:
                    stats['empty']+=1
                    return False
                D[i]=out
                if i not in changed:changed.append(i)
    return True

def prove(D,G,stats,depth=0,changed=None):
    stats['enter']+=1
    stats['max']=max(stats['max'],depth)
    if changed is None:changed=list(range(len(G)))
    if not prune(D,G,changed,stats):return
    # Split a whole domain into finer patches when small. Otherwise partition.
    while True:
        # current typical side length
        widths=[max((b-a) for a,b in d[0].bounds) for d in D]
        maxw=max(widths)
        order=[i for i,w in enumerate(widths) if 2*w>maxw]
        cand=min(order,key=lambda i:len(D[i]))
        if len(D[cand])>=3:break
        stats['split']+=1
        D[cand]=list(chain.from_iterable(a.split() for a in D[cand]))
        for i in range(len(G)):
            if i!=cand:
                D[cand]=restrict(D[cand],D[i],G[i][cand])
                if not D[cand]:
                    stats['empty']+=1
                    return
        if not prune(D,G,[cand],stats):return
    pivot=D[cand]
    m=len(pivot)//2
    for half in [pivot[:m],pivot[m:]]:
        child=D.copy()
        child[cand]=half
        prove(child,G,stats,depth+1,[cand])

def run(g,table):
    stats=Counter()
    edges=setup(g)
    boxes,s,nn,ff=table
    nearset=(1<<s)-2
    farset=(1<<len(boxes))-(1<<s)
    masks=[(nearset if row[0]==1 else farset)&(nn[0] if row[1]==1 else ff[0]) for row in edges[2:]]
    D=[[P],[boxes[0]]]+[[boxes[i] for i in bits(m)] for m in masks]
    if min(map(len,D)):
        prove(D,edges,stats)
    else:
        stats['initial_empty']=1
    return stats

def check(ok):
    if not ok: raise ArithmeticError('control failed')
def atan_bounds(q):
    partial=sum(F((-1)**j,(2*j+1)*q**(2*j+1)) for j in range(14))
    return partial, partial+F(1,29*q**29)
x,y=atan_bounds(5);u,v=atan_bounds(239)
check(F(3141592653589793,10**15)<16*x-4*v<16*y-4*u<F(3141592653589794,10**15))
def cos_bounds(deg):
    a,b=[F(p,10**15)*deg/180 for p in (3141592653589793,3141592653589794)]
    poly=lambda z,n:sum((-1)**j*z**(2*j)/factorial(2*j) for j in range(n+1))
    return poly(b,13),poly(a,12)

A,B,Cfar=F(469,1000),F(530,1000),F(-104,1000)
def facts():
    check((A,B,Cfar)==tuple(F(z,1000) for z in (LO,HI,FAR)))
    for d,k in [(58,529919),(62,469471),(96,-104529)]:
        a,b=cos_bounds(d)
        check(F(k,10**6)<a<b<F(k+1,10**6))
        print('cos',d,'strict bracket in millionths',k,k+1)
    check(B*B<A)
    small=(B-A*A)/(1-A*A)
    big=(A-B*B)/(1-B*B)
    remote=(Cfar-A*A)/(1-A*A)
    check(small<cos_bounds(F(133,2))[0])
    check(big>cos_bounds(75)[1])
    check(remote<cos_bounds(F(229,2))[0])
    check(2*(1+Cfar)<4*A)
    print('azimuth: near in (66.5,75), far >114.5; no chordless C4')
    for t,k in [(B,57994545),(A,62030596),(Cfar,95969555)]:
        check(cos_bounds(F(k,10**6))[0]>t>cos_bounds(F(k+1,10**6))[1])
    print("inner closed angle window [57.994546,62.030596] U [95.969556,180]")
V=[(20,-56,80),(-33,-94,8),(10,40,91),(6,86,-51),(4,2,-100),
   (83,26,-49),(-52,81,27),(-76,34,-55),(89,5,46)]
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))
def pairs(vectors,far_upper):
    near=[];far=[];bad=[]
    for i,j in combinations(range(len(vectors)),2):
        x,y=vectors[i],vectors[j]
        t=dot(x,y)*10**6; w=dot(x,x)*dot(y,y)
        check(w>0)
        if t>0 and 469472**2*w<=t*t<=529919**2*w:
            near.append((i,j))
        elif t<=0 and t*t>=far_upper**2*w:
            far.append((i,j))
        else:
            bad.append((i,j))
    return near,far,bad

def controls():
    a,b,c=pairs(V,-104529)
    check((len(a),len(b),len(c))==(13,23,0))
    print('nine exact: near',a,'far',len(b),'invalid',len(c))
    fcc=sorted(set(v for s,t in product((-1,1),repeat=2) for v in permutations((0,s,t))))[:10]
    a,b,c=pairs(fcc,0)
    check(len(a)+len(b)==45 and not c)
    a,b,c=pairs(fcc,-104529)
    check(c and all(dot(fcc[i],fcc[j])==0 for i,j in c))
    print('ten FCC subset: passes at 90, fails at 96, orthogonal pairs',len(c))
    p=P
    q=anchor()
    pole=Box(((0,0),(0,0),(-R,-R)))
    equator=Box(((R,R),(0,0),(0,0)))
    check(relation(p,p)==0 and relation(p,pole)==2 and relation(p,equator)==0)
    check(relation(p,q)==1)
    check(all(relation(p,t)==1 for t in q.split()))
    print('pole, antipode, equator and closed near threshold checks passed')

def special(E):
    neigh=lambda i:{j for j,x in enumerate(E[i]) if x==1}
    return (neigh(0)=={1,2,3,4,5} and neigh(1)=={0,2,3,6,7}
            and E[4][5]==E[6][7]==E[4][8]==E[5][8]==E[6][9]==E[7][9]==1
            and E[8][9]==2)

def prove_special():
    # This is the two-endpoint version. All decimals below are rationals.
    l,h=F(".235"),F(".425")
    s=F(".847")
    check(1-4*B*B/(1+A)>l)
    check(1-4*A*A/(1+B)<h)
    check(1-B*B > s*s and A>cos_bounds(F("66.5"))[1])
    check(cos_bounds(43)[1] < F(".732") and cos_bounds(47)[0] > F(".6819"))
    rows=[(l,F(".164"),F(".027"),F(".958")),(h,F(".547"),F(".300"),F(".720"))]
    values=[]
    for a,Z,P2,b in rows:
        T=B*(1+a)/s
        rad=1-a*a-T*T
        check(rad>0)
        # .732*T - .6819*sqrt(rad) < Z. Convexity now bounds the full interval.
        check((F(".732")*T-Z)**2 < F(".6819")**2*rad)
        check(Z*Z<P2 and b*b<1-a*a-P2)
        values.append(B*(2*a*a-1)-(1-B)*P2+2*s*a*b)
    slope=(rows[0][3]-rows[1][3])/(h-l)
    check(2*h*h+max(t[2] for t in rows)<1)
    check(B-s*slope<0 and min(values)>Cfar)
    print("two-star endpoint bounds",*values,"both >",Cfar)


def frame(p,q):
    e1=tuple(dot(p,p)*y-dot(p,q)*x for x,y in zip(p,q))
    e2=tuple(p[(i+1)%3]*q[(i+2)%3]-p[(i+2)%3]*q[(i+1)%3] for i in range(3))
    e3=p
    check(dot(e1,e2)==dot(e1,e3)==dot(e2,e3)==0)
    check(dot(e1,q)>0 and dot(e2,q)==0)
    return e1,e2,e3
def square(t):
    return t*abs(t)
def fits(v,F,box):
    # For face axis i, exact comparisons of signed squares of
    # R * (v.e_j/|e_j|) / |v.e_i/|e_i||. No square root or rounding.
    for i,(lo,hi) in enumerate(box.bounds):
        if lo==hi and abs(lo)==R:break
    else:raise ArithmeticError('missing face')
    t=dot(v,F[i])
    if t*lo<=0:return False
    for e,(a,b) in zip(F,box.bounds):
        x=square(R*dot(v,e))*dot(F[i],F[i])
        k=dot(e,e)*t*t
        if not square(a)*k<=x<=square(b)*k:return False
    return True
def keep(tb):
    near_pairs,far_pairs,bad=pairs(V,-104529)
    check(len(far_pairs)==23 and not bad)
    g=tuple(sum(1<<j for j in range(9) if j!=i and dot(V[i],V[j])>0) for i in range(9))
    table,s,nn,ff=tb
    roots=0
    for a,b in near_pairs+[(j,i) for i,j in near_pairs]:
        f=frame(V[a],V[b])
        order=[a,b]+[i for i in range(9) if i not in (a,b)]
        edges=[[1 if (g[i]>>j)&1 else 2 for j in order] for i in order]
        sub=[[P],[table[0]]]+[table[1:s] if r[0]==1 else table[s:] for r in edges[2:]]
        for step in range(19):
            chosen=[[box for box in domain if fits(V[i],f,box)] for i,domain in zip(order,sub)]
            check(all(chosen))
            check(prune(chosen,edges,list(range(9)),Counter()))
            if step<18:
                sub=[[P]]+[d[0].split() for d in chosen[1:]]
        roots+=1
    check(roots==26)
    print('nine-point ordered anchors',roots,'full refinements per anchor',18)
    # South pole, face boundaries and a corner are deliberately multiply covered.
    boxes=list(far(8))
    f=((1,0,0),(0,1,0),(0,0,1))
    ks=[sum(fits(v,f,b) for b in boxes) for v in [(0,0,-1),(1,0,-1),(1,1,-1)]]
    check(ks==[4,4,3])
    print('south pole, seam, corner multiplicities',ks)

def main():
    facts()
    controls()
    prove_special()
    graphs=generate()
    table=build(8,8)
    keep(table)
    stats=Counter()
    degree=Counter()
    for i,g in enumerate(graphs):
        degree[max(m.bit_count() for m in g)]+=1
        adj=setup(g)
        if special(adj):
            # Replacing the required far edge by a near edge must disable the lemma.
            adj[8][9]=adj[9][8]=1
            check(not special(adj))
            print("two-star graph",i,"masks",*g,flush=True)
            stats["lemma"]+=1
            continue
        z=run(g,table)
        check(not z["initial_empty"] and z["enter"]>0 and z["enter"]+1==2*z["empty"])
        stats["generic"]+=1
        for k in ("empty","enter","split"):
            stats[k]+=z[k]
        stats["max"]=max(stats["max"],z["max"])
        if (i+1)%50==0: print("checked",i+1,flush=True)
    check(degree=={2:6,3:231,4:107,5:22})
    check(stats["lemma"]==1 and stats["generic"]==365)
    print("max degree counts",sorted(degree.items()))
    print("totals",dict(sorted(stats.items())))
    print("all 366 graphs excluded")

if __name__=="__main__":
    main()
