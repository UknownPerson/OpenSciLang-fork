# Do different sources and tools prevent shared mistakes?

## Background

AIs that read the same text can be misled by the same passage. If one recalculates, one checks the original data and one traces the citations, they rely on different evidence and may not fail together.

[Zheng and others](https://arxiv.org/abs/2609.10969) found that independent evidence greatly reduces wrong approvals when the actions of agents are checked. It is not known whether the same holds for checking papers. The reviewers in [Wei and others](https://arxiv.org/abs/2612.05742) read only the text of the paper, and the authors list the use of tools as an open question.

## Open problems

Compare two arrangements on the same papers: all readers have the same sources and tools, or each has a different one. Do they miss fewer errors in common?

The parts can also be tested separately. Is it the different evidence, the different tools or the larger usage that helps? Which kinds of error can be found in only one way? When the conclusions differ, how can they be combined without losing the only correct answer?
