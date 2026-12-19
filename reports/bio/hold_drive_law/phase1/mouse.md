# Phase 1, the mouse datasets, from documents and metadata only

Written by a reviewer with fresh context on 11 December 2026 under D-377 phase 1. The reviewer
read markdown, text, yaml and plain json under the worktree, the ledger, the prereg lists, and the
documentation files shipped inside the data root (two docx format notes, read as text, and one
txt). The data root was listed with ls and find only. No .mat, .nwb, .h5, .npz, .pkl, .csv or
.json.gz was opened, no checksum run and no Python run on any data file. The two PDFs in the data
root (chen2021/Data_description.pdf and li2016's crcns_alm-3_FAQ.pdf) were not rendered and nothing
here comes from them. Guo 2017's 17 reserve mice, anm00322807's seven sessions, Daie's st24 and
st42 and the 000363 unseen-trials reserve were not touched beyond their names and counts in the
committed lists.

The two numbers and what each needs, as D-376 fixes them. Hold share needs, on one recorded state
in the delay, a conflicting input of the same strength as the original sample input, with the
original input's effect on the same state as the denominator. Drive share needs a removal or
replacement of that state in the delay plus the lick outcome, with a bilateral removal counting as
one the system cannot repair and a unilateral ALM removal giving only a lower bound. Early and late
delay are kept apart throughout. The axis that reads the state must be fitted on trials used for
neither number, which the fit half and score half of each lock give where a lock exists.

## Summary

No held mouse dataset contains both a conflicting input and a removal on the same state.
Finkelstein 2021 is the only dataset with a conflicting input through the task's own channel (a
second vS1 pulse at the instruction's power, early and late delay), and it has no removal. Inagaki
2019, Li 2016, Chen 2021 and DANDI 000363 have removals (ALM photoinhibition, bilateral and
unilateral) and no conflicting input. 000363 is the only one with a late-delay bilateral removal in
volume. Daie 2021 has a direct photostimulation push of eight neurons and nothing else. Guo 2017
has unilateral whole-delay removals of thalamus or ALM with the other area recorded, and is closed.
Gao 2018 is not held. So the hold share can be measured on Finkelstein's three states only, and the
drive share on the ALM states of Inagaki (early), Li (early, and a left-only middle), Chen (early)
and 000363 (early and late), with the unilateral conditions as lower bounds.

## 1. Inagaki 2019

Sources: `reports/data_cards/inagaki2019.md`, `reports/data_cards/cross_dataset.md`, the authors'
format note `SiliconProbeDataStructure.docx` in the data root, `docs/bio/unread_inventory.md`,
`prereg/bio_phase1.md`, `docs/bio/2026-12-08_d320_split_lists.md`, `data/registry.yaml`.

Held: 60 files, 717 MB, FixedDelayTask (20 sessions) and RandomDelayTask withPerturbation (23) and
withoutPerturbation (11), plus SI tables, the docx and two example .m files. Licence CC BY 4.0.
WholeCellData not fetched.

Recorded states: one silicon probe in ALM per session, 54 sessions, 15 mice, 2,062 units. The files
do not state the hemisphere (card, T-I13). Median units recording a trial 37.5 over sessions, and
23 sessions reach decision 5's 40 units. Behavioural channels: the instructed side in the trial
type, the outcome label (CR, CL, IR, IL, NR, NL and the four early-lick classes), First_lick time,
and the stimulation code. The actual lick side is not stored as a field (card, T-I22), though the
outcome label gives it on correct and incorrect trials.

Task and goal sentence: the docx defines trial types as "r_n (right lick no stim trials), l_n (left
lick no stim trials)" and outcomes as "IR: Incorrect R trials (i.e. lick left for right trial)". It
does not state what the sample stimulus was. The card infers a sound from the behaviour file names
and marks it an inference. No verbatim sentence mapping stimulus to lick side exists in the
repository's documents for this dataset. The delay is 2 s in the fixed-delay files and 0.3 to 5 s in
the random-delay files.

Conflicting inputs in the delay: none. Every light trial is photoinhibition. The withoutPerturbation
sessions hold sample-period Lstim and Rstim trials (156, excluded by E4) and 160 no-sound trials
(E2), none in the delay.

