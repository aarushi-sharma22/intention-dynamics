# Step 2a: the animals, what the predictions need, and a proposed split rule

D-313's step 2 as D-317 changed it, part a. Written on 8 December 2026 from file metadata and
documents only. No recorded signal was opened, no split was run and no list was hashed. The rule in
section 5 is a proposal. Step 2b runs it only after Aarushi writes "split", with the seed named in a
decision first.

Her rulings on this report are D-319. The records below were rebuilt with D-319's exposure labels,
and `docs/bio/2026-12-08_d319_exposure_unseen_twins.md` reports what D-319 asked for.

The records are written by `scripts/bio/split_inventory.py`:

- `reports/bio/prediction_split/animals.md`, every animal of every dataset with its sessions, trials,
  session types, read status by kind of data, M5 and K membership, and what it can support.
- `reports/bio/prediction_split/sessions.md`, the same by session, with the D-row behind each status.
- `reports/bio/prediction_split/rule_counts.md`, the proposed rule's counts for every dataset.
- `reports/bio/prediction_split/inventory.json`, all of it in one record.

## 1. Sources and what counts as read

The sources are the data cards' sessions tables (`reports/data_cards/`), the held-out lists in
`prereg/`, the scouts' session tables and inventories, the inventory of 1 December
(`docs/bio/unread_inventory.md`), the L-06 listing (`reports/bio/fly_unread_subsets.md`), M5's and
K's protocols, the ledger, and the session names in three records: 000363's two processing records
and D-264's scoring record, from which only the session names were taken. The DANDI asset listings
of 000009 (Guo 2017), 000121, 001037, 001097 and 001131 were fetched as metadata through DANDI's
public API and are kept under `reports/bio/prediction_split/listings/`. They hold each file's path
and size, and for 000009 each subject's identifier and genotype.

Two kinds of data are tracked, behaviour and neural. A part counts as read when any step read its
outcomes, licks or turning, its positions or activity, or counts derived from any of those, and the
step is named by its D-row as the inventory of 1 December names it. Trial ids, instructed sides,
light sites and timing, protocol names, trial counts and file metadata are labels and are not
counted as reads. An animal is unread when no part of it was read, read when every held part was,
and partly read otherwise.

An animal is identified by the data card's mouse for the mouse datasets held here, by the subject in
a DANDI listing, and for the fly by the session name's date and letter, as the Kim 2017 scout's
table infers it (20160614a2 and 20160614a3 are one fly). No fly appears in two Kim 2019 groups.

## 2. The inventory

| dataset | species, held variable | animals | sessions | unread | partly read | read | in M5 or K | eligible |
|---|---|---|---|---|---|---|---|---|
| Inagaki 2019 | mouse, ALM plan | 15 | 54 | 0 | 15 | 0 | 0 | 0 |
| Li 2016 | mouse, ALM plan | 19 | 91 | 0 | 19 | 0 | 0 | 0 |
| Chen 2021 | mouse, ALM plan | 39 | 135 | 0 | 0 | 39 | 0 | 0 |
| Finkelstein 2021 | mouse, ALM plan | 9 | 98 | 0 | 9 | 0 | 0 | 0 |
| DANDI 000363 | mouse, ALM plan | 28 | 174 | 0 | 28 | 0 | 28 | 0 |
| Daie 2021 | mouse, ALM plan | 8 | 84 | 0 | 2 | 6 | 0 | 0 |
| Guo 2017 | mouse, ALM plan or the thalamus | 31 | 173 | 30 | 1 | 0 | 0 | 30 |
| Gao 2018, ALM | mouse, ALM plan | 13, not named | 54 | 13 | 0 | 0 | 0 | not namable |
| Gao 2018, CN | mouse, cerebellar nuclei | 18, not named | 185 | 18 | 0 | 0 | 0 | not namable |
| DANDI 001037 | mouse, hypothalamic line attractor | 12 | 13 | 12 | 0 | 0 | 0 | 12 |
| DANDI 001097 | mouse, hypothalamic line attractor | 26 | 107 | 26 | 0 | 0 | 0 | 26 |
| DANDI 001131 | mouse, hypothalamic line attractor | 10 | 10 | 10 | 0 | 0 | 0 | 10 |
| DANDI 000121 | macaque, premotor reach plan | 2 | 12 | 1 | 1 | 0 | 0 | 1 |
| CRCNS pfc-3 | macaque, prefrontal delay activity | 4 | not listed | 4 | 0 | 0 | 0 | 4 |
| Kim 2017 | fly, compass | 85 | 93 | 31 | 0 | 54 | 20 | 11 |
| Kim 2019 | fly, compass offset to the scene | 142 | 142 | 38 | 0 | 104 | 20 | 18 |
| Mussells Pires 2024 | fly, goal and compass | 50 | 90 | 0 | 0 | 50 | 0 | 0 |

