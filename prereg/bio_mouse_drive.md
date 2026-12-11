# The mouse drive share from behaviour alone (Part 1b, D-385, fixed under D-388)

Status: exploratory. First run on 11 December 2026 under D-385 on silenced outcomes already read
through the lock, then fixed and summarised again the same day under D-388 item 7. The fixes are
the strength of removal recorded per dataset (7a), the responded-only share with the no-response
rate as its own line and the counted row removed (7b), and the goal-matching share as the mean of
the two instructed sides, the interval over mice primary and 1,000 twins on every cell (7c). The
second summary was computed from the per-session counts kept in the record and decoded no outcome.
Nothing in the unseen-trials reserve was opened. Chen 2021's silenced outcomes stay closed.

## The number

The drive share of D-376, from behaviour only: the fall in goal-matching licks under silencing in
the delay, as a share of how far control performance stood above chance. For each group, control
or silenced, and each instructed side, the goal-matching share is the correct licks over the
correct and incorrect licks, trials with no response or an early lick set aside. The group's share
is the mean of its two sides' shares, so a side with more trials does not weigh more (D-388, 7c).
Chance is 0.5. The drive share is the control share less the silenced share, over the control
share less 0.5.

The no-response rate, the no-response trials over every trial that reached the go cue, is
reported as its own line for control and silenced trials. The counted row of the first run, which
scored a no-response as a miss, is removed (D-388, 7b): it lowered the control share and left
chance at 0.5, which no longer matched it.

Intervals. The primary interval is over mice: 1,000 resamples of whole mice with every session of
each mouse drawn, seed 20261211. Under D-385 the interval was the 2.5th to 97.5th percentile of
those draws. The twins below show that percentile interval covering 0.84 to 0.93 of the time where
0.95 is owed, so a Student's t interval on the same draws is reported beside it as a proposal for
her ruling: the point plus or minus t on mice less one degrees of freedom times the spread of the
draws, scaled up by the root of mice over mice less one. The interval over sessions is reported
beside both. Each instructed side's own drive share is reported with its interval over mice.

## The strength of removal (D-388, 7a)

Rule 4 of D-376 reads a drive share as full only under a removal the system cannot repair. Two
sided silencing that the authors describe as near complete over the whole area is labelled full
removal. One sided silencing, and silencing at a calibrated or unconfirmed strength, is labelled a
lower bound.

| dataset | light | timing | area covered | the authors' words | label |
|---|---|---|---|---|---|
| Li 2016 | 1.5 mW average a spot, beam 400 µm at 4 sigma, one or four spots a hemisphere on a 1 mm grid | early delay, 0.8 s or 1.3 s, ending 0.8 s before go | one spot covers 58% of one ALM hemisphere at over 80% reduction | "ALM activity was abolished during photoinhibition", "silenced 90% of spikes" | two sided full removal, one sided lower bound. Silenced outcomes never scored (D-320), so only its published numbers are used |
| Chen 2021 | one sided: one spot, 40 Hz sinusoid, 1.5 mW average. Two sided: constant light stepped through 8 sites, four a hemisphere, 1.5 mW average a site. Beam 400 µm | from the delay's start for 0.8 s with a 200 ms ramp down, ending 0.9 s before go | as Li 2016, one spot covers 58% of a hemisphere at 80% reduction | "a single laser spot silenced 90% of spikes", two sided "significantly reduced" performance and "trial-type selectivity in both hemispheres was abolished" | two sided full removal, one sided lower bound. Silenced outcomes closed |
| DANDI 000363 (Chen 2024) | 40 Hz sinusoid, 5 mW average a hemisphere in the paper, 5.5 mW in the files' power field, beam 1.8 mm at 4 sigma, one spot a hemisphere at AP 2.5, ML 1.5 | late light: the delay's last 0.5 s with a 100 ms ramp, ending at go. Early light: 0.5 s from the delay's start, ending 0.7 s before go, in the files' timing fields only | the whole of ALM, "reduced activity across ALM to 7.7 ± 0.3 % of control" | "expected to silence glutamatergic neurons in all of ALM" | two sided full removal, one sided lower bound. The early light is not described in the paper, and its label rests on the files giving the same power and length as the late light |
| Inagaki 2019 | the files' labels give 0.2 or 0.3 mW and 8 spots, as in `Bstim_ALM_half_delay_03mW_dur1000_8spots` | the delay's first half, 1,000 ms, from the delay's start | not confirmed | the methods could not be read (the article and preprint were unreachable). The abstract speaks of "transient shifts in ALM activity" | lower bound, at about a fifth of the power a spot that Li and Chen call near complete |

