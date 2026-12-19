# The mouse drive share from behaviour alone (Part 1b, D-385, fixed under D-388 to D-391)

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

Finished on 12 December 2026 under the rest of D-389, resent that day (items 8 and 10), and D-390,
with no reserve outcome decoded. SC043 is one mouse, described and not a test (D-389 item 8). Each
cell's power is stated at both spreads between mice, and a cell counts as powered only when it
passes at the larger (D-390 item 1). The sham has no pass or fail (D-390 item 2). The test is a
test on held-out trials, never on held-out animals (D-390 item 6). The score stage is written and
gated, its dry run counted every reserve cell without decoding, and its rehearsal ran the same path
on read trials with a positive and a negative control (D-389 item 10). The dry run found that the
lock decodes only Chen's score half, so Chen's cells now hold their score half alone, and the twins
were run again at those sizes. The Inagaki gap is closed (D-390 item 5).

Fixed again on 12 December 2026 after the threat review of D-389 item 10, with no reserve outcome
decoded: three fresh reviewers found 36 threats, 5 of them critical, set out with what was done
for each in `reports/bio/mouse_drive/threat_audit/2026-12-12_threats.md`. The cells now keep the
read cells' trial rules on the behaviour and the light, less the rule on units recording, the
orderings are read on a paired interval and twinned, the twins are re-centred at the silenced
share's bounds and run the rivals at both spreads, the readings are one way, and the score stage
checks everything the dry run checks before it decodes, wants all three datasets, runs once, and
freezes every file it imports or reads.

Settled and tagged on 12 December 2026 under D-391, with no reserve outcome decoded. Chen's fit
half stays closed (item 1). The rule on units recording stays left out, since the drive share is
read from licks alone, with one check of the control share against the units recorded and a
described line on 000363's 40-unit late sessions (item 2). The spread of 0.388 governs the
difference, so 000363's early less late difference is reported and not registered (item 3).
Unpowered cells are scored, and a miss in one is reported as not informative (item 4). The rival
reading is a registered test, since both its chances pass 80% at 0.388 (item 5). The own-choice
share is closed as a sorting tool, so no state here is labelled by kind (item 6). The protocol is
frozen at the tag `prereg-bio-mouse-drive-v1`.

Superseded and retagged on 12 December 2026 under D-397, before any outcome was decoded. v1, at
the tag `prereg-bio-mouse-drive-v1`, which stays in place, was superseded for three reasons. First,
Chen's raw reader decoded every trial of a session in memory and kept the declared ones, which
D-326 rules out, and now decodes the declared trials alone, with a test that the trials decoded
equal the trials declared, session by session, and that fails on any extra. Second, this protocol
did not quote section 3 of the reserve's record, which D-321 and D-325 require of any protocol that
uses the reserve, and now quotes it in full. Third, the sham cells held SC043's 107 score-half light
trials, which the reserve's record marks for D-259, so the sham is removed and those trials stay
with D-259, D-389 item 8 and D-390 item 2 superseded for this protocol. No other cell, prediction,
interval, twin or reading changes. The dry run and the rehearsal were run again, and the protocol
is frozen at the tag `prereg-bio-mouse-drive-v2`.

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

Intervals. The registered interval is over mice, on Student's t (D-389 item 2): from 1,000 resamples
of whole mice with every session of each mouse drawn, the point plus or minus t on mice less one
degrees of freedom times the spread of the draws, scaled up by the root of mice over mice less one.
Each interval's seed is the first 16 hexadecimal digits of the SHA-256 of a key naming it,
"fly_hold_drive/mouse_drive/" and the cell's name and "m" for a cell, and
"fly_hold_drive/mouse_drive_score/" and the pair's names for a difference or an ordering. The number
20261211 is kept in the record and seeds nothing (threat review S3). The rule changed after the
twins and before any reserve outcome. D-385 registered the 2.5th to 97.5th percentile of the same
draws, the twins of D-388 showed that interval covering 0.84 to 0.93 of the time where 0.95 is owed,
and D-389 put the t interval in its place. No reserve outcome had been read when it changed. The
percentile interval and the interval over sessions are reported beside. Each instructed side's own
drive share is reported with its interval over mice.

A difference between two cells, each resampled over its own mice, has its own t interval (D-389
item 4): each cell's spread of draws scaled up by the root of its mice over its mice less one, the
two variances added, and Welch's degrees of freedom. The three ordering differences join cells
that share no mouse. A one sided cell and its two sided cell share mice, sessions and control
trials, so their ordering is read on a paired interval (threat review S2): each draw takes the mice
of both cells together and reads both cells on it, and the t interval uses the draws' differences
with the mice of both less one degrees of freedom.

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
two sides on responded trials of 19 sessions of 7 mice, a different subset and measure.

The gap, checked from counts already held under D-390 item 5, with no new read. The paper's
sentence sits in its section on the fixed-delay task's photoinhibition ("Since animals made errors
even without perturbation (Performance, 87.0 ± 8.4 %, mean ± s.d.)", preprint v3, page 9), and the
preprint's Methods give that task 20 sessions of 6 animals. (a) Sessions. The drive cell's 19
sessions are D-131's score half: 5 fixed-delay sessions of 2 mice and 14 random-delay sessions of 5
mice. On all 20 fixed-delay sessions, each session's correct share on its undisturbed responded
trials, as the own-choice record keeps it, is 87.2% ± 8.4% over sessions, and D-222 found 87.9% ±
7.7% by its own trial rule. The 5 fixed-delay sessions in the drive cell average 78.7% and the 14
random-delay ones 77.7%. (b) Sides. The mean of the two sides is 0.788 and the share of all
responded trials is 0.788, so the sides do not explain it. (c) Exclusions. Counting no-response and
early-lick trials as errors lowers the share to 0.718, so the exclusions move it the other way.
The sessions close the gap: the paper's number covers the fixed-delay sessions, most of which are
not in the drive cell.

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

## The reserve's record, section 3, quoted in full (D-397 item 2)

Section 3 of `prereg/bio_split_trials_reserve.md`, quoted in full, as D-321 and D-325 require of
any protocol that uses the reserve:

