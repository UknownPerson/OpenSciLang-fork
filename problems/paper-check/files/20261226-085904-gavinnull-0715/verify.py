"""Independent check of GlaThiDa TOTAL_LENGTH_OF_SURVEY_PROFILES for IDs 2085-2089.

Usage: python -I verify.py glathida-3.0.1.zip glathida-3.1.0.zip
Python 3 standard library only. Reads the official WGMS zips without extracting.
1. T.csv in both versions: every ID whose length changed, and the ratio old/new.
2. TTT.csv in v3.1.0: per-ID track length from point coordinates (haversine,
   R = 6371.0088 km), consecutive points in file order within (ID, PROFILE_ID).
3. Screen of all v3.0.1 / v3.1.0 surveys: T length vs coordinate track length.
"""
import csv, io, math, sys, zipfile
from collections import defaultdict

FOCUS = (2085, 2086, 2087, 2088, 2089)
R = 6371.0088


def member(z, name):
    hits = [n for n in z.namelist() if n.endswith("data/" + name)]
    assert len(hits) == 1, (name, hits)
    return hits[0]


def rows(z, name):
    with z.open(member(z, name)) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))


def num(s):
    s = (s or "").strip()
    return float(s) if s else None


def hav(a, b):
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


assert abs(hav((0, 0), (0, 1)) - 111.195) < 0.01  # positive control: 1 deg on equator


def table_T(z):
    return {int(r["GlaThiDa_ID"]): r for r in rows(z, "T.csv")}


STEPS = defaultdict(list)  # file-order steps (km) for FOCUS IDs


def tracks(z):
    """Return {id: (n_points, n_profile_ids, track_km, max_step_km)}."""
    last, length, npts, profs, maxstep = {}, defaultdict(float), defaultdict(int), defaultdict(set), defaultdict(float)
    for r in rows(z, "TTT.csv"):
        gid = int(r["GlaThiDa_ID"])
        key = (gid, r.get("PROFILE_ID", "") or "")
        npts[gid] += 1
        profs[gid].add(key[1])
        lat, lon = num(r["POINT_LAT"]), num(r["POINT_LON"])
        if lat is None or lon is None:
            continue
        if key in last:
            d = hav(last[key], (lat, lon))
            length[gid] += d
            maxstep[gid] = max(maxstep[gid], d)
            if gid in FOCUS and z is z_new:
                STEPS[gid].append(d)
        last[key] = (lat, lon)
    return {g: (npts[g], len(profs[g]), length[g], maxstep[g]) for g in npts}


z_old, z_new = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2])
T_old, T_new = table_T(z_old), table_T(z_new)
F = "TOTAL_LENGTH_OF_SURVEY_PROFILES"

print("== 1. T length, v3.0.1 vs v3.1.0 (all IDs whose value changed)")
changed = []
for g in sorted(set(T_old) & set(T_new)):
    a, b = T_old[g][F].strip(), T_new[g][F].strip()
    if a != b:
        ratio = (num(a) / num(b)) if a and b and num(b) else None
        changed.append(g)
        print(g, repr(a), "->", repr(b), "ratio", ratio)
print("changed IDs:", changed)
for g in FOCUS:
    o, n = T_old[g], T_new[g]
    for k in ("NUMBER_OF_SURVEY_POINTS", "NUMBER_OF_SURVEY_PROFILES", "AREA", "MEAN_THICKNESS", "SURVEY_DATE"):
        assert o[k].strip() == n[k].strip(), (g, k, o[k], n[k])
    assert abs(num(o[F]) - 1000 * num(n[F])) < 1e-9, g
print("2085-2089: old == 1000 * new exactly; N, P, area, mean thickness, date unchanged")
print("v3.1.0 tokens with >2 decimals in", F, ":",
      [(g, r[F]) for g, r in sorted(T_new.items()) if "." in r[F] and len(r[F].split(".")[1]) > 2])

print("== 2. v3.1.0 TTT coordinate tracks for 2085-2089")
tr_new = tracks(z_new)
for g in FOCUS:
    n, p, km, mx = tr_new.get(g, (0, 0, 0.0, 0.0))
    t = T_new[g]
    N, P, L = int(t["NUMBER_OF_SURVEY_POINTS"]), int(t["NUMBER_OF_SURVEY_PROFILES"]), num(t[F])
    gap = km * 1000 / (n - p) if n > p else float("nan")
    print(f"{g} TTT points {n} PROFILE_ID labels {p} | T N={N} P={P} L={t[F]} km | "
          f"track {km:.3f} km, mean step {gap:.2f} m, max step {mx*1000:.0f} m, T/track {L/km if km else float('nan'):.3f}")
    s = sorted(STEPS[g])
    if s:
        print(f"     step median {s[len(s)//2]*1000:.2f} m; PROFILE_ID is one label per branch, so split at jumps:")
        for cut in (0.03, 0.05, 0.1, 0.2):
            seg = 1 + sum(d > cut for d in s)
            kept = sum(d for d in s if d <= cut)
            print(f"     jump > {cut*1000:.0f} m: {seg} segments, within-segment length {kept:.3f} km, T/that {L/kept:.3f}")
print("2087 has no TTT rows; 2088+2089 points:", tr_new[2088][0] + tr_new[2089][0],
      "tracks:", round(tr_new[2088][2] + tr_new[2089][2], 3), "km")

print("== 3. Screen: T length (km) / coordinate track length, all surveys with TTT points")
for label, z, T in (("v3.0.1", z_old, T_old), ("v3.1.0", z_new, T_new)):
    tr = tr_new if z is z_new else tracks(z)
    flagged, compared = [], 0
    for g, (n, p, km, mx) in sorted(tr.items()):
        L = num(T.get(g, {}).get(F, "")) if g in T else None
        if not L or km <= 0:
            continue
        compared += 1
        if L / km > 30 or L / km < 1 / 30:
            flagged.append((g, T[g][F], round(km, 3), round(L / km, 2), n, p))
    print(label, "surveys compared:", compared, "flagged (ratio >30 or <1/30):")
    for f in flagged:
        print("  ", f)
