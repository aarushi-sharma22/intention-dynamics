# Scouting note: Kim, Hermundstad, Romani, Abbott and Jayaraman 2019, Janelia figshare 12106824

This dataset images the compass bump, EPG neurons of the ellipsoid body, not the goal bump. Its
subject is how the compass's mapping to a visual scene is learned and relearned, which is the
landscape changing with experience, read directly.

Licence: CC BY-NC 4.0, non-commercial use only.

Scouted on 26 November 2026 on Aarushi's brief and rulings of the same day, fly scout three in place
of Dan 2024 (D-274). Nothing is committed, pushed or sent, no store is fitted, and the engine and
its tables are not touched. Steps 1 to 3 are the licence, the download and the inventory. Step 4
runs under its own spec after Aarushi's two readings.

The paper is Kim, Hermundstad, Romani, Abbott and Jayaraman 2019, "Generation of stable heading
representations in diverse visual scenes", Nature 576, 126 to 131, doi 10.1038/s41586-019-1767-1.

## 1. The licence

The record's licence, verbatim, read through Figshare's public API on 26 November 2026 at 14:22 UTC,
`api.figshare.com/v2/articles/12106824`: "CC BY-NC 4.0",
https://creativecommons.org/licenses/by-nc/4.0/. The record is version 2, doi
10.25378/janelia.12106824.v2, published on 19 November 2020 and last modified on 31 May 2023. The
behaviour record (12106809) and the model code (12106749) carry the same licence. The archive's own
README carries only code licences, HHMI's three-clause terms for the analysis code and GPL v3 for its
`circularStat` folder. There is no data agreement inside it, unlike Kim 2017's, so the data's terms
are the record's.

## 2. The download

`plasticity_codes_and_preprocessed_data.tar.gz`, 10,750,254,318 B, into
`data/raw/kim2019_scout/preprocessed_2026-11-26/` under the data root, outside git, in 437 s, MD5
337e2b40849bb179845bbad5dbe5e995 matching the record's, SHA-256
80007117a081007e973fc7977154825616ff5dda46d578f02f78a2b0fb24e24d. With Kim 2017's 17.0 GB the two
scouts fetched 27.8 GB, inside the 40 GB stop counted after the Mussells Pires zip was deleted. The
raw archives, about 1 TB, were not fetched.

The archive was listed by streaming it once, 1,065 members, and then extracted once with Python's
safe data filter into `data/raw/kim2019_scout/extracted/`, 12.4 GB: 527 files once macOS metadata
is set aside. The README, read first, names four scripts that make the figures, one per experiment:
`da_main_pub_CsChrimson.m`, `da_main_pub_inverse_mapping.m`, `da_main_pub_natural_scenes.m` and
`da_main_pub_partial_mapping.m`, each with an init script listing its sessions and a subroutine per
protocol (`da_OFFSET04.m`, `da_OFFSET07.m`, `da_OFFSET08.m`, `da_OFFSET10.m`, with population scripts
beside them).

## 3. The inventory

Read by `scripts/bio/scout_kim2019_inventory.py`, with the record in
`reports/bio/kim2019_scout/inventory.json`. A session's experiment and group are the ones whose init
script lists it, with the comment above it as the group's label. Every listed session is present.

### The experiments, sessions and flies

Each session is one fly and holds two files, the full image stack and a flattened `_for_R.mat` with
the 16 ROI series, the frame clock, the behaviour and the trials. 142 sessions:

| experiment | group, as the init script names it | sessions | trials a session | trial kinds |
|---|---|---|---|---|
| CsChrimson | OFFSET04, optogenetic bump shift with a natural scene | 10 | 22 | dark, open space, random dots, 090 offset, 270 offset |
| CsChrimson | experimental group, one bar, SS96 x 3 | 8 | 22 | dark, one bar, random dots, 090 and 270 offset |
| CsChrimson | opposite stimulation rotation direction | 6 | 22 | the same |
| CsChrimson | control, one bar, without CsChrimson | 10 | 22 | the same |
| CsChrimson | control, one bar, with CsChrimson, without visual stimulus | 10 | 22 | the same |
| CsChrimson | two bars, without CsChrimson | 10 | 22, one with 17 | dark, one bar, two bars, random dots |
| inverse mapping | OFFSET08v3 | 8 | 8 | dark, one bar, inverse |
| natural scenes | OFFSET10, Janelia natural scenes | 10 | 18 | dark, forest, open space, one bar |
| natural scenes | OFFSET10, scenes that are not reliable | 10 | 18 | dark, dense forest, bush, one bar |
| natural scenes | four objects with varying elevation over time | 10 | 18 | dark, 4-obj flat, 4-obj 3, one bar |
| natural scenes | OFFSET12, four objects at different elevations, two orders | 10 | 26 | dark, 4-obj 3, 4-obj 4, one bar |
| partial mapping | OFFSET07, half ring remapping | 10 | 18 | dark, one bar, probe 0, probe 1, half map 1, half map 2 |
| partial mapping | OFFSET07v2, 60° span only | 10 | 16 | dark, one bar, probe 0, half map 1 and 2 |
| partial mapping | OFFSET07v4, 60° with some testing begun in the stimulated domain | 10 | 16 | dark, one bar, probe 0, half map 1, object for a short time |
| partial mapping | OFFSET07v5, 180° with a natural scene | 10 | 18 | dark, open space, probe 0, probe 1, half map 1 and 2 |

