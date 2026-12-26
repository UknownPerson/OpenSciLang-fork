"""Four-site cells, row lattice bases. CC BY 4.0, dainuofei.
Shared by the search and certificate. No floating-point tests here.
"""

from itertools import product

# Primitive layers, followed by a lattice step with lateral offset twist*b.
cells = {
    "hcp": ((0, 1), 0),
    "dhcp": ((0, 1, 0, 2), 0),
    "fcc": ((0,), 1),
    "hhcc": ((0, 1, 2, 0), -1),
}


def forms(d):
    """All upper triangular row Hermite forms of determinant d."""
    for x in range(1, d + 1):
        for y in range(1, d // x + 1):
            if d % (x * y):
                continue
            z = d // (x * y)
            for i, j, k in product(range(y), range(z), range(z)):
                yield ((x, i, j), (0, y, k), (0, 0, z))


def reps(H):
    return list(product(*(range(H[i][i]) for i in range(3))))


def reduce(row, H):
    a = list(row)
    for i in range(3):
        q = a[i] // H[i][i]
        for j in range(i, 3):
            a[j] -= q * H[i][j]
    return tuple(a)
