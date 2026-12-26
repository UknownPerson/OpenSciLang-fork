"""Independent recount for the wide-shift-audit record (wide-binaries topic).

Reads the two gzipped FITS tables of El-Badry, Rix & Heintz (2021), Zenodo 4435257,
with a small self-written FITS binary-table stream parser (zlib + numpy, no astropy),
applies cumulative selections, bins by sep_AU and writes integer counts plus checks.
Usage: python verify.py MAIN.fits.gz SHIFT.fits.gz OUT.json
"""
import hashlib
import json
import sys
import zlib

import numpy as np

EDGES_KAU = [0, 1, 2, 5, 10, 20, 30, 50, 100, 200]
EDGES = np.array(EDGES_KAU, float) * 1000.0  # au, left-closed right-open; last bin open-ended
NB = len(EDGES)
COLS = ['source_id1', 'source_id2', 'ra1', 'ra2', 'dec1', 'dec2', 'parallax1', 'parallax2',
        'parallax_error1', 'parallax_error2',
        'parallax_over_error1', 'parallax_over_error2', 'ruwe1', 'ruwe2',
        'astrometric_params_solved1', 'astrometric_params_solved2',
        'phot_g_mean_mag1', 'phot_g_mean_mag2', 'pairdistance', 'sep_AU']
FMT = {'K': ('>i8', 8), 'D': ('>f8', 8), 'E': ('>f4', 4), 'I': ('>i2', 2), 'J': ('>i4', 4),
       'L': ('u1', 1), 'B': ('u1', 1), 'A': ('S', 1)}


class Stream:
    def __init__(self, path):
        self.f = open(path, 'rb')
        self.d = zlib.decompressobj(31)
        self.buf = bytearray()
        self.eof = False

    def read(self, n):
        while len(self.buf) < n and not self.eof:
            raw = self.f.read(1 << 24)
            if not raw:
                self.buf += self.d.flush()
                self.eof = True
            else:
                self.buf += self.d.decompress(raw)
        out = bytes(self.buf[:n])
        del self.buf[:n]
        return out


def header(s):
    cards = {}
    order = []
    while True:
        blk = s.read(2880).decode('ascii')
        assert len(blk) == 2880
        done = False
        for i in range(0, 2880, 80):
            c = blk[i:i + 80]
            k = c[:8].strip()
            if k == 'END':
                done = True
                break
            if c[8:10] == '= ':
                v = c[10:].split('/')[0].strip() if not c[10:].strip().startswith("'") else c[10:].split("'")[1]
                cards[k] = v.strip()
                order.append(k)
        if done:
            return cards


def open_table(path):
    s = Stream(path)
    h0 = header(s)
    assert int(h0['NAXIS']) == 0
    h = header(s)
    assert h['XTENSION'] == 'BINTABLE' and int(h['PCOUNT']) == 0
    nf, w, nrow = int(h['TFIELDS']), int(h['NAXIS1']), int(h['NAXIS2'])
    names, formats, offsets, off = [], [], [], 0
    for i in range(1, nf + 1):
        t = h['TFORM%d' % i]
        rep = int(t[:-1]) if len(t) > 1 else 1
        code = t[-1]
        dt, size = FMT[code]
        assert 'TSCAL%d' % i not in h and 'TZERO%d' % i not in h
        if code == 'A':
            dt = 'S%d' % rep
        else:
            assert rep == 1
        names.append(h['TTYPE%d' % i])
        formats.append(dt)
        offsets.append(off)
        off += size * rep
    assert off == w, (off, w)
    nulls = {h['TTYPE%d' % i]: h['TNULL%d' % i] for i in range(1, nf + 1) if 'TNULL%d' % i in h}
    dtype = np.dtype({'names': names, 'formats': formats, 'offsets': offsets, 'itemsize': w})
    return s, dtype, nrow, nulls


def chunks(path, nper=50000):
    s, dtype, nrow, nulls = open_table(path)
    assert not any(c in nulls for c in COLS), nulls
    done = 0
    while done < nrow:
        n = min(nper, nrow - done)
        raw = s.read(n * dtype.itemsize)
        a = np.frombuffer(raw, dtype=dtype, count=n)
        yield {c: a[c].astype(np.int64 if a[c].dtype.kind == 'i' else np.float64) for c in COLS}
        done += n
    rest = s.read(1 << 20)
    assert len(rest) < 2880 and set(rest) <= {0}, len(rest)


def hav(ra1, de1, ra2, de2):
    r1, d1, r2, d2 = map(np.radians, (ra1, de1, ra2, de2))
    x = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((r2 - r1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.minimum(x, 1.0)))) * 3600.0