The lines, as the file names give them, are ss96xop-3-C, ss96xop6f and ss96x3, and the CsChrimson
init script notes two files labelled ss96x3 that are ss96xop6f. Each session is 14 to 27 minutes.

### The signal

16 ROIs, the wedges of the ellipsoid body, imaged in 6 planes a volume at 0.017 s a frame, about
0.10 s a volume. The flattened files hold the ROI series per frame (`TP_data`) with its plane
(`TP_z`) and time (`TP_time`), and a second single series (`TP_data2`). No bump position is stored in
the session files. The authors' per-trial phases and offsets are in the three offset files (below).

### The behaviour traces

At about 1 kHz: time, the panel's pattern index and its x and y positions, the left and right
wing-beat amplitudes, their difference, the wing-beat frequency and the air puff, the same channels
as Kim 2017.

### The pushes and the remapping records

The experiments change the compass's mapping to the scene, by light or by the scene itself:

- OFFSET04, optogenetic remapping: 15 s of darkness between 60 s trials in a scene, and two 300 s
  training trials, "090 offset" and "270 offset", in which the compass bump is driven by CsChrimson
  while the scene holds still, so that the bump and the scene are paired at a new angle. In the two
  sessions read for this, the scene stands at 9 places in turn through a training trial, against
  all 88 in a closed-loop scene trial, and in the control without a visual stimulus the panel is
  blank for 99% of the training trial. The scene trials before and after read the mapping.
- OFFSET07, partial mapping: the scene shown over half the ring, 60° or 180°, in "half map" trials,
  with probes. These flies carry CsChrimson (the line ss96xop-3-C), and in the session read for
  this the half-map trials' raw values reach a median maximum of 517 and 936 against 7 to 9 in the
  other trials, as in the CsChrimson experiment's training trials. So the half maps appear to be
  run under the light too. The deposit records no light for them, and this is an inference from
  the values.
- OFFSET08, inverse mapping: a scene that moves the wrong way with the fly's turns.

The training light's place, timing and power are not in the deposit's files. The flattened files
hold no light channel, their `Puff` channel carries pulses of 0.197 s that also fall in scene
trials, as air puffs would, and the acquisition settings stored with each image stack, written at
the session's start, show the power box off. The trials' names give the training's intended offset,
90° or 270°, and the authors read the shift the training made from the bump itself, as the offset
in the training trial less the one before it (below).
- OFFSET10 and OFFSET12, natural scenes and objects, without light, the mapping formed by the scene.

### The authors' derived quantities, and how the code computes each

| quantity | how the code computes it | where |
|---|---|---|
| the bump's phase per frame | the population vector (`get_pva`) of the 16 ROI series, normalised and averaged over a causal moving window, sign-flipped to degrees | `da_OFFSET07.m`, `analysis_utils/get_pva.m` |
| the scene's angle | the panel's x position times 180/44, wrapped | `da_OFFSET07.m` |
| the bump's offset to the scene, per trial | the circular mean of the phase less the scene's angle over the frames when the fly flies, the right wing beat above 0.3, the first 15 s discarded | `da_OFFSET04.m`, `da_OFFSET07.m`, the common offset calculator |
| the offset's spread | the circular variance of that difference, per trial | the same |
| the remapping's size | over the session's scene trials, the offset in the training trial less the last scene trial before it, the "attempted" shift, against the first scene trial after training less the same, the "actual" shift, with the changes between neighbouring scene trials without training between, before and after, as the baselines (trials 10, 12, 8, 6 and 14 for the first training, 18, 20, 16, 14 and 22 for the second), and `BUMP_SHIFT` holding the same differences | `da_OFFSET04.m`, `da_OFFSET04_pop_pub.m` |
| the mapping at each scene angle | in the partial-mapping probe and half-map trials the scene steps through fixed angles, and the offset is the circular mean at each angle after its first 1 s is discarded | `da_OFFSET07.m` |
| per-trial phases and ROI series | stored per fly and trial in `OFFSET04_data.mat`, `OFFSET07_data.mat` and `OFFSET10_data.mat`, 10 flies each, with 22, 18 and 26 trials | the offset files |

