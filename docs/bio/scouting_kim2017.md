# Scouting note: Kim, Rouault, Druckmann and Jayaraman 2017, Janelia figshare collection 3924055

This dataset images the compass bump, EPG neurons of the ellipsoid body, not the goal bump. The
compass is the fly's other held state on the same ring, read by the same instrument, and the paper
will present it as the holding machinery, not as the goal.

Licence: CC BY-NC 4.0, non-commercial use only, with the deposit's data agreement (section 1).

Scouted on 26 November 2026 on Aarushi's brief of the same day, fly scout two (D-273), extending the
draft of 2 November, which is kept as written at the end. Nothing is committed, pushed or sent, no
store is fitted, and the engine and its tables are not touched. Steps 1 to 3 are the licence, the
download and the inventory, from the four processed archives in full. Step 4 runs under its own
spec after Aarushi's two readings.

## 1. The licence

Each record's licence, verbatim, read through Figshare's public API on 26 November 2026: "CC BY-NC
4.0", https://creativecommons.org/licenses/by-nc/4.0/, on the four processed archives, articles
5648308, 5648314, 5648317 and 5648320, and on the code, article 5648242, each published on 30
November 2017. The collection, 10.25378/janelia.c.3924055.v1, carries no licence of its own.

The code archive `ringattractor.zip` (article 5648242, MD5 1d7e7d6d91a9413f1cd3afb8e40e180c,
matching the record) holds `License, Data Agreement.md`, read before any data was fetched. It grants
use "for any non-commercial research or educational purpose", gives the data "AS-IS" without
warranties, and adds one clause beyond those, quoted verbatim: "Any redistribution of the Data must
contain or reference these terms." Aarushi ruled on 26 November 2026 that this is a notice
requirement and not a condition beyond CC BY-NC, and the project does not redistribute data. The
clause is to be carried into the paper's data statement when that is written. The archive also
names the holders of a few third-party code files, which concern the code and not the data.

## 2. The download and the code

The four processed archives in full, into `data/raw/kim2017_scout/processed_2026-11-26/` under the
data root, outside git, on 26 November 2026, 17,037,912,458 B in 13.5 minutes, each MD5 matching
the record's. The raw archives, about 410 GB, were not fetched.

| archive | bytes | MD5, Figshare's and ours | SHA-256 |
|---|---|---|---|
| `01._visual_environments.zip` | 2,153,783,308 | 230cda2d58adb273ec577147fe19f1aa, matching | b41ea1c936312df145f302e32cef4965a3638d5df71eed35b987e86715f31640 |
| `04._powerbox_bump_shifting.zip` | 6,007,486,622 | 9159065772e75189ccfdf5fe37296e24, matching | f7aef168c17caad12f1b107f8d23e91461198bce2843ab9e15c34649b57650b7 |
| `10._powerbox-flow2.zip` | 6,919,981,736 | 9d2944f45a2bfee2650623c00921cdda, matching | 0d7d9079668f95c528598f776bb88bc98f8389cdcffd088a886e332bf1b7223b |
| `12._powerbox-behavior03.zip` | 1,956,660,792 | ef4b00d16a6737207a19dbac3347c49f, matching | 5c027842d5c55f593e2d1e8ef29a2a702ae8b2561222816d1722a159ee7fbdf7 |

The code's README, read first, gives the processed data as "~18.0 GB (zipped to ~17GB)" and the raw
as "~768.5 GB (zipped to ~410GB)", and points to `MAIN.m`, which maps each experiment to its
figures and script:

| experiment | figures | script | archive |
|---|---|---|---|
| flying in visual environments | Fig. 1G to L, S1 | `da_01_visual_environments.m` | 01 |
| visual shifting | Fig. 4A to C | `da_02_jump_vs_flow.m` | 01 |
| optogenetic bump shifting | Fig. 2, 3B, 3D | `da_MutualInhibition_optogenetics05_main.m` | 04 |
| the same, control without CsChrimson | Fig. 3C, 3D, S2C, S2D, S2F | `..._optogenetics08_no_CsChrimson.m` | 04 |
| power to make the bump jump, two positions | Fig. 4E to G | `..._optogenetics10_flow3.m` | 10 |
| dose-response of the light | Fig. S2B | `..._optogenetics07_CMPT2W_cal.m` | 04 |
| behaviour under bump shifting | Fig. S2E | `..._optogenetics12_OPTOBHV03.m` | 12 |
| two positions lit at once | Fig. S2G | `..._optogenetics07_CMPT2W_2w.m` | 04 |
| power to make the bump jump, three positions | Fig. S4C to E | `..._optogenetics10_flow2.m` | 10 |
| simulation | Fig. 4D, S4A, S4F to I | Rouault's code, not in the archive | |

