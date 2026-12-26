"""One command to fetch (on request), verify and repeat the experiment.
dainuofei, CC BY 4.0. This licence does not relicense third-party inputs.
"""

import argparse
import csv
from pathlib import Path

import inputs
import numpy as np
import response
from modes import R, kernels


def overview(q):
    print(
        "Mode, PREM µHz, nearest gap µHz, s=2 CMB µHz/km, integrated K_rho x .01 (100 191 391 km)"
    )
    for o in q.sol:
        k, h = kernels(o)
        v = [0.01 * (k[2] @ (q.m.w * R * ((q.h > 0) & (q.h < d)))) for d in (100, 191, 391)]
        print(o.name, np.round([o.f, o.gap, h, *v], 6))
    print("max eigensystem residual", max(o.res for o in q.sol))
    print("TX2011 interfaces, km depth", q.db.edges)


def export(folder, q, b, models, root):
    """Export local audit tables only. Never overwrite an existing directory."""
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "kernels.csv").open("x", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["mode", "s", "h_km", "dr_km", "Kp", "Ks", "Krho", "Hcmb"])
        for o in q.sol:
            for s in np.unique(q.s[q.names == o.name]):
                k, H = kernels(o, int(s))
                for h, dr, col in zip(q.h, q.m.w * R, k.T, strict=True):
                    w.writerow([o.name, s, h, dr, *col, H])
    with (folder / "components.csv").open("x", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["mode_s_column", "observed", "published_error", *[f"b{d}" for d in b]])
        w.writerows(zip(q.labels, q.c, q.err, *b.values(), strict=True))
    bg, cr = response.backgrounds(q, root, models)
    with (folder / "backgrounds.csv").open("x", newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["mode_s_column", *bg, "crust_geometry"])
        w.writerows(zip(q.labels[:45], *bg.values(), cr, strict=True))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path, help="directory with local source files")
    p.add_argument("--fetch", action="store_true", help="obtain missing files from listed hosts")
    p.add_argument("--papers", action="store_true", help="include paper checks and five-mode test")
    p.add_argument(
        "--audit", action="store_true", help="mesh, finite difference and angular checks"
    )
    p.add_argument(
        "--export", type=Path, help="new local directory for audit CSVs, not for redistribution"
    )
    p.add_argument("--richards", action="store_true", help="also check local richsup.pdf")
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Disable -O to keep assertions active")
    root = args.root
    inputs.prepare(root, args.fetch, args.papers, args.richards)
    obs = inputs.observations(root)
    inputs.check_maps(root, obs)
    models = inputs.tomographies(root)
    inputs.check_tomography(root, models)
    q = response.assemble(root, inputs.tx2011(root), obs)
    overview(q)
    if args.audit:
        import audit

        audit.audit(q, root, obs)
    b = response.compare(q)
    primary = response.scores(q, root, models, b)
    assert np.array_equal(primary[:, :9].argmin(1), [8, 6, 0, 0])
    if args.export:
        export(args.export, q, b, models, root)
    if args.papers:
        import figures
        import holdout
        import papers

        tables = papers.check(root, q)
        coef, maps, main_default = figures.validate(root, q, models)
        holdout.run(q, root, models, coef, maps, tables[3], main_default, args.export)
    if args.richards:
        import papers

        papers.check_richards(root)
    print("All requested checks completed.")


if __name__ == "__main__":
    main()