> ### 3. What was computed that included 000363's reserve trials
>
> The audit of 8 December 2026 read the code and the committed records and opened no data file.
> Files and lines are in `src/intention/bio/data/` and `scripts/bio/`.
>
> 1. Labels, events and the split. Every reserve trial's light detection and site label
>    (`map2024.py`, lines 106 to 157), each session's early or late protocol from the median time
>    from every light event to the next go cue (228 to 244), the lock's split by instructed side and
>    site with its halves and the SHA-256 in D-204 (`lock.py`, 200 to 219 and 289 to 301), and each
>    trial's epoch and light timing in the processing pass (`map2024.py`, 408 to 428 and 495 to
>    539).
> 2. Spikes, stored and counted. Every reserve trial's ALM spikes were assigned to it and stored
>    (`read_alm`, 443 to 492), and each session's spike totals went into the spike estimates (247 to
>    300). The units recording each trial come from each unit's first and last trial with a spike
>    over all trials (`format.py`, 429 to 447), recomputed on every read. Through those spans the
>    reserve reaches the 40-unit filter and every fit-half decode, the nuisance tables and D-205,
>    D-206, D-209, D-210, D-258, D-259 and D-261, at the edges of units' spans only. Whether any
>    reserve trial set a span's end cannot be told without the spikes.
> 3. Counts. The nuisance tables' silenced trials removed per session. The data card's sessions,
>    sizes, raw-field and light tables and its figures d1 and d2, the early 2,892 in the card's own
>    tables and all 6,742 in the sections built from the lock build. The split inventory's counts
>    (D-317, D-319). D-291's counts by half and site in `docs/bio/unread_inventory.md`, for which no
>    committed script was found.
> 4. The toy v3 twins. `scripts/bio/run_toy_v3_map.py` (lines 85 to 90) counts silenced trials by
>    site with no test of the half. Up to 1,375 score-half silenced trials of 22 early model-based
>    sessions therefore set the twins' silenced trial numbers in `toy_v3_map_twins.json.gz`, which
>    every later toy stage from D-206 to D-211 used. How many passed the filter is not recorded.
> 5. D-259's SC043 control. Its predicted wrong share, 18.4% (12.8% to 26.4%), is weighted by the
>    counts of SC043's 107 score-half light trials by site and side
>    (`scripts/bio/d259_prediction.py`, 300 to 327), and all 107 are in the reserve. The control's
>    check set that prediction against SC043's fit-half undisturbed rate, 17.7%, and never read
>    these trials' outcomes.
> 6. D-264's scoring path. `scripts/bio/d259_score.py` read outcomes through `lock.listed_outcomes`,
>    which then decoded the instructed side, outcome and early lick of every score-half row of a
>    session (`map2024.unblinded_outcomes`, 618 to 637). That was 12,943 rows in its 46 sessions,
>    and its count tallied the 2,707 it scored. One reserve trial, in
>    sub-456772_ses-20191119T115109, had its outcome decoded in memory, never tallied or written.
>    Since D-326 the lock decodes a protocol's declared rows alone.
> 7. Checks only. `format.check` runs on every write and read and only passes or fails.
>
> No outcome of a reserve trial was tallied or written, and no position was decoded on one.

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

Reading. Removing both ALM late in the delay costs 0.30 of the mouse's margin over chance, near the
paper's own 0.35 for the same protocol in more sessions. The interval over mice excludes 0 under
either interval. Inagaki's early two sided light costs 0.26, but at 0.2 to 0.3 mW a spot, where the
paper reports median activity at 20 to 60% of baseline, a partial removal by the authors' own
description, and so it is a lower bound. Li's published early two sided removal costs 0.76 to 0.96
on Chen's control, so the early number here says little about full early removal. D-387 paired this
number with an own-choice share to sort states into kinds. D-391 item 6 closed that sorting, so this
protocol labels no state by kind.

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

## The registered test on held-out trials

It is a test on held-out trials, never on held-out animals: every reserve mouse also has trials in a
read (D-390 item 6). Nothing below runs before her "score". The reserve's cells and their counts
come from the bookkeeping (`reports/bio/prediction_split/unseen_trials.json`), the lock's halves and
the open label fields, through `scripts/bio/mouse_drive_cells.py`, the one source of both the twins'
sizes and the score stage's declared trials. Two 000363 mice that are not VGAT-ChR2-EYFP leave every
cell (instrument review I11): SC045 with GtACR1 and SC013 with Sst-Cre and Ai32. SC043, with no
opsin, leaves every cell too. Its late sessions formed the sham cells of D-389 item 8, which held
its 107 score-half light trials that the reserve's record marks for D-259 (section 4), so D-397
removed them before any outcome was decoded, D-389 item 8 and D-390 item 2 superseded for this
protocol. Chen's four tasks fall into two mappings, the standard task with the
reversed tactile task, which keeps the standard mapping (D-162), and the fully reversed task with
the reversed contingency task. Chen's cells hold their score half alone: the lock's one exempt
function decodes score-half trials and refuses any other, and Chen's fit half is closed as well,
since no fit ever read a silenced outcome of Chen's. D-391 item 1 keeps the fit half closed.

The trial rule (threat review I7, I8 and R8). Each cell keeps the trial rules of the read cell its
prediction came from, on the behaviour and the light. For 000363, D-264's rule: a go cue, the
standard 1.2 s delay, and the light within 0.05 s of its median onset and time on, the late light's
from D-259 (onset 0.70 s into the delay, on for 0.50 s) and the early light's taken the same way
over the early-light sessions' fit-half silenced trials (onset at the delay's start, on for 0.50 s,
from 2,596 trials). For Inagaki, D-131's rules: E1 to E4, no early lick, a light that ends, and the
2 s delay, less the trials D-131 read. For Chen, D-137's rules CE5 to CE8, the 1.7 s delay, a known
instructed side and a go cue. The read cells' rule that at least 40 units record (decision 5) is
left out (D-391 item 2). It was left out after the twins' first run and before any held-out outcome,
for the reason that the drive share is read from licks alone, and the rule serves the neural
readings. The reserve's sessions are, almost entirely, the ones recorded with few units. With the
rule, Inagaki's 624 unread trials fall to none, 000363's 3,410 late-light trials to 164 and its
2,479 early-light trials to 1,300, while Chen's 11,428 lose 2. Without it, the rule removes 74 of
000363's 2,553 early-light trials for their timing, none of its 3,410 late-light trials, 32 of
Inagaki's 840 trials in the condition beside the 184 that D-131 read, and 1,159 of
Chen's 12,587. The dry run's record holds each count.

