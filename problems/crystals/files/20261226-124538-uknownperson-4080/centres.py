"""Independent 27-cell bounds for the six-site motif and its optimum common scale."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
from audit import pretty,pot

# Cell side 100, integer coordinates with denominator 20.
sites=[(0,0,0),(15,15,0),(0,15,15),(15,0,15),(800,0,0),(818,0,0)]
period=2000
sample=json.loads(Path(__file__).with_name('six.json').read_text(encoding='utf-8'))
assert [[F(x) for x in r] for r in sample['cell']]==[[100*(i==j) for i in range(3)] for j in range(3)]
assert [tuple(F(t)*period for t in row) for row in sample['atoms']]==sites
# For |m|_infty=k>=2, each distance >= (100-41/2)k >79k.
# sum_{k>=2} k^-4 <= 1/16 + integral_2^infty x^-4 dx.
tail=F(6*26,79**6)*(F(1,16)+F(1,24))
assert period*2-818>79*2*20

def distances(i):
    for m in product((-1,0,1),repeat=3):
        for j,y in enumerate(sites):
            s=sum((u-v-period*z)**2 for u,v,z in zip(sites[i],y,m))
            if s: yield F(s,400)
            else: assert i==j and not any(m)

A=B=F(0)
omitted=[]
for i in range(6):
    radii=sorted(distances(i))
    assert len(radii)==161
    j=3 if i<4 else 1
    assert radii[:j]==[F(9,8) if i<4 else F(81,100)]*j
    assert radii[j]>39**2
    A+=sum(s**-3 for s in radii)/2
    B+=sum(s**-6 for s in radii)/2
    omitted.append(sum(s**-3 for s in radii[j:])+tail)

T=max(omitted)
sl,sh=F('1.01'),F('1.02')
sl6,sh6=B/(A+3*tail),(B+3*tail)/A
assert sl**6<sl6<sh6<sh**6
el,eh=-(A+3*tail)**2/(6*B),-A**2/(6*(B+3*tail))
upper=3*pot(F('1.09')**2)/2
assert 1<sl**2*F(9,8)<sh**2*F(9,8)<F('1.09')**2 and upper<el
assert -F(1,2)-T>F('-0.51')>eh
# Compare potential values, without using derivative estimates for the dimer.
r=sh*F('0.9')
delta=(pot(r*r)-pot((r+F('0.01'))**2))/2-T
assert r+F('0.01')<1 and delta>F(1,20)
assert 2*F('0.9')>1
print('27 cells, omitted 6th moment per centre <=',pretty(tail,16,True))
print('s^6',pretty(sl6,14),pretty(sh6,14,True))
print('e',pretty(el,14),pretty(eh,14,True))
print('tetrahedron before shift <=',pretty(upper,12,True),'and strictly rises')
print('dimer half >=',pretty(-F(1,2)-T,12),'drop at c=0.01 >=',pretty(delta,12))
print('nonstationary x2: all distances >1')

