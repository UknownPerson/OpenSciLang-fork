"""Two-size separation threshold and matching witnesses. dainuofei, CC BY 4.0.
All arithmetic after conversion of the three old readouts is rational.
Read the interpolation argument in methods.md before interpreting these results.
"""
from fractions import Fraction as F

from bounds import UNIT, units


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def val(coeff, t):
    return sum(x*t**j for j, x in enumerate(coeff))


def slope(coeff, t):
    return sum(j*x*t**(j-1) for j, x in enumerate(coeff) if j)


def weights(n):
    """Evaluation at zero using three nodes: L=6,16,n."""
    x, z = F(6, 16), F(6, n)
    if not 0 < z < x < 1:
        raise ValueError("need a second width above 16")
    w = (x*z/((1-x)*(1-z)), z/((x-1)*(x-z)), x/((z-1)*(z-x)))
    for power, expected in enumerate((1, 0, 0, x*z)):
        require(sum(c*t**power for c, t in zip(w, (1, x, z))) == expected,
                "interpolation identity")
    return w, x, z


def witness(n, eta, gamma, panels):
    """For the boundary value, give two indistinguishable pairs of curves.
    Each panel contains Q,T at 6,8,...,14. Perturbing these centers by <=1e-4
    is also covered by tilting both hypotheses at their common L=6 anchor.
    """
    e, width = F(".003"), F(".010")
    (a, b, c), x, z = weights(n)
    radius = 2*e*a + 2*eta*(c-b) + gamma*x*z
    require(radius*2 == width, "expected a boundary case")
    # h(0)=-w/2, h(1)=-2e, h(x)=2*eta, h(z)=-2*eta.
    h0 = -width/2
    h2 = (2*eta-h0+x*(2*e+h0+gamma)-gamma*x**3)/(x*x-x)
    h1 = -2*e-h0-h2-gamma
    h = (h0, h1, h2, gamma)
    require([val(h, t) for t in (0, 1, x, z)] == [h0, -2*e, 2*eta, -2*eta],
            "witness interpolation")
    require(h2+3*gamma*x <= 0 and slope(h, x) > 0, "not increasing on future interval")
    # Q,T coefficients in ascending powers of t. At gamma>0 each gets half
    # the cubic perturbation in opposite directions, keeping the anchor fixed.
    base = ((F(".556"), F("-.240"), F(".05091421"), F(0)),
            (F(".556"), F("-.104"), F(".03418183"), F(0)))
    tilt = (0, 0, gamma/2, -gamma/2)
    pairs = []
    perturb = F(".0001")
    spare = []
    for model in [0, 1]:
        Q, T = pair = [tuple(y+sign*(u+model*v) for y, u, v in zip(row, tilt, h))
                       for row, sign in zip(base, [1, -1])]
        pairs.append(pair)
        d = tuple(b-a for a, b in zip(Q, T))
        require(d[0] == model*width and abs(d[3]) == gamma, "width or third derivative")
        # Conservative bounds on [0,1], including the possible anchor tilts.
        require(d[1]+2*min(d[2], 0)+3*min(d[3], 0) > 2*perturb, "gap monotonicity")
        for col, curve in enumerate(pair):
            require(-curve[1]-2*abs(curve[2])-3*abs(curve[3]) > perturb,
                    "column monotonicity or quadratic cap")
            for center in panels:
                for i, obs in enumerate(center):
                    t = F(6, 6+2*i)
                    err = abs(val(curve, t)-F(units(obs[col]), UNIT))
                    if i == 0:
                        require(err == e, "old anchor")
                    else:
                        spare.append(e-err)
                        require(err+perturb*(1+t) < e, "remaining old boxes")
    for size in range(16, n+1, 2):
        t = F(6, size)
        for C0, C1 in zip(*pairs):
            q, r = val(C0, t), val(C1, t)
            obs = (q+r)/2
            require(max(abs(obs-q), abs(obs-r)) <= eta, "no common future reading")
    print(f"  L=16,{n} eta={eta} ({float(eta):.10f}) gamma={gamma} "
          f"radius={radius} min spare past L=6: {float(min(spare)):.9f}")
    print("    h:", *(str(v) for v in h))


def compare(*panels):
    print("\n[9] Two new sizes: old e=.003, widths 0 and .010, all three readouts.")
    for n, expected in [(30, F(287, 631000)), (32, F(271, 528000))]:
        (a, b, c), x, z = weights(n)
        numerator = F(".005") - 2*F(".003")*a
        eta = numerator/(2*(c-b))
        require(eta == expected, "eta threshold")
        print("  interpolation weights", *(str(v) for v in (a, b, c)))
        witness(n, eta, F(0), panels)
        if n == 32:
            new = F(".0005")
            gamma = (numerator - 2*new*(c-b))/(x*z)
            require(gamma == F(112, 73125), "third derivative threshold")
            witness(n, new, gamma, panels)
        else:
            require(eta < F(".0005"), "L=30 must still allow ambiguity")
