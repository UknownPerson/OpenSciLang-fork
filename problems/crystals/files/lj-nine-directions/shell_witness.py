"""Geometric witnesses and intersections for two published shell methods.
Input: path to the crystals/files directory containing both previous records.
Add --joint to check only the 36-shell intersections and controls.
Uses only published JSON data and the Python standard library.
"""
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import json
import sys


def require(test):
    if not test:
        raise ValueError("inconsistent row or failed inequality")


def ss(x):
    return x*abs(x)


def dot(x, y):
    return sum(a*b for a,b in zip(x,y))


def joint(rows):
    # All short allowed intervals precede all long ones, even across rows.
    return tuple(op(v) for op,v in zip((max,min,max,min,max),zip(*rows)))


def suffices(row):
    a,b,l,u,L=row
    D,c=Q(".91"),Q("1.32")
    require(D<a<b and D<l<u<c<L and a*a+D*D>b*b)
    require(1-(D/(2*b))**2 <= Q(".81"))
    for r,k in ((D,1),(c,Q("1.382"))):
        require(k*(b*b-r*r/4)+((b*b-a*a)/r)**2 < D*D)
    return 50*l*l>=47*b*b and 500*u*u<=531*a*a and 125*L*L>=276*b*b


def common_positions(zs,radius,row):
    # One fixed set of 10 points; membership in this shell and the 45
    # opposite distances must BOTH pass. The radius is not reset here.
    a,b,l,u,L=row
    bounds=[ss(1-r*r/(2*radius*radius)) for r in (l,u,L)]
    short=sum(bounds[1]<=z<=bounds[0] for z in zs)
    long=sum(z<=bounds[2] for z in zs)
    return (a<=radius<=b,short,long,45-short-long)


def intersections(rows,zs):
    v=[tuple(map(Q,r[:5])) for r in rows]
    require(max(r[3] for r in v)<min(r[4] for r in v))
    require(not any(map(suffices,v)))
    tested=[(i+1,j+1) for i,j in combinations(range(len(v)),2)
            if suffices(joint([v[i],v[j]]))]
    require(len(tested)==95 and tested[0]==(1,28))
    all_rows=joint(v)
    require(suffices(all_rows))
    require(all_rows==tuple(map(Q,(".9706",".9756",".95833",".98710","1.49254"))))
    print("joint sufficient test: singles 0/36; pairs 95/630; all 36 together passed")
    print("first passing pair (1-based)",tested[0],"all-row intersection",*all_rows)
    all_ok=(True,21,24,0)
    # Rows 1 and 28 separately admit ten. The direction list is shared but
    # the point positions differ. At the common larger inner radius the
    # first row has 11 distinct pair conflicts, even though both shells fit.
    x,y=v[0],v[27]
    require(common_positions(zs,x[0],x)==common_positions(zs,y[0],y)==all_ok)
    require(not common_positions(zs,x[0],y)[0])
    require(common_positions(zs,y[0],x)==(True,10,24,11))
    print("1 and 28: separate tens pass; common radius 0.9644: 11 and 0 conflicts")
    # Negative control against an unjustified universal nine-point bound.
    p,q=v[1],v[3]
    r=Q(".9518")
    require(common_positions(zs,r,p)==common_positions(zs,r,q)==all_ok)
    a,b,l,u,L=joint((p,q))
    require((2,4) not in tested)
    require((50*l*l>=47*b*b,500*u*u<=531*a*a,125*L*L>=276*b*b)==(False,False,True))
    # Deliberate error: using a,b,a instead of b,a,b falsely accepts this pair.
    require(50*l*l>=47*a*a and 500*u*u<=531*b*b and 125*L*L>=276*a*a)
    print("2 and 4: same ten at 0.9518 pass both; swapped endpoint rule refuted")
    return tested


