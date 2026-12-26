"""Check the finite square by integer and rational inequalities.

Run 'python -B certify.py' with Python 3.10+, NumPy and SciPy. Floating
eigensolvers and Cholesky only propose witnesses. A failed inequality aborts.
No external data or files are read. See the accompanying note for the argument.
"""
from square import BITS, Block, DIM, LABELS, LOW, PT, RAISE, four_bond, np, require
from fractions import Fraction as Q
from itertools import product
from math import lcm
from scipy.linalg import cholesky
from scipy.optimize import brentq
from scipy.sparse import hstack

G = (Q(1, 2), Q(11, 20))
T = (Q(0), Q(1, 10))
CORNERS = list(product(G, T, T))
CENTER = tuple((l + r)/2 for l, r in (G, T, T))
CUT = Q(-673, 100)
SCALE = 10**6
LIFT = 10**4
TARGETS = ("B1+", "B2-")
BOUNDS = (G, T, T)

def coeff(point):
    g, a, b = point
    return (Q(1), g, a, g*b)

def trial(block, point, scale):
    _, x = block.solve(point)
    v = np.rint(x[:, 0]*scale)
    require(np.isfinite(v).all() and max(abs(v)) <= scale, "bad trial vector")
    return v.astype(np.int64)

def integer_gram_test(m):
    """Prove positive definiteness without trusting a floating factorization.

    m = K^2 times the integer-orbit compression, including any rank-one lift.
    L is only a guess. Check m - L L.T is positive by strict diagonal dominance.
    """
    size = len(m)
    require(m.dtype == np.int64 and size <= 1700, "matrix type/size")
    require(np.array_equal(m.T, m), "asymmetry")
    require(-10**15 < m.min() and m.max() < 10**15, "matrix range")
    x = m / SCALE**2
    x.flat[::size+1] -= .004
    proposal = np.rint(SCALE * cholesky(x, lower=True, check_finite=True))
    require(np.isfinite(proposal).all() and np.max(abs(proposal)) < 2*10**7,
            "factor range")
    lower = proposal.astype(np.int64)
    require(not np.triu(lower, 1).any(), "nontriangular factor")
    # Each dot product is exact: 1700 (2*10^7)^2 < 2^63. Compute only
    # triangular tiles, truncating trailing zeros of the shorter row.
    for j in range(0, size, 96):
        stop = min(j + 96, size)
        short = np.ascontiguousarray(lower[j:stop, :stop])
        m[j:, j:stop] -= np.ascontiguousarray(lower[j:, :stop]) @ short.T
        m[j:stop, stop:] = m[stop:, j:stop].T
    require(m.min() > -10**13 and m.max() < 10**13, "remainder range")
    margin = 2*m.diagonal() - np.abs(m).sum(axis=1)
    require(margin.min() > 0, "strict diagonal dominance failed")
    return int(margin.min())

def shifted(block, point, cutoff):
    """Exact K^2 U.T (H - cutoff I) U for rational input."""
    m = np.zeros((block.size, block.size), dtype=np.int64)
    for a, h in zip(coeff(point), block.mats, strict=True):
        factor = a * SCALE**2 / 4
        require(factor.denominator == 1 and abs(factor) <= SCALE**2//4,
                "coefficient scale")
        # |h_ij| <= 16 * 3 * 24. Each component is added separately.
        m += h.toarray() * int(factor)
    bias = cutoff*SCALE**2
    require(bias.denominator == 1 and abs(cutoff) < 10, "cut scale")
    m.flat[::block.size+1] -= int(bias) * block.n
    return m

