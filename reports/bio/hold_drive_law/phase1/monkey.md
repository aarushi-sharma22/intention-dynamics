# Phase 1, the monkey deposits, from documents and metadata only

Written by a reviewer with fresh context on 11 December 2026 under D-377 phase 1. No data file was
opened, hashed or parsed. The data root was listed for names, counts and sizes. Every fact carries
its source. Where the documents do not answer, the entry says unknown from the documents. One item
is marked as the reviewer's recollection and not from the repository.

## 1. The data root, every subfolder and its species

The registry (`data/registry.yaml`) has entries for five datasets only: inagaki2019, li2016,
chen2021, finkelstein2021 and map2024. The scout folders are not registry entries, and
`data/manifest.json` has no entry for crcns_pfc3_scout or for 000121. For the scout folders the
species comes from the inventory table in `docs/bio/2026-12-08_d317_split_inventory.md` (section 2)
and from each scouting note.

| subfolder | files | size on disk | species | source of the species |
|---|---|---|---|---|
| chen2021 | 329 | 135 GB | mouse, ALM plan | registry entry chen2021, D-317 table |
| crcns_pfc3_scout | 1 (`SummaryDatabase.xlsx`, 142,098 B) | 140 KB | macaque, prefrontal delay activity | D-317 table, `docs/bio/scouting_macaque_held_plan.md` addendum of 2 November |
| daie2021_scout | 10 (one 6.25 GB .mat, a structure description txt, 8 record files) | 5.8 GB | mouse, ALM plan | D-317 table, `docs/bio/scouting_daie2021.md` |
| dan2024_scout | 1 (`record/articles_25655817.json`) | 16 KB | fly, compass | `docs/bio/scouting_dan2024.md`, D-272, stopped at the licence gate, the figshare record only |
| finkelstein2021 | 98 | 963 MB | mouse, ALM plan | registry entry finkelstein2021, D-317 table |
| finkelstein2021_scout | 1 (.nwb, 36 MB) | 34 MB | mouse | `docs/bio/scouting_finkelstein2021.md` |
| guo2017_scout | 1 (.nwb, 1.6 MB) | 1.5 MB | mouse, ALM plan or the thalamus | D-317 table, `docs/bio/scouting_guo2017.md` |
| inagaki2019 | 60 | 717 MB | mouse, ALM plan | registry entry inagaki2019, D-317 table |
| kim2017_scout | 22 | 16 GB | fly, compass | D-317 table, `docs/bio/scouting_kim2017.md` |
| kim2019_scout | 1,047 | 22 GB | fly, compass offset to the scene | D-317 table, `docs/bio/scouting_kim2019.md` |
| li2016 | 128 | 12 GB | mouse, ALM plan | registry entry li2016, D-317 table |
| map2024 | 1 (`assets_0.230822.0128.json`, the cached DANDI asset listing) | 716 KB | mouse, ALM plan | registry entry map2024, D-317 table |
| mussellspires2024_scout | 232 | 452 MB | fly, goal and compass | D-317 table, `docs/bio/scouting_mussellspires2024.md` |

Every subfolder of the data root is classed as mouse, fly or macaque. The only macaque folder is
crcns_pfc3_scout. No deposit of any other species is held. DANDI 000121 (macaque) and O'Shea,
Duncker et al. 2022 (macaque) appear in the inventory
(`reports/bio/prediction_split/animals.md`) with "Held: nothing", and no folder for either exists
in the data root.

## 2. Documents that name the monkey

The monkey scouting note is `docs/bio/scouting_macaque_held_plan.md` (31 October 2026 with two
addenda of 2 November, committed in #215 at 45bf7e5). It is also named in the D-317 inventory, the
D-319 exposure labels, the D-320 split lists, the lifetime scout
(`docs/bio/2026-12-08_lifetime_scout.md`), `docs/bio/engine_parameters.md` ("Monkey has no rows"),
`docs/paper/bio_mouse.md` (the empty monkey slot), the prediction split reports and
`prereg/bio_split_measure.tsv`. Ledger rows naming it: D-212, D-216, D-218, D-235, D-244, D-319.
D-244 records the spreadsheet download. No README, data card, methods text or licence text is held
under `data/raw/crcns_pfc3_scout`. The CRCNS data description PDF was read online by the scout and
is not held on the machine.

## 3. CRCNS pfc-3, the one monkey deposit with anything held

All facts from `docs/bio/scouting_macaque_held_plan.md` (part B and the two addenda) unless another
file is named. The note's sources are S4 (the CRCNS pages and data description PDF) and S5 (the
PubMed abstracts of Meyer et al. 2011 and Qi et al. 2011).