## 3. The inventory

Every compact file of every archive was read from inside its zip, never extracted, by
`scripts/bio/scout_kim2017_inventory.py`, and the per-session table by `scout_kim2017_table.py`,
with the records in `reports/bio/kim2017_scout/` (`inventory.json`, `sessions_table.md`). A
session's protocol is the one whose script lists it.

### The experiments, sessions and flies

| protocol | archive | sessions | stimulation records | Bayesian files |
|---|---|---|---|---|
| bump shifting | 04 | 13 | 480 trials of 6.5 s, one light each | 13 |
| control, no CsChrimson | 04 | 10 | 400 trials of 8.5 s, one light each | 10 |
| two-site power | 10 | 11 | 734 lights in one continuous acquisition a session | 11 |
| three-site power | 10 | 10 | 781 lights, the same | 10 |
| dose-response | 04 | 9 | 549 trials of 9 or 90 s | 0 |
| two sites lit at once | 04 | 10 | 610 trials of 9 or 90 s | 0 |
| behaviour under bump shifting | 12 | 10 | one continuous trial of 600 s each | 10 |
| visual environments | 01 | 10 | 450 trials, 100 each in darkness, with a bar and in a complex scene | 10 |
| visual shifting | 01 | 10 | 840 trials, 18 to 20 July 2016 | 10 |

93 sessions in all. The deposit does not count flies. Taking a fly as a date and a letter, so that
sessions such as 20160613a2 and 20160613a3 are one fly, the sessions hold 85 flies, an inference
marked as one. The visual-environment files carry a `fly_info` record, the line ss96xop6f, an age of
4 to 6 days and the food. The trial files carry none, and their driver appears in file names as
ss96x3 or ss96xop6f.

### The signal

16 ROIs a session, the wedges of the ellipsoid body's ring, each the mean fluorescence of its pixels,
not ΔF/F. In the stimulation protocols every ROI has an even-line and an odd-line series. The light
was delivered on one set of lines, odd or even as each trial's record says (`oddLines`,
`evenLines`), and the image is read from the other, so the code takes the image and the light from
whichever pair the trial names. A volume is
9 frames with 2 discarded at 0.01 s a frame in bump shifting, 0.090 s a volume, 7 frames with 1
discarded in the control, 0.070 s, and 7 frames at 0.018 to 0.019 s in the power, dose and
behaviour protocols, 0.126 to 0.133 s. The trial files store a value per frame, each the ROI's
mean on a running maximum projection over the last volume's frames (`da_ROI_calc.m`, the
`max_proj` method), so successive frames share most of their window and only the frame that closes
a volume covers that volume alone. The visual-environment sessions keep F, ΔF/F and two smoothed
series for the 16 ROIs over the whole session, about 40,000 frames 0.018 s apart. No bump position
is in the compact files. It is in the Bayesian files (below).

### The behaviour traces

`behavior_original` at 1 kHz: time, the panel's pattern index and its x and y positions, the left
and right wing-beat amplitudes, their difference, the wing-beat frequency and the air puff, and the
same channels downsampled to each imaging frame. The panel's x position runs from 1 to 88 around the
arena, and its y position shows the bar or a blank panel.

### The stimulation records

- Bump shifting: one light a trial from frame 101 to 200, 0.99 s from 1.00 s into the trial, at the
  setting 35, on a rectangle 0.147 of the image wide at one of 4 to 9 sites a session, the bar shown
  until about 0.13 s after the light's onset and then a blank panel. 4.4 to 4.6 s are imaged after
  each light.
