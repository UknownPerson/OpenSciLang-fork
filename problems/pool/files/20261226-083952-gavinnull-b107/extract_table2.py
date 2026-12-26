"""Extract Table 2 of Xiu et al. (2022) from PyMuPDF text dump (one cell per line).
Usage: python extract_table2.py paper.txt table2.tsv"""
import re, sys
lines = [l.strip() for l in open(sys.argv[1], encoding="utf-8")]
i = next(k for k, l in enumerate(lines) if l.startswith("TABLE 2"))
i = lines.index("Depth/cm", i) + 1
out = []
for n in range(1, 43):
    cells = lines[i:i + 11]; i += 11
    assert cells[0] == str(n), (n, cells)
    no, t, S, rho, vb, va, vT, rate, sf, ef, depth = cells
    t = t.replace("−", "-")
    if rate == "—":
        rate = "-"
    else:
        m = re.fullmatch(r"([\d.]+) × 10[–−-](\d+)", rate)
        rate = "%se-%s" % (m.group(1), m.group(2))
    ef = "-" if ef == "—" else ef
    # consistency: vT = vb + va (to 0.01 rounding)
    assert abs(float(vb) + float(va) - float(vT)) <= 0.011, (n, vb, va, vT)
    out.append("\t".join([no, t, vT, rate, sf, ef, depth.replace("–", "-")]))
open(sys.argv[2], "w", encoding="utf-8").write(
    "# No\tT_degC\tvT_permille\trate_per_s\tsigma_f_MPa\tE_f_GPa\tdepth_cm\n" + "\n".join(out) + "\n")
print("rows", len(out))