Dan 2024 stopped at its licence gate (D-272) with nothing fetched. Westeinde 2024 and O'Shea,
Duncker et al. 2022 have no deposit, and Nair 2023's data are on request. None of the four has an
animal to list.

What sets each status, in short. The per-animal and per-session tables give the rest.

- Inagaki 2019. Positions were decoded on every session of the phase 1 list and the random-delay
  sessions, and undisturbed outcomes were read (D-105 to D-131, D-197, D-198, D-200). Every mouse is
  partly read. The unread part is the score half's silenced trials beyond D-131's 503, whose
  outcomes may or may not have been opened, and WholeCellData, not fetched, whose mice no listing
  names.
- Li 2016. The data card counted each session's correct and incorrect trials by side, silenced
  trials included (D-83), and counted the units recording each trial from their spike trials (D-72,
  D-73). No activity or position was read. By the definition above every Li mouse is partly read, in
  behaviour and in neural data. Section 6 puts the consequence to Aarushi.
- Chen 2021. Read throughout (D-157 to D-165, D-200, D-225).
- Finkelstein 2021. Fit half and plain trials read, score half unseen, and no licence (T-F01).
- DANDI 000363. Every mouse has a fit half read (D-205 to D-211, D-259), and every mouse is in M5's
  declared set, the score half's 38,035 undisturbed trials. Six of the 174 sessions have no
  processing record and only their trials tables' labels were read.
- Daie 2021. 82 sessions' positions were read (D-265), and the scout's table counted outcomes on all
  84. Sessions 15 and 57, whose positions are unread, belong to mice st24 and st42, whose other
  sessions were read.
