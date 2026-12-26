"""Read the colour levels in KDR17, without tracing any level by hand.
The maps are measurements of plotted predictions, not additional observations.
dainuofei, CC BY 4.0. No source figure is distributed.
"""

import inputs
import numpy as np
import pymupdf
from modes import R
from scipy.spatial import cKDTree

NAMES = ("1S12", "2S16", "2S17", "2S25", "3S26")
# PDF page index, 0-based image positions (observed, default, dense, light),
# palette image position, level interval [μHz].
PANELS = {
    "1S12": (3, [0, 1, 2, 3], 12, 2),
    "2S16": (4, [0, 1, 5, 7], 11, 4),
    "2S17": (3, [4, 5, 6, 7], 13, 4),
    "2S25": (3, [8, 9, 10, 11], 14, 6),
}


def bitmap(doc, pg, index):
    xref = doc[pg].get_image_info(xrefs=True)[index]["xref"]
    pix = pymupdf.Pixmap(doc, xref)
    assert pix.n == 3
    return np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)


def projection(lon, lat):
    """Winkel Tripel normalized to [-π,π] by [-π/2,π/2]."""
    a = 2 / np.pi
    half = lon / 2
    ang = np.arccos(np.clip(np.cos(lat) * np.cos(half), -1, 1))
    factor = 1 / np.sinc(ang / np.pi)
    return (
        (a * lon + 2 * factor * np.cos(lat) * np.sin(half)) / (1 + a),
        0.5 * (lat + factor * np.sin(lat)),
    )


def coordinates(x, y):
    lon, lat = x.copy(), y.copy()
    for _ in range(7):
        u, v = projection(lon, lat)
        step = 1e-5
        a, b = projection(lon + step, lat)
        c, d = projection(lon, lat + step)
        det = (a - u) * (d - v) - (b - v) * (c - u)
        lon += step * ((x - u) * (d - v) - (y - v) * (c - u)) / det
        lat += step * ((y - v) * (a - u) - (x - u) * (b - v)) / det
    np.testing.assert_allclose(projection(lon, lat), (x, y), atol=1e-9)
    return np.rad2deg(lat), np.rad2deg(lon) + 180


def transitions(img, palette, spacing, compressed=False):
    """Use locations where consecutive valid colours straddle a known threshold.
    The middle colour boundary is zero. The saturated bins need no midpoint.
    """
    dist, code = cKDTree(palette).query(img)
    code = code.astype(float)
    code[dist > (12 if compressed else 0)] = np.nan
    xs, ys, values = [], [], []
    for vertical in [False, True]:
        m = code.T if vertical else code
        i, j = np.where(np.isfinite(m))
        # Across small composite-image gaps only. Do not wrap rows.
        k = np.flatnonzero(
            (abs(np.diff(m[i, j])) == 1)
            & (np.diff(i) == 0)
            & (np.diff(j) <= (6 if compressed else 1))
        )
        a, b = i[k], (j[k] + j[k + 1]) / 2
        xs.append(a if vertical else b)
        ys.append(b if vertical else a)
        values.append(
            ((m[i[k], j[k]] + m[i[k + 1], j[k + 1]]) / 2 - (len(palette) - 1) / 2) * spacing
        )
    x = (np.concatenate(xs) / (code.shape[1] - 1) - 0.5) * 2 * np.pi
    y = (0.5 - np.concatenate(ys) / (code.shape[0] - 1)) * np.pi
    lat, lon = coordinates(x, y)
    return lat, lon, np.concatenate(values)


def fit(img, pal, spacing, smax, compressed=False):
    lat, lon, v = transitions(img, pal, spacing, compressed)
    A = np.column_stack([inputs.basis(s, lat, lon) for s in range(2, smax + 1, 2)])
    c = np.linalg.lstsq(A, v, rcond=None)[0]
    if compressed:
        for _ in range(4):
            good = abs(A @ c - v) < 0.1 * spacing
            c = np.linalg.lstsq(A[good], v[good], rcond=None)[0]
    return c


def synthesize(coef, lat, lon):
    # Accumulate by s to keep peak memory small on the 1° check grid.
    return sum(inputs.basis(s, lat, lon) @ inputs.complex_coeff(coef, s) for s in range(13))


def register(supp, coef):
    """Test the effect of the SP12RTS constant on the default S2 density panel."""
    pal = bitmap(supp, 1, 9).reshape(-1, 3)
    img = bitmap(supp, 1, 4)
    lat, lon, z = transitions(img, pal, 1 / 6)
    raw = 100 * synthesize(coef, lat, lon)
    offset = 100 * coef[0] / np.sqrt(4 * np.pi)
    # S2 central panel, 0.3 times VS, units of percentage points.
    y = z / 0.3
    print("S2 centre, N, offset from file/levels, RMS with/without degree zero (% VS)")
    print(
        len(y),
        np.round(
            [
                offset,
                np.mean(y - raw) + offset,
                np.mean((raw - y) ** 2) ** 0.5,
                np.mean((raw - offset - y) ** 2) ** 0.5,
            ],
            6,
        ),
    )
    assert np.mean((raw - y) ** 2) ** 0.5 < 0.025


