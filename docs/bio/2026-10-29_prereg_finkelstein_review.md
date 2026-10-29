# Review of the Finkelstein preregistration draft, 29 October 2026

A read of `prereg/bio_phase1_finkelstein.md` end to end, once, against the Finkelstein toy reports,
the card and the ledger, with v1's five questions (`docs/bio/2026-10-22_prereg_review.md`), as v2's
read-through did (`docs/bio/2026-10-24_prereg_v2_review.md`). Wording was fixed in the same change.
What would change a value, an outcome or a rule is listed at the end and left alone.

## 1. Do the numbers point to tables that say what the draft says

Yes, each one checked. The gate truth's margin of 342.7, 117.8 to 659.0, its fitted gain from
4.146 to 0.161, the depth truth's margins of 2.1, -9.2 to 14.0, for the gate form and -0.9, -2.8
to 0.8, for the depth form, and the gate form's rising gain there, 1.691 to 1.978, are the path
report's sections The gate truth and The depth truth
(`reports/toy/toy_finkelstein_path_deepening.md`).
The size curve's 65.6, 5.2 to 150.5, at 8 twins and the scored trials, 1,020 at 8 twins with 857
distractor trials, 368 early and 489 late, and 3,868 at 32, are its sections The size curve and The
scored trials. The spline's ranges, -2.40 to 2.68 and v2's -4.12 to 4.62, and the 32 and 35 twins
with a path session are its truths' opening paragraphs. D-185's unbound ratios, 0.452 on the gate
truth and 0.740 on the depth truth, and the depth form's 1.1, -35.4 to 34.6, are
`reports/toy/toy_finkelstein_path.md`. The flips, 22.8 points from 66.5% to 43.7% at a gain to
1/10, 52.4% to 60.9% on the static store and 53.1% to 61.0% at depth ratio 10, and the
read-to-true ratios of 0.619 to 0.717, are the store sweep's tables
(`reports/toy/toy_finkelstein_store_sweep.md`). The 49 of 72 ALM sessions with a sigma, 21 with
too few trials and 2 with no positive slope, are the nuisance table's opening paragraph, and S5's
row there gives it a sigma of 2.14, so it is among the 49. The pulse table, the blinding counts,
30,733 and 28,810, and the 36 short delays are the card's sections The distractors, Blinding and
Trial timing.

Three values are not yet in any table, and the draft says so. The lock's count, halves and hash
are recorded when the list is built (section 5). The primary set's score-half count is recorded
with the list (section 9). The pulse table counts all 98 sessions, vS1 included, which the
sentence under it states.

## 2. Could a sentence be taken as a claim about mice

One could, as first written. The status block said that on Finkelstein's mice an early-delay
distractor flips the lick more often than a late one. It now gives that as the paper's report, in
its words as the scouting note quotes them, beside S5's one-session count. Every toy number is
named as the toy's, with its landscape and its truth, and the store sweep's finding is quoted as a
finding about the model on the toy.

## 3. Is section 5 buildable exactly as written

As a rule, yes, and it is not built. The list holds the `perturbed` trials of the 72 sessions whose
units lie in ALM, which the sidecar's area note gives (FK10). Each listed trial's side is known
from its type, l or r, and the card counts no unknown side. Grouping by side and by
`perturbation_label_raw` gives one group per onset, strength and side. Three pieces are new code:
the list writer for Finkelstein, the raw reader that returns a score-half trial's outcome and
actual lick side, the first read of a blinded trial's outcome since FK2, and the tests pointed at
Finkelstein. They are listed below.

## 4. The paragraph If the gate fails

It names both parts of the rule, reports the result as found with the raw and penalised margins,
reads the secondary as planned, changes no setting and reopens no decision, and sends any later
change to a new preregistration.

## 5. Is anything there only because of a fault since fixed

No passage is. Two are there because of a question since closed, and both stay as reasons a new
reader can follow: decision 10's line that the estimator has no quadratic term, after D-182's
diagnostic closed as found (D-183), and section 10's account of the spline's range rule (D-181).
The Known limits' account of the toy's amended pass conditions is a record, not a fault.

## Left for a ruling

