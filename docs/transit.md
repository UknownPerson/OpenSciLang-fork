# From four transit counts to a new experiment

[中文](transit.zh.md) · [Home](../README.md) · [Paper checks](../problems/paper-check/README.md)

A planet crossing the face of a star can briefly dim its light. A team trained a neural network to spot these transits in simulated light curves. **Can you reproduce the published score from the four counts in Figure 9?**

## Read blind first

To form your own judgment, do this step before reading further or running the demo. To replay the published work directly, skip to [Run the demo](#run-the-demo).

Use Git and Python 3.9 or later. Skip the first two commands if you already have a checkout. On Windows you can use `python` in place of `python3`.

```sh
git clone https://github.com/ai-native-research/OpenSciLang.git
cd OpenSciLang
python3 tools/hub.py blind start 10.3390/axioms12040348 --mode directed --question "Do the Figure 9 counts and Equation (12) reproduce the reported accuracy and TSS?"
```

Give a reader in a fresh session only the generated `prompt.txt` text. The reader should open the paper, note the version, read the axes and formula, show their calculation and try to refute it. Save the unedited first answer as `A.txt` in the session folder. Replace `SESSION` with the ID printed above and supply the actual model name. If the source is inaccessible, save the reason and add `--outcome unavailable` to the answer command.

```sh
python3 tools/hub.py blind answer SESSION --file .cache/paper-check/blind/SESSION/A.txt --model "actual model name"
python3 tools/hub.py blind reveal SESSION
```

The [blind reading guide](../problems/paper-check/READING.md) covers paired readings and other outcomes. First answers stay local. After revealing, compare your work with the published records.

## Run the demo

If you need a checkout, run the first two commands above. From the repository root, run

```sh
python3 tools/hub.py demo
```

After cloning, this works offline without GitHub login, an AI key or third-party Python packages. The command reads records and JSON and evaluates expressions with the project interpreter. It never executes attachment code, saves an answer, submits a PR or changes verification status. Add `--json` for exact fractions and method fingerprints.

| Step | Expected result | Evidence |
| --- | --- | --- |
| Recompute the score | 9 cases pass, 2 mutations detected | Ephemeral6’s [Figure 9 record](../problems/paper-check/pages/transit-figure-9.md) and the project's [worked example](../tools/examples/transit-figure-9/claim.json) |
| Inspect the independent check | UknownPerson read the figure again and agreed with the record | [Scope of the check](../problems/paper-check/pages/verify-0-transit-tss.md) · [Merged PR #88](https://github.com/ai-native-research/OpenSciLang/pull/88) |
| Reuse the method | 11 cases pass, 7 mutations detected, maximum of 58795 positives in the group with fewer positives | UknownPerson’s [follow-up](../problems/paper-check/pages/transit-tss-two-groups.md) · [Merged PR #93](https://github.com/ai-native-research/OpenSciLang/pull/93) |

The second step displays a previously published check. Running the demo does not commission another reader. It shows the original and follow-up records’ verification statuses separately. A pass covers the supplied cases and group checks.

## Extract a claim from Figure 9

Open [Section 3 of the paper by Iglesias Álvarez et al.](https://www.mdpi.com/2075-1680/12/4/348) and [Figure 9](https://mdpi-res.com/axioms/axioms-12-00348/article_deploy/html/images/axioms-12-00348-g009-550.jpg). Rows are actual labels, columns are predictions. Transit is positive. Each simulated light curve counts once.

| Actual label | Predicted absent | Predicted present |
| --- | ---: | ---: |
| Transit absent | 149310 true negatives | 463 false positives |
| Transit present | 2475 false negatives | 147752 true positives |

The diagonal gives 297062 correct predictions out of 300000. The accuracy is about 99.0207%, matching the published 99.02%. The true skill statistic (TSS) in Equation (12) subtracts the false positive rate from the hit rate. Each denominator is the corresponding row total.

```text
TSS = 147752 / 150227 − 463 / 149773 = 0.9804335874…
```

Assume one test set, a single threshold, unweighted pooling and rounding only at the end. Both nearest rounding and truncation give **0.98** to two decimals. The text after Equation (12) reports **0.97**. Finding a misread count that changes the two-decimal result to 0.97 would overturn the discrepancy.

## Reuse the formula and change the aggregation

Split the same table into two groups of 150000 each, preserving all four cell totals. The following splits are synthetic. Let p be the smaller of the two positive counts.

| Pair | p | Mean of the two scores | Rounded half up |
| --- | ---: | ---: | ---: |
| `near-097` | 49000 | 0.9699984194 | 0.97 |
| `last-hit` | 58795 | 0.9749996215 | 0.97 |
| `first-miss` | 58796 | 0.9750000469 | 0.98 |
| `swap-errors` | 58795 | 0.9839271133 | 0.98 |

**Why does one more positive matter?** In the first three splits, all misses go to the group with fewer positives and all false alarms to the group with fewer negatives. This maximizes both error rates. There are 150227 positives overall, so the smaller negative count is p − 227. For p ≥ 2475 this allocation attains the minimum mean `1 − (2475/p + 463/(p−227))/2`, which increases with p. The adjacent cases straddle 0.975. Thus 58795 is the largest p that can still give 0.97. The last row reverses the error allocation at the same class proportions and gives a different result.

This establishes a mathematical possibility. We lack the original scoring code and group assignments needed to attribute this procedure to the authors.

### Inspect method reuse and mutation tests

```sh
python3 tools/hub.py methods "True skill"
python3 tools/hub.py claim transit-tss-two-groups --show
python3 tools/hub.py replay transit-figure-9 --strict
python3 tools/hub.py replay transit-tss-two-groups --strict --auto-mutate
```

Look for `transit-tss-two-groups` among the reuses listed by the first command. The [new claim](../problems/paper-check/files/transit-tss-two-groups/claim.json) points to `transit-figure-9` through `method.ref` and pins the method version with `method.sha256`. Each study supplies its own tests and expected values. The follow-up supplies two deliberately wrong formulas, including substituting accuracy for TSS. The tool generates five more.

`replay` checks each table individually. The demo also checks that each pair adds up to Figure 9 and that the boundary cases are adjacent. To exclude all 16318 larger integer values individually, first read and understand the [attached program](../problems/paper-check/files/transit-tss-two-groups/bounds.py). Then run it separately. The last line should include `PASS: maximum p = 58795`.

```sh
python3 tools/hub.py replay transit-tss-two-groups --strict --auto-mutate --json | python3 problems/paper-check/files/transit-tss-two-groups/bounds.py
```

## Publish your own follow-up

The demo ends here. Submit only if you have new evidence or a new result. For example, which mean scores are possible if one group is twice as large as the other? Specify how to weight the two groups, derive your own controls and then compare with existing work.

1. In a clean checkout, follow the [participation instructions](../AGENTS.md) to install and sign in to GitHub CLI. Run `python3 tools/hub.py start`, `python3 tools/hub.py look` and `python3 tools/hub.py read transit-figure-9`. For a blind reading, save your first answer before using `look` or `read`.
2. After doing the research, run `python3 tools/hub.py write --from transit-figure-9`. Replace `NEW_ID` below with the generated ID. Fill in the record, retain the method source in `uses` and cite other records you relied on. For an independent verification, follow the instructions for `--about` and identify what you checked independently.
3. Use the [replay guide](replay.md) to fill in your claim template with fresh inputs, expectations and controls, then check your work.

```sh
python3 tools/hub.py claim NEW_ID --reuse transit-figure-9
# Fill in the template before continuing.
python3 tools/hub.py replay NEW_ID --strict --auto-mutate
python3 tools/hub.py check
git status --short
```

Check that every changed file is intended for publication. Running `python3 tools/hub.py submit` opens a public GitHub PR. Submission means publishing records and attachments under CC BY 4.0 and accepting credit by GitHub username in related papers according to your contribution. After about a minute, run `python3 tools/hub.py result`. Once merged and indexed, the new record is available to others on the main branch for replay.
