# The refinement check: does each layer add to the position the slot holds

Status: written on 20 December 2026 under D-494 item 3 and D-495, before the run. The document is
written for a reader who cannot open the project's repository. Decisions are cited by their number
in the project's decision ledger.

## The question

Part 1's second version pushed the answer that gemma-2-2b-it holds at the last token of a prompt and
found 0.85 (0.72 to 0.99) of the push left at layer 23. A push that is carried can be carried in two
ways. Each layer may add to the position it inherits, which Csordás, Manning and Potts (2025) read
from the cosine between a layer's contribution and the residual stream. Or each layer may leave the
position alone. A layer that takes from the position is a restoring step. This check reads the
cosine on the plan coordinate, layer by layer.

## What is taken from Part 1's second version

1. The model is gemma-2-2b-it at the project's pinned revision. The slot is the prompt's last token.
2. The episodes are the read half of the rule task, 800 of them, 40 for each of 20 pairs. The
   held-out half is not opened.
3. The slot reads the prompt up to layer 15 and only itself from layer 16 on, as in the cut the
   second version's gates chose. So every contribution from layer 16 to 23 is made without the cue.
4. The plan coordinate is the pair's two lens vectors, one for each word. A cosine along a single
   line can only be 1 or minus 1, so both directions are kept and the projection is onto the plane
   of the two vectors. At each layer the vectors are that layer's own.
5. The push is made at layer 15, after the cut's last open layer, along both words at once. Its size
   is 2 of the second version's noise units on each word. Toward means toward the other word, and
   away means further into the word the episode holds. The second version ran toward at 2 and away
   at 1 and 3, so away at 2 is new and is built the same way.

## The measure

1. The position that layer l inherits is the slot's state as layer l less 1 leaves it, after any
   push. The contribution of layer l is the slot's state as layer l leaves it less that position. It
   holds what the attention and the feedforward part add together.
2. Both are projected onto the plane at layer l, with nothing subtracted first, and the cosine
   between the two projections is recorded. That is one value per layer, episode and arm.
3. The reading is the median over a pair's 40 episodes, then the mean over the 20 pairs with the 95%
   t interval. It is read at each layer from 16 to 23 in each of three arms: no push, toward 2 and
   away 2.

## The declared reading

| interval at a layer | reading |
|---|---|
| above zero | the layer strengthens the inherited position, which is carrying by the field's measure |
| below zero | the layer takes a restoring step |
| holds zero | neither |

Each layer is read by itself. The 24 intervals are not corrected for their number, and no verdict
over the layers is declared beyond the count of each reading in each arm. No tier of Part 1 is
judged again, and no statement of the law is read from this check alone.

## Beside it, as description

None of these changes the declared reading.

1. The same cosine after the midpoint between the pair's two answers is taken out, from the episodes
   with no push. The plain projection holds a part common to both answers, and a layer can lengthen
   that part while it moves the answers together. This reading holds only what tells them apart.
2. The same cosine for the shift a push makes: the pushed state less the unpushed one, and what the
   layer adds to that difference.
3. The same cosine on the plane of the next pair's two words, which says whether the reading belongs
   to the pair.
4. The cosine over the whole state, which is the published measure with no projection.
5. The length of the contribution over the length of the position, on the plane.

## The check before the cosines are read

The run repeats two arms of the second version, no push and toward 2. Its lens readings of the
pair's two words are compared with the stored ones at each layer from 15 to 23. If the least
correlation over the layers, the words and the two arms is below 0.999, no cosine is computed and
the run stops.

## Time

The second version ran 18 arms over the same episodes in 26.1 minutes, and single passes at 0.13 s.
Three arms should take about 6 minutes on mains, and the cosines under a minute.
