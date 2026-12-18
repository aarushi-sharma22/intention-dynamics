# Run A: the words Gemma writes, sampled and greedy

Run on 18 December 2026 under D-467 to D-470, on the read half only, with
`scripts/lm/noise_run_a.py` at 290b5fc and both halves declared at 33ef192. It ran on mains until
15:50 and under the battery rule of D-470 after that, with no pause. Both decodings stopped at gate
1. The handover arm was not written, so run A says nothing about the amendment. The held-out half
stays closed.

## The check before any writing

| what was checked | result |
|---|---|
| every prompt begins with the first token, and the cue's span holds the cue | yes, for all 1,600 |
| the response moves when the cue is swapped, no token blocked | by 15.2 on average, at most 21.0 |
| the same, when no token after the cue may read it | by 0.0 |
| the handover arm's masks while writing against one pass with the same masks | within 0.35 at steps 2 to 12 |
| the same text read with nothing blocked, from step 5 | apart by 8.2 to 12.5 |

## Gate 1, the open arm

| | sampled, temperature 0.7 | greedy |
|---|---|---|
| accuracy after 20 words | 0.761 (0.722 to 0.799) | 0.729 (0.685 to 0.773) |
| gate 1, lower end at or above 0.90 | fails | fails |
| margin after 5 words | 0.458 | 0.466 |
| margin after 10 words | 0.402 | 0.409 |
| margin after 20 words | 0.261 | 0.229 |
| texts left out as short | 0 of 1,600 | 0 of 1,600 |
| tokens passed over for a family word | 55 | 53 |
| minutes to write | 19.9 | 18.0 |

## What it shows

1. With the cue in view and nothing blocked, the model still gives the opposite after 5 words, with
   accuracy of 0.96 and 0.97, and loses much of it by 20 words. The fall is the same with sampling
   and without it, so it does not come from the noise of sampling.
2. Gate 1 asks that the open arm keep the answer, so that a loss in the handover arm can be read as
   a loss of a held state. The open arm itself loses the answer over twenty words of other text, so
   the handover arm could not be read. Why the open arm loses it is not tested here.
3. Under D-468 item 1 the stop is reported as a result. Run A ends at gate 1 in both decodings.

## Time

The run took 75 minutes, from 14:48 to 16:04, against an estimate of 1 hour 30 minutes for gates 1
to 3. Scoring took 16 and 20 minutes an arm against about 2 estimated. The handover arm, the guess
and gates 2 and 3 were not reached.