- The control: the same light, frames 301 to 400, in flies without CsChrimson.
- The two power protocols: each session one continuous acquisition with the panel blank
  throughout, the pattern's blank frame shown for the whole session, a reference light that sets
  the bump at one wedge and then a second light at another wedge at a stepped setting. The
  protocol's duration is set at 3,600 s, and the stored series run 240 to 1,774 s a session. A
  record is about 11.8 s: about 1.9 s in darkness, the reference light for 2.9 to 3.2 s (the
  session medians), the second light for 3.05 to 3.13 s beginning as the reference ends, and 3.4 to
  4.2 s after it before the record ends. Between one second light's end and the next reference
  light a session's median time without light is 6.9 to 10.7 s, never under 6.25 s. The light is
  on the odd lines and the image on the even lines in every record, as `da_MIO10_3.m` reads them. Three-site power: the reference at wedge 14 or 15 at the setting 15 or 20, the
  second light at wedges 6, 8 and 11 in every session, 13 to 28 settings a session from 3 to 20.
  Two-site power: the reference at wedges 2 and 6 in most sessions at 12.5 to 28, the second light
  at wedges 10, 11 or 15 and in two sessions 2 or 6, 8 to 31 settings a session from 3 to 15. Each
  light's wedges, settings and time windows are stored with it (`powerBox_stm_pos_ref`,
  `powerBox_stm_pos_2nd`, their settings, `stm_1st_tw`, `stm_2nd_tw`, `roi_ind_1st_stm`,
  `roi_ind_2nd_stm`).
- The files store settings, not powers. The two-site power script converts the second light's
  setting to milliwatts at 2.3 mW a setting (`powerBox_stm_pwr_2nd*2.3` in `da_MIO10_3.m`), and the
  bump-shifting script calls 35 "35% stimulation" with no conversion of its own. Whether the factor
  holds for the other protocols is not stated.

### The authors' derived quantities, and how the code computes each

| quantity | how the code computes it | where |
|---|---|---|
| the bump's count, position, amplitude and width per frame | a Bayesian fit of up to several bumps on the ring, Rouault's sampling code, stored per trial as `Bayesian_bump_sampling` with `n_bump` and `bump_info` | the Bayesian files, `bump_sampling` |
| the population vector | `get_pva` on the 16 image series, the phase relative to the light's centre and its absolute value | `da_MIO05.m` |
| a bump-shifting light's outcome | from the Bayesian bump count over 1.5 s after the light: two bumps in the first 10 frames "noisy", two bumps later "jump", none "weak signal", otherwise "one bump" | `da_MIO05.m`, `da_MIO05_pop.m` |
| the lit wedges | the wedges whose mean on the light's own lines under the light exceeds their mean before it by 3 standard deviations, and the wedge of the largest | `da_MIO05.m` |
| a power light's outcome | `jump_vs_flow` on the Bayesian fits, from the reference light to the second, whether the bump jumped to the second site or flowed there, with the jump's size | `da_MIO10_3.m` |
| the power needed to jump | the mean of the 3 lowest settings that made the bump jump, at the close and the far position, and their ratio | `da_MIO10_3.m`, `da_MIO10_pop_3.m` |

### What the mouse checklist asks that the dataset lacks

| the mouse has | Kim 2017 |
|---|---|
| a held plan with two instructed ends and an outcome on every trial | a held heading, a continuous angle, and no instruction or outcome. The bar sets the bump before each bump-shifting light, and the power protocols set it by the reference light |
| units recorded together, single cells | 16 wedges, each pooling many neurons |
| 50 ms bins | volumes of 0.070 to 0.133 s |
| pushes graded in size | yes, and this is what neither the mouse nor the Maimon data held: a second light at a known wedge and a stepped setting, 1,515 lights in 21 sessions |
| silenced or pushed trials with onset and duration recoverable | yes, every light's frames, wedges and setting are stored |
| undisturbed trials beside the pushed ones | the control flies without CsChrimson, 400 trials, and the stretches between lights in darkness |
| a count of animals | none stated, 85 flies inferred |
| the light's power in physical units | a setting, which the two-site power script converts at 2.3 mW a setting |

## 4. The one question