What Li 2016 published for two sided silencing in the early delay (Fig. 2b), beside the numbers
below: 58.0% correct with two spots on each hemisphere and 51.4% with four, against 70.3% and
67.7% for one sided silencing with one and four spots, chance 50%. The control percent correct
was not in the text read, so no drive share is computed from Li alone. With Chen 2021's control
of 83.9%, from the same laboratory and protocol, those two numbers give drive shares of 0.76 and
0.96. The 000363 paper reports two sided late silencing taking 83.2% to 71.7% in 17 mice, a drive
share of 0.35.

## What was read, and what was not

Late delay, DANDI 000363. D-264 read the late-light score half of 46 model-based sessions once,
through the lock's scoring path, and wrote the counts by site, instructed side and outcome into
`reports/bio/d259/runs/score.json.gz`. Those counts are used as they stand. Control performance
is the same sessions' fit-half undisturbed trials, whose outcomes the lock leaves open (D-204).
Every mouse in these sessions is VGAT-ChR2-EYFP.

Early delay, Inagaki 2019. D-131 read 503 score-half trials in 19 sessions of 7 mice. The first
run of D-385 read their correctness a second time, through `score_held_out`, after checking each
session's declared list against D-131's record. Under D-388 item 2 those 503 trials are marked as
read for outcome in the exposure table, and any further read of read trials for a new quantity
needs a logged decision first. The D-388 summary decoded nothing and used the counts already kept.

Not read. Chen 2021's silenced outcomes stay closed and join the registered test below with their
predictions written first (D-388 item 3). Li 2016's silenced outcomes were never scored (D-320).
Li's undisturbed trials were read once in the first run of the own-choice share, against D-388,
and that read is disclosed in `docs/bio/2026-12-08_d319_exposure_unseen_twins.md`. It touched no
silenced trial and gave no drive number. Every fit half's silenced outcomes are closed by section 5
of the lock. The unseen-trials reserve (D-321, D-325) is closed.

## The results, exploratory

| epoch, dataset, silencing | label | sessions | mice | control share | silenced share | drive share | over mice, percentile | over mice, t | over sessions | no response, control | no response, silenced |
|---|---|---|---|---|---|---|---|---|---|---|---|
| late, 000363, both ALM | full removal | 45 | 15 | 0.820 | 0.724 | 0.302 | 0.189 to 0.453 | 0.147 to 0.456 | 0.168 to 0.438 | 0.142 | 0.183 |
| late, 000363, left ALM | lower bound | 46 | 15 | 0.818 | 0.756 | 0.194 | 0.069 to 0.407 | 0.002 to 0.386 | 0.081 to 0.323 | 0.149 | 0.138 |
| late, 000363, right ALM | lower bound | 45 | 15 | 0.820 | 0.775 | 0.142 | 0.031 to 0.337 | -0.035 to 0.319 | 0.034 to 0.257 | 0.142 | 0.141 |
| early, Inagaki, both ALM 0.2 mW | lower bound | 19 | 7 | 0.788 | 0.733 | 0.193 | -0.008 to 0.675 | -0.282 to 0.668 | -0.049 to 0.501 | 0.037 | 0.047 |
| early, Inagaki, both ALM 0.3 mW | lower bound | 19 | 7 | 0.788 | 0.705 | 0.289 | 0.156 to 0.361 | 0.146 to 0.432 | 0.171 to 0.399 | 0.037 | 0.036 |
| early, Inagaki, both ALM pooled | lower bound | 19 | 7 | 0.788 | 0.714 | 0.256 | 0.197 to 0.385 | 0.118 to 0.395 | 0.165 to 0.379 | 0.037 | 0.040 |
| published, Li 2016, early, both ALM | full removal | | | 0.839, Chen's | 0.580 or 0.514 | 0.76 or 0.96 | | | | | |
| published, 000363 paper, late, both ALM | full removal | 93 | 17 | 0.832 | 0.717 | 0.35 | | | | | |

