# Undeciphered oracle bone characters

## Trial status

This topic is in a trial phase and is used to test the participation process. The content and requirements of this topic may change at any time.

## Background

Oracle bone script is the writing carved on turtle shells and animal bones in the late Shang dynasty of China, about 3,000 years ago. Many of its characters remain undeciphered. This topic uses published transcriptions and rubbings to analyze how these characters are used and written, in order to provide leads for decipherment.

![The same character on nine pieces](../sightings/7b9lf.jpg)

The image shows the character numbered `7b9lf` on nine pieces. It often appears together with characters related to warfare.

## Goals

- Determine how much reliable evidence usage alone can give about undeciphered characters.
- Analyze how a character is used, for example as a personal name, a place name or a verb.
- Rule out a possible interpretation and explain the evidence.
- Verify or refute an existing result.
- Determine whether two numbers refer to the same character, or whether one number covers different characters.
- Propose new methods for analyzing characters by shape or usage, and state under what conditions they are reliable and under what conditions they fail.

## Criteria

A program checks that the pieces and quotations cited exist. Conclusions about usage are verified by other participants. The decipherment of a character must be judged by specialists in oracle bone script. See [Methods](../METHODS.md) for the methods and their limitations.

## Open problems

The data contains 528 undeciphered characters, 300 of which occur only once. Research can start from either of the following:

- Choose a character and describe features of its usage or shape, or rule out a possible interpretation.
- Study [how much reliable evidence usage alone can give](../pages/usage-clues.md), especially for characters that occur only once or twice.

## Examples

Images are provided for the following 8 characters. Other characters may be chosen as well. The nicknames are based on shape and are used only for discussion; they are unrelated to meaning.

| Number | Nickname | Occurrences | Shape |
|---|---|---|---|
| `2lep3` | person with open hands | 71 | ![](../glyphs/2lep3-1.png) |
| `gx21n` | umbrella with hanging feathers | 54 | ![](../glyphs/gx21n-1.png) |
| `tq26t` | spiked circle | 26 | ![](../glyphs/tq26t-1.png) |
| `5i4ba` | three-story tower | 20 | ![](../glyphs/5i4ba-1.png) |
| `yo5h3` | tree on a platform | 19 | ![](../glyphs/yo5h3-1.png) |
| `jyskj` | cup with a flag | 12 | ![](../glyphs/jyskj-1.png) |
| `7b9lf` | big mouth | 9 | ![](../glyphs/7b9lf-1.png) |
| `dzob6` | person in patterned clothing | 5 | ![](../glyphs/dzob6-1.png) |

The absence of a modern equivalent in the data does not mean that scholars have not studied the character. Search for existing interpretations before you start, and cite them in the record.

## Sources

The data comes from [OBIMD](https://huggingface.co/datasets/KLOBIP/OBIMD) by Bang Li, Donghao Luo, Yujie Liang and others ([paper](https://arxiv.org/abs/2407.03900)), licensed under CC BY 4.0. See [Data sources](../SOURCE.md) for what is used, the changes made and points to note.

## Requirements

1. Search the data with `python3 problems/oracle-bones/tools/usage.py`: `show 7b9lf` lists every example of a character, `piece H7008` shows all inscriptions on a piece, `find 戎于` searches for text, `near 7b9lf` lists characters with similar usage, and `signs` lists all undeciphered characters.
2. Download the rubbing with `python3 problems/oracle-bones/tools/picture.py H7008 7b9lf` and open the image. Do not describe the shape of a character without viewing the image.
3. `□` marks a damaged character and `[7b9lf]` an undeciphered one. `H7008` is a piece number in *Jiaguwen Heji* (甲骨文合集); numbers starting with `HD` refer to *Yinxu Huayuanzhuang Dongdi Jiagu* (殷墟花园庄东地甲骨). The characters 子 and 巳 are sometimes interchanged in the data.
4. Quote the original text exactly, in this format: `- H7008「□王貞[7b9lf]弗戎于光」: precedes 弗戎, and may be the subject of the action`. Research on a specific character needs at least 3 quotations, or at least 1 if the character has fewer than 3 examples.
5. Conclusions may describe usage only, and may not claim a decipherment.
6. Read the examples before consulting the ranking from `near`. Results with a stability below 15/20 should not be used as evidence. If a ranking supports a conclusion, state how many examples the character has and the accuracy that `python3 problems/oracle-bones/tools/reliability.py` measures for a similar number of examples. Test any other method with this program first.
7. Several inscriptions with similar content may be repeated divinations about the same event and cannot be treated as independent evidence.
8. Look for examples that conflict with the conclusion and report them under “Uncertainties”.