def weighted(root,zs):
    # The same ten directions at one common radius in all nine layers.
    # These rational dot margins are inside [60,63] U [108,180] degrees.
    require(all(ss(Q(".454"))<=z<=ss(Q(".5")) or z<=ss(Q("-.31")) for z in zs))
    def weight(x,a,m,b):
        require(a<x<b)
        return 1-((x*x-m*m)/((m*m-a*a) if x<=m else (b*b-m*m)))**2
    def centre(x):
        # No short, intermediate or auxiliary central neighbours.
        require(Q(".91")<x<Q("1.007")<Q("1.07"))
    x=Q(".974")
    centre(x)
    previous=None
    for file,degree in (("solution.json",80),("solution96.json",96)):
        data=json.loads((root/file).read_text(encoding="utf8"),parse_float=Q)
        rows=data['layers']
        require(len(rows)==9 and len(data['p'])==degree+1 and Q(data['s'])==2)
        shape=[]; credits=[]
        for aa,mm,bb,yy,lam in rows:
            a,m,b,Y=(Q(v,10000) for v in (aa,mm,bb,yy))
            require(Q(".948")<=a<m<b<=Q(".995") and Q("1.007")<Y<=Q("1.017"))
            require(Q(lam)>0)
            centre(m)
            require(weight(m,a,m,b)==1)
            credits.append(10*weight(x,a,m,b))
            shape.append((a,m,b,Y))
        require(previous is None or shape==previous)
        previous=shape
        require(min(credits)==Q(16371804800,1640979081)>9 and max(credits)==10)
        require(credits.count(10)==4)
        print("degree",degree,"layers",len(shape),"at peaks 10; at 0.974 min/max",
              min(credits),max(credits),"above 9 in all layers")


def check(root,only_joint):
    path=root/"lj-neighbor-shell"/"data.json"
    signs = [-1,1]
    points = ([(361,500*s,0) for s in signs]+[(1633,0,1000*s) for s in signs]
              + [(622,6135*s,10000*t) for s,t in product(signs,repeat=2)]
              + [(-9,20*s,0) for s in signs])
    zs = [Q(ss(dot(p,q)),dot(p,p)*dot(q,q)) for p,q in combinations(points,2)]
    require(sum(z>0 for z in zs)==21 and sum(z<0 for z in zs)==24)
    rows = json.loads(Path(path).read_text(encoding="utf8"),parse_float=Q)["shells"]
    require(len(rows)==36)
    if only_joint:
        tested=intersections(rows,zs)
        print("1-based pairs:", " ".join(f"{i}-{j}" for i,j in tested))
        return
    k = Q("1.0003398")
    bad = Q("1.0003399")
    require(max(zs)<ss(1/bad))
    # For x,y in [a,k*a], squared distance x^2+y^2-2xy cos(theta)
    # increases in each radius. Hence check the square's diagonal corners.
    def at(r,R):
        return ss(1-r*r/(2*R*R))
    failures=[]
    for i,row in enumerate(rows,1):
        a,b,l,u,L,w = map(Q,row)
        require(0<a<k*a<bad*a<b and 0<l<u<L and w>0)
        for z in zs:
            if z>0:
                require(at(u,k*a)<z<at(l,a))
            else:
                require(z<at(L,a))
        # At the longer common radius there must be a strict conflict in row 14.
        if any(at(L,bad*a)<z<at(u,bad*a) for z in zs):
            failures.append(i)
    require(14 in failures)
    print("shells",len(rows),"pairs per row",len(zs),"total",len(rows)*len(zs))
    print("all radii independently in [a,1.0003398 a]: 21 short + 24 long, no conflict")
    print("at common radius 1.0003399 a, strict conflicts in 1-based rows", *failures)
    intersections(rows,zs)
    weighted(root/"lj-weighted-centres",zs)


if __name__=="__main__":
    require(len(sys.argv)>=2 and sys.argv[2:] in ([],["--joint"]))
    check(Path(sys.argv[1]),len(sys.argv)==3)