1. Plain trials in the score. The toy scored the score half's plain trials beside its distractor
   trials, 761 of 3,868 at 32 twins (the path report's section The scored trials), and the draft
   keeps that, splitting the plain trials outside the lock's list by the same seeded rule
   (decision 11). The lock lists only distractor trials. Whether plain trials are scored, and
   whether their split belongs in the list.
2. Presample and sample-epoch distractors are listed and not scored (decision 7), since the toy
   simulated only the delay onsets (D-173).
3. Distractor trials with no response or an early lick. Their outcomes are locked, so they enter
   the path score whatever their outcome, while the secondary, as S5's table did, counts only
   trials with a response and no early lick, inside scoring. In S5, 214 of 648 trials had no
   response (the scouting note).
4. How the gate form's predicted flip share is computed is not yet fixed. A proposal: from each
   scored lick-left trial's filtered position at its pulse's onset, the filter's prediction
   carried forward under the fitted drift, gain and sigma, with no further bins, to the go cue
   plus the session's median first-lick latency (D-174), and the share of probability past zero in
   the rescaled coordinate. It needs a ruling before the tag.
5. The real-data estimator. The forms and the filter exist in the toy's module only. The fit on
   Finkelstein's processed sessions, with the halves and the pulses, is not yet written, nor the
   lock's pieces of item 3 above.
6. S2 is a vS1 session (the scouting note), outside the ALM lock, so D-172's rule binds only S5 in
   the list. S2 is in no analysis set.
7. A Mini pulse at half a Full one. The files' Mini powers run from 0.4 to 1.125 mW, by session,
   against Full's 2.25 and 3 mW (the card's section The distractors), so a per-session ratio from
   the pulses could replace the one share.
8. D-170 to D-172 and T-F01 are on other branches, #191 and #197. The draft cites them, and they
   land when those merge on 1 November.
9. The minimum of 8 sessions is the size curve's smallest point, and no smaller size ran (the
   draft's question 2 for the statistical review).

## Ruled on 29 October (D-188)

1. Scored trials: the score half's distractor trials only, the plain trials fit data (decision
   11). The reason given, that gate and neither are the same model on a plain trial, holds for the
   form and not for the fits: on the toy the plain trials carried 16.8 of the gate's 342.7 at 32
   twins, so section 9 now gives the margins on the distractor trials alone, 64.1 at 8 twins and
   325.9 at 32 (the path report's section The margins by trial class).
2. Presample and sample-epoch distractors: listed and not scored, as v2's list holds every
   silenced trial whatever excludes it later (v2 section 5).
3. Distractor trials with no response or an early lick: kept whatever their outcome, as v2 kept
   its early-lick silenced trials for the same reason (v2 section 2).
4. The prediction: starts from the filter's posterior at the pulse's onset, the engine to the go
   cue plus the session's median lick latency, by onset with a bootstrap over sessions (decision
   18, D-169).
5. The estimator, the list writer and the raw outcome reader: built, with the lock's tests
   (`intention.bio.fit.finkelstein`, `intention.bio.data.lock`,
   `finkelstein2021._unblinded_outcomes`).
6. S2: a vS1 session, so D-172's rule binds S5 alone in an ALM-only lock (decision 8, section 2).
9. The minimum: read from the size curve as v2 read its own (v2 section 9, D-154).

Still open, one line each:

- Item 8: D-170 to D-172 and T-F01 sit on #191 and #197 and land on 1 November.
- Decision 18's 200 draws per trial, Euler at 1 ms and positions held at the grid's ends, settings
  not ruled.

## Ruled on 29 October, after the fit stages (D-189 to D-191)

- Item 7, the Mini share: each session's measured power share of a Full pulse, 0.333 to 0.500,
  set against its Full distractors or, with Mini distractors only, its instruction pulse (D-189).
- The gain of gate and both held at zero or above, after the first fit half had them end below
  zero (D-189).
- Decision 18's side: read at zero, since every form's fitted drift holds one stable point and no
  hill between plan wells (D-191).
- Section 9's expected margin and minimum: taken from the toy's gate truth rerun at the fit half's
  push, the run at 1 times the cue kept as the validation (D-190).

## Closed on 29 October, not tagged (D-196)

The fit half's endpoints, S5's one-session check, the plain-error measurement on both datasets and
the plan coordinate's test (D-192 to D-195) showed the coordinate reading the plan weakly on error
trials, about 57 to 60% against 80 to 85% on correct trials. At the fit half's push the gate form
did not clear zero on the toy's gate truth at 32 twins, -0.7, -4.2 to 1.9 (D-190). Under D-196
the draft is not tagged, the gate test being underpowered at this dataset's push through this
instrument, and Finkelstein's role becomes Li's: the published behaviour as a yardstick and S5's
one-session table as a reading. None of the three source papers gives a number for decoding the
lick on error trials alone, the yardstick the Known limits asked for.
