"""Matched example counts on the OpenSciLang five-way usage benchmark.

From the repository root (CPython 3.12.16, standard library):
    PYTHONHASHSEED=0 python3 problems/oracle-bones/files/paired-usage-depth/paired.py 1 > set1.json
    PYTHONHASHSEED=0 python3 problems/oracle-bones/files/paired-usage-depth/paired.py 2 > set2.json
Use only set 1 for development. No network, fitting or changes to the scorer.
"""
import argparse
import json
import os
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

TOOLS = Path("problems/oracle-bones/tools")
if not (TOOLS / "reliability.py").is_file():
    raise SystemExit("Run from the OpenSciLang repository root.")
sys.path.insert(0, str(TOOLS.resolve()))
import reliability as r


def rate(question, answer, given, choice, tail=False):
    """Use only retained contexts when recomputing both sets of IDF weights."""
    def take(rows, k):
        return rows[-k:] if tail else rows[:k]
    q = {"given": take(question["given"], given),
         "choices": [take(rows, choice) for rows in question["choices"]]}
    a, b = r.scores(q, r.neighbours), r.scores(q, r.whole)
    score = [x + y for x, y in zip(a, b)]
    best = max(score)
    winner = score.index(best)  # r.combined uses the first maximum
    tied = [i for i, s in enumerate(score) if abs(s - best) <= 1e-12]
    return winner, len(tied) > 1, (1 / len(tied) if answer in tied else 0)


def contrast(rows, left, right):
    """Paired changes and sensitivity to removing one target's questions."""
    win = loss = 0
    by_sign = defaultdict(lambda: [0, 0])
    for ch, hit in rows:
        d = hit[right] - hit[left]
        win += d == 1
        loss += d == -1
        by_sign[ch][0] += d
        by_sign[ch][1] += 1
    diffs = [d / n for d, n in by_sign.values()]
    drop = [(win - loss - d) / (len(rows) - n) for d, n in by_sign.values()]
    return dict(won=win, lost=loss, signs_up=sum(d > 0 for d in diffs),
                signs_down=sum(d < 0 for d in diffs),
                macro_pp=round(100 * sum(diffs) / len(diffs), 4),
                omit_one_target_pp=[round(100 * f(drop), 4) for f in (min, max)])


def cell(batch, deciphered, cap, occ, owner):
    seed = f"{batch}-{cap}-{deciphered}"
    qs, ans, size = r.make(random.Random(seed), occ, cap)
    assert len(qs) == len(ans) == 600
    # Full factorial of available powers of two. The extra cell makes
    # 6+5*1 vs 1+5*2 an equal-total (11 contexts) comparison.
    sizes = [k for k in r.SIZES if k <= cap]
    design = [(i, j) for i in sizes for j in sizes]
    pairs = [] if cap == 1 else [('1x1', f'{cap}x{cap}'),
                                ('1x1', f'1x{cap}'), ('1x1', f'{cap}x1'),
                                (f'{cap}x1', f'1x{cap}'),
                                (f'1x{cap}', f'{cap}x{cap}')]
    if cap == 8:
        design.append((6, 1))
        pairs.append(('1x2', '6x1'))
    null = ans.copy()
    random.Random("shuffled-" + seed).shuffle(null)
    hits, ties, fractional, shuffled, tail = [Counter() for _ in range(5)]
    per_sign, rows = defaultdict(Counter), []
    for q, correct, sham in zip(qs, ans, null):
        # The generator returns the same list objects as in occ. Use their
        # identities ONLY to audit grouping and tabulate per-target totals.
        groups = [q["given"], *q["choices"]]
        tags = [{owner[id(line)] for line, _ in g} for g in groups]
        assert all(len(s) == 1 for s in tags)
        assert len(set.union(*tags[1:])) == 5 and tags[0] == tags[1 + correct]
        target = next(iter(tags[0]))
        per_sign[target]["n"] += 1
        hit = {}
        for i, j in design:
            key = f"{i}x{j}"
            pred, tied, share = rate(q, correct, i, j)
            if i == j == cap:
                assert pred == r.combined(q)
            hit[key] = int(pred == correct)
            hits[key] += hit[key]
            per_sign[target][key] += hit[key]
            ties[key] += tied
            fractional[key] += share
            shuffled[key] += pred == sham
            if cap == 8 and (i, j) in [(1, 1), (1, 8), (8, 1), (8, 8), (6, 1), (1, 2)]:
                alt = rate(q, correct, i, j, tail=True)[0]
                tail[key] += alt == correct
        rows.append((target, hit))
    assert len(per_sign) == size
    changes = {a + "->" + b: contrast(rows, a, b) for a, b in pairs}
    for a, b in pairs:
        x = changes[a + "->" + b]
        assert x["won"] - x["lost"] == hits[b] - hits[a]
    return dict(seed=seed, deciphered=deciphered, cap=cap, characters=size,
                questions=len(qs), correct=hits, changes=changes, ties=ties,
                fractional_correct={k: round(v, 4) for k, v in fractional.items()},
                shuffled_correct=shuffled, last_examples_correct=tail,
                by_target=dict(sorted(per_sign.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=int, choices=(1, 2))
    batch = parser.parse_args().batch
    if os.environ.get("PYTHONHASHSEED") != "0":
        print("For exact replication set PYTHONHASHSEED=0 before starting Python.", file=sys.stderr)
    results = []
    for deciphered in (True, False):
        occ = r.examples(deciphered)
        owner = {id(line): ch for ch, examples in occ.items() for _, line, _ in examples}
        for cap in r.SIZES:
            out = cell(batch, deciphered, cap, occ, owner)
            print(out["seed"], out["characters"], out["correct"], file=sys.stderr, flush=True)
            results.append(out)
    print(json.dumps(results, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