By instructed side, interval over mice as percentile then t:

| cell | left-instructed | right-instructed |
|---|---|---|
| late, both ALM | 0.249 (-0.016 to 0.475, t -0.019 to 0.516) | 0.356 (0.033 to 0.716, t -0.030 to 0.742) |
| late, left ALM | 0.141 (-0.109 to 0.468, t -0.177 to 0.458) | 0.249 (0.095 to 0.487, t 0.021 to 0.478) |
| late, right ALM | 0.191 (-0.071 to 0.509, t -0.143 to 0.525) | 0.092 (-0.082 to 0.391, t -0.170 to 0.354) |
| early, Inagaki pooled | 0.543 (0.086 to 1.104, t -0.139 to 1.226) | -0.037 (-0.412 to 0.515, t -0.635 to 0.561) |

Early less late, Inagaki pooled less 000363 both ALM, each resampled over its own mice: -0.045
(-0.187 to 0.120), two different sets of mice, tasks and strengths, described and not a test.

The no-response line. Silencing both ALM late in the delay raises the no-response rate from 0.142
to 0.183. One ALM does not raise it, and Inagaki's light early in the delay does not either. The
registered share sets those trials aside, so a mouse that stops responding under silencing is not
counted as losing its goal, and the rise is reported beside the share.

Reading. Removing both ALM late in the delay costs 0.30 of the mouse's margin over chance, near
the paper's own 0.35 for the same protocol in more sessions. The interval over mice excludes 0
under either interval. Inagaki's early two sided light costs 0.26, but at a fifth of the power a
spot that Li and Chen call near complete, and so it is a lower bound. Li's published early two
sided removal costs 0.76 to 0.96 on Chen's control, so the early number here says little about
full early removal. By D-387's kinds, ALM late in the delay is not an input follower on the drive
share. Whether it is a copy or a goal in use waits on its own-choice share, read in phase 3 and 4
of the goal test (`reports/bio/own_choice/2026-12-11_phase4_report.md`).

## The registered test on the reserve, a draft

Nothing below runs before her "score". The reserve's cells and their counts, from bookkeeping
alone (`reports/bio/prediction_split/unseen_trials.json` and the open label fields). Three 000363
mice that are not VGAT-ChR2-EYFP leave every cell (instrument review I11): SC043 with no opsin,
SC045 with GtACR1 and SC013 with Sst-Cre and Ai32. Chen's four tasks fall into two mappings, the
standard task with the reversed tactile task, which keeps the standard mapping (D-162), and the
fully reversed task with the reversed contingency task.

| cell | label | sessions | mice | silenced trials | control trials |
|---|---|---|---|---|---|
| 000363 early, both ALM | full removal | 33 | 8 | 1,137 | 6,988 |
| 000363 early, left ALM | lower bound | 34 | 8 | 798 | 7,180 |
| 000363 early, right ALM | lower bound | 21 | 6 | 618 | 4,780 |
| 000363 late, not scored, both ALM | full removal | 59 | 15 | 1,070 | 13,018 |
| 000363 late, not scored, left ALM | lower bound | 66 | 16 | 1,273 | 14,607 |
| 000363 late, not scored, right ALM | lower bound | 59 | 15 | 1,067 | 13,018 |
| Inagaki, unread score half, both ALM 0.2 mW, fixed delay | lower bound | 19 | 6 | 260 | 5,904 |
| Inagaki, unread score half, both ALM 0.3 mW, fixed delay | lower bound | 17 | 6 | 396 | 5,244 |
| Chen, standard mapping, both ALM | full removal | 80 | 24 | 4,659 | 24,233 |
| Chen, standard mapping, left ALM | lower bound | 80 | 24 | 4,396 | 24,233 |
| Chen, standard mapping, right ALM | lower bound | 80 | 24 | 4,894 | 24,233 |
| Chen, reversed mappings, both ALM | full removal | 55 | 15 | 3,593 | 18,780 |
| Chen, reversed mappings, left ALM | lower bound | 55 | 15 | 3,446 | 18,780 |
| Chen, reversed mappings, right ALM | lower bound | 55 | 15 | 3,602 | 18,780 |

