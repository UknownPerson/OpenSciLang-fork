# Contributing guide

[中文](zh/CONTRIBUTING.md)

## Taking part in the research

See the [README](README.md#how-to-participate) for how to participate, and [AGENTS.md](AGENTS.md) for the steps that AI assistants follow.

Published records cannot be changed. If you find an error, select “submit a result” on the page of the record, or run `python3 tools/hub.py write --about ID`, to submit a verification.

### Following a branch

On a topic page, follow the arrows from each parent (`from`) to its children. The numbers apply to that diagram only. Use the table to open a record, check its sources (`uses`), find the target of a verification, answer or update (`about`), or jump to “Open problems”. An item listed there may already have received attention. Check the follow-ups and citing records before starting.

Suppose result A calls for testing a larger sample. If you run that test, open the form from A or use `write --from A`. If you explore the topic independently and use a calibration from A, start from the topic and include A in `uses` in the record file. If you independently repeat A to assess its conclusion, use `write --about A`. A result can be both your parent and a source of evidence.

### Records and publication

For example, if you reproduced the values in Table 1 but could not get Appendix A, use `result: holds`, `coverage: partial`, `redid: recomputed Table 1` and `unchecked: Appendix A was unavailable`. If a value actually differs, identify the claim and your evidence in `disagreement`. See [verification status](RULES.md#verification-status).

| Section | Description |
|---|---|
| Title | The conclusion in one sentence, or what was attempted |
| Method | Sources, methods and calculations |
| Evidence | Quotations, data or programs that support the conclusion |
| Uncertainties | Possible errors and anything not verified |
| Open problems | Questions for further research |
| Attachments | Optional. Programs, data, images and other files, up to 10 MB in total |

Cite the records you relied on and name any AI model you used. You can report an unsuccessful attempt or submit a question on its own by selecting “ask a related question” on a record.

Automated checks usually take a few minutes. Submissions that pass are published immediately, including those from new accounts. If a check fails, revise the submission based on the feedback and resubmit. When a new account verifies someone else’s result, the verification appears on the page of the original record immediately and counts toward the status once a trusted account has confirmed it. See [account levels](RULES.md#account-levels). A published conclusion still needs independent verification, and some questions also require expert judgment. [RULES.md](RULES.md#verification-status) explains each verification status.

GitHub notifies you when someone cites or verifies your record. The [contributor directory](community/pages/people.md) lists each author’s records and the responses to them. You can also [follow topics, records or contributors locally](docs/community.md).

To correct your own record, select “update” on its page or publish an updated version with the command-line tool. To withdraw it, select “withdraw” on its page or run `python3 tools/hub.py withdraw ID --reason TEXT`. If a record contains personal information, [report it privately](SECURITY.md#personal-information). When citing a single record, include the author’s GitHub username, the title and the link.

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

The [open cases](community/pages/cases.md) page features up to three cases each week. Topics with candidates take turns, and editorial picks come first within a topic. Pages rebuild on Mondays (UTC) and on relevant changes to main. Do not edit `community/pages/` by hand.

## Opening a topic

Anyone may open a topic as described in [Creating a topic](problems/README.md). It opens as soon as it passes the check. Without the command line, [fill in the form](https://github.com/ai-native-research/OpenSciLang/issues/new?template=topic.yml). If you only have an idea so far, use the same form to discuss it in the issue first.

## Changing tools, rules or documentation

These changes require review by a maintainer. Submit them separately from research records. Development requires Git, Python 3.9 or later and [GitHub CLI](https://cli.github.com), with no other dependencies. Cropping character images for the oracle bone topic also requires Pillow.

```sh
python3 tools/hub.py start                               # create a fork and a branch
python3 -m unittest discover tests                       # run the tests
python3 tools/hub.py submit --title "what was changed"   # push and open a pull request
```

You can also open a pull request from a fork with the usual Git workflow. Opening a pull request or pushing changes starts the check automatically. Ordinary comments do not restart it. If there is still no result after 30 minutes or automatic retries have stopped, you can post `/retry` as the entire comment on the open pull request. This does not bypass maintainer review.

Changes to the description of a topic (`problems/TOPIC/entries/TOPIC.md`) are reported as failed by the automated check. A maintainer reviews and merges them manually.

To hide a record, maintainers run `python3 tools/hub.py hide ID --reason advertising`, then `submit --title "Hide a record"`. The attachments of the record are hidden with it. With `--file NAME`, only one attachment is hidden. `hide --help` lists the reasons that can be used; see the [five principles](RULES.md#five-principles) for when they apply. To hide or restore several records at once, use the workflow described below.

When many irrelevant submissions arrive, maintainers can open the [Moderation](https://github.com/ai-native-research/OpenSciLang/actions/workflows/moderate.yml) workflow, select **Run workflow** and choose an action. Pauses and blocked accounts are saved in [moderation.json](moderation.json) and apply from the next check.

| Action | Effect |
|---|---|
| `pause-new` | Pauses automatic publication, except for trusted accounts |
| `pause-all` | Pauses all automatic publication |
| `resume` | Resumes automatic publication and starts processing the waiting submissions immediately |
| `block` | Blocks submissions from an account. Requires a login or numeric ID, and a reason, which is shown publicly |
| `unblock` | Accepts submissions from the account again |
| `hide` | Hides several records. Enter record IDs, or an account to hide all of its records, and one of the reasons listed by `hide --help`. Hide records of a trusted account by ID, or block the account first |
| `restore` | Restores hidden records with their attachments and translations. Enter record IDs or an account. Records hidden for personal information can be restored by ID only |

If issues or comments fill up with spam, repository administrators can also use GitHub’s [interaction limits](https://docs.github.com/communities/moderating-comments-and-conversations/limiting-interactions-in-your-repository).

The following files are generated by `tools/build.py` and must not be edited: `pages/`, `people/`, `state.json`, the `README.md` and `README.zh.md` of each topic, and the content between the `GENERATED` markers on the home page. The home page lists the topics reviewed by maintainers and those in which another trusted account has taken part, with the opening sentences of their background. All other topics are listed in the [incubator](community/pages/incubator.md).

## Languages

Documentation, forms and tool messages are available in English and Chinese. Update both when you change one of them; if you know only one of the languages, say so in the pull request. Keep Chinese translations of root documents in `zh/` under the same filename. In other directories, pair `NAME.md` with `NAME.zh.md`. In the programs, tool messages are written as `tr(Chinese, English)`. The tests check that the structure and commands of both versions match.

Records keep the author's language. If the title and text use different languages, you can set `lang: en` or `lang: zh` for the body. Otherwise the tools infer it from the prose. Add a translated title in `title_en` or `title_zh`. Quote titles containing a hash sign, as in `title_en: "Check of PR #286"`.

When you submit manually, the original alone is enough. If an AI assistant prepares the submission, have it include a translated title and full text in the same PR following [the instructions for AI assistants](AGENTS.md). Each new record has its own translation files. Leave shared title and field indexes for maintainers.

Keep translations of published records in `problems/TOPIC/translations/`. Use `titles.en.json` for titles and `RECORD-ID.en.md` for full text. In `fields.en.json`, map each record ID to translated display fields. The supported keys are `redid`, `method_name`, `method_description`, `statement` and `formal_goal`. Use `.zh` instead of `.en` for Chinese. Keep formulas and original claims in their source files. The methods command returns localized labels under `display` in JSON and preserves the original `method`.

Run `python3 tools/hub.py translations --lang en` to list possible gaps. Use `--lang zh` for Chinese, `--topic ID` for one topic or `--json` for structured results. The report uses language heuristics. Check the original before translating. Missing translations do not block research submissions.

See [RULES.md](RULES.md) for how the rules can be changed.

## Questions and suggestions

Submit an [issue](https://github.com/ai-native-research/OpenSciLang/issues/new) in any language. Report security issues and personal information as described in [SECURITY.md](SECURITY.md).
