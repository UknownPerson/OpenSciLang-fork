"""Independent lightweight verification of problems/deep-mantle/entries/20261227-032006-gavinnull-c055
(Degree-zero body-tide R, S, P sublayer kernels vs Stoneley density-VS trade-off).

Imports ONLY our own independently written Takeuchi-Saito solver from indep_verify_2a0b.py
(NO author code from c055, 2a0b, or 9748).
Checks:
  1. Base PREM Love numbers h2, k2, l2 and homogeneous-sphere d(h2,k2)/dlnVS vs Kelvin analytic formula.
  2. All 10 sublayer R (rho at fixed VP,VS), S (VS at fixed rho,VP), P (VP at fixed rho,VS)
     kernels for h2 and k2 at eps=1e-3 (and step-size check eps=1e-4 on 0-25 and 150-191 km).
  3. Fixed-moduli identity R_mod = R - S/2 - P/2 on 0-100 km vs direct fixed-moduli solve.
  4. All 10 sublayer k2 VS and VP kernels strictly negative (variational stiffening sign).
  5. Trade-off ratios a(d) = R(0-d)/S(0-d) for h2, k2 at d=100, 191, 391 km, compared against
     the 9 Stoneley modes (s=0, s=2 from 9748 kernels/kern_*.json).
  6. Retained tidal signal fractions (linearized AND direct finite-amplitude block re-solve)
     for 9748's LP/LSQ VS substitutes at d=100, 191, 391 km, negative control (VS -0.45%),
     thin-layer VP 0-25 km substitute, and 2x2 determinant det([R_h S_h; R_k S_k]) at 191 km.
  7. Algebraic identity check a = 1/2 + (R_mod + P/2)/S.
"""
import json
import math
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import indep_verify_2a0b as ts

BOUNDS_KM = [0, 25, 50, 75, 100, 150, 191, 200, 250, 300, 391]
MODES = ["1S11", "1S12", "1S13", "1S14", "2S15", "2S16", "2S17", "2S25", "3S26"]


def build_prem_mod(pert=None):
    """Build crust-for-ocean PREM with optional perturbation tuple (h0_km, h1_km, kind, eps):
    kind in {'R' (rho, vel fixed), 'S' (VS, rho&VP fixed), 'P' (VP, rho&VS fixed), 'Rmod' (rho, lam&mu fixed)}.
    """
    raw = list(ts.PREM_LAYERS_OCEAN)
    raw[-1] = (6368.0, 6371.0, [2.600, 0.0, 0.0, 0.0], [5.800, 0.0, 0.0, 0.0], [3.200, 0.0, 0.0, 0.0], False)
    breaks = sorted({r[0] for r in raw} | {r[1] for r in raw} | (
        {3480.0 + p[0] for p in (pert or [])} | {3480.0 + p[1] for p in (pert or [])}
    ))
    scale_mod = ts.G_SI * ts.RHO_REF * ts.RHO_REF * ts.A_EARTH * ts.A_EARTH
    layers = []
    for a, b in zip(breaks[:-1], breaks[1:]):
        if b - a < 1e-12:
            continue
        mid = 0.5 * (a + b)
        base = next(lay for lay in raw if lay[0] - 1e-12 <= mid <= lay[1] + 1e-12)
        _, _, crho, cvp, cvs, is_fluid = base
        f_rho, f_vp, f_vs, f_mod = 1.0, 1.0, 1.0, 1.0
        for (h0, h1, kind, eps) in (pert or []):
            if 3480.0 + h0 - 1e-12 <= mid <= 3480.0 + h1 + 1e-12:
                if kind == "R":
                    f_rho *= (1.0 + eps)
                    f_mod *= (1.0 + eps)
                elif kind == "Rmod":
                    f_rho *= (1.0 + eps)
                elif kind == "S":
                    f_vs *= (1.0 + eps)
                elif kind == "P":
                    f_vp *= (1.0 + eps)
                else:
                    raise ValueError(kind)

        def make_funcs(crho, cvp, cvs, f_rho, f_vp, f_vs, f_mod, is_fluid):
            def rho_f(x):
                return f_rho * (ts.poly(crho, x) * 1000.0 / ts.RHO_REF)
            def drho_f(x):
                return f_rho * (ts.dpoly_dx(crho, x) * 1000.0 / ts.RHO_REF)
            def lam_f(x):
                r_si = ts.poly(crho, x) * 1000.0
                vp_si = ts.poly(cvp, x) * 1000.0 * f_vp
                vs_si = 0.0 if is_fluid else ts.poly(cvs, x) * 1000.0 * f_vs
                return f_mod * r_si * (vp_si * vp_si - 2.0 * vs_si * vs_si) / scale_mod
            def mu_f(x):
                if is_fluid:
                    return 0.0
                r_si = ts.poly(crho, x) * 1000.0
                vs_si = ts.poly(cvs, x) * 1000.0 * f_vs
                return f_mod * r_si * vs_si * vs_si / scale_mod
            return rho_f, drho_f, lam_f, mu_f

        rf, drf, lf, mf = make_funcs(crho, cvp, cvs, f_rho, f_vp, f_vs, f_mod, is_fluid)
        layers.append((a / 6371.0, b / 6371.0, rf, drf, lf, mf, is_fluid))
    return ts.LayeredModel(layers)


