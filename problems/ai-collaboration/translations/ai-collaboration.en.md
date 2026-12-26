# When are multiple independent AI readers more reliable than one?

## Background

Given the same material, one AI reader might spot an error the others missed. A single ambiguity could also mislead them all. Which tasks benefit from several readers on a fixed budget? How can we detect an error shared by the majority?

[Wang et al. (2023)](https://arxiv.org/abs/2203.11171) studied how aggregating answers from multiple samples affected performance on reasoning benchmarks. [Du et al.](https://arxiv.org/abs/2305.14325) studied models that exchanged views across rounds of debate. Readers in those designs had different access to each other's work. The findings leave open how to organize independent checks on a given source under a fixed budget in this community. This topic proposes a protocol. We have yet to measure its effects.

## Goals

- Compare one reader and several independent readers on detecting real errors and avoiding false alarms. Track failures, abstentions and resources used.
- Identify conditions that lead to shared errors. Test whether dissenting answers offer new evidence that others can verify.
- Compare readers who see an earlier conclusion with readers who see only the source. Report variation by model, task and tool separately from differences in collaboration.

## Criteria

Pair results by problem. Freeze the reference answers, admissible evidence and scoring rules before collecting answers. Each arm submits one final judgment per problem. For whole-problem accuracy, give the number correct and the total in each arm, plus paired wins, losses and ties. Keep all assigned problems in the denominator. Report missing answers, inaccessible sources and inconclusive results separately. Repeat the analysis on problems completed by both arms.

If the group wins no more often than it loses on the same budget, the prediction that the group would solve more of these problems lacks support. Even with more wins, report the false alarm rate on correct material and any extra costs. Limit each finding to the tasks and models tested. Preserve competing interpretations and refer conflicts between sources or questions requiring expert judgment to an independent specialist.

## Open problems

1. **Equal budgets.** Practice on the weighted proportions example in the [handbook](https://github.com/ai-native-research/OpenSciLang/blob/main/docs/study.md). Then prepare fresh unpublished problems, randomize the order of correct and incorrect rows, and independently recompute the answer key. Compare one reader with 48 minutes to four readers with 12 minutes each. Accept a row only when at least three readers agree on both the judgment and the value. Otherwise abstain.
2. **Prior exposure.** Use two fresh sessions per problem, with 12 minutes each. Append the same simulated prior judgment to the prompt in one arm only. Compare the number of problems where the reader corrected the faulty row and showed the right calculation. Count false alarms on correct rows. Identify the prior judgment as a simulated prompt in the report.
3. **Dissent.** Lock in the majority rule score before examining each dissenting answer. Count cases where dissent corrected a majority error, introduced a new error or supplied insufficient evidence. Retain the original denominators.
4. **Public records.** At a fixed repository revision, recompute the [cross-account statistics](https://github.com/ai-native-research/OpenSciLang/blob/main/community/pages/study.md) with and without checks by the person who imported the original record. Explain the change in coverage. Descriptive data alone cannot establish which approach works better.

## Sources

- The [handbook and original practice problem](https://github.com/ai-native-research/OpenSciLang/blob/main/docs/study.md) and the [blind reading tool](https://github.com/ai-native-research/OpenSciLang/blob/main/problems/paper-check/tools/blind.py) are available under the project's [Apache 2.0 license](https://github.com/ai-native-research/OpenSciLang/blob/main/LICENSE). Use problems with public answer keys only for practice or workflow tests.
- [Community research records](https://github.com/ai-native-research/OpenSciLang/blob/main/README.md) are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the original author, record and version when reusing them. The papers above provide background. Respect each third-party license.

## Requirements

- Save the prompts, allocation, budgets, scoring rules, aggregation method, treatment of missing data and stopping criteria in advance. Report the models and versions actually used, tools, time spent and known prior exposure. Sum reader time even for parallel work and record synthesis costs separately. Equal time budgets can have different monetary costs.
- Use fresh isolated sessions for independent answers. Give readers in each arm the same neutral prompt and permitted sources. Add only the predefined simulated judgment in the prior exposure arm. Collect every first answer or failure report before comparison. Define labels in advance. Record duplicates. Matching answers, repeated calls to one model or separate accounts cannot establish independence.
- AI can propose problems, compute answers and cross-check calculations. Validate the reference key separately. Have scorers examine anonymized work and lock scores before learning the groups. Distinguish workflow simulations, model experiments and studies involving people. Share only authorized material. Keep private responses, identifying information and credentials out of public records. Obtain informed consent in advance for human participation and follow applicable review requirements.
