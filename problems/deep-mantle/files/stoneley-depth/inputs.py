"""Public sources for the Stoneley experiment. dainuofei, CC BY 4.0.

The inputs are not part of this record. See README for attribution and usage.
Files are read locally and are never executed. Archives are not unpacked.
"""

import hashlib
from tarfile import open as tar_open
from types import SimpleNamespace
from urllib.request import urlopen
from zipfile import ZipFile

import h5py
import numpy as np
from modes import CMB, SEEDS, R
from scipy.interpolate import CubicSpline
from scipy.special import sph_harm_y

OX = "https://users.ox.ac.uk/~univ4152/files/"
EMC = "https://data.earthscope.org/archive/seismology/products/emc/"
UCSD = "https://igpppublic.ucsd.edu/~gabi/ftp/crust5/"
TX = "TX2011_percent.r0.0-n4c.nc"
FILES = {
    "cst-coef.dat": (
        OX + "cst-coef.dat",
        "c2fe12667265fd4fe36e9af82d527c3ca22293ea1fa600b72e4bdbd8a4a9dafa",
    ),
    "modes_obs_latlon.zip": (
        OX + "modes_obs_latlon.zip",
        "f01a214a15cdc0f73bbbe49cc72748a8771e69507e7d59b7cc51c9051f7fbad6",
    ),
    "SP12RTS_plotting.tar.gz": (
        OX + "SP12RTS_plotting.tar.gz",
        "fbfcbc67ac1ec934eacfff222aba627c79523d768167f9096cf909d17dcb435a",
    ),
    "SP12RTS.5x5.zip": (
        OX + "SP12RTS.5x5.zip",
        "1dbdc25bc47d9cf40ff541df545741569a9d298a00889c4efdb2103619fd64f7",
    ),
    "PREM_1s.csv": (
        EMC + "data/PREM/PREM_1s.csv",
        "71e5d8883e5ee0529c7d8f02c8e68d12c350e993bdbd106a3697c64fa3bf9faa",
    ),
    TX: (EMC + "netcdf/" + TX, "25acb7c43040867cf1a6c71f4e645aa029494227d268a225e15541c5f8b69da8"),
    "CNelevatio.txt": (
        UCSD + "CNelevatio.txt",
        "bd21811cd1e2355ffef90e18460859cdd2023c03bea531bf92cb824076b7b46a",
    ),
    "CNtype.txt": (
        UCSD + "CNtype.txt",
        "f41a18b251520a4fc6e1e28a44dcb23c9a494313749e00599847e06502603fdd",
    ),
    "CNtype_key.txt": (
        UCSD + "CNtype_key.txt",
        "73984e89cfbaa83b30e8ed288c6008341e176c9459c6a1c5bf8acea85fec7ae6",
    ),
}
PDFS = {
    "k.pdf": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC5440685.1/PMC5440685.1.pdf",
        "d40eef84fc86b38f064999ef59b36e24ac2b4f18c803df1154e2aae6f3eb1ec9",
    ),
    "k13.pdf": (
        OX + "koelemeijer_etal_2013_stoneley.pdf",
        "26662a32c8014b78778d04b93f097d0fded5444607b41173af8d9c2e70901c06",
    ),
    "pmcsup.pdf": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC5440685.1/ncomms15241-s1.pdf",
        "49de83984c19a92a862e21571af5ceb1863d64940db13d10563db48e8d46aaa6",
    ),
}
RICHARDS = {
    "richsup.pdf": (
        "https://ars.els-cdn.com/content/image/1-s2.0-S0012821X22006008-mmc1.pdf",
        "d8de3d65f84d3032ee4dadcd26ea0a28cf7d94bc5e62f0150e319f7170625709",
    ),
}


