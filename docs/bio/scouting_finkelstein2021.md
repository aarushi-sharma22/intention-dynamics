# Scouting note: Finkelstein et al. 2021, DANDI 000060

Written on 2026-10-24 (#149), beside the v2 draft and without touching it. One session's file
was read, nothing was registered and nothing was fitted. Each item says which source states it,
or that it is not stated.

Sources read:

- S1. DANDI 000060, "Dataset for Finkelstein, Fontolan et al. 'Attractor dynamics gate cortical
  information flow during decision-making'", read through DANDI's API: the version's info and
  metadata at api.dandiarchive.org/api/dandisets/000060/versions/draft/info/ and the asset
  listing of all 98 files with their sizes and digests.
- S2. One session's file, `sub-365942/sub-365942_ses-20170724_behavior+ecephys+ogen.nwb`, the
  median-sized of the 98 at 9,891,160 B, SHA-256 matching DANDI's digest
  5e5dd81ea832a2575574fe1f100673895e3e93cd32063ff4558cb3386eb1c23c. It was fetched with no
  account into `data/raw/finkelstein2021_scout/`, outside git, and read read-only with h5py.
- S3. The bioRxiv preprint, Finkelstein, Fontolan, Economo, Li, Romani and Svoboda (2019),
  10.1101/2019.12.14.876425 version 1, same title, its Methods and Results as full text. The
  quotes below were checked against it.
- S4. The published paper, Nature Neuroscience 24, 843 (2021), 10.1038/s41593-021-00840-6,
  through the parts free to read: the abstract, the data and code availability statements, the
  Extended Data legends and the Reporting Summary. Its main text and Methods are behind the
  publisher's login, and it is not in PubMed Central.

The distractor is not a whisker stimulus. It is optogenetic excitation of left vS1, and the
task's own stimulus, the instruction to lick right, is a vS1 photostimulus too: "Distractors
were photostimuli outside of the sample epoch" (S3, Task with distractors), in "mice trained to
detect optogenetic stimulation of the vibrissal sensory cortex" (S1, S2).

## 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | "Data in NWB format are available for download at https://dandiarchive.org/dandiset/000060/draft" (S4, Data availability). Only this deposit was found. The authors' analysis code is at github.com/arsenyf/FinkelsteinFontolan_2021NN and the network models at github.com/fontolanl/RNN_ALM_gating (S4, Code availability). | Stated by S4, S1 |
| Licence | None. The draft version is the only one, with no DOI, and DANDI marks it invalid with the error "'license' is a required property" (S1). | Stated by S1. A blocker for registering |
| Size and access | 98 files, 1,009,087,545 B, 9 subjects, from 1,089,268 B to 35,969,044 B a file, median 9,654,905 B. Open access with no account (S1). Well under the 5 GB that needs Aarushi's approval in one go. | Stated by S1 |
| Format | NWB 2, one file per subject and session, `sub-<id>_ses-<date>_behavior+ecephys+ogen.nwb`, 3 to 17 sessions per subject (S1). | Stated by S1, S2 |
| Spikes | Spike times per unit, `units/spike_times` with an index, not binned rates. Each unit also stores per-trial observation intervals, `units/obs_intervals`, so a unit's recording span is stored, not inferred. Units carry `quality` (good, ok, multi), `cell_type` (Pyr, FS), position in µm and mean waveforms (S2). | Read in S2 |
| Sessions | 98 files (S1). S3 counts 97 recording sessions, and S4's Reporting Summary "n = 97 sessions". | In conflict by one |

## 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Epochs | "Each trial began with a pre-sample epoch (1.2 s duration), followed by a sample epoch (1 s duration)", then a 2 s delay to an auditory go cue and a 1.5 s response epoch (S3, Basic task). In S2 the stored epochs give a sample of 0.7 s and a delay of 2.0 s at the median, the delay reaching 3.02 s on some trials. | Stated by S3, measured in S2, in conflict on the sample |
| Delay | Fixed at 2 s, but "Early licks (occurring before the Go cue), were punished by restarting the delay epoch" (S3), which lengthens a trial's delay. | Stated by S3 |
| Distractors | The stimulus "contained 4 pulses lasting 0.4 s (10 Hz, sinusoidal temporal profile)". Strong distractors "had the same photostimulation profile as the 'Stimulus'" "(onsets = −3.5, −1.6, −0.8 s relative to Go cue)". Weak ones "one pulse that lasted for 0.1 s" at "33.3% of the 'Stimulus' peak power", "(onsets = −3.5, −2.5, −1.6, −0.8 s relative to Go cue)" (S3, Photostimulation). Only −1.6 and −0.8 fall in the delay, 0.4 s and 1.2 s after its start. | Stated by S3 |
| Distractors in S2 | Onsets at −3.8, −2.5, −1.6 and −0.8 s relative to the go cue, measured from the stored events, every pulse stored as 0.4 s long, at 1.125 mW (named Mini) or 2.25 mW (named Full), so the weak power is half the strong one, not a third. The lick-right instruction is a 2.25 mW pulse at −2.5 s. In this session the early-delay distractor at −1.6 s is weak only, and the late one at −0.8 s weak or strong, so it has no strong early-delay trials. | Read in S2, in conflict with S3 on the weak pulse and the presample onset, and lacking a condition S3 names |
| Share of trials | "In each session ∼75% of the trials included distractors" (S3). "In half of the trials, distractors were also delivered on lick-right trials (data not shown)" (S3). | Stated by S3 |
| Conditions | Not stated in S3. S2 holds 11 trial types: lick-left and lick-right without a distractor, and weak or strong distractors at the four onsets on either side. | Read in S2 |
| Per-trial labels | Yes. The trial table holds `trial_type_name`, `trial_instruction`, `outcome` (hit, miss, ignore), `early_lick` and each trial's `photostim_onset`, `photostim_power` and `photostim_duration`, and `PhotostimEvents` stores every pulse's start, stop and power. `LabeledEvents` stores each trial's sample, delay and go times and every lick (S2). | Read in S2 |
| Behaviour | "strong early-delay distractors often resulted in a right lick" and "late-delay distractors did not affect behavior" (S3, Results). The shares that flip, early against late, are shown only in plots (S3 Fig. 2, S4 Fig. 2d and Supplementary Fig. 1). | Stated by S3, numbers not stated |
| Photoinhibition | None in anything read. The only optogenetics is ChR2 excitation of vS1. S4's Methods could not be read. | Not stated |

## 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Probes and areas | "silicon probes (2 shanks × 32 channels)", H2 probes from Cambridge Neurotech, in "left or right ALM" or left vS1, one area per session (S3, Electrophysiology). S2 is a left vS1 session, both shanks in vS1. | Stated by S3, read in S2 |
| Mice | Nine, "'distractor-naive' (n = 5) and 'distractor-trained' mice (n = 4)" (S3), matching S1's 9 subjects. | Stated |
| Sessions by area | "Distractor-naive mice: left ALM (n = 26 sessions), right ALM (n = 11), and vS1 (n = 10). Distractor-trained mice: left ALM (n = 23), right ALM (n = 11), and vS1 (n = 16)" (S3). So 71 ALM sessions, 34 of them in distractor-trained mice. Which file is which area is held only in each file's electrode table, not in DANDI's metadata (S1, S2). | Stated by S3, per file not determinable without reading every file |
| Units per trial | "We only analyzed trials with ≥ 5 simultaneously recorded units" "(number of units per trial = 45.3 ± 0.1, mean ± s.e.m. across trials)" (S3), across areas and counting multi-units. Beside Chen's 127 and Inagaki's 48 by the Chen card's count. By that count, units whose recording span covers the trial, S2's vS1 session has 26 units on every trial, 12 without the multi-units. The ALM distribution is not determinable without the ALM files. | Stated by S3 for all areas, ALM per session not determinable |
| Units in total | "A total of 3385 well-isolated single units were recorded of which we included 3011", by a rate of at least 0.5 Hz and at least 10 correct trials of each side without distractors, and 1,799 multi-units, 1,611 included. Left ALM 1,648 pyramidal single units and 769 multi-units, right ALM 679 and 365 (S3). | Stated by S3 |
| Hemispheres | One hemisphere per session, left or right ALM (S3). | Stated by S3 |
| Outcomes and side | Per trial, `outcome` and `trial_instruction` (S2). | Read in S2 |

## 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per session | Not stated (S3, S4). S2 holds 391 trials, 7 with an early lick, 184 with no response (`ignore`), 167 hits and 40 misses. | Not stated, one session read |
| Training trials | S2 holds 52 undisturbed correct trials without an early lick, 24 lick-left and 28 lick-right, half of which would train the decode. The paper's unit criterion asks for at least 10 of each side (S3). | One session read |
| Distractor trials | S2 holds, with a response and on either side, 29 weak early-delay, 30 weak late-delay and 32 strong late-delay trials, 91 delay-distractor trials in all, 3 of them with an early lick. Beside them are 32 weak presample trials on either side and 18 weak sample-time trials on lick-left trials. It holds no strong early-delay trials. | One session read |
| Beside the v2 toy | The size curve held every control from 30 sessions and 2,074 scored trials. The distractor-trained mice hold 34 ALM sessions (S3). If an ALM session held S2's 91 responded delay-distractor trials, 34 sessions would hold about 3,100. That is one vS1 session's count, not a measurement of the ALM sessions. | An estimate from one session |

## 5. What the test would be

A proposal. With the landscape pinned by Chen, the engine predicts that the share of
lick-left trials whose plan a strong distractor flips falls between the early-delay onset, 0.4
s into the delay, and the late one, 1.2 s in, at a rate the deepening sets, and that the
lifetime of a well, read from the undisturbed trials in an early-delay and a late-delay window,
is longer late, as the law says the wells deepen. The flips are read from the lick, and the
lifetime from the filter's fit in each window. The instrument would need four things it does not
yet have. A drift that changes through the delay, since the v2 store is one spline for the
whole delay and the depth input lives only in the toy. A push that drives the ball toward the
right well through vS1, rather than suppressing ALM. A score for the flipped share by distractor
time, beside the path score. And a reading of lifetime by window, which the filter's fit gives
only for the whole range. With two delay onsets only, the gate is sampled at two moments, and
the strong early-delay condition, the one S3 says flips most often, is missing from S2, so
whether the ALM sessions hold it at both onsets is the first thing to read.

## 6. Traps

- The deposit has no licence, so its terms of reuse are not stated (S1).
- 98 files against 97 sessions (S1, S3, S4).
- The sample epoch is 1 s in S3 and 0.7 s in S2's stored events.
- The weak distractor is a single 0.1 s pulse at 33.3% of the stimulus's power in S3, and in S2
  a 0.4 s pulse at half the power. The presample onset is −3.5 s in S3 and −3.8 s in S2.
- Early licks restart the delay, so a trial's delay, and the distractor's place in it, can move
  (S3). S2's stored delays run to 3.02 s.
- The onsets are nominal in S3, the light gated by an acousto-optic modulator, and whether the
  stored pulse times were measured or commanded is not stated. 4 of S2's 462 stored pulses fall
  off the nominal onsets.
- S2 has no strong early-delay trials, the condition S3 says most often flips the lick.
- No-response trials are excluded by S3, and S2 holds 184 of 391.
- Multi-units are in the files beside single units, 14 of S2's 26, and S3 counts units per trial
  with both.
- Unit selection in S3, a rate of at least 0.5 Hz and 10 correct trials of each side, is not
  applied in the files.
- Which area a session recorded is held only in each file's electrode table (S1, S2).
- S3 pools distractor-naive and distractor-trained mice for some analyses, and its session
  counts for trained mice conflict, 87 sessions in one place and 67 with strong distractors in
  another, with S4's Supplementary Fig. 1 adding naive mice given strong distractors.
- Distractors were also given on lick-right trials in half the trials, "data not shown" (S3).

## Can this data pin depth and the gate?

Not yet: the data are open, per trial and close to Inagaki's units per trial, but the deposit
has no licence, and the instrument has no drift that changes through the delay and no push
toward a well, which a test of depth and the gate needs.