Removals: bilateral ALM, label Bstim_ALM_half_delay, from Delay_start by rule D-38, 0.6 s at full
power plus a 0.4 s ramp, 8 spots, powers 0.05, 0.1, 0.2 and 0.3 mW. 3,973 alm_both silenced trials,
117 alm_left and 43 alm_right (sample period), 160 no-sound, 4,293 in all. The 0.05 mW trials (51)
are excluded as ineffective by E3. A later window, half_delay_latter at Delay_start plus 1.0 s,
exists only in a handful of trials in HI127_031317. In the random-delay withPerturbation sessions
silencing sits at dd_200 only. Bilateral, so not repairable from the other hemisphere.

Computable. Hold share: no, there is no conflicting input. Drive share, early delay, bilateral:
yes, from the silenced trials' outcomes against the undisturbed ones. Drive share, late delay: no,
the half_delay_latter trials are a handful in one session. The undisturbed outcomes and the fit
half's positions are read, so the axis would be fitted on the fit half and the drive share read on
the score half.

Animals and sessions: 15 mice, 54 sessions, the lock covering 4,293 silenced trials in 49 sessions,
2,049 fit and 2,244 score.

Read status: fit half positions read in D-105 and D-115 to D-131. Score half scored once, 503
trials in 19 sessions, in D-131. Undisturbed outcomes read (D-200). Random-delay undisturbed error
rates read in D-197 and D-198. The score-half silenced trials outside D-131's 503, in 49 sessions of
14 mice, are in the measure set (D-320).

## 2. Li 2016

Sources: `reports/data_cards/li2016.md`, `reports/data_cards/li2016_silencing_counts.md`, the
authors' `crcns_alm-3_data_description.docx` in the data root, `cross_dataset.md`,
`unread_inventory.md`, `prereg/bio_phase1.md`, `prereg/bio_measure_m6.md`,
`prereg/bio_step4_li2016_restoration.md`, the D-320 split lists, `data/registry.yaml`.

Held: 128 files, 12 GB, the CRCNS alm-3 processed files with docs and demos, and 3 NWB files of
sub-255200 from DANDI 000011. CRCNS terms of use for alm-3, CC BY 4.0 for 000011.

Recorded states: one silicon probe in left ALM, 91 sessions, 19 mice, 1,579 units, 1,409 pyramidal.
Units recording a trial have a median of 14 over sessions and no session reaches 40. Behavioural
channels: trialTypeMat outcomes such as HitR and HitL, GoodTrials, a lick_trace channel, and the
laser power channel on every trial.

Task and goal sentence: the docx says the data are "extracellular recordings from ALM neurons of
adult mice performing pole location discrimination". Which pole position maps to which lick side is
unknown from the documents. Delays 1.3 or 1.7 s.

Conflicting inputs in the delay: none. Every code is photoinhibition.

Removals, verbatim codes from the docx with counts from the silencing counts card (trials,
performing, sessions): code 2, left ALM early delay, 1 spot, 500 ms: 661, 602, 17. Code 3, left ALM
"Middle delay", 1 spot, 500 ms: 681, 630. Code 4, left ALM early delay, 1 spot, 800 ms: 982, 938,
32. Code 5, right ALM early delay, 1 spot, 800 ms: 964, 902, 32. Code 6, bilateral early delay, 4
spot, 800 ms: 1,331, 1,248, 26. Code 7, bilateral early delay, 1 spot, 800 ms: 508, 483, 12. Code 8,
left 4 spot early delay: 240, 224, 6. Code 9, right 4 spot: 202, 195, 6. Codes 10 to 12, callosotomy
(CCX) left, right and bilateral early delay: 1,075, 1,036 and 1,065, in 33 sessions excluded whole
by rule S1. Code 1 is sample period. The light's measured onset, full-power time, ramp and peak are
in the card's laser-trace table per code. Whether "Middle delay" at 1.3 or 1.7 s counts as late is a
reading of that table, not stated in words in the documents.