Can the compass bump's landing after a stimulation of known place and strength be read relative to
its starting place, and does the outcome order by distance and strength as a wall would order it?
Step 4 ran on 26 November 2026 under the spec Aarushi approved at her second reading
(`docs/bio/2026-11-26_d273_kim2017_scout_spec.md`), on neural positions only, with no landscape and
no store fitted. Her first reading split the brief's wall in two: the push's form, how much light
it takes to move the bump at all, and the landscape, decided by what happens after the light ends,
a valley at the start against a flat ring. The records are in `reports/bio/kim2017_scout/`
(`step4.json`, `step4_flies.json`, `step4_lights.json.gz`), written by
`scripts/bio/scout_kim2017_step4.py`, and the figures by `scripts/bio/scout_kim2017_results.py`.

The spec was amended three times, each dated in it. Before the run, its F0, the mean of each ROI's
lowest 5% of volumes, turned out undefined, since the deposit's series are cut at zero for noise
and that lowest 5% is zero for some ROIs in 34 of 44 sessions. The first amendment took the lowest
5% of positive volumes instead, and its run failed the test it set: 41 of 44 flies lay more than
11.25° from the code's own phase, because the positive values just above the cut-off give some ROIs
a tiny F0 whose dF/F then dominates the vector. That run's landings were not read, and its records
stay in `reports/bio/kim2017_scout/run_f0_positives_check_failed/` with their note. The second
amendment read the phase and amplitude on raw F, the 2017 code's own rule, and the run below is
that one. The third amendment, made after Aarushi saw the figures, gave the return and hold classes
a bound that carries the drift and made the share over readable landings the push's main reading.
After seeing its figures she ruled that the return, hold and neither classes stay in the record
under their names and do not enter the verdict, since the control check below shows the rule reads
drift as a return, and that the landscape is read by the settled share against the control's. The
fourth amendment, made after she saw that figure, added the share against time since the light, and
the verdict's third line is written from it.

### 4a. Reading the bump

Every light the inventory lists was read: 480 in bump shifting, 400 in the control, 734 in two-site
power and 781 in three-site power. The test the amendments set passes. Every fly's median distance
from the code's own phase on the raw lines is 3.2° to 8.2°, and none is over 11.25°. On raw F the
two phases are equal before the code's 21-frame smoothing, so that distance is the smoothing and
nothing else. The ROIs with zeros in their lowest 5% are recorded per session.

The read noise on unstimulated stretches, by the multi-lag line over lags of 1 to 8 volumes, as the
median over flies with its interval:

| protocol | volume (s) | √R | √R as a share of 180° | sigma (°/√s) | under the floor, unstimulated |
|---|---|---|---|---|---|
| bump shifting | 0.090 | 7.5° (6.3 to 8.7), 12 flies | 0.042 | 17.0 (14.4 to 21.8) | 51% |
| control, no CsChrimson | 0.070 | 11.4° (8.8 to 15.2), 9 flies | 0.064 | 9.0 (7.1 to 15.4) | 65% |
| two-site power | 0.13 | 12.9° (8.3 to 14.3), 9 flies | 0.072 | 12.2 (8.7 to 13.4), 4 flies | 78% |
| three-site power | 0.127 | 7.3° (6.1 to 10.1), 10 flies | 0.040 | 13.4 (7.8 to 15.8) | 54% |
| visual-environment dark trials, other flies | 0.126 | 1.8° (1.2 to 2.4), 9 flies | 0.010 | 12.0 (8.6 to 13.1) | |

Beside them, the mouse's read error on the plan axis is 0.37 (Chen 2021) and 0.68 (Inagaki 2019) of
its largest separation, and the fly's from D-266 and D-267 is 0.039 (FC2) and 0.067 (EPG). The
dark trials of the visual-environment sessions are other flies, used for no bound. Six flies, with
no line through their lags or fewer than 100 volumes, take their protocol's median R for the bounds,
and 16 take its median sigma, 7 of the 11 in two-site power.

### 4b. The push

The main reading, by the third amendment, is the share of lights with a readable landing whose
landing lies at the site, the share between 0.75 and 1.25, pooled per fly, with intervals over
resampled flies:

| protocol | 45° to 90° | 90° to 135° | 135° to 180° |
|---|---|---|---|
| bump shifting, setting 35 | 0.58 (0.48 to 0.70) | 0.76 (0.61 to 0.88) | 0.89 (0.73 to 1.00) |
| control, no CsChrimson, setting 35 | 0.03 (0.00 to 0.10) | 0.01 (0.00 to 0.05) | 0.03 (0.00 to 0.08) |
| two-site power | 0.48 (0.34 to 0.70) | 0.40 (0.27 to 0.51) | 0.43 (0.34 to 0.51) |
| three-site power | 0.88 (0.79 to 0.94) | 0.95 (0.89 to 0.99) | 0.96 (0.94 to 0.99) |

Beside them, the share over all classed lights as first run, 0.56 to 0.61 in bump shifting, and
the unreadable landings, 57 of 304 classed lights in bump shifting, 31 of 531 in three-site power
and 331 of 633 in two-site power, 30% to 58% by distance. By the second light's setting, in each power
protocol's tertiles, two-site power lands 34% to 67% of readable landings at the site with no
consistent rise, and three-site power 84% to 99%. Kendall's tau between the setting and landing at
the site is near zero in every bin but one, three-site power at 90° to 135°, 0.21 (0.08 to 0.26). The
authors' threshold rule on their own jump calls gives a close over far ratio of 0.93 to 1.07 in the
8 two-site flies it reaches. In the power protocols the start is read on the image lines under the
reference light, the one read under a light, named so: it lies a median 11° (two-site) and 17°
(three-site) from the reference site, and more than 33.75° from it in 66 and 57 lights.

### 4c. The landscape

The settled share is D-260's share at the settled phase, the circular mean over the last 1 s before
the next light, 0 at the start and 1 at the site, read on the moved lights, those whose landing is
not at the start, with the control flies' moved lights beside as the null (figure 4). Within 22.5°
of 180° the shorter arc's side is unstable, and there the share is unsigned. The medians, at 45° to
90°, 90° to 135° and 135° to 180°:

| | 45° to 90° | 90° to 135° | 135° to 180° |
|---|---|---|---|
| bump shifting | 0.61, 81 lights | 0.42, 63 | 0.33, 49 |
| two-site power | 0.49, 34 | -0.23, 66 | 0.40, 85 |
| three-site power | 0.72, 95 | 0.52, 124 | 0.49, 168 |
| control flies | 0.06, 43 | -0.24, 27 | 0.25, 35 |

Every distribution is broad: over the 4 to 7 s to the settled phase the bump drifts at about 9° to
17° per square root of a second, so neither 1 nor 0 holds a clear peak.

