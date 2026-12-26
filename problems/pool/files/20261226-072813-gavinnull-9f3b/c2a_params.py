"""Recompute the quadratic-trend parameters of computation.py (v1.2 L645-657) for a few stations from the
archived monthly series, and show what rescale() (L98-109: x*std + offset) writes into the parameter
fields (L745-754).  Approximation: the archived monthly series include the seasonal cycle, whereas the
code fits the *_no_season series; annual means remove most of the seasonal cycle, std differs slightly.
usage: c2a_params.py PATH_TO_NC
"""
import sys
import numpy as np
import h5py

f = h5py.File(sys.argv[1], "r")
names = [n.decode() if isinstance(n, bytes) else str(n) for n in f["gesla_station_name"][:]]
days = f["monthly_time"][:]
t_m = days / 365.25  # years since 1900-01-16 (code uses hours since 1900-01-01 / Julian year)
yr = (np.datetime64("1900-01-16") + days.astype("timedelta64[D]")).astype("datetime64[Y]").astype(int) + 1970
want = ["sydney_fort_denison", "honolulu-1612340", "stockholm-2069", "grand_isle", "juneau-9452210"]
for var in ["hcc_water_level_monthly", "hcc_geocentric_water_level_monthly"]:
    print("==", var)
    X = f[var][:]
    for w in want:
        i = next(k for k, n in enumerate(names) if n.lower().startswith(w))
        ts = X[:, i]
        off = np.nanmean(ts[yr <= 1905]); std = np.nanstd(ts)
        y = (ts - off) / std
        ya = np.array([np.nanmean(y[yr == Y]) for Y in range(1900, 2016)])
        ta = np.array([np.mean(t_m[yr == Y]) for Y in range(1900, 2016)])
        A = np.c_[ta, ta ** 2]
        (bn, an), *_ = np.linalg.lstsq(A, ya, rcond=None)
        b, a = bn * std, an * std
        print(f"  {names[i][:30]:30s} offset={off:+9.2f} std={std:7.2f}  b={b:+8.3f} mm/yr a={a:+.4f} mm/yr2"
              f" | written by rescale(): b'={bn * std + off:+9.2f}, a'={an * std + off:+9.2f}")
