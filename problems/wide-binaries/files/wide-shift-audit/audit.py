"""Selection and shift diagnostics for El-Badry, Rix & Heintz, Zenodo 4435257.

dainuofei, assisted by OpenAI Codex (GPT-6), CC BY 4.0.
Python 3.10+, NumPy and Astropy. No network calls. No FITS data redistributed.
Run: python audit.py DATA_DIRECTORY OUTPUT_DIRECTORY
     python audit.py --test
"""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
from astropy.io import fits


# Archive checksums from https://zenodo.org/api/records/4435257
ARCHIVES = {
    'main': ('all_columns_catalog.fits.gz', 1419826533,
             '9644d53f056758fb2ab1d3d04a45e25d', 1817594, 217),
    'shift': ('all_columns_catalog_shift.fits.gz', 354073286,
              'dd34343c5a3947f5db0fbb79b85f4622', 517993, 201),
}
EDGES = np.array([0, 1000, 2000, 5000, 10000, 20000, 30000,
                  50000, 100000, 200000, np.inf])
BINS = len(EDGES) - 1
STAGES = ('rows', 'A', 'P', 'Q', 'F', 'H')
SKY = 72
COLUMNS = {k + str(i): t for i in (1, 2) for k, t in {
    'source_id': 'i8', 'ra': 'f8', 'dec': 'f8', 'parallax': 'f8',
    'parallax_over_error': 'f4', 'ruwe': 'f4', 'astrometric_params_solved': 'i2',
    'phot_g_mean_mag': 'f4',
}.items()}
COLUMNS.update(pairdistance='f8', sep_AU='f8')


def check(ok, message):
    if not ok:
        raise ValueError(message)


def chunks(directory, sample, step=32768):
    """Decode only fixed-size numeric columns in these exact two BINTABLEs."""
    name, length, md5, n, nf = ARCHIVES[sample]
    path = directory / name
    check(path.stat().st_size == length, 'Unexpected size: ' + name)
    digest = hashlib.md5(usedforsecurity=False)
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1 << 20), b''):
            digest.update(data)
    check(digest.hexdigest() == md5, 'Archive checksum mismatch: ' + name)
    with gzip.open(path) as f:
        primary = fits.Header.fromfile(f)
        head = fits.Header.fromfile(f)
        check(primary['NAXIS'] == 0 and head['XTENSION'] == 'BINTABLE'
              and head['PCOUNT'] == 0 and head['NAXIS2'] == n
              and head['TFIELDS'] == nf, 'Unexpected FITS layout')
        # Use Astropy's FITS column offsets. FITS numeric fields are big endian.
        hdu = fits.BinTableHDU.fromstring(head.tostring().encode('ascii'))
        dt = hdu.columns.dtype.newbyteorder('>')
        check(dt.itemsize == head['NAXIS1'], 'Unrecognized row format')
        for key, fmt in COLUMNS.items():
            col = hdu.columns[key]
            check(dt[key] == np.dtype('>' + fmt) and col.null is None
                  and col.bscale is None and col.bzero is None, key)
        for start in range(0, n, step):
            size = min(n - start, step)
            raw = np.frombuffer(f.read(size * dt.itemsize), dtype=dt, count=size)
            yield {key: raw[key].astype('i8' if fmt.startswith('i') else 'f8')
                   for key, fmt in COLUMNS.items()}
        f.read()  # FITS padding and gzip integrity check


def classify(x):
    s = x['sep_AU']
    valid = np.isfinite(s) & (s > 0)
    idx = np.where(valid, np.searchsorted(EDGES, s, side='right') - 1, BINS)
    theta = x['pairdistance'] * 3600
    a = valid & np.isfinite(theta) & (theta >= 0.5)

    def both(key, condition):
        a, b = x[key + '1'], x[key + '2']
        return np.isfinite(a) & np.isfinite(b) & condition(a) & condition(b)

    p = a & both('parallax_over_error', lambda t: t > 20)
    q = p & both('ruwe', lambda t: (t > 0) & (t < 1.4))
    f = q & both('astrometric_params_solved', lambda t: t == 31)
    h = f & both('parallax_over_error', lambda t: t > 50)
    return idx, (np.ones(len(s), dtype=bool), a, p, q, f, h)


def sky(ra, dec):
    check(np.all(np.isfinite(ra) & np.isfinite(dec) & (np.abs(dec) <= 90)),
          'Unexpected sky coordinates')
    j = np.floor(3 * (1 + np.sin(np.deg2rad(dec)))).astype(int)
    return 12 * np.clip(j, 0, 5) + np.floor((ra % 360) / 30).astype(int)


