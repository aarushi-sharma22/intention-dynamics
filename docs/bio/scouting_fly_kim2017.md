# Kim et al. 2017, Janelia Figshare collection 3924055: what it holds, its pushes, and its two axes

Written on 2026-11-02, following the fly scouting note of 2026-10-31, for the fly slot. The
deposit was read through Figshare's API, the central directories of all eight zips by range
requests, and nine files: the code archive, seven compact files and one Bayesian file. Six of
them were fetched for this note, 152,784,448 B in all. The per-volume position and amplitude
below are means, circular differences, standard deviations, Pearson correlations and counts. No
model was fitted and nothing was registered. Each item says which source states it, or that it is
not stated.

Sources read:

- S1. The collection "Ring attractor dynamics in the Drosophila central brain",
  10.25378/janelia.c.3924055.v1, and its 9 items, read through Figshare's API with their sizes,
  licences and MD5 digests.
- S2. The collection's code archive `ringattractor.zip`, 748,696 B, MD5
  1d7e7d6d91a9413f1cd3afb8e40e180c matching Figshare's, SHA-256
  712382f1eab5f3c37ff036b260adb7e60dc807336c96ef39b468455c2f39aec1, fetched on 2026-10-31 into
  `data/raw/kim2017_scout/` and read as text: `README.md`, `License, Data Agreement.md`, `MAIN.m`,
  the protocol scripts and `da_MIO05.m`. Nothing was extracted or run.
- S3. The central directories of all 8 zips, 30 HTTP range requests in all, 3 or 4 a zip.
- S4. Five compact files of the processed zip 04, each fetched alone by range requests into its
  own new directory under `data/raw/kim2017_scout/`, each CRC-32 matching the zip's (Figshare
  gives an MD5 for the whole zip only), and read with scipy under `python -I`:
  `bump_v1_ss96x3_20160329a_194911_compact.mat`, 12,953,414 B, SHA-256
  064ec68462a5a227520a134ccbf441a38b0c0c20c62e60a1cd7bb3da84a225a8,
  `bump_v1_ss96x3_20160329b_204601_compact.mat`, 12,635,236 B, SHA-256
  3dd8023d82692fc31bbae5de1967e323cec0a408717f87d69df4ecd52f6e4115 (fetched on 2026-10-31),
  `bump_v1_ss96x3_20160331a_134449_compact.mat`, 24,738,528 B, SHA-256
  f5daa41e0c96f95fd9fb1bddcc77c1b40122be0436aa283bea0a6b600c015c67,
  `bump_v1_ss96x3_20160401a_143709_compact.mat`, 22,243,705 B, SHA-256
  9ff06e5059778e01dfacb23fb987834ef10dcbe2ad82f045ba2d53566307994c, and the no-CsChrimson control
  `20160716_f_compact.mat`, 45,156,314 B, SHA-256
  396589eb48c9616df60869071e841932f68d5f2c3fa80e47f7a83be4e82c1b65.
- S5. Two compact files of the processed zip 10, fetched and checked the same way:
  `20160713_b_compact.mat`, 31,770,025 B, SHA-256
  fd3534520897f9c047d0d9a1ce9b752739aba6c72961b461401308227907f079, and `20160815_d_compact.mat`,
  18,186,970 B, SHA-256 6f12940fb7591b5b1de5f7c15388560a8ee568c8ad0d0e1ac0fcfab976b953f5 (fetched on
  2026-10-31).
- S6. One Bayesian file of zip 04, `bump_v1_ss96x3_20160329b_204601_Bayesian.mat`, 15,922,462 B,
  SHA-256 f117ae2f11199f13776e10b7868b77ec7280a36c887c9484f3f2e8022c10d717, the same session as the
  second file of S4.
- S7. The paper's abstract through PubMed, read on 2026-10-31. The paper at science.org refused
  then with HTTP 403 and was not tried again, so its Methods and figures are not read.

## 1. What the deposit holds

### The collection's items