### 3.1 Recorded states

| item | what the documents say | source |
|---|---|---|
| deposit | CRCNS pfc-3, "Single-neuron spike train recordings from macaque prefrontal cortex during a visual working memory task before and after training", DOI 10.6080/K0ZW1HVD | note, B.1 (S4) |
| brain areas | "Dorsal and ventral lateral prefrontal cortex" (S5, Meyer abstract). The summary spreadsheet splits neurons into dorsal and ventral columns | note, B.3 and the second addendum |
| recording method | one electrode a session, spike times only: "The TS field contains the spike time series in a single trial, for times around the task events" | note, B.3 (S4) |
| units | "The data folder contains 8041 .mat files, each corresponding to one neuron". The note gives 1,821 spatial task neurons across ELV's and ADR's stages | note, B.1 (S4), second addendum, D-244 |
| sessions | electrode sessions from the spreadsheet, by monkey and stage. The inventory lists pfc-3 as "not listed by session" and the measure set holds it as 0 sessions | note, second addendum. `reports/bio/prediction_split/sessions.md` |
| behavioural channels | not stated in what was read. Eye position and saccade endpoints unknown from the documents. The only behavioural fields named are the event times Cue_onT, Sample_onT, Reward_onT and Target_onT, the last absent in the passive tasks | note, B.2 (S4) |
| parietal, frontal eye field, other areas | none named. The deposit is prefrontal only | note, B.1 and B.3 |

### 3.2 The task and its goal sentence

The documents held give no sentence that defines the task's goal. The note quotes "It encompasses
two tasks (spatial task and feature task) and both pre-training and post-training recordings"
(note, B.2, S4), with "Nine spatial locations and eight shapes as cues". The note describes the
structure as "A cue, a delay and a second stimulus that matches or not". Delays: "Not stated in
what was read" (note, B.2). The lifetime scout gives "A 1.5 s delay" without naming where it was
read, so the delay length is unknown from the documents at the level of a source quote. Whether the
response is a saccade to the goal is unknown from the documents.

The reviewer's recollection, not from the repository: the pre-training recordings were taken while
the monkeys fixated passively, and the trained task was a match or non-match judgement.

### 3.3 Conflicting input during the delay

None. The note states "Perturbation: None in what was read. The second stimulus is the test of the
memory, not a distractor" (note, B.2) and "The listing holds no file of a perturbation, and the
description names none (S4)". No distractor flash, timing, strength or trial count exists in any
held document. Trial counts per neuron are "8 or 9 blocks of 12 trials" (note, B.4, S4).

### 3.4 Removal or replacement

None. No inactivation, microstimulation or other removal is named in the note, the listing or the
inventory. D-317 section 7 point 6: "000121 and pfc-3 have no push".

### 3.5 Computability

Hold share for the dorsal and ventral prefrontal states: no. There is no conflicting input during
the delay in the deposit, and the delay epoch's length is itself unknown from the documents. Drive
share for the same states: no. There is no inactivation or microstimulation, and no behavioural
outcome channel is documented beyond event times. A further limit: one electrode a session, so no
single trial population state, only a pseudo-population pooled across sessions (note, B.6).

### 3.6 Animals and sessions

Four monkeys, "ADR, BEN, ELV, and SCR" (note, B.3, S4). The spreadsheet writes "ELV" and "Elv"
apart, and whether they are one monkey is not stated. The inventory counts 4 animals and lists no
sessions.

### 3.7 Read status

