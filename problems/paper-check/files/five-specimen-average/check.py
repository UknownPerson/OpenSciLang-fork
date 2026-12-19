from fractions import Fraction as Q
from itertools import combinations
if not __debug__:
    raise RuntimeError("run without -O or -OO")
# Table 1, rows 1..5 then Average values, hundredths of mm, mm, N
rows = [(1105,1643,130912),(1106,1627,191930),(1104,1635,96843),
        (1106,1639,120940),(1006,1637,113679)]
target = (1105,1632,122879)
def residual(ids):
    n = len(ids)
    if not 1 <= n <= 5 or any(type(i) is not int or not 1 <= i <= 5 for i in ids) or len(set(ids)) != n:
        raise ValueError("select distinct specimen IDs 1..5")
    return tuple(sum(rows[i-1][j] for i in ids)-n*m for j,m in enumerate(target))
all5 = tuple(range(1,6))
assert residual(all5) == (-98,21,39909)
assert abs(residual(all5[:4])[0]) < 4 and residual((2,3))[1] == -2
for ids in [(), (2,2), (0,), (6,), (True,), (1.0,)]:
    try: residual(ids)
    except ValueError: continue
    raise AssertionError(ids)
gaps = {}
for n in range(1,6):
    for ids in combinations(all5,n):
        gaps[ids] = Q(abs(residual(ids)[2])-n,100*n)
assert len(gaps) == 31 and min(gaps.values()) == gaps[1,5] == Q('5.825')
print([float(Q(sum(c),500)) for c in zip(*rows)], min(gaps.values()))
# Synthetic normal areas in mm^2, forces in N
A, P = (100,200), (1000,1200)
assert sum(Q(p,a) for p,a in zip(P,A))/2 == 8
assert Q(sum(P),sum(A)) == Q(22,3)