def arcsec(ra1, dec1, ra2, dec2):
    """Great-circle angle in arcsec, inputs in degrees."""
    a = np.sin(np.deg2rad(dec2 - dec1) / 2)**2
    b = np.cos(np.deg2rad(dec1)) * np.cos(np.deg2rad(dec2))
    c = np.sin(np.deg2rad(ra2 - ra1) / 2)**2
    return 7200 * np.rad2deg(np.arcsin(np.sqrt(np.clip(a + b*c, 0, 1))))


def geometry(x, sample, q):
    u, v, w, z = (x[k] for k in ('ra1', 'dec1', 'ra2', 'dec2'))
    theta = 3600 * x['pairdistance']
    diff = np.abs(arcsec(u, v, w, z) - theta)
    error = diff
    tests = {'raw_angle_within_1mas': diff <= 0.001,
             'G1_gt_G2': x['phot_g_mean_mag1'] > x['phot_g_mean_mag2'],
             'missing_G': ~np.isfinite(x['phot_g_mean_mag1'] + x['phot_g_mean_mag2']),
             'theta_below_half_arcsec': theta < 0.5,
             'bad_theta': ~np.isfinite(theta),
             'bad_parallax1': ~np.isfinite(x['parallax1']) | (x['parallax1'] <= 0)}
    if sample == 'shift':
        a = u + 0.5 / np.cos(np.deg2rad(v))
        b = w + 0.5 / np.cos(np.deg2rad(z))
        d1 = np.abs(arcsec(a, v, w, z) - theta)
        d2 = np.abs(arcsec(u, v, b, z) - theta)
        error = np.minimum(d1, d2)
        tests.update(shift1_only=(d1 <= 0.001) & (d2 > 0.001),
                     shift2_only=(d2 <= 0.001) & (d1 > 0.001),
                     either_ambiguous=(d1 <= 0.001) & (d2 <= 0.001))
    tests['basic_angle_fail'] = miss = ~(error <= 0.001)
    tests['basic_angle_fail_Q'] = miss & q
    peaks = {}
    if sample == 'shift':
        # Exploratory. Also move the shifted star 0.5 deg toward the
        # equator if |declination| > 88 deg. Use original dec in sec(dec).
        def pole(dec):
            return np.where(np.abs(dec) > 88, 0.5 * np.sign(dec), 0.)

        neg1 = np.abs(arcsec(2*u - a, v, w, z) - theta)
        neg2 = np.abs(arcsec(u, v, 2*w - b, z) - theta)
        tests['negative_RA_match'] = np.minimum(neg1, neg2) <= 0.001
        e1 = np.abs(arcsec(a, v - pole(v), w, z) - theta)
        e2 = np.abs(arcsec(u, v, b, z - pole(z)) - theta)
        error = np.minimum(e1, e2)
        polar = np.abs(np.where(e1 < e2, v, z)) > 88
        wrong1 = np.abs(arcsec(a, v + pole(v), w, z) - theta)
        wrong2 = np.abs(arcsec(u, v, b, z + pole(z)) - theta)
        tests.update(polar=polar, polar_differs_from_fail=polar ^ miss,
                     polar_shift1=polar & (e1 < e2),
                     polar_shift2=polar & (e2 < e1),
                     wrong_sign_recovers_miss=miss & (np.minimum(wrong1, wrong2) <= 0.001),
                     final_both_match=np.maximum(e1, e2) <= 0.001)
        if polar.any():
            dec = np.abs(np.where(e1 < e2, v, z))
            peaks['min_polar_abs_dec'] = float(dec[polar].min())
        if (~polar).any():
            peaks['max_nonpolar_abs_dec'] = float(np.abs(np.where(e1 < e2, v, z))[~polar].max())

    tests['final_angle_fail'] = ~(error <= 0.001)
    peaks['final_angle_residual_arcsec'] = float(error.max())
    basic = 1000 * theta / x['parallax1']
    delta = np.abs(x['sep_AU'] - basic)
    peaks['basic_s_abs_error_au'] = float(delta.max())
    peaks['max_s_au'] = float(x['sep_AU'].max())
    tests['above_1pc'] = x['sep_AU'] > 648000 / np.pi
    tests['s_basic_fail'] = ~(delta <= 1e-6)
    changes = np.searchsorted(EDGES, basic, side='right') != np.searchsorted(
        EDGES, x['sep_AU'], side='right')
    tests.update(changed_bins=changes, changed_bins_Q=changes & q,
                 changed_across_200k=changes & ((basic >= 200000) != (x['sep_AU'] >= 200000)))
    factor = np.pi * 206265 / 648000 if sample == 'shift' else 1.
    residual = np.abs(x['sep_AU'] - basic * factor)
    tests['s_final_fail'] = ~(residual <= 1e-6)
    peaks['final_s_abs_error_au'] = float(residual.max())
    return {k: int(np.count_nonzero(t)) for k, t in tests.items()}, peaks


