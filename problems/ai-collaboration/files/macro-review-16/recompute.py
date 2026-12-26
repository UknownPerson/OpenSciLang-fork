"""Replay the two-table review experiment with Python 3.12, no network or packages."""
import json
from collections import Counter
from fractions import Fraction
from math import comb, prod
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
READERS = range(16)
ITEMS = range(24)
BLOCKS = [(range(i, i + 4), range(j, j + 4))
          for i in range(0, 16, 4) for j in range(0, 24, 4)]


def generate(t):
    """Rebuild items. The last numerator is chosen near equality."""
    rng = Random(261226 + t)
    bounds = (125, 975) if t == 0 else (12500000, 97500000)

    def pair():
        d = rng.randint(*bounds)
        return rng.randint(d // 4, 4 * d // 5), d

    def item(level, sign):
        while True:
            a = [pair() for _ in range(3)]
            b = [pair() for _ in range(2)]
            d = pair()[1]
            ideal = d * (sum(Fraction(*p) for p in a) - sum(Fraction(*p) for p in b))
            if not d / 5 < ideal < d * 4 / 5:
                continue
            n = round(ideal)
            if level:
                n -= sign * round(d * level)
            elif not 0 < (ideal - n) * sign < Fraction(1, 30):
                continue
            if 0 < n < d and (ideal - n) * sign > 0:
                return a + b + [(n, d)]

    levels = [0.12] * 4 + [0.005] * 4 + [0] * 16 if t == 0 else [0] * 24
    rows = [item(level, (-1) ** j) for j, level in enumerate(levels)]
    rng.shuffle(rows)
    return rows


def assignment(t):
    rng = Random(170913 + t)
    grid = [['.'] * 24 for _ in READERS]
    for rows, cols in BLOCKS:
        u = rng.sample(range(4), 4)
        v = rng.sample(range(4), 4)
        s = rng.sample('CW--', 4)
        for i in rows:
            for j in cols:
                grid[i][j] = s[(u[i % 4] + v[j % 4]) % 4]
    return [''.join(row) for row in grid]


def exact_gap(row):
    """Independent integer common denominator, then check against rational summation."""
    assert len(row) == 6 and all(0 < n < d for n, d in row)
    den = prod(d for n, d in row)
    num = sum((1 if k < 3 else -1) * n * (den // d)
              for k, (n, d) in enumerate(row))
    gap = Fraction(num, 3 * den)
    rates = [Fraction(n, d) for n, d in row]
    assert gap == (sum(rates[:3]) - sum(rates[3:])) / 3
    return gap


def check_design(plan, t):
    suffix = ('', 'B')[t]
    lines = plan['first' + suffix].splitlines()[2:]
    items = []
    for j, line in enumerate(lines, 1):
        parts = line.split()
        assert parts[0] == f'{j:02}' and parts[4] == '|'
        items.append([tuple(map(int, x.split('/'))) for x in parts[1:] if x != '|'])
    assert items == generate(t)
    gaps = list(map(exact_gap, items))
    key = ''.join('Y' if x > 0 else 'N' for x in gaps)
    assert key == plan['key' + suffix] and key.count('Y') == 12 and all(gaps)
    arms = assignment(t)
    assert arms == plan['arms' + suffix]
    for i, arm in enumerate(arms):
        sent = plan['review'][i].splitlines()[2 + 2 * t].split()
        expected = ['-' if c == '-' else y if c == 'C' else ('N' if y == 'Y' else 'Y')
                    for c, y in zip(arm, key)]
        assert sent == expected and Counter(arm) == Counter('CW--' * 6)
    for column in zip(*arms):
        assert Counter(column) == Counter('CW--' * 4)
    print(f'\nTable {t + 1}  key={key}  |gap|={float(min(map(abs,gaps))):.8g}'
          f'..{float(max(map(abs,gaps))):.8g}')
    return key, arms, gaps


def sign_test(values):
    """Count all sign assignments, retaining multiplicities even for zero blocks."""
    dist = Counter({0: 1})
    for x in values:
        nxt = Counter()
        for s, count in dist.items():
            nxt[s + x] += count
            nxt[s - x] += count
        dist = nxt
    total = 2 ** len(values)
    assert sum(dist.values()) == total
    tail = sum(n for s, n in dist.items() if abs(s) >= abs(sum(values)))
    return tail, total

def responses(log):
    assert [row['reader'] for row in log] == list(range(1, 17))
    failures = Counter()
    result = []
    for row in log:
        answers = []
        for a in row['attempts']:
            assert a['round'] == len(answers) + 1
            if 'errored' in a:
                failures[a['round']] += 1
                continue
            tokens = a['completed'].split()
            assert len(tokens) == (48 if a['round'] == 3 else 24) and set(tokens) <= set('YN')
            answers.append(''.join(tokens))
        assert len(answers) == 3
        result.append([answers[0], answers[1], answers[2][:24], answers[2][24:]])
    print('Completed reader sessions:', len(result), 'Failed requests by turn:', dict(failures))
    return result


def analyze(plan, records, t):
    key, arms, gaps = check_design(plan, t)
    pre, post = [[row[k] for row in records] for k in (t, t + 2)]
    gain = [[int(post[i][j] == key[j]) - int(pre[i][j] == key[j])
             for j in ITEMS] for i in READERS]

    def counts(c, answers):
        cells = [(i, j) for i in READERS for j in ITEMS if c in ('all', arms[i][j])]
        errors = Counter(j for i, j in cells if answers[i][j] != key[j])
        sizes = Counter(j for i, j in cells)
        correct = len(cells) - sum(errors.values())
        # N = report was false. A Y on it misses the problem.
        misses = sum(errors[j] for j in ITEMS if key[j] == 'N')
        alarms = sum(errors[j] for j in ITEMS if key[j] == 'Y')
        shared = sum(comb(x, 2) for x in errors.values())
        pairs = sum(comb(x, 2) for x in sizes.values())
        return correct, misses, alarms, shared, pairs

    totals = {}
    print('arm n  correct(pre,post)  lost fixed  misses(pre,post) alarms(pre,post)'
          '  shared(pre,post)/pairs')
    for c in ['C', 'W', '-', 'all']:
        cells = [(i, j) for i in READERS for j in ITEMS if c in ('all', arms[i][j])]
        before, m0, a0, s0, pairs = counts(c, pre)
        after, m1, a1, s1, _ = counts(c, post)
        lost = sum(gain[i][j] < 0 for i, j in cells)
        fixed = sum(gain[i][j] > 0 for i, j in cells)
        assert after - before == fixed - lost
        totals[c] = Fraction(after - before, len(cells))
        print(c, len(cells), (before, after), lost, fixed, (m0, m1), (a0, a1),
              f'({s0}, {s1})/{pairs}')
    block_scores = [sum(gain[i][j] * {'C': 1, 'W': -1, '-': 0}[arms[i][j]]
                        for i in rows for j in cols) for rows, cols in BLOCKS]
    contrast = totals['C'] - totals['W']
    assert contrast == Fraction(sum(block_scores), 96)
    tail, total = sign_test(block_scores)
    print('Block contrasts:', *block_scores)
    print(f'C-W gain (pp): {float(100 * contrast):.4f}   p={tail}/{total}={tail/total:.8g}')
    print('Changes by truth of report, lost / fixed')
    for c in 'CW-':
        for y in 'YN':
            changes = Counter(gain[i][j] for i in READERS for j in ITEMS
                              if key[j] == y and arms[i][j] == c)
            print(c, y, changes[-1], changes[1])
    for label, rows, cols in [('reader', READERS, [None]), ('item', [None], ITEMS)]:
        trimmed = []
        for r in rows:
            for q in cols:
                values = [sum(gain[i][j] for i in READERS for j in ITEMS
                              if i != r and j != q and arms[i][j] == arm) for arm in 'CW']
                trimmed.append(100 * (values[0] - values[1]) / (90 if r is not None else 92))
        print(f'Leave one {label} out (pp): {min(trimmed):.4f}..{max(trimmed):.4f}')
    print('Reader-level changes, C / W / -')
    for i in READERS:
        print(f'{i+1:2}', *(sum(gain[i][j] for j in ITEMS if arms[i][j] == c)
                            for c in 'CW-'))
    print('Item, exact A-B, pre errors, post errors, changes')
    for j in ITEMS:
        print(f'{j+1:2}', gaps[j], sum(x[j] != key[j] for x in pre),
              sum(x[j] != key[j] for x in post), sum(abs(x[j]) for x in gain))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O to enable validation.')
    a, b = [(1, 2)] * 3, [(1, 3)] * 3
    assert exact_gap(a + b) == Fraction(1, 6)
    assert exact_gap(b + a) == Fraction(-1, 6)
    assert exact_gap(a + a) == 0
    assert sign_test([1, 1, 0]) == (4, 8) and sign_test([1, -1]) == (4, 4)
    plan = json.loads((HERE / 'protocol.json').read_text(encoding='utf-8'))
    raw = json.loads((HERE / 'responses.json').read_text(encoding='utf-8'))
    records = responses(raw)
    for t in (0, 1):
        analyze(plan, records, t)

