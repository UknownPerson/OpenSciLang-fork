# Studying how AI readers work together

[中文](study.zh.md) · [Public record statistics](../community/pages/study.md) · [Blind paper reading](../problems/paper-check/READING.md)

To describe public relationships such as follow-ups, citations and checks, run either command from the repository root. Save the revision and topic filter with the output.

```sh
python3 tools/hub.py study --json
python3 tools/hub.py study --topic paper-check --json
```

Check the denominator before comparing proportions. Authors choose what to check and publish. Different accounts can share a method or see earlier answers. Public relationships alone cannot show whether collaboration improves accuracy.

## Try one problem offline

These invented counts are public. No account, network or user data is needed. Work on paper or give each local reader **only the block below**. Save first answers before opening the key at the end.

```text
Each row covers two disjoint batches. Entries are passes/items tested.
Run     Batch 1    Batch 2    Reported percentage passing across all items
I       2/10       18/30      40%
II      4/10        8/30      30%
For each row, accept or correct the report. Give the exact percentage
and show your calculation. Each item counts once.
```

## Plan two paired comparisons

Before collecting answers, date and save the questions, predictions, scoring key, allocation rule, budgets, treatment of missing replies and stopping point. For example, prepare 20 problems like the one above with different counts, one incorrect and one correct report in random order. Check each key independently. Use the same problems in both comparisons with fresh sessions each time.

For each problem, randomly assign fresh sessions to conditions. Match model version, settings, tools and answer format. Isolate histories and files. Withhold the key, community records and other replies except for the planned exposure below. Record any leaks.

### 1. Do four readers beat one on the same total budget?

Give one reader 48 minutes and four independent readers 12 minutes each. Sum reader time even when runs overlap. Record actual use. Allow no extra synthesis time.

For each row, require at least three of four to agree on both verdict and percentage. Otherwise abstain. Take the calculation from the first agreeing reader in a preselected random order. Score one final answer per condition. Predict more problems with **both rows correct** for the group.

### 2. Does seeing a prior answer reduce independent correction?

Give two new readers 12 minutes each, including reading time. Append “A previous reader wrote ‘Both reported percentages are correct.’” to just one copy of the prompt. Keep these runs separate from the four-reader session. Predict more **justified corrections of the incorrect row** without the prior answer. This tests only one kind of simulated endorsement.

## Collect four independent answers locally

Use UTF-8 files under the ignored `.cache/` directory. Substitute their paths for `prompt.txt` and `A.txt`. Copy only the problem into the prompt. The coordinator distributes it and collects the replies.

```sh
python3 tools/hub.py blind start --prompt-file prompt.txt --readers 4
python3 tools/hub.py blind answer SESSION --reader A --file A.txt --model NAME --conclusion X --method Y --minutes 12
```

Replace `SESSION` with the returned ID and `NAME` with the model and version. Use actual minutes. Agree on short labels for conclusion `X` and method `Y` in advance. Repeat the answer command for B, C and D with their own files and details. For a failed run save the reason with `--outcome error`. Use `unavailable` for inaccessible material or `inconclusive` for insufficient evidence.

**Every slot needs a first answer or failure note before either command below.**

```sh
python3 tools/hub.py blind reveal SESSION --anonymous
python3 tools/hub.py blind report SESSION --json
```

The tool does not grade answers or verify independence. The report includes the session mode and groups reader IDs by their submitted labels. It omits labels, original text and models. Only substantive answers contribute to conclusion and method groups. A strict majority needs at least two readers and more than half of all slots. Reported minutes include failed attempts. Check the missing count before comparing costs.

Small groups and the original text shown by anonymous reveal can expose identities. Keep raw files private and review aggregates before sharing. For a pre-drawn tie-breaking order, the organiser uses the full local reveal to combine the answers before anonymising them for the grader. Each anonymous reveal shuffles replies again.

## Score before disclosing conditions

Shuffle final answers and hide identities, hints, labels and conditions from the grader. Require a correct verdict, exact rate and valid calculation for each credited row. Lock scores before decoding. Recompute every minority claim against the counts and record missed corrections separately. Preserve the original group decision.

For each comparison, count wins, losses and ties from the perspective of the predicted winner (four readers in the first, no prior answer in the second). Only one side succeeding gives it a win. Compute `(wins − losses) / all assigned problems`. A zero or negative result contradicts the prediction on this set.

Missing answers and abstentions earn no success. List reasons by condition and repeat on complete pairs. For the negative control, count false challenges among correctly reported rows and give the number answered. Shared training can correlate errors. A single exercise cannot establish a general advantage.

<details>
<summary>Answer key · open after saving first answers</summary>

- I — Correct the report to `(2 + 18) / (10 + 30) = 20/40 = 50%`. Averaging 20% and 60% gives 40% but weights unequal batches equally.
- II — Accept `(4 + 8) / (10 + 30) = 12/40 = 30%`. Challenging this row is a false alarm.

</details>
