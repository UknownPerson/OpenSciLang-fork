"""Prove a quadratic support around each four-site packing.
CC BY 4.0, dainuofei. Python 3.12, python-flint 0.9.0.
Run 'python support.py' from any directory. Read the accompanying proof first.
"""

from collections import deque
from functools import lru_cache
from itertools import product

from centers import A, center, dot, require, sqrt3, vertical
from flint import arb_mat as Mat
from geometry import cells, forms, reduce, reps

R = 12


def paths(name, L):
    """Graph distances in (thirds of plane coordinates, layer index)."""
    layer, twist = cells[name]
    p = len(layer)
    dirs = ((3, 0), (0, 3), (-3, 3))
    stairs = ((1, 1), (1, -2), (-2, 1))
    edges = {}
    for i in range(p):
        edges[i] = [(d * x, d * y, 0) for d in (-1, 1) for x, y in dirs]
        for z in (-1, 1):
            l, j = divmod(i + z, p)
            r = (layer[j] - layer[i] + l * twist) % 3
            require(r in [1, 2], "stacking")
            sign = 1 if r == 1 else -1
            edges[i].extend((sign * x, sign * y, z) for x, y in stairs)
    out = []
    for i in range(p):
        table = {(0, 0, 0): 0}
        queue = deque(table)
        while queue:
            x, y, k = queue.popleft()
            n = table[x, y, k]
            if n >= L:
                continue
            for a, b, c in edges[(i + k) % p]:
                s = (x + a, y + b, k + c)
                if s not in table:
                    table[s] = n + 1
                    queue.append(s)
        out.append(table)
    return out


def second(q, y, n):
    # Second divided difference of q^(-n) at (q,q,y).
    return sum((n - k + 1) / (q ** (n + 2 - k) * y**k) for k in range(1, n + 1))


@lru_cache(None)
def factors(name, h, coeff, length, percent):
    edge = A(percent) / 100
    a, heights, _ = center(name)
    z = dot(coeff, heights)
    q = a * a * h / 9 + z * z
    if q > R * R:
        return None
    require(q > A(".97") ** 2, "separation")
    near = length == 1
    if near:
        require(q < A(".972") ** 2, "edge")
        rho = edge
    else:
        rho = edge * A(".972") * length / q.sqrt()
        limit = {11: ".16", 12: ".18", "12.5": ".19"}[percent]
        require(rho < A(limit), "path stretch")
    if near:
        y = q * (1 + rho) ** 2
        require(5 * y**3 < 14, "third derivative near")
    else:
        y = q * (1 - rho) ** 2
        require(4 * y**3 > 7 and 5 * q**3 > 14, "far curvature")
        t = 1 / (1 - rho)

        def poly(n):
            return sum(j * (n + 1 - j) * t ** (j - 1) for j in range(1, n + 1))

        require(2 * q**3 * poly(6) > poly(12), "far monotonicity")
    k = second(q, y, 6) - 2 * second(q, y, 3)
    if not near:
        k *= (1 - rho / 2) ** 2
    kc = 21 / q**8 - 12 / q**5
    require(0 < k < kc if near else k < kc < 0, "curvature order")
    mu = k * kc / (kc - k)
    g = 6 * (1 / q**4 - 1 / q**7) - mu * rho**2 * q
    return g, 4 * k, z


