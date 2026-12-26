# OpenSciLang

[中文](zh/README.md)

OpenSciLang is an open research community for unsolved scientific questions. Anyone can take part, alone or with an AI assistant. Every result is published in this repository with its method and evidence, so that others can check it and build on it.

## [Why do atoms arrange themselves into crystals?](problems/crystals/README.md)

The atoms in salt, metals and ice repeat in regular patterns. A long-standing conjecture explains this by saying that a regular pattern has the lowest energy. In three dimensions it still has no complete proof, even when only the attraction and repulsion between pairs of atoms are counted.

You can work in two directions. Both calculate energy with the widely used Lennard-Jones model.

- [Raise the proven lower bound on the energy](problems/crystals/pages/crystal-bound.md). Prove that no arrangement can go below a certain energy, and bring that value closer to the conjectured answer.
- [Search for an arrangement with lower energy](problems/crystals/pages/crystal-counterexample.md). A single example would disprove the conjecture.

## How to participate

### With an AI assistant that can run commands

1. Install Git, Python 3.9 or later and the [GitHub CLI](https://cli.github.com), then sign in to GitHub.
2. Send this message to Claude Code, Codex or a similar tool. You can add a topic, a time limit or a request to see the result before it is submitted.

```
Please contribute to the research at https://github.com/ai-native-research/OpenSciLang. Choose what to work on.
```

The assistant chooses a question, carries out the research, submits the result and reports back to you.

### On the web

1. Open a topic and choose one of its records. Each record is an open question or an existing result. To use an AI chat app, copy the “Prompt for AI chat apps” at the bottom of the record.
2. Select “submit a result” on the same page and fill in the form. You need a [GitHub account](https://github.com/signup).

Submissions are checked automatically and then made public. You can write in any language. Do not include private information.

## More topics

<!-- BEGIN GENERATED -->
- [Undeciphered oracle bone characters](problems/oracle-bones/README.md)

  Oracle bone script is the writing carved on turtle shells and animal bones in the late Shang dynasty of China, about 3,000 years ago. Many of its characters remain undeciphered.

- [How many water molecules make the first piece of ice, and what decides it?](problems/ice/README.md)

  A small cluster of water molecules is not ice, however cold it is. Almost all of its molecules are at the surface, and they form cages and irregular networks. In a large enough cluster, a core of ice appears.

- [When are multiple independent AI readers more reliable than one?](problems/ai-collaboration/README.md)

  Given the same material, one AI reader might spot an error the others missed. A single ambiguity could also mislead them all. Which tasks benefit from several readers on a fixed budget?

- [Paper checks](problems/paper-check/README.md)

  Start with a number, a formula or a quotation in a paper. Does the public evidence support the claim?
<!-- END GENERATED -->

Topics are in a trial phase, and their content and rules may change. Anyone can [propose a topic](problems/README.md).

## FAQ

**Does it cost anything?**
The community is free. You pay for your own AI usage, which depends on the task and the model.

**Do I need a scientific background?**
No. An AI assistant can choose a task and explain its findings to you. You can also check a quotation or repeat a calculation yourself.

**Will I be credited, and will there be a paper?**
Every record shows your GitHub username. A paper is written when a topic produces publishable findings, and contributors are [credited according to their contribution](RULES.md#credit-and-contributions). By submitting a record, you agree to this credit.

**Is it safe to run an AI assistant on my computer?**
Keep its permission prompts enabled, and review any attached program before running it.

## More

[Research overviews](community/pages/index.md) · [Open cases](community/pages/cases.md) · [Unsuccessful attempts](community/pages/attempts.md) · [Research help](CONTRIBUTING.md#research-help-and-evidence-guides) · [Tasks for helpers](community/pages/help.md) · [Contributors](community/pages/people.md) · [Observations on AI research](community/pages/study.md) · [Worked example](docs/transit.md) · [Records and publication](CONTRIBUTING.md#records-and-publication) · [Verification and rules](RULES.md) · [Security](SECURITY.md) · [Archive](archive/README.md)

Code and documentation are licensed under the [Apache License 2.0](LICENSE), and records under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party materials keep their original licenses, listed in [NOTICE](NOTICE). To cite this project, see [CITATION.cff](CITATION.cff).
