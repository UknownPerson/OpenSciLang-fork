from fractions import Fraction as Q
from itertools import accumulate
if not __debug__:
    raise RuntimeError("run without -O or -OO")
# A2: ID, first MHz, second MHz, dimensionless ratio
rows = """19 1003.30 1406.71 0.71
1804 1827.55 1825.84 1.00
26265 2877.86 2338.99 1.23
4777 2540.76 2251.46 1.13
5483 2193.66 2084.91 1.05
552 1730.52 1761.32 0.98
13863 2753.83 2304.98 1.19
14956 2560.77 2188.45 1.17"""
# MP-ASC first 3, MP-broadband next 2, IP-ASC next 2, IP-broadband last
e = Q(1,200)
def test(c,b,r,detail=False):
    assert c>e and b>e
    l,h = c-b/2,c+b/2
    ratio = abs(b/c-r)<=e
    band = 704<=l<=h<=4032
    if not ratio:
        assert (b+e)/(c-e)<r-e or (b-e)/(c+e)>r+e
    if not band:
        assert l+3*e/2<704 or h-3*e/2>4032
    if detail:
        return ratio,band,ratio and band,l,h
    return 'yes' if ratio and band else 'no'

assert (2184-912,(2184+912)//2)==(1272,1548)
for row in rows.splitlines():
    num,x,y,r = row.split()
    x,y,r = map(Q,(x,y,r))
    pair = test(x,y,r),test(y,x,r)
    assert pair == ('yes' if num=='1804' else 'no','yes')
    print(num,pair,float(y-x/2),float(y+x/2))

import csv, hashlib, sys
if len(sys.argv)>1:
    with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
        data = [(g,int(n),int(x),int(y),int(r)) for g,n,x,y,r in csv.reader(f)]
    raw = '\n'.join(','.join(map(str,t)) for t in data)
    assert hashlib.sha256(raw.encode()).hexdigest() == '87a71620d11fa48c4f4cd5ed81dc3427969e6009c617babfd14dc848b2ae9d4b'
    assert len(data)==372
    overlap, below, above = [],0,0
    for group,count,inside in [('MP-A',335,156),('MP-B',17,17),
                               ('IP-A',18,13),('IP-B',2,2)]:
        first,second = [],[]
        for g,n,x,y,r in data:
            if g!=group: continue
            x,y,r = (Q(v,100) for v in (x,y,r))
            a,b = test(x,y,r,True),test(y,x,r,True)
            first.append(a)
            second.append(b)
            below += a[3]<704
            above += a[4]>4032
            if a[2] and b[2]: overlap.append(n)
        assert len(first)==count
        for results in (first,second):
            cols = list(zip(*results))
            scores = list(map(sum,cols[:3]))
            ends = [(float(min(t)),float(max(t))) for t in cols[3:]]
            print(group,scores,ends)
            m = 4 if group=='MP-A' else 0
            assert scores == ([m,inside,m] if results is first else [count]*3)
    assert overlap==[1804,2679,5420,15274] and (below,above)==(180,4)

def edges(pairs):
    if any(a[0]>=b[0] for a,b in zip(pairs,pairs[1:])):
        raise ValueError('frequency order')
    s = list(accumulate(max(w,0) for f,w in pairs))
    if not s or not s[-1]:
        raise ValueError('no positive energy')
    return tuple(next(pairs[i][0] for i,v in enumerate(s)
                      if 20*v>=k*s[-1]) for k in (1,19))

toy = [(850,1),(900,49),(1500,900),(2100,50)]
assert edges(toy)==(900,1500)
assert edges(toy[1:])==(1500,2100)
try: edges([(900,-1)])
except ValueError: pass
else: raise AssertionError