def fingerprint(ids):
    """Two ordered int64 IDs per row; retain repeated keys, sort lexically by ID."""
    ordered = ids[np.lexsort((ids[:, 1], ids[:, 0]))].astype('<i8')
    repeats = np.count_nonzero((ordered[1:] == ordered[:-1]).all(axis=1))
    return int(repeats), hashlib.sha256(ordered.tobytes()).hexdigest()


def census(directory, sample):
    n = ARCHIVES[sample][3]
    keys = np.empty((n, 2), dtype=np.int64)
    keep = np.zeros(n, dtype=bool)
    counts = np.zeros((BINS + 1, len(STAGES)), dtype=np.int64)
    patches = np.zeros((len(STAGES), BINS + 1, SKY), dtype=np.int64)
    summary = {}
    peaks = {}
    pos = 0
    for x in chunks(directory, sample):
        i, masks = classify(x)
        stop = pos + len(i)
        keys[pos:stop] = np.sort(np.stack((x['source_id1'], x['source_id2']), axis=1))
        keep[pos:stop] = q = masks[3]
        pos = stop
        region = sky(x['ra1'], x['dec1'])
        for j, mask in enumerate(masks):
            counts[:, j] += np.bincount(i[mask], minlength=BINS + 1)
            np.add.at(patches[j], (i[mask], region[mask]), 1)
        geo, maxima = geometry(x, sample, q)
        for name, val in geo.items():
            summary[name] = summary.get(name, 0) + val
        for name, val in maxima.items():
            op = min if name.startswith('min_') else max
            peaks[name] = op(peaks.get(name, val), val)
    check(n == pos == counts[:, 0].sum(), 'Incomplete denominator')
    check(np.all(np.diff(counts, axis=1) <= 0), 'Non-nested counts')
    check(np.array_equal(counts, patches.sum(axis=2).T), 'Sky totals disagree')
    dup, digest = fingerprint(keys)
    dup_q, digest_q = fingerprint(keys[keep])
    summary.update(rows=n, invalid_s=int(counts[-1, 0]),
                   self_pairs=int(np.sum(keys[:, 0] == keys[:, 1])),
                   extra_pair_rows=dup, extra_pair_rows_Q=dup_q,
                   unique_sources=int(np.unique(keys).size),
                   sorted_key_sha256=digest, sorted_key_sha256_Q=digest_q,
                   extrema={k: float('%.9g' % v) for k, v in peaks.items()})
    return counts, patches, summary, keys, keep


def ratio(a, b):
    return float(a) / float(b) if b else None


def omissions(s, m):
    """Paired deletions. Return sensitivity range, not confidence limits."""
    vals = [ratio(s.sum() - x, m.sum() - y) for x, y in zip(s, m)]
    valid = [v for v in vals if v is not None]
    return len(valid), min(valid, default=None), max(valid, default=None)


def tabulate(main, shift):
    labels = ['s_lower_au', 's_upper_au']
    for stage in STAGES:
        labels.extend([stage + '_main', stage + '_shift', stage + '_ratio'])
    for stage in STAGES[1:]:
        labels.extend(['lost_at_' + stage + '_' + k for k in ('main', 'shift')])
    yield labels + ['Q_regions_defined', 'Q_leave_min', 'Q_leave_max']
    m, pm = main[:2]
    s, ps = shift[:2]
    for i in range(BINS + 1):
        edge = [int(EDGES[i]), int(EDGES[i+1]) if i < BINS-1 else 'inf'] if i < BINS else ['invalid', '']
        row = []
        for a, b in zip(m[i], s[i]):
            row.extend([a, b, ratio(b, a)])
        for dm, ds in zip(-np.diff(m[i]), -np.diff(s[i])):
            row.extend([dm, ds])
        yield edge + row + list(omissions(ps[3, i], pm[3, i]))


def mix(main, shift):
    """Exploratory standardization. Use either stage as the reference population."""
    yield ['from', 'to', 'deleted_region', 'defined_bins', 'ratio_before',
           'after_at_before_weights', 'ratio_after', 'before_at_after_weights',
           'within_at_before_weights', 'composition_at_after_rates',
           'within_at_after_weights', 'composition_at_before_rates']
    for i, j in [(1, 2), (2, 3), (3, 4), (4, 5), (1, 3)]:
        for omit in [None] + list(range(SKY)):
            tables = []
            for sample in (main, shift):
                totals = sample[0][:BINS, [i, j]].T
                if omit is not None:
                    totals = totals - sample[1][[i, j], :BINS, omit]
                tables.append(totals)
            (ma, mb), (sa, sb) = tables
            ok = (ma > 0) & (mb > 0)
            row = [STAGES[i], STAGES[j], 'none' if omit is None else omit, int(ok.sum())]
            if not ok.all():
                yield row + [None]*8
                continue
            wa, wb = ma / ma.sum(), mb / mb.sum()
            ra, rb = sa / ma, sb / mb
            before, at_a, after, at_b = wa@ra, wa@rb, wb@rb, wb@ra
            yield row + [before, at_a, after, at_b, at_a-before, after-at_a,
                         after-at_b, at_b-before]


