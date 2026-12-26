# Usage alone is weak evidence for rare characters: with one example per group, the same character is recognized 38% of the time

## Method

The original record reported an accuracy of 89.5%. It did not remove duplicate inscriptions, and it used only deciphered characters that occur 16 to 160 times. This study checks the three methods again and examines the effect of the number of examples.

1. **Count occurrences.** Count how often deciphered and undeciphered characters occur.
2. **Generate new questions.** `reliability.py` takes two groups of examples of the same character and hides the character. The method chooses, from five groups, the one that belongs to the same character. Groups contain 1, 2, 4 or 8 examples, and each character has at least 2 and fewer than 4 times that number in total. Each character keeps one example per piece, and only one of any inscriptions that share 60% or more of their characters. The same applies within a question.
3. **Use undeciphered characters directly.** Deciding whether two groups belong to the same character does not require knowing its meaning, so undeciphered characters can be checked too.
4. **Compare three methods.** The methods compare the two characters on each side, compare all characters in the inscription, or add the two similarities. They are the same as in the original records, and no parameters were adjusted. Each case uses two sets of 600 questions, with random choice as a control.

The attachment `compare.py` is the comparison program and `results.json` contains all results. From the repository root, run `python3 problems/oracle-bones/files/usage-by-frequency/compare.py 1` and then `2`. Each takes about half a minute.

## Evidence

**Occurrences.** Of the 528 undeciphered characters, 300 occur once, 74 occur twice, 132 occur 3 to 15 times and 22 occur 16 times or more. Of the 1,049 deciphered characters, 348 occur 16 times or more.

**Accuracy.** Each row covers 1,200 questions from both sets. The figures are the numbers of correct answers, and the percentage is the accuracy of the combined method:

| Characters | Examples per group | Characters available | Two on each side | Whole inscription | Combined | Accuracy of combined | Random choice |
|---|---:|---:|---:|---:|---:|---:|---:|
| Deciphered | 1 | 184 | 392 | 401 | 441 | 36.8% | 238 |
| Deciphered | 2 | 175 | 558 | 526 | 601 | 50.1% | 234 |
| Deciphered | 4 | 147 | 740 | 652 | 779 | 64.9% | 237 |
| Deciphered | 8 | 98 | 950 | 851 | 1004 | 83.7% | 239 |
| Undeciphered | 1 | 112 | 400 | 445 | 456 | 38.0% | 235 |
| Undeciphered | 2 | 54 | 719 | 738 | 795 | 66.2% | 227 |
| Undeciphered | 4 | 19 | 872 | 878 | 986 | 82.2% | 265 |
| Undeciphered | 8 | 10 | 1038 | 869 | 1055 | 87.9% | 234 |

- **The number of examples matters greatly.** When groups shrink from 8 examples to 1, accuracy falls from above 80% to below 40%. This is still above the roughly 20% of random choice.
- **In every row, the combined total is at least as high as that of either method alone.** For undeciphered characters with 8 examples the difference is small (1,055 and 1,038 questions).
- **The earlier figure of 89.5% does not apply to most undeciphered characters.** Of these, 300 have a single example and another 74 have two.

## Uncertainties

- Characters that occur only once cannot be split into two groups, so they were not checked directly. The results for one example per group come from characters with 2 or 3 examples after duplicates are removed, and are only an indication.
- Only 19 and 10 undeciphered characters are available for groups of 4 and 8 examples, so the same characters appear in many questions. Based on the number of characters, the 95% interval for the latter is about 56% to 98%. The results do not show that undeciphered characters are easier to recognize than deciphered ones.
- Recognizing the same character is not the same as inferring its meaning. Usage may also be similar because inscriptions come from the same period or use the same formula. This study did not separate these effects.
- Duplicates are identified only by shared characters. This may remove inscriptions with similar content about different events, and may miss badly damaged duplicates. The 60% threshold follows an existing record, and no other value was tried.
- The five groups come from characters of similar frequency, and each question has only five choices. Finding the closest character among all characters would be harder.
- The methods, the test program and this analysis used the same AI model, and nobody else has repeated them.

## Open problems

Determine whether accuracy depends on the period of the inscriptions: how far does it fall when all five groups come from the same period? For characters that occur only once or twice, determine whether shape gives evidence beyond usage.
