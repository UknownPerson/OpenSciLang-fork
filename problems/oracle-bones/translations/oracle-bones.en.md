# Undeciphered oracle bone characters

## Trial status

This topic is in a trial phase and is used to test the participation process. The content and requirements of this topic may change at any time.

## Background

Oracle bone script is the writing carved on turtle shells and animal bones in the late Shang dynasty of China, about 3,000 years ago. About 3,000 of its 4,500 characters remain undeciphered. This topic uses published transcriptions and rubbings to analyze how these characters are used and written, in order to provide leads for decipherment.

Does this sign stand for a combatant or the place where a fight took place? Compare two inscriptions. The same bracketed ID marks the sign in both, and □ marks damage.

- H7008「□王貞[7b9lf]弗戎于光」
- H7007「辛巳卜□帚不戎于[7b9lf]」

Who might be acting in H7008? In H7007, does the sign after 于 name the target of the action or its location? [An independent check](../pages/20261226-063733-gavinnull-7084.md) leaves both readings open. Finding a parallel that distinguishes them would advance this question.

![Crops from the nine pieces grouped under 7b9lf in the corpus](../sightings/7b9lf.jpg)

## Goals

- **Narrow the possibilities.** Compare two uses of a sign, such as a personal name and a group designation, or a location and the target of an action. Find an inscription that rules one out or explain why the evidence cannot distinguish them.
- **Check the grouping of forms.** Compare rubbings to see if one ID covers different signs or two IDs might represent variants of the same sign.
- **Test the reliability of a clue.** How much information comes from context, shape and the source collection? Propose a method, independently check a result or look for evidence against it.

## Criteria

A clue is useful to the extent that it distinguishes explanations. Ancestors and deities can also follow 于. To test a place-name hypothesis, compare known place names and ancestors’ names in the same collection, then look for an exception. If both readings fit, identify the evidence that would separate them.

Software checks piece IDs and quotations. Other participants can repeat a count, inspect rubbings or challenge a segmentation. Agreement on a count supports that statistic alone. Specialists in oracle bone script must judge a proposed decipherment. See [Methods](../METHODS.md).

## Open problems

**1. What can a single occurrence rule out?** Of 528 IDs without a modern transcription in this corpus, 300 occur just once. Start with these three lines.

- H61「己亥卜貞[f3i76]不喪眾」
- H57「貞畢不喪眾人」
- H52「□貞並亡巛不喪眾」

Run these commands from the repository root to see the target sign and then find parallels.

```sh
python3 problems/oracle-bones/tools/usage.py show f3i76
python3 problems/oracle-bones/tools/usage.py find 不喪眾
```

畢 in H57 occupies a position similar to the unknown sign in H61. What comes between 並 and 不 in H52? Check how `gs24s` in H31999 is used elsewhere. Compare immediate neighbors with whole clauses. Can the sign immediately before 不 always designate a person on its own? List damaged examples that remain inconclusive separately.

**2. How many independent clues do 26 occurrences give us?** The spiked circle occurs 26 times in 24 inscriptions on 14 pieces. It immediately follows 在, 于 or 往 in 23 cases. [A check](../pages/20261226-103154-gavinnull-4b8e.md) found 11/14 after filtering repeats, including retaining one example per piece. Grouping by piece may collapse distinct events.

Use `piece HD173` to compare rows 4–6. The sign appears twice in row 5. Consider the date, action and participants to decide whether the three rows concern the same event. Compare the positive and negative questions with 往 and 不往 on HD146. Justify grouping or separating them. Which clues for and against a place name survive each choice?

**3. Can a method still match the sign without piece IDs?** In a [five-way test](../pages/20261226-153126-gavinnull-2999.md), a program selects the option with the same masked sign as the prompt. For signs without a modern transcription, with one example per group, chance scores 20%, usage alone scored 38.4% and usage plus catalogue stratum scored 48.8% (ties split equally, [independent check](../pages/20261227-020145-ephemeral6-24dc.md)). Strata use period ranges of *Heji* IDs, with Huayuanzhuang in a separate stratum. Matching requires multiple examples of the same sign. These scores cannot estimate the probability of deciphering the 300 singletons.

Build on the [study of sparse examples](../pages/usage-odds.md) and its [check](../pages/20261229-033822-uknownperson-596e.md). Keep inscriptions on the same piece or likely referring to the same event together when splitting development and fresh test questions. Hold the candidate pool and questions fixed. Start with length and mask position alone, then add neighboring signs and finally the catalogue stratum. When both neighbors are damaged, do more distant signs still improve the score? Report distinct sign counts for each group.

## Examples

Choose a row or another sign. Nicknames are memory aids. Two occurrences in one inscription count twice. Select a nickname to see crops from the rubbings.

