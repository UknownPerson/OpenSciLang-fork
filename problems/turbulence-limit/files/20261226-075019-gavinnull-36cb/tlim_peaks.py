"""Near-wall peak of <u_z'u_z'>+ in Rome pipe DNS (stat_new / stat_2025) and
two-law extrapolation test.  Usage (numpy, scipy; run in this order):

  python -E -P tlim_peaks.py DATA_DIR OUT_DIR stage1   # B-E peaks, fit, save F/G predictions
  python -E -P tlim_peaks.py DATA_DIR OUT_DIR stage2   # F, G peaks, errors vs saved predictions
  python -E -P tlim_peaks.py DATA_DIR OUT_DIR synth    # noise-free synthetic controls
  python -E -P tlim_peaks.py DATA_DIR OUT_DIR gap3     # C vs C-FY / C-L / C-LL
  python -E -P tlim_peaks.py DATA_DIR OUT_DIR flowprop # compare with database flowprop_2025.dat

DATA_DIR holds files downloaded from https://newton.dma.uniroma1.it/pipe/
with '/' in the path replaced by '__'.  Column 1 = y+, column 4 = axial
variance <u_z'u_z'>/u_tau^2 (a variance, not an rms).
"""
import hashlib
import json
import os
import sys

import numpy as np
from scipy.interpolate import CubicSpline

# Re_tau = u_tau R / nu from the case table of the database page (R = radius)
CASES = {
    "B": ("stat_new__Pipe_profiles_Retau500.dat", 495.6),
    "C": ("stat_new__Pipe_profiles_Retau1140.dat", 1132.2),
    "D": ("stat_new__Pipe_profiles_Retau2000.dat", 1972.0),
    "E": ("stat_new__Pipe_profiles_Retau3000.dat", 3026.8),
    "F": ("stat_new__Pipe_profiles_Retau6000.dat", 6006.4),
    "G": ("stat_new__Pipe_profiles_Retau12000.dat", 12054.5),
    "C-FY": ("stat_2025__Retau1140_FY__Pipe_profile_Retau1140_FY.dat", 1132.2),
    "C-L": ("stat_2025__Retau1140_L__Pipe_profile_Retau1140_L.dat", 1132.3),
    "C-LL": ("stat_2025__Retau1140_LL__Pipe_profile_Retau1140_LL.dat", 1131.0),
}
FIT_CASES = ["B", "C", "D", "E"]
HOLD_CASES = ["F", "G"]
WIN = (5.0, 40.0)


def load(data_dir, case):
    fn, _ = CASES[case]
    path = os.path.join(data_dir, fn)
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    hdr_re = None
    rows = []
    for line in raw.decode("latin-1").splitlines():
        s = line.strip()
        if not s:
            continue
        if s[0] in "%#":
            if "Friction Reynolds number" in s:
                hdr_re = float(s.split("=")[1].split()[0])
            elif "Re_tau = u_tau R/nu =" in s:
                hdr_re = float(s.split("Re_tau = u_tau R/nu =")[1].split()[0])
            continue
        rows.append([float(v) for v in s.split()])
    a = np.array(rows)
    return a, sha, hdr_re


def quad_vertex(x3, f3):
    """Exact parabola through three points; returns vertex (x*, f*)."""
    x0 = x3[1]
    c2, c1, c0 = np.polyfit(x3 - x0, f3, 2)
    xs = -c1 / (2 * c2)
    return xs + x0, c0 - c1 * c1 / (4 * c2), c2


def peak(y, f, win=WIN):
    m = (y >= win[0]) & (y <= win[1])
    idx = np.nonzero(m)[0]
    i = idx[np.argmax(f[idx])]
    edge = i in (idx[0], idx[-1])
    out = {"grid_y": y[i], "grid_P": f[i], "edge": bool(edge),
           "dy_at_peak": 0.5 * (y[i + 1] - y[i - 1]), "n_in_window": int(len(idx))}
    # three-point quadratic in y+
    ys, Ps, c2 = quad_vertex(y[i - 1:i + 2], f[i - 1:i + 2])
    out.update(quad_y=ys, quad_P=Ps, quad_ok=bool(c2 < 0 and y[i - 1] <= ys <= y[i + 1]))
    # sensitivity: three-point quadratic in ln y+, and cubic spline on window +-3 pts
    ls, Pl, _ = quad_vertex(np.log(y[i - 1:i + 2]), f[i - 1:i + 2])
    out.update(qlog_y=float(np.exp(ls)), qlog_P=Pl)
    j0, j1 = max(idx[0] - 3, 0), idx[-1] + 4
    cs = CubicSpline(y[j0:j1], f[j0:j1])
    yy = np.linspace(y[i - 1], y[i + 1], 4001)
    k = np.argmax(cs(yy))
    out.update(spl_y=yy[k], spl_P=float(cs(yy[k])))
    # outer-peak check: maximum of the profile beyond the window
    beyond = y > win[1]
    out["max_beyond_win"] = float(f[beyond].max()) if beyond.any() else None
    return out


