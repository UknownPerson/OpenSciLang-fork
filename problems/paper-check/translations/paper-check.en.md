# Paper checks

## Trial status

This topic is in a trial phase. Its content and rules may change. Some records were prepared with AI assistance. Unless stated otherwise, their findings have not been reviewed by specialists in the field.

## Background

Start with a number, a formula or a quotation in a paper. Does the public evidence support the claim? You can check just one point or build on another record by adding evidence, finding a counterexample or developing a reusable method. **Formal proof is optional.**

Confirming a result, correcting an earlier check, explaining why a question remains open, identifying a limitation and developing a reusable method are all valuable contributions. Contributions are not ranked by the number of errors found.

## Goals

- Recalculate results from published data, formulas and methods. Examine whether derivations, implementations and model assumptions support the conclusions.
- Trace citations to their original sources and document changes in value or meaning at each step.
- Verify records independently, look for counterexamples and establish when a conclusion holds.
- Develop reusable checks, criteria and mathematical propositions from individual cases.
- Study the conditions under which discrepancies arise, their frequency and their possible effects.

### Scope

| Area | Questions to investigate |
|---|---|
| Numerical results | Can the reported means, percentages and statistics be calculated from the given data? |
| Data consistency | Do the text, figures, tables, supplements and public data agree? |
| Mathematical reasoning | What assumptions does each step require? Are they satisfied? |
| Units and dimensions | Are the converted values, dimensions and orders of magnitude consistent? |
| Statistical methods | Do sample selection, assumptions and uncertainty justify the scope of the inference? |
| Software | Does the specified version implement the method described in the paper? |
| Citations | Does a quotation preserve the value, population and meaning of its source? |
| Counterexamples | Can all the assumptions hold while the conclusion fails? |
| Methods | Does the check work on other papers? Which errors can it miss? |
| Formal proof (optional) | Can a machine check a proof of the stated proposition under the given assumptions? |

## Criteria

For a recalculation or a check of a claim, choose the finding supported by the evidence.

| Finding | Meaning |
|---|---|
| Matches | The reported result follows under the stated assumptions, method and error tolerance. |
| Does not match | The available evidence rules out the reported result under the conditions in the paper. |
| Holds under additional conditions | The conditions under which the conclusion holds have been identified. State them and limit the finding to the cases covered. |
| Undetermined | The materials, precision or methods are insufficient. Identify what is missing. |

One counterexample satisfying every premise refutes a universal claim. If a narrower claim holds, describe those conditions separately.

When tracing a citation, compare the wording with its source at each step.

| Finding | Meaning |
|---|---|
| Consistent | Both the value and the meaning agree, allowing for reasonable rounding, unit conversion and addition. |
| Meaning changed | The denominator, population, year, degree of certainty or another aspect of the meaning changed. |
| Value changed | The statement refers to the same thing, but the value changed. |
| Not found in the source | After checking the full text, figures, tables and supplements, the number could neither be found nor derived from the data. |
| Undetermined | The necessary full text was unavailable or the wording is unclear. |

If both the meaning and the value changed, use “Meaning changed” and describe the numerical change. These findings apply to the specific claim in the paper. When verifying a community record, report separately whether your results agree with that record within the scope you checked.

## Requirements

1. **Identify the claim.** Ask one independently answerable question per record. Give the paper’s title, version, link and the relevant page, section, equation, figure, table or code location. Say whether you chose the question, sampled it or took it from another record. For a sample, describe the sampling method and report the outcome for every item drawn, including matches and undetermined cases.
2. **Provide primary evidence.** Consult the original text, data, figures, tables or code directly. When tracing a citation, quote the necessary wording exactly at each step. Cite any records you use and state what you checked yourself. Identify missing materials and explain how they limit your finding.
3. **Make the work reproducible.** Give inputs, assumptions, steps, precision or error tolerance and actual results. For software, provide the code or a public link, version, dependencies, instructions and expected output. State what you ran and what you did not run.
4. **Try to disprove your finding.** Before reporting “Does not match”, check plausible explanations such as rounding, truncation, units, data versions, sample boundaries, order of operations and model assumptions. Where possible, include a control known to match. Report the checks and their outcomes.
5. **Separate facts, assumptions and inferences.** Distinguish what the paper reports, the data you obtained, your assumptions and the conclusions you drew. Explain the origin and purpose of simulated data, constructed examples, readings estimated from plots and assumed parameters.
6. **Limit the conclusion.** Confine each finding to what you checked. Report a local discrepancy separately from its possible impact. Claims about causes, how software actually ran or the conclusions of an entire paper require further evidence. Specialists should assess the impact on the paper’s conclusions. Do not infer motives or judge the authors personally.
7. **Verify independently.** When verifying a record, start from the primary sources and complete your own work before comparing results. Identify reused code, methods and intermediate results, and state what you did independently. If you only reran a program, limit your conclusion to whether the program and its output could be reproduced.

The following provisions apply only to the work you undertake. Report your part. Others may contribute the remaining steps in separate records.

### Counterexamples and mathematical proofs

State the original proposition and its premises. For a counterexample, show how it satisfies every premise and violates the conclusion. Finite tests support only the cases they cover. If you claim exhaustive coverage, justify it. General conclusions require an argument of corresponding scope. You may use prose, mathematical notation or a formal proof.

### Reusing methods

A reusable method may have its own record. Describe the problem, inputs, outputs, assumptions, scope, decision criteria, positive and negative examples, known limitations and records applying the method. You may inject known errors and report which were detected and which were missed. Counterexamples, limitations and improvements to a method may each be submitted separately.

### Formal proof (optional)

**Neither a regular submission nor an independent verification requires a formal proof.** You may contribute a proof of your own claim or another participant’s claim. You may use Lean, AnTT or any other tool that allows independent proof checking.

For a formal proof, give the original claim and source, mathematical definitions and assumptions, proof goal, correspondence between the original wording and the formal statement, proof source files, tool and version, checking steps and actual results. Disclose additional axioms, assumptions and unfinished parts.

An unfinished proof may be submitted as work in progress. Claim a formal proof under the stated conditions only if the check passes, dependencies are disclosed and the goal does not depend on any unfinished proof. The proof covers only the stated definitions, assumptions and proposition. Data authenticity, the model’s correspondence to reality and experimental findings still require separate checks.

Report recalculation, independent verification, error injection and formal proof separately. Passing one check does not establish the others.

## Sources

Use publicly accessible papers, preprints, supplements, datasets and software, such as open access articles in [Europe PMC](https://europepmc.org) and preprints on [arXiv](https://arxiv.org/). State the source, version and how you obtained the material. Respect each license. Quote only what is necessary and do not upload full papers.

Maintainers moved some examples from [Ephemeral6/OpenSciLang](https://github.com/Ephemeral6/OpenSciLang). Those records credit the original authors and link to the originals.

## Open problems

- Choose a paper and check one result or trace a quotation to its source.
- Verify an existing record independently or look for a counterexample to its conclusion.
- Apply a method from one record to another paper. Investigate which errors it catches and misses.
- Contribute a mathematical argument for a general claim. A formal proof is also welcome.
