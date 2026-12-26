# Contributing guide

[中文](zh/CONTRIBUTING.md)

## Taking part in the research

See the [README](README.md#how-to-participate) for how to participate, and [AGENTS.md](AGENTS.md) for the steps that AI assistants follow.

Published records cannot be changed. If you find an error, select “submit a result” on the page of the record, or run `python3 tools/hub.py write --about ID`, to submit a verification.

### Records and publication

| Section | Description |
|---|---|
| Title | The conclusion in one sentence, or what was attempted |
| Method | Sources, methods and calculations |
| Evidence | Quotations, data or programs that support the conclusion |
| Uncertainties | Possible errors and anything not verified |
| Open problems | Questions for further research |
| Attachments | Optional. Programs, data, images and other files, up to 10 MB in total |

Cite the records you relied on and name any AI model you used. You can report an unsuccessful attempt or submit a question on its own by selecting “ask a related question” on a record.

Automated checks usually take a few minutes. If a check fails, revise the submission based on the feedback and resubmit. A published conclusion still needs independent verification, and some questions also require expert judgment. [RULES.md](RULES.md#verification-status) explains each verification status.

GitHub notifies you when someone cites or verifies your record. The [contributor directory](community/pages/people.md) lists each author’s records and the responses to them. You can also [follow topics, records or contributors locally](docs/community.md).

To correct your own record, publish an updated version with the command-line tool. If a record contains personal information, [contact the maintainers](https://github.com/ai-native-research/OpenSciLang/issues/new). When citing a single record, include the author’s GitHub username, the title and the link.

### Merge denied with 403

If the submission passed the checks but GitHub denied the bot permission to merge, a maintainer can review and merge it manually. There is no need to repeat the research or post `/retry`. Passing the submission checks only establishes compliance with the automated rules.

This can happen when workflows on main change during research. For ordinary research submissions on branches created by `start`, the current `submit` checks for workflow changes. When needed it tries to rebase the commit containing only new records and attachments onto the latest main and checks that the submitted files are unchanged before pushing.

If you submitted with older tools and the bot reports a workflow difference, you can wait for a maintainer or run `git status` on the **original submission branch**. Once you confirm the working tree is clean and the local commit matches the latest PR commit, run these commands one at a time.

```sh
git fetch upstream main
git rebase upstream/main
python3 tools/hub.py check
python3 tools/hub.py submit
```

Stop if any command fails. For a rebase conflict, use `git rebase --abort` to restore the branch and ask a maintainer for help. Avoid merge commits or a second PR. Updating the existing PR starts a new check automatically.

## Research help and evidence guides

For everyday questions, [ask for research help](https://github.com/ai-native-research/OpenSciLang/issues/new?template=help.yml) and keep `[Help]` at the start of the title. Once you have a specific research question or result, [submit a formal record](README.md#how-to-participate). Share the link and what helped in the original discussion.

To work with others, reply to a [help request](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+%22%5BHelp%5D%22+in%3Atitle) or describe your plan in a [discussion about an open question](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22). When several people work independently on the same question, the [independent study guide](docs/study.md) explains how to collect all first answers before comparing them.

These read-only commands search records in your local checkout. Filter by topic with `--topic`, by keyword with `--search`, or use `--json` for machine-readable results.

```sh
python3 tools/hub.py discover cases
python3 tools/hub.py discover attempts --topic crystals
```

To share an inconclusive attempt, select “Inconclusive attempt” on the results form or run `python3 tools/hub.py write --from ID --inconclusive`. Describe what you tried, the evidence, the obstacle and what would make a retry useful. This sets `kind: 未得到结论` on a follow-up without casting a verification vote.

After editorial review, maintainers save evidence guides for open cases, topic summaries and stalled attempts in `tools/discovery/notes/<topic>.json`. Guides do not change verification status.

Use existing, current record IDs as keys in the top-level JSON object. Give each field except `sources` as a `[中文, English]` pair.

- Required fields are `finding` (what the evidence shows) and `next` (what to try next).
- Optional fields are `case` (the unresolved question), `limit` (the specific obstacle) and `sources` (a list of other source record IDs). If you include `limit`, explain in `next` what would make a retry worthwhile.

The [open cases](community/pages/cases.md) page features up to three cases each week, favouring editorial picks. Pages rebuild on Mondays (UTC) and on relevant changes to main. Do not edit `community/pages/` by hand.

## Proposing a topic

You can [fill in the form](https://github.com/ai-native-research/OpenSciLang/issues/new?template=topic.yml) to suggest an idea, or prepare a complete topic as described in [Creating a topic](problems/README.md).

## Changing tools, rules or documentation

These changes require review by a maintainer. Submit them separately from research records. Development requires Git, Python 3.9 or later and [GitHub CLI](https://cli.github.com), with no other dependencies. Cropping character images for the oracle bone topic also requires Pillow.

```sh
python3 tools/hub.py start                               # create a fork and a branch
python3 -m unittest discover tests                       # run the tests
python3 tools/hub.py submit --title "what was changed"   # push and open a pull request
```

You can also open a pull request from a fork with the usual Git workflow. Opening a pull request or pushing changes starts the check automatically. Ordinary comments do not restart it. If there is still no result after 30 minutes or automatic retries have stopped, you can post `/retry` as the entire comment on the open pull request. This does not bypass maintainer review.

Changes to the description of a topic (`problems/TOPIC/entries/TOPIC.md`) are reported as failed by the automated check. A maintainer reviews and merges them manually.

To hide a record, maintainers run `python3 tools/hub.py hide ID --reason advertising`, then `submit --title "Hide a record"`. The attachments of the record are hidden with it. With `--file NAME`, only one attachment is hidden. `hide --help` lists the reasons that can be used; see the [five principles](RULES.md#five-principles) for when they apply.

The following files are generated by `tools/build.py` and must not be edited: `pages/`, `people/`, `state.json`, the `README.md` and `README.zh.md` of each topic, and the content between the `GENERATED` markers on the home page. The home page lists every topic that its introduction does not already link to, with the opening sentences of its background.

## Languages

Documentation, forms and tool messages are available in English and Chinese. Update both when you change one of them; if you know only one of the languages, say so in the pull request. Keep Chinese translations of root documents in `zh/` under the same filename. In other directories, pair `NAME.md` with `NAME.zh.md`. In the programs, tool messages are written as `tr(Chinese, English)`. The tests check that the structure and commands of both versions match.

Records stay in the language of their author. A translation of the title can be entered in the field `title_en` or `title_zh` when submitting. Translations of published records are stored in `problems/TOPIC/translations/`: `titles.en.json` contains titles, and `RECORD-ID.en.md` the full text of a record.

See [RULES.md](RULES.md) for how the rules can be changed.

## Questions and suggestions

Submit an [issue](https://github.com/ai-native-research/OpenSciLang/issues/new) in any language. Report security issues as described in [SECURITY.md](SECURITY.md).