Computable. Hold share: no. Drive share, early delay, bilateral (codes 6 and 7, 1,731 performing
trials): yes. Drive share, early delay, left ALM alone (codes 2, 4, 8) and right ALM alone (5, 9):
lower bound, repairable from the other hemisphere. Drive share, middle delay, code 3, left only:
lower bound. In the CCX sessions the callosum is cut, so the repair route the unilateral rule names
is absent there, but S1 excludes those 33 sessions and nothing in the documents says they would
count as unrepairable.

Animals and sessions: 19 mice, 91 sessions, 58 analysable after S1 and E5 to E8 with 15,051 trials
(D-83). The lock covers 9,719 silenced trials in 90 sessions, 4,662 fit and 5,057 score.

Read status: never scored. The card holds per-session outcome counts and laser traces (D-83,
D-85), and the silencing counts card breaks trial and performing counts down by code, not outcomes
by code. No position decoded. The whole dataset, 19 mice, is in the measure set for M6 and step 4
(D-320), with M6 not drafted.

## 3. Chen 2021

Sources: `reports/data_cards/chen2021.md`, `docs/bio/scouting_chen2021.md`, `unread_inventory.md`,
`prereg/bio_phase1_v2.md`, the D-320 split lists, ledger rows D-157, D-162, D-165, D-225.

Held: 329 files, 135 GB, plus Data_description.pdf. CC BY 4.0.

Recorded states: two silicon probes, one in each hemisphere's ALM, 135 sessions, 39 mice, 19,738
units. Behavioural channels: outcome, lick_side_actual, GoodTrials, laser power per trial, no lick
trace.

Task and goal sentence: "pole location discrimination with a short-term memory", "after the
response cue at CueTime it licks left or right" (card). Four tasks: Standard 59 sessions of 18
mice, Fully reversed 41 of 10, Reversed contingency 14 of 5, Reversed tactile stimulus 21 of 6.
Each trial's pole position follows from its instructed lick and the session's task by the paper's
mapping quoted in the ledger (D-162, T-C21). The reversed tasks are the one place in the mouse data
where the goal label and the cue label can be separated. Delay 1.7 s.

Conflicting inputs in the delay: none. T-C04: "No late-delay or weak-power silencing is present",
and the scouting note's S4 late-delay unilateral condition is not in the files.

Removals: early delay only, light onset 0.004 s after the delay start, 0.610 s at full power, 0.153
s ramp. Left ALM 7,842 trials at 4.43 mW, right ALM 8,496 at 4.43 mW, both 8,252 at 13.70 mW, 52
other. Bilateral code 3 lights four spots a side (T-C03).

Computable. Hold share: no. Drive share, early delay, bilateral: yes. Unilateral left or right:
lower bound. Late delay: no removal.

Animals and sessions: 39 mice, 135 sessions, lock 24,642 silenced trials, 12,028 fit and 12,614
score (D-157).

Read status: fit half read D-157 to D-164, score half scored once D-165, undisturbed outcomes
D-200, the authors' method reproduced on silenced trials D-225. Nothing unread at trial level. The
whole dataset is outside the split (39 mice). Both numbers could be computed only on data already
read, so the axis rule can be met by the halves and the unseen-data rule cannot.

## 4. Finkelstein 2021

Sources: `reports/data_cards/finkelstein2021.md`, `docs/bio/scouting_finkelstein2021.md`,
`prereg/bio_phase1_finkelstein.md`, `unread_inventory.md`, the D-320 split lists, ledger rows D-171,
D-172, D-188, D-194, D-215, D-227.

Held: 98 files, 963 MB, in nine subject folders, plus one scout file. No licence on the dandiset,
used as deposited under the paper's data availability statement (T-F01, D-171).

Recorded states: three, one area per session: left ALM 50 sessions 3,024 units, right ALM 22
sessions 1,311 units, left vS1 26 sessions 829 units. 9 mice, 5 naive and 4 trained. Behavioural
channels: trial_instruction, outcome, lick_side_actual, early_lick, the photostim events. No lick
event was read for any trial (card, Blinding).

Task and goal sentence: "light on left vS1 in the sample epoch instructs a lick right, and no light
a lick left" (card). Delay 2 s, restarted by an early lick (T-F05).

