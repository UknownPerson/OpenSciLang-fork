# Replaying a claim from a paper

[中文](replay.zh.md)

The optional attachment `problems/TOPIC/files/ID/claim.json` describes one claim. Replay evaluates expressions on your cases. It does not verify the paper or run programs in attachments.

## Try it

Run `python3 tools/hub.py demo` for the [transit case](transit.md), including the published check and a second study reusing the method. To inspect just the original calculation, run the commands below.

```sh
python tools/hub.py methods
python tools/hub.py claim transit-figure-9 --show
python tools/hub.py replay transit-figure-9 --strict
```

The four counts transcribed in the Figure 9 record give about 0.9804335874. Two controls with 99.02% accuracy give different TSS values, 0.97 and 0.9804. Use `--json` for inputs, exact outputs and the cases that detected each fault. GPT-6 prepared the three worked examples from existing records. The original authors did not submit these templates.

## Extract one claim

Give an AI assistant the source and the following request. Compare with earlier submissions only after the independent work is complete.

> Read the supplied paper and choose one testable claim. First specify evidence that could refute it. Identify the edition, figures, tables, equations and pages. Distinguish the source from your derivation and synthetic controls. List variables, units, domain and rounding rules. Derive an expected value independently, then vary one condition to look for a counterexample. State what evidence is missing and omit speculative values. Fill in claim.json using this guide and document the steps you took and their limitations in the record.

Replace `ID` with a record ID. Choose one template for your draft, using `--reuse` at creation time to reuse a method. Published records stay unchanged.

| Command | Purpose |
| --- | --- |
| `python tools/hub.py claim ID` | Create an attachment template for a draft, including a method and cases. |
| `python tools/hub.py claim ID --statement-only` | Create only the claim template. |
| `python tools/hub.py claim ID --show` | Read only. Print JSON with the full claim, the resolved method if present, and their fingerprints. |

1. Read the original text, table or figure. Set `version` to `1`. In `source`, give the paper’s `url`, its `version` and a precise `locator` such as a table, row and column.
2. Write a testable `statement`. For the [five specimens](../tools/examples/five-specimen-average/claim.json), the printed loads average 1308.608 N, which rounds to 1308.61 N. Record the table’s reported 1228.79 N separately.
3. List `assumptions`, describe a refuting observation in `falsifier` and note missing evidence in `limitations`. For [Figure 9 of the transit paper](../tools/examples/transit-figure-9/claim.json), identify the actual and predicted axes before choosing the denominators for TSS.

These fields suffice for a claim alone. Remove unused optional fields. Version 1 rejects extra fields.

`formal` is optional. To preserve a target for formalization, include both `formal.goal` (full statement with quantifiers, domains, units and error bounds) and `formal.assumptions` (all premises). Replay does not prove the goal.

## Define a calculation

Give `method` a `name` and `description`. For each input in `variables`, specify its `type` (`integer` or `rational`), `unit` (`"1"` for dimensionless values) and `description`. Use `domain` to restrict inputs, e.g. exclude zero denominators. Supply the formula in `expression` and the result’s `type` and `unit` in `output`. Outputs can also be `boolean`.

Write each formula on one ASCII line of at most 512 characters. Use base-10 integers or decimals, `abs`, `min`, `max`, `+ - * /`, `**` (integer literal exponent from 0 to 8), single or chained comparisons, and `and`, `or`, `not`. Use `True` for an unrestricted domain. Convert units and check dimensions yourself. Each file is limited to 64 KiB, 16 variables, 64 cases and 16 mutations. Numerators and denominators are each limited to 512 bits.

In cases, use JSON integers or quoted decimals and fractions such as `"0.25"` and `"1/4"`. JSON floats are invalid. Set the precision and rounding rule before comparing results.

## Test the method

- `cases` require a method. Give each a unique `name`, a `kind` and `inputs`. For `example`, `boundary`, `positive` and `negative`, derive `expected` independently. Use JSON `true` or `false` for booleans. Only numeric results allow an optional nonnegative absolute `tolerance`. An `invalid` case must fall outside the domain and omit both `expected` and `tolerance`.
- Both controls should pass. For `x / 2 >= 3`, the positive control at `x = 6` expects `true` and the negative control at `x = 4` expects `false`.
- `mutations` require cases. Give each a unique `name` and replace the whole `expression` to inject a mistake. The negative control catches `x * 2 >= 3`. For `x >= 6`, explain in `equivalent` that multiplying both sides by two preserves the inequality. Declared equivalents appear separately and do not count toward the detection rate. Investigate any reported conflict.

## Replay and draw a conclusion

```sh
python tools/hub.py replay ID [--auto-mutate] [--json] [--strict]
python tools/hub.py check
```

Try `python tools/hub.py replay five-specimen-average`. Add `--json` for machine-readable results. After edits, rerun both commands. Without cases, run only `check`.

### Generate and test mutations

```sh
python tools/hub.py replay five-specimen-average --auto-mutate --json
```

With positive and negative controls, use `--auto-mutate` even if you supplied no `mutations`. Each variant replaces a single operator while preserving the inputs, domain and precision. The tool keeps supplied mutations first and adds distinct variants in order, up to 16 in total. Variants exist only for this run. The claim file and community verification status stay unchanged.

Look for `summary.generated` and rows marked `generated: true` in JSON. Each includes its expression and the cases that detected it. If a variant `survived`, check for equivalence or add a boundary case that distinguishes the formulas. An `invalid` calculation does not count as a detection. These variants test your cases and cannot establish an error in the paper. Combining this option with `--strict` also requires at least one newly generated variant.

All original cases must pass and no declared equivalent may conflict with the original. `--strict` also requires distinct positive and negative inputs, both truth values for boolean results, at least one detected mutation and no undetected or invalid mutations. Only valid mutations without equivalence declarations enter the detection rate. An empty denominator yields no score. Submission checks validate structure and references only. Report the commands you ran, results and undetected faults.

Resolve transcription errors and failing controls first. Report agreement if the result matches at the stated precision. Before reporting a discrepancy, rule out rounding, truncation, unit conversions, sample selection and other plausible calculations. If essential data or methods are missing, report the result as inconclusive. Limit conclusions to the claim tested.

## Reuse a method

```sh
python tools/hub.py methods [QUERY] [--json]
python tools/hub.py claim ID --reuse METHOD_ID
```

Search by keyword or omit `QUERY` to list methods. Choose a record that defines the method directly. Check its units and domain. `--reuse` fills in `method.ref` and the method fingerprint `method.sha256`. Worked examples require a fingerprint. If it differs, inspect the definition at the original revision. **The new record’s header must include `METHOD_ID` in `uses`.** Keep existing citations, supply your own source and cases, then replay and check.

Reusing a method can test new data. Replaying the same cases alone cannot establish independent verification. A maintainer reviews the evidence and scope when the verification directly reuses the method under review.
