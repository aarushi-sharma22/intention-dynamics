# A plan for a larger language model, gemma-2-9b-it, for Aarushi's approval

Written under D-427 item 4, rewritten under D-429 for gemma-2-9b-it alone, and given the gap sweep
of D-431 as step 3a. It is a plan and rents nothing. Nothing is rented, downloaded or run until
Aarushi writes her approval with the card, the hourly price and the ceiling in her own words.

Marked on 17 December 2026 under Aarushi's request for D-457. This plan stays costed as written. It
is the test of storage across input tokens at scale: whether a larger model keeps the cue in the
filler, where the small ones do not. Along that axis a model does not update its own state, so the
plan tests storage and not a wait. It comes second to the four runs proposed in
`docs/lm/2026-12-17_wait_axes_spec.md`. Nothing in the rule, the steps, the hours or the prices
changes.

## Why a larger model

The task audit's selection rule was written before its run: below 10 points everywhere, the finding
is that these models hold nothing worth testing, and the next step is a larger model under the same
rule (D-407 item 1). On 14 December no cell in Qwen2.5-3B-Instruct or gemma-2-2b-it qualified
(D-428). The audit in full is in `docs/lm_task_audit_finding.md`.

## The candidates

| model | status |
|---|---|
| gemma-2-9b-it | the candidate (D-429) |
| Qwen2.5-7B-Instruct | closed: held out under L-06 (D-285), not loaded, audited or costed (D-429) |
| Qwen2.5-14B-Instruct | closed: held out under L-06 (D-285), not loaded, audited or costed (D-429) |

gemma-2-9b-it has 9,241,705,984 parameters in 42 layers of width 3,584, from its Hugging Face
record read on 14 December 2026. Its weights take 18.5 GB in 16 bits, and the audit's longest cell
needs about 20 GB in all, so it does not fit on the Mac's 16 GB. It is under the Gemma terms and
gated, and its access under Aarushi's account has not been checked. It shares the Gemma 2 tokenizer
with gemma-2-2b-it.

Its published Jacobian lens is in the Hugging Face repository neuronpedia/jacobian-lens at revision
2ae64b40, the set Gemma's 2B lens came from: 1.05 GB, fitted on 453 wikitext-103 prompts with the
code of arXiv 2607.15495 and the same settings as the 2B lens. Since a lens is published, the route
check of D-417 item 2 is not needed for this model and waits until a model with no published lens
is chosen (D-429).

## The selection rule, fixed before any state of the 9B is read

This is the rule of D-407, D-408, D-411 and D-412 item 4, written out in full, with its readability
clause judged from the 9B's own twins of step 3 below and not from the old twins (D-429).

The cells are the two tasks, the copy task, which repeats the cued word, and the rule task, which
gives its opposite, at the registered gaps of 16, 64 and 256 tokens of the transcript filler, and at
one more gap, four times the decay length that step 3a measures, rounded to the nearest gap of the
sweep's grid, a tie going to the larger. If the margin never falls by half within 256 tokens, the
second gap is 256, which is already registered, and no cell is added (D-431). Each cell has 400
episodes, 20 for each of 20 word pairs, 10 twins a pair, each word the answer in half of a pair's
episodes. They are built by the audit's own script with its declared pairs, templates, filler and
seed. Since the 9B shares the 2B's tokenizer, the episodes are expected to match the 2B's token for
token, and each cell is checked against its declared fingerprint before any pass. The second gap's
cells have no declared fingerprint, and theirs are recorded before their passes. The answer is the
sign of the difference between the two words' scores at the answer position.

Every episode is read undisturbed and under three blocks: after the gap, the sample window and the
floor. Only the sample-window block enters the rule. In it the first 8 gap tokens after the cue's
separator read the cue word, and every later position, the answer included, is blocked from the cue
word and its separator at every layer. The margin is accuracy under the block less 0.5. Every value
carries its 95% t interval over the 20 pairs.

A window cell qualifies only if all three clauses hold.

1. Accuracy. The lower end of the undisturbed accuracy's interval is at or above 0.90.
2. Margin. The lower end of the window margin's interval is at or above 0.10.
3. Readability. At some count of 800, 1,600 or 3,200 episodes a cell, tried in that order, the
   cell's margin, at its point value, is at or above the smallest readable margin that step 3 gives
   at that count. The first count that meets it is the count the registered run uses. The cap is
   3,200 episodes a cell, and a cell readable at no count up to 3,200 fails.