Conflicting inputs in the delay: a second vS1 pulse of 0.4 s, Full at 2.25 or 3 mW or Mini at 0.4
to 1.125 mW, at 1.6 s before the go cue (0.4 s into the delay, early) or 0.8 s before (1.2 s into
the delay, late), and also before the sample (3.8 s) and in the sample (2.5 s, lick-left trials).
The Full pulse is at the instruction's own power, so the conflicting input and the original input
are the same signal through the same channel. Counts: early Full 4,190 trials (lick-left 2,237,
lick-right 1,953), early Mini 4,197, late Full 6,011 (lick-left 3,136, lick-right 2,875), late Mini
3,785. On lick-left trials the distractor conflicts with the instruction, on lick-right trials it
repeats it. The scouting note's S5 table shows the behavioural effect in one session: lick-left
trials licked right on 37% with no distractor, 64% with an early-delay and 40% with a late-delay
distractor.

Removals: none. No photoinhibition in the dataset.

Computable. Hold share, early delay and late delay, on each of the three states: yes, on lick-left
Full-distractor trials, with the denominator from the sample pulse's displacement on lick-right
trials, provided the axis is fitted on plain trials or the fit half and read on the score half. Two
cautions from the ledger: the project's plan coordinate read the plan weakly here, 57.2% of plain
errors on the lick's side against 84.5% of correct (D-196), and the D-215 run closed as not a
prediction (D-218). Drive share: no, nothing is removed.

Animals and sessions: 9 mice, 98 sessions. The D-188 lock lists 10,955 fit-half trials in 72
sessions and 10,738 score-half in 71. 30,733 trials blinded, 28,810 with a distractor.

Read status: fit half positions read D-188 to D-194, the push read D-215, the authors' method
reproduced D-227 using S5's one-session table only. Plain-trial outcomes read (D-194). S2 and S5
outcomes read by the scout and placed in the fit half (D-172). Score half unseen. The 9 mice sit in
the measure set and outside both, the score half marked unusable without a licence.

## 5. DANDI 000363 (map2024)

Sources: `reports/data_cards/map2024.md`, `docs/bio/scouting_chen2024_map.md`,
`reports/bio/prediction_split/unseen_trials.md`, `prereg/bio_split_trials_reserve.md`,
`prereg/bio_measure_m5_v2.md`, the D-320 split lists, ledger rows D-203, D-204, D-205, D-211,
D-259, D-264, D-321, D-325, D-326, D-348.

Held: streamed only. The data root holds one file, the cached DANDI asset listing. CC0.

Recorded states: Neuropixels probes aimed at ALM, striatum, thalamus, midbrain, medulla and other
areas per S3 Table 2. The scouted file's CCF labels: orbital area, secondary motor area, frontal
pole, olfactory areas, superior colliculus, pontine reticular nucleus, pedunculopontine nucleus,
midbrain reticular nucleus. Electrode groups named left ALM and right ALM, ALM split into medial
and lateral. Only ALM units were kept in processing, 2,305 over the 46 early-light sessions, median
47 a session, 6 sessions with none (D-203). The non-ALM states are recorded in the stream and
processed nowhere. Behavioural channels: outcome, early lick, lick times never read, video tracking
of jaw, nose, tongue and whisker. Mouse lines from the paper's Table 1, not the files (T-M01): SC043
no opsin with 634 light trials, SC045 GtACR1, SC013 Sst-Cre x Ai32, the rest VGAT-ChR2-EYFP.

Task and goal sentence: "High tone for lick left and low tone for lick right" (scouting note, S3
quote). experiment_description "high tone vs. low tone" in every file. Delay 1.2 s.

Conflicting inputs in the delay: none.

Removals: 5.5 mW on left, right or both ALM. Early protocol, 46 files of 9 mice, from the delay's
start for 0.5 s, 5,815 light trials. Late protocol, 122 files of 19 mice, 0.5 s before the go cue to
the go cue, 12,773 light trials. Lock totals 18,588 silenced trials, 6,392 left, 5,597 right, 6,599
both (D-204). D-264 read the late score half of 46 model-based sessions: wrong-lick shares on
both-ALM 29.6% and 25.7%, left 26.5% and 22.3%, right 21.2% and 23.8%, right-instructed then
left-instructed.