def read(root, q, coef):
    result = {}
    with pymupdf.open(root / "pmcsup.pdf") as doc:
        register(doc, coef)
        for name, (page, indices, j, spacing) in PANELS.items():
            pal = bitmap(doc, page, j).reshape(10, 3)
            smax = max(q.s[q.names == name])

            def extract(i, page=page, pal=pal, spacing=spacing, smax=smax):
                return fit(bitmap(doc, page, i), pal, spacing, smax)

            result[name] = np.stack([extract(i) for i in indices])
            if name == "2S16":
                # Fig. S5, +10 minus -10 divided by 20 for three R_LL settings.
                slopes = np.stack([(extract(i) - extract(i + 6)) / 20 for i in (2, 3, 4)])

    with pymupdf.open(root / "k.pdf") as doc:
        # Figure 2 in the main text is a composite raster with coastlines.
        images = doc[2].get_image_info(xrefs=True)
        j = next(i for i, p in enumerate(images) if p["width"] == 1672)
        img = bitmap(doc, 2, j)
        assert img.shape == (2528, 1672, 3)
        bands = [(0, 489), (669, 1159), (1358, 1846), (2038, 2528)]
        for i, (name, spacing) in enumerate([("2S16", 4), ("3S26", 8)]):
            j = next(j for j, p in enumerate(images) if p["height"] == 450 - i)
            pal = bitmap(doc, 2, j)[22::45, 18][::-1]
            cs = np.stack(
                [
                    fit(img[y:z, x:t], pal, spacing, max(q.s[q.names == name]), True)
                    for y, z in bands[2 * i : 2 * i + 2]
                    for x, t in ((0, 799), (874, 1672))
                ]
            )
            if i == 0:
                main_default = cs[1, :5].copy()
                err = abs(cs - result[name]).max(axis=1)
                print("2S16 Fig. 2 vs S5, max abs difference [obs default dense light], µHz", err)
                assert max(err) < 0.12
            else:
                result[name] = cs
    print("Map extraction: N, max observed error, max closure error [µHz]")
    for name, cs in result.items():
        truth = q.c[q.names == name]
        residual = max(abs(cs[0] - truth))
        closure = max(abs(cs[1] - (3.7 * cs[2] + 4.3 * cs[3]) / 8))
        print(name, len(truth), round(residual, 6), round(closure, 6))
        assert max(residual, closure) < (0.20 if name == "3S26" else 0.04)
    return result, slopes, main_default


def fields(coef, step=2, threshold=-0.1):
    db = inputs.grid(np.arange(-90 + step / 2, 90, step), np.arange(step / 2, 360, step))
    Q = np.vstack([db.project(s) for s in [2, 4, 6]])
    v = synthesize(coef, db.y, db.x)
    ll = v < threshold / 100
    sr = v > 0.005
    return Q @ (v * ll), Q @ (v * sr), Q @ v, Q @ ll, db.w @ ll, db.w @ sr


def integrated(q, name, lo, hi):
    return q.kw[q.names == name, 2] @ ((q.h > lo) & (q.h < hi))


def validate(root, q, models):
    coef = inputs.spline(models["SP12RTS..ES"])(R - 2850)
    maps, slopes, main_default = read(root, q, coef)
    print("KDR17 validation, relative L2 errors at s=2 and all available s. No amplitude fit.")
    for step, keep in [(2, True), (1, True), (2, False)]:
        a = coef.copy()
        if not keep:
            a[0] = 0
        ll, _, total, _, area, fast = fields(a, step)
        print("step, keep constant, LL area, SR area", step, keep, round(area, 6), round(fast, 6))
        for name, cs in maps.items():
            obs = cs[3] - cs[2]
            pred = 8 * integrated(q, name, 0, 391) * ll[: len(obs)]
            err = [
                np.linalg.norm((pred - obs)[:k]) / np.linalg.norm(obs[:k]) for k in [5, len(obs)]
            ]
            print(name, np.round(err, 6), "max abs µHz", round(max(abs(pred - obs)), 6))
            assert err[1] < 0.02 if keep else err[1] > 0.20
        # Empirical unit conversion checked against the maps only, not a flow law.
        H = q.H[q.names == "2S16"]
        for low, obs in zip((-4, 0.3, 4), slopes, strict=True):
            pred = H * 100 * ((low - 0.3) * ll + 0.3 * total)
            err = np.linalg.norm(pred - obs) / np.linalg.norm(obs)
            print("S5 topography", low, round(err, 6))
            if keep:
                assert err < 0.02
    return coef, maps, main_default