In the first OFFSET04 fly the offset's circular variance is 0.01 to 0.15 in the scene trials and
about 0.85 in darkness, and `BUMP_SHIFT` gives a shift of -67° and -181° across the two trainings.
These are the authors' numbers, listed and not read further by the scout.

### What the mouse checklist asks that the dataset lacks

| the mouse has | Kim 2019 |
|---|---|
| a held plan with two instructed ends and an outcome on every trial | a held heading and its mapping to a scene, a continuous angle, with no instruction or outcome |
| units recorded together, single cells | 16 wedges, each pooling many neurons |
| 50 ms bins | volumes of about 0.10 s |
| a push of known form, graded | the remapping's training is set in form, an angle of 90° or 270° and a duration of 300 s, but not graded in size within a fly |
| the same animals through learning | yes, and this is what neither the mouse nor the Maimon data held: each fly is imaged before, during and after its mapping is changed |
| undisturbed trials beside the pushed ones | darkness between every trial, and the control groups without CsChrimson or without the scene |

## 4. The one question

Can the compass's mapping to the scene be read before, during and after remapping well enough to
measure how the landscape moves and how long the new mapping holds? Step 4 ran on 26 November 2026
under the spec Aarushi approved at her second reading
(`docs/bio/2026-11-26_d274_kim2019_scout_spec.md`), on neural positions only, the scene read as the
input as the bar was in D-266, with no landscape and no store fitted. The records are in
`reports/bio/kim2019_scout/` (`step4_check.json`, `step4.json`, `step4_flies.json.gz`), written by
`scripts/bio/scout_kim2019_step4.py`, and the figures by `scripts/bio/scout_kim2019_results.py`.

The spec was amended once, after the first run, by Aarushi's ruling. That run's floor, per session
over every volume, was set by the training trials: in the CsChrimson flies they fill about 46% of
each session's volumes and carry raw values of 163 to 433 against 8 to 12 elsewhere, so 97% to 100%
of the dark volumes fell under it. Those records stay in
`reports/bio/kim2019_scout/run_floor_with_training/` with their note. The floor is now computed per
session from the volumes outside the training trials and applied to every volume, and every reading
taken during training is named a read under the training light. Partial mapping's half-map trials
carry the same extreme values, raw maxima of 517 and 936 against 7 to 9 in the session read for
this, so they are taken as its training trials for the floor. That is an inference from the values,
since the deposit records no light for them.

### 4a. The instrument check

Before any other reading, the authors' offsets were recomputed from the flattened files by their own
rule, per frame with their causal moving average, their flight rule and their discards, and set
against the deposited ones: every one of the 2,551 offsets, per trial for the 10 flies of
`OFFSET04_data.mat` and per trial and probe angle for the 10 of `OFFSET07_data.mat`, lies within
6e-9° of its deposited value. The check passed in both runs. The rest of the flies are read by the
same code.

### 4b. The read noise

By the multi-lag line over lags of 1 to 8 volumes of 0.102 s, the group medians of √R:

| group | flies | the phase in darkness | the offset in the scene | the offset's sigma (°/√s) | dark volumes under the floor |
|---|---|---|---|---|---|
| natural scene, OFFSET04 | 10 | 6.8° | 7.7° | 13.9 | 46% |
| one bar | 8 | 7.3° | 7.5° | 29.9 | 63% |
| opposite rotation | 6 | 6.5° | 5.8° | 32.3 | 54% |
| one bar, no CsChrimson | 10 | 3.8° | 5.5° | 25.7 | 51% |
| CsChrimson, light in darkness | 10 | 10.2° | 7.0° | 27.7 | 77% |
| two bars, no training | 10 | 1.9° | 7.7° | 19.3 | 23% |
| partial mapping, four groups | 40 | | 5.4° to 8.5° | 17.7 to 26.3 | |

As a share of the half ring the offset reads to 0.03 to 0.05, beside the mouse's 0.37 and 0.68 and
the fly's 0.039 and 0.067 from D-266 and D-267. Partial mapping's dark trials are about 3 s, too
short for the read in darkness.

### 4c. Before, during and after

Per fly and trial, the mapping's place is the circular mean of the offset over the volumes the
authors' flight rule selects after each trial's first 15 s, with the read on all volumes above the
floor beside (`all` in the records). The attempted shift is the training trial's place less the
last scene trial's before it, a read under the training light. The actual shift is the first scene
trial's place after training less the same. The first training, by group:

