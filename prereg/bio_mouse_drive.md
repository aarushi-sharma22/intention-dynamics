# The mouse drive share from behaviour alone (Part 1b, D-385, fixed under D-388 and D-389)

Status: exploratory. First run on 11 December 2026 under D-385 on silenced outcomes already read
through the lock, then fixed and summarised again the same day under D-388 item 7. The fixes are
the strength of removal recorded per dataset (7a), the responded-only share with the no-response
rate as its own line and the counted row removed (7b), and the goal-matching share as the mean of
the two instructed sides, the interval over mice primary and 1,000 twins on every cell (7c). The
second summary was computed from the per-session counts kept in the record and decoded no outcome.
Nothing in the unseen-trials reserve was opened. Chen 2021's silenced outcomes stay closed.

Revised on 11 and 12 December 2026 under D-389, which decoded no outcome. The t interval over mice
is the registered interval (item 2), the twins gain a spread of the drive share between mice taken
from the read cells (item 2), the predictions gain two rivals for 000363's early cell and a blind
label each (item 3), each difference gets a t interval and its own twins (item 4), Inagaki's row of
the strength table is updated from the published paper (item 5), and SC043 joins as a described
sham cell (item 8). The spread between mice is a new quantity computed from counts already read,
as item 2 rules.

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

Intervals. The registered interval is over mice, on Student's t (D-389 item 2): from 1,000
resamples of whole mice with every session of each mouse drawn, seed 20261211, the point plus or
minus t on mice less one degrees of freedom times the spread of the draws, scaled up by the root of
mice over mice less one. The rule changed after the twins and before any reserve outcome. D-385
registered the 2.5th to 97.5th percentile of the same draws, the twins of D-388 showed that
interval covering 0.84 to 0.93 of the time where 0.95 is owed, and D-389 put the t interval in its
place. No reserve outcome had been read when it changed. The percentile interval and the interval
over sessions are reported beside. Each instructed side's own drive share is reported with its
interval over mice.

A difference between two cells, each resampled over its own mice, has its own t interval (D-389
item 4): each cell's spread of draws scaled up by the root of its mice over its mice less one, the
two variances added, and Welch's degrees of freedom.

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
| Inagaki 2019 | 40 Hz sinusoid for 0.6 s with a 0.4 s ramp down. Four spots a hemisphere, eight in all, 1 mm apart, centred on AP 2.5 and ML 1.5. Power is the time average a spot, beam 400 µm at 4 sigma (Methods, page 7). The drive cells hold 0.2 and 0.3 mW, as in `Bstim_ALM_half_delay_03mW_dur1000_8spots` | from the delay's start. A second condition starts 1.0 s into the delay, and the files hold 6 such trials in 1 session, none in the drive cells | at 0.1 to 0.3 mW a spot, median activity 20 to 60% of baseline. At 1.5 mW a spot, 2.4% of baseline and performance near chance (page 3 and Extended Data Fig. 7) | a partial removal by the authors' own description | lower bound, confirmed as a partial removal |

Inagaki 2019, from Aarushi's full reading of the published paper (DOI 10.1038/s41586-019-0919-7,
D-389 item 5): the recordings are from left ALM, the fixed delay is 2.0 s, and unperturbed
performance is 87.0 ± 8.4%. The data card now gives left ALM in place of "hemisphere unknown". The
control share in the results below, 0.788, is lower than the paper's 87.0%. It is the mean of the
two sides on responded trials of 19 sessions of 7 mice, a different subset and measure, and the gap
is reported and not explained.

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