The 10-point margin and the 0.90 accuracy are conventions fixed before the small models' audit. The
cap of 3,200 episodes was a budget set by the Mac. For gemma-2-9b-it the cap is a budget set by the
rental, kept at 3,200 episodes a cell, and stated here as part of its protocol (D-431).

Among the cells that qualify, the rule picks the one with the largest margin, and the cells passed
over for want of a count are reported. If no cell qualifies, the finding is that gemma-2-9b-it holds
nothing worth testing in this task, and work on it stops. The comparison and stake cells are read as
before and do not enter the rule.

## The job

One rented job does all of the following, in this order, and stops at its first failure. The larger
model runs nothing else until a cell passes.

1. Load the published lens for gemma-2-9b-it and form each answer word's lens vector at each layer
   from it and the model's own final norm and output weights, as for gemma-2-2b. Build the audit's
   cells and check their fingerprints. Read the six window cells' states at the gap's last
   position, the position the existence test reads, at every layer: 2,400 passes, about 1.45 GB,
   held in memory.
2. The planted check along the lens direction on those states, as in Gemma's 2B check, with the
   bar of D-417: 80 of 100 plants found in every third of the layers. Separations are tried in
   ascending order, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 2.0 and 4.0 of the states' spread, and
   the first that passes is reported as the smallest. The job stops if none passes up to 4.
3a. The gap sweep of D-431 on gemma-2-9b-it, as on gemma-2-2b on the Mac: the copy task, the
   audit cell with gemma-2-2b's highest undisturbed accuracy, at gaps of 0, 1, 2, 4, 8, 12, 16,
   24, 32, 48, 64, 128 and 256 tokens, 800 fresh episodes a gap, under the sample-window block
   with the window at 8 tokens for gaps of 8 or more and equal to the gap below 8, reading no gap
   state. Gap 0 is the floor control, since no position after the cue's separator can read the
   cue word or the separator, and it is reported on its own. From gap 1 on the window rule is the
   same at every gap. The step gives the margin at each gap with its t interval, and the gap at
   which the margin has fallen half way from its gap-1 value, with a bootstrap interval over
   episodes, as the primary number. It gives the half-way gap from the largest margin over gaps 1
   to 256 as a second number, and whether the two agree, and if the largest margin is not at gap 1
   it says so and gives the curve (D-432). The primary half-way gap is the 9B's decay length, and
   it sets the second gap of step 4.
3. The margin twins along the lens direction on the same states, at 800, 1,600 and 3,200 episodes
   a cell, over the margin grid of D-412 item 4, from 0.033 to 0.400. Each twin's states are drawn
   by pair, with replacement, from the window cells' own states, with the answer signal planted
   along the lens direction at the registered d prime of 0.5 with spread 0.2, and the drive drawn
   as in D-406 item 2 at 0.3 of the margin against the shuffled rate of 0.05 with pair spread 0.05.
   A margin is readable at a count where at least 800 of 1,000 twins are called C. The step gives
   the smallest readable margin at each count, and it replaces the old-direction twins for the 9B.
4. The audit's cells under the selection rule above, 11,200 passes at the registered gaps and
   3,200 more for the two tasks at the second gap, with clause 3 judged from step 3's numbers.
5. Only summaries come back: per-cell values and intervals, the twins' tables and the planted
   check's counts. The gap states are deleted on the rented machine before it is ended and are
   never copied off it.

The code for steps 1 to 3 on the audit's cells is not written yet. It would be written from the
existing lens check and margin twins, and tested end to end on gemma-2-2b on the Mac before the tag.
That test is a run in its own right, of steps 1 to 3 and one audit cell, about an hour on mains, and
waits for Aarushi's approval with the rest.

## Proposed tag

`prereg-lm-gemma9b-audit-v1`, an annotated tag on the merge commit that holds this rule and the
job's script, made before the machine is rented.

## Hours

