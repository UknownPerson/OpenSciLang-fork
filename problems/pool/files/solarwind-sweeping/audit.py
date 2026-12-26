"""Independent checks of selected formulas in Treumann et al. (2019).

Standard library only. The frequency and wavenumber in the quadrature
are nondimensional. The integration combines both frequency shifts.
"""
from fractions import Fraction as Q
from math import acos, cos, degrees, exp, fsum, log, pi, radians, sqrt
from pathlib import Path
import json


def check(ok):
    if not ok:
        raise ValueError("check failed")


def peaks():
    def log_shape(w):
        return -p*log(w) - R**2/4*(A/w)**q

    for tag, p, q in [("K", 2/3, 2/3), ("IK", 1/2, 3/4)]:
        for A in [0.001, 1., 1e3]:
            for R in [.5, 1, 2, 3, 4, 6, 8]:
                w = A*(q*R**2/(4*p))**(1/q)
                check(log_shape(w) > max(log_shape(w*r) for r in (.999, 1.001)))
                if A == 1 and R == 3:
                    ref = (3*A/8 if tag == "K" else (7*A/8)**1.5)*R**3
                    tilt = -p + q*R**2/4*(A/ref)**q
                    check(tilt < 0 and 1 < w < ref < 43)
                    print(tag, "peak, printed, slope, fraction: %.6f %.6f %.6f %.6f" %
                          (w, ref, tilt, exp(log_shape(ref)-log_shape(w))))


# Four-point Gauss-Legendre quadrature, composite in log(k).
def integral(alpha, beta, shift, omega, high, panels):
    rule = []
    for sign in (-1, 1):
        t = sqrt((3+sign*2*sqrt(6/5))/7)
        weight = (18-sign*sqrt(30))/36
        rule.extend([(t, weight), (-t, weight)])
    l = log(0.01)
    h = (log(high)-l)/panels/2

    def kernel(y):
        v = omega*exp(-y)
        z = shift*exp((beta-1)*y)
        pair = (exp(-0.5*(v+z)**2)+exp(-0.5*(v-z)**2))/2
        return exp((1-alpha)*y)*pair
    return h*fsum(weight*kernel(l+(2*j+1+t)*h)
                  for j in range(panels) for t, weight in rule)


def quadrature():
    discrepancies = []
    for tag, alpha, beta in [("K", 2/3, 2/3), ("IK", 1/2, 3/4)]:
        def run(shift, omega, high=1000):
            args = alpha, beta, shift, omega, high
            x, y = [integral(*args, n) for n in (256, 512)]
            discrepancies.append(abs(x-y))
            return y
        base = [run(0, w) for w in (.1, 1, 10)]
        check(base[0] > base[1] > base[2])
        print(tag, "unshifted at w=1:", "%.6f %.6f" % (base[1], run(0, 1, 10**6)))
        vals = [run(1, w) for w in (0, .05, .1, 1, 10, 100)]
        check(vals[0] < vals[1] < vals[2] > vals[3] > vals[4] > vals[5])
        print(tag, "shifted:", " ".join("%.6f" % v for v in vals))
    check(max(discrepancies) < 1e-8)
    print("absolute changes on doubling panels < 1e-8")


def radial():
    # Use Hz, km and s. Treat 0.15 and 0.22 as different inputs.
    c, v, fp, vi = Q("299792.458"), 540, 400, 30
    print("Eq39 angle: %.6f" % degrees(acos(.1**1.5)))
    print("Eq44 coefficient: %.6f" % 180**1.5)
    print("Eq44 at 89.5 deg, recomputed and printed: %.6f %.6f" %
          ((180*cos(radians(89.5)))**1.5, 300*cos(radians(89.5))**1.5))
    print("Eq45 at 87 deg, recomputed and printed: %.9g %.9g" %
          ((1/(180*cos(radians(87))))**3, (cos(radians(87))/18)**3))
    for fc in map(Q, (".15", ".22")):
        fm = fc/10
        a, b = c*fm/(v*fp), vi*fm/(v*fc)
        cross = (b/a)**(6/5)
        check(0 < cross < 1)
        print("fc=%.2f a=%s b=%s" % (fc, a, b))
        print("crossing, infima in degrees: %.6f %.6f %.6f" %
              (cross, degrees(acos(b)), degrees(acos(a*sqrt(cross)))))
        t = Q(".008")
        print("for t=.008, lower, upper: %.6f %.6f" % ((t/a)**2, (b/t)**3))

        # Independent check in the original units, both sides of the limit.
        for stretch in (0, 1):
            for x in (.02, .05, .1, cross, .2, .5, 1):
                limit = min(a*x**(1.5-stretch), b*x**(2/3-stretch))
                for factor in (.99, 1.01):
                    k_s = 2*pi*fm/(v*factor*limit)
                    k_q = k_s/x**stretch
                    inertial = c/(2*pi*fp*x**(-1.5))
                    gyroradius = (vi/x)/(2*pi*fc*x**(-5/3))
                    check((min(k_q*inertial, k_q*gyroradius) > 1) == (factor < 1))


def crosscheck_cases():
    items = json.loads(Path(__file__).with_name("claim.json").read_text(encoding="utf8"))
    for row in items["cases"]:
        a, b, t, x = (Q(row["inputs"][k]) for k in ("a", "b", "t", "x"))
        ok = a > 0 and b > 0 and 0 < t <= 1 and 0 < x <= 1
        if row["kind"] == "invalid":
            check(not ok)
        else:
            check(ok and (((t/a)**2 < x < (b/t)**3) == row["expected"]))
    print(len(items["cases"]), "independent radius checks including invalid inputs")


if __name__ == "__main__":
    peaks()
    quadrature()
    radial()
    crosscheck_cases()