| Item | Size | Licence | Source |
|---|---|---|---|
| `ringattractor.zip`, code | 748,696 B | CC BY-NC 4.0 | S1 |
| Processed `01._visual_environments.zip` | 2,153,783,308 B | CC BY-NC 4.0 | S1 |
| Processed `04._powerbox_bump_shifting.zip` | 6,007,486,622 B | CC BY-NC 4.0 | S1 |
| Processed `10._powerbox-flow2.zip` | 6,919,981,736 B | CC BY-NC 4.0 | S1 |
| Processed `12._powerbox-behavior03.zip` | 1,956,660,792 B | CC BY-NC 4.0 | S1 |
| Raw `01._visual_environments.zip` | 103,738,485,681 B | CC BY-NC 4.0 | S1 |
| Raw `04._powerbox_bump_shifting.zip` | 128,895,452,292 B | CC BY-NC 4.0 | S1 |
| Raw `10._powerbox-flow2.zip` | 138,021,105,299 B | CC BY-NC 4.0 | S1 |
| Raw `12._powerbox-behavior03.zip` | 43,681,776,294 B | CC BY-NC 4.0 | S1 |

The data agreement adds: "You may use, copy, modify, display and distribute the Data for any
non-commercial research or educational purpose" (S2).

### Each zip, from its central directory

| Zip | Members, not counting macOS metadata | By kind | Sessions | Source |
|---|---|---|---|---|
| Processed 01, visual environments | 81, 2,353,676,290 B uncompressed | 20 compact, 20 `_Bayes`, 20 named `_for_R`, 20 named `v1_` with no suffix, 1 folder | 20 | S3 |
| Processed 04, bump shifting | 150, 6,361,541,827 B | 42 compact, 42 behaviour, 42 image stack, 23 Bayesian, 1 folder | 42 | S3 |
| Processed 10, the two power protocols | 85, 7,273,869,535 B | 21 compact, 21 behaviour, 21 image stack, 21 Bayesian, 1 folder | 21 | S3 |
| Processed 12, behaviour under bump shifting | 41, 2,044,805,036 B | 10 of each of the four kinds, 1 folder | 10 | S3 |
| Raw 01 | 121, 189,445,556,218 B | 80 tif, 20 seq, 20 mat, no folders | 20 | S3 |
| Raw 04 | 2,553, 242,793,542,927 B | 2,425 tif, 43 seq, 42 mat, 43 folder entries with the top one | 42 session folders | S3 |
| Raw 10 | 188, 257,765,797,013 B | 103 tif, 21 seq, 42 mat, 22 folder entries with the top one | 21 session folders | S3 |
| Raw 12 | 79, 78,524,815,712 B | 38 tif, 10 seq, 20 mat, 11 folder entries with the top one | 10 session folders | S3 |

Zip 04's 42 sessions are four protocols, by the fly lists of the scripts (S2): the bump-shifting
protocol, 13 sessions, the control without CsChrimson, 10, the dose-response calibration, 9, and
two sites lit at once, 10. The 23 Bayesian files are exactly the 13 bump-shifting and 10 control
sessions (S3). Zip 10's 21 sessions are the three-site power protocol, 10, and the two-site power
protocol, 11 (S2). Every session listed by a script has its compact file (S3). The scripts call
these lists flies, but session names such as 20160613_a2 and 20160613_a3 differ only in a digit,
and zip 04's 42 sessions fall on 34 date-and-letter keys, so how many flies is not stated. The
driver appears in file names as "ss96x3" or "ss96xop6f" (S3), and which cell type it labels is not
stated in the deposit.

Raw zip 04 also holds image stacks tagged by a percentage, `_05p_` to `_35p_`, 5 files at each of
10p, 15p, 20p, 25p, 30p and 35p in 10 of the 13 bump-shifting sessions, and 5 at 05p in one (S3).
No processed file read carries them. Raw zip 12's folders carry notes in their names:
`20161215_b2_maybe_OK`, `20161215_e_ok`, `20170111_b_so_so` and `20170111_c_not_good` (S3), and
the behaviour script's list includes all of them (S2).

### One compact file, field by field (S4, 20160329b)