def peak_table(data_dir, cases):
    res = {}
    for c in cases:
        a, sha, hdr = load(data_dir, c)
        y, f = a[:, 0], a[:, 3]
        p = peak(y, f)
        # variance check: near the wall <u_z'^2>+ ~ y+^2, so log-slope -> 2
        p["near_wall_logslope"] = float(np.log(f[1] / f[0]) / np.log(y[1] / y[0]))
        p.update(file=CASES[c][0].replace("__", "/"), sha256=sha, rows=int(len(y)),
                 Re_tau_table=CASES[c][1], Re_tau_header=hdr, y_last=float(y[-1]))
        res[c] = {k: (float(v) if isinstance(v, (np.floating,)) else v) for k, v in p.items()}
    return res


def print_peaks(res):
    print("case file rows Re_table Re_header y+_last | grid(y+,P) | quad(y+,P) ok | "
          "qlog(y+,P) | spline(y+,P) | dy+ edge max(y+>40) | wall log-slope")
    for c, p in res.items():
        print(f"{c:5s} {p['file']} {p['rows']} {p['Re_tau_table']} {p['Re_tau_header']} "
              f"{p['y_last']:.1f} | {p['grid_y']:.3f} {p['grid_P']:.4f} | "
              f"{p['quad_y']:.3f} {p['quad_P']:.4f} {p['quad_ok']} | "
              f"{p['qlog_y']:.3f} {p['qlog_P']:.4f} | {p['spl_y']:.3f} {p['spl_P']:.4f} | "
              f"{p['dy_at_peak']:.3f} {p['edge']} {p['max_beyond_win']:.4f} | "
              f"{p['near_wall_logslope']:.3f}")


def basis(model, Re):
    Re = np.asarray(Re, float)
    return np.log(Re) if model == "log" else -Re ** -0.25


def fit(model, Re, P):
    """Unweighted least squares P = p0 + p1*basis; log: (a,b); inv4: (c,d)."""
    X = np.column_stack([np.ones(len(Re)), basis(model, Re)])
    coef, *_ = np.linalg.lstsq(X, np.asarray(P, float), rcond=None)
    resid = np.asarray(P) - X @ coef
    return coef, resid


def predict(model, coef, Re):
    return coef[0] + coef[1] * basis(model, Re)


def stage1(data_dir, out_dir):
    res = peak_table(data_dir, FIT_CASES)
    print_peaks(res)
    json.dump(res, open(os.path.join(out_dir, "peaks_BE.json"), "w", newline="\n"), indent=1)
    Re = [res[c]["Re_tau_table"] for c in FIT_CASES]
    pred = {"note": "fitted on B-E only, before F/G files were read",
            "Re_hold": {c: CASES[c][1] for c in HOLD_CASES}}
    for est in ("grid_P", "quad_P"):
        P = [res[c][est] for c in FIT_CASES]
        for model in ("log", "inv4"):
            coef, resid = fit(model, Re, P)
            pr = predict(model, coef, [CASES[c][1] for c in HOLD_CASES])
            key = f"{est}:{model}"
            pred[key] = {"coef": coef.tolist(), "resid_BE": resid.tolist(),
                         "rms_resid": float(np.sqrt(np.mean(resid ** 2))),
                         "pred": dict(zip(HOLD_CASES, pr.tolist()))}
            print(f"{key:12s} p0={coef[0]:.5f} p1={coef[1]:.5f} resid={np.round(resid, 4)} "
                  f"pred F={pr[0]:.4f} G={pr[1]:.4f}")
    fn = os.path.join(out_dir, "predictions_FG.json")
    json.dump(pred, open(fn, "w", newline="\n"), indent=1)
    print("predictions saved, sha256 =", hashlib.sha256(open(fn, "rb").read()).hexdigest())


