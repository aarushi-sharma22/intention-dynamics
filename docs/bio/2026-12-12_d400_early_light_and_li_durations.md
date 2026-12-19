# D-400 items 2 and 4: 000363's early light, and Li 2016's two light lengths

Written for Aarushi under D-400. Documents only. Nothing held-out was opened, and for neither item
was an outcome, a position, a lick or a spike read.

## 1. 000363's early light (item 2)

Sources:

- The NWB metadata of the 46 early-light files and of 3 late-light files for comparison, the first,
  middle and last by date, read by range requests on 12 December 2026 with the fly batch paused:
  the text fields, the light sites, the devices, the trials table's column names and descriptions,
  the distinct values of `photostim_power`, `photostim_duration`, `task` and `task_protocol`, and
  the attributes of the light events. 52 MB in 779 requests. The `outcome` column and the lick,
  position and spike datasets were not read.
- The MAP ingestion code that wrote these files, `pipeline/ingest/behavior.py` in the map-ephys
  repository at commit 534ea49, read as text and not run.
- The paper, S3 of `docs/bio/scouting_chen2024_map.md`, read as the PMC author manuscript, with its
  Table S1 and Figures S1 to S7. The publisher's page refused the request and the supplement's PDF
  could not be opened, so the supplement's text was not read.
- The 000363 data card, the scouting note and `reports/bio/prediction_split/unseen_trials.md`.

| question | the files' metadata | the ingest code | the paper and supplement | reading |
|---|---|---|---|---|
| power | 5.5 mW on every light trial of all 46 early files, and of the 3 late files. The column's description is "calculated attribute" | writes `power=5.5` for every light trial, a constant in the code | late light only: "5 mW average power per hemisphere", a 40 Hz sinusoid | the 5.5 mW is the code's constant. No early-light power is recorded in anything read |
| length | 0.5 s on every light trial, early and late alike. Each site's description reads "excitation_duration: 0.5000" | `photostim_duration = 0.5`, a constant attached to each of the three sites | late light only: "the late delay epoch (last 0.5 s), including the 100 ms ramp-down" | the 0.5 s is the code's constant. No early-light length is recorded in anything read |
| timing | `photostim_onset` is described as "calculated attribute". In S2, an early session, the stored light starts at the delay's start and stops 0.700 s before go | "Photostim Period: early-delay, late-delay (default is early-delay)", inferred "from filename for now, only applicable to Susu's sessions", and "If RecordingRig3, then 'late-delay'". An early light trial is kept when its protocol type is 5, its delay 1.2 s and Autolearn 4, and its onset is "same as the delay-onset" | no early-delay light is described | the early timing is a label set by the recording rig, not a recorded light signal. In S2 the median ALM unit fired at 0 to 0.03 of its undisturbed rate 0.1 to 0.4 s into the delay on light trials over its hemisphere, so in that one session the light was early |
| site | 473 nm at AP 2.5 mm and ML -1.5 mm (`OBIS470_4`, left ALM), ML 1.5 mm (`OBIS470_5`, right ALM) or both (`OBIS470_6`), depth 0, the same in early and late files. Of the early files, 21 hold all three, 18 left and both, 6 right only and 1 left only | site codes 4, 5 and 6 at AP 2500 and ML -1500, 1500 or both, device OBIS470 | AP 2.5 mm, ML 1.5 mm, 473 nm, one hemisphere or both | the same sites as the late light |
| purpose | `experiment_description` reads "high tone vs. low tone" in every file, early and late. `session_description` and `related_publications` are empty, and no protocol, notes, stimulus, surgery or virus field exists. Every trial's `task` is "audio delay" and its `task_protocol` 1 | no field for a purpose. The period comes from the rig | no purpose is given for early light, which is not described | no purpose is stated in anything read |
| mice and dates | 9 mice, SC011, SC013, SC015, SC016, SC017, SC022, SC023, SC026 and SC027, in 46 sessions from 7 February to 8 August 2019, with light on 5,815 of 25,502 trials. The late sessions start on 2 October 2019, in 19 other mice, none shared | | late light in "N = 17 VGAT-ChR2-EYFP mice", and 25 VGAT-ChR2-EYFP mice in the paper overall | by the paper's Table 1 as the scouting note read it, 8 early mice are VGAT-ChR2-EYFP and SC013 is Sst-Cre x Ai32. 25 less 17 leaves 8 VGAT-ChR2-EYFP mice that the paper does not place, the number of early VGAT mice. That match is an inference from counts |

Does the paper or its supplement describe any early-delay photoinhibition? No. The paper's text,
Table S1 and Figures S1 to S7 describe light in the late delay only. The supplement's text was not
read.

Could the early sessions belong to a different experiment? Yes. Nothing read settles it, and four
things point that way:

1. The paper describes only late light, in 17 VGAT mice, which leaves 8 of its 25 VGAT mice
   unplaced, the number of early VGAT mice.
2. The early sessions all come before the late ones, in mice the late sessions do not share.
3. The early period is the ingest code's default for sessions not on RecordingRig3, not a recorded
   time.
4. The power and the length are the code's constants.

Against it, the early files share the late files' sites, task, experimenter, metadata and layout,
and one early session's spikes show the light early.

For the score: the protocol labelled the 000363 early cells full removal because the files give
the same power and length as the late light (its section on the strength of removal). The ingest
code writes both as constants.

## 2. Li 2016's two light lengths (item 4)

Sources, all committed records: the Li 2016 data card (section 3's silencing codes and the timing
measured from the laser trace by rule C6, and its sessions table's conditions, delay lengths and
opsin columns), `reports/data_cards/li2016_silencing_counts.md`, the Li section of
`reports/bio/prediction_split/unseen_trials.md`, the held-out list `prereg/bio_phase1_heldout.tsv`,
D-320, the note of D-331 in `prereg/bio_step4_li2016_restoration.md`, the disclosure in
`docs/bio/2026-12-08_d319_exposure_unseen_twins.md`, and `scripts/bio/own_choice.py` as committed
at 57715c6. No Li file was opened.

