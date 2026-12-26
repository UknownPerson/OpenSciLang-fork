"""Exact S of the flat truncated octahedron from its vertex coordinates
(all signed permutations of (0,1,2)), period lattice (4,0,0),(0,4,0),(2,2,2)."""
import itertools
import sympy as sp
from scipy.spatial import ConvexHull
import numpy as np

V = sorted({p for q in itertools.permutations((0, 1, 2))
            for p in itertools.product(*[(x, -x) if x else (0,) for x in q])})
assert len(V) == 24
hull = ConvexHull(np.array(V, float))
# group hull triangles into planar faces by their (exact, integer) plane equation
faces = {}
for eq, simp in zip(hull.equations, hull.simplices):
    key = tuple(np.round(eq, 9))
    faces.setdefault(key, set()).update(simp.tolist())
M = [sp.Matrix(v) for v in V]
area, vol, sizes = 0, 0, []
edges = set()
for key, idx in faces.items():
    idx = list(idx)
    pts = [M[i] for i in idx]
    c = sum(pts, sp.zeros(3, 1)) / len(pts)
    nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0])  # exact normal
    if nrm.dot(c) < 0:
        nrm = -nrm
    e1 = pts[0] - c
    e2 = nrm.cross(e1)
    ang = [sp.atan2((p - c).dot(e2), (p - c).dot(e1)) for p in pts]
    order = [p for _, p in sorted(zip([float(a) for a in ang], pts), key=lambda t: t[0])]
    s = sp.zeros(3, 1)
    for k in range(len(order)):
        s += order[k].cross(order[(k + 1) % len(order)])
        edges.add(frozenset([tuple(order[k]), tuple(order[(k + 1) % len(order)])]))
    a = sp.sqrt(s.dot(s)) / 2
    h = c.dot(nrm) / nrm.norm()  # distance of the face plane from the centre
    area += a
    vol += a * h / 3
    sizes.append(len(idx))
area, vol = sp.simplify(area), sp.simplify(vol)
edge_len = {sp.sqrt(sum((x - y) ** 2 for x, y in zip(*e))) for e in edges}
print('faces', len(faces), 'face sizes', sorted(sizes), 'edges', len(edges), 'edge lengths', edge_len)
print('area per cell A =', area, ' volume V =', vol)
lat = sp.Matrix([[4, 0, 0], [0, 4, 0], [2, 2, 2]])
print('period cell volume det =', abs(lat.det()))
S = sp.simplify(area / vol ** sp.Rational(2, 3))
print('S = A / V^(2/3) =', S, '=', sp.N(S, 30))
print('one-sided (wrong) value =', sp.N(S / 2, 10))