def prepare(root, fetch=False, pdf=False, richards=False):
    if fetch:
        root.mkdir(parents=True, exist_ok=True)
    sources = FILES | (PDFS if pdf else {}) | (RICHARDS if richards else {})
    for name, (url, digest) in sources.items():
        path = root / name
        if not path.exists():
            if name in RICHARDS:
                raise FileNotFoundError(f"Save the optional {url} as {path} first (README)")
            if not fetch:
                raise FileNotFoundError(f"Need {url} saved as {path}, or use --fetch")
            print("GET", url, flush=True)
            with urlopen(url, timeout=120) as f:
                contents = f.read(50_000_000)
            if hashlib.sha256(contents).hexdigest() != digest:
                raise ValueError(f"Unexpected response for {name}. Verify version before use.")
            with path.open("xb") as f:
                f.write(contents)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected checksum for {name}. Verify version before use.")


def basis(s, lat, lon):
    """Columns for the real field in the authors' positive-order complex convention."""
    a = sph_harm_y(s, np.arange(s + 1)[:, None], np.deg2rad(90.0 - lat), np.deg2rad(lon))
    pairs = np.stack([2 * a[1:].real, -2 * a[1:].imag], axis=1)
    return np.vstack((a[0].real, pairs.reshape(2 * s, len(lat)))).T


def observations(root):
    rows = iter((root / "cst-coef.dat").read_text().splitlines()[5:])
    raw = {}
    for row in rows:
        x = row.split()
        if not x:
            continue
        if len(x) == 2:
            n, ell = map(int, x)
            key = f"{n}S{ell}"
            assert key not in raw
            raw[key] = {}
            continue
        s = 2 + 2 * len(raw[key])
        c, e = np.array([x, next(rows).split()], float)
        assert len(c) == 2 * s + 1 and np.isfinite(c).all() and (e > 0).all()
        raw[key][s] = c, e
    assert len(raw) == 34
    modes = {k: raw[k] for k in SEEDS}
    assert [max(d) for d in modes.values()] == [6, 4, 4, 6, 10, 6, 2, 6, 4]
    return modes


def check_maps(root, modes):
    """Synthesize the entire reported even-degree series, test the sign, then refit."""
    print("Mode, smax, N, map RMS, max abs, max coefficient difference, wrong-sign RMS [µHz]")

    def rms(x):
        return np.mean(x**2) ** 0.5

    with ZipFile(root / "modes_obs_latlon.zip") as z:
        for k, d in modes.items():
            n, ell = map(int, k.split("S"))
            with z.open(f"modes_obs_latlon/cst_{n:02d}s{ell:02d}_lm-{max(d)}_latlon.dat") as f:
                lat, lon, actual = np.loadtxt(f).T
            A = np.column_stack([basis(s, lat, lon) for s in d])
            coeff = np.concatenate([c for c, e in d.values()])
            residual = A @ coeff - actual
            reverse = np.linalg.lstsq(A, actual, rcond=None)[0]
            bad = np.concatenate([c * np.array([1] + [1, -1] * s) for s, (c, e) in d.items()])
            tests = [
                rms(residual),
                max(abs(residual)),
                max(abs(reverse - coeff)),
                rms(A @ bad - actual),
            ]
            print(k, max(d), len(coeff), np.round(tests, 6))
            assert len(lat) == 2701 and tests[0] < 0.01 and tests[2] < 0.0051 and tests[-1] > 4


def grid(lat, lon):
    """Area-weighted cells with polar caps, cyclic in longitude, monopole removed."""
    xx, yy = np.meshgrid(lon, lat)
    lat_b = np.r_[-90, (lat[1:] + lat[:-1]) / 2, 90]
    w = np.repeat(np.diff(np.sin(np.deg2rad(lat_b))), len(lon)) / (2 * len(lon))
    x, y = xx.ravel(), yy.ravel()

    def project(s):
        a = basis(s, y, x) * np.array([1.0] + [0.5, 0.5] * s)
        return 4 * np.pi * (a - w @ a).T * w

    return SimpleNamespace(w=w, x=x, y=y, project=project)


def tx2011(root):
    with h5py.File(root / TX, "r") as f:
        lat, lon, z = [f[a][:].astype(float) for a in ("latitude", "longitude", "depth")]
        vs = f["dvs"][:].astype(float).reshape(len(z), -1) / 100
    assert vs.shape == (100, 16020) and np.max(abs(vs)) < 0.1
    # Identify repeated slabs rather than smoothing across the 1-km transitions.
    i = np.r_[0, np.flatnonzero(np.any(np.diff(vs, axis=0) != 0, axis=1)) + 1]
    assert np.all(z[i[1:]] - z[i[1:] - 1] == 1)
    db = grid(lat, lon)
    db.edges = z[i[1:]] - 0.5
    assert np.array_equal(db.edges[-2:], [2500.5, 2650.5])
    db.vs = vs[i]
    return db


