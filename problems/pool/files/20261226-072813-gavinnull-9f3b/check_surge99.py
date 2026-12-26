"""Independent checks on hcc_gesla3_99pctl_surge_2011_2015.nc (Zenodo 10.5281/zenodo.10354898, v1.2,
md5 f6c78e168b9696d3cbab58ccbfaba661). Reads only; no author code executed.
usage: check_surge99.py PATH_TO_NC
"""
import sys
import numpy as np
import h5py

f = h5py.File(sys.argv[1], "r")
geo = f["hcc_geocentric_water_level_monthly"][:]   # (1392 months, 999 stations), mm
rel = f["hcc_water_level_monthly"][:]
names = [n.decode() if isinstance(n, bytes) else str(n) for n in f["gesla_station_name"][:]]
lat, lon = f["lat"][:], f["lon"][:]
days = f["monthly_time"][:]
t = np.datetime64("1900-01-16") + days.astype("timedelta64[D]")
yr = t.astype("datetime64[Y]").astype(int) + 1970
print("time", t[0], t[-1], "n stations", geo.shape[1])

# (1) 1993-2012 mean of the geocentric series (paper Sect. 2: should equal CMEMS MDT, i.e. order +-1000 mm)
m = (yr >= 1993) & (yr <= 2012)
mu = np.nanmean(geo[m], axis=0)
a = np.abs(mu)
print("\n(1) mean_1993_2012(geocentric) [mm]")
print(f"  median {np.median(mu):+.4f}, 5-95% {np.percentile(mu, 5):+.3f} .. {np.percentile(mu, 95):+.3f}, "
      f"min {mu.min():+.2f}, max {mu.max():+.2f}")
print(f"  |mean|<1 mm: {(a < 1).sum()}, <5 mm: {(a < 5).sum()}, >20 mm: {(a > 20).sum()}, >50 mm: {(a > 50).sum()}, >100 mm: {(a > 100).sum()} of {len(a)}")
order = np.argsort(-a)
print("  largest |mean|:", [(names[i], round(lat[i], 2), round(lon[i], 2), round(mu[i], 3)) for i in order[:8]])

# (2) relative - geocentric at last month (paper Sect. 2: equal on last date)
d_end = rel[-1] - geo[-1]
print(f"\n(2) |rel-geo| at {t[-1]}: max {np.nanmax(np.abs(d_end)):.3f} mm, median {np.nanmedian(d_end):+.4f} mm")

# (3) change 1900-1905 -> 2010-2015 of geocentric (GSL) and of rel-geo (VLM contribution to RSL)
e, l = (yr <= 1905), (yr >= 2010)
dgsl = np.nanmean(geo[l], 0) - np.nanmean(geo[e], 0)
drsl = np.nanmean(rel[l], 0) - np.nanmean(rel[e], 0)
dvlm = drsl - dgsl
print("\n(3) 1900-1905 -> 2010-2015 changes")
print(f"  |dVLM|>|dGSL|: {(np.abs(dvlm) > np.abs(dgsl)).sum()} / {len(dgsl)}")
print(f"  dGSL>0 and dRSL<0: {((dgsl > 0) & (drsl < 0)).sum()} / {len(dgsl)};  dGSL<0: {(dgsl < 0).sum()}")
for key in ["Fort Denison", "Sydney", "Stockholm", "Juneau", "Grand Isle", "Honolulu", "Ny"]:
    for i, n in enumerate(names):
        if key.lower() in n.lower():
            print(f"  {n[:38]:38s} ({lat[i]:+.2f},{lon[i]:+.2f}) mean93-12={mu[i]:+.3f}  dGSL={dgsl[i]:+.1f} dVLM={dvlm[i]:+.1f} dRSL={drsl[i]:+.1f}")

# (4) unique HCC grid points among the 999 rows
pts = {(round(float(x), 6), round(float(y), 6)) for x, y in zip(lat, lon)}
print(f"\n(4) unique HCC (lat,lon): {len(pts)} of {len(lat)} rows -> {len(lat) - len(pts)} repeated rows")
