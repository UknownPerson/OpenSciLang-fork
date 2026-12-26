# SD of the I-ORS observed sea level by period, from the KIOST archive cited by Jeong et al. (2025):
#   Kim et al. (2024), I-ORS_2003_2022_D_SLH.nc, https://doi.org/10.22808/DATA-2024-8
# Usage: python obs_sd_by_period.py PATH_TO_NC [--list]
# Needs numpy and h5py. Good data: SLH_QC == 1 and SLH inside the file's valid_min/valid_max.
# Daily mean kept when more than half of the 144 ten-minute slots are good (Sect. 2.1 of the paper).
import sys
import warnings
import datetime as dt
import numpy as np
import h5py

warnings.filterwarnings("ignore", "Mean of empty slice")
path = sys.argv[1]
f = h5py.File(path, "r")
if "--list" in sys.argv:
    def show(name, obj):
        if isinstance(obj, h5py.Dataset):
            attrs = {k: (v.decode() if isinstance(v, bytes) else v) for k, v in obj.attrs.items()
                     if k in ("units", "valid_min", "valid_max", "_FillValue", "long_name", "flag_values", "flag_meanings")}
            print(name, obj.shape, obj.dtype, attrs)
    f.visititems(show)
    sys.exit()

slh = f["SLH"][:].astype(float).ravel()
qc = f["SLH_QC"][:].ravel()
def attr(name):
    v = np.ravel(f["SLH"].attrs[name])[0]
    return float(v.decode() if isinstance(v, bytes) else v)


vmin, vmax = attr("valid_min"), attr("valid_max")
n = slh.size
assert n % 144 == 0
tm = f["TIME"][:].ravel()  # days since 1950-01-01
t0 = dt.date(1950, 1, 1) + dt.timedelta(days=round(tm[0]))
assert abs(tm[0] - round(tm[0])) < 1e-6 and np.allclose(np.diff(tm), 10 / 1440, atol=1e-6)
print(f"grid start {t0}, 10-min spacing, valid range [{vmin}, {vmax}] m")
first = int(np.argmax(qc != 8))
print(f"first non-missing slot index {first:,}; flag counts:",
      {int(k): int((qc == k).sum()) for k in (1, 2, 4, 5, 7, 8)})
good = (qc == 1) & np.isfinite(slh) & (slh >= vmin) & (slh <= vmax)
x = np.where(good, slh, np.nan).reshape(-1, 144)
cnt = good.reshape(-1, 144).sum(1)
with np.errstate(invalid="ignore"):
    daily = np.where(cnt > 72, np.nanmean(x, 1), np.nan)
days = np.array([t0 + dt.timedelta(int(i)) for i in range(daily.size)])
years = np.array([d.year for d in days])
months = np.array([d.month for d in days])
print(f"slots {n:,}; good slots {good.sum():,}; valid days {np.isfinite(daily).sum():,}")

# monthly means from daily means (months with at least 15 valid days), then deseasonalised
ym = years * 12 + months - 1
mon_keys = np.unique(ym)
mon = np.array([np.nanmean(daily[ym == k]) if np.isfinite(daily[ym == k]).sum() >= 15 else np.nan for k in mon_keys])
mon_y, mon_m = mon_keys // 12, mon_keys % 12 + 1
clim = np.array([np.nanmean(mon[mon_m == m]) for m in range(1, 13)])
mon_ds = mon - clim[mon_m - 1]


def sd(a):
    a = a[np.isfinite(a)]
    return a.size, a.std(ddof=0)


for label, y0, y1 in (("2003-2022", 2003, 2022), ("2003-2017", 2003, 2017), ("2018-2022", 2018, 2022)):
    nd, sdd = sd(daily[(years >= y0) & (years <= y1)])
    sel = (mon_y >= y0) & (mon_y <= y1)
    nm, sdm = sd(mon[sel])
    nds, sds = sd(mon_ds[sel])
    print(f"{label}: daily N={nd:5d} SD={sdd:.4f} m | monthly N={nm:3d} SD={sdm:.4f} m | deseasonalised monthly SD={sds:.4f} m")
