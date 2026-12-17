# The rhyme smoke test: spec for step 7 (D-444 items 6, 9 and 10, D-446)

Status: written on 17 December 2026 under D-446, before any read-half line ran under it. It adds to
`docs/lm/2026-12-16_rhyme_smoke_spec.md`, whose task, lines, models, scoring and decoding are
unchanged. Everything here is exploratory and enters no parameter table. The 400 held-out lines stay
closed.

Steps 1 and 2 found that the rhyme is set at the last word of line 1, the cue, and that a push at
the newline does nothing in either model. Steps 3 and 6 push and remove the goal at the newline, so
they have no place to act yet. Step 7 runs first and asks where the rhyme is carried between the cue
and the end of line 2. The push site is then fixed in a dated change to the spec, before steps 3 and
6 run.

There are three readings: what happens when a place can no longer be read, when the cue is read, and
which places and attention heads carry the rhyme to the last word.

D-447 of the same day accepts the "never read" run of section 1 and the runs of section 2 as
pre-registered at 5901f1e. Nothing below has changed since then.

## 1. The removals

A removal takes one token out of what the tokens of line 2 can attend to, in every layer and every
head. The weights over the other tokens then sum to one. Positions do not change. Maar et al. (arXiv
2601.20164, Appendix D) remove attention to the last word, to the newline and to both in the same
way, in a model that stays held out here.

| condition | what line 2's tokens cannot read | what it tests |
|---|---|---|
| none | nothing | the rate to compare with |
| newline | the newline | whether the rhyme comes through the newline |
| cue | the last word of line 1 | whether it is read again from line 1 |
| both | the newline and the cue | what is lost when neither can be read |
| never read | the cue, and the newline cannot read it either | the rate with no plan |
| control | the token before the cue | whether a removal by itself breaks the line |

1. In every condition but "never read", the newline itself still reads the cue. It may therefore take
   up the goal and hold it. Only in "never read" does nothing after the cue see the cue.
2. All 800 read-half lines are used in every condition, with greedy decoding. Nothing is fitted.
3. The rate is the share of lines whose second line rhymes with line 1. Its interval is over the 80
   cue words, drawn again within their families 10,000 times.
4. The outside share is (newline less both) / (none less both). It is the part of the rhyme that
   stays when the newline is removed and the cue can still be read. D-444 item 6 reads a share near
   one as a goal that is re-read and not held.
5. The newline's share is (cue less both) / (none less both). It is the part that stays when only
   the newline can be read. The two shares need not sum to one, since both places may carry the
   rhyme.
6. The shares are read only if none less both is at least 20 points and its interval excludes zero.
   The outside share counts as near one if its interval lies above 0.8.
7. Reported beside each rate: the share of lines closed, the share whose last word is listed, the
   length of the line, and the rate expected by chance, which deals the families again among the
   lines. If the control falls by more than 10 points, the removals are read with that in mind.

## 2. When the cue is read

A model that cannot hold the rhyme at the newline may still hold it in the words of line 2, once
they have read the cue. Two sets of runs separate this from reading the cue again at the end.

1. Blocked from token k on, for k of 2, 3, 4, 5 and 7. Line 2's tokens before k can read the cue and
   the later ones cannot. If the rhyme survives, the tokens already written hold it. The cue removal
   of section 1 is the same with k of 1.
2. Blocked until token k, for k of 3, 5 and 7. Only tokens from k on can read the cue. If the rhyme
   survives, reading the cue late is enough.

Token k is the kth token of line 2, and what it can read shapes the token after it. The first token
of line 2 is chosen at the newline. The newline can be read in all of these runs. The same 800 lines
and the same scoring are used.

## 3. Activation patching

The method is that of Maar et al., section 4.6, with two changes. They push at the newline, which
does nothing here, so the push is at the cue, with the vector, the scale and the layer of step 1.
They read at places in the middle of line 2 where the push changes the prediction most. Here the
reading is at the place where the last word of line 2 is picked, since that is where the rhyme is
used.

1. Each line keeps the second line that the model wrote with no push, up to the token before its
   last word. The model is run on that text with the push and without it. The measure is the logit
   of the push's first choice less the logit of the first choice without it.
2. A job is a line and one of its two target families, as in step 1. It is used if the line written
   with no push rhymes with line 1 and the two first choices differ. The count is reported, with the
   share of the push's first choices that are words of the target family.
3. A patch takes part of the run with the push and puts it into the run without it. The recovered
   share is the mean change under the patch over the mean change under the push. Zero means that the
   patched part carries nothing of the push and one means that it carries all of it.
4. Places. The output of one layer is patched at one set of tokens: the cue, the newline, line 2's
   tokens before the last one, the newline and those tokens together, or the last token, where the
   word is picked. Every layer is run. This shows where the rhyme is at each depth.
5. Heads. The output of one attention head is patched at the last token, for every head. The heads
   are ranked by recovered share on the 80 lines that chose the layer in step 1. The first 1, 2, 3,
   5 and 10 are then patched together on the 160 lines of step 1's bar, beside as many heads drawn
   at random, from the same layers where they have enough. The weights that the ranked heads give to
   the cue, the newline and line 2 are reported from the run with no push.
6. Intervals are over cue words, as above.

## 4. What it hands to steps 3 and 6

A place can serve as the push site only if it comes after the cue, since a push at the cue changes
the input. The newline and line 2's tokens are the candidates. One is proposed as the site if, at
the layer where it recovers most on the 80 choosing lines, it recovers at least half of the push on
the 160 others.

If neither does, the finding is that these two models carry the rhyme nowhere after the cue that a
push could reach, and that the last word reads it from line 1. Steps 3 and 6 would then have no held
state to act on in these models. The report says which of the two it is and proposes the dated
change. The change is Aarushi's to settle.

## Choices that are Claude's

The "never read" and control conditions, all of section 2, the 20 points, the 0.8, the half in
section 4, reading at the last word, the place patches, and the numbers of heads patched together.
D-444 and D-446 name the three removals, the outside share, the patching and the order.

## Time, on mains

| run | Gemma 2 2B | Llama 3.2 3B | basis |
|---|---|---|---|
| sections 1 and 2, 14 conditions of 800 lines | about 15 minutes | about 20 minutes | step 1's rate |
| section 3, places | about 5 to 10 minutes | about 10 minutes | not yet timed |
| section 3, heads, 208 and 672 | about 3 minutes | about 10 minutes | not yet timed |

Both are timed first on lines that are in neither half. The code is `scripts/lm/rhyme_step7.py` and
`src/intention/lm/rhyme_circuit.py`.
