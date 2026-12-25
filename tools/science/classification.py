# SPDX-License-Identifier: Apache-2.0
"""Integer feasibility of rounded classification reports and positive-class scores.

Adapted from Ephemeral6's openscilang/{reconstruction,three,precision_recall}.py
at Ephemeral6/OpenSciLang@dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b.
The three searches now share decimal bounds and a standalone JSON interface.
"""
import re
from array import array
from itertools import accumulate
from math import prod
from typing import NamedTuple


EXAMPLE = {"report": "A 0.86 0.90 0.88 20\nB 0.89 0.85 0.87 20\naccuracy 0.88 40"}
_LIMIT = 100_000


class _Budget(Exception):
    """No partial conclusions survive a search cutoff."""


class _Band(NamedTuple):
    lo: int
    hi: int
    scale: int

    def accepts(self, num, den, side=None):
        v = num * self.scale
        return ((side == "upper" or self.lo * den <= v)
                and (side == "lower" or v <= self.hi * den))

    def hits(self, n):
        return (self.lo * n + self.scale - 1) // self.scale, self.hi * n // self.scale

    def extras(self, t, cap):
        """Bound x in t/(t+x), including 0/0 = 0 for an empty prediction."""
        if not t:
            return (1, 0) if self.lo else (0, cap)
        if not self.hi:
            return 1, 0
        scaled = t * self.scale
        return ((scaled + self.hi - 1) // self.hi - t,
                min(cap, scaled // self.lo - t) if self.lo else cap)


def _score(value, mode, report=False):
    if not isinstance(value, str) or len(value) > 32:
        raise ValueError("Use short decimal strings for scores")
    text = value.strip()
    pattern = (r"(?:0|1|[01]?\.[0-9]{1,9})" if report else
               r"(?:[0-9]+(?:\.[0-9]{1,6})?|\.[0-9]{1,6})%?")
    if not re.fullmatch(pattern, text):
        raise ValueError("Invalid score format or precision")
    percent = text.endswith("%")
    whole, _, frac = text.removesuffix("%").partition(".")
    units = int(whole + frac)
    scale = 10**len(frac) * (100 if percent else 1)
    if units > scale:
        raise ValueError("Score outside [0, 1]")
    if mode == "exact":
        return _Band(units, units, scale)
    den = 2 * scale
    lo, hi = max(0, 2*units - 1), min(den, 2*units + 1)
    if mode == "python":
        # Only ties can change under binary64 formatting at n <= 10**6.
        # Move excluded endpoints by less than 1/(den*n), the minimum gap.
        spec = f".{len(frac)}" + ("%" if percent else "f")

        def excluded(edge):
            return int(format(edge / den, spec).rstrip("%").replace(".", "")) != units

        k = 1_000_001
        return _Band(lo*k + excluded(lo), hi*k - excluded(hi), den*k)
    return _Band(lo, hi, den)


def _parse(text, mode):
    if not isinstance(text, str) or len(text) > 16_384:
        raise ValueError("Expected a report of at most 16384 characters")
    lines = [s.split() for s in text.removeprefix("\ufeff").split("\n") if s.strip()]
    if lines and " ".join(lines[0]).lower() == "precision recall f1-score support":
        lines.pop(0)
    sizes, rows, summaries, labels = [], [], {}, set()
    for fields in lines:
        width = 1 if fields[0] == "accuracy" and len(fields) == 3 else 3
        if len(fields) < width + 2 or not re.fullmatch(r"[1-9][0-9]{0,9}(?:\.0+)?", fields[-1]):
            raise ValueError("Expected a label, scores and a positive integer support")
        name = " ".join(fields[:-width-1])
        n = int(fields[-1].partition(".")[0])
        scores = [_score(s, mode, report=True) for s in fields[-width-1:-1]]
        if name in ("accuracy", "macro avg", "weighted avg"):
            if name in summaries or n != sum(sizes) or (width == 1) != (name == "accuracy"):
                raise ValueError("Duplicate or inconsistent summary")
            summaries[name] = scores
        else:
            if (summaries or len(rows) == 3 or n > 10**9 or name in labels or
                    name.lower() in ("accuracy", "macro avg", "weighted avg", "micro avg",
                                     "samples avg", "avg / total")):
                raise ValueError("Invalid class label, order or support")
            sizes.append(n)
            rows.append(scores)
            labels.add(name)
    if len(rows) not in (2, 3):
        raise ValueError("Expected two or three class rows")
    return sizes, rows, summaries


def _averages(summary, sizes, metric, nums, dens, side=None):
    macro, weighted = summary.get("macro avg"), summary.get("weighted avg")
    if not macro and not weighted:
        return True
    # Common denominator of the unrounded class scores.
    den = prod(d or 1 for d in dens)
    values = [u * (den // (d or 1)) for u, d in zip(nums, dens)]
    return ((not macro or macro[metric].accepts(sum(values), len(sizes)*den, side))
            and (not weighted or weighted[metric].accepts(
                sum(n*v for n, v in zip(sizes, values)), sum(sizes)*den, side)))


def _binary(sizes, rows, summary):
    a, b = sizes
    (x0, x1), (y0, y1) = [row[1].hits(n) for row, n in zip(rows, sizes)]

    def matrix(x, y):
        return [[x, a-x], [b-y, y]]

    def allowed(x, y, side):
        if "accuracy" in summary and not summary["accuracy"][0].accepts(x+y, a+b, side):
            return False
        cols = x+b-y, y+a-x
        for j, nums, dens in ((0, (x, y), cols), (1, (x, y), sizes),
                              (2, (2*x, 2*y), (a+cols[0], b+cols[1]))):
            if j != 1 and any(not row[j].accepts(u, d or 1, side)
                              for row, u, d in zip(rows, nums, dens)):
                return False
            if not _averages(summary, sizes, j, nums, dens, side):
                return False
        return True

    # All scores increase weakly with either diagonal entry. Resolve whole
    # boxes at the corners before charging for a sweep of the two widths.
    if x0 > x1 or y0 > y1 or not allowed(x0, y0, "upper") or not allowed(x1, y1, "lower"):
        return
    if allowed(x0, y0, "lower") and allowed(x1, y1, "upper"):
        yield (x1-x0+1)*(y1-y0+1), matrix(x1, y1), matrix(x0, y0)
        return
    if x1-x0 + y1-y0 > _LIMIT:
        raise _Budget
    low, high = y1+1, y1
    for x in range(x0, x1+1):
        while low > y0 and allowed(x, low-1, "lower"):
            low -= 1
        while high >= y0 and not allowed(x, high, "upper"):
            high -= 1
        if high < y0:
            break
        if low <= high:
            yield high-low+1, matrix(x, high), matrix(x, low)


def _three(sizes, rows, summary):
    budget = _LIMIT

    def choices(lo, hi):
        nonlocal budget
        budget -= max(0, hi-lo+1)
        if budget < 0:
            raise _Budget
        return range(lo, hi+1)

    def triples(bounds, lo, hi):
        """Choose narrow coordinates first, pruning by the required sum."""
        if lo > hi or any(a > b for a, b in bounds):
            return
        i, j, k = sorted(range(3), key=lambda p: bounds[p][1] - bounds[p][0])
        (a, b), (c, d), (e, f) = bounds[i], bounds[j], bounds[k]
        t = [0]*3
        for x in choices(max(a, lo-d-f), min(b, hi-c-e)):
            t[i] = x
            for y in choices(max(c, lo-x-f), min(d, hi-x-e)):
                t[j] = y
                for z in choices(max(e, lo-x-y), min(f, hi-x-y)):
                    t[k] = z
                    yield tuple(t)

    total = sum(sizes)
    lo, hi = 0, total
    for name, metric in (("accuracy", 0), ("weighted avg", 1)):
        if name in summary:
            a, b = summary[name][metric].hits(total)
            lo, hi = max(lo, a), min(hi, b)
    diagonals = [row[1].hits(n) for row, n in zip(rows, sizes)]
    for hits in triples(diagonals, lo, hi):
        if not _averages(summary, sizes, 1, hits, sizes):
            continue
        u = [n-h for n, h in zip(sizes, hits)]  # false negatives
        errors = sum(u)
        bounds = []
        for (p, _, f), h, missed in zip(rows, hits, u):
            a, b = p.extras(h, errors-missed)
            c, d = f.extras(2*h, errors)
            bounds.append((max(a, c-missed), min(b, d-missed)))
        for v in triples(bounds, errors, errors):  # false positives
            cols = [h+x for h, x in zip(hits, v)]
            if not _averages(summary, sizes, 0, hits, cols) or not _averages(
                    summary, sizes, 2, [2*h for h in hits], [n+c for n, c in zip(sizes, cols)]):
                continue
            # Given both margins, all off-diagonal cells are affine in A -> B.
            first = max(0, v[1]-u[2], u[0]-v[2])
            last = min(u[0], v[1], u[0]+u[1]-v[2])

            def matrix(x):
                return [[hits[0], x, u[0]-x],
                        [u[0]+u[1]-v[2]-x, hits[1], v[2]-u[0]+x],
                        [u[2]-v[1]+x, v[1]-x, hits[2]]]

            if first <= last:
                yield last-first+1, matrix(first), matrix(last)


def _report(text, mode):
    sizes, rows, summary = _parse(text, mode)
    search = _binary if len(sizes) == 2 else _three
    empty = dict(supports=sizes, min_errors=None, max_errors=None, best=None, worst=None,
                 min=None, max=None)
    count, least, most = 0, sum(sizes)+1, -1
    lower = [[n]*len(sizes) for n in sizes]
    upper = [[0]*len(sizes) for _ in sizes]
    try:
        for size, left, right in search(sizes, rows, summary):
            count += size
            for table in (left, right):
                errors = sum(n-row[i] for i, (n, row) in enumerate(zip(sizes, table)))
                if errors < least:
                    least, best = errors, table
                if errors >= most:
                    most, worst = errors, table
                for i, row in enumerate(table):
                    for j, cell in enumerate(row):
                        lower[i][j] = min(lower[i][j], cell)
                        upper[i][j] = max(upper[i][j], cell)
    except _Budget:
        return dict(empty, status="unresolved", count=None, reason="budget")
    if not count:
        return dict(empty, status="incompatible", count=0, reason="joint")
    return dict(status="compatible", count=count, reason=None, supports=sizes, min=lower,
                max=upper, best=best, worst=worst, min_errors=least, max_errors=most)


def _integer(value, lo, hi):
    if isinstance(value, str) and len(value) <= 7 and re.fullmatch(r"[0-9]+", value):
        value = int(value)
    if type(value) is not int or not lo <= value <= hi:
        raise ValueError(f"Expected an integer in {lo}..{hi}")
    return value


def _area(k, w, h):
    """Integer points in [0,w) x [0,h) below or on x+y=k."""
    def triangle(x):
        return (x+1)*(x+2)//2 if x >= 0 else 0

    return triangle(k) - triangle(k-w) - triangle(k-h) + triangle(k-w-h)


def _positive(data, mode):
    n = _integer(data.get("n"), 2, 1_000_000)
    p, r = (_score(data.get(key), mode) for key in ("precision", "recall"))
    lo, hi = 1, n-1
    if "actual" in data:
        lo = hi = _integer(data["actual"], 1, n-1)
    target = n - _integer(data["correct"], 0, n) if "correct" in data else None
    emin, emax = 0, n
    if "accuracy" in data:
        i, j = _score(data["accuracy"], mode).hits(n)
        emin, emax = n-j, n-i
    # With TP fixed, FP and FN form a rectangle cut by total-error bounds.
    diff = array("i", [0]) * (n+2)
    count, least, most = 0, n+1, -1
    best = worst = witness = None
    for t in range(r.hits(lo)[0], r.hits(hi)[1]+1):
        a, b = p.extras(t, n-t)
        c, d = r.extras(t, hi-t)
        c = max(c, lo-t)
        low, high = max(a+c, emin), min(b+d, emax, n-t)
        if a > b or c > d or low > high:
            continue
        w, h = b-a+1, d-c+1
        count += _area(high-a-c, w, h) - _area(low-a-c-1, w, h)
        diff[low] += 1
        diff[high+1] -= 1

        def matrix(errors):
            fp = max(a, errors-d)
            return [[t, errors-fp], [fp, n-t-errors]]

        if low <= least:
            least, best = low, matrix(low)
        if high > most:
            most, worst = high, matrix(high)
        if target is not None and witness is None and low <= target <= high:
            witness = matrix(target)
    return dict(status="compatible" if count else "incompatible", n=n, count=count,
                best=best, worst=worst, min_correct=n-most if count else None,
                max_correct=n-least if count else None, distinct=sum(x > 0 for x in accumulate(diff)),
                **({"witness": witness} if target is not None else {}))


def run(data: dict) -> dict:
    """Reconstruct one report or bound accuracies from n, precision and recall."""
    if not isinstance(data, dict) or len(data) > 7:
        raise ValueError("Expected one classification input object")
    mode = data.get("mode", "rounded")
    if "report" in data:
        if data.keys() - {"report", "mode"} or mode not in ("rounded", "exact"):
            raise ValueError("Use report with mode rounded or exact")
        return _report(data["report"], mode)
    if data.keys() - {"n", "precision", "recall", "actual", "accuracy", "correct", "mode"}:
        raise ValueError("Unexpected positive-class input field")
    if mode not in ("rounded", "exact", "python"):
        raise ValueError("Expected mode rounded, exact or python")
    return _positive(data, mode)