| Field | What it holds | Units |
|---|---|---|
| `result.trials`, 20 trials | One struct a trial, 27 fields | |
| Trial settings | `protocol_name` "variable asynchronous trials", `description` "closed loop", `pattern_filename`, `pattern_description` "brt one bar_01_88", `panel_control_mode` "closed loop", `panel_gain_bias`, `duration` 6.5, `display_info` "Reiser Panel" with `frame_rate` 120, `panel_function_x_info` "full sweep, cw 2 then ccw 2, 90d per sec" | `duration` in s by the trial's times. Frame rate unit not stated |
| `TP_info` | `filename`, `n_frames` 657, `n_volumes` 73, `n_frames_per_volume` 9, `n_discarded_frames_per_volume` 2, `valid_channels`, `TP_image` (4 images), `DMD_pattern` (2), `enablePowerBox` 1, `powerBoxStartFrame` 101, `powerBoxEndFrame` 200, `powerBox` with `rect` (4 numbers, the lit rectangle in fractions of the image), `powers` 35, `oddLines` 1, `evenLines` 0, and `power_adjust_hack_ss`, a text comment | Frames. `powers` a setting with no unit, which the code's comment calls "35% stimulation" (S2) |
| `behavior_original` | `time`, `pattern_ind`, `Xpos` 1 to 88, `Ypos` 1 or 2, `LWB`, `RWB`, `L_R`, `Freq`, `Puff`, 6,540 samples a trial | `time` in s at 1 kHz. Others not stated |
| `behavior_downsampled_to_TP` | The same 9 channels at the 657 imaging frames, 0.0100 s apart | s |
| `ROIs(1)` | `ROI_A`, 16 ROIs, each with `mask` (128 x 256), `mask_idx` (654 to 777 pixels), `edge`, `time_series`, `time_series_avg`, `time_series_odd`, `time_series_odd_avg`, `time_series_even` and `time_series_even_avg`, 657 samples each, plus `ROI_B` (2), `drawings` (7), `noise_info` (mean -100, std 0) and `volume_merging_method` "max_proj" | Fluorescence, not labelled as ΔF/F |
| `ROIs(2)` | One ROI of 6,471 pixels, whose frame-to-frame change the analysis code stores as `leg_movement` (S2, `da_MIO05.m`) | Not stated |
| `result.Pats`, `result.pixel_validity` | The panel pattern, 40 x 88 x 88 x 2, and its valid pixels. In the pattern's second y index the bar is drawn and the first is blank, so `Ypos` 2 shows the bar and 1 a blank panel | |

The power protocols' compact files (S5) keep the ROI series for the whole session, 16 x 12,646
samples in 20160815_d and 16 x 23,344 in 20160713_b, and each trial adds `tp_idx` and `tp_time`
into it, `start_ind`, `end_ind`, the reference and second lights' positions
`powerBox_stm_pos_ref` and `powerBox_stm_pos_2nd` (20 x 4 each) and powers
`powerBox_stm_pwr_ref` and `powerBox_stm_pwr_2nd`, the windows `stm_1st_tw` and `stm_2nd_tw` in s,
and the ROI each light hit, `roi_ind_1st_stm` and `roi_ind_2nd_stm`. `TP_info.other_info` holds
`pb_pos_ref`, `pb_pos_stm`, `pb_pwr_ref`, `pb_pwr_stm` and the acquisition script as text (S5).

### One Bayesian file, field by field (S6)

The Bayesian file repeats the compact file's 20 trials and adds `Bayesian_bump_sampling` to each,
from "the software used to fit multiple bumps on the ring" (S2).

| Field | What it holds | Units |
|---|---|---|
| `trial_idx`, `idx` | The trial and its 657 frames | |
| `n_bump` | Bumps found in each frame: over the 20 trials, 0 in 1,225 frames, 1 in 11,087 and 2 in 828 of 13,140 | Count |
| `model_fit` | A 16 x 657 profile a trial, 0 to 5.35 in trial 1 | Not stated |
| `bump_info.pos` | Each bump's position, 0.002 to 6.283 over the 20 trials | Not stated, radians by its range |
| `bump_info.amplitude`, `bump_info.kappa` | 0.77 to 16.91, and 2.00 to 6.00 | Not stated |
| `img_original` | Present, not read | |

