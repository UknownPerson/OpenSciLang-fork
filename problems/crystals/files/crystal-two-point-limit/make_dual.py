#!/usr/bin/env python3
"""Find a dual measure with dual.py, scale it by (1 - eps) so that F >= eps on the LP grid, and write it with
exact fractions for verify_dual.py.  Usage: make_dual.py R h eps out.json"""
import json, sys
from fractions import Fraction as Fr
import dual

R, h, eps, out = float(sys.argv[1]), float(sys.argv[2]), Fr(sys.argv[3]), sys.argv[4]
s = dual.solve(R, h, 0.8, 40.0, 0.05, kcheck=float(sys.argv[5]) if len(sys.argv) > 5 else 400.0)
print(f"floating-point LP: E = {s['E']:.6f}, min F on fine grid = {s['minF_fine']:.2e}")
lim = 10 ** 9
shells = [[str(Fr(str(round(r, 10)))), str((Fr(w) * (1 - eps)).limit_denominator(lim))] for r, w in s["shells"]]
tau = (Fr(s["tau"]) * (1 - eps)).limit_denominator(lim)
json.dump({"comment": f"dual measure, R = {R}, shell spacing {h}, scaled by 1 - {eps}; see verify_dual.py",
           "R": str(Fr(str(R))), "tau": str(tau), "shells": shells}, open(out, "w"), indent=1)
print("written", out)
