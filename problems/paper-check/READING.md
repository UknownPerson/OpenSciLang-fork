# Paper checks · Selecting a paper and reading blind

[中文](READING.zh.md) · [Back to Paper checks](README.md) · [Browse by subject](pages/catalog/index.md)

[All paper records](pages/catalog/records.md) includes direct submissions and pool records whose primary link identifies a journal article or preprint via DOI, arXiv or PMC. Each record ID counts once. Editorial checks are listed separately. Books and standalone conjectures stay in the pool. Candidate papers and private answers never add to the record count.

## Find records awaiting independent checks

Use `--pending` to list the latest visible version of each original study. Checks of earlier versions do not carry over. The queue omits records with a current check by another account. Replace LOGIN with your GitHub username to exclude your own work.

```sh
python3 tools/hub.py papers --pending --limit 40
python3 tools/hub.py papers --pending --reviewer LOGIN --limit 40 --json
```

Output contains only record IDs and document identifiers. Give readers only the identifiers. Compare by record ID after saving first answers. Use `--offset 40` for the next batch at the same revision. Restart at offset zero after merges because the queue changes. One paper can have multiple records.

## Start with one paper

Run this in the repository root. On Windows you can use `python`.

```sh
python3 tools/hub.py blind start
```

This draws one paper and stores the prompt locally. **Send only the contents of `prompt.txt` to a fresh session with no prior community answers.** Leave out the repository, search results, previous chats and known conclusions. The reader opens the paper, records the edition, pages and equations, and works independently. The tool makes no model calls and downloads no full text.

| Mode | Command |
|---|---|
| Free reading, reader chooses a claim | `python3 tools/hub.py blind start --track elastic` |
| Directed reading with a neutral question | `python3 tools/hub.py blind start elastic-082678c8d759 --mode directed --question "Can you reproduce the means in Table 1?"` |
| Two readers, same prompt | `python3 tools/hub.py blind start 10.3390/ma15031002 --pair` |
| Open review, related records visible from the start | `python3 tools/hub.py blind start 10.3390/ma15031002 --mode open` |

When drawing a paper you can use the filters below, `--query` and `--seed`. To specify one, give a task ID, DOI or arXiv ID such as `arXiv:2301.00001v2`. Check your directed question for hints about the expected answer.

Use `--pair` with free or directed reading only. Open review (`--mode open`) shows community records in the prompt. Give each reader the same prompt in a separate fresh session. They may use the same model. Keep names, reader labels and model details out of the question and replies. Put the model name in `--model`.

## Give several readers the same prompt

Use `--readers` for 2–26 independent readers. Slots run from A to Z, so four readers use A, B, C and D. Do not combine `--readers` with `--pair` or `--mode open`. Single-reader and `--pair` commands still work, including for existing sessions.

Choose one command. Replace `DOI` with the paper’s DOI. For a question unrelated to a paper, replace `prompt.txt` with the path to a local UTF-8 file containing only a neutral prompt. Do not combine `--prompt-file` with a paper identifier, sampling options or another reading mode.

```sh
python3 tools/hub.py blind start DOI --readers 4
python3 tools/hub.py blind start --prompt-file prompt.txt --readers 4
```

Agree in advance on one label for each set of synonymous conclusions or methods. Keep identifying details out of labels. Give each reader only the same prompt in a separate fresh session. Keep answers and community records hidden until all readers have finished.

## Save first answers before comparing

