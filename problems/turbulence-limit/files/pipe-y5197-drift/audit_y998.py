"""Optional Y998 column, budget and spectral diagnostics. dainuofei, CC BY 4.0.
Input: original Retau_1K.zip (Zenodo v1, same URL as sources.json).
Requires NumPy, SciPy and h5py. Do not substitute spectral sums for the profile.
"""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
from zipfile import ZipFile

import h5py
import numpy as np

from scipy.interpolate import CubicSpline, PchipInterpolator
from contextlib import redirect_stdout
from pipe import BASE, peak, ranges, read_profiles, required_drift


def from_viscous(y, D, re, interpolator):
    """Integrate the radial Laplacian twice from a no-slip wall."""
    node, weight = np.polynomial.legendre.leggauss(10)
    half = np.diff(y)/2
    s = (y[1:]+y[:-1])[:, None]/2 + half[:, None]*node
    integrand = weight*half[:, None]*(re-s)*interpolator(y, D)(s)
    a = np.cumsum((integrand*np.log1p(-s/re)).sum(axis=1))
    b = np.cumsum(integrand.sum(axis=1))
    return np.r_[0., a-np.log1p(-y[1:]/re)*b]


def budget(a, terms):
    u, v, w, k = terms
    for c in terms:
        np.testing.assert_allclose(a[:, 0], c[:, 0], atol=1e-13, rtol=0)
    # The printed header refers to k even in the individual component files.
    diff = abs((u+v+w)/2-k).max(axis=0)[[3, 5, 8]]
    print("RSTE max |trace/2 - k| (production, viscous, dissipation)", *diff)
    re = w[1, 2]/w[1, 1]
    y = w[:, 2]
    assert np.allclose(y, re*w[:, 1], rtol=1e-10, atol=1e-10)
    assert y[0] == 0 and y[-1] < re
    print("Re from y+/(1-r): RSTE %.7f RMS %.7f" % (re, a[1, 2]/a[1, 1]))
    # Use nodes through y+=60 for a manufactured no-slip control, which has
    # W'=0 at the axis. Its cylindrical Laplacian is exactly 1-3*y/Re.
    y0 = y[y < 60]
    control = y0**2/2-y0**3/(3*re)
    check = from_viscous(y0, 1-3*y0/re, re, CubicSpline)
    np.testing.assert_allclose(check, control, atol=1e-10, rtol=1e-12)
    print("manufactured radial test max_abs_diff=%.3g" % max(abs(check-control)))
    trial_y = a[:, 2]
    trial_re = trial_y[1]/a[1, 1]
    trial_rms = from_viscous(trial_y, w[:, 5], trial_re, CubicSpline)
    print("coordinate-only diagnostic in RMS y+: P=%.7f" % peak(trial_y, trial_rms)[2])
    mask = (y >= 5) & (y <= 40)
    with redirect_stdout(io.StringIO()):
        _, _, profiles = read_profiles()
    base = peak(a[:, 2], a[:, 5])[2]
    for it in (CubicSpline, PchipInterpolator):
        pred = from_viscous(y, w[:, 5], re, it)
        _, yp, trial, _ = peak(y, pred)
        err = max(abs(pred[mask]-a[mask, 5]))
        # Diagnostic only: translate the original Y998 band by the peak change.
        bands = ranges(profiles, 1)
        bands[7] += trial-base
        K = required_drift(bands, np.log, [(1, 2, 3, 4, 5), (7, 8, 9)])[0]
        print(it.__name__, "trial y+=%.7f P=%.7f max_row_diff=%.7f K=%.7f"
              % (yp, trial, err, K))


def audit(path):
    if path.stat().st_size != 25_993_623:
        raise ValueError("expected Zenodo v1 Retau_1K.zip")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != "fdb2747c23acba2018309f6a41353f801d7a7db18615f71662c1ad464a6a457f":
        raise ValueError("check ZIP hash")
    with ZipFile(io.BytesIO(raw)) as z:
        members = json.loads((BASE / "sources.json").read_text())["Y998"]["members"]
        for name, info in members.items():
            assert sha256(z.read(name)).hexdigest() == info["sha256"]
        a = np.loadtxt(z.open("PIPE_Re1K_RMS.dat"))
        buf = io.BytesIO(z.read("Pipe_Re1K_energy_spectra.h5"))
        terms = [np.loadtxt(z.open("PIPE_Re1K_RSTE_"+key+".dat"))
                 for key in ("urur", "utut", "uzuz", "k")]
    y = a[:, 2]
    mask = (y >= 5) & (y <= 40)
    print("Y998 diagnostic only. Direct profile, 3-point P=%.7f" % peak(y, a[:, 5])[2])
    relative = abs(a[mask, 6]/a[mask, 4]-1)
    print("urut vs utut: max relative difference %.8g" % max(relative))
    budget(a, terms)
    with h5py.File(buf, "r") as f:
        np.testing.assert_allclose(f["R"][...].ravel()[::-1], a[:, 0], rtol=0, atol=1e-13)
        ut = f["u_tau"][0, 0]
        print("Re_bulk, length, u_tau:", f["Reb"][0, 0], f["Lz"][0, 0], ut)
        for dim in ("kt", "kz"):
            modes = f[dim][...].ravel()
            dk = modes[1] - modes[0]
            np.testing.assert_allclose(modes, np.arange(len(modes))*dk, rtol=0, atol=1e-11)
            # Raw mode sums: no fitted multiplier, no doubling, no endpoint weights.
            zz = f["Ezz_"+dim][...][:, ::-1][:, mask]
            for first in (0, 1):
                q = zz[first:].sum(axis=0)*dk/ut**2
                print(dim, f"dk={dk:.6f} first={first} trial P={peak(y[mask], q)[2]:.7f}")
            # Check a common unknown factor within each direction. For every
            # radius, normalize by one other component and compare with profile.
            for code, col in (("rr", 3), ("tt", 4), ("rz", 7)):
                other = f[f"E{code}_{dim}"][...][:, ::-1][:, mask].sum(axis=0)
                trial = zz.sum(axis=0) * abs(a[mask, col]/other)
                err = max(abs(trial - a[mask, 5]))
                print(dim, code, "ratio P=%.7f max_abs_diff=%.7f" % (peak(y[mask], trial)[2], err))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zipfile", type=Path)
    audit(parser.parse_args().zipfile)