The two lengths in the files. Codes 1 to 3 are described as 500 ms with a 100 ms ramp, and the
laser trace gives 0.384 s at full power and a 0.100 s ramp. Codes 4 to 9 are described as 800 ms
with a 200 ms ramp, and the trace gives 0.684 s at full power and a 0.100 s ramp for codes 4 and 5,
and 0.615 to 0.619 s and a 0.162 s ramp for codes 6 to 9. No light of 1.3 s is in any of the 91
files. The protocol's section on the strength of removal gives Li's published light as "early
delay, 0.8 s or 1.3 s".

The cells in the 12 intact mice. The callosotomy sessions are out by S1 (D-68), and the codes the
authors mark not to analyse by E6 (D-62). Trials are the positive-coded trials, and the performing
count is the card's over all sessions.

| length | code | site, spots | light from | delay | mice | sessions | trials | performing |
|---|---|---|---|---|---|---|---|---|
| 0.5 s | 1 | left ALM, 1 | the sample, 0.795 s before the delay | 1.3 s | 4, all ReaChR | 17 | 643 | 591 |
| 0.5 s | 2 | left ALM, 1 | the delay's start | 1.3 s | 4, all ReaChR | 17 | 661 | 602 |
| 0.5 s | 3 | left ALM, 1 | 0.505 s into the delay | 1.3 s | 4, all ReaChR | 17 | 681 | 630 |
| 0.8 s | 4 | left ALM, 1 | the delay's start | 1.7 s | 10, 5 ReaChR and 5 VGAT | 32 | 982 | 938 |
| 0.8 s | 5 | right ALM, 1 | the delay's start | 1.7 s | 10, 5 ReaChR and 5 VGAT | 32 | 964 | 902 |
| 0.8 s | 6 | both, 4 a side | the delay's start | 1.7 s | 7, 4 ReaChR and 3 VGAT | 26 | 1,331 | 1,248 |
| 0.8 s | 7 | both, 1 a side | the delay's start | 1.7 s | 3, 1 ReaChR and 2 VGAT | 12 | 508 | 483 |
| 0.8 s | 8 | left ALM, 4 | the delay's start | 1.7 s | 3, 1 ReaChR and 2 VGAT | 6 | 240 | 224 |
| 0.8 s | 9 | right ALM, 4 | the delay's start | 1.7 s | 3, 1 ReaChR and 2 VGAT | 6 | 202 | 195 |

The two lengths in the same mice. Two mice hold both, ANM255201 and ANM257772, both ReaChR. The one
matched pair is left ALM, one spot, from the delay's start: code 2 at 0.5 s against code 4 at 0.8 s,
with median peaks of 4.16 and 4.22 mW. No two sided or right light at 0.5 s exists, so a two sided
comparison of lengths is not in the files, and a one sided cell is a lower bound by the protocol's
labels.

| mouse | 0.5 s, code 2: trials, sessions | 0.8 s, code 4: trials, sessions | days at 0.5 s | days at 0.8 s |
|---|---|---|---|---|
| ANM255201 | 152, 4 | 59, 2 | 20, 22, 24 and 25 November 2014 | 21 and 23 November 2014 |
| ANM257772 | 166, 4 | 72, 2 | 20, 22, 24 and 25 November 2014 | 21 and 23 November 2014 |

Beside the length, the two conditions differ in delay, 1.3 s against 1.7 s, so the 0.5 s light ends
0.8 s before go and the 0.8 s light 0.9 s before it, and in day, since each mouse ran one length a
day.

Halves. The held-out list holds all 9,719 of Li's silenced trials, 4,662 in the fit half and 5,057
in the score half. The record splits them by session, not by code. In the two mice's 0.5 s
sessions the score half holds 243 and 258 silenced trials of codes 1 to 3 together, and in their
0.8 s sessions 90 and 145 of codes 4 to 6 together.

What a test on these cells would meet, from the record alone:

1. Two mice give a t interval over mice with one degree of freedom, a critical value of 12.71, so a
   two mouse cell is unlikely to reach the 80% bar under the registered interval. No twins were
   run.
2. Both halves of Li's silenced trials are on the held-out list, and D-320 keeps Li whole in the
   measure set for M6 and step 4, the restoration measurement, whose record draws on Li's silenced
   trials. A registered test of a prediction on these outcomes would spend trials that D-320
   assigned to measurement. Which use they serve is hers to rule.
3. The cells also allow a comparison across mice, code 2 in 4 ReaChR mice against code 4 in 10 mice
   of two lines, which is not the same mice.

Does M6's partial read touch any silenced trial? It touches no silenced outcome. Run 1 of the
own-choice share read Li's undisturbed trials in 74 sessions once, and D-389 item 1 marks that
read. The script read every session through `fmt.read_session`, which replaces the outcome fields
of every listed trial with `locked`, and all 9,719 silenced trials are listed. Its trial rule kept
undisturbed trials alone, with `perturbed` false, no raw light label and the mouse performing, and
it read the `perturbed` flag of the trial before each kept trial to mark trials after light. So it
read the silenced trials' light labels and none of their outcomes. As D-331 records, every read of
a Li processed file loads the whole trials table into memory, outcomes included, before the lock
replaces them, and that held for run 1 as for every Li read since the card. Apart from run 1, the
data card's per-session outcome counts include the silenced trials (D-83, D-85), so their outcomes
are known in aggregate inside each session's totals, not by code or by trial.

No protocol is drafted. The work stops here for item 4.