def compare_keys(main, shift):
    result = {}
    for suffix in ('all', 'Q'):
        m, s = [x[3] if suffix == 'all' else x[3][x[4]] for x in (main, shift)]
        pairs = np.dtype([('lo', 'i8'), ('hi', 'i8')])
        result[suffix + '_common_stars'] = int(np.intersect1d(m, s).size)
        result[suffix + '_common_pairs'] = int(np.intersect1d(m.view(pairs), s.view(pairs)).size)
    return result


def test():
    n = 13
    x = {k: np.full(n, 60.) for k in COLUMNS}
    for tag in ('1', '2'):
        x['ruwe'+tag][:] = 1
        x['astrometric_params_solved'+tag][:] = 31
    x['sep_AU'][:] = [1000, 0, np.inf, -4, 999, 999, 999, 999, 999, 999, 999, 999, 200000]
    x['pairdistance'][:] = 0.5 / 3600
    x['pairdistance'][4] = 0.49 / 3600
    x['parallax_over_error1'][5] = 20
    x['parallax_over_error2'][6] = np.nan
    x['ruwe1'][7] = 0
    x['ruwe2'][8] = 1.4
    x['ruwe1'][9] = np.nan
    x['astrometric_params_solved2'][10] = 95
    x['parallax_over_error1'][11] = 50
    idx, masks = classify(x)
    check(list(idx[:4]) == [1, BINS, BINS, BINS] and idx[-1] == BINS-1, 'edges')
    check([int(t.sum()) for t in masks] == [13, 9, 7, 4, 3, 2], 'selection')
    check(list(sky(np.array([0., 360., 359.9]), np.array([-90., 90., 90.]))) == [0, 60, 71], 'sky')
    check(omissions(np.array([1, 2]), np.array([0, 4])) == (1, 0.5, 0.5), 'denominators')
    check(abs(arcsec(359.75, 0., 0.25, 0.) - 1800) < 1e-8, 'angular wrap')
    # Near the pole, apply the shift to the fainter source at RA=359.5 deg.
    for tag in ('1', '2'):
        x['phot_g_mean_mag' + tag][:] = int(tag)
    x['ra1'][:] = 29.
    x['dec1'][:] = 88.4
    x['ra2'][:] = 359.5
    x['dec2'][:] = 89.
    target = arcsec(29., 88.4, 359.5 + 0.5/np.cos(np.deg2rad(89.)), 88.5)
    x['pairdistance'][:] = target / 3600
    x['sep_AU'][:] = target * 1000 / 60 * np.pi * 206265 / 648000
    stats, _ = geometry(x, 'shift', masks[3])
    check(stats['basic_angle_fail'] == stats['polar_shift2'] == n
          and stats['final_angle_fail'] == stats['s_final_fail'] == 0, 'polar case')
    print('Boundary tests passed.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path, nargs='?')
    p.add_argument('output', type=Path, nargs='?')
    p.add_argument('--test', action='store_true')
    args = p.parse_args()
    test()
    if args.test:
        return
    if args.data is None or args.output is None:
        p.error('Specify DATA_DIRECTORY and OUTPUT_DIRECTORY, or use --test.')
    results = {}
    for key in ARCHIVES:
        results[key] = census(args.data, key)
        print(key, results[key][0].sum(axis=0), flush=True)
    args.output.mkdir(parents=True, exist_ok=True)
    for filename, fn in [('counts.csv', tabulate), ('mix.csv', mix)]:
        with (args.output / filename).open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            for row in fn(results['main'], results['shift']):
                writer.writerow([format(x, '.10g') if isinstance(x, (float, np.floating))
                                 else x for x in row])
    with (args.output / 'sky.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['bin_index', 'region'] +
                        [a+'_'+b for a in STAGES for b in ('main', 'shift')])
        for i in range(BINS):
            for j in range(SKY):
                writer.writerow([i, j] + [results[k][1][z, i, j] for z in range(len(STAGES))
                                          for k in ('main', 'shift')])
    checks = {k: v[2] for k, v in results.items()}
    checks['overlap'] = compare_keys(results['main'], results['shift'])
    with (args.output / 'checks.json').open('w', encoding='utf-8') as f:
        json.dump(checks, f, sort_keys=True, indent=2, allow_nan=False)
        f.write('\n')


if __name__ == '__main__':
    main()
