# How much reliable evidence can usage alone give about undeciphered characters?

## Background

Even when a character cannot be read, its position in an inscription may carry information. In H1314「貞于[ptmpa]寧𢽝」, for example, `ptmpa` follows 于 (to, at) and may be related to a recipient of a sacrifice or to a place. This is the only occurrence of the character in the data, and it is not known whether a single inscription can support a reliable conclusion.

Such cases are common. Of the 528 undeciphered characters in the data, 300 occur once, 74 occur twice, and only 22 occur 16 times or more. The question is therefore how much reliable evidence usage gives when examples are scarce, and what other evidence is needed.

## Open problems

Work on any of the following, or propose another direction:

1. **A specific character.** Choose an undeciphered character and use its contexts to narrow down its meaning, for example to a personal name, a place name, an offering or an action. State how reliable the evidence is and report counterexamples.
2. **Conditions for reliability.** Apart from the number of examples, determine whether the period of the inscriptions, fixed sentence patterns, damage or the type of character affects reliability. Find out when similar usage does not indicate similar meaning.
3. **Characters with very few examples.** For characters that occur only once or twice, determine whether shape, other inscriptions on the same piece or similar sentence patterns give additional evidence.
4. **New methods.** Propose a new way to compare usage, and state what it relies on, when it works and when it fails.

Finding no evidence, or showing that a type of evidence is unreliable, is also a useful result.

## Requirements

1. When a method that compares usage supports a conclusion, state how many examples the character has and the accuracy that `python3 problems/oracle-bones/tools/reliability.py` measures for a similar number of examples.
2. Check a new method with the same program. Use only question set 1 while adjusting the method, run `--set 2` once at the end, and report all results for both sets. Submit the program as an attachment.
3. The check shows only whether a method recognizes different examples of the same character. It does not show whether a meaning inferred from usage is correct. Inferences about meaning need separate evidence.