## 2. Whether the pushes and their recovery are in it

### Per session, from the files' own fields

| Session (protocol) | Trials | Sites | Power setting | Light on to off | Imaged after the light | Panel | Source |
|---|---|---|---|---|---|---|---|
| 20160329a (bump shifting) | 20 | 4 | 35 on every trial | frames 101 to 200, 0.99 s, from 1.00 s into the trial | 4.55 to 4.56 s | Bar until 0.13 to 0.14 s after onset, then blank | S4 |
| 20160329b (bump shifting) | 20 | 7 | 35 | frames 101 to 200, 0.99 s | 4.56 s | Bar until 0.13 s after onset, then blank | S4 |
| 20160331a (bump shifting) | 40 | 8 | 35 | frames 101 to 200, 0.99 s | 4.55 to 4.56 s | Bar until 0.14 s after onset, then blank | S4 |
| 20160401a (bump shifting) | 40 | 8 | 35 | frames 101 to 200, 0.99 s | 4.55 to 4.56 s | Bar until 0.14 s after onset, then blank | S4 |
| 20160716_f (control, no CsChrimson) | 40 | 8 | 35 | frames 301 to 400, 1.02 s, 7 frames a volume, trial `duration` 8.5 | 4.41 s | Bar until 0.02 to 0.04 s after onset, then blank | S4 |
| 20160713_b (three-site power) | 26 | reference at ROI 15, second at ROI 11, 8 or 6 | reference 15, second 5.0 to 15.0 | reference window 2.60 to 3.81 s, second 2.29 to 3.07 s | 3.54 to 4.27 s | Blank throughout | S5 |
| 20160815_d (two-site power) | 15 | reference at ROI 6 or 2, second at ROI 11 | reference 24, second 4.8 to 10.0 | reference window 2.41 to 3.21 s, second 3.08 to 3.12 s | 3.63 to 4.15 s | Blank throughout | S5 |

In the power protocols `powerBoxStartFrame` is 101 and `powerBoxEndFrame` is inf, and the light's
timing is set by the stored script: `no_stim_start = 1`, `stim1 = 2.88`, `stim2 = 2.88`,
`no_stim_end = 5`, `no_stim_bar = 1`, with `pbpwr1 = 15` in 20160713_b and `pbpwr1 = 24` in
20160815_d and `pbpwr2(1,:) = linspace(1,30,20)` in both (S5). The stored second powers are not on
that grid: in 20160713_b they run 7, 8, 10, 15, 12.5, 11, 11, 9, 10, 9, 9, 8.5, 8, 8, 6, 7, 5.5,
7.5, 7.7, 5, 8, 8.5, 9, 9.2, 9.4 and 6, and in 20160815_d 10, 8, 6, 5, 4.8, 5, 5.2, 6, 5.5, 5,
5.4, 5.2, 5, 5.2 and 5.2 (S5). How they were chosen is not stated. That the light is off after the
second window is read from the odd lines, which carry it: their median over trials falls from
11.06 in the last second of the second light to 0.25 from 0.5 s after it in 20160713_b, and from
4.34 to 0.29 in 20160815_d (S5).

### How many trials carry a push with at least 2 s imaged after

Counted in the files read: 120 bump-shifting trials in 4 of 13 sessions, 41 power trials in 2 of
21 sessions, and 40 control trials in 1 of 10 sessions, every one with 3.54 s or more imaged after
its light (S4, S5).

Estimated for the rest, from the central directories: the 9 unread bump-shifting compact files
are 24,342,025 to 26,178,818 B, the size of the two 40-trial files read, so about 40 trials each
and about 480 in the protocol. The 9 unread control files are 45,200,378 to 46,797,144 B, beside
the 40-trial file read at 45,156,314 B, so about 400 control trials. The power files hold about
1.2 MB a trial in both files read, and the 21 files hold 1,797,858,527 B, so very roughly 1,500
power trials, an estimate weaker than the others since those files store whole sessions (S3, S4,
S5). The dose-response and two-site protocols, 19 sessions, were not read, and the code describes
the first as "F by powerbox compared to F of normal bump" (S2).