| epoch, dataset, silencing | label | sessions | mice | control share | silenced share | drive share | over mice, percentile | over mice, t, registered | over sessions | no response, control | no response, silenced |
|---|---|---|---|---|---|---|---|---|---|---|---|
| late, 000363, both ALM | full removal | 45 | 15 | 0.820 | 0.724 | 0.302 | 0.189 to 0.453 | 0.147 to 0.456 | 0.168 to 0.438 | 0.142 | 0.183 |
| late, 000363, left ALM | lower bound | 46 | 15 | 0.818 | 0.756 | 0.194 | 0.069 to 0.407 | 0.002 to 0.386 | 0.081 to 0.323 | 0.149 | 0.138 |
| late, 000363, right ALM | lower bound | 45 | 15 | 0.820 | 0.775 | 0.142 | 0.031 to 0.337 | -0.035 to 0.319 | 0.034 to 0.257 | 0.142 | 0.141 |
| early, Inagaki, both ALM 0.2 mW | lower bound | 19 | 7 | 0.788 | 0.733 | 0.193 | -0.008 to 0.675 | -0.282 to 0.668 | -0.049 to 0.501 | 0.037 | 0.047 |
| early, Inagaki, both ALM 0.3 mW | lower bound | 19 | 7 | 0.788 | 0.705 | 0.289 | 0.156 to 0.361 | 0.146 to 0.432 | 0.171 to 0.399 | 0.037 | 0.036 |
| early, Inagaki, both ALM pooled | lower bound | 19 | 7 | 0.788 | 0.714 | 0.256 | 0.197 to 0.385 | 0.118 to 0.395 | 0.165 to 0.379 | 0.037 | 0.040 |
| published, Li 2016, early, both ALM | full removal | | | 0.839, Chen's | 0.580 or 0.514 | 0.76 or 0.96 | | | | | |
| published, 000363 paper, late, both ALM | full removal | 93 | 17 | 0.832 | 0.717 | 0.35 | | | | | |

Beside the early cells and the late cells: Inagaki's Extended Data Fig. 7b plots performance against
power for light early and late in the delay in 5 mice, and no number is taken from it (D-375).

By instructed side, interval over mice as percentile then t:

| cell | left-instructed | right-instructed |
|---|---|---|
| late, both ALM | 0.249 (-0.016 to 0.475, t -0.019 to 0.516) | 0.356 (0.033 to 0.716, t -0.030 to 0.742) |
| late, left ALM | 0.141 (-0.109 to 0.468, t -0.177 to 0.458) | 0.249 (0.095 to 0.487, t 0.021 to 0.478) |
| late, right ALM | 0.191 (-0.071 to 0.509, t -0.143 to 0.525) | 0.092 (-0.082 to 0.391, t -0.170 to 0.354) |
| early, Inagaki pooled | 0.543 (0.086 to 1.104, t -0.139 to 1.226) | -0.037 (-0.412 to 0.515, t -0.635 to 0.561) |

Early less late, Inagaki pooled less 000363 both ALM, each resampled over its own mice: -0.045,
percentile -0.187 to 0.120, t -0.225 to 0.134. Two different sets of mice, tasks and strengths,
described and not a test.

The no-response line. Silencing both ALM late in the delay raises the no-response rate from 0.142
to 0.183. One ALM does not raise it, and Inagaki's light early in the delay does not either. The
registered share sets those trials aside, so a mouse that stops responding under silencing is not
counted as losing its goal, and the rise is reported beside the share.

Reading. Removing both ALM late in the delay costs 0.30 of the mouse's margin over chance, near
the paper's own 0.35 for the same protocol in more sessions. The interval over mice excludes 0
under either interval. Inagaki's early two sided light costs 0.26, but at 0.2 to 0.3 mW a spot,
where the paper reports median activity at 20 to 60% of baseline, a partial removal by the authors'
own description, and so it is a lower bound. Li's published early two
sided removal costs 0.76 to 0.96 on Chen's control, so the early number here says little about
full early removal. By D-387's kinds, ALM late in the delay is not an input follower on the drive
share. Whether it is a copy or a goal in use waits on its own-choice share, read in phase 3 and 4
of the goal test (`reports/bio/own_choice/2026-12-11_phase4_report.md`).

## The spread between mice, from the read cells (D-389 item 2)

Each mouse's own drive share in a read cell, and its sampling variance from 400 binomial redraws of
its correct counts at its own shares with its responded counts held. Two estimates of the spread
between mice, as a standard deviation of the drive share. The weighted one is DerSimonian and
Laird's, which weights each mouse by its inverse sampling variance. The unweighted one is the
variance of the mice's shares less their mean sampling variance. Both are floored at 0.

| read cell | mice | left out | weighted mean | Cochran's Q, degrees of freedom | spread, weighted | spread, unweighted |
|---|---|---|---|---|---|---|
| late, 000363, both ALM | 14 | SC032, 2 silenced trials responded, no share on one side | 0.263 | 25.6, 13 | 0.168 | 0.388 |
| early, Inagaki, both ALM pooled | 7 | none | 0.268 | 7.4, 6 | 0.090 | 0 |