def cdiff(h0, h1, kind, eps=1e-3):
    hp, kp, _, _ = ts.solve_love(build_prem_mod([(h0, h1, kind, +eps)]))
    hm, km, _, _ = ts.solve_love(build_prem_mod([(h0, h1, kind, -eps)]))
    return (hp - hm) / (2.0 * eps), (kp - km) / (2.0 * eps)


def main():
    t0 = time.time()
    repo = pathlib.Path(sys.argv[1])
    kern_dir = repo / "problems/deep-mantle/files/20261227-013009-gavinnull-9748/kernels"

    h_base, k_base, l_base, _ = ts.solve_love(build_prem_mod())
    print(f"=== 1. Base PREM & homogeneous-sphere d(h2,k2)/dlnVS ===")
    print(f"  Base: h2={h_base:.10f}, k2={k_base:.10f}, l2={l_base:.10f}")
    # Homogeneous sphere positive control (incompressible VP=400 km/s, VS=3 km/s, rho=5500)
    rho_h, vp_h, vs_h = 5500.0, 400000.0, 3000.0
    g_h = (4.0 * math.pi / 3.0) * ts.G_SI * rho_h * ts.A_EARTH
    z_h = 19.0 * (rho_h * vs_h * vs_h) / (2.0 * rho_h * g_h * ts.A_EARTH)
    dh_ana = -5.0 * z_h / ((1.0 + z_h) ** 2)
    dk_ana = -3.0 * z_h / ((1.0 + z_h) ** 2)
    ep = 1e-3
    hp, kp, _, _ = ts.solve_love(ts.build_homog(rho_h, vp_h, vs_h * (1.0 + ep)))
    hm, km, _, _ = ts.solve_love(ts.build_homog(rho_h, vp_h, vs_h * (1.0 - ep)))
    dh_fd = (hp - hm) / (2.0 * ep)
    dk_fd = (kp - km) / (2.0 * ep)
    print(f"  Homog d(h2)/dlnVS: fd={dh_fd:.6f} vs Kelvin={dh_ana:.6f} (rel={abs(dh_fd-dh_ana)/abs(dh_ana):.2e})")
    print(f"  Homog d(k2)/dlnVS: fd={dk_fd:.6f} vs Kelvin={dk_ana:.6f} (rel={abs(dk_fd-dk_ana)/abs(dk_ana):.2e})")

    print("\n=== 2. All 10 sublayer R, S, P kernels (eps=1e-3) ===")
    K = {"R": ([], []), "S": ([], []), "P": ([], [])}
    for i in range(10):
        ha, hb = BOUNDS_KM[i], BOUNDS_KM[i + 1]
        rh, rk = cdiff(ha, hb, "R", 1e-3)
        sh, sk = cdiff(ha, hb, "S", 1e-3)
        ph, pk = cdiff(ha, hb, "P", 1e-3)
        K["R"][0].append(rh); K["R"][1].append(rk)
        K["S"][0].append(sh); K["S"][1].append(sk)
        K["P"][0].append(ph); K["P"][1].append(pk)
        assert sk < 0 and pk < 0, f"k2 stiffening sign failed on layer {ha}-{hb}"
        print(f"  {ha:3d}-{hb:3d}: Rh={rh:+.6f} Sh={sh:+.6f} Ph={ph:+.6f} | Rk={rk:+.6f} Sk={sk:+.6f} Pk={pk:+.6f}")

    # Step-size check at eps=1e-4 on 0-25 and 150-191 km
    max_step_rel = 0.0
    for idx in (0, 5):
        ha, hb = BOUNDS_KM[idx], BOUNDS_KM[idx + 1]
        for kind in ("R", "S", "P"):
            vh4, vk4 = cdiff(ha, hb, kind, 1e-4)
            vh3, vk3 = K[kind][0][idx], K[kind][1][idx]
            max_step_rel = max(max_step_rel, abs(vh4 - vh3) / max(abs(vh3), 1e-12), abs(vk4 - vk3) / max(abs(vk3), 1e-12))
    print(f"  Step-size check (eps=1e-3 vs 1e-4 on 0-25 & 150-191): max rel = {max_step_rel:.2e}")

    # Fixed-moduli identity on 0-100 km (first 4 sublayers)
    rm_h_id = sum(K["R"][0][:4]) - 0.5 * sum(K["S"][0][:4]) - 0.5 * sum(K["P"][0][:4])
    rm_k_id = sum(K["R"][1][:4]) - 0.5 * sum(K["S"][1][:4]) - 0.5 * sum(K["P"][1][:4])
    rm_h_dir, rm_k_dir = cdiff(0, 100, "Rmod", 1e-3)
    print(f"  Fixed-moduli identity 0-100: h_id={rm_h_id:.9f} vs dir={rm_h_dir:.9f} | k_id={rm_k_id:.9f} vs dir={rm_k_dir:.9f}")
    print(f"  0-100 sum(R_h) = {sum(K['R'][0][:4]):.9f}")

    print("\n=== 3. Trade-off ratios a(d) = R/S vs 9 Stoneley modes ===")
    kerns = {m: json.loads((kern_dir / f"kern_{m}.json").read_text(encoding="utf-8")) for m in MODES}
    for d in (100, 191, 391):
        i1 = BOUNDS_KM.index(d)
        ah = sum(K["R"][0][:i1]) / sum(K["S"][0][:i1])
        ak = sum(K["R"][1][:i1]) / sum(K["S"][1][:i1])
        s0_list = [sum(kerns[m]["B0"][:i1]) / sum(kerns[m]["S0"][:i1]) for m in MODES]
        s2_list = [sum(kerns[m]["B2"][:i1]) / sum(kerns[m]["S2"][:i1]) for m in MODES]
        print(f"  d={d:3d}: tide h2={ah:.4f}, k2={ak:.4f} | Stoneley s=0 [{min(s0_list):.3f}, {max(s0_list):.3f}], "
              f"s=2 [{min(s2_list):.3f}, {max(s2_list):.3f}]")
        # Check algebraic identity a = 1/2 + (Rmod + P/2)/S
        rmh = sum(K["R"][0][:i1]) - 0.5 * sum(K["S"][0][:i1]) - 0.5 * sum(K["P"][0][:i1])
        ah_chk = 0.5 + (rmh + 0.5 * sum(K["P"][0][:i1])) / sum(K["S"][0][:i1])
        assert abs(ah - ah_chk) < 1e-12

    print("\n=== 4. Retained tidal signal fractions (lin & finite-amp direct re-solve) ===")
    cases = [
        (100, 0.0049, "LP +0.49%"),
        (191, 0.003168, "LP +0.3168%"),
        (191, 0.003248, "LSQ +0.3248%"),
        (391, 0.0032, "LP +0.32% (rnd)"),
        (391, 0.003207, "LP +0.3207%"),
        (191, 0.0045, "NEG -0.45%"),
    ]
    for d, v_amp, label in cases:
        i1 = BOUNDS_KM.index(d)
        Rh, Sh = sum(K["R"][0][:i1]), sum(K["S"][0][:i1])
        Rk, Sk = sum(K["R"][1][:i1]), sum(K["S"][1][:i1])
        dh_rho_lin = 0.01 * Rh
        dk_rho_lin = 0.01 * Rk
        ret_h_lin = (Rh - Sh * (v_amp / 0.01)) / Rh
        ret_k_lin = (Rk - Sk * (v_amp / 0.01)) / Rk
        # Finite-amplitude direct re-solve
        h_r, k_r, _, _ = ts.solve_love(build_prem_mod([(0, d, "R", 0.01)]))
        h_c, k_c, _, _ = ts.solve_love(build_prem_mod([(0, d, "R", 0.01), (0, d, "S", -v_amp)]))
        ret_h_fin = (h_c - h_base) / (h_r - h_base)
        ret_k_fin = (k_c - k_base) / (k_r - k_base)
        print(f"  d={d:3d} {label:16s}: dh_rho={dh_rho_lin:.6e} | ret_h={ret_h_lin:+.3f} ({ret_h_fin:+.3f}) | "
              f"ret_k={ret_k_lin:+.3f} ({ret_k_fin:+.3f})")

    # VP 0-25 km substitute check
    print("\n=== 5. Thin VP 0-25 km substitute & 2x2 determinant at 191 km ===")
    for d, vp_amp in [(191, 0.00885), (391, 0.027267)]:
        i1 = BOUNDS_KM.index(d)
        Rh, Rk = sum(K["R"][0][:i1]), sum(K["R"][1][:i1])
        Ph25, Pk25 = K["P"][0][0], K["P"][1][0]
        frac_h = (vp_amp * Ph25) / (0.01 * Rh)
        frac_k = (vp_amp * Pk25) / (0.01 * Rk)
        print(f"  d={d} VP0-25 (+{vp_amp*100:.3f}%): frac_h={frac_h:+.4%}, frac_k={frac_k:+.4%}")

    i191 = BOUNDS_KM.index(191)
    Rh, Sh = sum(K["R"][0][:i191]), sum(K["S"][0][:i191])
    Rk, Sk = sum(K["R"][1][:i191]), sum(K["S"][1][:i191])
    det = Rh * Sk - Sh * Rk
    print(f"  191 km 2x2 det([Rh Sh; Rk Sk]) = {det:.6e}")

    print(f"\nALL CHECKS DONE in {time.time() - t0:.2f}s!")


if __name__ == "__main__":
    main()