def blocks(name, percent=11):
    a, _, _ = center(name)
    path = paths(name, 2 * R)
    layers, twist = cells[name]
    p = len(layers)
    d = 4 // p
    out = {}
    cut = {6: A(0), 10: A(0)}
    degree = [0] * p
    for i, j in product(range(p), repeat=2):
        for l in range(-2 * R - 1, 2 * R + 2):
            iz = l * p + j - i
            if abs(iz) > 2 * R:
                continue
            coeff = vertical(i, j, l, p)
            shift = layers[j] - layers[i] + l * twist
            indices = [x for x in range(-4 * R, 4 * R + 1) if (x - shift) % 3 == 0]
            for u, v in product(indices, repeat=2):
                h = u * u + u * v + v * v
                if not (h or iz):
                    continue
                if A(".97") ** 2 * h / 9 + A(".78") ** 2 * iz**2 > R * R:
                    continue
                f = factors(name, h, coeff, path[i][u, v, iz], percent)
                if f is None:
                    continue
                g, k4, z = f
                x, y = a * (2 * u + v) / 6, a * sqrt3 * v / 6
                if path[i][u, v, iz] == 1:
                    degree[i] += 1
                q = x * x + y * y + z * z
                for radius in cut:
                    if q < radius**2:
                        t = 1 / q**3
                        cut[radius] += t * (t - 2) / (2 * p)
                    else:
                        require(q > radius**2, "cutoff tie")
                X = Mat([[x], [y], [z]])
                M = k4 * (X * X.transpose()) + g * Mat([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
                B = Mat(
                    [
                        [x, 0, 0, y, z, 0, 1, 0, 0],
                        [0, y, 0, x, 0, z, 0, 1, 0],
                        [0, 0, z, 0, x, y, 0, 0, 1],
                    ]
                )
                residue = ((u - shift) // 3 % d, (v - shift) // 3 % d, l % d)
                key = i, j, residue
                if key not in out:
                    out[key] = Mat(9, 9)
                out[key] += B.transpose() * M * B
    require(degree == [12] * p, "degree")
    return out, cut


signs = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))


@lru_cache(None)
def transform(s, t):
    T = Mat(9, 15)
    for k in range(6):
        T[k, k] = 1
    for l in range(3):
        for k in range(3):
            T[k + 6, 6 + 3 * l + k] = signs[t][l] - signs[s][l]
    return T


def form_matrix(groups, H, p):
    P = reps(H)
    Q = Mat(15, 15)
    for (i, j, offset), block in groups.items():
        for k, r in enumerate(P):
            row = reduce(tuple(x + y for x, y in zip(r, offset)), H)
            T = transform(k * p + i, P.index(row) * p + j)
            Q += T.transpose() * block * T
    return Q / 8


def tail(percent=11):
    b = A(48) / 100

    def lost(k):
        return 3 / (b**3 * (k - 3) * (R - b) ** (k - 3))

    theta = A(".20" if percent == 11 else ".22")
    ratio = ((A(".972") / A(".78")) ** 2 + A(4) / 3).sqrt() + 2 * A(".98") / (3 * R)
    require(ratio < A("1.76") and A(percent) * ratio / 100 < theta, "tail stretch")
    return ((1 - theta) ** (-6) - 1 - 6 * theta) / theta**2 * (lost(6) + 8 * lost(8))


def positive(Q, floor):
    V = Q.tolist()
    for i in range(15):
        V[i][i] -= floor * (2 if 3 <= i < 6 else 1)
    for i in range(15):
        require(V[i][i] > 0, "pivot")
        for j in range(i + 1, 15):
            s = V[j][i] / V[i][i]
            for k in range(i + 1, j + 1):
                V[j][k] -= s * V[k][i]


# Strict lower bounds on the *finite* form, before subtracting tail().
floors = {"hcp": "2.4", "fcc": ".73", "dhcp": "1.24", "hhcc": "1.25"}


def scale_free(d, fixed, hi):
    """Maximize two rational polynomial bounds for the optimal multiplier."""
    from fractions import Fraction as F

    d, fixed, lo, hi = map(F, (d, fixed, ".94", hi))
    D = d * F("1.76")
    far = {6: F(18, 100), 12: F(25, 1000)}
    for n in (6, 12):
        require(1 - 12 / F(".972") ** n / F("17.224") < far[n], "far mass")
    T = d + (D - d) * far[12]

    def secant(n, radius, x):
        lo = (1 - radius) ** (-n)
        hi = (1 + radius) ** (-n)
        return (lo * (radius - x) + hi * (radius + x)) / (2 * radius)

    def upper(n, t):
        delta = max(secant(n, D, x) - secant(n, d, x) for x in (-D, D))
        return secant(n, d, t) + far[n] * max(delta, 0)

    def max_ratio(n):
        # U_n(t) / L_{18-n}(t) = (a + b*t) * (c + 2*t)^k.
        a = upper(n, 0)
        b = upper(n, 1) - a
        k = (18 - n) // 2
        c = 1 + d * d + far[18 - n] * (D * D - d * d)
        require(b < 0 and c > 2 * T, "ratio domain")
        t0 = -(b * c + 2 * k * a) / (2 * b * (k + 1))
        return max((a + b * t) * (c + 2 * t) ** k
                   for t in (-T, t0, T) if -T <= t <= T)

    require(max_ratio(6) * lo**6 < 1, "scale lower")
    require(max_ratio(12) < hi**6, "scale upper")
    require(lo * (1 - d) > 1 - fixed and hi * (1 + d) < 1 + fixed, "transfer")
    print(f"{float(100 * d):g}% after one choice of scale: "
          f"{float(lo)} < optimal multiplier < {float(hi)}")


def wide_test():
    """At 12%, certify HCP and exhibit limitations of the finite form elsewhere."""
    require(tail(12) < A(".27"), "12% tail")
    print("12% omitted quadratic loss bound", tail(12).str(13))
    controls = {
        "dhcp": [0, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, 0, -1, 0, 0],
        "fcc": [0, 0, 0, 1, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "hcp": [-1, 1, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, 0, 0, 0],
        "hhcc": [0, 0, 0, 2, -1, 0, 2, 0, 0, 1, 0, 0, 0, 0, 0],
    }
    for name, (layers, _) in cells.items():
        groups, _ = blocks(name, 12)
        p = len(layers)
        todo = list(forms(4 // p))
        if name == "hcp":
            require(len(set(todo)) == 7, "HCP count")
            for H in todo:
                positive(form_matrix(groups, H, p), A(".42"))
            print(name, len(todo), "forms pass at .42 before tail (12%)")
            groups, _ = blocks(name, "12.5")
        percent = "12.5" if name == "hcp" else "12"
        H = ((1, 0, 0), (0, 1, 0), (0, 0, 4 // p))
        require(H in todo, "control HNF")
        v = Mat([[x] for x in controls[name]])
        q = (v.transpose() * form_matrix(groups, H, p) * v)[0, 0]
        require(q < 0, "negative direction of lower bound")
        print(name, f"finite lower form at {percent}% has test value", q.str(10))
    scale_free(".055", ".12", "1.061")


def verify():
    require(tail() < A(".25"), "tail")
    print("omitted quadratic loss bound", tail().str(13))
    cuts = {}
    for name, (layers, _) in cells.items():
        require(-2 * center(name)[2] < A("17.224"), "center mass")
        groups, cuts[name] = blocks(name)
        p = len(layers)
        todo = list(forms(4 // p))
        require(len(set(todo)) == {1: 35, 2: 7, 4: 1}[p], "HNF count")
        for H in todo:
            positive(form_matrix(groups, H, p), A(floors[name]))
        print(name, len(todo), "forms pass at", floors[name], "before tail")
        print("  hard cuts at 6 and 10:", *(x.str(14) for x in cuts[name].values()))
    require(cuts["fcc"][6] < cuts["hcp"][6], "sign control R=6")
    require(cuts["dhcp"][10] < cuts["hhcc"][10], "sign control R=10")
    require(
        center("hcp")[2] < center("hhcc")[2] < center("dhcp")[2] < center("fcc")[2]
        and center("hcp")[2] < A("-8.611"),
        "ordering",
    )
    scale_free(".05", ".11", "1.057")
    wide_test()
    # A negative pivot must be rejected even with the Python optimizer on.
    try:
        positive(Mat(15, 15), A(1))
    except ArithmeticError:
        print("negative pivot rejected")
    else:
        raise ArithmeticError("bad control accepted")


if __name__ == "__main__":
    verify()
