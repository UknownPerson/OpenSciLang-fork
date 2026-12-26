"""Exact audit of GavinNull's five data files and the tail tables, Python 3.9+.
OpenSciLang #193, merge 55260549243c8de7b303a3e3b26b0436b5c47c57, CC BY 4.0.
Only read the original JSON and text. Never import the original scripts.
"""
import hashlib
import json
import re
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import isqrt
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "20261226-083713-gavinnull-9aae"
N, UNIT, G = 10**9, 686800000, 10**20
# Label, number of free points, number inside 1.3, SHA-256 after CRLF -> LF.
FILES = [
    ("0.684", 134, 29, "0e070a3d1bb81be4019635e564a3e24c8639813cfdd7e8eee1721519798f5b17"),
    ("0.7795", 80, 22, "b29c08d33171ff75646dd9e67aaedead565eed46ddac2e23855bb80122cb7fb9"),
    ("0.9031", 78, 15, "1fb942dbced9797c0761443d502122534aa0aeaf5b0b805f5076e92c58e5d0eb"),
    ("0.95", 78, 12, "31802f6d84e2849b54a646cf37c88bb09d2c5e0046b7c1c3ff058e63886b61ae"),
    ("0.97", 78, 12, "7afdddd85a21b0a6e87458948a3f2c0963e3c1eb5552427216183587bb9efd40"),
]