For each cell, the mice it shares with a read drive cell (D-264's late score half and D-131's
Inagaki score half) and with the own-choice read of phases 3 and 4, which read the undisturbed
error trials of its sessions (D-389 item 3e). Control trials are the undisturbed trials with a known
instructed side and one of the four outcomes.

| cell | label | sessions | mice | silenced trials | control trials | mice also in a read drive cell | mice also in the own-choice read |
|---|---|---|---|---|---|---|---|
| 000363 early, both ALM | full removal | 33 | 8 | 1,100 | 6,988 | 0 | 8 |
| 000363 early, left ALM | lower bound | 34 | 8 | 774 | 7,180 | 0 | 8 |
| 000363 early, right ALM | lower bound | 21 | 6 | 605 | 4,780 | 0 | 6 |
| 000363 late, not scored, both ALM | full removal | 59 | 15 | 1,070 | 13,018 | 13 | 15 |
| 000363 late, not scored, left ALM | lower bound | 66 | 16 | 1,273 | 14,607 | 14 | 16 |
| 000363 late, not scored, right ALM | lower bound | 59 | 15 | 1,067 | 13,018 | 13 | 15 |
| Inagaki, unread, both ALM 0.2 mW, fixed delay | lower bound | 16 | 5 | 246 | 5,107 | 1 | 5 |
| Inagaki, unread, both ALM 0.3 mW, fixed delay | lower bound | 14 | 5 | 378 | 4,440 | 1 | 5 |
| Chen, standard mapping, both ALM | full removal | 80 | 24 | 2,108 | 21,473 | 0 | 24 |
| Chen, standard mapping, left ALM | lower bound | 80 | 24 | 2,070 | 21,473 | 0 | 24 |
| Chen, standard mapping, right ALM | lower bound | 80 | 24 | 2,229 | 21,473 | 0 | 24 |
| Chen, reversed mappings, both ALM | full removal | 55 | 15 | 1,648 | 16,116 | 0 | 15 |
| Chen, reversed mappings, left ALM | lower bound | 55 | 15 | 1,674 | 16,116 | 0 | 15 |
| Chen, reversed mappings, right ALM | lower bound | 55 | 15 | 1,699 | 16,116 | 0 | 15 |

The control trials for 000363 are the fit half's undisturbed trials, already open, so the score
half's undisturbed trials, M5's declared subset, stay untouched. Chen's control trials are its
undisturbed trials, open under the lock. The control trials take no trial rule, in the reserve as
in the read cells. Every reserve mouse has had its undisturbed error trials read for the own-choice
share, and 13 or 14 of the late 000363 cells' mice and 1 of Inagaki's 5 also sit in a read drive
cell, so none of these cells is fresh at the level of the mouse. What stays unread in each is its
silenced outcomes. The 000363 early and late cells share no mouse, and neither do Chen's two
mappings, so each difference below resamples two separate sets of mice.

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

The readings (threat review R3, R5 to R7, R9, R10 and R12). Each cell's counted readings and their
rules:

| cell | counted readings | rule |
|---|---|---|
| 000363 early, both ALM | above 0, and which rival it covers | above 0: the registered interval lies wholly above 0. Rivals: A alone, B alone, both, or neither |
| 000363 late, both ALM | above 0, and covers 0.30 | as above. Its prediction is not blind |
| Chen standard and Chen reversed, both ALM | above 0, and covers 0.85 | as above. Blind |
| Chen one sided cells | above 0, covers 0.20, and the ordering below its two sided cell | as above, and a violation when the paired interval of the two sided less the one sided lies wholly below 0. Not blind |
| 000363 one sided cells | the ordering below its two sided cell | a violation as above |
| Inagaki 0.2 and 0.3 mW | above 0, and covers its prediction | as above. Not blind. Inagaki has no full-removal cell, so it has no ordering |

The registered reading of a cell is one way (R10): its interval wholly above 0. An interval wholly
below 0, where the light would improve the mouse, is flagged apart and is not a hit. Covering a
prediction is a consistency check, not a test (R5): a wide interval covers more, so the twins'
coverage at the prediction, which gives how often a true prediction is missed, is reported beside
each, and covering a prediction that is not blind is never counted as support. Each reading carries
its cell's powered flag from the twins (R7). Unpowered cells are still scored (D-391 item 4). Each
cell with an above-0 reading gets one verdict: a hit when its interval lies wholly above 0, a miss
when it does not and the twins powered the cell, and a miss that is not informative when they did
not. A hit in an unpowered cell counts, since every cell's false alarm holds at every spread
(below). A miss that is not informative says nothing about the size of the share. At 0.388 the twins
power only Chen's two two sided cells, so a miss anywhere else is reported as not informative.

The rivals (R6, D-391 item 5). For 000363's early two sided cell the interval covers rival A
alone, rival B alone, both, or neither. Both means the cell cannot tell them apart. Neither means
the share is outside both. This cell reading governs the rivals. The chance that the interval
covers the true rival and not the other, from the twins planted at each rival, is 0.940 under A and
0.956 under B at the spread of 0.168, and 0.836 under A and 0.814 under B at 0.388 (the twin check
below). Both chances pass 80% at 0.388, so the rival reading is a registered test. Each chance is
1,000 twins: the Wilson interval of 0.814 is 0.789 to 0.837, so B's passes on its point, as every
power bar here is read. The early less late difference is reported beside the cell with its
interval and counts for neither rival (D-391 item 3).

The primary readings (R9) are the two sided cells' readings above 0 and the rival reading, five in
all, the rival reading registered under D-391 item 5. Every other reading is secondary and
descriptive. No correction for the number of readings is made, and each is read at its own 95%. The
responded-only share is the registered share, and the no-response rate is reported beside it for
control and silenced trials. It is descriptive and voids no reading (R12, D-388 7b).