The two estimates disagree by more than twice in 000363. The unweighted one leans on the mice with
the fewest silenced trials, SC060 with 15 responded and a share of 1.63 and SC048 with 20 and 1.09.
The twins' spread arm takes the larger weighted estimate, 0.168, and a stress arm takes the larger
unweighted one, 0.388. Each twin mouse draws its own drive share once, the planted value plus the
spread times a standard normal, and keeps it in all its sessions.

## The registered test on the reserve, a draft

Nothing below runs before her "score". The reserve's cells and their counts come from bookkeeping
alone (`reports/bio/prediction_split/unseen_trials.json` and the open label fields). Two 000363
mice that are not VGAT-ChR2-EYFP leave every cell (instrument review I11): SC045 with GtACR1 and
SC013 with Sst-Cre and Ai32. SC043, with no opsin, forms a described sham cell (D-389 item 8).
Chen's four tasks fall into two mappings, the standard task with the reversed tactile task, which
keeps the standard mapping (D-162), and the fully reversed task with the reversed contingency task.

For each cell, the mice it shares with a read drive cell (D-264's late score half and D-131's
Inagaki score half) and with the own-choice read of phases 3 and 4, which read the undisturbed
error trials of its sessions (D-389 item 3e).

| cell | label | sessions | mice | silenced trials | control trials | mice also in a read drive cell | mice also in the own-choice read |
|---|---|---|---|---|---|---|---|
| 000363 early, both ALM | full removal | 33 | 8 | 1,137 | 6,988 | 0 | 8 |
| 000363 early, left ALM | lower bound | 34 | 8 | 798 | 7,180 | 0 | 8 |
| 000363 early, right ALM | lower bound | 21 | 6 | 618 | 4,780 | 0 | 6 |
| 000363 late, not scored, both ALM | full removal | 59 | 15 | 1,070 | 13,018 | 13 | 15 |
| 000363 late, not scored, left ALM | lower bound | 66 | 16 | 1,273 | 14,607 | 14 | 16 |
| 000363 late, not scored, right ALM | lower bound | 59 | 15 | 1,067 | 13,018 | 13 | 15 |
| Inagaki, unread score half, both ALM 0.2 mW, fixed delay | lower bound | 19 | 6 | 260 | 5,904 | 2 | 6 |
| Inagaki, unread score half, both ALM 0.3 mW, fixed delay | lower bound | 17 | 6 | 396 | 5,244 | 2 | 6 |
| Chen, standard mapping, both ALM | full removal | 80 | 24 | 4,659 | 24,233 | 0 | 24 |
| Chen, standard mapping, left ALM | lower bound | 80 | 24 | 4,396 | 24,233 | 0 | 24 |
| Chen, standard mapping, right ALM | lower bound | 80 | 24 | 4,894 | 24,233 | 0 | 24 |
| Chen, reversed mappings, both ALM | full removal | 55 | 15 | 3,593 | 18,780 | 0 | 15 |
| Chen, reversed mappings, left ALM | lower bound | 55 | 15 | 3,446 | 18,780 | 0 | 15 |
| Chen, reversed mappings, right ALM | lower bound | 55 | 15 | 3,602 | 18,780 | 0 | 15 |
| SC043 sham, late, both ALM lit | sham | 6 | 1 | 106 | 1,180 | 0 | 1 |
| SC043 sham, late, left ALM lit | sham | 6 | 1 | 101 | 1,180 | 0 | 1 |
| SC043 sham, late, right ALM lit | sham | 6 | 1 | 119 | 1,180 | 0 | 1 |

The control trials for 000363 are the fit half's undisturbed trials, already open, so the score
half's undisturbed trials, M5's declared subset, stay untouched. Chen's control trials are its
undisturbed trials, open under the lock. Every reserve mouse has had its undisturbed error trials
read for the own-choice share, and 13 or 14 of the late 000363 cells' mice and 2 of Inagaki's 6
also sit in a read drive cell, so none of these cells is fresh at the level of the mouse. What stays
unread in each is its silenced outcomes. The 000363 early and late cells share no mouse, and
neither do Chen's two mappings, so each difference below resamples two separate sets of mice.