def source(name, digest):
    data = (DATA / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(data).hexdigest() == digest, name
    return data.decode("utf-8")


def norm(x):
    return sum(t*t for t in x)


def annulus(lo, hi):
    """Even-sum triples, physical coordinates in units of 1/N."""
    limit = hi*N//UNIT
    for i, j in product(range(-limit, limit+1), repeat=2):
        budget = (hi*N)**2//UNIT**2 - i*i - j*j
        if budget < 0:
            continue
        kmax = isqrt(budget)
        for k in range(-kmax+(i+j+kmax) % 2, kmax+1, 2):
            p = (i*UNIT, j*UNIT, k*UNIT)
            if (lo*N)**2 < norm(p) <= (hi*N)**2:
                yield p


def minimum(points):
    """All pairs below unit distance must be in touching unit boxes."""
    best = N*N
    boxes = defaultdict(list)
    for x, y, z in points:
        a, b, c = x//N, y//N, z//N
        for key in product(range(a-1,a+2), range(b-1,b+2), range(c-1,c+2)):
            for u, v, w in boxes.get(key, ()):
                best = min(best, (x-u)**2 + (y-v)**2 + (z-w)**2)
        boxes[a,b,c].append((x,y,z))
    assert best < N*N
    return best


def energy(points):
    """Treat attraction and repulsion together. Return lo <= G*S < hi."""
    counts = Counter(map(norm, points))
    lo = sum(G*k*N**6*(N**6-2*s**3)//s**6 for s, k in counts.items())
    return lo, lo+len(counts)


def supplement(points, d, best):
    # The original lower endpoint is already ABOVE the proposed upper bound.
    target = -F("9.9877")*2*G
    lo, hi = energy(points)
    assert lo > target
    assert -F("9.987686593969361")*2*G <= lo < hi <= -F("9.987686593969360")*2*G
    ext = list(annulus(13, 14))
    assert len(ext) == 3546
    # Checking the full union certifies all its subsets as well.
    assert minimum(points+ext) == best and min(map(norm, ext)) > (d*N)**2
    first = sorted(p for p in ext if norm(p) == 360*UNIT**2)
    assert len(first) == 120 and min(map(norm, ext)) == 360*UNIT**2
    assert F(norm(first[0]), N*N) == F(26532801, 156250)
    for add in (first[:65], first[:66], ext):
        # Recompute from the enlarged point set, independent of claim.json.
        a, b = energy(points+add)
        assert (a > target if len(add) == 65 else b < target)
        print("added", len(add), "S/2 x 10^15", a//200000, -((-b)//200000))


def configs(log):
    fixed = list(annulus(F(11,5), 12))
    assert len(fixed) == 10978
    published = re.findall(r"E0 in \[(-[\d.]+), (-[\d.]+)\].*L\(d\)/2 <= (-[\d.]+)", log)
    assert len(published) == len(FILES)
    for (label, count, close, digest), row in zip(FILES, published):
        obj = json.loads(source("cfg-"+label+".json", digest), parse_float=F)
        assert obj["d"] == label and obj["den"] == N and F(*obj["q"]) == F(UNIT,N)
        assert obj["fixed_r_gt"] == F("2.2") and obj["fixed_r_le"] == 12
        free = obj["free"]
        assert len(free) == count and all(len(p)==3 and all(type(c)==int for c in p) for p in free)
        pts = free + fixed
        assert sum(norm(p)<(13*N//10)**2 for p in pts) == close
        d = F(label)
        a, b = minimum(pts), min(map(norm, pts))
        assert (d*N)**2 < a < b
        assert F("1.000001998")**2*(d*N)**2 < a < F("1.000002")**2*(d*N)**2
        lo, hi = energy(pts)
        low, high, half = map(F, row)
        assert low*G < lo < hi < high*G and high-low == F(1,N)
        assert (half-F(1,N))*2*G < lo < hi < half*2*G
        print(label, len(pts), "min pair^2, radial^2 x 10^18", a, b,
              "S x 10^20", lo, hi, "ceil S/2", row[2])
        if label == "0.97":
            assert a < (F("0.9705")*N)**2
            print("d=0.9705 rejected")
        if label == "0.9031":
            supplement(pts, d, a)


def sixth_root(x):
    lo, hi = F(0), F(2)
    assert 0 < x < hi**6
    for _ in range(100):
        mid = (lo+hi)/2
        if mid**6 < x:
            lo = mid
        else:
            hi = mid
    assert lo**6 < x <= hi**6
    return lo, hi


rho, rho_hi = sixth_root(F(11,5))


def integral(a, b):
    """The lower integration endpoint lies in [a,b]. No straddling the joint."""
    assert 0 < a <= b
    if a >= rho_hi:
        def outer(t):
            return F(2,3)/t**3-F(1,9)/t**9
        return outer(b), outer(a)
    assert b <= rho
    def f(r, s, t, v):
        return F(1100,1089)*r**3-F(180,121)*s*t**2+F(25,33)*v**3
    return f(rho,rho_hi,b,a), f(rho_hi,rho,a,b)


def floor6(lo, hi):
    assert lo <= hi and (lo*10**6)//1 == (hi*10**6)//1
    return (lo*10**6)//1


def tables(log):
    d0 = F("0.684")
    assert F("24.05")*d0**9+2*d0**6 < 1
    assert F("0.767764")**6 < 2*d0**6 < F("0.767765")**6
    assert 2*F(".7795")**6 < F(7,8)**6 and 2*F(".7839")**6 < F(22,25)**6
    assert F("1.140434") < rho < rho_hi < F("1.140435")
    z, Z = sixth_root(F(1,2))
    for a, target in [(F(".54"),26947420),(F(".64"),24046164)]:
        l, u = integral(a,a)
        assert floor6(24*l,24*u) == target
        print("24I x 10^6 floor", a, target)
    vals = re.findall(r" -B = (-[\d.]+).*per atom \(half\): (-[\d.]+)", log)
    local = re.findall(r": >= (-[\d.]+) +half \(per-atom form\): >= (-[\d.]+)", log)
    assert len(vals) == 24 and len(local) == 4
    for i, label in enumerate(("0.684","0.7795","0.7839","0.9712")):
        d = F(label)
        row = []
        for j, R in enumerate((F("1.5"),2,3,4,6,10)):
            a = R-d/2
            l, u = integral(a,a)
            assert 0 < 24*u <= 16/a**3
            v = [floor6(-k*u/d**3, -k*l/d**3) for k in (24,12)]
            assert v == [F(y)*10**6 for y in vals[6*i+j]]
            row.append(v[0])
        l, u = integral(z-d/2, Z-d/2)
        v = [floor6(-k*u/d**3, -k*l/d**3) for k in (24,12)]
        assert v == [F(y)*10**6 for y in local[i]]
        print(label, "floor -B x 10^6", *row, "local", v[0])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    data = source("output.txt", "a5462f8f169edc97a1afe2cc95606831a3dec84ef6a9bd65583dbdaf35e41075")
    tables(data)
    configs(data)
    print("audit OK")
