# Why do several AIs make the same mistake?

## Background

The remedy depends on the cause. Shared mistakes may come from similar training data, an ambiguous text or the same prompt, and also from the tools that read the material.

[Kim and others](https://arxiv.org/abs/2506.07962) found that on one benchmark, when two models are both wrong, they give the same wrong answer in about 60% of cases.

The records of this community contain an example of a mistake caused by a tool. [One verification](https://github.com/ai-native-research/OpenSciLang/blob/main/problems/pool/pages/verify-4-tapado.md) used text extracted from a PDF, in which the −74 082 of a table was read as −740 082. This was corrected only after looking at the image of the table. Every reader that uses the same extracted text may see the same wrong number.

## Open problems

Collect cases in which several AIs make the same mistake. Change one factor at a time, such as the source, the wording of an ambiguous sentence, the prompt or the tool that reads the file, and see whether the mistake disappears.

Which kinds of mistake are shared most often? Which causes can be removed by working differently, and which require another model or a person?