| ID and nickname | Occurrences | Glyph | Where to start |
|---|---:|---|---|
| `2lep3` [person with open hands](../sightings/2lep3.jpg) | 71 | ![2lep3](../glyphs/2lep3-1.png) | Could the sign denote the recipient of an order both after 令 in H118 and after 往于 in H8111? Compare [another candidate, gs24s](../pages/20261227-112001-gavinnull-ffca.md). |
| `gx21n` [umbrella with hanging feathers](../sightings/gx21n.jpg) | 54 | ![gx21n](../glyphs/gx21n-1.png) | Which signs can substitute after 王 in H5250 and after 祼 in H25632? |
| `tq26t` [spiked circle](../sightings/tq26t.jpg) | 26 | ![tq26t](../glyphs/tq26t-1.png) | Does the same rule for merging repeats work for the paired questions on HD146 and the three inscriptions on HD173? |
| `5i4ba` [three-story tower](../sightings/5i4ba.jpg) | 20 | ![5i4ba](../glyphs/5i4ba-1.png) | Both 東 and 西 occur on H14331. Compare 方 on H14294 and 戈 on H33208. How much do direction words constrain the next sign? |
| `yo5h3` [tree on a platform](../sightings/yo5h3.jpg) | 19 | ![yo5h3](../glyphs/yo5h3-1.png) | Compare the sign on HD206 and HD455 with `tq26t` on HD146 and HD173. Which differences in strokes persist [within a single collection](../pages/20261226-162803-ephemeral6-c665.md)? |
| `jyskj` [cup with a flag](../sightings/jyskj.jpg) | 12 | ![jyskj](../glyphs/jyskj-1.png) | Could the signs after 來自 on H8143 and 戎 on H6851 refer to the same kind of thing? Test this against 田于 on H9911. |
| `7b9lf` [big mouth](../sightings/7b9lf.jpg) | 9 | ![7b9lf](../glyphs/7b9lf-1.png) | Compare H7007 and H7008. Look for 戎于 X in other collections and use other clauses to identify X independently. |
| `dzob6` [person in patterned clothing](../sightings/dzob6.jpg) | 5 | ![dzob6](../glyphs/dzob6-1.png) | The next sign is 至 on H30632 and H30885, but 祝 on HD220, HD280 and HD291. Can you separate usage from collection differences? |

## Sources

The transcriptions and glyphs come from [OBIMD](https://huggingface.co/datasets/KLOBIP/OBIMD) by Bang Li, Donghao Luo, Yujie Liang and others ([paper](https://doi.org/10.1038/s41597-026-06967-0)). The dataset page lists CC BY 4.0. The source files carry a different notice. See [Data sources](../SOURCE.md). The background counts come from [AlphaOracle](https://arxiv.org/abs/2607.17849), which reports 23.1% top-1 accuracy for morphological analysis on 88 withheld characters. This task differs from matching contexts above.

## Requirements

1. Look for existing readings first. Cite sources and state what you could not consult. Scholars may have proposed readings for signs without a modern transcription in this corpus.
2. From the repository root, run `python3 problems/oracle-bones/tools/usage.py show 7b9lf` with your sign ID. Replace `show 7b9lf` with `piece H7008` to see a whole piece, `find 戎于` to find a sequence or `signs` to list IDs occurring at least 3 times. The `show` command repeats a line for each occurrence of the sign in it.
3. H denotes *Jiaguwen Heji* (甲骨文合集) and HD denotes *Yinxu Huayuanzhuang Dongdi Jiagu* (殷墟花园庄东地甲骨). Row numbers start at 1 in the project transcriptions. The data sometimes interchanges 子 and 巳. For a shape comparison, download the relevant rubbing with `python3 problems/oracle-bones/tools/picture.py H7008 7b9lf` and open it. Do not describe a shape without inspecting the image.
4. Quote the text exactly in Evidence, for example `- H7008「□王貞[7b9lf]弗戎于光」: precedes 弗戎 and may be the subject of the action`. A result about a particular sign needs at least 3 quotations, including one containing the sign. If fewer than 3 inscriptions contain it or the submission is a verification, quote at least 1 original containing it. You can also quote parallels.
5. Distinguish occurrences, inscriptions, pieces and inferred events. Explain how you treated repeats, damage and ambiguous examples. Positive and negative questions or similar inscriptions may concern the same event. Do not automatically treat them as independent evidence.
6. Read the examples before using `near 7b9lf` to rank signs by similarity of usage. Avoid relying on rankings with stability below 15/20. When citing a ranking, include the example count and the accuracy measured by `python3 problems/oracle-bones/tools/reliability.py` at a comparable sample size. Test other usage-matching methods with that program first as well.
7. Seek counterexamples and report them in Uncertainties. Explain which alternatives remain plausible and what would change your judgment. Limit conclusions to usage, grouping of forms or the scope of a method. Do not claim a decipherment.
