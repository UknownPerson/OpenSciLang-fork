import itertools, numpy as np
from flatfoam import power_cells, Model, face_census

W = {'1a': lambda z: [[0, 0, 0]], '1b': lambda z: [[0, 0, .5]],
     '2c': lambda z: [[1/3, 2/3, 0], [2/3, 1/3, 0]], '2d': lambda z: [[1/3, 2/3, .5], [2/3, 1/3, .5]],
     '3f': lambda z: [[.5, 0, 0], [0, .5, 0], [.5, .5, 0]], '3g': lambda z: [[.5, 0, .5], [0, .5, .5], [.5, .5, .5]],
     '2e': lambda z: [[0, 0, z], [0, 0, 1 - z]]}
names = list(W)
for k in range(1, 4):
    for combo in itertools.combinations(names, k):
        sites_n = sum(len(W[c](.25)) for c in combo)
        if sites_n != 7:
            continue
        for z in ([.2, .25, .3, .35] if '2e' in combo else [0]):
            for ca in (0.9, 1.0, 1.1):
                L = np.array([[1, 0, 0], [-.5, np.sqrt(3) / 2, 0], [0, 0, ca]]) * 4
                fs = [s for c in combo for s in W[c](z)]
                try:
                    m = Model(power_cells(L, fs, [0] * 7))
                except Exception as e:
                    continue
                cen = face_census(m)
                ok = all(set(dict(c)) <= {5, 6} for c in cen)
                if ok:
                    print(combo, z, ca, sorted(sum(dict(c).values()) for c in cen))