Computable, for the ALM state. Hold share: no. Drive share, early delay, bilateral: yes. Drive
share, late delay, bilateral: yes, the only late bilateral removal in volume in any held dataset.
Unilateral at either epoch: lower bound. The two protocols are registered as never pooled (D-203).
For the non-ALM states: drive share no, they are recorded and not removed, and hold share no.

Animals and sessions: 28 mice, 174 files, 168 processed, 94,990 trials, 47,506 fit and 47,484
score (D-204). Score-half silenced: early 2,892 in 46 sessions, late not scored 3,849 in 76, late
scored by D-264 2,708 in 46.

Read status: early-light fit half read D-205 to D-211, late-light fit half read D-259, late-light
score-half silenced of 46 sessions read once D-264, 2,707 of 2,708. Unseen-trials reserve:
`prereg/bio_split_trials_reserve_map_early.tsv` 2,892 trials, 9 mice, 45 sessions, and
`_map_late.tsv` 3,850 trials, 18 mice, 77 sessions, labelled "outcomes never tallied, labels and
counts used in bookkeeping", SC043's 107 marked for D-259 (D-321, D-325). The score-half
undisturbed trials were M5's declared subset, M5 is registered and not scored (D-348), its mouse
part removed and 173 score-half sessions stay unopened. D-264's scoring path decoded 10,235 M5
trials in memory, disclosed (D-326). Six sessions have no processing record and their fit halves
are in the measure set. Animals: 27 in the unseen-trials reserve, 3 measure, 28 outside by part.

## 6. Daie 2021

Sources: `docs/bio/scouting_daie2021.md`, the data root's `data_structure_description.txt`,
`unread_inventory.md`, the D-320 split lists, ledger rows D-265, D-321.

Held: 10 files, 5.8 GB, one .mat of 6.25 GB plus the description txt and record json. CC BY 4.0.

Recorded states: two-photon GCaMP6s dF/F at 33 to 45 ms a frame, median 180 neurons a session, 84
sessions, 8 mice (st13 14 sessions, st24 15, st25 4, st29 14, st42 11, st51 6, st53 8, st58 12). The
area is not named in the file, ALM by the project's inventory. Behavioural channels: instructed
side, outcome counts by control and photostimulated.

Task and goal sentence: the cue is auditory, 3 kHz against 12 kHz for half the mice, white noise
against a tone mix for the other half, over a 1.25 s sample, with the lickports arriving 3 s after
the delay's start. Which tone maps to which lick side is unknown from the documents. Delay 3.10 s
median.

Conflicting inputs: targeted photostimulation of groups of 8 neurons, 0.32 s, at onsets of 0.1 s,
1.0 to 1.1 s and 1.8 to 2.6 s into the delay, 215 groups, 100 to 150 mW per the Methods as Aarushi
supplied them, no power stored in the file, the frames under the pulse discarded (D-265). This is a
direct push on the recorded neurons, not an input through the task's channel, and its strength is
not comparable to the cue's, so it does not meet D-376's definition of a conflicting input. Whether
a direct push is admissible is hers to rule.

Removals: none.

Computable. Hold share: no as defined. Drive share: no.

Read status: positions read on 82 sessions in D-265, sessions 15 and 57 unread. Outcome counts
tallied in the scouting note's table. st24 and st42 are in the unseen-trials reserve with their
counted outcomes disclosed (D-321), the other six mice outside.

## 7. Guo 2017

Sources: `docs/bio/scouting_guo2017.md`, `reports/bio/prediction_split/guo_areas.json`,
`reports/bio/prediction_split/rule_counts.md`, `prereg/bio_split_prediction_reserve.tsv`, the
D-320 split lists, ledger rows D-320, D-321, D-375.

Held: one file, the scout's S2 session, 1.5 MB. DANDI 000009, 173 files, 31 subjects, CC BY 4.0.
guo_areas.json records electrode locations read by range requests, 595 requests and 9.8 MB, with
no units, signal or behaviour read.

Recorded states: ALM recorded under thalamic silencing, 1,214 units in 57 sessions, thalamus
recorded under ALM silencing, 790 units in 73 sessions, SNr 227 units in 23 sessions (scouting
note, S3). Electrode locations such as "brain_region: Thalamus, hemisphere: left" per file.
Behavioural channels: a trials table exists in each file, its contents unread except S2.