def certify_block(block):
    """At most one eigenvalue below CUT in the three lifted blocks, none elsewhere."""
    v = trial(block, CENTER, LIFT) if block.label in LOW else None
    minimum = 10**18
    for point in CORNERS:
        m = shifted(block, point, CUT)
        if v is not None:
            # One common witness across the entire parameter box. The
            # quadratic form is negative on it before adding the lift.
            w = (SCALE//LIFT)*block.n*v
            require(max(abs(w)) <= 16*SCALE, "lift overflow")
            z = v.astype(object)
            value = int(z @ (m.astype(object) @ z))
            require(value < 0, "trial not below cut")
            if block.label == "A1+":
                norm = sum(int(r)**2 * int(d) for r,d in zip(v,block.n,strict=True))
                require(CUT + Q(value, norm*SCALE**2) < Q(-71, 10), "ground band")
            m += np.outer(w, w)
        minimum = min(minimum, integer_gram_test(m))
    return minimum

def boxes():
    """Count dimensions, recover the second E component by the diagonal mirror."""
    require((CUT*SCALE**2).denominator == 1 and SCALE % LIFT == 0, "scales")
    bases = []
    for label in LABELS:
        block = Block(label)
        bases.append(block.u)
        if label.startswith("E"):
            bases.append(block.u[PT, :])
        margin = certify_block(block)
        print(label, block.size, "min margin / K^2", margin/SCALE**2, flush=True)
    whole = hstack(bases, format="csr")
    gram = whole.T @ whole
    gram.eliminate_zeros()
    require(whole.shape == (DIM, DIM) and gram.nnz == DIM
            and np.all(gram.diagonal() > 0), "basis is not complete and orthogonal")


def moments(block, point, v):
    """Rational Rayleigh quotient and variance for the integer vector U v."""
    weights = coeff(point)
    den = lcm(*(z.denominator for z in weights))
    # Sparse products have row absolute sums <= 16 * 3 * 24, v <= 10^14.
    # Convert to Python integers *before* multiplying by parameter numerators.
    require(v.dtype == np.int64 and v.shape == (block.size,) and v.any() and
            int(v.min()) >= -10**14 and int(v.max()) <= 10**14, "trial range/type")
    y = sum(((m @ v) // block.n).astype(object) * int(z * den)
            for m, z in zip(block.mats, weights, strict=True))
    x, n = v.astype(object), block.n.astype(object)
    norm = int((x*n) @ x)
    rho = Q(int((x*n) @ y), 4*den*norm)
    var = Q(int((y*n) @ y), (4*den)**2*norm) - rho**2
    require(var >= 0, "negative variance")
    return rho, var, norm

def enclose(block, point):
    """Once boxes() passes, only this block's lowest eigenvalue is below CUT."""
    require(all(l <= x <= r for (l,r), x in zip(BOUNDS,point,strict=True)), "outside box")
    v = trial(block, point, 10**12)
    rho, var, norm = moments(block, point, v)
    require(rho < CUT and var < (CUT-rho)**2 / 10**14, "residual")
    lower = rho - var/(CUT-rho)
    require(rho-lower < Q(1,10**15), "wide energy interval")
    # S^2 has eigenvalues 0,2,...,72 and commutes with this block. Admixture
    # above CUT is at most var/(CUT-rho)^2, so the next test fixes the spin.
    s = LOW[block.label]
    raised = (RAISE @ (block.u @ v)).astype(object)
    m2 = Q(int(raised @ raised),norm)
    require(abs(m2-s*(s+1)) < Q(1,1000), "spin identity")
    return lower, rho

def open_data(block):
    """Open ground-state observables. Bound the sine of the eigenvector angle."""
    x, y = np.arange(16) % 4, np.arange(16) // 4
    staggered = BITS @ ((-1)**(x+y))
    for g in G:
        p = (g, Q(0), Q(0))
        v = trial(block, p, 10**14)
        rho, var, n = moments(block, p, v)
        require(rho < CUT and var < (CUT-rho)**2 / 10**22, "ground vector accuracy")
        u = block.u @ v
        # Python integer inner products. The bit-basis actions below
        # involve sums of at most 36 terms of magnitude <= 10^14.
        def dot(a, b):
            return Q(int(a.astype(object) @ b.astype(object)), n)
        mz = u*staggered
        ms2 = 3*dot(mz, mz)/256
        print("open", g, "E/site, M^2, S(pi,pi)",
              *(f"{float(w):.10f}" for w in (rho/16,ms2,16*ms2)))
        rows = []
        for shift, pos, i in [(1,x,4), (4,y,1)]:
            w = sum((-1)**int(pos[k])*(four_bond(k,k+shift) @ u)
                    for k in range(16) if pos[k] < 3)
            d = dot(u,w)/48
            d2 = dot(w,w)/48**2
            l = four_bond(i,i+shift) @ u
            r = four_bond(i+2*shift,i+3*shift) @ u
            raw = dot(l,r)/16
            conn = raw - dot(l,u)*dot(u,r)/16
            rows.append((d,d2,d2-d*d,dot(u,l)/4,raw,conn))
        require(rows[0] == rows[1], "mirror-related correlations")
        print("x=y D, D2, var(D), B, raw, connected",
              *(f"{float(w):.10f}" for w in rows[0]))

def secants(blocks):
    """Exterior secants and multilinear interpolation bound all interior slopes."""
    for direction in ("g", "a", "b", "common"):
        i = "gab".index(direction) if direction != "common" else 1
        # Bound the increase of the signed difference (which always decreases).
        names = TARGETS[::-1] if direction == "a" else TARGETS
        h = Q(1,20) if i == 0 else Q(3,40)
        varying = [1,2] if direction == "common" else [i]
        others = [j for j in range(3) if j not in varying]
        left, right = BOUNDS[i]
        def point(t, params):
            p = [t]*3
            for axis, val in zip(others,params,strict=True):
                p[axis] = val
            return tuple(p)
        centers = tuple(CENTER[j] for j in others)
        witnesses = [trial(blocks[name], point(t,centers), 10**10)
                     for name, t in zip(names,(left,right),strict=True)]
        gaps = []
        for params in product(*(BOUNDS[j] for j in others)):
            excess = Q(0)
            for name, t, step, v in zip(names,(left,right),(-h,h),witnesses,strict=True):
                block = blocks[name]
                upper, _, _ = moments(block, point(t,params), v)
                outer = point(t+step,params)
                approx = block.solve(outer)[0][0]
                lower = Q(int(np.floor(1000*approx))-1,1000)
                integer_gram_test(shifted(block,outer,lower))
                excess += lower - upper
            gaps.append(excess/h)
        margin = min(gaps)
        safe = {"g":684, "a":53, "b":617, "common":163}
        require(margin > Q(safe[direction],1000), "inconclusive slope: "+direction)
        print(direction, "strict signed slope magnitude >", int(margin*10**5)/10**5,
              flush=True)

def sign_interval(blocks, p):
    (lo,hi),(lo2,hi2) = [enclose(blocks[k], p) for k in TARGETS]
    return lo-hi2,hi-lo2

def summary(blocks):
    eps = Q(1,50)
    for p in CORNERS + [(G[0],T[0],eps), (G[1],eps,T[0])]:
        energies = {k:enclose(blocks[k], p) for k in LOW}
        for k in TARGETS:
            # Separate concavity => the minimum over the box is at a corner.
            require(energies[k][0] > Q(-71,10), "overlap with ground band")
        s,t = (energies[k] for k in TARGETS)
        lo,hi = s[0]-t[1],s[1]-t[0]
        require(lo*hi > 0, "corner sign")
        shown = f"{float(lo):.12f}"
        require(max(abs(lo-Q(shown)),abs(hi-Q(shown))) < Q(1,10**12), "printed F")
        print("point", *(str(x) for x in p), "E0, Es, Et, F",
              *(f"{float(energies[k][1]):.12f}" for k in LOW), shown)

def locate(blocks):
    """The floating root only suggests two rational points. Prove opposite signs."""
    z = T[0]
    eps = Q(1,50)
    paths = [
        ("open g", G, lambda g:(g,z,z), -1),
        ("min g at 2%", G, lambda g:(g,z,eps), -1),
        ("max g at 2%", G, lambda g:(g,eps,z), -1),
        ("b at g=.50", T, lambda b:(G[0],z,b), -1),
        ("a at g=.55", T, lambda a:(G[1],a,z), +1),
        ("common at g=.50", T, lambda t:(G[0],t,t), -1),
    ]
    for name, (l,u), path, direction in paths:
        def f(t):
            x,y = [blocks[key].solve(path(t))[0][0] for key in TARGETS]
            return x-y
        root = brentq(f,float(l),float(u),xtol=1e-14)
        den = 10**11
        mid = round(root*den)
        low, high = Q(mid-1,den), Q(mid+1,den)
        left = sign_interval(blocks,path(low))
        right = sign_interval(blocks,path(high))
        require(max(direction*x for x in left)<0<min(direction*x for x in right),
                "bracket signs")
        print(name, f"({float(low):.11f}, {float(high):.11f})",
              "endpoint F", f"{float(left[0]):.6e}", f"{float(right[0]):.6e}")

if __name__ == "__main__":
    boxes()
    low = {label:Block(label) for label in LOW}
    summary(low)
    open_data(low["A1+"])
    secants(low)
    locate(low)
    print("PASS")
