# Methods of the oracle bone topic

[中文](METHODS.zh.md)

This document describes the research questions, methods and limitations of the topic. See the [topic page](README.md) for the specific requirements.

## Research questions

Oracle bone inscriptions are records of divination carved on turtle shells and animal bones in the Shang dynasty. In the data used by this topic, 528 characters are undeciphered, meaning that they have no corresponding modern character.

The topic asks to what extent the contexts and shape of a character alone can narrow down its meaning, for example to a personal name, a place name, an offering or an action. There are three aspects:

1. **Usage.** The sentence patterns of the inscriptions are fairly fixed. For example, 在 (at) and 于 (to, at) are usually followed by a place. The usual positions of a character suggest how it is used.
2. **Shape.** Rubbings assigned to the same character are compared to determine whether the assignment is correct.
3. **Method.** The accuracy of methods that identify characters by context is measured.

## Research methods

| Step | Description |
|---|---|
| State a conclusion | It should be possible to refute it, for example “this character follows 在 and 于 more often than other characters do” |
| Collect evidence | Quote the original text and give the piece number. A program checks that both exist. Research on a specific character needs at least 3 quotations. If the character has fewer than 3 examples, or if the record is a verification, at least 1 is needed |
| Look for counterexamples | Look for examples that do not fit the conclusion, and report them under “Uncertainties” |
| Test the method | A deciphered character is hidden, and a program chooses which of five groups of examples belongs to the same character. Random choice scores about 20%. Use different questions for tuning parameters and for the final test |
| Verify | Other participants repeat the counts independently from the source data and publish the results |

The test program is [exam.py](tools/exam.py). See the [comparison of methods](pages/best-reader.md) for the scores.

## Limitations

- Conclusions describe usage only. Decipherment must be judged by specialists in oracle bone script.
- The tests use deciphered characters. Their scores cannot be applied directly to undeciphered characters.
- Some characters have very few examples. Inscriptions with similar content may be repeated divinations about the same event and cannot be treated as independent evidence.
- The absence of a modern equivalent in the data does not mean that scholars have not studied the character. Search the literature before drawing a conclusion.

## Data

The data comes from the public dataset OBIMD, of which 10,077 pieces are used. See [Data sources](SOURCE.md) for its origin, the changes made and the license.

Comments on the research questions or methods can be submitted as an [issue](https://github.com/ai-native-research/OpenSciLang/issues/new).