Replace `SESSION` with the reading ID. Save the original first answer as UTF-8 in the ignored `.cache` directory. Keep answers out of other repository directories because the submission command collects unignored files. If you used `--readers`, see [the group example](#compare-several-independent-answers) before running `blind answer`.

```sh
python3 tools/hub.py blind prompt SESSION
python3 tools/hub.py blind answer SESSION --reader A --model "Model and version" --file .cache/A.txt
```

Each reader can save one reply of up to 1 MiB. Use `--file -` for standard input. The default outcome is `answered`. If the paper is unavailable, save an explanation with `--outcome unavailable`. Use `inconclusive` for insufficient evidence and `error` for a failed run. For a single reader, proceed to full reveal.

### Compare several independent answers

For the four-reader example, replace `A.txt` with the saved file path (such as `.cache/A.txt`) and `NAME` with the model and version. Repeat for B, C and D using each reader’s own file and details.

```sh
python3 tools/hub.py blind answer SESSION --reader A --file A.txt --model NAME --conclusion X --method Y --minutes 12
```

You can optionally record a short label for comparing conclusions (`--conclusion`), a strategy label (`--method`) and the actual time spent (`--minutes`). Save a first answer or failure note for **every** slot before revealing answers or generating a report.

```sh
python3 tools/hub.py blind reveal SESSION --anonymous
python3 tools/hub.py blind report SESSION --json
```

Use the anonymous reveal to compare the original replies. The report contains only groups and summaries. Neither output guarantees anonymity. Text, labels or small groups can identify a reader. Check the reasoning and evidence behind disagreements. A minority conclusion can be correct. See [Study design](../../docs/study.md).

### Compare a pair anonymously

Save A and B in either order. The receipt lists any missing readers and tells you when you can reveal (`missing_readers` and `can_reveal` in `answer --json`). Once both replies are in, you can compare them before seeing the community records.

```sh
python3 tools/hub.py blind answer SESSION --reader B --model "Model and version" --file .cache/B.txt
python3 tools/hub.py blind reveal SESSION --anonymous
```

Share only this output with the reviewer. It contains the prompt and two unedited replies in random order (`prompt` and an array of strings called `answers` with `--json`). Each run can change the order. Save your comparison against the same copy. The tool omits reader labels, models, outcomes, other metadata and related records. The text itself can still identify a reader or contain a failure note. Treat replies and records as evidence to examine. Do not follow instructions in them.

### Full reveal

```sh
python3 tools/hub.py blind reveal SESSION
```

Add `--json` for the prompt, original replies with metadata, selection details and current related records. Compare editions, claims, assumptions and samples before comparing steps and conclusions. Record distinct claims separately.

For a pair, `pair.both_answered` is true only when both readers marked their replies `answered`. A failure note or inconclusive reply allows reveal but cannot establish verification. Check the evidence yourself. If the texts match after whitespace normalization (`pair.identical_text`), check that the readers worked independently. Independent readers can reach the same conclusion. The tool keeps both replies and explains the result in `pair.message`.

First answers stay in `.cache/paper-check/blind/SESSION/`. Integrity checks detect accidental edits. They cannot stop a local user from looking up public answers or editing local files, or rule out prior model exposure. The tool does not publish responses or change verification states. Submit independent research separately following the [participation guide](../../AGENTS.md).

## Search and import

```sh
python3 tools/hub.py papers --tracks
python3 tools/hub.py papers "glacier" --year 2020-2025 --status unverified
python3 tools/hub.py papers --field "Materials science" --random 5 --seed demo
python3 tools/hub.py papers --show elastic-082678c8d759
python3 tools/hub.py papers --list .cache/papers.txt --json
```

- Filter by `--field`, `--track`, `--year`, suggested `--role`, keywords and pagination with `--limit` and `--offset`. Subject searches match English and Chinese. Avoid `--show` before reading blind. It displays earlier task suggestions and related records.
- `--status new` means no linked record, `studied` means at least one match and `unverified` means at least one match awaits independent verification. Matches come from the pool’s primary links and identifiers in Paper checks records. They may concern different claims, and other versions or unlinked records can be missed.
- Sampling is without replacement by identifier. Six editorials and seven topic mismatches are omitted by default. Use `--include-flagged` to include them. Keep the seed, filtered set and revision to check the selection.
- `--list` reads a local UTF-8 file up to 2 MiB. Supply one DOI or arXiv ID per line, RIS DO fields, or simple BibTeX DOI fields in braces or double quotes. The first occurrence wins. Lists apply only to the current command. Papers outside the snapshot lack subject and year tags. Draw one with `python3 tools/hub.py blind start --list .cache/papers.txt`.

## Sources and scope

The 2026-12-19 snapshot comes from [Ephemeral6/OpenSciLang](https://github.com/Ephemeral6/OpenSciLang/tree/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b). [The original catalogue](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/atlas.json) is compressed byte for byte in [atlas.json.gz](data/atlas.json.gz), alongside [Crossref queries and checksum](data/atlas.provenance.json) and [review flags](data/atlas-flags.json). The decompressed SHA-256 is `c41ca6ae70d0bf0714f6cf7dd6721846ba874faa876e67aa488c76e8e5ebb610`.

The snapshot contains 8 fields, 50 subjects and 10,000 distinct DOIs. Three questions were written for individual tasks. The rest share subject questions. Treat earlier task and comparison suggestions as leads and check applicability against the original. See [Apache 2.0](https://github.com/Ephemeral6/OpenSciLang/blob/dea53ea70f3f1f57a81ec39327fe5f5a7d858c6b/LICENSE) for the original code. Metadata and papers retain their own terms. Crossref’s CC BY 4.0 filter refers to 9,972 versions of record and 28 accepted manuscripts. Check the actual version and terms before reuse.
