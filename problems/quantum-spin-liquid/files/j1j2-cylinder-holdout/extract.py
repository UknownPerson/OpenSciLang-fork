"""Read plotted vector coordinates from arXiv:2309.13630v3, not from a data table.
This parser is deliberately specific to this PDF. See methods.md for provenance.
Original script by dainuofei, CC BY 4.0. No third-party figures are bundled.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import subprocess
import tarfile
import xml.etree.ElementTree as ET

import numpy as np
from pypdf import PdfReader


PDF_SHA = "9f7884e40176cfc9347b5ea06106efa5036f9641329ebce87bd6229bfe5545e9"
SRC_SHA = "8fbc7fc95007462ab69fe5e24e3028487dd2cd916f029abd3805014559b9f6ed"
L = np.arange(6, 15, 2)
# Page, inner form, power on the horizontal axis, figure name in the source.
PLOTS = [(3, 3, 1, "MPS_SU2_crossing_L1"),
         (3, 4, 2, "MPS_SU2_crossing_L2"),
         (10, 4, 1, "MPS_SU2_crossing1"),
         (10, 5, 2, "MPS_SU2_crossing2"),
         (3, 5, 1, "MPS_SU2_crossing_Delta")]
WINDOWS = {"all4": slice(None), "low3": slice(3), "high3": slice(1, 4),
           "low2": slice(2)}  # order by increasing truncation error, not D


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check(x, y, tol, label):
    require(np.allclose(x, y, rtol=0, atol=tol), f"{label}: {x} vs {y}")


def verified(path, digest):
    data = Path(path).read_bytes()
    require(sha256(data).hexdigest() == digest, "Expected exact arXiv v3 file (see methods.md)")
    return BytesIO(data)


def drawing(pdf, page, inner):
    outer, = pdf.pages[page - 1]["/Resources"]["/XObject"].values()
    form = outer.get_object()["/Resources"]["/XObject"][f"/Im{inner}"]
    require(form["/Subtype"] == "/Form", "Expected vector form")
    return form.get_data().decode("latin1")


def calibrate(s, factor=1.0, endpoints=False):
    # These tick labels use a font whose period is coded as ':' and minus as NUL.
    axes = ([], [])
    pattern = r"([\d.]+) ([\d.]+) m\n([\d.]+) ([\d.]+) l\n\nB\n1 w\nBT\n(.*?)ET"
    for x, y, u, v, label in re.findall(pattern, s, re.S):
        is_y = x != u
        check([float(x)-float(u), float(y)-float(v)],
              [3.5, 0] if is_y else [0, 3.5], 2e-6, "tick shape")
        text = "".join(re.findall(r"\(([^)]+)\) Tj", label))
        value = float(text.replace(":", ".").replace("\x00", "-"))
        axes[int(is_y)].append((float(y if is_y else x), value if is_y else factor * value))
    maps = []
    for ticks in axes:
        pixels, values = np.asarray(ticks).T
        require(len(ticks) >= 3 and np.all(np.diff(values) > 0), "missing/reversed ticks")
        idx = [0, -1] if endpoints else slice(None)
        a, b = np.polyfit(pixels[idx], values[idx], 1)
        check((a * pixels + b - values) / a, 0, 2e-6, "axis residual in plot units")
        maps.append((a, b))
    scale, shift = np.asarray(maps).T
    return lambda points: np.asarray(points) * scale + shift


def markers(s, xy, count, types):
    # One saved graphics state per series. Repeated cm translations are cumulative.
    result = []
    for m in range(types):
        pat = rf"1 0 0 1 ([-\d.]+) ([-\d.]+) cm /M{m} Do\n"
        blocks = re.findall(r"\nq\n((?:1 0 0 1 [^\n]+\n)+)Q", s)
        block, = [b for b in blocks if f"/M{m} Do" in b]
        delta = np.asarray(re.findall(pat, block), float)
        require(delta.shape == (count, 2) and block.count(" cm ") == count,
                "unexpected marker count")
        result.append(xy(delta.cumsum(axis=0)))
    return np.array(result)


def dashed(s, xy, count):
    # Only use dashed paths to check our fits. Never include the paths as observations.
    paths = []
    for block in s.split("] 0 d\n")[1:1+count]:
        data = re.findall(r"([-\d.]+) ([-\d.]+) [ml]\n", block.split("\nS")[0])
        path = xy(np.asarray(data, float))
        require(len(path) > 5, "short reference line")
        check(path[0, 0], 0, 2e-9, "dashed line origin")
        paths.append(path[0, 1])
    require(len(paths) == count, "reference line count")
    return np.array(paths)


def crossings(s, p, delta=False, endpoints=False):
    xy = calibrate(s, endpoints=endpoints)
    n = 1 if delta else 2
    data = markers(s, xy, len(L), n).transpose(1, 0, 2)
    check(data[:, :, 0], (L.astype(float)**(-p))[:, None], 1e-9, "panel size mapping")
    # Error stems are separate stroked paths, invisible in places under the marker.
    stems = []
    for x, y, u, v in re.findall(r"([\d.]+) ([\d.]+) m\n([\d.]+) ([\d.]+) l\n\nS", s):
        if x == u and 0 < float(v) - float(y) < 30:
            stems.append(xy([[float(x), float(y)], [float(u), float(v)]]))
    stems = np.array(stems[:n*len(L)]).reshape(n, len(L), 2, 2).transpose(1, 0, 2, 3)
    check(stems.mean(axis=2), data, 1e-9, "stem vs marker center")
    return data[:, :, 1], (stems[:, :, 1, 1] - stems[:, :, 0, 1]) / 2


def spectrum(s, width, sector, endpoints=False):
    labels = re.findall(r"\(=([\d.]+)\).*?\(S=(\d)\)", s)
    require(len(labels) == 2 and [int(m) for _, m in labels] == [sector, 0]
            and labels[0][0] == labels[1][0], "g or sector legend mismatch")
    xy = calibrate(s, factor=1e-5 if width == 12 else 1., endpoints=endpoints)
    z = markers(s, xy, 4, 2)
    require(np.all(np.diff(z[:, :, 0], axis=1) < 0) and np.all(z[:, :, 0] > 0),
            "unexpected truncation errors")
    return float(labels[0][0]), z[:, ::-1], dashed(s, xy, 2)


def refit(z, window):
    # The two sectors generally have very different truncation errors.
    # Fit each sector separately before taking E_S - E_excited-singlet.
    return np.array([np.polyfit(*series[window].T, 1)[1] for series in z])


def secant(g, F):
    (a, b), (fa, fb) = g, F
    require(b > a and abs(fb-fa) > 1e-12, "undefined secant")
    return a - (b-a)*fa/(fb-fa), fa*fb <= 0


def load(pdf_path, details=False, source=None):
    pdf = PdfReader(verified(pdf_path, PDF_SHA))
    require(len(pdf.pages) == 12, "expected 12 pages")
    streams, plots, sensitivity = {}, [], []
    for page, form, p, key in PLOTS:
        s = streams[key] = drawing(pdf, page, form)
        y, h = crossings(s, p, key.endswith("Delta"))
        y2, h2 = crossings(s, p, key.endswith("Delta"), True)
        sensitivity.extend([np.max(abs(y-y2)), np.max(abs(h-h2))])
        if p == 1:
            check(np.polyfit(1/L, y, 1)[1], dashed(s, calibrate(s), y.shape[1]),
                  2e-9, "plotted zero-size-variable intercept")
        plots.append((y, h))
    (a, ha), (b, hb) = plots[:2]
    for y, h in plots[2:4]:
        check(y, b, 2e-9, "supplement vs 2b")
        check(h, hb, 2e-9, "supplement bar vs 2b")
    check(plots[4][0].ravel(), a[:, 1]-a[:, 0], 2e-9, "2c difference")
    check(plots[4][1].ravel(), ha.sum(1), 2e-9, "2c half-height sum")
    check(a[2], [.4288, .5071], .00005, "Fig. 3 labels (central values only)")
    print("[1] Vector audit. Four paired panels and Fig. 2c. Sectors in order Q,T.")
    print(f"  Max change using only endpoint ticks: {max(sensitivity):.3g}")
    for i, j in zip(*np.where((abs(b-a) > 2e-9) | (abs(hb-ha) > 2e-9))):
        print(f"  2b - 2a at L={L[i]} {'QT'[j]}: center {b[i,j]-a[i,j]:+.8f}, "
              f"half-height {hb[i,j]-ha[i,j]:+.8f}")
    if details:
        for k, (y, h) in zip(PLOTS, plots):
            print(k[-1], "local readout, columns L, centers, half-heights")
            print(np.column_stack((L, y, h)))
    print("[2] Supplement Fig. 5. F(g) in J1 units, * = secant outside the sampled pair.")
    print("  L channel g_lo g_hi F_lo(all4) F_hi(all4)  roots: all4 low3 high3 low2")
    changes = {name: a.copy() for name in WINDOWS}
    line_err, roots_err, raw_diff = [], [], []
    panel = 12
    for i in [3, 4]:
        for j, spin in enumerate([2, 1]):
            gs, data, alt = [], [], []
            for col in [1, 2]:
                key = f"demo_crossing_extro{L[i]}_{j+1}{col}"
                s = streams[key] = drawing(pdf, 12, panel)
                g, z, origin = spectrum(s, L[i], spin)
                alt.append(spectrum(s, L[i], spin, True)[1])
                gs.append(g)
                data.append(z)
                raw_diff.append(origin[0]-origin[1])
                line_err.extend(abs(refit(z, slice(None))-origin))
                if details:
                    print(f"  SM5{chr(97+panel-12)} g={g}; [truncation error, total E] "
                          f"for S={spin}, then excited S=0\n{z}")
                panel += 1
            shown = []
            for name, sel in WINDOWS.items():
                def gaps(pair):
                    return [u-v for u, v in (refit(z, sel) for z in pair)]
                F = gaps(data)
                root, inside = secant(gs, F)
                if name == "all4":
                    prefix = f"  {L[i]} {'QT'[j]} {gs[0]:.2f} {gs[1]:.2f} {F[0]:+.8f} {F[1]:+.8f}"
                roots_err.append(abs(root-secant(gs, gaps(alt))[0]))
                changes[name][i, j] = root
                shown.append(f"{root:.8f}" + ("" if inside else "*"))
                if details:
                    print(f"  {name} F endpoints {F[0]:+.9f} {F[1]:+.9f}")
            print(prefix, *shown)
    print(f"  Max |OLS - dashed intercept|: {max(line_err):.3g} J1. "
          f"Max change of roots with endpoint ticks: {max(roots_err):.3g}")
    require(max(line_err) < 1e-8 and max(roots_err) < 1e-7, "unstable vector reconstruction")
    if source:
        poppler_audit(source, streams, plots, raw_diff)
    return a, ha, b, hb, changes


def poppler_audit(source, streams, plots, raw_diff):
    """Optional other rendering path. Use SVG bar midpoints and dash starts, no /M codes."""
    errs, ferrs = [], []
    with tarfile.open(fileobj=verified(source, SRC_SHA), mode="r:gz") as archive:
        for i, (key, original) in enumerate(streams.items()):
            data = archive.extractfile(key+".pdf").read()
            raw = PdfReader(BytesIO(data)).pages[0].get_contents().get_data()
            require(raw == original.encode("latin1"), "source and article differ")
            if i == 4:
                continue  # difference panel has an extra error bar at 1/L=0
            svg = subprocess.run(["pdftocairo", "-svg", "-", "-"], input=data,
                                 stdout=subprocess.PIPE, check=True).stdout
            ticks, bars, dash = [], [], []
            for path in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}path"):
                if path.get("stroke") is None:
                    continue
                nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d*)?", path.get("d"))]
                x, y, u, v = nums[:4]
                if path.get("stroke-width") == "0.8" and x != u:
                    ticks.append(y)
                if (path.get("stroke") == "rgb(100%, 0%, 0%)" and path.get("fill") == "none"
                        and len(nums) == 4 and x == u):
                    bars.append((y+v)/2)
                if path.get("stroke-dasharray"):
                    dash.append(y)
            span = ticks[-1]-ticks[0]
            if i < 4:
                mid = .35 + (np.array(bars)-ticks[0])*.20/span
                errs.extend(abs(mid-plots[i][0].T.ravel()))
            else:
                step = .5 if "extro14" in key else .2
                F = (dash[0]-dash[1])*step*(len(ticks)-1)/span
                ferrs.append(abs(F - raw_diff[i-5]))
    print(f"  Source/Poppler: max |dg| {max(errs):.3g}, max |dF| {max(ferrs):.3g} J1")
    require(len(errs) == 40 and len(ferrs) == 8 and max(errs) < 5e-6
            and max(ferrs) < 5e-5, "check Poppler version / SVG dialect")