### The light-off control

The control without CsChrimson is deposited in processed form: all 10 sessions of its script's list
have compact, behaviour, image-stack and Bayesian files in zip 04 (S2, S3). Its raw data sit in
raw zip 04's folders by session name, while the script reads them from a folder numbered 08,
which is not deposited (S2, S3). In the control session read, the same light at the same setting
leaves the bump within 45° of the lit site at the light's end on 7 of 40 trials, near the 1 in 4
expected by chance, against 11 of 20, 19 of 20, 35 of 40 and 36 of 40 in the four CsChrimson
sessions (S4).

## 3. A position axis and an amplitude axis from the imaging

Method, counted here. Each ROI's even-line series (the odd lines carry the light) is averaged over
the frames of each volume, dropping the first frame, which is 0 in every series. Within a volume
the stored samples are held across frames, 41% of even samples equal to the one before in
20160329b (S4). The 16 ROIs are taken as a ring in their stored order, as the analysis code does
when it wraps their index around 16 (S2), at 22.5° apart, an even spacing that the deposit does not
state. Position is the angle of the population vector, amplitude its length divided by the summed
fluorescence, and beside it the mean fluorescence over the 16 ROIs. Turning is read from `L_R` and
from the panel's `Xpos`, which follows the wings in closed loop even with the panel blank, taking
its 88 positions as one turn, which is not stated.

### Time resolution

One volume each 0.090 s (9 frames of 0.0100 s) in the bump-shifting sessions, 0.070 s (7 frames
of 0.0100 s) in the control, and 0.127 s and 0.129 s (7 frames of 0.018 to 0.019 s) in the power
sessions (S4, S5).

### Noise in darkness with no light

Windows from 0.5 s after the light to the trial's end, and in the power sessions the dark time
before the first light.

| Session | Phase step a volume, median and 90th percentile | Coefficient of variation in a window, median: mean fluorescence, vector length | Source |
|---|---|---|---|
| 20160329a | 9.3°, 30.9° | 0.14, 0.21 | S4 |
| 20160329b | 8.8°, 38.9° | 0.13, 0.29 | S4 |
| 20160331a | 13.1°, 53.4° | 0.16, 0.31 | S4 |
| 20160401a | 19.9°, 67.7° | 0.20, 0.38 | S4 |
| 20160716_f, control | 16.8°, 57.0° | 0.18, 0.33 | S4 |
| 20160713_b, before the first light | 9.7°, 25.6° | not computed | S5 |
| 20160815_d, before the first light | 23.6°, 82.0° | not computed | S5 |

### How much of the drift follows the fly's turning

In bins of 5 volumes the correlation between the bump's change of phase and the panel's change of
position is between -0.05 and 0.09 in the five zip 04 sessions, and with the mean `L_R` between
-0.09 and 0.04, while `Xpos` and `L_R` correlate at -0.96, -0.94, -0.99 and -0.84 in four of them
and at -0.03 in 20160401a, whose panel hardly moved, a median of 12° over a whole window (S4). Over
whole windows after the light the correlation of net phase change with net panel change is -0.42,
0.21, -0.12, -0.17 and -0.27, and with mean `L_R` -0.59, -0.01, -0.10, 0.06 and -0.05 (S4). So in
these files little of the drift in darkness follows the fly's own turning as the wings and the
panel record it.

### What the position does after a push

Bump-shifting trials whose bump at the light's end sat within 45° of the lit site and whose lit
site lay 90° or more from the bump before the light, 43 trials in four sessions. Near means within
45° (S4).

| Time after the light ends | Near the lit site | Near the bump before the light | Elsewhere |
|---|---|---|---|
| 0.5 to 1.0 s | 30 | 1 | 12 |
| 1.5 to 2.0 s | 11 | 19 | 13 |
| 2.5 to 3.0 s | 10 | 21 | 12 |
| 3.5 to 4.0 s | 8 | 24 | 11 |