def binidx(sep):
    ok = np.isfinite(sep) & (sep > 0)
    b = np.searchsorted(EDGES, np.where(ok, sep, 0.0), side='right') - 1
    return np.where(ok, b, NB)  # NB = invalid separation


def run(path, shifted):
    steps = ['raw', 'A', 'P', 'Q', 'F', 'H']
    variants = ['Q_le14', 'P_ratio', 'P_ge20', 'Bclosedright_Q', 'F_noQ', 'onlyF_A']
    cnt = {k: np.zeros(NB + 1, np.int64) for k in steps + variants}
    sky = {k: np.zeros((72, NB + 1), np.int64) for k in ('P', 'Q', 'F')}
    keys_all, keys_q, stars_all, stars_q = [], [], [], []
    geo = {}
    nrow = 0
    worst = {}

    def add(k, v):
        geo[k] = geo.get(k, 0) + int(v)

    for c in chunks(path):
        n = len(c['sep_AU'])
        nrow += n
        sep = c['sep_AU']
        b = binidx(sep)
        theta = c['pairdistance'] * 3600.0
        A = np.isfinite(sep) & (sep > 0) & np.isfinite(theta) & (theta >= 0.5)
        poe1, poe2 = c['parallax_over_error1'], c['parallax_over_error2']
        P = A & np.isfinite(poe1) & np.isfinite(poe2) & (poe1 > 20) & (poe2 > 20)
        r1, r2 = c['ruwe1'], c['ruwe2']
        qq = np.isfinite(r1) & np.isfinite(r2) & (r1 > 0) & (r2 > 0)
        Q = P & qq & (r1 < 1.4) & (r2 < 1.4)
        f5 = (c['astrometric_params_solved1'] == 31) & (c['astrometric_params_solved2'] == 31)
        F = Q & f5
        H = F & (poe1 > 50) & (poe2 > 50)
        masks = {'raw': np.ones(n, bool), 'A': A, 'P': P, 'Q': Q, 'F': F, 'H': H}
        # variants used as sensitivity / negative controls
        masks['Q_le14'] = P & qq & (r1 <= 1.4) & (r2 <= 1.4)
        rr1 = c['parallax1'] / c['parallax_error1']
        rr2 = c['parallax2'] / c['parallax_error2']
        masks['P_ratio'] = A & np.isfinite(rr1) & np.isfinite(rr2) & (rr1 > 20) & (rr2 > 20)
        masks['P_ge20'] = A & np.isfinite(poe1) & np.isfinite(poe2) & (poe1 >= 20) & (poe2 >= 20)
        masks['F_noQ'] = P & f5
        masks['onlyF_A'] = A & f5
        for k, m in masks.items():
            cnt[k] += np.bincount(b[m], minlength=NB + 1)
        # right-closed bins for Q (negative/sensitivity control on bin convention)
        okb = np.isfinite(sep) & (sep > 0)
        bc = np.searchsorted(EDGES, np.where(okb, sep, 0.0), side='left') - 1
        bc = np.where(okb, np.maximum(bc, 0), NB)
        cnt['Bclosedright_Q'] += np.bincount(bc[Q], minlength=NB + 1)
        # sky regions: 12 RA strips x 6 equal-area sin(dec) bands, star 1
        ira = np.clip(np.floor(c['ra1'] / 30.0).astype(int), 0, 11)
        ide = np.clip(np.floor((np.sin(np.radians(c['dec1'])) + 1.0) * 3.0).astype(int), 0, 5)
        reg = ira * 6 + ide
        for k in sky:
            np.add.at(sky[k], (reg[masks[k]], b[masks[k]]), 1)
        # pair structure
        s1, s2 = c['source_id1'], c['source_id2']
        lo, hi = np.minimum(s1, s2), np.maximum(s1, s2)
        keys_all.append(np.stack([lo, hi], 1))
        keys_q.append(np.stack([lo[Q], hi[Q]], 1))
        stars_all.append(np.concatenate([s1, s2]))
        stars_q.append(np.concatenate([s1[Q], s2[Q]]))
        add('self_pairs', np.sum(s1 == s2))
        add('g1_gt_g2', np.sum(c['phot_g_mean_mag1'] > c['phot_g_mean_mag2']))
        add('theta_lt_0p5', np.sum(np.isfinite(theta) & (theta < 0.5)))
        # geometry: stored coordinates vs pairdistance
        ra1, ra2, d1, d2 = c['ra1'], c['ra2'], c['dec1'], c['dec2']
        tol = 1e-3
        h0 = hav(ra1, d1, ra2, d2)
        m0 = np.abs(h0 - theta) < tol
        add('geo_direct', m0.sum())
        if shifted:
            dra1 = 0.5 / np.cos(np.radians(d1))
            dra2 = 0.5 / np.cos(np.radians(d2))
            opts = {
                'shift1_plus': hav(ra1 + dra1, d1, ra2, d2),
                'shift2_plus': hav(ra1, d1, ra2 + dra2, d2),
                'shift1_minus': hav(ra1 - dra1, d1, ra2, d2),
                'shift2_minus': hav(ra1, d1, ra2 - dra2, d2),
                # near-pole rule: same RA increment, Dec moved 0.5 deg toward equator
                'pole1_eq': hav(ra1 + dra1, d1 - 0.5 * np.sign(d1), ra2, d2),
                'pole2_eq': hav(ra1, d1, ra2 + dra2, d2 - 0.5 * np.sign(d2)),
                'pole1_away': hav(ra1 + dra1, d1 + 0.5 * np.sign(d1), ra2, d2),
                'pole2_away': hav(ra1, d1, ra2 + dra2, d2 + 0.5 * np.sign(d2)),
            }
            mm = {k: np.abs(v - theta) < tol for k, v in opts.items()}
            for k, v in mm.items():
                add('geo_' + k, v.sum())
            ordinary = mm['shift1_plus'] | mm['shift2_plus']
            pole = (mm['pole1_eq'] & (np.abs(d1) > 88)) | (mm['pole2_eq'] & (np.abs(d2) > 88))
            add('geo_ordinary_or_pole', np.sum(ordinary | pole))
            add('geo_pole_only', np.sum(pole & ~ordinary))
            add('geo_pole_only_Q', np.sum(pole & ~ordinary & Q))
            add('geo_both_ordinary', np.sum(mm['shift1_plus'] & mm['shift2_plus']))
            best = np.min(np.stack([np.abs(v - theta) for v in opts.values()]), 0)
            sel = ordinary | pole
            worst['geo_resid_max_matched_arcsec'] = max(worst.get('geo_resid_max_matched_arcsec', 0.0),
                                                        float(best[sel].max()) if sel.any() else 0.0)
        else:
            worst['geo_resid_max_arcsec'] = max(worst.get('geo_resid_max_arcsec', 0.0), float(np.abs(h0 - theta).max()))
        # projected separation: theta[arcsec] * 1000/plx1[mas] au, with/without rounded factor
        sa = theta * 1000.0 / c['parallax1']
        fac = 206265.0 * np.pi / 648000.0
        worst['sepAU_absdiff_plain'] = max(worst.get('sepAU_absdiff_plain', 0.0), float(np.abs(sa - sep).max()))
        worst['sepAU_absdiff_rounded'] = max(worst.get('sepAU_absdiff_rounded', 0.0), float(np.abs(sa * fac - sep).max()))
    ka = np.concatenate(keys_all)
    kq = np.concatenate(keys_q)
    sa_ = np.concatenate(stars_all)
    sq_ = np.concatenate(stars_q)
    geo['dup_pair_keys'] = int(len(ka) - len(np.unique(ka, axis=0)))
    geo['star_reuse'] = int(len(sa_) - len(np.unique(sa_)))
    geo['unique_sources'] = int(len(np.unique(sa_)))
    for nm, k in (('sha_all', ka), ('sha_Q', kq)):
        o = np.lexsort((k[:, 1], k[:, 0]))
        geo[nm] = hashlib.sha256(k[o].astype('<i8').tobytes()).hexdigest()
    out = {'nrow': nrow, 'counts': {k: v.tolist() for k, v in cnt.items()},
           'sky': {k: v.tolist() for k, v in sky.items()}, 'checks': geo, 'max': worst}
    return out, ka, kq, np.unique(sa_), np.unique(sq_)


def main():
    main_path, shift_path, out_path = sys.argv[1:4]
    res = {}
    rm, kam, kqm, sam, sqm = run(main_path, False)
    rs, kas, kqs, sas, sqs = run(shift_path, True)
    res['main'], res['shift'] = rm, rs
    allk = np.concatenate([kam, kas])
    res['cross'] = {
        'common_pairs': int(len(allk) - len(np.unique(allk, axis=0))),
        'shared_stars': int(len(np.intersect1d(sam, sas, assume_unique=True))),
        'shared_stars_Q': int(len(np.intersect1d(sqm, sqs, assume_unique=True))),
    }
    json.dump(res, open(out_path, 'w'), indent=1)
    print(json.dumps(res['cross']), json.dumps(rm['checks']), json.dumps(rs['checks']))


if __name__ == '__main__':
    main()
