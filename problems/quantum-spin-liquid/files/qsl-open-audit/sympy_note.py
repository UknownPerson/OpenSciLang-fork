"""Optional check of the SymPy 1.14.0 observation, independent of audit.py.
Post-comparison diagnostic. Run python3 sympy_note.py. dainuofei, CC BY 4.0.
"""

from itertools import product

import sympy as sp

g, t = sp.symbols("g t")
states = list(product([0, 1], repeat=4))
h = sp.zeros(16)
for i in range(4):
    for j in range(i):
        coeff = g if (i ^ j) == 3 else 1
        permutation = sp.zeros(16)
        for a, state in enumerate(states):
            v = list(state)
            v[i], v[j] = v[j], v[i]
            permutation[states.index(tuple(v)), a] = 1
        h += coeff * (2 * permutation - sp.eye(16)) / 4
levels = h.eigenvals()
print(sp.__version__, "eigenvals", levels, "total", sum(levels.values()))
simple = h.eigenvals(simplify=True)
print("simplify=True", simple, "total", sum(simple.values()))
for flag in (False, True):
    seq = h.eigenvals(multiple=True, simplify=flag)
    print(f"multiple=True, simplify={flag}, length", len(seq))
    if sp.expand(sp.prod(t - val for val in seq) - h.charpoly(t).as_expr()) != 0:
        raise ValueError("list vs characteristic polynomial")
print("characteristic polynomial", sp.factor(h.charpoly(t).as_expr()))
# The overwrite is an intentionally incorrect control, not code from another record.
overwritten = {sp.expand(val): mult for val, mult in levels.items()}
merged = {}
for val, mult in levels.items():
    key = sp.expand(val)
    merged[key] = merged.get(key, 0) + mult
print("expand and overwrite", overwritten, "total", sum(overwritten.values()))
print("expand and add", merged, "total", sum(merged.values()))
if sp.expand(sp.prod((t - val) ** n for val, n in merged.items()) - h.charpoly(t).as_expr()) != 0:
    raise ValueError("combined dictionary vs characteristic polynomial")