Task and goal sentence: the scouting note quotes "During the subsequent delay epoch (1.2 or
1.3s)". A sentence mapping stimulus to lick side is not in the note's extract, and the note records
a conflict over the direction of the behavioural bias.

Conflicting inputs: none.

Removals: unilateral left thalamic silencing, VGAT-ChR2-EYFP, 10 mW (Fig 3) or 0.5 mW (Fig 5), with
ALM recorded. Unilateral left ALM silencing, PV-Cre x Ai32 (Fig 6), with thalamus recorded. Both
cover the whole delay and end at the go cue. S2 holds 223 trials with 44 thalamic silencing trials
at 10 mW. Strata: 15 Ai32 x PV-Cre ALM-silencing mice and 4 VGAT thalamic-silencing mice.

Computable. Hold share: no. Drive share: the silenced area is never the recorded area in the same
session, the light is unilateral, and it covers the whole delay so early and late cannot be kept
apart. At most a lower bound from behaviour alone for the silenced area, with no epoch split. And
the data are closed.

Read status: 17 clean mice, 97 sessions, held whole as the prediction reserve, closed until her
"score" (D-320, D-375). anm00322807's seven unopened sessions in the unseen-trials reserve (D-321).
The 13 other clean mice in the measure set, 1 outside. S2's outcomes were read by the scout and
belong to the fit half by rule.

## 8. Gao 2018

Sources: `docs/bio/scouting_gao2018.md`, ledger rows D-201, D-202, D-324.

Held: nothing. The 54 ALM sessions sit on CRCNS alm-4 behind an account inside archives of 4.8 to
7.4 GB with one MD5 per archive and no licence named, and the Zenodo records (CC BY 4.0) hold only
the 185 cerebellar nuclei sessions of 18 mice (D-202).

