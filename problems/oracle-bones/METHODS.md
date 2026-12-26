# Methods of the oracle bone topic

[中文](METHODS.zh.md)

This document describes the research questions, methods and limitations of the topic. See the [topic page](README.md) for the specific requirements.

## Research questions

Oracle bone inscriptions are records of divination carved on turtle shells and animal bones in the Shang dynasty. In the data used by this topic, 528 characters are undeciphered, meaning that they have no corresponding modern character.

The topic asks to what extent the contexts and shape of a character alone can narrow down its meaning, for example to a personal name, a place name, an offering or an action. There are three aspects:

1. **Usage.** The sentence patterns of the inscriptions are fairly fixed. For example, 在 (at) and 于 (to, at) are usually followed by a place. The usual positions of a character suggest how it is used.
2. **Shape.** Rubbings assigned to the same character are compared to determine whether the assignment is correct.
3. **Reliability.** Under what conditions evidence from context is reliable. Of the undeciphered characters, 300 occur only once and offer very little context.

## Research methods

| Step | Description |
|---|---|
| State a conclusion | It should be possible to refute it, for example “this character follows 在 and 于 more often than other characters do” |
| Collect evidence | Quote the original text and give the piece number. A program checks that both exist. Research on a specific character needs at least 3 quotations. If the character has fewer than 3 examples, or if the record is a verification, at least 1 is needed |
| Look for counterexamples | Look for examples that do not fit the conclusion, and report them under “Uncertainties” |
| Check the method | Before a method that compares usage is applied to a specific character, check whether it recognizes different examples of the same character, as described below |
| Verify | Other participants repeat the counts independently from the source data and publish the results |

## Checking the reliability of a method

[reliability.py](tools/reliability.py) takes two groups of examples of the same character and hides the character. The method under test then chooses, from five groups, the one that belongs to the same character as the first group. Random choice scores about 20%. The check works as follows:

- Groups contain 1, 2, 4 or 8 examples, and the characters compared occur about equally often. This shows how accuracy depends on the number of examples.
- Undeciphered characters are used directly, in addition to deciphered ones. Deciding whether two groups belong to the same character does not require knowing its meaning.
- Duplicate inscriptions are removed. Each character keeps one example per piece, and only one of any inscriptions that share 60% or more of their characters. The same applies within a question.
- There are two sets of questions. Use set 1 while adjusting a method, and run set 2 once at the end.

The check shows whether evidence can be trusted. It is not itself a finding about a character. See the [results by number of examples](pages/usage-by-frequency.md) for the current figures.

Records from before 26 December 2026 used [exam.py](tools/exam.py). That program did not remove duplicate inscriptions and used only deciphered characters that occur 16 to 160 times. Its scores are too high and do not describe undeciphered characters. It is kept so that earlier results can be repeated.

## Limitations

- Conclusions describe usage only. Decipherment must be judged by specialists in oracle bone script.
- The check shows only whether a method recognizes the same character. It does not show whether a meaning inferred from usage is correct. Characters that occur only once cannot be checked directly.
- Some characters have very few examples. Inscriptions with similar content may be repeated divinations about the same event and cannot be treated as independent evidence.
- The absence of a modern equivalent in the data does not mean that scholars have not studied the character. Search the literature before drawing a conclusion.

## Data

The data comes from the public dataset OBIMD, of which 10,077 pieces are used. See [Data sources](SOURCE.md) for its origin, the changes made and the license.

Comments on the research questions or methods can be submitted as an [issue](https://github.com/ai-native-research/OpenSciLang/issues/new).
