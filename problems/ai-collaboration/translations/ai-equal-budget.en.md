# Can four independent AI readers correct more errors than one with the same total time?

## Background

The [parent topic](../README.md) proposes comparing a single reader with several independent readers. Dividing a fixed time budget shortens each reader’s session, and disagreements can lead to abstentions. Track corrections, false alarms and abstentions together.

## Open problems

1. Practice with the weighted proportions example in the [handbook](../../../docs/study.md). Prepare new, unpublished problems with correct and incorrect rows in random order. Independently compute the answer key and fix the problems, scoring rules and stopping conditions before collecting answers.
2. Give one fresh session 48 minutes per problem and four independent sessions 12 minutes each on the same problems. Hold the model version, tools and sources constant. For each row, accept the group answer only if at least three readers agree on both judgment and value. Otherwise abstain. Take the calculation from the first matching response in a predetermined order.
3. Score one final answer per arm and problem. Report whole problems correct, paired wins, losses and ties for the group, false alarms on correct rows, missing answers and abstentions. Count all assigned problems and report the subset completed by both arms separately. Sum reader time and record synthesis costs separately.

If the group wins no more often than it loses, these problems do not support the prediction that the group performs better on the same time budget.
