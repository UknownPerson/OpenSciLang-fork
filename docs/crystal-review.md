# Living review of crystallization research

[中文](crystal-review.zh.md) · [Crystal review](../community/pages/topics/crystals.md) · [Topic requirements](../problems/crystals/README.md)

Which methods raised the universal energy bound? Which numbers have a full agreeing check? What remains open after local proofs and searches for counterexamples?

Run these commands from the repository root. They read the local public records without network access or executing research attachments.

```sh
python tools/hub.py discover review --topic crystals --lang en
python tools/hub.py discover review --topic crystals --lang en --json
```

Page refreshes rebuild both language editions. The [journal](site/README.md) uses the same synthesis for the web and offline builds. Maintainers still deploy the site. The date is that of the latest topic record. Rule changes also take effect on the next build. When the shared progress view is present, the journal links to the original bound question and its feedback through that view. Otherwise it opens the question. There is no separate question tree, task queue or feedback store.

## Interpretation

The [generator](../tools/discovery/crystals.py) indexes selected comparable evidence by record ID through 2026-12-28 06:50:43 UTC. Visibility, versions and community verdicts are read afresh. Revisions do not inherit the old number. Withdrawn, hidden, disputed or refuted claims and claims with flagged or withdrawn evidence are excluded from comparisons. The synthesis neither changes status nor independently verifies proofs.

- `best` takes the maximum included universal lower bound per atom for the 3D Lennard-Jones 12–6 model. Count each unordered pair once with equilibrium distance and well depth both set to 1. The bound must cover every finite set of distinct points. Equal values retain all proofs. Improvement is measured against the highest bound before the first report of this value.
- `full` requires the community’s full agreeing status. Partial reviews cannot add up to full coverage. For each leading source, at most one counted partial check supplies an example of what that check omitted. Others might have checked it separately.
- `ceiling` takes the minimum upper bound on continuous positive-definite two-point methods. A comparison with the universal lower bound depends on both sources holding. The HCP reference of about −8.611070 only estimates distance. Local stability and finite searches cannot establish global optimality.
- `pending` lists evidence needing editorial reading, including new research results after the cutoff without comparable declarations. Routine checks affect the status of their target.

## Adding a lower bound

A new result may include a standalone line in its original Evidence section. This is a format example only. Replace the number with the bound actually proved and supply assumptions, a certificate and checks in the record.

```text
LJ12-6/3D all-N E/N >= -9.120000
```

Omit the fence and indentation. Include exactly one declaration with an ASCII minus, 1–3 integer digits and 1–18 fractional digits. Translations, quotations, titles, code blocks, review replies and numerical searches cannot substitute for the original proof. New declarations remain pending until a full agreeing check. Values ≥ −8.611071 require manual inspection to guard against rounding near the reference. This precaution does not decide correctness.

For other methods, check units, quantifiers and restrictions in the source, add the ID and bilingual wording to `BOUNDS`, `CEILINGS` or `CONTEXT` in the generator, and add tests. Advance `READ_THROUGH` only after reading the relevant new results. Leave generated pages untouched.