The control trials for 000363 are the fit half's undisturbed trials, already open, so the score
half's undisturbed trials, M5's declared subset, stay untouched. Chen's control trials are its
undisturbed trials, open under the lock.

Predictions, written before any of these silenced outcomes is decoded.

| cell | prediction | from |
|---|---|---|
| 000363 late, both ALM | 0.30 | the read number above, and the paper's 0.35 |
| 000363 early, both ALM | 0.85, replacing the D-385 draft's 0.30 | Li 2016's two sided early removal, 0.76 to 0.96 on Chen's control. The draft took Inagaki's early number, which is now a lower bound |
| Chen, either mapping, both ALM | 0.85 | Li 2016 by the same laboratory and protocol, 0.76 with two spots a hemisphere and 0.96 with four. Chen used four |
| Chen, either mapping, left or right ALM | 0.20 | Chen 2021's own one sided result, 83.9% to 77.3% over 79 sessions of 27 mice, pooled over hemispheres. Not blind, since the paper reports it |
| Inagaki 0.3 mW and 0.2 mW | 0.30 and 0.20, lower bounds | the read numbers above |
| 000363, one ALM, early or late | below the same epoch's both ALM cell | rule 4, lower bounds |

The readings. For each full-removal cell, whether the interval over mice excludes 0 and whether it
covers the prediction. The lower-bound cells are reported and read only for their ordering below
the full-removal cell of the same epoch and dataset. The responded-only share is the registered
share, and the no-response rate is reported beside it for control and silenced trials. The early
less late difference in 000363 and Chen's early cell against 000363's late cell are reported with
their intervals, and are read as tests only if the interval for a difference passes its twins (see
below).

## The twin check, 1,000 twins a cell

