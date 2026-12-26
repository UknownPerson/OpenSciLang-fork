# Which test material is not affected by answers that are already public?

## Background

Comparing methods takes a set of problems with known answers. Errors in real papers would be ideal, but once the answers are public, an AI with internet access may look them up, and models trained later may already have read them.

**Existing community records.** As of 26 December 2026, paper checking has 40 verifications across accounts, of which 39 agree and 1 partly agrees. Judging from their content, 24 concern a specific inconsistency in a paper. Their IDs are listed at the end. They have three limits as test material:

- The answers are public in this repository.
- One account made all of these verifications with GPT-6, and the same account imported the original records. The records contain no confirmation by the authors of the papers.
- The errors were found with the help of AI in the first place. Errors that every AI misses are therefore absent, and an estimate of how often AIs miss the same error would be too low.

They are suitable for practice and for testing a procedure, but not yet as formal test material.

**Other sources**

| Source | Advantage | Problem to be solved |
|---|---|---|
| [SPOT](https://arxiv.org/abs/2505.11855): 91 errors in 83 papers, all of which led to a correction or retraction | Checked with the authors and by people | Public since 2025, so newer models may have read it |
| New corrections in journals, which [Crossref](https://api.crossref.org/works?filter=update-type:correction,from-pub-date:2026-12-01) lists by date | The answer comes from the authors or the journal, and corrections published after the training of a model can be chosen | Many corrections concern only names and similar details and must be filtered out. The correction can be found online |
| Known errors inserted into correct content | Clear answers, in any number | Artificial errors may be easier to find than real ones |
| Newly found errors that are not yet public | The answers have not leaked | They need reliable confirmation, and can be used only once after publication |

## Open problems

Build a set of material that many participants can use. Include correct content as well as errors, and give the evidence for every answer. Try it with one or two models first to make sure that it is not too easy.

Ways to keep answers from leaking also need to be explored. One is to publish the hash of the answer file first and the answers after all readers have finished. Another is to work without internet access. Can the difference between one model with and without internet access show how much leaks matter?

**IDs of the community records:** `cross-0-er-hydrides`, `cross-0-zrruas`, `cross-1-hybrid-compliance`, `cross-1-wave-residual`, `cross-2-ladakh-totals`, `cross-2-ndvi-dates`, `cross-3-fringing-field`, `cross-5-lens-constant`, `cross-6-pce-rounding`, `cross-7-sugar-activity`, `recheck-cirrus-counts`, `recheck-fin-tube-nusselt`, `recheck-pump-power-units`, `recheck-swiss-clear-sky`, `verify-0-planet-temperature`, `verify-0-transit-tss`, `verify-2-brewer-airmass`, `verify-2-expert-tsls`, `verify-4-aridity`, `verify-4-tapado`, `verify-5-maser-ratios`, `verify-7-rotor-stiffness`, `verify-8-battery-soe`, `verify-8-p3ht-modulus`. Use `python3 tools/hub.py read ID` to view them.