| group | flies outside their own baselines | median actual shift, absolute | actual over attempted | the mapping's width, before and after |
|---|---|---|---|---|
| natural scene | 7 of 10 | 92.5° | 0.89 | 0.09, 0.05 |
| one bar | 7 of 8 | 85.6° | 0.84 | 0.18, 0.09 |
| opposite rotation | 3 of 6 | 73.8° | 0.43 | 0.15, 0.18 |
| no CsChrimson | 5 of 10 | 17.5° | 0.34 | 0.06, 0.06 |
| light in darkness | 5 of 10 | 8.5° | 0.14 | 0.16, 0.33 |
| two bars, no training | 4 of 10 | 15.9° | 0.01 | 0.04, 0.05 |

After the second training the two scene groups shift again, outside their baselines in 7 of 10 and
6 of 8 flies, by a median 109° and 119°, and the two controls in 2 of 10 each. In the scene groups
the actual shift follows the attempted one, the points near the diagonal (figure 3), and in the
controls it stays near zero whatever the attempted shift read under the light. A fly is outside its
baselines when its actual shift exceeds both changes between neighbouring scene trials with no
training between, a test on two baselines a fly.

### 4d. How long the new mapping holds

The retained share at about 45 s, 120 s and 195 s after the first training, the middles of trials
12, 14 and 16, for the flies outside their baselines, with the retained shift in degrees beside for
every fly (figure 4). The medians at 120 s and 195 s: natural scene 0.91 and 0.79, one bar 0.79 and
0.86, against no CsChrimson 0.73 and 0.51 and light in darkness 0.68 and -0.80 on 5 flies each.
The data end at the second training, so the longest hold they show is about 195 s, and no decay is
fitted. Within those trials, in 10 s windows after each trial's first 15 s, the scene groups'
median share is 0.87 to 1.05 at 40 s to 80 s, 0.60 to 1.05 (natural scene) and 0.13 to 0.87 (one
bar) at 110 s to 150 s, and 0.31 to 0.91 at 190 s to 230 s, on 4 to 7 flies a window. So the hold
weakens within the session, unevenly, and the trial-level shares above smooth that over.

### 4e. Partial mapping, angle by angle

By the authors' probe rule, the change at each probe angle from the probe before a half map to the
first after it, the mean absolute change per fly (figure 5):

| group | inside the span | outside the span | first to second probe after, inside and outside |
|---|---|---|---|
| 180° | 43° (10 flies) | 53° (9) | 41° (10) and 15° (9) |
| 60° | 82° (10) | 30° (10) | |
| 60°, testing in the span | 85° (10) | none outside | |
| 180°, natural scene | 60° (10) | 46° (3) | 43° (10) and 86° (3) |

In the two 60° groups the change sits inside the span, and in the 180° groups the angles outside
move about as much as those inside. These offsets are the authors' and do not use the floor.

Corrected on 1 December 2026 (D-281): step 4 took a half map's span from its lowest to its highest
bar position, and position 88 is position 0, so a span holding or crossing it was read the long
way round and every probe in it classed inside. On the shortest arc the 180° group has 42 changes
inside and 42 outside, not 47 and 37, and the 180° natural-scene group 47 and 49, not 81 and 15,
each with outside probes in 10 flies, so the two 180° rows above and the reading that their
outside angles move about as much as those inside were made on the old classing. The two 60°
rows are unchanged. The 180° groups' changes on the shortest arc are read in fly v1.1's
Measurement B (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`).

### The figures

Five figures, seen by Aarushi (D-37): the read noise in darkness and in the scene, the mapping's
place through the session per group, the attempted shift read under the training light against the
actual shift, the retained share and shift against time, and partial mapping inside and outside the
span.

## 5. The verdict

1. The mapping can be read: yes. The offset in the scene reads to 5.4° to 8.5° in every group, the
   phase in darkness to 1.9° to 10.2°, and the authors' offsets are reproduced to within 6e-9°.
2. The remapping is readable: yes. After the first training the mapping's shift lies outside the
   fly's own baselines in 7 of 10 and 7 of 8 flies of the two scene groups, a median 92.5° and
   85.6°, 0.89 and 0.84 of the attempted shift read under the training light, against 5 of 10 in
   each control at 17.5° and 8.5°. The trained groups keep 0.79 to 0.91 of it at 120 s and 195 s,
   the longest hold the data show, with 10 s windows within those trials falling as low as 0.13 to
   0.31.
3. The lock: flies held out within each group, one claim and one test. The claim is that the
   mapping's change lies inside the trained span and not outside it, against the rival of a global
   shift, read on the two 60° groups, with the 180° groups beside as the reason the span matters,
   since there the angles outside move about as much as those inside.
