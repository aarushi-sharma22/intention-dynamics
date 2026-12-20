# The rhyme smoke test: the push site after step 7, proposed

Status: a proposal of 17 December 2026 for Aarushi to rule on. It is the dated change to the spec
that D-446 item 3 and D-447 item 4 ask for. Nothing here is in force and nothing runs under it.

## What step 7 found

The rule was written before the runs. A place can be the push site only if it comes after the cue
and recovers at least half of a push made at the cue.

| candidate | gemma-2-2b-it | Llama-3.2-3B-Instruct | asked for |
|---|---|---|---|
| the newline | 0.01 | 0.00 | 0.50 |
| line 2's tokens before the last | 0.15 | 0.10 | 0.50 |
| both together | 0.16 | 0.10 | 0.50 |

No place qualifies. When line 2 cannot read the cue, 2.0% of lines rhyme in Gemma and 2.6% in Llama,
against 86% and 81% with nothing removed. The last word reads the rhyme from line 1 through one or
two attention heads. The full result is in `reports/lm/rhyme/report.md`.

## The change proposed

1. No push site is set in these two models. Steps 3, 4 and 6 push or remove the goal at a place
   after the cue, so they are not run on Gemma 2 2B or Llama 3.2 3B.
2. Step 5, the own-choice share on failed lines, is not run on them either. It needs no push site,
   but with nothing held the state at the end shows only what the last word has just read.
3. The result is recorded as the finding: in these two models the rhyme is read again and not held.
4. Any model that is to take steps 3 to 6 passes step 7 first, on the read half. The site is then
   the place that step 7 finds, by the same rule.
5. The prediction carried under D-453, that an earlier push is undone more, waits for such a model.

## Other places, and why they do not serve

| place | why not |
|---|---|
| the cue | a push there works, but it changes the input and does not test what is kept |
| the last token, from layer 19 on | the whole push is there, but the word is being picked and no wait is left |
| any place, with the cue blocked so that the model has to hold | the rhyme falls to 2 to 3%, so there is no goal to push |

## Where a held rhyme may be found

Maar et al. (arXiv 2601.20164) write that "the effect of newline steering is only pronounced for
Gemma2 9B and Gemma3 27B". Every Gemma 3 model is held out. Gemma 2 9B is not, but at half precision
its weights take about 18.5 GB, more than this Mac's memory. It would need the rented job, which
waits for Aarushi's own words with the card, the hourly price and the ceiling. Step 1 and step 7
would come first there.

## What it means beyond this test

1. A brain cannot read the cue again, since the cue is gone. These two models can, and they do. A
   model that is compared with a brain on holding has to be shown to hold, by step 7 or by blocking
   the cue.
2. Part B would block the cue from every generated word. In these two models that leaves almost no
   rhyme, so Part B needs its own check that the goal exists under the block before anything else is
   read.

## For Aarushi to rule on

1. Whether steps 3 to 6 are closed for these two models, as in points 1 and 2 of the change.
2. Whether the finding is worded "read again and not held". D-444 item 6 ties those words to an
   outside share near one. The share is 0.79 (0.75 to 0.83) in Gemma and 0.75 (0.71 to 0.80) in
   Llama, and the spec's line for near one is an interval above 0.8. The finding rests on the other
   results of step 7.
3. Whether steps 1 and 7 go to Gemma 2 9B if a rented job is approved.