def stage2(data_dir, out_dir):
    fn = os.path.join(out_dir, "predictions_FG.json")
    print("using predictions sha256 =", hashlib.sha256(open(fn, "rb").read()).hexdigest())
    pred = json.load(open(fn))
    res = peak_table(data_dir, HOLD_CASES)
    print_peaks(res)
    json.dump(res, open(os.path.join(out_dir, "peaks_FG.json"), "w", newline="\n"), indent=1)
    for est in ("grid_P", "quad_P"):
        for model in ("log", "inv4"):
            p = pred[f"{est}:{model}"]["pred"]
            err = {c: res[c][est] - p[c] for c in HOLD_CASES}
            print(f"{est}:{model:5s} " + "  ".join(
                f"{c}: obs={res[c][est]:.4f} pred={p[c]:.4f} obs-pred={err[c]:+.4f}"
                for c in HOLD_CASES))
        d = {c: pred[f"{est}:log"]["pred"][c] - pred[f"{est}:inv4"]["pred"][c] for c in HOLD_CASES}
        print(f"{est}: prediction gap log-inv4 F={d['F']:+.4f} G={d['G']:+.4f}")
    # Re_tau definition sensitivity (header vs table value) for the quad estimator
    for model in ("log", "inv4"):
        coef = np.array(pred[f"quad_P:{model}"]["coef"])
        for c in HOLD_CASES:
            print(f"Re sensitivity {model} {c}: pred(table)={predict(model, coef, CASES[c][1]):.5f} "
                  f"pred(header)={predict(model, coef, res[c]['Re_tau_header']):.5f}")
    # all six cases: fits on B-G and predicted gap at higher Re_tau
    be = json.load(open(os.path.join(out_dir, "peaks_BE.json")))
    allp = {**be, **res}
    cs = FIT_CASES + HOLD_CASES
    Re = [CASES[c][1] for c in cs]
    P = [allp[c]["quad_P"] for c in cs]
    for model in ("log", "inv4"):
        coef, resid = fit(model, Re, P)
        print(f"B-G fit {model}: p0={coef[0]:.5f} p1={coef[1]:.5f} resid={np.round(resid, 4)} "
              f"rms={np.sqrt(np.mean(resid ** 2)):.4f}")
    cl, _ = fit("log", Re, P)
    ci, _ = fit("inv4", Re, P)
    for R in (12054.5, 24000, 50000, 1e5):
        print(f"B-G fits at Re_tau={R:g}: log={predict('log', cl, R):.4f} "
              f"inv4={predict('inv4', ci, R):.4f} gap={predict('log', cl, R) - predict('inv4', ci, R):+.4f}")


def synth(data_dir, out_dir):
    be = json.load(open(os.path.join(out_dir, "peaks_BE.json")))
    fg = json.load(open(os.path.join(out_dir, "peaks_FG.json")))
    allp = {**be, **fg}
    Re_fit = np.array([CASES[c][1] for c in FIT_CASES])
    Re_hold = np.array([CASES[c][1] for c in HOLD_CASES])
    print("(1) law recovery from noise-free data generated at the B-E fitted coefficients")
    pred = json.load(open(os.path.join(out_dir, "predictions_FG.json")))
    for gen in ("log", "inv4"):
        cg = np.array(pred[f"quad_P:{gen}"]["coef"])
        Pf, Ph = predict(gen, cg, Re_fit), predict(gen, cg, Re_hold)
        for m in ("log", "inv4"):
            coef, resid = fit(m, Re_fit, Pf)
            e = Ph - predict(m, coef, Re_hold)
            print(f"  gen={gen:4s} fit={m:4s} coef={np.round(coef, 6)} (gen {np.round(cg, 6)}) "
                  f"rms resid B-E={np.sqrt(np.mean(resid ** 2)):.2e} "
                  f"obs-pred F={e[0]:+.2e} G={e[1]:+.2e}")
    print("(2) peak extraction on actual grids, synthetic profile with known peak")
    # f(y) = P0*exp(-L^2/(2 s^2))*(1+0.15 L), L = ln(y/15): asymmetric, known peak
    P0, s = 8.0, 0.9
    fsyn = lambda y: P0 * np.exp(-np.log(y / 15.0) ** 2 / (2 * s * s)) * (1 + 0.15 * np.log(y / 15.0))
    yf = np.exp(np.linspace(np.log(5), np.log(40), 2000001))
    k = np.argmax(fsyn(yf))
    print(f"  true peak y+={yf[k]:.4f} P={fsyn(yf[k]):.6f}")
    for c in list(CASES):
        a, _, _ = load(data_dir, c)
        y = a[:, 0]
        p = peak(y, fsyn(y))
        print(f"  {c:5s} dy+={p['dy_at_peak']:.3f} grid err P={p['grid_P'] - fsyn(yf[k]):+.2e} "
              f"y={p['grid_y'] - yf[k]:+.3f} | quad err P={p['quad_P'] - fsyn(yf[k]):+.2e} "
              f"y={p['quad_y'] - yf[k]:+.3f}")
    print("(3) window sensitivity of quad peak on data")
    for c in FIT_CASES + HOLD_CASES:
        a, _, _ = load(data_dir, c)
        vals = []
        for w in ((5, 40), (3, 30), (8, 25), (5, 100)):
            p = peak(a[:, 0], a[:, 3], w)
            vals.append(f"{w}: {p['quad_y']:.2f},{p['quad_P']:.4f}{' EDGE' if p['edge'] else ''}")
        print(f"  {c}: " + " | ".join(vals))