`scripts/bio/mouse_drive_twins.py`, 1,000 twins at each planted drive share of 0, 0.1, 0.2 and 0.3
in every cell, 223 s. Each twin draws each session's control and silenced counts as binomials at
a control share of 0.82 (000363), 0.79 (Inagaki) or 0.81 (Chen) with a session spread of 0.06,
and a responded share of 0.74 (000363) or 0.95 (Inagaki, and Chen, whose silenced responses are
closed so Inagaki's is taken). The silenced share is set by the planted drive share, the same in
every session and on both sides. The twins have no spread of the drive share between mice, so their
coverage reflects the counts and the control spread only.

False alarm is the share of twins at a planted 0 whose interval excludes 0, with the upper end of
its Wilson interval in brackets, and passes at or below 10%. Coverage is the share whose interval
holds the planted value. Power is the share excluding 0 at a planted value, and passes at 80%.

| cell | false alarm, percentile | false alarm, t | coverage at 0, percentile | coverage at 0, t | t coverage over all planted values | power, t, at 0.1 | at 0.2 | at 0.3 | t width |
|---|---|---|---|---|---|---|---|---|---|
| 000363 early, both ALM | 0.111 (0.132) fail | 0.051 (0.066) pass | 0.889 | 0.949 | 0.947 to 0.958 | 0.446 | 0.925 | 0.999 | 0.21 |
| 000363 early, left ALM | 0.109 (0.130) fail | 0.044 (0.059) pass | 0.891 | 0.956 | 0.948 to 0.956 | 0.356 | 0.852 | 0.990 | 0.25 |
| 000363 early, right ALM | 0.149 (0.172) fail | 0.046 (0.061) pass | 0.851 | 0.954 | 0.947 to 0.957 | 0.231 | 0.666 | 0.926 | 0.30 |
| 000363 late, both ALM | 0.092 (0.112) fail | 0.061 (0.078) pass | 0.908 | 0.939 | 0.939 to 0.950 | 0.495 | 0.970 | 1.000 | 0.19 |
| 000363 late, left ALM | 0.075 (0.093) pass | 0.043 (0.057) pass | 0.925 | 0.957 | 0.940 to 0.957 | 0.589 | 0.983 | 1.000 | 0.17 |
| 000363 late, right ALM | 0.092 (0.112) fail | 0.059 (0.075) pass | 0.908 | 0.941 | 0.941 to 0.963 | 0.490 | 0.975 | 0.999 | 0.19 |
| Inagaki 0.2 mW | 0.133 (0.155) fail | 0.038 (0.052) pass | 0.867 | 0.962 | 0.940 to 0.962 | 0.100 | 0.327 | 0.628 | 0.50 |
| Inagaki 0.3 mW | 0.163 (0.187) fail | 0.048 (0.063) pass | 0.837 | 0.952 | 0.949 to 0.963 | 0.133 | 0.421 | 0.740 | 0.43 |
| Chen standard, both ALM | 0.078 (0.096) pass | 0.054 (0.070) pass | 0.922 | 0.946 | 0.941 to 0.950 | 0.990 | 1.000 | 1.000 | 0.09 |
| Chen standard, left ALM | 0.071 (0.089) pass | 0.054 (0.070) pass | 0.929 | 0.946 | 0.946 to 0.955 | 0.987 | 1.000 | 1.000 | 0.09 |
| Chen standard, right ALM | 0.066 (0.083) pass | 0.045 (0.060) pass | 0.934 | 0.955 | 0.949 to 0.958 | 1.000 | 1.000 | 1.000 | 0.08 |
| Chen reversed, both ALM | 0.093 (0.113) fail | 0.063 (0.080) pass | 0.907 | 0.937 | 0.937 to 0.962 | 0.973 | 1.000 | 1.000 | 0.10 |
| Chen reversed, left ALM | 0.085 (0.104) fail | 0.061 (0.078) pass | 0.915 | 0.939 | 0.939 to 0.953 | 0.959 | 1.000 | 1.000 | 0.10 |
| Chen reversed, right ALM | 0.072 (0.090) pass | 0.048 (0.063) pass | 0.928 | 0.952 | 0.937 to 0.957 | 0.969 | 1.000 | 1.000 | 0.10 |

Over all 56 arms, the t interval's coverage is consistent with 0.95 by its Wilson interval in every
arm, and the percentile interval's in 1 of 56. The percentile interval fails false alarm in 9 of
14 cells and the t interval in none.

Ordering twins, late both ALM in 000363 planted at 0.3 against a second cell planted at 0.3 less a
gap, the difference's interval being the percentile interval over each cell's own mice:

| pair | null gap called | gap 0.15 found | gap 0.3 found |
|---|---|---|---|
| against 000363 early, both ALM | 0.085 (upper 0.104), fail | 0.601 | 0.989 |
| against Inagaki 0.3 mW | 0.110 (upper 0.131), fail | 0.410 | 0.839 |
| against Chen standard, both ALM | 0.057 (upper 0.073), pass | 0.800 | 1.000 |

What the check says. Under the t interval, every cell holds its false alarm at 5% to 6% and its
coverage at 0.95. The 000363 two sided cells find a drive share of 0.2 or more, and Chen's cells
find 0.1. The Inagaki reserve finds nothing below 0.3 with 80% power and only 63% to 74% at 0.3,
so a null there is not evidence of a small drive share. The predicted values of 0.85 are far above
every powered level, so the Chen and 000363 early cells can tell Li's full removal from an
Inagaki-sized 0.3 with room to spare. The ordering against 000363's early cell and against
Inagaki fails its null bar, so those differences are described and not read as tests unless a t
interval for a difference is added and passes its own twins. The ordering against Chen passes all
three bars.

## For her ruling

1. The interval over mice for the registered test: the percentile interval registered under D-385,
   or the t interval proposed here from the twins. The change moves an interval rule after the
   twins and before any reserve outcome.
2. The 000363 early prediction: 0.85 from Li 2016, replacing the D-385 draft's 0.30 from Inagaki.
3. Chen's predictions of 0.85 two sided and 0.20 one sided, the second not blind.
4. Whether the ordering differences get a t interval of their own and a twin check before the test
   is fixed.
5. Inagaki's light parameters stay unconfirmed until someone with journal access reads the methods.

## Code and records

`scripts/bio/mouse_drive.py numbers` read the counts once under D-385. `scripts/bio/mouse_drive.py
summary` recomputes every number from the per-session counts in the record and opens no data file.
Records `reports/bio/mouse_drive/numbers.json.gz` and `summary.json`, counts per session and
nothing per trial. `scripts/bio/mouse_drive_twins.py run`, records under
`reports/bio/mouse_drive/twins/`. Tests `tests/bio/test_mouse_drive.py`.