- Guo 2017. One session of anm00322807 was read in full (the scout's S2). One file of anm00313111
  had only its electrode metadata read by range requests (S5), which this note counts as metadata.
- Gao 2018. Nothing is held. Its ALM mice are named only inside archives of 4.8 to 7.4 GB behind a
  CRCNS account, so no listing names them.
- DANDI 000121. One of monkey JenkinsC's files was read in part by range requests (the macaque
  note's S2). Reggie is unread.
- CRCNS pfc-3. Four monkeys, ADR, BEN, ELV and SCR, named in the macaque note, recorded before and
  after training. Only its `SummaryDatabase.xlsx` is held. Corrected on 11 December 2026 under
  D-378: the spreadsheet was read for neuron and session counts by the macaque note's second
  addendum (D-244), so it is counted, not unread. It holds no signal and no outcome, and its
  sessions are still not listed here. The generated split reports keep the earlier wording.
- Kim 2017. Five protocols were read in D-273 step 4. Unread are visual shifting (M5's, 10 flies),
  behaviour under bump shifting (K's, 10 flies), two sites lit at once (10 flies) and dose-response
  (9 flies, 8 of them the two-site flies). The last two hold 11 flies.
- Kim 2019. Ten groups were read in D-274. Unread are the two OFFSET10 groups (M5's, 20 flies), the
  four objects with elevation varying over time (10 flies) and OFFSET08v3, inverse mapping (8 flies,
  the subset M4 is drafted on).
- Mussells Pires 2024. Read before L-06, with no half left for a lock (D-275).

The session types come from labels: the data cards' silencing conditions, delay lengths, task and
area columns, the light timing of 000363's two protocols, Daie's photostimulation groups and onsets,
Guo's genotype and file kind, Kim 2017's protocol, Kim 2019's group, and Mussells Pires's line and
lights. No dataset labels a session as training on the task. The nearest are Kim 2019's 300 s
training trials inside the CsChrimson groups (read), and pfc-3's recordings before and after
training, which are not listed by session.

## 3. What each candidate needs

From step 5's part one, brought forward.

- P1, lifetime from depth and noise. In one animal, from separate stretches: pushes with the held
  state recorded, for depth, quiet stretches with it recorded, for noise, and stretches in which it
  changes on its own, with the changes timed, for the lifetime.
- P2, push response from undisturbed behaviour. In one animal: undisturbed stretches with the state
  recorded, and pushes with it recorded and a window after each, to see how often the state moved
  and how much of the push was given back.
- P3, the same relation in both animals. P1's or P2's relation held in at least one fly and one
  mouse.

How the labels meet these, dataset by dataset:

| dataset | push with the state recorded | window after the push before the response | quiet stretches | changes timed |
|---|---|---|---|---|
| Li 2016 | one-sided and bilateral silencing in the sample or delay | yes | undisturbed trials | no, a 1.3 or 1.7 s delay |
| Inagaki 2019 | bilateral and left silencing | yes | undisturbed trials | no, delays up to 5 s |
| 000363 | early and late light | early light yes, late light no, on 0.5 s before the go cue and running to it | undisturbed trials | no, a 1.2 s delay |
| Daie 2021 | targeted photostimulation | yes | control trials | no |
| Guo 2017 | thalamic or ALM silencing, by genotype | not settled by the labels: the thalamic light ends at the go cue, and the ALM light's epoch is not in the listing | undisturbed trials | no, a 1.2 or 1.3 s delay |
| Gao 2018, ALM | DCN light in the sample or delay, 500 ms | yes, by the stimulation codes | undisturbed trials | no, a 1.3 s delay |
| Kim 2017 | the light at one or two sites | yes, darkness after the light in trials of 9 or 90 s | darkness between lights | no, the compass is imaged and not the goal |
| Kim 2019, unread groups | none, the trials are dark, bar, scene and inverse | | dark trials | no |
| Mussells Pires 2024 | the light at A and B in CsChrimson flies | yes | between trials | yes, the goal's dwell (B1, D-286, D-287) |
| hypothalamus, macaque | another held variable, or no push | | | |

So in the mouse the lifetime can be read only as a share of trials whose plan switched, not as times
between changes, since every delay held is far shorter than the 5.8 s to 36 s lifetimes in
`bio_mouse.md`. That is marked "share only" in the tables. In the fly only Mussells Pires's flies
image the goal and time its changes, and all of them are read.

The unread animals that hold everything, eligible or not:

| candidate | eligible animals that hold it | ineligible animals that hold it, unread parts only |
|---|---|---|
| P1 in full | none | none |
| P1 with the lifetime as a share | Guo 2017, 19 mice | Li 12, Inagaki 14, 000363 28, Daie 2 |
| P2 in full | Kim 2017, 11 flies | Li 12, Inagaki 14, 000363 9 early-light mice, Daie 2 |
| P2, how often the state moves only | Guo 2017, 19 mice | 000363's 19 late-light mice |
| P3 | the "moves" form only: Kim 2017's 11 flies and Guo's 19 mice | |

Gao 2018's 13 ALM mice would hold P2 in full by their labels, but no listing names them. The 19
Guo mice are the 15 Ai32 x PV-Cre and 4 VGAT-ChR2-EYFP subjects with extracellular files and light,
less anm00322807. Their files' recorded area, ALM or thalamus, is in each file's electrode metadata
and not in the listing.

## 4. What the rule's points leave

Applied as written, the prediction set can draw only on Kim 2017's 11 flies, Guo 2017's 30 mice,
Kim 2019's 18 flies, and the hypothalamus and macaque deposits. Every mouse held here is partly
read, read or in M5's set, so no held mouse can enter. 000363's score half is M5's in every mouse,
and Li's mice are partly read by the data card's counts.

## 5. The proposed rule

1. The unit is the animal, as section 1 identifies it.
2. An animal is eligible when it is unread in every kind of data, is not in M5's or K's declared
   subsets, comes from a dataset with a licence that allows use, and is named in a listing.
3. Every other animal stays out of the prediction set. Its unread parts outside M5's and K's subsets
   go to the measure set, and M5's and K's subsets stay as declared.
4. Within each dataset the eligible animals are grouped into strata by the set of session types
   their labels give.
5. A stratum whose animals support none of the three candidates goes whole to the measure set. This
   departs from half, for the reason that a prediction share of it holds nothing the contest can
   score, and would only take it from measurement.
6. A dataset is divided only when its remaining eligible animals number at least 10, so that each
   set holds at least 5. A dataset with fewer is reported undivided and left to Aarushi. Five is a
   proposal: below it an interval over resampled animals rests on very few distinct resamples.
7. In each remaining stratum the animals are sorted by identifier and permuted by
   `numpy.random.default_rng([seed, dataset, stratum])`. The first half, rounded down, go to the
   prediction set and the next as many to the measure set. The odd animals left across a dataset's
   strata are pooled, permuted by `default_rng([seed, dataset, 0])`, and dealt alternately, the first
   to the set that the same generator's next draw names, so the two sets differ by at most one.
8. The seed proposed is 20261208. It and the datasets' numbers are named in a decision on
   Aarushi's word before step 2b runs.
9. Each list names its animals and sessions, and for the measure set's parts of partly read animals
   which parts. Both are hashed with SHA-256 and committed as the earlier held-out lists were.

## 6. The counts under the proposed rule

The counts are the range over every draw the rule allows. Trials are the sessions' trials where a
document gives them. Every dataset's table, the strata included, is in `rule_counts.md`.

| dataset | set | animals | sessions | trials | P1 | P2 |
|---|---|---|---|---|---|---|
| Kim 2017 | prediction | 5 to 6 | 9 to 10 | 549 to 610 | 0 | 5 to 6, in full |
| Kim 2017 | measure | 5 to 6 | 9 to 10 | 549 to 610 | 0 | 5 to 6, in full |
| Kim 2017 | M5 and K, outside | 20 | 20 | 840, and 10 continuous trials of 600 s | 0 | 0 |
| Guo 2017 | prediction | 9 to 10 | 35 to 73 | not in any listing | 9 to 10, share only | 9 to 10, moves only |
| Guo 2017 | measure, eligible | 20 to 21 | 92 to 130 | not in any listing | 9 to 10, share only | 9 to 10, moves only |
| Guo 2017 | measure, anm00322807's 7 unread files | 1 | 7 | not in any listing | 1 | 1 |
| Kim 2019 | measure, both eligible groups whole | 18 | 18 | 244 | 0 | 0 |
| Kim 2019 | M5, outside | 20 | 20 | 360 | 0 | 0 |
| Li 2016 | measure, partly read | 19 | 91 | 28,297 | 12, share only | 12, in full |
| 000363 | measure, partly read | 28 | 173 | 6,742, derived from 9,449 less D-264's 2,707 | 28, share only | 9 in full, 19 moves only |
| 000363 | M5, outside | 28 | 173 | 38,035 | | |
| Inagaki 2019 | measure, partly read | 15 | 49 | 1,741, derived from 2,244 less 503 | 14, share only | 14, in full |
| Daie 2021 | measure, partly read | 2 | 2 | 384 | 2, share only | 2, in full |
| Gao 2018 | undivided, not named | 13 ALM and 18 CN | 54 and 185 | not stated | | |
| hypothalamus | measure, whole | 48 | 130 | not in any listing | 0 | 0 |
| macaque | measure, whole | 000121's 2 monkeys and pfc-3's 4 | 12, one read in part, and pfc-3's not listed | not in any listing | 0 | 0 |

The prediction set would hold 5 or 6 Kim 2017 flies and 9 or 10 Guo 2017 mice, and nothing from any
mouse dataset held here. P2 could be scored in full in the fly and only as how often the state moves
in the mouse, P3 only in that form, and P1 only as a share in the mouse and not at all in the fly.
Chen 2021, Mussells Pires 2024 and the read parts of every other dataset are outside the split.

## 7. What the counts argue, for Aarushi

1. Li 2016. Under the points as written, Li stays whole in the measure set, which keeps it for M6
   and step 4. If she rules that the data card's per-session outcome counts and units per trial do
   not make a mouse partly read, Li's 12 intact mice, 58 sessions and 18,358 trials, become
   eligible, in four strata of 8, 2, 1 and 1 mice. They would divide 6 and 6, and the mouse's
   prediction set would gain P2 in full, Li's silencing ending inside the delay. The cost is half of
   Li for M6 and for step 4's restoration measurement. This would change her point that a partly
   read animal never enters, so it is hers to rule.
2. Kim 2017. Its 11 flies are the only fly animals that can enter, so the fly half of P2 and P3
   rests on 5 or 6 of them at half. No registered or drafted measurement uses the two-site or
   dose-response subsets, and the engine's fly push numbers already come from sessions D-273 read.
   That argues for a larger prediction share, up to all 11. Against it, rows 1 and 5 of the law, the
   resting places and the push's physical scale, would then have no unread fly data to be measured
   on. Whether 5 or 6 flies can carry the contest is a twin question. A twin check of P2's scoring at
   5, 6 and 11 flies, reading no data, could answer it before "split" if she wants it.
3. Guo 2017. The mouse half of P2 and P3 rests on its 19 mice with light. None of their files is
   held, which the split by identifier does not need. Their recorded area is in each file's
   electrode metadata. Reading that by range requests, as the scout's S5 did, reads no signal and
   would let the strata separate ALM from thalamus. It was not done without her word.
4. Kim 2019. Both eligible groups go whole to the measure set by point 5. At half, 5 of the 10
   four-object flies and 4 of M4's 8 flies would sit in the prediction set with no candidate to
   score, and M4 would have 4 flies.
5. Gao 2018 is undivided because no listing names its mice, and is left to her. Its 13 ALM mice
   are the only unread mice whose labels give P2 in full.
6. The hypothalamus and macaque deposits go to the measure set by point 5. None holds the engine's
   plan, compass or goal, and 000121 and pfc-3 have no push.

## 8. Not done

- No split was run, no seed was drawn and no list was hashed. Step 2b waits for "split".
- No data file was opened. No file was fetched beyond the five DANDI listings.
- 000363's score-half silenced trials are counted from the inventory's table and D-264's record, not
  per session, since the lock's list carries no condition.
- Guo 2017's trials per session and recorded areas are not in its listing and were not read.
- Gao 2018 is not listed by animal, and pfc-3 not by session.