By the fourth amendment the share is also read against time, at each volume from the first clean
volume to the next light, averaged over the moved lights with its 2.5th and 97.5th percentiles over
resampled flies, with no bound and no class (figure 5, the record's `timecourse_fourth_amendment`),
drawn where at least 5 flies have a value. The mean at the first clean volume, 1 s, 3 s and 4 s:

| | 90° to 135° | 135° to 180° |
|---|---|---|
| bump shifting | 0.90, 0.66, 0.34, 0.48 | 0.96, 0.54, -0.13, 0.28 |
| three-site power | 0.95, 0.76, 0.64, 0.40 | 0.97, 0.77, 0.64, 0.49 |
| control flies | 0.06, 0.08, 0.06, -0.27 | 0.15, 0.14, 0.27, 0.32 |

In three-site power the mean then holds near 0.3 to 0.5 out to 15 s and more on the few long gaps
between records, and bump shifting's trials end at 4.4 s. At 45° to 90° the fall is slower, 0.84 to
0.57 in bump shifting and 1.03 to 0.80 in three-site power by 3 s. Two-site power's intervals are
0.8 to 1.5 wide from the first second at 45° to 135°. The control's mean stays between -0.41 and
0.22 at 45° to 135°, and between 0.14 and 0.32 at 135° to 180°, where the unsigned share lifts it.

The classes stay in the record under their names. With the fixed bound of 1.96 √R most lights fell
in neither. With the drift-aware bound of the third amendment, 1.96 √(R + σ²t), the moved lights of
the three pushed protocols return 54% to 75% and hold 13% to 29%. That bound reaches a median 67° to
75° at the settled phase, as wide as the shorter start-to-site distances, and returns are tested
first, so a bump held at the site within that bound of the start counts as a return. Where start and
site lie more than twice the bound apart, 44, 84 and 142 moved lights, returns are 24, 55 and 60
against holds of 12, 21 and 35, and the control flies' moved lights, which the light did not push,
return in 51 of their 67. That check, outside the spec, is the reason the classes do not enter the
verdict: the rule reads drift as a return.

### 4d. The authors' counts, beside

The code's classes after a bump-shifting light, from the Bayesian bump count over 1.5 s: one bump
259, jump 109, noisy 58 and weak signal 54 of 480, against 146, 12, 2 and 240 of the control's 400.
Its `jump_vs_flow` calls the second light a jump in 455 and a flow in 274 of 729 annotated two-site
records, and 554 and 217 of 771 three-site records, and its screen passes 335 two-site records.
None is joined to a light.

### 4e. Choices made in the run

Kept as recorded by Aarushi's ruling: a light near 180° counts as at the site or the start only
when both sides' shares agree, the return class is cross-tabulated by the landing class, and the
visual-environment volumes are aligned by the discarded-frame mark, which they carry as the trial
files do. Also: session 20160822c2 stores each reference setting twice, equal, and the first is
taken. Three-site records carry one reference position a session. Two errors in the counts beside,
a file lookup that never found the Bayesian files and a median that took unreadable landings, were
fixed and the run repeated, with every main reading identical.

### The figures

Five figures, seen by Aarushi (D-37): the read noise with the floor and the check, the landings
against start and site, the push's form with the readable share filled, the settled share against
the control's, and the share against time since the light.

## 5. The verdict

1. The bump can be read: yes. The read error is 7.3° to 12.9° by protocol, 0.04 to 0.07 of the
   half ring, every fly within 3.2° to 8.2° of the code's own phase, with 51% to 78% of
   unstimulated volumes under the floor.
2. The push is readable: yes. At setting 35 the light puts the bump at the site in 58%, 76% and 89%
   of readable landings by distance, against 1% to 3% in the control flies, and three-site power's
   second light in 88% to 96%. Two-site power's 40% to 48% stand on half its landings, the rest
   unreadable.
3. The lock: flies held out, one claim and one test. The claim is a decay of the moved lights' mean
   share, with its decay time measured, against a mean that holds. Figure 5 shows the test carried
   by bump shifting and three-site power at 90° to 180°, where the mean share falls from 0.90 to
   0.97 at the first clean volume to about 0.3 to 0.5 by 4 s and, in three-site power, holds there
   to 15 s and more, bump shifting's trials ending at 4.4 s, while the control flies' moved lights
   stay between -0.41 and 0.22, and 0.14 to 0.32 where the share is unsigned. The rival to be separated in the
   registered test, and not in the scout, is a return produced by the fly's own rotation integrated
   by the compass, read from its turning in the same interval, which in this tethered flight is the
   difference of its left and right wing beats, against a return with no net rotation. That read
   of behaviour is allowed in the registered test only.

## The draft of 2 November 2026, kept as written

A draft for Aarushi, written on 2026-11-02 after her ruling that Kim et al. 2017 goes in the fly
slot as the candidate (D-244). Nothing was registered and nothing was fitted. It gathers what the
two fly notes found (`docs/bio/scouting_fly_central_complex.md`, `docs/bio/scouting_fly_kim2017.md`)
in the order of the Finkelstein note, and each item names its source in those notes.

Licence: CC BY-NC 4.0 on every item of the deposit, non-commercial use only. The data agreement
reads "You may use, copy, modify, display and distribute the Data for any non-commercial research
or educational purpose" and "Any redistribution of the Data must contain or reference these terms".
The project's use is research and non-commercial, and any copy of the data it shares must carry
these terms.

Sources: the Janelia Figshare collection "Ring attractor dynamics in the Drosophila central brain",
10.25378/janelia.c.3924055.v1, read through Figshare's API, its code archive, the central
directories of its eight zips, seven compact files and one Bayesian file, and the paper's abstract,
Kim, Rouault, Druckmann and Jayaraman, Science 356, 849 (2017). The paper's full text refused with
HTTP 403, so the protocols come from the deposit's own code and files.

## 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | 9 items, 431,375,480,720 B, open with no account: the code, and four experiments each as a processed zip of 2 to 7 GB and a raw zip of 44 to 138 GB | Stated by the deposit |
| Licence | CC BY-NC 4.0, non-commercial only | Stated by the deposit |
| Access | One session's files can be had by range requests on its zip, as the scouts fetched them, each matching the zip's CRC-32 | Done for 9 files |
| Format | MATLAB files per session: compact (per-trial light, panel, wing channels and 16 ROI series), behaviour, image stack, and Bayesian (per frame the bumps' count, position, amplitude and width) | Read in the files |

## 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Held variable | The heading bump of the ellipsoid body's ring, held in darkness and written elsewhere by light (the abstract) | Stated by the abstract |
| The push | A light of about 1 s at one of 4 to 8 sites in the bump-shifting protocol at one power setting, 35, and in the two power protocols a reference light and then a second light at stepped settings, 4.8 to 15 | Read in the files |
| Recovery window | 4.41 to 4.56 s imaged in darkness after the light in the bump-shifting protocol and its control, 3.5 to 4.3 s in the power protocols | Read in the files |
| Control | The same light in flies without CsChrimson, all 10 sessions deposited in processed form | Read in the files |
| Units of power | A setting with no unit, called "35% stimulation" in the code | Not stated in physical units |

## 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| ROIs | 16 wedges of the ring a session, each pooling many neurons, imaged on even lines while odd lines carry the light | Read in the files |
| Position axis | The angle of the population vector over the 16 wedges, one volume each 0.070 to 0.129 s | Computed by the scout |
| Amplitude axis | The vector's length over the summed fluorescence, and the mean fluorescence over the wedges | Computed by the scout |
| Noise in darkness | The phase steps a median of 8.8 to 23.6 degrees a volume, and the mean fluorescence varies with a coefficient of 0.13 to 0.20 in a window | Computed by the scout |
| Self-motion | The drift in darkness correlates with the panel's and the wings' turning between -0.09 and 0.09 in 0.45 s bins | Computed by the scout |

## 4. Trial counts

Counted in the files read: 120 bump-shifting trials in 4 of 13 sessions, 41 power trials in 2 of
21 and 40 control trials in 1 of 10, each with 3.5 s or more imaged after its light. Estimated from
file sizes: about 480 bump-shifting trials, about 400 control trials and very roughly 1,500 power
trials across the deposit. How many flies the sessions hold is not stated.

## 5. What the test would be

A proposal, in the project's terms. After a push the bump mostly returns to where the visual bar
held it before the light, 24 of 43 trials by 3.5 to 4.0 s with 8 staying at the lit site, and the
return does not follow the fly's turning. A bump that returns to a place an input set is a valley
set by an input, a cue-set well in the project's landscapes, the fly's form of cue_driven and not a
flat ring. The stepped powers of the power protocols are the graded push no mouse dataset held, so
the push's size against its effect, and a margin, can be read there. Every power tested in the two
power sessions read moved the bump to the second site, so the threshold, if there is one, lies below
4.8 and would need the sessions not yet read. The engine's fly slot would need a ring coordinate, a
push of set site and power, and a cue-set well whose centre the last visual input sets.

## 6. Traps

- Non-commercial licence only, and any shared copy of the data carries its terms.
- The paper refused, so protocols and figure numbers come from the deposit's code and files.
- Power is a setting with no unit, and the rule for the power sessions' trial powers is not stated.
- The ROI order is taken as the ring's and the spacing as even, neither stated in the deposit.
- The stored series are held within volumes, so a per-frame reading oversamples them.
- The bar sets the bump before each bump-shifting light and goes off just after it starts, so the
  place the bump returns to is a visually held one.
- Mean fluorescence falls after the light in the control as in the pushed flies, so the amplitude's
  fall is not specific to the push.
- How many flies the sessions hold is not stated.

## The three questions

0. Shape: in Kim's pushes the bump returns to where the visual bar held it, a cue-set well, while
   Noorman 2024 found no discrete wells for the heading bump drifting in darkness without a prior
   bar. Read together they are consistent with a ring whose floor a recent input tilts toward
   one place, a reading to test and not a finding.
1. Graded perturbation with a recovery window: yes, stepped powers and 3.5 to 4.6 s imaged after
   each light.
2. A position axis and an amplitude axis: yes in form, per volume from 16 wedges.
3. The same animals through learning: no.
