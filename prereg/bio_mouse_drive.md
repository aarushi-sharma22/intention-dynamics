# The mouse drive share from behaviour alone (Part 1b, D-385)

Status: exploratory, run on 11 December 2026 under D-385 on silenced outcomes already read through
the lock. Nothing in the unseen-trials reserve was opened. The drive share is unchanged under
D-387, so this number carries into the goal test's phase 3 as it stands.

## The number

The drive share of D-376, from behaviour only: the fall in goal-matching licks under silencing in
the delay, as a share of how far control performance stood above chance. The goal-matching share
is the correct licks over the correct and incorrect licks, trials with no response or an early
lick set aside, in both the control and the silenced group alike. Chance is 0.5. Two-sided
silencing gives the drive share, one-sided silencing a lower bound (D-376, rule 4). Early and late
delay are kept apart. Intervals are 95% percentile intervals over 1,000 resamples of sessions, with
the resample over mice as clusters reported beside, seed 20261211. A sensitivity row counts the
no-response trials as not matching the goal.

## What was read, and what was not

Late delay, DANDI 000363. D-264 read the late-light score half of 46 model-based sessions once,
through the lock's scoring path, and wrote the counts by site, instructed side and outcome into
`reports/bio/d259/runs/score.json.gz`. Those counts are used as they stand, and no outcome was
decoded again. Control performance is the same sessions' fit-half undisturbed trials, whose
outcomes the lock leaves open (D-204). One of the 46 sessions has no both-ALM trial in the record.

Early delay, Inagaki 2019. D-131 read 503 score-half trials in 19 sessions of 7 mice, both ALM
silenced at 0.2 or 0.3 mW from the delay's start, and kept their switch or recover class but not
their correctness. Here each session's declared list is rebuilt as D-131 built it, the analysis
set's score half, and its count is checked against D-131's record before any outcome is decoded.
Every count matched. The outcomes then passed through `score_held_out` to a function that wrote
counts by power, instructed side and outcome and nothing per trial. This is a second read of
trials D-131 read once, and it is disclosed here and in D-385's work. Control performance is the
same sessions' undisturbed trials. Each power is its own condition (D-105) and the pool over both
is reported beside.

Not read. Chen 2021's silenced outcomes have never been decoded, since D-165 scored positions,
and they are closed by section 5 of the v2 lock until a scoring protocol and her "score". Li 2016
is never scored and whole in the measure set for M6 (D-320). Every fit half's silenced outcomes
are closed by section 5 of the lock, in every dataset. The unseen-trials reserve (D-321, D-325) is
closed. So the early number comes from 7 mice and the late from 15, and neither early number from
Chen nor any Li number exists.

## The results, exploratory

| epoch, dataset, silencing | reading | sessions | mice | control share | silenced share | drive share | over sessions | over mice | no-response counted |
|---|---|---|---|---|---|---|---|---|---|
| late, 000363, both ALM | drive share | 45 | 15 | 0.820 | 0.723 | 0.303 | 0.168 to 0.444 | 0.189 to 0.458 | 0.555 |
| late, 000363, left ALM | lower bound | 46 | 15 | 0.817 | 0.755 | 0.197 | 0.083 to 0.329 | 0.068 to 0.410 | 0.232 |
| late, 000363, right ALM | lower bound | 45 | 15 | 0.820 | 0.775 | 0.140 | 0.031 to 0.255 | 0.030 to 0.333 | 0.187 |
| early, Inagaki, both ALM 0.2 mW | drive share | 19 | 7 | 0.788 | 0.732 | 0.196 | -0.043 to 0.504 | -0.010 to 0.699 | 0.237 |
| early, Inagaki, both ALM 0.3 mW | drive share | 19 | 7 | 0.788 | 0.702 | 0.299 | 0.182 to 0.413 | 0.159 to 0.357 | 0.318 |
| early, Inagaki, both ALM pooled | drive share | 19 | 7 | 0.788 | 0.712 | 0.264 | 0.168 to 0.387 | 0.210 to 0.378 | 0.290 |

By instructed side. Late both ALM: left-instructed 0.249 (0.077 to 0.428), right-instructed 0.356
(0.120 to 0.634). Early Inagaki pooled: left-instructed 0.543 (0.230 to 0.867), right-instructed
-0.037 (-0.264 to 0.205). Inagaki's bilateral silencing costs licks on one instructed side only,
which the authors also report, and the pooled number averages a side that falls with one that does
not. Early less late, Inagaki pooled less 000363 both ALM: -0.039 (-0.215 to 0.141), two different
sets of mice and tasks, described and not a test.

The no-response row is large in the late both-ALM cell, 0.555, because silencing late in the delay
adds no-response trials: 148 no-response among 894 silenced trials against 1,333 among 10,184
control trials. Whether a no-response counts as a lost goal-matching lick is a reading the
registered test must fix in advance.