Scouted under D-235's parallel scouts, the note committed in #215. On 2 November the project's
CRCNS account fetched `filelist.txt` only. D-244: the summary spreadsheet alone was downloaded,
142,098 B, for the split by stage of training, and the 213.5 MB archive was not. The note's second
addendum says the spreadsheet was read for neuron and session counts. The D-317 inventory records
"Held: SummaryDatabase.xlsx only, not read" and labels all four monkeys clean. The two documents
disagree on whether the spreadsheet counts as read. It holds counts and no signal or outcome, so
under D-319's definitions it is a counted read rather than a partial one, and no ledger row rules
on it. `data.tar.gz`, the 8,041 neuron files, was never fetched. All four monkeys go whole to the
measure set (`prereg/bio_split_measure.tsv`, D-320). Licence not stated on the CRCNS pages read.
CRCNS terms forbid redistribution.

## 4. DANDI 000121, Even-Chen et al. 2019, scouted but nothing held

Source: the note's part A. Two Utah arrays in dorsal premotor cortex and primary motor cortex,
left hemisphere. An instructed-delay reaching task with a dense target configuration. The goal is a
reach target, not a saccade. Delay from target shown to go cue 0 to 0.70 s over 2,642 trials with
median 0, more than half the trials with no delay. Conflicting input during the delay: none, the
paper names perturbation as future work. Removal or replacement: none. Neither number is
computable. Two monkeys, JenkinsC and Reggie, 12 deposited files of the paper's 23 sessions,
licence CC BY 4.0. One JenkinsC file was read in part by range requests (units, electrodes and
trials tables), not downloaded. Nothing is held in the data root. JenkinsC is partly read, Reggie
clean, both in the measure set.

## 5. O'Shea, Duncker et al. 2022 and the set-aside deposits

The note's part C scouts O'Shea, Duncker et al. 2022 from its bioRxiv text: a centre-out reach
with delays of 0 to 800 ms, 200 ms optogenetic pulses in PMd at set times, graded ICMS, Neuropixels
recording, a modest slowing of reaction time when stimulation coincided with the go cue. It is the
only monkey design the note found with a removal or replacement during the delay, and no deposit
was found. Neither number can be computed because nothing is deposited. Set aside with no deposit or
no relevant content: Peixoto 2021, Panichello and Buschman 2021, DANDI 000620, 000128, 000070,
000127, 000959, 001838, 001756, CRCNS pfc-4 and pfc-7. The lifetime scout concludes "No monkey
dataset qualifies" and adds Wimmer 2014, Barbosa 2020, Spaak 2017, Ebitz 2018 and DANDI 002041.
No held or scouted monkey deposit records a frontal eye field or parietal state.

## 6. The plan for monkey numbers from published figures

Not started, by D-374 and D-377. No document names which published papers or figures the monkey
numbers would be taken from, and no protocol, spec or report for them exists. The engine's monkey
slot is empty.

## 7. Final table

| dataset | state | hold share computable | drive share computable | read status | number of animals |
|---|---|---|---|---|---|
| CRCNS pfc-3 | dorsal lateral prefrontal neurons, single electrode spike times | no, no conflicting input during the delay, the second stimulus being the memory test and not a distractor | no, no inactivation or microstimulation, and no documented behavioural outcome channel | listing fetched 2 November, `SummaryDatabase.xlsx` alone downloaded (D-244) and read for counts, the archive never fetched, all four monkeys clean and whole in the measure set (D-319, D-320) | 4 (ADR, BEN, ELV, SCR), ELV and Elv possibly one |
| CRCNS pfc-3 | ventral lateral prefrontal neurons, single electrode spike times | no, same reason | no, same reason | same as above | 4 |
| DANDI 000121 | PMd Utah array units | no, no conflicting input, perturbation named as future work | no, no inactivation or stimulation | nothing held, one JenkinsC file read in part by range requests, Reggie clean, both in the measure set | 2 |
| DANDI 000121 | M1 Utah array units, Reggie's array unusable | no, same reason | no, same reason | same as above | 2 |
| O'Shea, Duncker et al. 2022 | PMd and M1 Neuropixels units | no, no deposit exists, though the design holds optogenetic pulses in the delay | no, no deposit exists, though the design holds graded ICMS and a behavioural slowing | nothing held, text scouted only | 4 named in the text, none deposited |
| any monkey deposit | parietal or frontal eye field signal | no, no held or scouted monkey deposit records these areas | no, same reason | not held | 0 |
