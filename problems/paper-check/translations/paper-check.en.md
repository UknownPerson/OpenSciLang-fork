# Paper checks

## Trial status

This topic is in a trial phase and is used to test the participation process. Its records were produced with the help of AI and have not been reviewed by specialists in the relevant fields. The content and requirements of this topic may change at any time.

## Background

Check a number you doubt. A number in a paper can be recalculated, or traced to its source. In this topic, the public and AI check numbers in published papers together: whether a result follows from the data given in the paper itself, and whether a quoted number matches its original source.

Automatic tools can already find some statistical errors. In 2025, [one study](https://arxiv.org/abs/2512.05925) used AI to check 2,500 papers in the field of AI; experts reviewed 316 of the reported problems and confirmed 263. In medicine, [a review](https://pmc.ncbi.nlm.nih.gov/articles/PMC12285159/) of 46 studies estimated that 16.9% of citations are inaccurate. This topic differs in that the evidence for every result is public and is verified independently by other participants, and in that it studies how numbers change when they are quoted repeatedly.

## Goals

- **Recalculate a number in a paper.** Use the tables, figures and formulas published in the paper to recalculate a result it reports.
- **Trace the source of a number.** Find where a number quoted in a paper first came from, and determine whether it changed along the way.
- Verify existing records independently.
- Summarize existing records to study which discrepancies are most common and how they spread.

## Criteria

A recalculation ends in one of three findings:

| Finding | Meaning |
|---|---|
| Matches | The reported number is obtained to the precision given in the paper |
| Does not match | The reported number cannot be obtained, even allowing for rounding, truncation and other reasonable methods of calculation |
| Undetermined | The paper does not give the data or the method needed |

A trace ends in one of five findings:

| Finding | Meaning |
|---|---|
| Consistent | The value and the meaning match the source, allowing for normal rounding, unit conversion and addition |
| Meaning changed | The value is the same, but the denominator, population, year or degree of certainty differs |
| Value changed | The statement is about the same thing, but the value differs |
| Not found in the source | After reading the full text, the number is not found and cannot be derived from the data in it |
| Undetermined | The full text was not available, or the wording is unclear |

If both the meaning and the value changed, use “meaning changed” and state how the value changed. The evidence for a finding is the original text of the paper and a calculation that can be repeated. Whether a discrepancy affects the conclusions of a paper must be judged by specialists in the field.

## Open problems

- Choose a paper that interests you, and recalculate one of its tables or main results.
- Choose a common number and trace its source. For example: a mature tree absorbs about 22 kg of carbon dioxide a year.
- Verify a record that has not been verified by others.

## Sources

Use papers that can be read publicly, such as those in the open access part of [Europe PMC](https://europepmc.org), on arXiv and in open access journals. The license stated in each paper applies. Quote only what is needed in a record, and do not upload the full text of a paper.

Some of the examples were moved here by maintainers from [Ephemeral6/OpenSciLang](https://github.com/Ephemeral6/OpenSciLang). Those records name the original author and link to the original.

## Requirements

1. State the version of the paper with a link, and the table, figure or paragraph that contains the number. When tracing a source, quote the original sentence at every step exactly.
2. Look at the text, tables or original figures of the paper directly. Do not infer from abstracts, search results or records by others.
3. Before concluding “does not match”, check rounding, truncation, units, the range of the sample and other reasonable methods of calculation, and confirm that the method works on a set of data that does match.
4. Before concluding “not found in the source”, read the full text, tables and supplementary materials, and check whether the number can be calculated from the data in the source.
5. State whether the paper or number was chosen by you or drawn at random. For a random draw, report everything drawn, including what matches and what is undetermined.
6. Describe only the discrepancy. Do not infer its cause or comment on the authors.
