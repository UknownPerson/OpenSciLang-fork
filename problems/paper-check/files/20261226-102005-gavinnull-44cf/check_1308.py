"""Recompute the proportions quoted from Alotaibi et al. 2018 (PLoS One 13(10): e0206148).

All counts are copied from the PMC full text (PMC6197663). No network access.
"""

# Sample construction (Methods, "Source of data and research variables")
raw, deleted, analysed = 8312, 2901, 5411
deaths_bc = 708

print("8312 - 2901 =", raw - deleted, "(paper: 5411)")
print("708 / 5411 = %.4f%%" % (100 * deaths_bc / analysed))
print("censored = 5411 - 708 =", analysed - deaths_bc)

# Control 1: Table 1 percentages use 708 deaths as denominator
for label, n, pct in [("male", 12, 1.69), ("married", 582, 82.20),
                      ("left", 353, 49.86), ("distant", 318, 44.92)]:
    print("%-8s %3d / 708 = %.2f%% (paper %.2f%%)" % (label, n, 100 * n / deaths_bc, pct))

# Control 2: regional shares use 5411 patients as denominator
for label, n, pct in [("Makkah", 1432, 26.46), ("Eastern", 1101, 20.35),
                      ("Intl", 9, 0.17)]:
    print("%-8s %4d / 5411 = %.2f%% (paper %.2f%%)" % (label, n, 100 * n / analysed, pct))

# Two possible sources of the 2019 paper's "98% ... women": the raw-sample
# sex split, or the female share of the 708 breast cancer deaths (708 - 12 male)
print("female 8172 / 8312 = %.2f%%, male 140 / 8312 = %.2f%%"
      % (100 * 8172 / raw, 100 * 140 / raw))
print("female deaths 696 / 708 = %.2f%%" % (100 * (deaths_bc - 12) / deaths_bc))

# Context: GLOBOCAN 2024 Saudi Arabia fact sheet, both sexes
gl_bc, gl_all = 1022, 10357
print("GLOBOCAN 2024 breast deaths / all cancer deaths = %d / %d = %.2f%%"
      % (gl_bc, gl_all, 100 * gl_bc / gl_all))
