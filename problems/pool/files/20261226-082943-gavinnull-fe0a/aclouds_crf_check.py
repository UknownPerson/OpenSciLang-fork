"""Recompute the mean shortwave CRF correction (cloud-free minus observed albedo)
from PANGAEA.909289 (Stapf et al. 2019, ACLOUD_Broadband_Irradiance_Retrieval_and_CRF.nc).

Usage: python -I aclouds_crf_check.py PATH_TO_NC
Needs numpy and h5py (the file is netCDF-4/HDF5).
"""
import sys
import numpy as np
import h5py

COLS = ["I_f", "LWP", "Obs_alb", "Ret_cf_alb", "SW_F_dw_simu",
        "CRF_SW_obs", "CRF_SW_cf", "CRF_LW"]


def load(grp, name):
    v = grp[name]
    x = v[()].astype(np.float64)
    for key in ("_FillValue", "missing_value"):
        if key in v.attrs:
            x[x == float(np.asarray(v.attrs[key]).ravel()[0])] = np.nan
    if "scale_factor" in v.attrs or "add_offset" in v.attrs:
        raise SystemExit(f"{name}: packed variable, handle scale/offset")
    return x


def describe(f):
    def visit(name, obj):
        if isinstance(obj, h5py.Dataset):
            attrs = {k: (v.decode() if isinstance(v, bytes) else v)
                     for k, v in obj.attrs.items()
                     if k in ("units", "long_name", "_FillValue")}
            print(f"  {name} {obj.shape} {obj.dtype} {attrs}")
    f.visititems(visit)


def stats(tag, d):
    X, Y, L = d["CRF_SW_obs"], d["CRF_SW_cf"], d["CRF_LW"]
    a, b, D = d["Obs_alb"], d["Ret_cf_alb"], d["SW_F_dw_simu"]
    n = X.size
    corr = Y - X
    prod = D * (b - a)
    print(f"{tag}: N={n}")
    print(f"  mean X(SW obs)={X.mean():.4f} Y(SW cf)={Y.mean():.4f} L={L.mean():.4f}"
          f" X+L={(X+L).mean():.4f} Y+L={(Y+L).mean():.4f}")
    print(f"  mean(Y-X)={corr.mean():.7f} mean(D*(b-a))={prod.mean():.7f}"
          f" mean(D)*mean(b-a)={D.mean()*(b-a).mean():.7f}"
          f" cov(D,b-a)[1/N]={np.mean((D-D.mean())*((b-a)-(b-a).mean())):.7f}")
    print(f"  max|Y-X-D(b-a)|={np.max(np.abs(corr-prod)):.3e}  count(Y>X)={int((Y > X).sum())}"
          f"  median(Y-X)={np.median(corr):.4f} sd(Y-X)={corr.std():.4f}")
    print(f"  sign change total: +->- {int(((X+L) > 0).__and__((Y+L) < 0).sum())}"
          f"  ->+ {int(((X+L) < 0).__and__((Y+L) > 0).sum())}")


def main(path):
    with h5py.File(path, "r") as f:
        print("structure:")
        describe(f)
        groups = [k for k in f.keys() if isinstance(f[k], h5py.Group)]
        print("groups:", groups)
        data = {g: {c: load(f[g], c) for c in COLS} for g in groups}
        for g in groups:
            t = f[g]["time"][()] if "time" in f[g] else None
            if t is not None:
                print(g, "rows", t.size, "I_f range", np.nanmin(data[g]["I_f"]),
                      np.nanmax(data[g]["I_f"]))

    def select(ice_thr=98.0, lwp_thr=1.0, ice_op=np.greater, lwp_op=np.greater,
               which=None):
        out = {c: [] for c in COLS}
        for g in (which or groups):
            d = data[g]
            fin = np.all([np.isfinite(d[c]) for c in COLS], axis=0)
            with np.errstate(invalid="ignore"):
                m = fin & ice_op(d["I_f"], ice_thr) & lwp_op(d["LWP"], lwp_thr)
            for c in COLS:
                out[c].append(d[c][m])
        return {c: np.concatenate(v) for c, v in out.items()}

    print("\n== main case: I_f>98 %, LWP>1 g m-2, all eight columns finite ==")
    for g in groups:
        stats(g, select(which=[g]))
    stats("combined", select())

    print("\n== sensitivity ==")
    stats("I_f>=98, LWP>=1", select(ice_op=np.greater_equal, lwp_op=np.greater_equal))
    stats("I_f>95, LWP>1", select(ice_thr=95.0))
    stats("I_f>98, LWP>0", select(lwp_thr=0.0))

    # Negative control: shuffle D against (b-a) breaks the covariance term.
    d = select()
    rng = np.random.default_rng(0)
    D = rng.permutation(d["SW_F_dw_simu"])
    q = d["Ret_cf_alb"] - d["Obs_alb"]
    print(f"\nshuffled-D control: mean(D*(b-a))-mean(D)*mean(b-a) = "
          f"{np.mean(D*q) - D.mean()*q.mean():.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
