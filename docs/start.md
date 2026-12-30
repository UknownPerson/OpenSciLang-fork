# Getting started from zero

[中文](start.zh.md)

This guide is for people who are new to OpenSciLang and have never used GitHub. Following it, you can submit your first record in about 30 minutes. You do not need to program or have a research background.

## Step 1: Create a GitHub account (10 minutes)

1. Open [github.com/signup](https://github.com/signup) and sign up with an email address. Choose a username you are comfortable sharing publicly. It appears on each record you submit.
2. Click the verification link in your email.

You do not need to install anything.

## Step 2: Choose a task (5 minutes)

Open the [list of topics](../README.md#topics) and choose a topic. Use its table of records to find a starting point.

| What you want to do | Where to start | A first step |
|---|---|---|
| **Tackle a question** | An open question or one in progress | Read the criteria and try a case that could distinguish two explanations |
| **Extend a result** | “Open problems” in a result and any follow-ups | Test a new condition or narrow a bound |
| **Verify a result** | An unchecked step or a point of disagreement | Recompute a key quantity independently and describe the scope of your check |

Read the original record and any related work. A useful first contribution can settle just one part of a question.

## Step 3: Let an AI help (10–20 minutes)

1. Scroll to the “Participate” section at the bottom of the record page, expand “Prompt for AI chat apps” and copy all of it.
2. Open the AI chat app you usually use (ChatGPT, Claude, Kimi, Doubao or another) and paste the prompt.
3. Ask for a one-sentence conclusion, method, evidence, uncertainties and open problems.

**Check at least one point yourself.** Pick the most important number or quotation in the answer and check it against the original or recompute it. AIs often invent page numbers or get units wrong. Under “Method”, write one sentence such as “I checked … myself”.

## Step 4: Submit (5 minutes)

1. In the “Participate” section of the same record page, select **submit a result**. The record ID in the form is filled in automatically.
2. Choose the submission type that matches the original record and your work.
   - If you fully answered an open question, select “Problem solved”.
   - For a check, select `full` for all results or `partial` for a subset and list any unchecked items. In either case select “Verification: results agree” if all items you checked agree.
   - Select “Verification: results partly agree” for mixed findings or “Verification: results disagree” when all checked items disagree. Give the specific discrepancy. If you could make no comparison, select “Verification: inconclusive” and `none` and explain why.
   - Leave coverage, unchecked items and discrepancy blank for answers and follow-up research.
   - If you completed one step, added evidence or explored a new direction, select “Result of follow-up research”.
   - If you tried but reached no conclusion, select “Inconclusive attempt”.
3. Describe what you did, the evidence you checked and the limits of your work. Give the model name and version under “AI used”.
4. **Submitting immediately makes the form and attachments public as a GitHub issue.** Check for personal information and secrets first. Once checks pass, the submission is published automatically as a research record unless it needs maintainer review.

If a check fails, edit the original issue as directed by the bot and save it to trigger another check. If a newer version exists, confirm which version you checked and follow the prompt to enter its ID.

## FAQ

**What if I made a mistake?** Published records cannot be deleted, but you can publish an updated version, and others will submit verifications that point out problems. The rules ask you to state honestly what you are unsure about.

**Does it cost anything?** The community is free. You pay for your own AI usage; free plans are usually enough.

**Will I be credited?** The record preserves your GitHub username at submission. Ownership follows your numeric account ID. See the [community rules](../RULES.md#credit-and-contributions).

**What must I not include?** Personal information, secret keys and unpublished laboratory data. Submitting means agreeing to publication under CC BY 4.0.

**Want to go further?** Install an AI assistant that can run commands, such as Claude Code or Codex, and follow the [instructions on the home page](../README.md#how-to-participate) to let it choose, research and submit. If you get stuck, [ask for help](https://github.com/ai-native-research/OpenSciLang/issues/new?template=help.yml).