By session, at 3.5 to 4.0 s: 20160329a 0, 0 and 2, 20160329b 2, 6 and 3, 20160331a 5, 4 and 5,
and 20160401a 1, 14 and 1. In 20160401a the panel moved a median of 3° to 15° since the light ended,
so its returns are not turns, and 13 of its 16 trials sat at the lit site 0.5 to 1.0 s after the
light before 12 of 16 were back by 1.5 to 2.0 s (S4). The position before the light is where the
bar held the bump, the bar going off 0.13 to 0.14 s after the light came on. Mean fluorescence 0.5
to 4.0 s after the light, over the 0.45 s before it, has a median of 0.60, 0.82, 0.67 and 0.74 in
the four CsChrimson sessions and 0.52 in the control, so its fall is not specific to the push
(S4).

In the power sessions the bump at the end of the second light sits within 45° of the second site
on 25 of 26 trials of 20160713_b, at powers 5.0 to 15.0, and on 13 of 15 of 20160815_d, at 4.8 to
10.0, and at the reference site on none (S5). From 3.0 to 3.5 s after the second window it is near
the second site on 15 of 26 and 5 of 15, and near the reference site on 0 and 1 (S5). Whether it
returns to where it sat before the reference light was not computed. These two sessions place
every power tested above the level that moves the bump.

## Traps

- The paper refused, so protocols and figure numbers come from the deposit's code and files (S2,
  S7).
- Non-commercial licence only (S1, S2).
- Power is a setting with no unit, and the rule for the power sessions' trial powers is not stated
  (S4, S5).
- The ROI order is taken as the ring's order and the spacing as even, neither stated in the
  deposit.
- The stored series are held within volumes, so a per-frame reading oversamples them (S4).
- `Xpos` is a panel position under closed loop with a blank pattern, its 88 positions taken as one
  turn without a statement, and in 20160401a it hardly follows `L_R` (S4).
- The bar sets the bump before each bump-shifting light and goes off just after the light comes
  on, so "the bump before the light" is a visually held position (S4).
- The control's light starts at frame 301 and its volumes are 7 frames, against 101 and 9 in the
  bump-shifting sessions, so windows differ between them (S4).
- How many flies the 42 sessions of zip 04 hold is not stated, the names falling on 34
  date-and-letter keys (S3).
- Raw zip 12 holds sessions whose folder names call them "not_good" and "so_so" (S3).
- The power-tagged raw stacks of zip 04 have no processed counterpart in the files read (S3, S4).

## Answers

1. The deposit holds 9 items under CC BY-NC 4.0, 431,375,480,720 B, with four experiments each as
   a processed zip of 2 to 7 GB and a raw zip of 44 to 138 GB. Zip 04 has 42 sessions in four
   protocols with 42 compact, 42 behaviour, 42 image-stack and 23 Bayesian files, zip 10 has 21
   power sessions with 21 of each, zip 12 has 10 and zip 01 has 20 (S1, S3). A compact file holds
   per trial the light's frames, site and power setting, the panel and wing channels at 1 kHz and
   at the imaging frames, and 16 ROI series with odd-line and even-line versions. A Bayesian file
   adds per frame the number of bumps and each bump's position, amplitude and kappa (S4, S6).
2. Yes. Every trial read carries a light of about 1 s or 3 s at a stored site and power setting
   and 3.54 to 4.56 s of imaging afterwards in darkness, 201 trials counted in 7 sessions, 40 of
   them controls, and roughly 2,000 CsChrimson trials estimated across the deposit, with the
   stepped powers in the two power protocols and the no-CsChrimson control deposited in processed
   form (S3, S4, S5).
3. Yes in form. Position and amplitude can be read per volume every 0.070 to 0.129 s from 16
   ROIs. In darkness the phase steps a median 8.8° to 23.6° a volume and the mean fluorescence
   varies with a median coefficient of 0.13 to 0.20 in a window. The drift shows almost no
   correlation with the fly's turning as recorded. After a push of about 1 s the bump stays at
   the lit site for about a second and then, in 24 of 43 trials, returns to where it was before
   the light by 3.5 to 4.0 s, 8 staying at the lit site (S4).
