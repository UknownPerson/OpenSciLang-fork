"""Locate the global HCP benchmark using the 11% local inequality.
CC BY 4.0, dainuofei. Needs Python 3.12, python-flint 0.9.0.
"""

from collections import Counter
from functools import lru_cache
from itertools import product

from centers import A, center, require

R = 8
b = A(3) / 8
lost = 1 / (b**3 * (R - b) ** 3)


def shell_counts():
    counts = Counter()
    # Coordinates (m + parity/3,n + parity/3,k/2) in triangular-plane units.
    for m, n, k in product(range(-11, 12), range(-11, 12), range(-16, 17)):
        u, v = 3 * m + k % 2, 3 * n + k % 2
        h = u * u + v * v + u * v
        if 0 < 4 * h + 9 * k * k <= 36 * R * R:
            counts[h, k * k] += 1
    return counts


counts = shell_counts()


@lru_cache(None)
def partial(axis, m, d):
    u = A(m) / 2**d
    x, z = (A(1), u) if axis == "up" else (u, A(1))
    a, b = x * x / 9, z * z / 4
    c6, c12 = A(0), A(0)
    for (h, k), count in counts.items():
        y = 1 / (a * h + b * k) ** 3
        c6 += count * y
        c12 += count * y * y
    return c6, c12


def cover(axis):
    a0, heights, _ = center("hcp")
    h0 = heights[0]
    target = A("8.611")
    limit = 6 if axis == "up" else 2
    require((partial(axis, 4, 0)[0] + lost) ** 2 < 2 * target * limit, "unbounded")
    stack = [(1, 4, 0)]
    excluded = local = depth = 0
    while stack:
        m, n, d = stack.pop()
        depth = max(depth, d)
        lo, hi = A(m) / 2**d, A(n) / 2**d
        c6, c12 = partial(axis, m, d)
        C6, C12 = c6 + lost, c12 + lost / R**6
        L6, L12 = partial(axis, n, d)
        if C6 * C6 < 2 * target * L12:
            excluded += 1
            continue
        scale = (L12 / C6).root(6).union((C12 / L6).root(6))
        u = lo.union(hi)
        a, h = (scale, scale * u / 2) if axis == "up" else (scale * u, scale / 2)
        da, dh = abs(a - a0), abs(h - h0)
        if da < A(".11") * a0 and da**2 / 3 + dh**2 < A(".11") ** 2 * (a0 * a0 / 3 + h0 * h0):
            local += 1
            continue
        require(d < 20, "unresolved")
        stack.extend([(2 * m, m + n, d + 1), (m + n, 2 * n, d + 1)])
    return excluded, local, depth


if __name__ == "__main__":
    print("C6 tail", lost.str(12))
    for axis in ("up", "wide"):
        print(axis, "excluded/local/max depth", cover(axis), "and u >= 4 excluded")
