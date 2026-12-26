"""Fort Denison: matched-month OLS slopes of PSMSL, HR and HCC relative series, and of the HCC
geocentric series and HCC VLM term (relative - geocentric). Zenodo 10.5281/zenodo.10354898 files.
usage: fd_decomp.py slr_ds_psmsl_selected.nc hcc_hr_psmsl_water_level_monthly_1900_2015.nc hcc_gesla3_99pctl_surge_2011_2015.nc
"""
import sys
import numpy as np
import h5py

def slope(t, y):
    m = np.isfinite(y)
    return np.polyfit(t[m], y[m], 1)[0]

def times(f):
    d = np.datetime64("1900-01-16") + f["monthly_time"][:].astype("timedelta64[D]")
    yr = d.astype("datetime64[Y]").astype(int) + 1970
    mo = d.astype("datetime64[M]").astype(int) % 12
    return d, yr + (mo + 0.5) / 12, yr

s = h5py.File(sys.argv[1], "r")
i = int(np.where(s["psmsl_station_id"][:] == 196)[0][0])
print("slr_ds_psmsl_selected.nc, PSMSL 196:",
      ", ".join(f"{v}={s[v][i]:.3f}" for v in ("psmsl_rslr", "hr_rslr", "hcc_long_rslr")))

p = h5py.File(sys.argv[2], "r")
j = int(np.where(p["psmsl_station_id"][:] == 196)[0][0])
d, t, yr = times(p)
ps = p["psmsl_aligned_water_level_monthly"][:, j]
hr = p["hr_aligned_water_level_monthly"][:, j]
hc = p["hcc_water_level_monthly"][:, j]
ok = np.isfinite(ps) & np.isfinite(hr) & np.isfinite(hc)
print(f"monthly file: {ok.sum()} matched months {t[ok][0]:.2f}-{t[ok][-1]:.2f}")
r = {k: slope(t[ok], v[ok]) for k, v in (("PSMSL", ps), ("HR", hr), ("HCC", hc))}
print("  matched-month OLS slopes [mm/yr]: " + ", ".join(f"{k}={v:.3f}" for k, v in r.items()))
print(f"  HCC-PSMSL={r['HCC'] - r['PSMSL']:.3f}, HR-PSMSL={r['HR'] - r['PSMSL']:.3f}, HCC-HR={r['HCC'] - r['HR']:.3f}")
yi = yr.astype(float)
print("  integer-year OLS: " + ", ".join(f"{k}={slope(yi[ok], v[ok]):.3f}" for k, v in (("PSMSL", ps), ("HR", hr), ("HCC", hc))))

g = h5py.File(sys.argv[3], "r")
names = [n.decode() if isinstance(n, bytes) else str(n) for n in g["gesla_station_name"][:]]
k = names.index(next(n for n in names if n.startswith("sydney_fort_denison")))
dg, tg, _ = times(g)
assert np.array_equal(dg, d)
geo = g["hcc_geocentric_water_level_monthly"][:, k]
rel = g["hcc_water_level_monthly"][:, k]
vlm = rel - geo   # relative-sea-level contribution of the HCC VLM term (positive = subsidence)
print(f"GESLA file, {names[k]}:")
print(f"  over the same PSMSL months: HCC rel={slope(t[ok], rel[ok]):.3f}, HCC geo={slope(t[ok], geo[ok]):.3f}, "
      f"VLM term (rel-geo)={slope(t[ok], vlm[ok]):.3f} mm/yr")
print(f"  full 1900-2015: HCC rel={slope(t, rel):.3f}, HCC geo={slope(t, geo):.3f}, VLM term={slope(t, vlm):.3f} mm/yr")
print(f"  max |GESLA-file rel - PSMSL-file HCC| over matched months: {np.nanmax(np.abs((rel - hc)[ok] - np.nanmean((rel - hc)[ok]))):.3f} mm (after removing mean offset)")
