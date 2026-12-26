"""Summarise a search3.py result file and compare its lowest arrangements with relaxed 9R (neighbour distances).
Usage: python compare.py run11.json"""
import collections, json, math, sys
import numpy as np
from ew import best
from search3 import unpack, reduce_basis

S3 = math.sqrt(3)

def nine_r(H=0.816420066, d=1.013e-05):
    a1 = np.array([1.0, 0, 0]); a2 = np.array([0.5, S3 / 2, 0]); sh = (a1 + a2) / 3
    cell = np.array([a1, a2, sh + [0, 0, 3 * H]])
    pos = np.array([[0, 0, 0], [sh[0], sh[1], H + d], [0, 0, 2 * H - d]])
    return cell, pos @ np.linalg.inv(cell)

def distances(cell, frac, rmax=1.6, W=4):
    place = frac @ cell
    cell = reduce_basis(cell)
    frac = (place @ np.linalg.inv(cell)) % 1.0
    e, t = best(cell, frac)
    cell = cell * t
    place = frac @ cell
    V = (np.array(list(np.ndindex(2 * W + 1, 2 * W + 1, 2 * W + 1))) - W) @ cell
    out = []
    for i in range(3):
        for j in range(3):
            r = np.linalg.norm(place[j] - place[i] + V, axis=1)
            out += [x for x in r if 1e-9 < x < rmax]
    return e, np.sort(out)

res = json.load(open(sys.argv[1]))
count = collections.Counter((f"{d['e']:.7f}", d['tag']) for d in res)
ok = collections.Counter((f"{d['e']:.7f}", d['tag']) for d in res if d['success'][-1:] == [True])
bfgs = sum(d['success'][:1] == [True] for d in res)
print(f"{len(res)} runs, BFGS reported success in {bfgs}; end points (best energy seen, rounded to 1e-7, "
      f"start type: number of runs, of which Nelder-Mead reported success)")
for (e, tag), n in sorted(count.items()):
    print(f"  {e}  {tag}: {n} ({ok[e, tag]})")
e9, d9 = distances(*nine_r())
print(f"relaxed 9R: {e9:.10f}, {len(d9)} neighbour distances below 1.6 (3 atoms)")
for d in sorted(res, key=lambda d: d['e'])[:3]:
    e, dd = distances(*unpack(np.array(d['x'])))
    same = len(dd) == len(d9) and np.max(np.abs(dd - d9)) < 1e-6
    print(f"run {d['i']}: {e:.10f}, energy - 9R = {e - e9:.1e}, same neighbour distances as 9R (to 1e-6): {same}")
