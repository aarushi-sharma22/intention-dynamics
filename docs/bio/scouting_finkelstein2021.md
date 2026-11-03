# Scouting note: Finkelstein et al. 2021, DANDI 000060

Written on 2026-10-24 (#149), beside the v2 draft and without touching it. Two session files
were read, a vS1 session for #149 and an ALM session for #151, nothing was registered and
nothing was fitted. Each item says which source states it, or that it is not stated. The
disagreements between the files and the paper, and the missing licence, are T-F01 to T-F04 in
`docs/bio/traps.md`. Nothing further was to be done on Finkelstein until the authors replied. They
were emailed and have not replied, and on 26 October Aarushi ruled Finkelstein the next
preregistration after Chen, its data used as deposited (D-171).

Sources read:

- S1. DANDI 000060, "Dataset for Finkelstein, Fontolan et al. 'Attractor dynamics gate cortical
  information flow during decision-making'", read through DANDI's API: the version's info and
  metadata at api.dandiarchive.org/api/dandisets/000060/versions/draft/info/ and the asset
  listing of all 98 files with their sizes and digests.
- S2. One session's file, `sub-365942/sub-365942_ses-20170724_behavior+ecephys+ogen.nwb`, the
  median-sized of the 98 at 9,891,160 B, SHA-256 matching DANDI's digest
  5e5dd81ea832a2575574fe1f100673895e3e93cd32063ff4558cb3386eb1c23c. It was fetched with no
  account into `data/raw/finkelstein2021_scout/`, outside git, and read read-only with h5py.
  The file went with its worktree when #150 merged, and its numbers here were read before that.
- S3. The bioRxiv preprint, Finkelstein, Fontolan, Economo, Li, Romani and Svoboda (2019),
  10.1101/2019.12.14.876425 version 1, same title, its Methods and Results as full text. The
  quotes below were checked against it.
- S4. The published paper, Nature Neuroscience 24, 843 (2021), 10.1038/s41593-021-00840-6,
  through the parts free to read: the abstract, the data and code availability statements, the
  Extended Data legends and the Reporting Summary. Its main text and Methods are behind the
  publisher's login, and it is not in PubMed Central.
- S5. One ALM session's file, `sub-353936/sub-353936_ses-20170617_behavior+ecephys+ogen.nwb`,
  the largest of the 98 at 35,969,044 B, chosen on the guess that an ALM session holds more
  units than a vS1 one. Its electrode table was checked by 14 HTTP range requests on that file
  alone before it was downloaded, so no other file was opened. SHA-256 matches DANDI's digest
  bd4e2ef4533863b90ce85f6c5834a1c7efcca7164e95adeb12fbd9afe8f88df7. It was fetched for #151
  with no account into `data/raw/finkelstein2021_scout/` of the main checkout, outside git, and
  read read-only with h5py by the scripts used on S2.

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
| Spikes | Spike times per unit, `units/spike_times` with an index, not binned rates. Each unit also stores per-trial observation intervals, `units/obs_intervals`, so a unit's recording span is stored, not inferred. Units carry `quality` (good, ok, multi), `cell_type` (Pyr, FS, and in S5 also not classified), position in µm and mean waveforms (S2, S5). | Read in S2 and S5 |
| Sessions | 98 files (S1). S3 counts 97 recording sessions, and S4's Reporting Summary "n = 97 sessions". | In conflict by one |

## 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Epochs | "Each trial began with a pre-sample epoch (1.2 s duration), followed by a sample epoch (1 s duration)", then a 2 s delay to an auditory go cue and a 1.5 s response epoch (S3, Basic task). In S2 the stored epochs give a sample of 0.7 s and a delay of 2.0 s at the median, the delay reaching 3.02 s on some trials. In S5 the sample is 0.7 s on every trial and the delay 2.0 s at the median, reaching 4.17 s. | Stated by S3, measured in S2 and S5, in conflict on the sample (T-F02) |
| Delay | Fixed at 2 s, but "Early licks (occurring before the Go cue), were punished by restarting the delay epoch" (S3), which lengthens a trial's delay. | Stated by S3 |
| Distractors | The stimulus "contained 4 pulses lasting 0.4 s (10 Hz, sinusoidal temporal profile)". Strong distractors "had the same photostimulation profile as the 'Stimulus'" "(onsets = −3.5, −1.6, −0.8 s relative to Go cue)". Weak ones "one pulse that lasted for 0.1 s" at "33.3% of the 'Stimulus' peak power", "(onsets = −3.5, −2.5, −1.6, −0.8 s relative to Go cue)" (S3, Photostimulation). Only −1.6 and −0.8 fall in the delay, 0.4 s and 1.2 s after its start. | Stated by S3 |
| Distractors in S2 | Onsets at −3.8, −2.5, −1.6 and −0.8 s relative to the go cue, measured from the stored events, every pulse stored as 0.4 s long, at 1.125 mW (named Mini) or 2.25 mW (named Full), so the weak power is half the strong one, not a third. The lick-right instruction is a 2.25 mW pulse at −2.5 s. In this session the early-delay distractor at −1.6 s is weak only, and the late one at −0.8 s weak or strong, so it has no strong early-delay trials. | Read in S2, in conflict with S3 on the weak pulse (T-F03) and the presample onset (T-F04), and lacking a condition S3 names |
| Distractors in S5 | Strong only, every pulse stored as 0.4 s long at 2.25 mW (named Full), at −3.8, −1.6 and −0.8 s relative to the go cue on either side, beside the lick-right instruction at −2.5 s, also 2.25 mW. No weak distractors. The strong early-delay condition is present, on 95 lick-left and 57 lick-right trials. S5's `task_protocol` is 4 and S2's is 7. | Read in S5, in conflict with S3 on the presample onset (T-F04) |
| Share of trials | "In each session ∼75% of the trials included distractors" (S3). "In half of the trials, distractors were also delivered on lick-right trials (data not shown)" (S3). | Stated by S3 |
| Conditions | Not stated in S3. S2 holds 11 trial types: lick-left and lick-right without a distractor, and weak or strong distractors at the four onsets on either side. S5 holds 8: lick-left and lick-right without a distractor, and strong distractors at −3.8, −1.6 and −0.8 s on either side. The conditions differ by session. | Read in S2 and S5 |
| Per-trial labels | Yes. The trial table holds `trial_type_name`, `trial_instruction`, `outcome` (hit, miss, ignore), `early_lick` and each trial's `photostim_onset`, `photostim_power` and `photostim_duration`, and `PhotostimEvents` stores every pulse's start, stop and power. `LabeledEvents` stores each trial's sample, delay and go times and every lick (S2, S5). | Read in S2 and S5 |
| Behaviour | "strong early-delay distractors often resulted in a right lick" and "late-delay distractors did not affect behavior" (S3, Results). The shares that flip, early against late, are shown only in plots (S3 Fig. 2, S4 Fig. 2d and Supplementary Fig. 1). In S5, of the lick-left trials with a response and no early lick, a right lick ends 19 of 51 undisturbed trials, 25 of 63 with a late-delay distractor, 35 of 55 with an early-delay one and 56 of 58 with a presample one. | Stated by S3, numbers not stated. Counted in S5 |
| Photoinhibition | None in anything read. The only optogenetics is ChR2 excitation of vS1. S4's Methods could not be read. | Not stated |

## 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Probes and areas | "silicon probes (2 shanks × 32 channels)", H2 probes from Cambridge Neurotech, in "left or right ALM" or left vS1, one area per session (S3, Electrophysiology). S2 is a left vS1 session, both shanks in vS1. S5 is a right ALM session, both shanks in ALM. | Stated by S3, read in S2 and S5 |
| Mice | Nine, "'distractor-naive' (n = 5) and 'distractor-trained' mice (n = 4)" (S3), matching S1's 9 subjects. | Stated |
| Sessions by area | "Distractor-naive mice: left ALM (n = 26 sessions), right ALM (n = 11), and vS1 (n = 10). Distractor-trained mice: left ALM (n = 23), right ALM (n = 11), and vS1 (n = 16)" (S3). So 71 ALM sessions, 34 of them in distractor-trained mice. Which file is which area is held only in each file's electrode table, not in DANDI's metadata (S1, S2). | Stated by S3, per file not determinable without reading every file |
| Units per trial | "We only analyzed trials with ≥ 5 simultaneously recorded units" "(number of units per trial = 45.3 ± 0.1, mean ± s.e.m. across trials)" (S3), across areas and counting multi-units. Beside Chen's 127 and Inagaki's 48 by the Chen card's count. By that count, units whose recording span covers the trial, S2's vS1 session has 26 units on every trial, 12 without the multi-units. S5's right ALM session has 106 units on every trial, 41 without the multi-units, 28 rated good and 13 ok. The other ALM sessions' counts need their files. | Stated by S3 for all areas, read in S2 and S5 |
| Units in total | "A total of 3385 well-isolated single units were recorded of which we included 3011", by a rate of at least 0.5 Hz and at least 10 correct trials of each side without distractors, and 1,799 multi-units, 1,611 included. Left ALM 1,648 pyramidal single units and 769 multi-units, right ALM 679 and 365 (S3). | Stated by S3 |
| Hemispheres | One hemisphere per session, left or right ALM (S3). | Stated by S3 |
| Outcomes and side | Per trial, `outcome` and `trial_instruction` (S2, S5). | Read in S2 and S5 |

## 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per session | Not stated (S3, S4). S2 holds 391 trials, 7 with an early lick, 184 with no response (`ignore`), 167 hits and 40 misses. S5 holds 648 trials, 10 with an early lick, 214 with no response, 276 hits and 158 misses. | Not stated, two sessions read |
| Training trials | S2 holds 52 undisturbed correct trials without an early lick, 24 lick-left and 28 lick-right, half of which would train the decode. S5 holds 75, 32 lick-left and 43 lick-right. The paper's unit criterion asks for at least 10 of each side (S3). | Two sessions read |
| Distractor trials | S2 holds, with a response and on either side, 29 weak early-delay, 30 weak late-delay and 32 strong late-delay trials, 91 delay-distractor trials in all, 3 of them with an early lick. Beside them are 32 weak presample trials on either side and 18 weak sample-time trials on lick-left trials. It holds no strong early-delay trials. S5 holds, with a response and no early lick, 102 strong early-delay trials, 55 lick-left and 47 lick-right, and 125 strong late-delay trials, 63 and 62, 227 in all, beside 104 strong presample trials. | Two sessions read |
| Beside the v2 toy | The size curve held every control from 30 sessions and 2,074 scored trials. The distractor-trained mice hold 34 ALM sessions (S3). At S5's 227 responded delay-distractor trials a session, 34 sessions would hold about 7,700, and at S2's 91 about 3,100. Neither file states whether its mouse was distractor-naive or distractor-trained, and two sessions measure nothing about the other ALM sessions. | An estimate from two sessions |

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
only for the whole range. With two delay onsets only, the gate is sampled at two moments. S5
holds strong distractors at both, where S2 lacks the early one, the condition S3 says flips most
often.

What that test would read is the share of lick-left trials that end in a right lick by the
distractor's onset. The table gives it for one session, S5, counted from the stored outcomes with
no fitting. It holds S5's lick-left trials with a response and no early lick. In each counted
miss the first lick after the go cue is right, and in each hit it is left. Two trials stored as
no response hold a right lick after the go cue and are not counted.

| Condition, one session (S5), no fitting | Onset from the go cue | Onset from the delay's start | Trials | Right licks | Share |
|---|---|---|---|---|---|
| No distractor | none | none | 51 | 19 | 37% |
| Strong presample distractor | −3.8 s | −1.8 s | 58 | 56 | 97% |
| Strong early-delay distractor | −1.6 s | 0.4 s | 55 | 35 | 64% |
| Strong late-delay distractor | −0.8 s | 1.2 s | 63 | 25 | 40% |

## 6. Traps

- The deposit has no licence, so its terms of reuse are not stated (S1, T-F01).
- 98 files against 97 sessions (S1, S3, S4).
- The sample epoch is 1 s in S3 and 0.7 s in the stored events of S2 and S5 (T-F02).
- The weak distractor is a single 0.1 s pulse at 33.3% of the stimulus's power in S3, and in S2
  a 0.4 s pulse at half the power (T-F03). S5 has no weak distractors. The presample onset is
  −3.5 s in S3 and −3.8 s in S2 and S5 (T-F04).
- Early licks restart the delay, so a trial's delay, and the distractor's place in it, can move
  (S3). S2's stored delays run to 3.02 s and S5's to 4.17 s.
- The onsets are nominal in S3, the light gated by an acousto-optic modulator, and whether the
  stored pulse times were measured or commanded is not stated. 453 of S2's 462 stored pulses
  sit at a nominal onset from the go cue. In S5 760 of 771 do, the other 11 on the 7 trials
  whose delay ran past 2 s, and all 771 sit at their nominal time from the delay's start.
- S2 has no strong early-delay trials, the condition S3 says most often flips the lick, and S5
  has them, so each session's own conditions must be read.
- In S5 a right lick ends 19 of the 51 undisturbed lick-left trials with a response, so the
  error on that side is high before any distractor.
- No-response trials are excluded by S3, and S2 holds 184 of 391 and S5 214 of 648.
- Multi-units are in the files beside single units, 14 of S2's 26 and 65 of S5's 106, and S3
  counts units per trial with both.
- Unit selection in S3, a rate of at least 0.5 Hz and 10 correct trials of each side, is not
  applied in the files.
- Which area a session recorded is held only in each file's electrode table (S1, S2, S5).
- S3 pools distractor-naive and distractor-trained mice for some analyses, and its session
  counts for trained mice conflict, 87 sessions in one place and 67 with strong distractors in
  another, with S4's Supplementary Fig. 1 adding naive mice given strong distractors.
- Distractors were also given on lick-right trials in half the trials, "data not shown" (S3).

## Can this data pin depth and the gate?

Not yet: an ALM session holds strong distractors at both delay onsets, 41 units a trial without
the multi-units and 75 undisturbed correct trials, but the deposit has no licence, and the
instrument has no drift that changes through the delay and no push toward a well, which a test
of depth and the gate needs.