def tomographies(root):
    out = {}
    with tar_open(root / "SP12RTS_plotting.tar.gz", "r:gz") as ta:
        for model in ["SP12RTS..ES", "SP12RTS..EP", "S20RTS", "S40RTS"]:
            with ta.extractfile("SP12RTS_plotting/" + model + ".sph") as f:
                data = f.read().decode("ascii").splitlines()
            lmax = int(data[0].split()[0])
            a = (
                np.array(" ".join(data[1:]).split(), float)
                .reshape(21, (lmax + 1) ** 2)[::-1]
                .copy()
            )
            # Retain the monopole for masking, remove it only for the gridded comparison.
            out[model] = a
    return out


def spline(a):
    # Model coordinates and endpoint rule: splhsetup, getfdp and rspln in Oxford archive.
    x = np.array(
        [
            -1.0,
            -0.78631,
            -0.59207,
            -0.41550,
            -0.25499,
            -0.10909,
            0.02353,
            0.14409,
            0.25367,
            0.35329,
            0.44384,
            0.52615,
            0.60097,
            0.66899,
            0.73081,
            0.78701,
            0.83810,
            0.88454,
            0.92675,
            0.96512,
            1.0,
        ]
    )
    r = CMB + (1 + x) / 2 * (6346.619 - CMB)
    d = np.gradient(a, r, axis=0, edge_order=2)
    return CubicSpline(r, a, bc_type=((1, d[0]), (1, d[-1])))


def complex_coeff(a, s):
    return a[..., s**2 : (s + 1) ** 2] * np.array([1.0] + [0.5, -0.5] * s)


def check_tomography(root, models):
    print("SP12RTS synthesis RMS [percentage points] for depths 25 1000 2500 2700 2891 km")
    matrix = None
    with ZipFile(root / "SP12RTS.5x5.zip") as z:
        for k in ("SP12RTS..ES", "SP12RTS..EP"):
            coef = models[k].copy()
            coef[:, 0] = 0
            p = spline(coef)
            checks = []
            for depth in [25, 1000, 2500, 2700, 2891]:
                with z.open(f"slices.unfrm.5/{k}.{depth:04d}.unfrm.5.latlon.dat") as f:
                    lat, lon, val = np.loadtxt(f).T
                if matrix is None:
                    matrix = np.column_stack(
                        [basis(s, lat, lon) * np.array([1.0] + [0.5, -0.5] * s) for s in range(13)]
                    )
                pred = 100 * (matrix @ p(R - depth))
                checks.append(np.sqrt(np.mean((pred - val) ** 2)))
            print(k, np.round(checks, 7))
            assert max(checks) < 0.008 and max(checks[2:]) < 0.00011


def crust(root):
    """CRUST5.1 geometry only. Use bathymetry, not the nominal water column."""
    ht = np.loadtxt(root / "CNelevatio.txt", skiprows=1)[:, 1:][::-1].ravel() / 1000
    code = np.loadtxt(root / "CNtype.txt", skiprows=1, dtype=str)[:, 1:][::-1].ravel()
    lines = (root / "CNtype_key.txt").read_text(encoding="latin1").splitlines()
    thickness = {
        lines[i].split()[0]: np.array(lines[i + 4].split()[:7], float)
        for i in range(5, len(lines), 5)
    }
    thick = np.vstack([thickness[c] for c in code])
    water = np.where(ht < 0, -ht, thick[:, 1])
    top = np.maximum(ht, 0)
    rock = top - water
    moho = rock - (thick.sum(1) - thick[:, 1])
    mid = rock + (moho - rock) * 12 / 21.4
    Q = grid(np.arange(-87.5, 90, 5), np.arange(-177.5, 180, 5)).project(2)
    return np.stack([Q @ h for h in (top, rock, mid, moho)])
