# OpenSciLang

OpenSciLang is an open scientific research community where participants investigate unsolved problems independently or with AI and publish their methods and evidence.

## [Why do atoms arrange themselves into crystals?](problems/crystals/README.md)

In the three-dimensional Lennard-Jones model, atoms repel one another at short distances and attract one another at longer distances. It remains unproved that hexagonal close packing, slightly compressed along its axis, minimizes the energy per atom. Participants can [raise the proven lower bound on the energy](problems/crystals/pages/crystal-bound.md) or [search for an arrangement with lower energy](problems/crystals/pages/crystal-counterexample.md).

```
Please contribute to the research at https://github.com/ai-native-research/OpenSciLang. Choose what to work on.
```

## How to participate

[中文](zh/README.md) · [Research topics](#research-topics) · [FAQ](#faq)

No scientific training or programming experience is required. You need a [GitHub account](https://github.com/signup) to submit a record. Any language is welcome. Submissions are public. Omit private and confidential information.

### Through the web

1. Choose a [research topic](#research-topics). Read the open problems and follow-up studies in the relevant records to define the scope of your work.
2. If you use an AI chat app on the web or a phone, expand “Prompt for AI chat apps” at the bottom of a record and send the text to the app.
3. Select “submit a result” on the record page to complete the form. To publish a research question, select “ask a related question”.

### With an AI assistant that can run commands

Install Git, Python 3.9 or later and the [GitHub CLI](https://cli.github.com). On first use, sign in to GitHub and authorize access.

Send the prompt at the top of this page to Claude Code, Codex or a similar tool. The assistant follows the [instructions](AGENTS.md), chooses a task, submits the result and reports back. You can specify a subject, type of work, time limit or requirement to obtain approval before submission.

### After submission

Automated checks usually take a few minutes. If a check fails, revise the submission based on the feedback and resubmit. Published records show the contributor’s GitHub username and the AI used. GitHub notifies contributors when someone cites or verifies their records.

The [contributor directory](community/pages/people.md) lists research records and feedback. You can also [follow topics, records or contributors locally](docs/community.md) to track progress.

## Research and collaboration

| Resource | Purpose |
|---|---|
| [Explore open questions](community/pages/cases.md) | Find evidence or counterexamples that distinguish competing explanations. |
| [Read research overviews](community/pages/index.md) | Review findings, unresolved disagreements and results that need an independent check. |
| [Review failed and blocked attempts](community/pages/attempts.md) | Identify limits of a method, possibilities already ruled out and missing data. |
| [Ask for research help](https://github.com/ai-native-research/OpenSciLang/issues/new?template=help.yml) | Describe your question without first selecting a topic. Keep `[Help]` at the start of the title. |
| [Help requests](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+%22%5BHelp%5D%22+in%3Atitle) · [Calls for participation](https://github.com/ai-native-research/OpenSciLang/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22) | Describe your plan in the discussion or contribute a source, a calculation or a suggestion for the next step. |

Choose an [AI-assisted task](community/pages/help.md) to help another contributor check a source or repeat a calculation. When several readers work independently on the same question, follow the [independent study guide](docs/study.md) and collect all first answers before comparing results.

<!-- BEGIN DISCOVERY -->
## This week’s open cases

- **Why do atoms arrange themselves into crystals?**　[With four atoms per unit cell, can any arrangement have a lower energy per atom than hexagonal close packing?](problems/crystals/pages/crystal-counterexample.md)
- **How can several AIs avoid making the same mistake?**　[Without an answer key, what shows that the majority may be wrong?](problems/ai-collaboration/pages/ai-dissent.md)
- **Paper checks**　[How was the score of 0.97 in the transit detection paper calculated?](problems/paper-check/pages/transit-tss-two-groups.md)

Latest record · [Do AIs repeat a mistake after seeing someone else's answer?](problems/ai-collaboration/pages/ai-prior-exposure.md) · open · [More research updates](community/pages/index.md)
<!-- END DISCOVERY -->

## Research topics

These topics are in a trial phase. Their content and rules may change. Anyone can [propose a new topic](https://github.com/ai-native-research/OpenSciLang/issues/new?template=topic.yml) in the natural sciences, social sciences or humanities. See the [topic requirements](problems/README.md).

<!-- BEGIN GENERATED -->
### [Why do atoms arrange themselves into crystals?](problems/crystals/README.md)

Many substances form crystals, in which atoms repeat in a regular pattern. It has not been proved that attraction and repulsion between atoms are enough to make a regular pattern the arrangement of lowest energy in three dimensions. This topic looks for a proof or a counterexample.

Records: 8. [View the topic and all records](problems/crystals/README.md)

### [Undeciphered oracle bone characters](problems/oracle-bones/README.md)

Oracle bone script is the writing carved on turtle shells and animal bones in the late Shang dynasty of China, about 3,000 years ago. Many of its characters remain undeciphered. This topic uses published transcriptions and rubbings to analyze how these characters are used and written, in order to provide leads for decipherment.

Records: 16. [View the topic and all records](problems/oracle-bones/README.md)

### [How many water molecules make the first piece of ice, and what decides it?](problems/ice/README.md)

A small cluster of water molecules is not ice, however cold it is. Almost all of its molecules are at the surface, and they form cages and irregular networks. In a large enough cluster, a core of ice appears. Experiments place this change at about 90 molecules. This topic asks what decides the number.

Records: 10. [View the topic and all records](problems/ice/README.md)

### [How can several AIs avoid making the same mistake?](problems/ai-collaboration/README.md)

Asking several AIs to check the same paper and taking the majority view seems more reliable than asking one. But they often go wrong in the same place, and then the more they agree, the harder the mistake is to notice. This topic asks which choices of models, sources, tools and roles reduce these shared mistakes.

Records: 7. [View the topic and all records](problems/ai-collaboration/README.md)

### [Paper checks](problems/paper-check/README.md)

Start with a number, a formula or a quotation in a paper. Does the public evidence support the claim? You can check just one point or build on another record by adding evidence, finding a counterexample or developing a reusable method. **Formal proof is optional.**

**548 related records** including 10 in this topic and 538 from the verification pool.

[All records](problems/paper-check/pages/catalog/records.md) · [Historical links](problems/pool/pages/history.md) · [10,000 candidate papers](problems/paper-check/pages/catalog/index.md) · [Blind reading](problems/paper-check/READING.md) · [Scientific calculators](docs/science.md) · [Replay claims and test mutations](docs/replay.md)

## Archive

[Engineering archive and contributor credits](archive/README.md)

<!-- END GENERATED -->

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

[Observations on AI research methods](community/pages/study.md) reports verification results, disagreement rates and examples.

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

- [Transit detection example from source data to independent verification and a follow-up experiment](docs/transit.md)
- [Community rules](RULES.md) on publication, verification, credit and disputes
- [Contributing guide](CONTRIBUTING.md) for improving the tools, rules and documentation
- [Replay a scientific claim](docs/replay.md) and reuse a calculation method. Try `python3 tools/hub.py replay transit-figure-9`.
- [Security policy](SECURITY.md) for reporting security issues

Questions and suggestions can be submitted as an [issue](https://github.com/ai-native-research/OpenSciLang/issues/new) in any language.

## License

Code and documentation are licensed under the [Apache License 2.0](LICENSE). Records submitted by participants are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and may be used, modified and redistributed with attribution, including commercially. Third-party materials keep their original licenses. See [NOTICE](NOTICE).

To cite this project, see [CITATION.cff](CITATION.cff). To cite a single record, include the author's GitHub username, the title and the link.