Predictions, written before any of these silenced outcomes is decoded, each labelled blind or not
blind (D-389 item 3). A prediction is not blind when the paper reports the cell, or when the other
half of the same cell was read here.

| cell | prediction | from | blind |
|---|---|---|---|
| 000363 late, both ALM | 0.30, accepted | the read number above, and the paper's 0.35 | not blind: the paper reports it, and its scored half was read |
| 000363 early, both ALM | two rivals, both written now. Rival A 0.85. Rival B 0.30 | A: full early removal, as in Li 2016. B: the same cost as the late cell under the same light | blind: the paper does not describe the early light |
| Chen, either mapping, both ALM | 0.85, accepted | derived from two papers: Li 2016's silenced performance on Chen 2021's control of 83.9%, 0.76 with two spots a hemisphere and 0.96 with four. Chen used four | blind: Chen reports a significant fall with no number |
| Chen, either mapping, left or right ALM | 0.20, accepted | Chen 2021's own one sided result, 83.9% to 77.3% over 79 sessions of 27 mice, pooled over hemispheres | not blind: the paper reports it |
| Inagaki 0.3 mW and 0.2 mW | 0.30 and 0.20, lower bounds | the read numbers above | not blind: the other half was read, and Extended Data Fig. 7b plots performance against power |
| 000363 late, one ALM | below the late both ALM cell | rule 4, lower bounds | not blind: the scored half was read by site |
| 000363 early, one ALM | below the early both ALM cell | rule 4, lower bounds | blind |
| SC043 sham, late, each site | 0 | no opsin, so the light removes nothing | blind: never read |

The readings. For each full-removal cell, whether the registered interval excludes 0 and whether it
covers the prediction. For 000363's early two sided cell, which rival the interval covers: A alone,
B alone, both, or neither. The lower-bound cells are reported and read only for their ordering
below the full-removal cell of the same epoch and dataset. The SC043 sham is described with its
interval over sessions. The responded-only share is the registered share, and the no-response rate
is reported beside it for control and silenced trials.

The differences (D-389 item 4). Three are reported, each the first cell less the second with its
own t interval: 000363 early both ALM less 000363 late both ALM, Chen standard both ALM less 000363
late both ALM, and Inagaki 0.3 mW less 000363 late both ALM. A difference becomes a registered
reading once it passes its twins: its null gap's false alarm upper end at or below 10% and its
power at the rivals' gap of 0.55 at or above 80%, on the t interval. All three pass, with no spread
between mice and with the weighted spread (below). So 000363's early less late is a registered
reading: rival A predicts a gap of 0.55 and rival B a gap of 0, and the reading is whether the
interval excludes 0 and which gap it covers. The other two pass too, and are registered under the
same rule, Inagaki's as an ordering of a lower bound.

## The twin check, 1,000 twins a cell