def gap3(data_dir, out_dir):
    res = peak_table(data_dir, ["C", "C-FY", "C-L", "C-LL"])
    print_peaks(res)
    json.dump(res, open(os.path.join(out_dir, "peaks_Cvariants.json"), "w", newline="\n"), indent=1)
    base = res["C"]
    for c in ("C-FY", "C-L", "C-LL"):
        print(f"{c} - C: grid dP={res[c]['grid_P'] - base['grid_P']:+.4f} "
              f"quad dP={res[c]['quad_P'] - base['quad_P']:+.4f} "
              f"quad dy+={res[c]['quad_y'] - base['quad_y']:+.3f}")
    # decimation control: C-FY at every other radial point vs full C-FY
    a, _, _ = load(data_dir, "C-FY")
    for off in (0, 1):
        p = peak(a[off::2, 0], a[off::2, 3])
        print(f"C-FY decimated (offset {off}): quad y+={p['quad_y']:.3f} P={p['quad_P']:.4f} "
              f"(full: {res['C-FY']['quad_y']:.3f} {res['C-FY']['quad_P']:.4f})")
    # refit B-E with C replaced by each variant (quad peak), predictions for F, G
    be = json.load(open(os.path.join(out_dir, "peaks_BE.json")))
    fg = json.load(open(os.path.join(out_dir, "peaks_FG.json")))
    for cv in ("C", "C-FY", "C-L", "C-LL"):
        P = [be["B"]["quad_P"], res[cv]["quad_P"], be["D"]["quad_P"], be["E"]["quad_P"]]
        Re = [CASES[c][1] for c in ("B", cv, "D", "E")]
        out = []
        for model in ("log", "inv4"):
            coef, _ = fit(model, Re, P)
            out.append(model + " " + " ".join(
                f"{c}:pred={predict(model, coef, CASES[c][1]):.4f},obs-pred="
                f"{fg[c]['quad_P'] - predict(model, coef, CASES[c][1]):+.4f}" for c in HOLD_CASES))
        print(f"fit B,{cv},D,E -> " + " | ".join(out))
    # convergence indicator: total stress <u_z'u_r'>+ + dU+/dy+ - (1 - y+/Re_tau)
    print("total-stress residual max|uzur + dU/dy - (1-y/R)| (y+<=40 | 40<y+<0.9 Re_tau)")
    for c in ("B", "C", "C-FY", "C-L", "C-LL", "D", "E", "F", "G"):
        a, _, hdr = load(data_dir, c)
        y, U, uv = a[:, 0], a[:, 1], a[:, 6]
        dU = np.gradient(U, y)
        r = uv + dU - (1 - y / CASES[c][1])
        m1 = (y > 1) & (y <= 40)
        m2 = (y > 40) & (y < 0.9 * CASES[c][1])
        print(f"  {c:5s} {np.abs(r[m1]).max():.2e} | {np.abs(r[m2]).max():.2e}")


def flowprop(data_dir, out_dir):
    rows = []
    for line in open(os.path.join(data_dir, "stat_2025__flowprop_2025.dat"), encoding="latin-1"):
        s = line.strip()
        if s and s[0] != "#":
            rows.append(s.split())
    order = ["B", "C", "C-FY", "C-L", "C-LL", "D", "E", "F", "G"]
    mine = {}
    for fn in ("peaks_BE.json", "peaks_FG.json", "peaks_Cvariants.json"):
        mine.update(json.load(open(os.path.join(out_dir, fn))))
    print("case  flowprop(Re_tau, peak, y+)  | this work quad (peak, y+) | diff")
    for c, r in zip(order, rows):
        Rt, Pk, yk = float(r[1]), float(r[5]), float(r[6])
        q = mine[c]
        print(f"{c:5s} {Rt:9.1f} {Pk:.4f} {yk:.3f} | {q['quad_P']:.4f} {q['quad_y']:.3f} | "
              f"{q['quad_P'] - Pk:+.2e} {q['quad_y'] - yk:+.3f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(newline="\n")
    data_dir, out_dir, stage = sys.argv[1:4]
    os.makedirs(out_dir, exist_ok=True)
    {"stage1": stage1, "stage2": stage2, "synth": synth, "gap3": gap3,
     "flowprop": flowprop}[stage](data_dir, out_dir)