Reading. Removing both ALM in the delay costs about three tenths of the mouse's margin over chance,
early in Inagaki's task and late in 000363's, with intervals that exclude 0 in both. One ALM costs
less, as a lower bound. By D-387's kinds, ALM is not an input follower on the drive share, and
whether it is a copy or a goal in use waits on its own-choice share (phase 3).

## The registered test on the reserve, a draft

Nothing below runs before her "score". The reserve's cells and their counts, from bookkeeping alone
(`reports/bio/prediction_split/unseen_trials.json` and the open label fields):

| cell | sessions | mice | silenced trials | control trials |
|---|---|---|---|---|
| 000363 early, both ALM | 38 | 9 | 1,246 | 8,073 |
| 000363 early, left ALM | 39 | 9 | 914 | 8,265 |
| 000363 early, right ALM | 26 | 7 | 732 | 5,865 |
| 000363 late, not scored, both ALM | 67 | 17 | 1,205 | 14,581 |
| 000363 late, not scored, left ALM | 74 | 18 | 1,396 | 16,170 |
| 000363 late, not scored, right ALM | 69 | 17 | 1,248 | 15,018 |
| Inagaki, unread score half, both ALM 0.2 mW, fixed delay | 19 | 6 | 260 | 5,904 |
| Inagaki, unread score half, both ALM 0.3 mW, fixed delay | 17 | 6 | 396 | 5,244 |

The control trials for 000363 are the fit half's undisturbed trials, already open, so the score
half's undisturbed trials, M5's declared subset, stay untouched. The declared primary interval is
over sessions, with the interval over mice reported beside.

Predictions, from the exploratory numbers above: both ALM late 0.30, both ALM early in 000363
unread here and predicted at 0.30 from Inagaki's early number, Inagaki 0.3 mW 0.30 and 0.2 mW 0.20.
The readings: for each bilateral cell, whether the interval excludes 0 and whether it covers the
prediction, and for the two 000363 protocols, the early less late difference with its interval.
The unilateral cells are reported as lower bounds and read only for ordering below the bilateral
cell. The no-response rule is fixed before scoring as the responded-only share, with the counted
row beside.

Twin power check (`scripts/bio/mouse_drive_twins.py`, 200 twins a cell, 231 s). Twins draw each
session's control and silenced counts as binomials at a control share of 0.82 (000363) or 0.79
(Inagaki) with a session spread of 0.06 and a responded share of 0.74 or 0.95, and a silenced share
set by a planted drive share of 0, 0.1, 0.2 or 0.3.

| cell | false alarm at 0, upper end | power at 0.1 | power at 0.2 | power at 0.3 | coverage at 0.3 | width at 0.3 |
|---|---|---|---|---|---|---|
| 000363 early, both ALM | at or below 10%, pass | fail | pass | pass | 0.92 | 0.17 |
| 000363 early, left ALM | above 10%, fail | fail | pass | pass | 0.92 | 0.19 |
| 000363 early, right ALM | above 10%, fail | fail | pass | pass | 0.93 | 0.21 |
| 000363 late, both ALM | pass | fail | pass | pass | 0.93 | 0.17 |
| 000363 late, left ALM | fail | fail | pass | pass | 0.92 | 0.17 |
| 000363 late, right ALM | pass | fail | pass | pass | 0.97 | 0.18 |
| Inagaki 0.2 mW | fail | fail | fail | pass | 0.92 | 0.39 |
| Inagaki 0.3 mW | fail | fail | fail | pass | 0.91 | 0.32 |

Ordering twins, late both ALM at 0.3 against early both ALM at 0.3 less a gap: a gap of 0.3 is found
in 99% of twins, a gap of 0.15 in 61%, and a null gap is called in 8.5%, whose interval's upper end
is above 10%. Against Inagaki's 0.3 mW cell: 0.3 found in 87%, 0.15 in 42%, null 4.5%.

What the check says. The 000363 bilateral cells have the power to find a drive share of 0.2 or
more and to tell early from late by 0.3 but not by 0.15. The Inagaki reserve can find 0.3 and
nothing smaller, with intervals about twice as wide. The failed false-alarm rows sit at 6% to 11%
over 200 twins, which the upper end of a 200-twin interval cannot clear at 10%, so the registered
rehearsal should run 1,000 twins on those cells before the test is fixed. The unilateral cells are
lower bounds and are not read for a pass.

## Code and records

`scripts/bio/mouse_drive.py numbers`, records `reports/bio/mouse_drive/numbers.json.gz` and
`summary.json`, counts per session and nothing per trial. `scripts/bio/mouse_drive_twins.py run`,
records under `reports/bio/mouse_drive/twins/`. Tests `tests/bio/test_mouse_drive.py`.
