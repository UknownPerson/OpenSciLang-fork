"""Row-by-row check of Scholz et al. (HESS 28, 2401-2419, 2024), Table 2 (p. 2406)
against Table 4 (p. 2410). Standard library + numpy only. Runs in well under a minute.

Data: Table 2 values copied from the PDF text layer of the published article
(https://doi.org/10.5194/hess-28-2401-2024, CC BY 4.0).
"""
import itertools
import math

import numpy as np

# crop, patch, position, NDVI 20 May, NDVI 31 May, NDVI 6 Jul, surface T 31 May (degC)
T2 = [
    ("Winter barley", 81, "West", 0.874, 0.182, 0.926, 20.57),
    ("Winter barley", 81, "East", 0.875, 0.180, 0.927, 20.43),
    ("Winter oats", 95, "East", 0.838, 0.208, 0.834, 27.25),
    ("Winter oats", 95, "West", 0.838, 0.213, 0.840, 27.85),
    ("Winter oats", 115, "West", 0.756, 0.278, 0.845, 23.70),
    ("Winter oats", 115, "East", 0.783, 0.281, 0.863, 25.12),
    ("Winter rye", 89, "West", 0.796, 0.263, 0.856, 22.39),
    ("Winter rye", 89, "East", 0.787, 0.206, 0.822, 24.95),
    ("Lupine", 90, "West", 0.185, 0.395, 0.710, 26.31),
    ("Lupine", 90, "East", 0.203, 0.391, 0.733, 24.96),
    ("Lupine", 110, "West", 0.090, 0.563, 0.635, 26.98),
    ("Lupine", 110, "East", 0.090, 0.567, 0.639, 26.76),
    ("Maize", 51, "West", -0.099, 0.654, 0.181, 35.44),
    ("Maize", 51, "East", -0.096, 0.638, 0.217, 35.29),
    ("Maize", 102, "West", -0.077, 0.714, 0.175, 37.88),
    ("Maize", 102, "East", -0.058, 0.728, 0.178, 38.03),
    ("Soy", 12, "West", -0.107, 0.748, 0.166, 34.87),
    ("Soy", 12, "East", -0.108, 0.723, 0.162, 34.44),
    ("Soy", 66, "West", -0.115, 0.730, 0.144, 35.09),
    ("Soy", 66, "East", -0.114, 0.661, 0.147, 34.39),
    ("Sunflower", 96, "West", -0.109, 0.816, 0.211, 33.76),
    ("Sunflower", 96, "East", -0.101, 0.827, 0.229, 34.70),
    ("Sunflower", 105, "West", 0.178, 0.610, 0.564, 29.79),
    ("Sunflower", 105, "East", 0.030, 0.696, 0.399, 34.53),
]
N20 = np.array([r[3] for r in T2])
N31 = np.array([r[4] for r in T2])
N07 = np.array([r[5] for r in T2])
TS = np.array([r[6] for r in T2])

# Table 4: r(variable, PC2 loading); columns: all depths, 0.3 m, 0.6 m, 0.9 m
T4 = {
    "T": (-0.853, -0.881, -0.909, -0.916),
    "N20": (0.836, 0.904, 0.837, 0.907),
    "N31": (0.899, 0.945, 0.944, 0.946),
    "N07": (-0.860, -0.898, -0.917, -0.913),
}
DEPTHS = ("all depths", "0.3 m", "0.6 m", "0.9 m")
HALF = 0.0005  # half unit in the last printed digit of Table 4


def interval(ra, rb):
    """Admissible r(a,b) given r(a,L)=ra, r(b,L)=rb (3x3 correlation matrix PSD)."""
    s = math.sqrt(max(0.0, (1 - ra * ra) * (1 - rb * rb)))
    return ra * rb - s, ra * rb + s


def loose_interval(ra, rb):
    """Widest admissible interval when each Table 4 value may be off by HALF."""
    lo, hi = 1.0, -1.0
    for da in (-HALF, 0, HALF):
        for db in (-HALF, 0, HALF):
            a, b = ra + da, rb + db
            l, h = interval(a, b)
            lo, hi = min(lo, l), max(hi, h)
    return lo, hi


