"""Independent, integer-only checks of the two finite #230 datasets."""
from pathlib import Path
from math import isqrt
from functools import lru_cache
from itertools import product
from collections import Counter, defaultdict
from fractions import Fraction as F
import hashlib, json

if not __debug__:
    raise RuntimeError("Verification needs assertions. Do not run with -O.")

def pretty(x, digits=14, up=False):
    n = (x if not up else -x) * 10**digits
    v = n.numerator // n.denominator
    v *= -1 if up else 1
    a,b = divmod(abs(v),10**digits)
    return ('-' if v < 0 else '') + f'{a}.{b:0{digits}d}'

def pot(s):
    a = F(1,s)**3
    return a*(a-2)

def distances(pts, unit):
    cells = defaultdict(list)
    counts = Counter()
    stats = [0,0]
    best = None
    who = None
    for i,(x,y,z) in enumerate([(0,0,0)]+pts):
        if i:
            counts[x*x+y*y+z*z]+=1
        key = (x//unit,y//unit,z//unit)
        for cell in product(*(range(j-1,j+2) for j in key)):
            for a,b,c,k in cells.get(cell,()):
                s = (x-a)**2+(y-b)**2+(z-c)**2
                stats[0]+=1
                if best is None or s < best:
                    best,who = s,(k,i)
                if s < unit**2:
                    stats[1]+=1
        cells[key].append((x,y,z,i))
    assert best < unit**2
    return counts,best,who,stats

def control(d,c,rf=F(0)):
    # Control reconstructions in #230, with mathematically nearest coordinates.
    b=F('1.632763305')
    m=F(1,3)+b*b/4
    scale2=(d*F('1.000001'))**2/m
    out=[]
    W=10**24
    def root(x):
        return isqrt(x.numerator*W**2//x.denominator)
    @lru_cache(None)
    def rounded(t,s):
        z=root(t*scale2)+root(c*c*t/s)
        step=W//10**9
        n=(z+step//2)//step
        assert (2*n-1)*step<2*z and 2*(z+2)<(2*n+1)*step
        return n
    # |k|<=18 and p/3<225, where p is three times the horizontal squared length.
    assert 19*b/2>15 and 15**2*scale2>14**2
    for k in range(-18,19):
        e=k%2
        z2=(b*k/2)**2
        for i,j in product(range(-20,21),repeat=2):
            u,v=2*i+j+e,3*j+e
            p=(3*u*u+v*v)//4
            if p>675: continue
            s=F(p,3)+z2
            if not s or scale2*s>(14-c)**2: continue
            if rf>c and scale2*s<=(rf-c)**2: continue
            vals=((u,F(u*u,4)),(v,F(v*v,12)),(k,z2))
            out.append(tuple(rounded(t,s) if v>=0 else -rounded(t,s) for v,t in vals))
    return out

def half_checks(pts,d):
    D=10**9
    counts,best,who,stats=distances(pts,D)
    assert (d*D)**2<=best<((d+F(1,100000))*D)**2
    print('N, groups, min radius^2 and min distance^2 numerators, pair, tests:',len(pts),len(counts),min(counts),best,who,stats[0])
    M=10**32
    lo=sum((m*pot(F(s,D**2))*M)//1 for s,m in counts.items())
    for k in [1,2]:
        low,high = F(lo,k*M),F(lo+len(counts),k*M)
        print(f'S/{k}',pretty(low,20),pretty(high,20,True))
    return low,high

def run():
    assert pot(1)==-1 and pot(F(1,4))==3968 and pot(2)==F(-15,64)
    assert distances([(3,4,0),(-3,-4,0)],6)[1]==25
    assert distances([(9,0,0),(9,-1,0)],5)[1]==1
    for tag in ['0.9712','0.98']:
        f=Path('problems/crystals/files/20261226-111829-gavinnull-2c6a')/('cfg-'+tag+'.json')
        raw=f.read_bytes().replace(b'\r\n',b'\n')
        key=hashlib.sha256(raw).hexdigest()
        print(f.name,key)
        assert key=={'0.9712':'df735a88a3ffbbb37acadb4700ff316e1ddf4bb6d5a98f01a6389cd592d831d7',
                     '0.98':'b82af6f3c4c4b01d2fe2c49bbcfb8fc54e1a1996a862311971888622cdae2e5b'}[tag]
        obj=json.loads(raw,parse_float=F)
        D,pts,d=obj['den'],obj['points'],F(tag)
        assert F(obj['d'])==d and D==10**9 and all(type(v) is int for p in pts for v in p)
        ext=control(d,obj['c'],obj['RF'])
        fixed=pts[obj['n_free']:]
        assert sorted(ext)==sorted(map(tuple,fixed))
        print('exactly matched unrelaxed exterior:',len(fixed))
        low,high=half_checks(pts,d)
        assert high < -F(8616,1000)
        l={'0.9712':F('-17.468806977'),'0.98':F('-17.266600602')}[tag]
        assert l<=2*low<2*high<=l+F(1,10**9)
        print('spacing fails with d raised by 0.00001')
    for c in (F(0),F('0.0117')):
        d=F('0.971182')
        print('control d=0.971182, c=',c)
        pts=control(d,c)
        low,high=half_checks(pts,d)
        if c:
            assert len(pts)==17752 and F('-17.303650536')<=2*low<2*high<=F('-17.303650535')
        else:
            assert len(pts)==17776 and F('-17.217437658')<=2*low<2*high<=F('-17.217437657')
if __name__=='__main__':
    run()
