"""Supplement to the flow balance. Check published Table 2, scanning
slopes and flux series offline. Input is budget_slices.zip.
Read only. No third-party libraries or author code.
"""
from math import fsum
import csv
import io
from pathlib import Path
from zipfile import ZipFile
from kmec_data import check, matrices, members, sample as original

ARCHIVE = Path(__file__).with_name("budget_slices.zip")


def extra_tables(encode):
    """Convert column-major MAT frames to indexed CSV. Called only for raw verification or a rebuild."""
    def records(rows, cols, s, p, keep):
        yield ("row", "col", "S", "P_Pa")
        for j in range(cols):
            for i in range(keep):
                k = j*rows+i
                yield i+1, j+1, s[k], p[k]
    for path, blob in members("fig2"):
        shape, values = matrices(blob)
        check(shape == (100,34), "unexpected Fig. 2 shape")
        tag = Path(path).stem
        yield "checks/"+tag+".csv", encode(records(*shape,values["Saturation"],values["Pressure"],100))
    for tag in ("q2","q4","q8","q16","q32","q2wet","q8wet","q8dry","alpha70","fig9a"):
        dims, s, p = original(tag)
        nr,nc = dims[:2]
        n = nr*nc
        keep = 188 if tag=="fig9a" else nr
        yield "checks/"+tag+".csv", encode(records(nr,nc,s[-n:],p[-n:],keep))


def sample(tag):
    """Reconstruct a complete snapshot in column-major order from the public subset."""
    nr, nc = (200,124) if tag=="fig9a" else ((100,34) if tag.startswith("Fig2") else (100,62))
    s, p = [None]*(nr*nc), [None]*(nr*nc)
    with ZipFile(ARCHIVE) as z:
        keys = ["checks/"+tag+".csv"]
        if tag == "fig9a":
            keys.append("fig9a_layers.csv")
        for filename in keys:
            with z.open(filename) as f:
                for row in csv.DictReader(io.TextIOWrapper(f,encoding="ascii")):
                    if "minute" in row and int(row["minute"])!=25:
                        continue
                    i,j = int(row["row"]),int(row["col"])
                    check(1<=i<=nr and 1<=j<=nc, "index")
                    k = (j-1)*nr+i-1
                    check(s[k] is None, "duplicate cell")
                    s[k],p[k] = float(row["S"]),float(row["P_Pa"])
    check(None not in s and None not in p, "incomplete snapshot")
    return (nr,nc), s, p

KPS = 100000.
N = 6.23
M = 1 - 1/N
REF = 10/12
# Table 2, column order S_in 0.001, 0.01, 0.05. Units cm.
TABLE = {"a": (5.3137, 4.6986, 8.1000), "b": (4.0156, 3.8202, 7.8500),
         "c": (2.6333, 2.8421, 4.6200)}


def wet(s, dx=.25, ref=REF, factor=1.):
    # Eq. (5a), cm water head converted to Pa, then Eqs. (6)-(7).
    def p0(x):
        return -98.1/(.177*factor) * (x**(-1/M)-1)**(1/N)
    return p0(.5) + (dx/ref)*(p0(s)-p0(.5))


def slope(s, dx=.25, ref=REF, factor=1.):
    u = s**(1/M)
    return (dx/ref)*98.1/(.177*factor*(N-1)*u*(1-u)**M)