def _half(x, y, idx, per_loc):
    """Enumerate drop patterns on locations idx with total drop <= 8.
    Returns {drop_sum: array of moment sums (w, wx, wy, wxx, wyy, wxy)}."""
    groups = {}

    def rec(j, dropped, m):
        if j == len(idx):
            groups.setdefault(dropped, []).append(m)
            return
        i = idx[j]
        for drop in range(0, min(per_loc, 8 - dropped) + 1):
            w = per_loc - drop
            rec(j + 1, dropped + drop,
                (m[0] + w, m[1] + w * x[i], m[2] + w * y[i],
                 m[3] + w * x[i] * x[i], m[4] + w * y[i] * y[i], m[5] + w * x[i] * y[i]))

    rec(0, 0, (0.0,) * 6)
    return {k: np.array(v) for k, v in groups.items()}


def r_range(x, y, single):
    """Exact min and max of Pearson r over every admissible sensor-exclusion set.
    all depths (single=False): 3 sensors per location, exactly 8 of 72 dropped -> 64.
    single depth (single=True): 1 sensor per location, 0..8 of 24 dropped.
    Moment sums are additive, so the two halves of 12 locations are combined."""
    x = x - x.mean()
    y = y - y.mean()
    per_loc = 1 if single else 3
    A = _half(x, y, list(range(12)), per_loc)
    B = _half(x, y, list(range(12, 24)), per_loc)
    lo, hi, count = 1.0, -1.0, 0
    for ka, ma in A.items():
        for kb, mb in B.items():
            if (single and ka + kb > 8) or (not single and ka + kb != 8):
                continue
            m = ma[:, None, :] + mb[None, :, :]
            sw, sx, sy, sxx, syy, sxy = (m[..., k] for k in range(6))
            cxy = sxy - sx * sy / sw
            r = cxy / np.sqrt((sxx - sx * sx / sw) * (syy - sy * sy / sw))
            lo, hi, count = min(lo, r.min()), max(hi, r.max()), count + r.size
    return lo, hi, count


_CACHE = {}


def r_range_cached(key, x, y, single):
    if (key, single) not in _CACHE:
        _CACHE[(key, single)] = r_range(x, y, single)
    return _CACHE[(key, single)]


