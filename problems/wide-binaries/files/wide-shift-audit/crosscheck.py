"""Separate aggregate check via FITS_rec, histogram and Astropy angular_separation.
CC BY 4.0, dainuofei / OpenAI Codex (GPT-6). Same dependencies as audit.py.
Run after audit.py for the two verified Zenodo 4435257 archives.
Usage: python crosscheck.py DATA_DIRECTORY OUTPUT_DIRECTORY
"""
import csv
from fractions import Fraction
import gzip
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from astropy.coordinates import angular_separation
from astropy.io import fits


def calculate(t, shifted):
    def both(name):
        return np.vstack([t[name + '1'], t[name + '2']]).astype(float)

    s = np.asarray(t['sep_AU'], dtype=float)
    theta = t['pairdistance'] * 3600
    p, r = both('parallax_over_error'), both('ruwe')
    tests = [np.ones(len(t), dtype=bool),
             np.isfinite(theta) & (theta >= .5) & np.isfinite(s) & (s > 0),
             (p.min(axis=0) > 20) & np.isfinite(p).all(axis=0),
             (r.max(axis=0) < 1.4) & (r.min(axis=0) > 0),
             (both('astrometric_params_solved') == 31).all(axis=0),
             p.min(axis=0) > 50]
    take = np.cumprod(tests, axis=0).astype(bool)
    limits = [0, 1000, 2000, 5000, 10000, 20000, 30000, 50000, 100000, 200000, np.inf]
    counts = np.array([np.histogram(s[use], bins=limits)[0] for use in take]).T
    ra, dec = np.radians(both('ra')), np.radians(both('dec'))
    if not shifted:
        angles = [angular_separation(ra[0], dec[0], ra[1], dec[1])]
    else:
        angles = []
        for i in (0, 1):
            lon = ra[i] + np.pi / (360 * np.cos(dec[i]))
            lat = dec[i] - np.sign(dec[i]) * np.pi / 360 * (np.abs(dec[i]) > np.radians(88))
            angles.append(angular_separation(lon, lat, ra[1-i], dec[1-i]))
    residual = np.min(np.abs(np.rad2deg(angles) * 3600 - theta), axis=0)
    basic = theta * 1000 / t['parallax1']
    derived = np.radians(theta / 3600) * 206265 * 1000 / t['parallax1'] if shifted else basic
    changed = np.digitize(s, limits) != np.digitize(basic, limits)
    for before, after, q in zip(s[changed], basic[changed], take[3, changed]):
        print(f'Bin change at {before:.7f} -> {after:.7f} au, Q={bool(q)}')
    if not (residual.max() < .001 and np.max(np.abs(s - derived)) < 1.e-6):
        raise ValueError('Separation check failed')
    return counts


def verify_mix(output):
    """Repeat the standardization from just the regional counts, in rationals."""
    with (output / 'sky.csv').open(encoding='utf-8') as f:
        sky = list(csv.DictReader(f))
    with (output / 'mix.csv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if len(sky) != 720 or len(rows) != 365:
        raise ValueError('Unexpected number of regional or reweighted records')
    for row in rows:
        a, b = row['from'], row['to']
        columns = [stage + '_' + cat for stage in (a, b) for cat in ('main', 'shift')]
        counts = [[0] * 10 for _ in columns]
        for patch in sky:
            if patch['region'] != row['deleted_region']:
                for values, key in zip(counts, columns):
                    values[int(patch['bin_index'])] += int(patch[key])
        ma, sa, mb, sb = counts
        first, last = Fraction(sum(sa), sum(ma)), Fraction(sum(sb), sum(mb))
        ab = sum(Fraction(n*v, d) for n, v, d in zip(ma, sb, mb)) / sum(ma)
        ba = sum(Fraction(n*v, d) for n, v, d in zip(mb, sa, ma)) / sum(mb)
        target = [first, ab, last, ba, ab-first, last-ab, last-ba, ba-first]
        for k, value in zip(list(row)[4:], target, strict=True):
            if abs(Fraction(row[k]) - value) > Fraction(1, 10**10):
                raise ValueError('Mix mismatch in ' + k)
    print('All 365 standardizations checked to 1e-10.')


def main(directory, output):
    verify_mix(output)
    with (output / 'counts.csv').open(encoding='utf-8') as stream:
        rows = [r for r in csv.DictReader(stream) if r['s_lower_au'] != 'invalid']
    for sample in ('main', 'shift'):
        name = 'all_columns_catalog' + ('_shift' if sample == 'shift' else '') + '.fits.gz'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'catalog.fits'
            with gzip.open(directory / name) as src, path.open('wb') as dst:
                shutil.copyfileobj(src, dst, 1 << 20)
            with fits.open(path, memmap=True) as hdu:
                counts = calculate(hdu[1].data, sample == 'shift')
        target = np.array([[int(row[key + '_' + sample]) for key in ('rows', 'A', 'P', 'Q', 'F', 'H')]
                           for row in rows])
        if not np.array_equal(counts, target):
            raise ValueError('Disagreement on ' + sample)
        print(sample, 'all 60 counts agree, totals', counts.sum(axis=0))


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