`scripts/bio/mouse_drive_twins.py run`, 1,000 twins in each of 128 arms of the cells, 2 rival
arms, 3 sham arms and 24 difference arms, 452 s on 12 December 2026. Each twin draws each
session's control and silenced counts as binomials at a control share of 0.82 (000363), 0.79
(Inagaki) or 0.81 (Chen) with a session spread of 0.06, and a responded share of 0.74 (000363) or
0.95 (Inagaki, and Chen, whose silenced responses are closed so Inagaki's is taken). The silenced
share is set by the drive share. In the arms with no spread, the drive share is the planted value
in every session. In the spread arms, each mouse draws its own drive share once, the planted value
plus the spread times a standard normal, at the weighted spread of 0.168 or the stress spread of
0.388 (D-389 item 2).

False alarm is the share of twins at a planted 0 whose interval excludes 0, with the upper end of
its Wilson interval in brackets, and passes at or below 10%. Coverage is the share whose interval
holds the planted value. Power is the share excluding 0 at a planted value, and passes at 80%.

With no spread between mice, the arms reproduce D-388's numbers exactly, since their seeds are
unchanged:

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

The spread arms, on the registered t interval:

| cell | spread 0.168: false alarm | t coverage, at 0, 0.2, 0.3 | power at 0.2 | power at 0.3 | t width at 0.3 | spread 0.388: false alarm | t coverage, at 0 and 0.3 | power at 0.3 |
|---|---|---|---|---|---|---|---|---|
| 000363 early, both ALM | 0.055 (0.071) pass | 0.945, 0.955, 0.956 | 0.587 | 0.899 | 0.36 | 0.069 (0.086) pass | 0.931, 0.951 | 0.399 |
| 000363 early, left ALM | 0.066 (0.083) pass | 0.934, 0.945, 0.939 | 0.524 | 0.839 | 0.40 | 0.072 (0.090) pass | 0.928, 0.933 | 0.390 |
| 000363 early, right ALM | 0.052 (0.068) pass | 0.948, 0.950, 0.954 | 0.391 | 0.665 | 0.49 | 0.067 (0.084) pass | 0.933, 0.945 | 0.299 |
| 000363 late, both ALM | 0.052 (0.068) pass | 0.948, 0.948, 0.941 | 0.780 | 0.984 | 0.29 | 0.055 (0.071) pass | 0.945, 0.948 | 0.702 |
| 000363 late, left ALM | 0.053 (0.069) pass | 0.947, 0.937, 0.938 | 0.835 | 0.997 | 0.27 | 0.059 (0.075) pass | 0.941, 0.940 | 0.748 |
| 000363 late, right ALM | 0.053 (0.069) pass | 0.947, 0.932, 0.950 | 0.805 | 0.982 | 0.29 | 0.054 (0.070) pass | 0.946, 0.942 | 0.725 |
| Inagaki 0.2 mW | 0.049 (0.064) pass | 0.951, 0.938, 0.940 | 0.239 | 0.463 | 0.65 | 0.071 (0.089) pass | 0.929, 0.932 | 0.239 |
| Inagaki 0.3 mW | 0.055 (0.071) pass | 0.945, 0.934, 0.943 | 0.271 | 0.503 | 0.60 | 0.059 (0.075) pass | 0.941, 0.922 | 0.255 |
| Chen standard, both ALM | 0.068 (0.085) pass | 0.932, 0.944, 0.953 | 0.995 | 1.000 | 0.18 | 0.059 (0.075) pass | 0.941, 0.955 | 0.932 |
| Chen standard, left ALM | 0.046 (0.061) pass | 0.954, 0.947, 0.957 | 0.992 | 1.000 | 0.18 | 0.052 (0.068) pass | 0.948, 0.950 | 0.929 |
| Chen standard, right ALM | 0.058 (0.074) pass | 0.942, 0.920, 0.959 | 0.992 | 1.000 | 0.17 | 0.051 (0.066) pass | 0.949, 0.952 | 0.931 |
| Chen reversed, both ALM | 0.057 (0.073) pass | 0.943, 0.941, 0.938 | 0.910 | 0.999 | 0.23 | 0.089 (0.108) fail | 0.911, 0.934 | 0.713 |
| Chen reversed, left ALM | 0.044 (0.059) pass | 0.956, 0.937, 0.924 | 0.923 | 0.999 | 0.23 | 0.069 (0.086) pass | 0.931, 0.939 | 0.716 |
| Chen reversed, right ALM | 0.069 (0.086) pass | 0.931, 0.948, 0.942 | 0.912 | 0.999 | 0.23 | 0.054 (0.070) pass | 0.946, 0.941 | 0.729 |

Coverage with spread. At the weighted spread, the t interval covers the planted value 0.920 to
0.959 of the time, consistent with 0.95 by its Wilson interval in 36 of 44 arms, and holds its
false alarm in all 14 cells. At the stress spread it covers 0.911 to 0.955, consistent with 0.95 in
18 of 28 arms, and holds its false alarm in 13 of 14, failing in Chen's reversed two sided cell at
0.089 (upper 0.108). The percentile interval over mice covers 0.836 to 0.941 at the weighted spread
and 0.827 to 0.941 at the stress spread, and the interval over sessions falls to 0.747 to 0.884 and
0.612 to 0.767, since it ignores the spread between mice.

The rival arm, 000363's early two sided cell at the weighted spread, planted at each rival:

| planted | covers A only | covers B only | covers both | covers neither |
|---|---|---|---|---|
| rival A, 0.85 | 0.936 | 0 | 0 | 0.064 |
| rival B, 0.30 | 0 | 0.956 | 0 | 0.044 |

The two rivals are never both covered, so the reading tells them apart whenever the interval
covers one, and misses both about 5% of the time, as a 95% interval should.

The sham arms, SC043 at a planted 0 with no spread. With one mouse there is no interval over mice.
The interval over sessions excludes 0 in 0.158 (both ALM lit), 0.139 (left) and 0.142 (right) of
twins, so on its own it fails the false alarm bar, and the sham is described and not read as a
test.

The differences, the first cell planted at 0.3 plus the gap and the second at 0.3, on the t
interval, with the percentile interval's false alarm beside:

| difference | spread | null gap called, t | null, percentile | found at gap 0.15 | 0.3 | 0.55 | t coverage of the gap | passes |
|---|---|---|---|---|---|---|---|---|
| 000363 early less late, both ALM | none | 0.049 (0.064) | 0.082 (0.101) | 0.485 | 0.964 | 1.000 | 0.943 to 0.951 | yes |
| 000363 early less late, both ALM | 0.168 | 0.062 (0.079) | 0.091 (0.110) | 0.266 | 0.736 | 1.000 | 0.938 to 0.948 | yes |
| Chen standard less 000363 late, both ALM | none | 0.053 (0.069) | 0.076 (0.094) | 0.710 | 0.999 | 1.000 | 0.947 to 0.955 | yes |
| Chen standard less 000363 late, both ALM | 0.168 | 0.057 (0.073) | 0.079 (0.097) | 0.440 | 0.921 | 1.000 | 0.940 to 0.948 | yes |
| Inagaki 0.3 mW less 000363 late, both ALM | none | 0.045 (0.060) | 0.099 (0.119) | 0.247 | 0.694 | 0.988 | 0.950 to 0.961 | yes |
| Inagaki 0.3 mW less 000363 late, both ALM | 0.168 | 0.064 (0.081) | 0.124 (0.146) | 0.177 | 0.479 | 0.891 | 0.936 to 0.947 | yes |

What the check says. The t interval holds its false alarm at 4% to 7% in every cell with no spread
and with the weighted spread, and its coverage near 0.95. A spread between mice costs power. At the
weighted spread, 000363's early two sided cell finds 0.3 in 90% of twins and 0.2 in 59%, and its
late two sided cell finds 0.2 in 78%. The rivals for the early cell, 0.85 and 0.30, are told apart
in every twin whose interval covers either. The Inagaki reserve reaches 80% power at no planted
value up to 0.3, at any spread, so a null there is not evidence of a small drive share. Chen's cells
keep their power at the weighted spread. All three differences pass on the t interval, and under the
percentile interval the 000363 and Inagaki differences would not.

## Settled by D-389, and open

Settled: the t interval over mice is the registered interval, the rule changing after the twins and
before any reserve outcome (item 2). The predictions of 0.85 for Chen two sided, 0.20 for Chen one
sided and 0.30 for 000363 late two sided are accepted, and 000363 early two sided has two rivals
(item 3). Each difference has a t interval and its own twins, and the early less late difference in
000363 is a registered reading (item 4). Inagaki's strength is a lower bound confirmed as a partial
removal (item 5). SC043 is a described sham, opened only at "score" (item 8).

Open, for her:

1. The spread arm's value. The weighted spread, 0.168, and the unweighted, 0.388, differ by more
   than twice in 000363. The twins report both. Which one, if either, sets the power stated for
   the registered test.
2. The ruling's text ends inside item 8, after "opened only at "score". One". Whatever followed was
   not received.
3. The sham's reading. Its interval over sessions fails the false alarm bar in the twins, at 14% to
   16%. A t interval over its 6 sessions, or the described reading alone, is hers to choose.
4. Inagaki's paper gives unperturbed performance of 87.0%, and the read control share is 0.788.
   The gap is reported and not explained.

## Code and records

`scripts/bio/mouse_drive.py numbers` read the counts once under D-385, and now takes its datasets
by name. `scripts/bio/mouse_drive.py summary` recomputes every number, the spread between mice
among them, from the per-session counts in the record and opens no data file. Records
`reports/bio/mouse_drive/numbers.json.gz` and `summary.json`, counts per session and nothing per
trial. `scripts/bio/mouse_drive_twins.py run OUT PROCESSED_ROOT map2024 inagaki2019 chen2021`,
records under `reports/bio/mouse_drive/twins/`. Tests `tests/bio/test_mouse_drive.py` and
`tests/bio/test_named_datasets.py`.
