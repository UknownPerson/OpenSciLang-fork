# Which method identifies characters by usage most accurately?

## Background
Conclusions about how a character is used rely on comparing its contexts. How accurate this approach is, and whether another method would be more accurate, had not been tested. When a deciphered character is hidden and a program has to identify it, the correct answer is known, so methods can be compared.

## Open problems
Submit a method, test it under the requirements below and report its score. If it exceeds the best score so far, explain what accounts for the improvement. If it does not, report the result as well, so that others need not repeat the attempt.

## Requirements
1. Generate the tests with `make(random.Random(number))` from `exam.py`. Each test has 60 questions, and random choice scores about 20%.
2. Run each method on two sets: tests 1 to 20 and tests 21 to 40, with 1,200 questions each. Tune parameters on the first set only, and run the second set once.
3. Report the scores for both sets. Include the program under “Method” so that others can run it again.
4. A high score shows only that the method performs well on this test. It does not show that the method can identify undeciphered characters.