The differences (D-389 item 4, D-391 item 3). Three ordering differences are reported, each the
first cell less the second with its own t interval and its own 1,000 twins: 000363 early both ALM
less 000363 late both ALM, Chen standard both ALM less 000363 late both ALM, and Inagaki 0.3 mW
less 000363 late both ALM. D-389 item 4 makes the first a registered reading once it passes its
twins, its null gap's false alarm upper end at or below 10% and its power at the rivals' gap of
0.55 at or above 80%, and D-391 item 3 rules that the spread of 0.388 applies. 000363's early less
late passes with no spread and at 0.168 and fails at 0.388, power 0.737, so it is reported with
its interval and is not a registered reading. For it, rival A predicts a gap of 0.55 and rival B a
gap of 0. The other two are reported with their twins' results and are not registered readings
either: Chen standard less 000363 late passes at 0.388, power 0.949, and Inagaki less 000363 late
fails there, power 0.521. The twins draw one mouse's early and late shares independently, with no
shared mouse effect: each cell's twin gives each of its own mice its own draw, and no 000363 mouse
sits in both the early and the late cell.

## The twin check, 1,000 twins an arm

`scripts/bio/mouse_drive_twins.py run`, on 12 December 2026 after the threat review, 992 s: 1,000
twins in each of 174 arms of the cells, 4 rival arms, 3 sham arms, 36 difference arms and 36
ordering arms, on the cells as `scripts/bio/mouse_drive_cells.py` keeps them. Each twin draws each
session's control and silenced counts as binomials at a control share of 0.82 (000363), 0.79
(Inagaki) or 0.81 (Chen) with a session spread of 0.06, held between 0.55 and 0.98, and a
responded share of 0.74 (000363) or 0.95 (Inagaki, and Chen, whose silenced responses are closed
so Inagaki's is taken). The silenced share is set by the drive share. In the arms with no spread,
the drive share is the planted value in every session. In the spread arms, each mouse draws its own
drive share once, the planted value plus the spread times a standard normal, at the weighted spread
of 0.168 or the unweighted spread of 0.388 (D-389 item 2), and both spreads take the planted values
0, 0.1, 0.2 and 0.3 and each cell's predictions (D-390 item 1). Each mouse's draw is re-centred so
that, once the silenced share is held between 0 and 1, the drive share the twins carry still
averages the planted value (threat review S4). The twins' mean point at a planted 0 now runs from
-0.009 to 0.012 at every spread, where before the fix it reached about 0.025 at 0.388.

False alarm is the share of twins at a planted 0 whose interval lies wholly above 0, the registered
one-way reading, with the upper end of its Wilson interval in brackets, and passes at or below 10%.
Power is the share wholly above 0 at a planted value, and passes at 80%. Coverage is the share whose
interval holds the planted value. Powered means the power to find a share above 0, not the power to
tell a prediction from a nearby value (threat review S6).

With no spread between mice, on the registered t interval:

| cell | false alarm | power at 0.1 | at 0.2 | at 0.3 | coverage over planted values | width |
|---|---|---|---|---|---|---|
| 000363 early, both ALM | 0.019 (0.029) | 0.441 | 0.916 | 0.999 | 0.945 to 0.959 | 0.22 |
| 000363 early, left ALM | 0.023 (0.034) | 0.347 | 0.839 | 0.990 | 0.944 to 0.954 | 0.25 |
| 000363 early, right ALM | 0.021 (0.032) | 0.226 | 0.656 | 0.926 | 0.951 to 0.959 | 0.31 |
| 000363 late, both ALM | 0.030 (0.043) | 0.495 | 0.970 | 1.000 | 0.939 to 0.950 | 0.19 |
| 000363 late, left ALM | 0.020 (0.031) | 0.589 | 0.983 | 1.000 | 0.940 to 0.957 | 0.17 |
| 000363 late, right ALM | 0.023 (0.034) | 0.490 | 0.975 | 0.999 | 0.941 to 0.963 | 0.19 |
| Inagaki 0.2 mW | 0.024 (0.035) | 0.096 | 0.322 | 0.527 | 0.945 to 0.968 | 0.51 |
| Inagaki 0.3 mW | 0.016 (0.026) | 0.148 | 0.385 | 0.716 | 0.956 to 0.965 | 0.44 |
| Chen standard, both ALM | 0.021 (0.032) | 0.860 | 1.000 | 1.000 | 0.947 to 0.955 | 0.12 |
| Chen standard, left ALM | 0.017 (0.027) | 0.860 | 1.000 | 1.000 | 0.944 to 0.958 | 0.12 |
| Chen standard, right ALM | 0.026 (0.038) | 0.889 | 1.000 | 1.000 | 0.940 to 0.954 | 0.12 |
| Chen reversed, both ALM | 0.029 (0.041) | 0.762 | 0.999 | 1.000 | 0.929 to 0.948 | 0.14 |
| Chen reversed, left ALM | 0.022 (0.033) | 0.769 | 0.999 | 1.000 | 0.940 to 0.960 | 0.14 |
| Chen reversed, right ALM | 0.024 (0.035) | 0.741 | 0.998 | 1.000 | 0.944 to 0.952 | 0.14 |

The power of every cell at both spreads (D-390 item 1). A cell counts as powered only when it
passes at 0.388: its false alarm upper end at or below 10% and its power at least 80% at each of
its predictions. 000363's one sided cells predict only an ordering below the two sided cell, so
they have no number to power. Coverage at a prediction gives how often a true prediction would be
missed, the reading of covering it being a consistency check (threat review R5 and S7).

At the weighted spread, 0.168:

| cell | prediction | false alarm | power at 0.1 | at 0.2 | at 0.3 | power at its prediction | coverage at its prediction | coverage over planted values | passes |
|---|---|---|---|---|---|---|---|---|---|
| 000363 early, both ALM | 0.85, 0.30 | 0.024 (0.035) | 0.223 | 0.580 | 0.892 | 1.000 at 0.85, 0.892 at 0.30 | 0.940, 0.956 | 0.940 to 0.956 | yes |
| 000363 early, left ALM | below the two sided cell | 0.024 (0.035) | 0.148 | 0.520 | 0.829 | no number | no number | 0.939 to 0.953 | no number to power |
| 000363 early, right ALM | below the two sided cell | 0.019 (0.029) | 0.111 | 0.392 | 0.668 | no number | no number | 0.943 to 0.962 | no number to power |
| 000363 late, both ALM | 0.30 | 0.020 (0.031) | 0.292 | 0.782 | 0.984 | 0.984 at 0.30 | 0.941 | 0.941 to 0.950 | yes |
| 000363 late, left ALM | below the two sided cell | 0.016 (0.026) | 0.327 | 0.836 | 0.997 | no number | no number | 0.937 to 0.946 | no number to power |
| 000363 late, right ALM | below the two sided cell | 0.021 (0.032) | 0.261 | 0.806 | 0.982 | no number | no number | 0.934 to 0.950 | no number to power |
| Inagaki 0.2 mW | 0.20 | 0.017 (0.027) | 0.078 | 0.217 | 0.386 | 0.217 at 0.20 | 0.955 | 0.935 to 0.955 | no |
| Inagaki 0.3 mW | 0.30 | 0.019 (0.029) | 0.088 | 0.256 | 0.495 | 0.495 at 0.30 | 0.945 | 0.939 to 0.958 | no |
| Chen standard, both ALM | 0.85 | 0.019 (0.029) | 0.513 | 0.977 | 1.000 | 1.000 at 0.85 | 0.949 | 0.938 to 0.956 | yes |
| Chen standard, left ALM | 0.20 | 0.023 (0.034) | 0.500 | 0.977 | 1.000 | 0.977 at 0.20 | 0.936 | 0.936 to 0.960 | yes |
| Chen standard, right ALM | 0.20 | 0.024 (0.035) | 0.535 | 0.977 | 1.000 | 0.977 at 0.20 | 0.955 | 0.939 to 0.955 | yes |
| Chen reversed, both ALM | 0.85 | 0.027 (0.039) | 0.360 | 0.861 | 0.997 | 1.000 at 0.85 | 0.942 | 0.926 to 0.948 | yes |
| Chen reversed, left ALM | 0.20 | 0.024 (0.035) | 0.360 | 0.855 | 0.993 | 0.855 at 0.20 | 0.923 | 0.923 to 0.944 | yes |
| Chen reversed, right ALM | 0.20 | 0.020 (0.031) | 0.360 | 0.884 | 0.994 | 0.884 at 0.20 | 0.944 | 0.930 to 0.947 | yes |

At the unweighted spread, 0.388:

| cell | prediction | false alarm | power at 0.1 | at 0.2 | at 0.3 | power at its prediction | coverage at its prediction | coverage over planted values | passes |
|---|---|---|---|---|---|---|---|---|---|
| 000363 early, both ALM | 0.85, 0.30 | 0.029 (0.041) | 0.067 | 0.220 | 0.382 | 0.997 at 0.85, 0.382 at 0.30 | 0.955, 0.944 | 0.933 to 0.955 | no |
| 000363 early, left ALM | below the two sided cell | 0.019 (0.029) | 0.081 | 0.180 | 0.376 | no number | no number | 0.925 to 0.946 | no number to power |
| 000363 early, right ALM | below the two sided cell | 0.024 (0.035) | 0.053 | 0.144 | 0.291 | no number | no number | 0.937 to 0.954 | no number to power |
| 000363 late, both ALM | 0.30 | 0.023 (0.034) | 0.128 | 0.393 | 0.691 | 0.691 at 0.30 | 0.951 | 0.925 to 0.951 | no |
| 000363 late, left ALM | below the two sided cell | 0.021 (0.032) | 0.146 | 0.387 | 0.733 | no number | no number | 0.933 to 0.949 | no number to power |
| 000363 late, right ALM | below the two sided cell | 0.019 (0.029) | 0.121 | 0.367 | 0.707 | no number | no number | 0.931 to 0.948 | no number to power |
| Inagaki 0.2 mW | 0.20 | 0.018 (0.028) | 0.053 | 0.107 | 0.172 | 0.107 at 0.20 | 0.925 | 0.925 to 0.945 | no |
| Inagaki 0.3 mW | 0.30 | 0.019 (0.029) | 0.066 | 0.126 | 0.218 | 0.218 at 0.30 | 0.937 | 0.937 to 0.943 | no |
| Chen standard, both ALM | 0.85 | 0.019 (0.029) | 0.194 | 0.589 | 0.895 | 1.000 at 0.85 | 0.932 | 0.932 to 0.957 | yes |
| Chen standard, left ALM | 0.20 | 0.020 (0.031) | 0.205 | 0.627 | 0.910 | 0.627 at 0.20 | 0.951 | 0.941 to 0.951 | no |
| Chen standard, right ALM | 0.20 | 0.021 (0.032) | 0.211 | 0.624 | 0.916 | 0.624 at 0.20 | 0.940 | 0.940 to 0.957 | no |
| Chen reversed, both ALM | 0.85 | 0.021 (0.032) | 0.137 | 0.374 | 0.706 | 1.000 at 0.85 | 0.940 | 0.930 to 0.950 | yes |
| Chen reversed, left ALM | 0.20 | 0.023 (0.034) | 0.150 | 0.367 | 0.686 | 0.367 at 0.20 | 0.939 | 0.928 to 0.943 | no |
| Chen reversed, right ALM | 0.20 | 0.031 (0.044) | 0.133 | 0.375 | 0.702 | 0.375 at 0.20 | 0.941 | 0.927 to 0.941 | no |

Powered at 0.388: Chen's standard two sided cell and Chen's reversed two sided cell, each at its
prediction of 0.85. 000363's early two sided cell reaches 0.997 at rival A and 0.382 at rival B,
and 000363's late two sided cell 0.691 at its prediction. Chen's one sided cells reach 0.37 to
0.63 at 0.20, and Inagaki's 0.11 and 0.22. Every false alarm passes at every spread, from 0.016 to
0.031 with upper ends at most 0.044. Coverage of the t interval over all planted values runs 0.923
to 0.962 at 0.168, consistent with 0.95 in 51 of 59 arms, and 0.925 to 0.957 at 0.388, consistent
in 40 of 59. At 0.388 the t interval holds 0.925 at worst, so a true value is missed up to 7.5% of
the time.

The rivals, 000363's early two sided cell planted at each rival (threat review S5):

| spread | planted | covers A alone | covers B alone | covers both | covers neither | width |
|---|---|---|---|---|---|---|
| 0.168 | rival A, 0.85 | 0.940 | 0 | 0 | 0.060 | 0.38 |
| 0.168 | rival B, 0.30 | 0 | 0.956 | 0 | 0.044 | 0.37 |
| 0.388 | rival A, 0.85 | 0.836 | 0.010 | 0.119 | 0.035 | 0.69 |
| 0.388 | rival B, 0.30 | 0.009 | 0.814 | 0.130 | 0.047 | 0.69 |

At 0.388 the interval is wider than the 0.55 between the rivals in about one twin in eight, and
then covers both. It names the wrong rival alone about 1% of the time. The chance of covering the
true rival alone is 0.836 (0.812 to 0.858) under A and 0.814 (0.789 to 0.837) under B at 0.388,
both at or above 80%, so the rival reading is a registered test (D-391 item 5).

The orderings, each one sided cell against its two sided cell on the paired interval (threat review
S2). A violation is the paired interval of the two sided less the one sided wholly below 0, and its
false alarm is read with both planted alike at the two sided cell's lowest prediction. Chen's one
sided cells have a number, so the share found wholly below is read at the predictions' gap too:

| ordering | planted, two sided and one sided | spread | violation called | found below |
|---|---|---|---|---|
| 000363 early, both ALM less left ALM | 0.30 and 0.30 | none | 0.023 (0.034) | 0.030 |
| 000363 early, both ALM less left ALM | 0.30 and 0.30 | 0.168 | 0.023 (0.034) | 0.028 |
| 000363 early, both ALM less left ALM | 0.30 and 0.30 | 0.388 | 0.040 (0.054) | 0.031 |
| 000363 early, both ALM less right ALM | 0.30 and 0.30 | none | 0.023 (0.034) | 0.021 |
| 000363 early, both ALM less right ALM | 0.30 and 0.30 | 0.168 | 0.023 (0.034) | 0.030 |
| 000363 early, both ALM less right ALM | 0.30 and 0.30 | 0.388 | 0.027 (0.039) | 0.031 |
| 000363 late, both ALM less left ALM | 0.30 and 0.30 | none | 0.022 (0.033) | 0.029 |
| 000363 late, both ALM less left ALM | 0.30 and 0.30 | 0.168 | 0.037 (0.051) | 0.028 |
| 000363 late, both ALM less left ALM | 0.30 and 0.30 | 0.388 | 0.030 (0.043) | 0.022 |
| 000363 late, both ALM less right ALM | 0.30 and 0.30 | none | 0.021 (0.032) | 0.027 |
| 000363 late, both ALM less right ALM | 0.30 and 0.30 | 0.168 | 0.034 (0.047) | 0.024 |
| 000363 late, both ALM less right ALM | 0.30 and 0.30 | 0.388 | 0.022 (0.033) | 0.028 |
| Chen standard, both ALM less left ALM | 0.85 and 0.85 | none | 0.017 (0.027) | 0.032 |
| Chen standard, both ALM less left ALM | 0.85 and 0.20 | none | 0.000 (0.004) | 1.000 |
| Chen standard, both ALM less left ALM | 0.85 and 0.85 | 0.168 | 0.026 (0.038) | 0.035 |
| Chen standard, both ALM less left ALM | 0.85 and 0.20 | 0.168 | 0.000 (0.004) | 1.000 |
| Chen standard, both ALM less left ALM | 0.85 and 0.85 | 0.388 | 0.020 (0.031) | 0.031 |
| Chen standard, both ALM less left ALM | 0.85 and 0.20 | 0.388 | 0.000 (0.004) | 0.996 |
| Chen standard, both ALM less right ALM | 0.85 and 0.85 | none | 0.022 (0.033) | 0.031 |
| Chen standard, both ALM less right ALM | 0.85 and 0.20 | none | 0.000 (0.004) | 1.000 |
| Chen standard, both ALM less right ALM | 0.85 and 0.85 | 0.168 | 0.035 (0.048) | 0.022 |
| Chen standard, both ALM less right ALM | 0.85 and 0.20 | 0.168 | 0.000 (0.004) | 1.000 |
| Chen standard, both ALM less right ALM | 0.85 and 0.85 | 0.388 | 0.032 (0.045) | 0.025 |
| Chen standard, both ALM less right ALM | 0.85 and 0.20 | 0.388 | 0.000 (0.004) | 1.000 |
| Chen reversed, both ALM less left ALM | 0.85 and 0.85 | none | 0.017 (0.027) | 0.018 |
| Chen reversed, both ALM less left ALM | 0.85 and 0.20 | none | 0.000 (0.004) | 1.000 |
| Chen reversed, both ALM less left ALM | 0.85 and 0.85 | 0.168 | 0.027 (0.039) | 0.024 |
| Chen reversed, both ALM less left ALM | 0.85 and 0.20 | 0.168 | 0.000 (0.004) | 1.000 |
| Chen reversed, both ALM less left ALM | 0.85 and 0.85 | 0.388 | 0.036 (0.049) | 0.024 |
| Chen reversed, both ALM less left ALM | 0.85 and 0.20 | 0.388 | 0.000 (0.004) | 0.951 |
| Chen reversed, both ALM less right ALM | 0.85 and 0.85 | none | 0.029 (0.041) | 0.015 |
| Chen reversed, both ALM less right ALM | 0.85 and 0.20 | none | 0.000 (0.004) | 1.000 |
| Chen reversed, both ALM less right ALM | 0.85 and 0.85 | 0.168 | 0.034 (0.047) | 0.031 |
| Chen reversed, both ALM less right ALM | 0.85 and 0.20 | 0.168 | 0.000 (0.004) | 1.000 |
| Chen reversed, both ALM less right ALM | 0.85 and 0.85 | 0.388 | 0.045 (0.060) | 0.032 |
| Chen reversed, both ALM less right ALM | 0.85 and 0.20 | 0.388 | 0.000 (0.004) | 0.947 |

Every ordering's false alarm passes, from 0.017 to 0.045 with upper ends at most 0.060, and Chen's
are found below at the predictions' gap of 0.65 in 0.947 to 1.000 of twins.

The sham arms, SC043 at a planted 0 with no spread, were run with the rest and stay in the twins'
record. D-397 removed the sham cells, so these arms read nothing here.

The differences, the first cell planted at 0.3 plus the gap and the second at 0.3, on the t
interval, found meaning an interval that excludes 0, at no spread and at both spreads:

| difference | spread | null gap called | found at gap 0.15 | 0.3 | 0.55 | t coverage of the gap | passes |
|---|---|---|---|---|---|---|---|
| 000363 early less late, both ALM | none | 0.044 (0.059) | 0.480 | 0.964 | 1.000 | 0.941 to 0.956 | yes |
| 000363 early less late, both ALM | 0.168 | 0.061 (0.078) | 0.276 | 0.722 | 1.000 | 0.939 to 0.950 | yes |
| 000363 early less late, both ALM | 0.388 | 0.045 (0.060) | 0.112 | 0.326 | 0.737 | 0.939 to 0.955 | no |
| Chen standard less 000363 late, both ALM | none | 0.046 (0.061) | 0.653 | 0.997 | 1.000 | 0.944 to 0.954 | yes |
| Chen standard less 000363 late, both ALM | 0.168 | 0.065 (0.082) | 0.421 | 0.924 | 1.000 | 0.935 to 0.948 | yes |
| Chen standard less 000363 late, both ALM | 0.388 | 0.056 (0.072) | 0.169 | 0.498 | 0.949 | 0.942 to 0.952 | yes |
| Inagaki 0.3 mW less 000363 late, both ALM | none | 0.051 (0.066) | 0.214 | 0.640 | 0.973 | 0.949 to 0.955 | yes |
| Inagaki 0.3 mW less 000363 late, both ALM | 0.168 | 0.056 (0.072) | 0.156 | 0.476 | 0.872 | 0.937 to 0.953 | yes |
| Inagaki 0.3 mW less 000363 late, both ALM | 0.388 | 0.069 (0.086) | 0.116 | 0.218 | 0.521 | 0.931 to 0.939 | no |

Under D-391 item 3 the spread of 0.388 applies. 000363's early less late difference, the one
D-389 item 4 would register, fails there and is reported with its interval, not registered. Chen
standard less 000363 late passes at 0.388 and Inagaki less 000363 late does not. D-389 registers
neither, so both are reported.

What the twins leave out (threat review S8 to S10). The control share varies by session and not by
mouse, and is held at or above 0.55, so no twin mouse stands near chance, where the share is least
steady. The two instructed sides split each session's trials evenly and carry the same drive
share, where real one sided cells can differ by side. Control and silenced trials share one
responded share. The spread between mice counts the spread between a mouse's sessions as spread
between mice, which makes 0.388 larger than it is and so errs toward too little power. Inagaki's
unweighted spread falls to 0, since its sampling variance exceeds its observed variance, and Chen
borrows 000363's spread. The negative control below has no spread between mice, and its 200 draws
redraw one data set, so its false alarm holds for these data, not for data at large.

## The score stage, its dry run and its rehearsal (D-389 item 10)

`scripts/bio/mouse_drive_score.py` is the registered test's one path to the reserve. It has three
stages. The score stage decodes each reserve session's declared score-half silenced trials through
the lock's one exempt function, `heldout.score_held_out`, counts them by cell, instructed side and
outcome, and reads every registered reading above from those counts and the open control counts.
It keeps counts per session and nothing per trial. It decodes only when all of these hold (threat
review R2 and I1 to I6): the token `--on-her-word score` is given after her "score", all three
datasets are named, no score record exists yet, the tag `prereg-bio-mouse-drive-v2` exists, the
script runs from this repository, every repository module the score path imports and every file
and record it reads is in the tag and unchanged since, nothing untracked sits in the repository,
and every check the dry run makes passes on the cells it is about to decode. The score record
holds the tag's commit, the checks and the frozen files beside the readings. Each cell's reading
carries its verdict under D-391 item 4, hit, miss, or miss not informative, and the rival reading
carries its chances and its registered flag under item 5, both taken from the twins' record. Beside
the readings the score record holds D-391 item 2's two additions. The units check sets the control
share in 40-unit sessions against the sessions with fewer, in each group, from open control
outcomes alone, each with a t interval over sessions and the difference with a Welch t interval
over sessions, since a mouse can have sessions on both sides. A 40-unit session is one whose median
trial records at least 40 units. The sessions are nearly all or none on units, so the median splits
them cleanly. The described line reads 000363's late both-ALM cell again on its 40-unit sessions
alone, as every cell is read, with no pass or fail. Chen's raw files must
sit under `data/raw/chen2021` where it runs.

The dry run, last run on 12 December 2026 under D-397, built every cell through
`scripts/bio/mouse_drive_cells.py` and decoded nothing. Its record is
`reports/bio/mouse_drive/score_stage/dry_run.json`.

| check | result |
|---|---|
| the cells against the twins' record, session by session | all 14 equal |
| 000363's sessions against the bookkeeping | 107 of 107 |
| declared trials that are not silenced | 0 |
| declared Inagaki trials that D-131 read | 0 |
| Chen's raw files against the manifest, each session file and its metadata file | 270 of 270 |
| the frozen check | fails, since the tag does not exist yet, so the score stage would refuse |

By group, before and after the trial rule, and with the units rule's count beside:

| group | silenced score-half trials | removed as read by D-131 | removed by the rule | kept | kept with under 40 units |
|---|---|---|---|---|---|
| 000363 early light | 2,553 | 0 | 74 | 2,479 | 1,179 |
| 000363 late light, not scored | 3,410 | 0 | 0 | 3,410 | 3,246 |
| Inagaki | 840 | 184 | 32 | 624 | 624 |
| Chen | 12,587 | 0 | 1,159 | 11,428 | 2 |

Chen's fit half holds 12,003 more silenced trials, closed. The dry run's first pass in this working
copy refused Chen's raw files, which were only in the main checkout. The check now verifies each
session file with its metadata file, the pair the decode verifies, the working copy links the raw
folder as it links the processed one, and the second pass verified all 270.

The units check of D-391 item 2, from open control outcomes, the share with its t interval over
sessions:

| group | 40 units or more: sessions, mice | control share | fewer than 40: sessions, mice | control share | 40 or more less fewer |
|---|---|---|---|---|---|
| 000363 early light | 22, 7 | 0.810 (0.772 to 0.849) | 19, 7 | 0.843 (0.810 to 0.876) | -0.033 (-0.082 to 0.017) |
| 000363 late light, not scored | 3, 2 | 0.824 (0.704 to 0.943) | 63, 16 | 0.831 (0.803 to 0.859) | -0.007 (-0.103 to 0.089) |
| Inagaki | 5, 2 | 0.789 (0.751 to 0.827) | 15, 5 | 0.900 (0.854 to 0.945) | -0.111 (-0.164 to -0.058) |
| Chen | 135, 39 | 0.813 (0.799 to 0.827) | 0, 0 | none | none |

In 000363 the control share does not differ with the units recorded, and Chen's reserve has no
session with fewer than 40. In Inagaki it does: the sessions with fewer units, which hold the
reserve, stand at 0.900 against 0.789 in the 40-unit sessions, and the difference's interval
excludes 0. The twins took Inagaki's control share as 0.79 from the read sessions, which are
40-unit sessions, so Inagaki's reserve stands further above chance than its twins did, which other
things equal narrows its interval. Inagaki's cells are lower bounds and unpowered at 0.388 either
way. Its 5 sessions with a median of 40 units or more hold no declared silenced trial that records
40 units: the median counts every trial of the session. The described line will read 000363's late
both-ALM cell on 3 sessions of 2 mice, 58 silenced trials.
The rehearsal, last run on 12 December 2026, 160 s, ran the same path end to end on read trials
only: D-264's late score half in 000363 at D-264's own rows, and D-131's Inagaki score half at
D-131's own rows, decoded again through the same exempt function. Chen's silenced outcomes have
never been read, so Chen's path is rehearsed by the dry run alone. It ran four times, the last
under D-397, with the same result for every earlier number. Its record is
`reports/bio/mouse_drive/score_stage/rehearsal.json`.

| check | what it asks | result |
|---|---|---|
| against the records | the decoded counts equal the kept records of D-264 and D-131, session by session | 174 sessions equal, 0 differing |
| determinism | two runs of every reading give the same numbers | same |
| positive control | each read cell, where the light is known to cost licks, gives an interval wholly above 0 | 000363 late both ALM 0.302 (0.147 to 0.456), Inagaki 0.3 mW 0.289 (0.146 to 0.432), both above 0 |
| negative control, once | each session's silenced counts replaced by an equal draw of its own control trials gives a share near 0 | 000363 late both ALM -0.023 (-0.090 to 0.043), Inagaki 0.3 mW 0.037 (-0.143 to 0.216) |
| negative control, 200 draws | the share of draws wholly above 0 has a Wilson upper end at or under 10% | 000363 late both ALM 0.000 (upper 0.019) pass, Inagaki 0.3 mW 0.020 (upper 0.050) pass |
| refusal without the token | the score stage refuses | refused |
| refusal with one dataset | the score stage refuses | refused |
| refusal before the tag | the score stage refuses while the frozen check fails | the tag does not exist yet, so the check fails and the stage would refuse |
| verdicts (D-391 item 4) | each cell with an above-0 reading gets hit, miss, or miss not informative | Inagaki 0.2 mW miss, not informative, every other such cell a hit, the one sided late cells read for their ordering |
| rival flag (D-391 item 5) | the chances and the registered flag come from the twins' record | 0.836 and 0.814 at 0.388, registered |
| described 40-unit line (D-391 item 2) | it reads the late two sided cell on its 40-unit sessions | run on a negative-control draw, not on read silenced trials: 0.039 (-0.052 to 0.129), 45 sessions of 15 mice, since every D-264 session records 40 units |

The readings ran on stand-ins. 000363's early two sided cell was played by the read Inagaki 0.3 mW
cell, which runs the rival reading (it covered rival B only) and the early less late difference
(-0.013, -0.195 to 0.170, covering 0 and so the gap of rival B). The orderings ran on the read late
cells on the paired interval over their 15 mice: both ALM less left ALM 0.108 (-0.119 to 0.334) and
both less right 0.160 (-0.067 to 0.387), neither a violation. These are checks of the path, not
results.

## Settled by D-389, D-390 and D-391

Settled by D-389: the t interval over mice is the registered interval, the rule changing after the
twins and before any reserve outcome (item 2). The predictions of 0.85 for Chen two sided, 0.20 for
Chen one sided and 0.30 for 000363 late two sided are accepted, and 000363 early two sided has two
rivals (item 3). Each ordering difference has a t interval and its own twins, and 000363's early
less late difference becomes a registered reading once it passes them (item 4). Inagaki's strength
is a lower bound confirmed as a partial removal (item 5). SC043 was a described sham, one mouse and
not a test (item 8), superseded for this protocol by D-397, which removed the sham.

Settled by D-390: every cell's power is stated at both spreads, and a cell is powered only when it
passes at 0.388 (item 1). The sham was to be described beside the test with no pass or fail, and
flagged as a caveat when above any lower-bound cell (item 2), superseded for this protocol by D-397.
The test is on held-out trials, never held-out animals (item 6). The check item 5 asked for finds
that the sessions close the Inagaki gap (above).

Settled by D-391, before the tag: Chen's fit half stays closed and Chen's cells hold the held-out
half alone (item 1). The rule on units recording stays left out, chosen after the twins' first run
and before any held-out outcome, since the drive share is read from licks alone, with the units
check and the described 40-unit line of the score stage (item 2). The spread of 0.388 applies to
the difference, and 000363's early less late difference is reported with its interval, not
registered (item 3). Unpowered cells are scored, a hit is an interval wholly above 0, and a miss in
an unpowered cell is reported as not informative (item 4). The rival reading is a registered test,
both its chances passing 80% at 0.388 (item 5). No state is labelled by kind (item 6). Nothing is
left open in this protocol. Nothing is scored before her word "score".

## Code and records

`scripts/bio/mouse_drive.py numbers` read the counts once under D-385, and now takes its datasets
by name. `scripts/bio/mouse_drive.py summary` recomputes every number, the spread between mice
among them, from the per-session counts in the record and opens no data file. Records
`reports/bio/mouse_drive/numbers.json.gz` and `summary.json`, counts per session and nothing per
trial. `scripts/bio/mouse_drive_cells.py` builds the reserve's cells from the bookkeeping, the
lock's halves and the open label fields, and is the one source of both the twins' sizes and the
score stage's declared trials. `scripts/bio/mouse_drive_twins.py run OUT PROCESSED_ROOT map2024
inagaki2019 chen2021`, records under `reports/bio/mouse_drive/twins/`.
`scripts/bio/mouse_drive_score.py dry-run`, `rehearse` and `score`, each with `OUT PROCESSED_ROOT`
and the datasets, the score stage with all three and `--on-her-word score` at the end, records
under `reports/bio/mouse_drive/score_stage/`. The three reviewers' threats and what was done for
each are in `reports/bio/mouse_drive/threat_audit/2026-12-12_threats.md`. Tests
`tests/bio/test_mouse_drive.py` and `tests/bio/test_named_datasets.py`, and for Chen's reader
`tests/bio/test_chen_declared_rows.py` (D-397 item 1).
