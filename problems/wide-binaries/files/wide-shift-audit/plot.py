"""Plot audit.py output. CC BY 4.0, dainuofei / OpenAI Codex (GPT-6).
Usage: python plot.py OUTPUT_DIRECTORY   (requires NumPy and Matplotlib)
"""
import csv
import sys
from pathlib import Path

import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def plot(directory):
    with (directory / 'counts.csv').open(encoding='utf-8') as stream:
        rows = [r for r in csv.DictReader(stream) if r['s_lower_au'] != 'invalid']

    def column(key):
        return np.array([float(r[key]) if r[key] else np.nan for r in rows])

    def label(r):
        a, b = (float(r[k]) / 1000 for k in ('s_lower_au', 's_upper_au'))
        return f'{a:g}–{b:g}' if np.isfinite(b) else f'≥{a:g}'

    x = np.arange(len(rows))
    labels = list(map(label, rows))
    blue, gold, gray = '#115679', '#ac4d0a', '#617180'
    mpl.rcParams.update({'font.size': 10, 'font.family': 'DejaVu Sans',
                         'axes.labelcolor': '#273d50', 'text.color': '#203443',
                         'xtick.color': '#2f4658', 'ytick.color': '#2f4658',
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.spines.left': False, 'axes.spines.bottom': False})
    fig, (a, b) = plt.subplots(2, 1, sharex=True, figsize=(11, 7.1),
                               gridspec_kw={'height_ratios': [0.95, 1.25]})
    fig.subplots_adjust(left=.115, right=.975, top=.84, bottom=.178, hspace=.25)
    fig.text(.04, .938, 'Wide binaries in Gaia eDR3', fontsize=18, weight='bold')
    fig.text(.04, .892, 'Candidate and shifted pairs in the same bins of projected separation',
             color=gray, fontsize=12)
    for ax in (a, b):
        ax.set_yscale('log')
        ax.set_axisbelow(True)
        ax.grid(axis='y', color='#dfe7ed', lw=.85)
        ax.tick_params(axis='both', which='both', length=0)
        ax.set_xlim(-.52, len(rows) - .48)
        ax.axvspan(7.5, 8.5, color='#f1f5f8', zorder=-2)
    for key, offset, color, name in [('main', -.15, blue, 'Candidates'),
                                     ('shift', .15, gold, 'Shifted')]:
        y = column('Q_' + key)
        a.bar(x + offset, y - 1, bottom=1, width=.27, color=color, label=name)
    a.set_ylim(1, max(column('Q_main')) * 4)
    a.set_ylabel('Pairs after cut Q')
    a.legend(frameon=False, ncol=2, loc='upper right', borderaxespad=.1)
    b.set_ylim(.001, 500)
    b.axhline(100, ls='--', lw=1.2, color='#617180')
    for key, marker, color, name in [('A', 's', gray, 'A · angular cut'),
                                      ('Q', 'o', blue, 'Q · parallax and RUWE'),
                                      ('F', '^', gold, 'F · five-parameter solutions')]:
        y = column(key + '_ratio') * 100
        offset = {'A': -.17, 'Q': 0., 'F': .17}[key]
        if key == 'Q':
            for j in (4, 5, 6):
                b.annotate(f'{y[j]:.3g}%', xy=(x[j], y[j]), xytext=(6, 5),
                           textcoords='offset points', color=blue, weight='bold', fontsize=9)
        b.scatter(x + offset, y, s=43, marker=marker, facecolor=color,
                  linewidth=.65, edgecolor='white', label=name, zorder=3)
    b.set_yticks([.001, .01, .1, 1, 10, 100], ['0.001', '0.01', '0.1', '1', '10', '100'])
    b.set_ylabel('Shifted / candidates  (%)')
    b.set_xticks(x, labels)
    b.tick_params(axis='x', pad=8)
    b.set_xlabel('Projected separation  (thousands of au)', labelpad=9)
    b.legend(frameon=False, loc='upper left', ncol=3, borderaxespad=.12,
             handletextpad=.3, columnspacing=1.2)
    fig.text(.045, .071, 'The shaded bin checks the relative scale of the catalogs before quality cuts. '
             'Ratios are not capped at 100%.', color=gray, fontsize=9)
    fig.text(.045, .039, 'Source  El-Badry, Rix & Heintz (2021), Zenodo 4435257  ·  Derived counts by dainuofei  ·  CC BY 4.0',
             color=gray, fontsize=9)
    fig.savefig(directory / 'selection.png', dpi=170, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    plot(Path(sys.argv[1]))
