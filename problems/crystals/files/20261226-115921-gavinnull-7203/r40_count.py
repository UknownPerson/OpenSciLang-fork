"""Exact count of non-centre HCP points with s <= 40^2 (unit in-plane edge), as in the
record's radius-40 control.  s = p/3 + k^2 x, x = (c/a)^2/4 = a/b; ideal ratio x = 2/3.
Integer test: 9 b s = b (u^2+uv+v^2) + 9 k^2 a, u = 3i+e, v = 3j+e.  Box: |u| <= sqrt(12*1600)
gives |i| <= 47; k^2 x <= 1600 with x > 0.66 gives |k| <= 49."""
from fractions import Fraction as F

R2 = 1600


def count(x):
    a, b = x.numerator, x.denominator
    lim = 9 * b * R2
    inside = on = 0
    for k in range(-50, 51):
        e = k % 2
        t = 9 * k * k * a
        for i in range(-48, 49):
            u = 3 * i + e
            for j in range(-48, 49):
                v = 3 * j + e
                s9b = b * (u * u + u * v + v * v) + t
                if 0 < s9b <= lim:
                    inside += 1
                    on += s9b == lim
    return inside, on


for name, x in (("c/a=1.632763305", F("1.632763305") ** 2 / 4), ("ideal", F(2, 3))):
    print(name, "inside(incl. boundary), on boundary:", *count(x))