The forward passes scale from gemma-2-2b's audit on the Mac, 3,384 s for 11,200 passes, about
0.30 s a pass, times the ratio of parameters, 3.54, divided by the card's speed over the Mac. That
speed is not measured. I take the A100 with 40 GB at 15 times the Mac and the H100 SXM with 80 GB at
25 times. Steps 2 and 3 run on the processor, not the card, and I take them at the Mac's own speed
on either machine. Step 2 is scaled from the 2B check, about 47 s a separation for 800 episodes and
26 layers, to about 3.8 minutes for 2,400 episodes and 42 layers, so 19 minutes if it passes at 0.5
as the 2B did and 38 minutes if it runs to 4. I take 30 minutes. Step 3 is taken at 30 minutes, from
the old twins' few minutes scaled for the model's own states. A rental adds about half an hour to
start the machine, install the environment, download the model and the lens and copy and check the
episodes.

| step | A100 40 GB | H100 SXM 80 GB |
|---|---|---|
| start and downloads | 30 min | 30 min |
| 1, lens vectors and the window states | 4 min | 3 min |
| 2, planted check | 30 min | 30 min |
| 3a, gap sweep | 9 min | 5 min |
| 3, margin twins | 30 min | 30 min |
| 4, the audit at the registered gaps | 13 min | 8 min |
| 4, the two tasks at the second gap, at most | 4 min | 2 min |
| 5, summaries back, states deleted | 5 min | 5 min |
| the job, with half to twice on the steps | 2.08 h (1.29 to 3.65) | 1.89 h (1.19 to 3.27) |

Step 3a is 10,400 passes, scaled from gemma-2-2b's sweep estimate on the Mac of about 36 minutes.
The second gap's cells are costed at 128 tokens, the longest second gap that adds cells. Steps 2 and
3 take most of the time and do not run faster on the faster card, so the H100 saves about 12
minutes.

## The price and the totals

Lambda's public price page, https://lambda.ai/pricing, read again on 14 December 2026 at 22:45:34
UTC, on-demand instances with one GPU, plus applicable sales tax: NVIDIA A100 SXM with 40 GB at
$1.99 an hour and NVIDIA H100 SXM with 80 GB at $4.89 an hour, unchanged from the reading at
22:24:12 UTC. On-demand cards are offered first come, first served, so a card may not be free when
wanted, and the price is read again at approval.

| card | price per hour | the job | ceiling |
|---|---|---|---|
| A100 SXM 40 GB | $1.99 | $4.13 ($2.56 to $7.27) | $7.30, at 3 h 40 min |
| H100 SXM 80 GB | $4.89 | $9.22 ($5.83 to $16.00) | $16.00, at 3 h 16 min |

The ceiling is the top of each range, rounded up. The job is stopped when its machine has run for
the ceiling's time at the quoted price, whatever step it is in, and the stop is reported with the
step reached. A timer set at launch ends the instance itself, not only the job, so that billing
stops.

The cheaper card is the A100, at about $4.13. The faster card is the H100, by about 12 minutes, at
more than twice the cost.

## If the small models failed on accuracy, or on the margin

A failure on accuracy means the model does not do the task reliably even with the cue in view, so
the audit cannot ask whether the cue is carried through the gap. A larger model that does the task
well is then the natural next step, and passing the gate with scale is likely. Qwen2.5-3B failed
partly in this way: its accuracy with the cue in view fell with the gap, from 0.915 to 0.785.

A failure on the margin, with accuracy in hand, means the model does the task when it can see the
cue, but almost none of the cue reaches the answer once the answer and the rest of the gap are
blocked from it. That is gemma-2-2b's case in all three cells that passed the gate, with window
margins of 0.008 or less. A larger model may carry more through the gap, but scale is not known to
change this. If gemma-2-9b-it passes the gate and still fails the margin, the finding would be about
this task in this kind of model rather than about size, and a change of task would need a new
ruling.

## What a rental would carry

1. The repository's code and the episodes. The held-out list file goes with them and is read only
   for its hash, as on the Mac, and nothing in it is printed.
2. The Hugging Face token for the gated model, and the provider's key for the timer that ends the
   instance, each from the rented machine's environment only.
3. The summaries come back to the Mac and into the repository as the audit's records do now.

## What Aarushi decides

1. The card, the hourly price and the ceiling, in her own words, or none.
2. The test of steps 1 to 3 on gemma-2-2b on the Mac before the tag, about an hour on mains.
3. The tag name and the rule above as written, or changes to them before the tag.