def main():
    # --- Part A: row-by-row reading -------------------------------------
    print("Part A. Row-by-row (printed columns; 'swap' = 31 May <-> 6 Jul)")
    print(f"{'crop':14s}{'patch':>6s} {'pos':5s}{'20May':>8s}{'31May':>8s}{'6Jul':>8s}{'T31':>7s}"
          f"  swapped: peak date / max")
    winter = []
    for r in T2:
        crop, p, pos, a, b, c, t = r
        s31, s07 = c, b  # after swapping 31 May and 6 Jul
        vals = {"20 May": a, "31 May": s31, "6 Jul": s07}
        peak = max(vals, key=vals.get)
        print(f"{crop:14s}{p:>6d} {pos:5s}{a:8.3f}{b:8.3f}{c:8.3f}{t:7.2f}  {peak} / {vals[peak]:.3f}")
        if crop.startswith("Winter"):
            winter.append((crop, p, pos, a, s31, peak))
    n_peak31 = sum(1 for w in winter if w[5] == "31 May")
    print(f"\nWinter-cereal locations: {len(winter)}; peak on 31 May after swap: {n_peak31}")
    for w in winter:
        if w[5] != "31 May":
            print(f"  exception: {w[0]} {w[1]} {w[2]}: 20 May {w[3]:.3f} > 31 May(swapped) {w[4]:.3f}")
    # Printed columns, unweighted (24 locations, equal weight = all 72 sensors)
    print("\nPrinted-column correlations over 24 locations (equal weights):")
    names = {"T": TS, "N20": N20, "N31": N31, "N07": N07}
    for a, b in itertools.combinations(names, 2):
        print(f"  r({a},{b}) = {np.corrcoef(names[a], names[b])[0, 1]:+.3f}")
    # Thermal check: 31 May surface temperature vs crop group
    wmask = np.array([r[0].startswith("Winter") for r in T2])
    smask = np.array([r[0] in ("Maize", "Soy", "Sunflower") for r in T2])
    print(f"\n31 May surface T: winter cereals {TS[wmask].min():.2f}-{TS[wmask].max():.2f} degC; "
          f"maize/soy/sunflower {TS[smask].min():.2f}-{TS[smask].max():.2f} degC")

    # --- Part B: Gram-matrix (PSD) compatibility -------------------------
    # Sanity control: the PSD interval must contain r(a,b) for random data.
    rng = np.random.default_rng(0)
    viol = 0
    for _ in range(20000):
        X = rng.normal(size=(24, 3)) @ rng.normal(size=(3, 3))
        C = np.corrcoef(X.T)
        lo, hi = interval(C[0, 2], C[1, 2])
        viol += not (lo - 1e-12 <= C[0, 1] <= hi + 1e-12)
    print(f"\nPart B. Control (random 24x3 data, 20000 draws): PSD-interval violations = {viol}")

    # Sanity control for the enumeration: no exclusion reproduces equal weights.
    data = {"T": TS, "P20": N20, "P31": N31, "P07": N07}
    _, _, n_all = r_range_cached(("P20", "P31"), N20, N31, False)
    _, _, n_one = r_range_cached(("P20", "P31"), N20, N31, True)
    print(f"Exclusion sets enumerated: all depths {n_all}, single depth {n_one}")

    def check(assign, verbose):
        """assign maps Table 4 variable -> printed Table 2 column name."""
        bad = total = 0
        for a, b in itertools.combinations(assign, 2):
            pa, pb = assign[a], assign[b]
            for d, dname in enumerate(DEPTHS):
                rmin, rmax, _ = r_range_cached(tuple(sorted((pa, pb))), data[pa], data[pb], d > 0)
                lo, hi = loose_interval(T4[a][d], T4[b][d])
                gap = lo - rmax if rmax < lo else (rmin - hi if rmin > hi else 0.0)
                total += 1
                bad += gap > 0
                if verbose:
                    print(f"  {a+','+b:10s}{dname:>11s}   [{rmin:+.3f}, {rmax:+.3f}]"
                          f"        [{lo:+.3f}, {hi:+.3f}]{gap:8.3f}")
        return bad, total

    hdr = (f"  {'pair':10s}{'depth':>11s}{'r range over exclusions':>26s}"
           f"{'admissible (+-half-ULP)':>26s}{'gap':>8s}")
    for label, assign in (
        ("Printed Table 2 columns", {"T": "T", "N20": "P20", "N31": "P31", "N07": "P07"}),
        ("31 May and 6 Jul columns swapped", {"T": "T", "N20": "P20", "N31": "P07", "N07": "P31"}),
    ):
        print(f"\n{label}\n{hdr}")
        bad, total = check(assign, True)
        print(f"  incompatible tests: {bad} of {total}")

    print("\nAll permutations of the three NDVI columns (incompatible tests of 24):")
    for perm in itertools.permutations(("P20", "P31", "P07")):
        bad, total = check({"T": "T", "N20": perm[0], "N31": perm[1], "N07": perm[2]}, False)
        print(f"  Table 4 (20 May, 31 May, 6 Jul) <- printed {perm}: {bad} of {total}")

    # --- Part C: the two Table-4-compatible orders, row by row ------------
    # Preprint egusphere-2023-1115, Table 2 (PDF pp. 20-21), single NDVI column
    # captioned "both taken on May 31, 2021"; same row order as T2 above.
    PRE = np.array([0.93, 0.93, 0.83, 0.85, 0.88, 0.84, 0.85, 0.82, 0.71, 0.72, 0.73, 0.65,
                    0.20, 0.27, 0.19, 0.18, 0.18, 0.16, 0.15, 0.15, 0.20, 0.20, 0.65, 0.34])
    print("\nPart C. Preprint 31 May NDVI vs each printed column (24 locations)")
    for name, col in (("printed 20 May", N20), ("printed 31 May", N31), ("printed 6 Jul", N07)):
        print(f"  {name}: r = {np.corrcoef(PRE, col)[0, 1]:+.4f}, MAE = {np.abs(PRE - col).mean():.4f}, "
              f"max |diff| = {np.abs(PRE - col).max():.3f}")
    summer = [i for i, r in enumerate(T2) if r[0] in ("Maize", "Soy", "Sunflower")]
    win = [i for i, r in enumerate(T2) if r[0].startswith("Winter")]
    for label, (d20, d31, d07) in (("swap 31 May<->6 Jul", (N20, N07, N31)),
                                   ("3-cycle", (N07, N20, N31))):
        mono = sum(d20[i] < d31[i] < d07[i] for i in summer)
        peak = sum(d31[i] > d20[i] and d31[i] > d07[i] for i in win)
        print(f"  {label}: summer crops monotonic {mono}/12; winter cereals peak on 31 May {peak}/8")
    print(f"  preprint itself: winter cereals with preprint 31 May > printed 20 May: "
          f"{sum(PRE[i] > N20[i] for i in win)}/8")

    # --- Part D: joint compatibility (all four variables at once) ----------
    # The 5x5 matrix [[R, c], [c', 1]] is PSD iff q = c' R^-1 c <= 1, where R is the
    # 4x4 correlation matrix of (T, P20, P31, P07) for one exclusion set and c holds
    # the Table 4 values in that column order. Report min q over all exclusion sets.
    print("\nPart D. Joint test: min over exclusion sets of q = c' R^-1 c (compatible iff <= 1)")
    X = np.column_stack([TS, N20, N31, N07])
    X = X - X.mean(axis=0)
    pairs = [(k, l) for k in range(4) for l in range(k, 4)]
    V = np.column_stack([np.ones(24), X] + [X[:, k] * X[:, l] for k, l in pairs])
    # perm[i] = Table 4 variable carried by printed column i (P20, P31, P07)
    perms = list(itertools.permutations(("N20", "N31", "N07")))

    def cvec(perm, d):
        return np.array([T4["T"][d]] + [T4[v][d] for v in perm])

    def half(idx, per_loc):
        groups = {}

        def rec(j, dropped, m):
            if j == len(idx):
                groups.setdefault(dropped, []).append(m)
                return
            for drop in range(0, min(per_loc, 8 - dropped) + 1):
                rec(j + 1, dropped + drop, m + (per_loc - drop) * V[idx[j]])
        rec(0, 0, np.zeros(V.shape[1]))
        return {k: np.array(v) for k, v in groups.items()}

    for single, dlist in ((False, (0,)), (True, (1, 2, 3))):
        per_loc = 1 if single else 3
        A, B = half(list(range(12)), per_loc), half(list(range(12, 24)), per_loc)
        C = np.array([[cvec(p, d) for d in dlist] for p in perms])  # (6, nd, 4)
        best = np.full(C.shape[:2], np.inf)
        for ka, ma in A.items():
            for kb, mb in B.items():
                if (single and ka + kb > 8) or (not single and ka + kb != 8):
                    continue
                step = max(1, 100000 // len(mb))
                for s in range(0, len(ma), step):
                    m = (ma[s:s + step, None, :] + mb[None, :, :]).reshape(-1, V.shape[1])
                    w, mu = m[:, :1], m[:, 1:5] / m[:, :1]
                    S = np.empty((len(m), 4, 4))
                    for t, (k, l) in enumerate(pairs):
                        S[:, k, l] = S[:, l, k] = m[:, 5 + t] / w[:, 0] - mu[:, k] * mu[:, l]
                    sd = np.sqrt(np.einsum("nii->ni", S))
                    Rinv = np.linalg.inv(S / sd[:, :, None] / sd[:, None, :])
                    q = np.einsum("pdi,nij,pdj->npd", C, Rinv, C)
                    best = np.minimum(best, q.min(axis=0))
        for i, p in enumerate(perms):
            for j, d in enumerate(dlist):
                tag = "<- printed (P20,P31,P07) carry " + ",".join(p)
                print(f"  {DEPTHS[d]:>10s} {tag}: min q = {best[i, j]:.4f}")
    # Equal weights (no exclusion), 0.6 m, 3-cycle: the reviewer's example
    R = np.corrcoef(X.T)
    c = cvec(("N31", "N07", "N20"), 2)
    print(f"  24 locations, 0.6 m, 3-cycle: q = {c @ np.linalg.solve(R, c):.6f}")
    c = cvec(("N20", "N07", "N31"), 2)
    print(f"  24 locations, 0.6 m, swap:    q = {c @ np.linalg.solve(R, c):.6f}")


if __name__ == "__main__":
    main()
