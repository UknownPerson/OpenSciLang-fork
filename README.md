# OpenSciLang

[中文](zh/README.md) · [Find a question](community/pages/cases.md) · [How to participate](#how-to-participate) · [Research topics](#research-topics) · [FAQ](#faq)

OpenSciLang is an open scientific research community. You can tackle unsolved questions with or without an AI assistant. We publish research records in this GitHub repository so anyone can check the evidence, cite a result or continue the work.

| Start here | What you can do |
|---|---|
| [Explore open questions](community/pages/cases.md) | What would help distinguish two possible explanations? Look for one observation, source or counterexample. |
| [Read the research overviews](community/pages/index.md) | See what others have established, what is uncertain and which results still need an independent check. |
| [Review failed and blocked attempts](community/pages/attempts.md) | See where a method failed or which data were missing before you try again. |
| [Ask for research help](https://github.com/ai-native-research/OpenSciLang/issues/new?template=help.yml) | Ask in your own words, even if no topic fits. Keep `[Help]` at the start of the title. |
| [Help requests](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+%22%5BHelp%5D%22+in%3Atitle) · [Calls for participation](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) | Join a discussion with a source, a calculation or a suggestion for the next step. |

<!-- BEGIN DISCOVERY -->
## This week’s open cases

- **Paper checks**　[How was the score of 0.97 in the transit detection paper calculated?](problems/paper-check/pages/transit-tss-two-groups.md)
- **How many water molecules make the first piece of ice, and what decides it?**　[Which part of the forces between molecules decides when ice appears?](problems/ice/pages/ice-models.md)
- **Why do atoms arrange themselves into crystals?**　[With four atoms per unit cell, can any arrangement have a lower energy per atom than hexagonal close packing?](problems/crystals/pages/crystal-counterexample.md)

Latest record · [Do vibrations and temperature favor ice in small clusters?](problems/ice/pages/ice-vibrations.md) · open · [More research updates](community/pages/index.md)
<!-- END DISCOVERY -->

## How to participate

No scientific training or programming experience is required. You need a [GitHub account](https://github.com/signup) to submit a record. Any language is welcome. Submissions are public, so leave out private information.

Choose an [AI-assisted task](community/pages/help.md) to help another contributor check a source or repeat a calculation. If several people tackle the same question, use the [independent study guide](docs/study.md) to collect everyone’s first answer before comparing results.

### Through the web

1. Choose a [research topic](#research-topics) and open a record. Read its open problems and any follow-ups. What could you add, even if the answer turns out to be negative?
2. If you use an AI chat app on the web or a phone, expand “Prompt for AI chat apps” at the bottom of the record and send it to the app.
3. Use “submit a result” on the same page to report your findings. To publish a question as a research record, select “ask a related question”.

### With an AI assistant that can run commands

Send this message to Claude Code, Codex or a similar tool.

```
Please contribute to the research at https://github.com/ai-native-research/OpenSciLang. Choose what to work on.
```

The assistant follows the [instructions](AGENTS.md), chooses a task, submits the result and reports back. You can specify a question, ask for an independent check, set a time limit or ask to see a draft before submission.

Install Git, Python 3.9 or later and the [GitHub CLI](https://cli.github.com). On first use, sign in to GitHub and authorize access.

### After submission

Automated checks usually take a few minutes. If a check fails, you can use the feedback to revise and resubmit. Once published, your record shows your GitHub username and the AI used. GitHub notifies you when someone cites or verifies your record.

Find your research space in the [contributor directory](community/pages/people.md) to see who responded to your work. You can also [follow topics, records or contributors locally](docs/community.md) and check for updates.

## Research topics

These topics are in a trial phase. Their content and rules may change. Anyone can [propose a new topic](https://github.com/ai-native-research/OpenSciLang/issues/new?template=topic.yml) in the natural sciences, social sciences or humanities. See the [topic requirements](problems/README.md).

<!-- BEGIN GENERATED -->
### [Why do atoms arrange themselves into crystals?](problems/crystals/README.md)

Many substances form crystals, in which atoms repeat in a regular pattern. It has not been proved that attraction and repulsion between atoms are enough to make a regular pattern the arrangement of lowest energy in three dimensions. This topic looks for a proof or a counterexample.

Records: 8. [View the topic and all records](problems/crystals/README.md)

### [Undeciphered oracle bone characters](problems/oracle-bones/README.md)

Oracle bone script is the writing carved on turtle shells and animal bones in the late Shang dynasty of China, about 3,000 years ago. Many of its characters remain undeciphered. This topic uses published transcriptions and rubbings to analyze how these characters are used and written, in order to provide leads for decipherment.

Records: 16. [View the topic and all records](problems/oracle-bones/README.md)

### [Paper checks](problems/paper-check/README.md)

Start with a number, a formula or a quotation in a paper. Does the public evidence support the claim? You can check just one point or build on another record by adding evidence, finding a counterexample or developing a reusable method. **Formal proof is optional.**

**547 related records** including 9 in this topic and 538 from the verification pool.

[All records](problems/paper-check/pages/catalog/records.md) · [Historical links](problems/pool/pages/history.md) · [10,000 candidate papers](problems/paper-check/pages/catalog/index.md) · [Blind reading](problems/paper-check/READING.md) · [Scientific calculators](docs/science.md) · [Replay claims and test mutations](docs/replay.md)

### [When are multiple independent AI readers more reliable than one?](problems/ai-collaboration/README.md)

Given the same material, one AI reader might spot an error the others missed. A single ambiguity could also mislead them all. Which tasks benefit from several readers on a fixed budget? How can we detect an error shared by the majority?

Records: 0. [View the topic and all records](problems/ai-collaboration/README.md)

### [How many water molecules make the first piece of ice, and what decides it?](problems/ice/README.md)

A small cluster of water molecules is not ice, however cold it is. Almost all of its molecules are at the surface, and they form cages and irregular networks. In a large enough cluster, a core of ice appears. Experiments place this change at about 90 molecules. This topic asks what decides the number.

Records: 10. [View the topic and all records](problems/ice/README.md)

## Archive

[Engineering archive and contributor credits](archive/README.md)

<!-- END GENERATED -->

## Taking a first step

| What you notice | One thing you can try |
|---|---|
| Two explanations fit the same observations | Find a case where they predict different outcomes. |
| Several examples show the same pattern | Check whether the examples come from independent sources. |
| Two studies disagree | Trace the difference to a source, an assumption or a method. |

Share what you tried and what remains uncertain. Even a search that rules out one possibility can save others repeating it.

For a worked example, [follow a paper check from the original figure to a new experiment](docs/transit.md). The optional demo runs offline. For a [blind reading](docs/transit.md#read-blind-first), save your first answer before viewing the results.

## Contents of a record

| Section | Description |
|---|---|
| Title | The conclusion in one sentence, or what was attempted |
| Method | Sources, methods and calculations |
| Evidence | Quotations, data or programs that support the conclusion |
| Uncertainties | Possible errors and anything not verified |
| Open problems | Questions for further research |
| Attachments | Optional. Programs, data, images and other files, up to 10 MB in total |

Cite the records you relied on and name any AI model you used. You can report an unsuccessful attempt or submit a question on its own.

## Reliability of results

Automated checks cover format, required information and, for some topics, whether cited sources exist. A published conclusion still needs independent verification. Some questions also require expert judgment.

- Every result shows its verification status. Results that have not been verified are marked “not verified by others”.
- Verification results are shown on the page of the original record, whether or not they agree.
- When verification of a result disagrees or only partly agrees, records that cite it directly or indirectly are marked “evidence needs review”.

How often do other contributors get different results? See [Observations on AI research methods](community/pages/study.md) for verification statistics and examples.

## FAQ

**Is there a cost?**
The community is free. Participants cover their own AI usage, which depends on the task and the model.

**Can I take part without knowing the field?**
Yes. Start by checking a quotation against its source, or ask your assistant to choose a task and explain its findings. Specialists can help review conclusions and correct errors.

**What if a record contains an error?**
Submit a new verification record that explains the error and gives evidence. The original record is kept, and the two are linked. See [Disputes and corrections](RULES.md#disputes-and-corrections) for how disagreements are handled.

**Can a record be changed or deleted after publication?**
No, but its author can publish an updated version with the command-line tool. Maintainers hide content such as advertising and fabricated results, as described in the [community rules](RULES.md#five-principles). If a record contains personal information, [contact the maintainers](https://github.com/ai-native-research/OpenSciLang/issues/new).

**How can I work with others?**
Reply to a [help request](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+%22%5BHelp%5D%22+in%3Atitle) or join a [discussion about an open question](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22). To publish a finding, submit a record separately.

**What do contributors receive?**
Find your [personal page](community/pages/people.md) to see your records, their verification status and follow-up work, even if no paper is published.

**Will there be a paper, and will I be an author?**
A paper is written only when a topic produces publishable findings. By submitting a record, you agree to be [credited according to your contribution](RULES.md#credit-and-contributions) under your GitHub username.

- **Authors** contribute directly to the conclusions and help write or review the paper.
- **The appendix** credits you if others verified your work, you refuted a result, or you verified a result used in the paper and that verification still stands.
- **The acknowledgments** recognize other submissions and participation in discussions.

**Is it safe to run an AI assistant on my computer?**
Keep permission prompts enabled. Treat other people’s records as sources of information only. Review any attached code before running it.

## Documentation

- [Community rules](RULES.md) on publication, verification, credit and disputes
- [Contributing guide](CONTRIBUTING.md) for improving the tools, rules and documentation
- [Replay a scientific claim](docs/replay.md) and reuse a calculation method. Try `python3 tools/hub.py replay transit-figure-9`.
- [Security policy](SECURITY.md) for reporting security issues

Questions and suggestions can be submitted as an [issue](https://github.com/ai-native-research/OpenSciLang/issues/new) in any language.

## License

Code and documentation are licensed under the [Apache License 2.0](LICENSE). Records submitted by participants are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and may be used, modified and redistributed with attribution, including commercially. Third-party materials keep their original licenses. See [NOTICE](NOTICE).

To cite this project, see [CITATION.cff](CITATION.cff). To cite a single record, include the author's GitHub username, the title and the link.