What the documents say it would contain: ALM recorded in one hemisphere, contralateral to the
manipulated nucleus, 34 sessions of 9 mice with fastigial or dentate photoactivation (0.455 s from
the delay's start, 0.5 to 1.5 mW average) and 20 sessions of 4 mice with cerebellar nuclei
photoinhibition (1.3 s whole delay, 1.5 or 4.5 mW), 8 to 46 neurons a session. ALM and M1
photoinhibition, codes 7 to 10, 1.3 s from the delay's start, exist only in the CN recordings.
Task: pole location, one mapping, delay 1.3 s.

Computable now: nothing, nothing is held. If fetched: the fastigial pulse is a direct push on
another structure, not a task-channel input, so hold share no as defined. Drive share for the ALM
state: no removal of ALM in the ALM recordings. Drive share for the CN state under its own
photoinhibition: unilateral, whole delay, lower bound with no epoch split, and only with ALM
recorded. Outside the split, assignment waiting on her word (D-324).

## 9. The final table

Early and late delay are separate rows where both exist. "Lower bound" means the removal is
unilateral and the other hemisphere can repair it. Read status names the ledger rows.

| dataset | state (area and epoch) | hold share computable, reason | drive share computable, reason | read status | animals |
|---|---|---|---|---|---|
| Inagaki 2019 | ALM, hemisphere unstated, early delay | no, no conflicting input exists | yes, bilateral light from delay start, 3,973 alm_both trials | fit half positions read D-105, D-115 to D-131, score half 503 trials read D-131, rest of score half in measure set, undisturbed outcomes read D-200 | 15 mice, 54 sessions |
| Inagaki 2019 | ALM, late delay (half_delay_latter) | no | no, a handful of trials in one session | as above | 1 session's handful |
| Li 2016 | left ALM, early delay, bilateral light (codes 6, 7) | no, no conflicting input | yes, 1,731 performing trials, 26 sessions at most | never scored, lock 4,662 fit and 5,057 score, outcomes by code unread, whole dataset in measure set D-320 | 19 mice, 91 sessions, 58 analysable |
| Li 2016 | left ALM, early delay, one-sided light (codes 2, 4, 5, 8, 9) | no | lower bound, unilateral | as above | as above |
| Li 2016 | left ALM, middle delay, left light (code 3) | no | lower bound, unilateral, 630 performing trials | as above | as above |
| Chen 2021 | left and right ALM, early delay, bilateral | no, no conflicting input, no late light (T-C04) | yes, 8,252 both-ALM trials | fully read, fit D-157 to D-164, scored D-165, reproduced D-225, outside the split | 39 mice, 135 sessions |
| Chen 2021 | left and right ALM, early delay, unilateral | no | lower bound, 7,842 left and 8,496 right trials | as above | as above |
| Chen 2021 | ALM, late delay | no | no, no removal in the files | as above | none |
| Finkelstein 2021 | left ALM, early delay (distractor 1.6 s before go) | yes, Full vS1 pulse at the instruction's power on lick-left trials, early Full 4,190 trials over all areas | no, no removal in the dataset | fit half positions read D-188 to D-194, D-215, score half unseen, in measure set, no licence (T-F01) | 9 mice, 50 sessions |
| Finkelstein 2021 | left ALM, late delay (0.8 s before go) | yes, late Full 6,011 trials over all areas | no | as above | 9 mice, 50 sessions |
| Finkelstein 2021 | right ALM, early and late delay | yes, same conditions | no | as above | 22 sessions |
| Finkelstein 2021 | left vS1, early and late delay | yes, same conditions, the input's own area | no | as above | 26 sessions |
| DANDI 000363 | ALM, early delay, bilateral | no, no conflicting input | yes, 0.5 s from delay start, 46 sessions of 9 mice | early fit half read D-205 to D-211, early score-half silenced 2,892 in unseen-trials reserve, score-half undisturbed M5 subset not scored (D-348) | 9 mice, 46 sessions |
| DANDI 000363 | ALM, early delay, unilateral | no | lower bound | as above | as above |
| DANDI 000363 | ALM, late delay, bilateral | no | yes, 0.5 s before go to go cue, 122 sessions of 19 mice | late fit half read D-259, 46 sessions' score-half silenced read once D-264, 3,850 late score-half silenced in reserve | 19 mice, 122 sessions |
| DANDI 000363 | ALM, late delay, unilateral | no | lower bound | as above | as above |
| DANDI 000363 | striatum, thalamus, midbrain, medulla and others, either epoch | no | no, recorded and not removed, not processed | in the stream only, never processed | 28 mice |
| Daie 2021 | ALM (unnamed in file), two-photon, three delay onsets | no, the push is direct and has no comparable original input | no, no removal | positions read on 82 sessions D-265, st24 and st42 in unseen-trials reserve, outcome counts tallied | 8 mice, 84 sessions |
| Guo 2017 | ALM under left thalamic silencing, whole delay | no | no for ALM, it is not removed, lower bound for thalamus from behaviour only, no epoch split | 17 mice closed in prediction reserve, 7 sessions in unseen-trials reserve, 13 mice measure, S2 read | 31 subjects, 173 files |
| Guo 2017 | thalamus under left ALM silencing, whole delay | no | no for thalamus, lower bound for ALM from behaviour only, no epoch split | as above | as above |
| Gao 2018 | ALM under cerebellar push or CN silencing | no, nothing held, and the push is direct | no, nothing held, ALM not removed in ALM recordings | not held, outside the split D-324 | 13 ALM mice stated, 0 held |

## 10. Points for her ruling

One, Finkelstein is the only mouse dataset where the hold share has its original input and its
conflicting input in the same channel at the same strength, and it has no licence (T-F01) and no
removal, so the drive share on the same state cannot be measured there. Two, 000363 is the only
dataset with a late-delay bilateral removal in volume, and D-264 has already read the late score
half of 46 sessions, so a late drive share on unseen trials would come from the 76 unscored late
sessions' 3,849 reserve trials, which need their own protocol and a twin check (D-321). Three,
Chen's reversed tasks are the only mouse sessions where the goal label and the cue label differ,
which D-376's rule that labels come from the task design needs, and they are fully read. Four, the
drive share needs behaviour and the removal only, so Li's low unit counts do not block it, but
every Li outcome by silencing condition is still under the lock and the whole dataset is reserved
for M6. Five, whether a direct push (Daie, Gao's fastigial pulse) can stand in for a conflicting
input is a ruling, not a reading of the documents.