def root(fn, lo, hi):
    sign = fn(lo) > 0
    check(sign != (fn(hi) > 0), "missing root bracket")
    for _ in range(65):
        mid = (lo+hi)/2
        if (fn(mid) > 0) == sign:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def scanning(tag, s0, dx, ref, factor, sat, pres, nr):
    p = lambda x: wet(x, dx, ref, factor)
    g = lambda x: slope(x, dx, ref, factor)
    h = s0*1e-5
    numerical = (p(s0+h) - p(s0-h))/(2*h)
    check(abs(numerical/g(s0)-1) < 1e-8, "central difference check")
    critical = root(lambda x: g(x)-KPS, s0, .05)
    line = lambda x: p(s0)+KPS*(x-s0)
    gap = lambda x: line(x)-p(x)
    again = root(gap, critical, .1)
    points = [(v-p(x), abs(v-line(x)), x, k%nr+1, k//nr+1)
              for k, (x, v) in enumerate(zip(sat, pres)) if x>s0]
    near = [z for z in points if z[1] <= .001]
    lower = [z for z in near if z[0] < -1]
    filtered = [z for z in lower if z[2] > s0+1e-6]
    worst, err, x, i, j = min(filtered)
    check(abs(worst-min(z[0] for z in near)) < 1e-8, "filter changed extreme")
    print(f"{tag} slope={g(s0):.5f} Scrit={critical:.10f} "
          f"theory={gap(critical):.7f} rejoin={again:.10f} "
          f"counts={len(near)}/{len(lower)}/{len(filtered)} "
          f"min_gap={worst:.7f} at=({i},{j}) S={x:.11g} |P-line|={err:.6g} "
          f"max_abs_err_filtered={max(z[1] for z in filtered):.6g}")


def widths(a, nr, cutoff=.07):
    counts = [sum(x > cutoff for x in a[i::nr]) for i in range(nr)]
    nonempty = [i+1 for i, v in enumerate(counts) if v]
    check(nonempty and counts[0], "empty top band")
    h = len(nonempty)
    d = max(nonempty)
    top = next((i for i, v in enumerate(counts) if not v), nr)
    return sum(counts), h, d, top, sum(counts[:top]), counts


def threshold_matches(sat, nr, target):
    # All strict superlevel masks, counting ties as a group.
    values = sorted(((x, i%nr) for i, x in enumerate(sat)), reverse=True)
    rows = set()
    rounded, truncated = 0, 0
    report = round(target*10000)
    for n, (x, i) in enumerate(values, 1):
        rows.add(i)
        if n < len(values) and values[n][0] == x:
            continue
        h = len(rows)
        # 10^4 * W is exactly 5000*N/H. Include either rounding at a tie.
        rounded += 2*abs(5000*n-report*h) <= h
        truncated += 5000*n//h == report
    return rounded, truncated


def volume(sat, s0):
    return .35*.005**2*fsum(x-s0 for x in sat)


def table():
    hits, depth_hits = 0, 0
    dry = []
    print("Table 2: counts N/H/D, widths cm, mass per unit thickness m2")
    for k in range(9):
        group = "abc"[k//3]
        ref = (REF, 1., 1.2)[k//3]
        s0 = (.001, .01, .05)[k%3]
        target = TABLE[group][k%3]
        dims, sat, pres = sample(f"Fig2{group}_initialsaturation_{s0:.4f}")
        check(dims == (100, 34), "Fig. 2 geometry")
        n, h, d, top, n_top, counts = widths(sat, 100)
        w = .5*n/h
        depth = .5*n/d
        hits += abs(w-target) <= .00005
        depth_hits += abs(depth-target) <= .00005
        expect = .01*8e-5*(1200 if group == "c" else 1800)
        a = volume(sat, s0)
        corner = (pres[0]-wet(s0, .5, ref))/(sat[0]-s0)
        check(abs(a/expect-1)<1e-6, "Fig. 2 mass")
        check(all(x != .07 for x in sat), "unexpected tie")
        print(f"2{group} {s0} {n}/{h}/{d} printed={target:.4f} "
              f"nonempty={w:.7f} through_D={depth:.7f} first_band={.5*n_top/top:.7f} "
              f"A={a:.13g} rel={a/expect-1:.3g} K_corner={corner:.7f}")
        if s0 == .05:
            gap = [x for i, v in enumerate(counts) if not v for x in sat[i::100]]
            bound = .5*(n+100-h)/100
            nr, nt = threshold_matches(sat, 100, target)
            check(not nr and not nt and bound > target+.0001, "alternative check")
            print(f"  top_rows={top} empty={100-h} last3={counts[-3:]} "
                  f"empty_S=[{min(gap):.10g},{max(gap):.10g}] "
                  f"union_min={bound:.4f} threshold_hits_round/trunc={nr}/{nt}")
        if s0 == .001:
            dry.append(("2"+group, s0, .5, ref, 1., sat, pres, 100))
    check((hits, depth_hits) == (6, 9), "unexpected Table 2 result")
    print(f"Table 2 agreement: nonempty {hits}/9, through_D {depth_hits}/9")
    return dry


def supplement():
    print("Sensitivity, q in 1e-5 m/s, inlet width 1 cm")
    for tag, q, s0 in ([(f"q{q}",q,.01) for q in (2,4,8,16,32)] +
                       [("q2wet",2,.04), ("q8wet",8,.04)]):
        dims, s, p = sample(tag)
        check(dims == (100, 62), "Fig. 8 geometry")
        t = {2:6000, 4:3000, 8:1500, 16:750, 32:375}[q]
        a = volume(s, s0)
        q_est = a/(.01*t)
        corner = (p[0]-wet(s0, .5))/(s[0]-s0)
        check(abs(a/.0012-1) < 1e-6, "Fig. 8 volume")
        print(f"  {tag} t={t} A={a:.13g} q_est={q_est*1e5:.8f} "
              f"rel={a/.0012-1:.3g} K_corner={corner:.6f} "
              f"bottom=[{min(s[99::100]):.7f},{max(s[99::100]):.7f}]")
    print("Scanning: count gates are residual 0.001 Pa with S>S0, "
          "then gap<-1 Pa, then S-S0>1e-6")
    for tag, dx, fac in (("fig9a",.25,1.), ("q8dry",.5,1.), ("alpha70",.5,.70)):
        dims, s, p = sample(tag)
        nr, nc = dims[:2]
        scanning(tag, .0003, dx, REF, fac, s[-nr*nc:], p[-nr*nc:], nr)
    print(f"control: slope(0.01)={slope(.01):.6f} Pa, K={KPS:g}")
    check(slope(.01) < KPS, "wet control")
    # A step from the initial uniform wetting branch. Interior faces are
    # initially zero in the released script. Only the middle inlet is active.
    step = .00025*.25**2/(.35*.0025)*8e-5
    for s0 in (.0003,.01):
        old = wet(s0)
        candidate = old + KPS*step
        capped = min(candidate, old)
        with_new = min(candidate, wet(s0 + step))
        check(capped == old and with_new > capped, "lag control")
        print(f"  first step S0={s0} dS={step:.11g} "
              f"uncapped_delta={candidate-old:.8g} oldS_delta={capped-old:.8g} "
              f"newS_delta={with_new-old:.8g} oldS_gap={capped-wet(s0+step):.8g} Pa")
    for ds in (-.0001,.0001):
        # At S=.5 main branch pressures are -1346.5 and -576.9 Pa.
        pressure = -900.
        trial = pressure+KPS*ds
        val = min(trial, wet(.5)) if ds>0 else max(trial,-1346.50331530951)
        check(val-pressure == KPS*ds, "interior line control")
    print("Bottom head gate at dx=0.25 and 0.5 cm, Pa",
          -9810*.0025, -9810*.005, "wetting upper bounds",.7*wet(.5),.4*wet(.5))


if __name__ == "__main__":
    dry = table()
    supplement()
    for params in dry:
        scanning(*params)
