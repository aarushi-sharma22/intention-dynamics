# Scouting note: Mussells Pires et al. 2024, Zenodo 10145317, for the fly slot

Written on 25 November 2026 on Aarushi's brief of the same day (D-266). Nothing is committed,
pushed or sent, no store is fitted, and the mouse engine, its tags and its tables are not touched.
The fly species slot stays empty until a lock. Steps 1 to 3 of the brief are the licence, the
download with the code record, and the inventory. Step 4, on neural positions only, runs under its
own spec after Aarushi's two readings, and step 5 is the verdict.

Sources read:

- the data record, 10.5281/zenodo.10145317, through Zenodo's public API,
  `zenodo.org/api/records/10145317`, saved with the download,
- its `README.md`, read first, and `source_data.xlsx`, read as XML with Python's standard library,
- `processed_data.zip`, its central directory and the folders extracted from it, the HDF5 files
  read through h5py with the column names taken as strings from the pickled attributes and
  nothing unpickled,
- the code record, 10.5281/zenodo.10232698, version 1.0.0, through the same API, its archive read
  as text and never run,
- the paper, as quoted in `docs/bio/scouting_fly_central_complex.md` (its S7), not read again here.

Every number is the deposit's unless it is marked as the paper's or the code's.

## 1. The licence

The data record's licence, verbatim, read on 25 November 2026: "cc-by-4.0", open access, the
record published on 16 November 2023 and last modified on 5 February 2024. The code record's
licence, read the same day: "cc-by-4.0", open access, published on 30 November 2023 and last
modified on 5 February 2024. The archive inside the code record carries its own `LICENSE`, the
MIT licence, "Copyright (c) 2023 pmussp". The gate is passed, and the scout continues.

The deposit is processed data. Its README: "Raw data are not uploaded for reasons of space, but can
be made available upon request." The code's README says the same: the pipeline starts from the
raw axon binary files and registered two-photon images, which "have not been made available online
due to the relatively large amount of space that would be required to store them, but can be made
available upon request." Every derived quantity below is therefore recomputed from the deposited
fluorescence and behaviour, by the code's own rules where it has them.

Westeinde et al. 2024 deposits no data: "The datasets generated and/or analysed during the current
study are available from the corresponding author on reasonable request" (its S10 in the earlier
note). It is not available to this project. Kim et al. 2017 stays the ring-attractor baseline
(`docs/bio/scouting_fly_kim2017.md`).

## 2. The download and the code record

Into `data/raw/mussellspires2024_scout/` under the data root the other scouts used, outside git,
each record in its own directory with its API record beside it:

| record | file | bytes | MD5, Zenodo's and ours | SHA-256 |
|---|---|---|---|---|
| 10145317 | `README.md` | 453 | 462b5afa413f4d81af062e96f3409308, matching | 5386155a80667787cbf66c791d62b1ed216d851db84fa31c0da8f8fc12310679 |
| 10145317 | `source_data.xlsx` | 526,695 | df2a84a05aaa703fbcf558553581191f, matching | 8d4a4775d2d39e8763f4fd7dd3abd801d7fc13a893e07ef4969a6b15fd1ac838 |
| 10145317 | `processed_data.zip` | 27,034,052,162 | 118707ee8bcf956af08d8ed2cca9f5cd, matching | ce36a6c9b9b076cda81e150e188b704b94154b5b9b6047d823e7cf55861feada |
| 10232698 | `Converting_allo_goal_to_ego_steering-v1.0.0.zip` | 11,993,797 | 31403be3aebb5901f787ffca6889e17b, matching | 27390ddc1239fe23dba89b5b8a935298328e996bcad88c47c10b0f6a58608c57 |

The brief's stop, "If anything is over 40 GB in all, stop and report", is on the download, as
Aarushi ruled on 25 November 2026 (D-266), and the 27 GB passes it. The zip took 2,924 s. Unpacked
it would hold 48,486,067,379 B in 819 members, over the stop's size and over the disk's free
room, so only the two imaging folders step 4 uses are extracted, 443,043,636 B into
`zenodo_10145317/extracted/` by `scripts/bio/scout_mussellspires2024_extract.py`, and the rest is
inventoried from the zip's central directory and from each folder's `summary.csv` and `README.md`
read inside the zip. The electrophysiology stays unextracted, its presence and size recorded
below, since the PFL3 comparator is a later question.

On 26 November 2026 at 14:21 UTC, by Aarushi's ruling, `processed_data.zip` was deleted from the
data root to make room for the Kim 2017 and Kim 2019 scouts. The two folders step 4 used stay
extracted, 180 files, the zip's MD5 and SHA-256 stand in the table above, and Zenodo holds it for
any download again.

### The README

The data README in full says that `processed_data.zip` holds "minimally processed data for
behaviour and physiology experiments (i.e., 50 Hz behaviour timeseries, *F* timeseries for imaging
ROIs etc.)", "z-stacks for immunohistochemistry" and "csv files with values from fits to data",
that `source_data.xlsx` "contains data for scatter plots and tunning curves in main figures and
extended data figures", and that raw data are on request, as quoted above.

`source_data.xlsx` holds 45 sheets, one per plotted panel, from `Fig_1o` to `ED_Fig_11g_during`.
The ones that touch the experiments scouted here are `Fig_1o`, one mean per fly of the bump's phase
change in the bar jumps, `ED_Fig_1a`, each fly's circular correlation of phase with the bar,
`ED_Fig_2f_epg_fc2`, the goal of each menotaxis bout per fly, `ED_Fig_2i_epg_fc2`, each fly's mean
distance to the goal after the jumps of each sign, `ED_Fig_3e` to `ED_Fig_3q`, the EPG and FC2
bump amplitudes against walking and menotaxis strength, `Fig_2g` and `ED_Fig_4d`, the stimulation's
effect on heading per fly and on fluorescence by distance from the light, and `ED_Fig_4h`, one row
per light with its fly, recording, site and the mean phase and heading under it.

### The code record

The archive unpacks to the repository `MaimonLab/Converting_allo_goal_to_ego_steering` at tag
v1.0.0. One notebook per dataset makes every figure, from the analysis modules beside it, and
some fits come from MATLAB with their output written into the Python:

| notebook | figures | analysis module | processed folder it reads |
|---|---|---|---|
| `EPG_FC2.ipynb` | Fig. 1 | `epg_fc2_im.py` | `EPG_FC2_imaging` |
| `FC2_stimulation.ipynb` | Fig. 2 | `fc2_stim.py` | `FC2_stimulation` |
| `PFL3_ephys.ipynb` | Fig. 3 | `pfl3_ephys.py` | `PFL3_ephys` |
| `Model.ipynb` | Fig. 4 | `model.py` | none, with MATLAB `ModelLAL.m` for Fig. 4f and `ModelSchematic.m` for Fig. 4c to e |
| `PFL3_LAL_imaging.ipynb` | Fig. 5a to d | `pfl3_im.py` | `PFL3_LAL_imaging` |
| `PFL3_LAL_stimulation.ipynb` | Fig. 5e to h | `pfl3_stim.py` | `PFL3_LAL_stimulation` |
| `Wind_task.ipynb` | Fig. 6 | `wind_task.py` | `Wind_task` |
| `EM.ipynb` | Extended Data Fig. 5 | `em.py` | none, the connectome through neuprint |

The shared modules are `read_data.py`, which builds a recording from the raw files, `functions.py`,
the circular helpers, `analysis_plot.py`, trials, menotaxis bouts and offsets, `behaviour.py`, the
behaviour-only analyses, and `plotting_help.py`. The remaining MATLAB files fit Fig. 3f
(`RateFit.m`), Extended Data Figs. 6d, 9c and d, 9f and 11h. The environment is Python 3.6.

Each module ends with `save_processed_data`, which wrote the deposit. That is why the deposit's
layout follows the code: per recording, an `_abf.h5` with the behaviour columns `t`, `heading`,
`side`, `forw`, `xstim`, `stimid` and `temp`, and an `_im.h5` with `t` and the raw fluorescence of
each ROI, plus each ROI's share of the stimulation light and the light's site in the stimulation
experiments, and per folder a `summary.csv` of genotype, recording and fly. The code's own
counts of flies and recordings, from the literal lists in each module's `load_data`:

| dataset | line | flies | recordings |
|---|---|---|---|
| EPG and FC2 imaging, FC2 | VT065306-AD-VT029306-DBD, 9 flies with sytGCaMP7f and 6 with GCaMP7f | 15 | 27 |
| EPG and FC2 imaging, EPG | 60D05 | 9 | 16 |
| FC2 stimulation, CsChrimson | VT065306-AD-VT029306-DBD-sytGC7f-Chr | 16 | 30 |
| FC2 stimulation, control | VT065306-AD-VT029306-DBD-sytGC7f | 10 | 17 |
| PFL3 imaging | | 10 | 18 |
| PFL3 stimulation | PFL3 CsChrimson, control, PFL1 CsChrimson | 10, 7, 7 | 10, 7, 7 |
| PFL3 electrophysiology | | 31 cells | 31 |

The EPG and the FC2 bumps were imaged in different flies, the EPG bump in the protocerebral bridge
of 60D05 flies and the FC2 bump in the fan-shaped body of the split line. No fly carries both.

## 3. The inventory

Read by `scripts/bio/scout_mussellspires2024.py`, `scout_mussellspires2024_bouts.py` and
`scout_mussellspires2024_table.py`, with the records in `reports/bio/mussellspires2024_scout/`
(`inventory.json`, `bouts.json`, `zip_summaries.json`, `recordings_table.md`). The deposit holds two
file layouts. The behaviour files and the EPG and FC2 imaging files are pandas' fixed layout, whose
column names are plain strings, and the stimulation imaging files are its table layout, whose
names sit in pickled attributes and were read as strings. Nothing was unpickled.

### The experiments present

The zip's top folder `shared_data/` and its own README name seven experiments, and a folder
`model_and_fit_csv/` beside it holds 8 small CSV files of the MATLAB fits (Extended Data Figs. 6d
and 9d, Fig. 4f). Flies and recordings from each folder's `summary.csv`, or from the files where it
has none:

| folder | figure | line, as the folder names it | flies | recordings | bytes unpacked | extracted |
|---|---|---|---|---|---|---|
| `EPG_FC2_imaging` | Fig. 1 | VT065306-AD-VT029306-DBD, FC2 | 15 | 27 | 193,333,936 | yes |
| | | 60D05, EPG | 9 | 16 | 117,551,680 | yes |
| `FC2_stimulation` | Fig. 2 | VT065306-AD-VT029306-DBD-sytGC7f-Chr | 16 | 30 | 84,304,062 | yes |
| | | VT065306-AD-VT029306-DBD-sytGC7f, no CsChrimson | 10 | 17 | 47,847,645 | yes |
| `PFL3_ephys` | Fig. 3 | VT000355-AD-VT037220-DBD, 31 cells: PFL3 15 left and 6 right, PEG 7 left and 3 right | 31 cells | 31 | 20,840,643,384 | no |
| `PFL3_LAL_imaging` | Fig. 5a to d | 57C10-AD-VT037220-DBD | 10 | 18 | 103,987,232 | no |
| `PFL3_LAL_stimulation` | Fig. 5e to h | VT000355-AD-VT037220-DBD-Chr-GC7f, SS02239-Chr-GC7f, VT000355-AD-VT037220-DBD-GC7f | 10, 7, 7 | 10, 7, 7 | 24,205,428 | no |
| `Wind_task` | Fig. 6 | ten folders, TNT_E and TNT_Q silencing in two lines, shibire in three, and a no-wind control | 332, one file a fly | 332 | 2,119,149,156 | no |
| `IHC` | Extended Data Figs. 1 and 11 | GFP 8, MCFO 2 and TNT 69 z-stacks, `.lsm` | | 79 stacks | 24,955,011,458 | no |

The PFL3 electrophysiology holds per cell a 50 Hz file of behaviour, spike-removed Vm and spike
rate, and a 10 kHz file of Vm and binary spikes. The wind task is behaviour only, one file a fly
on two rigs, with the wind's command and servo signals in place of the imaging. One wind file in
`57C10_AD_VT037220_DBD_TNT_E_rep1` ends in `.hdf5` against the others' `.h5`, recorded and not
chased.

### The signal

Raw fluorescence, the mean pixel value of each ROI, never dF/F, in two channels: `c1` GCaMP and
`c2` tdTomato. No bump position is in the deposit. Every phase has to be read from the columns,
and the code's rule for it is in the derived quantities below.

| set | ROIs in c1 | tdTomato in c2 | frames a recording | imaged | frame period | rate |
|---|---|---|---|---|---|---|
| FC2, no light | 16 fan-shaped body columns | in the 16 recordings of flies 1 to 9, sytGCaMP7f, and all empty in the 11 of flies 10 to 15, GCaMP7f | 7,600 | 1,535.5 s | 0.1983 to 0.1987 s | 5.03 Hz |
| EPG, no light | 16 bridge glomeruli, 2 to 17, the outer two absent as the README says | in the 5 recordings of flies 1 to 3, empty in the other 11 | 7,600 | 1,535.5 s | 0.1986 to 0.1989 s | 5.03 Hz |
| FC2 stimulation, both lines | 16 fan-shaped body columns, sytGCaMP7f | in every recording | 3,200 | 962.7 s | 0.2973 to 0.2975 s | 3.36 Hz |

The paper gives 4.95 Hz without light and 3.32 Hz under stimulation (its S7), against 5.03 Hz and
3.36 Hz measured here. Every frame's `t` is the behaviour clock's time at the frame. No GCaMP value
is missing in any recording.

### The behaviour traces

Every recording has an `_abf.h5` at 50 Hz, 50.26 Hz in the stimulation set and 50.49 Hz without
light, with `t`, `heading`, `side` and `forw`, the ball's yaw, roll and pitch rotation in degrees
wrapped to plus or minus 180, `xstim`, the bar's position on the arena in degrees, `stimid`, a
voltage marking when the bar is in open loop, and `temp`, the bath temperature, 24.6 to 29.3 °C. No
velocity, angular velocity or path is in the files. The code makes them from these channels
(below). The behaviour starts 3.1 to 14.5 s before the first frame and runs past the last frame by
2 to 943 s, past 30 s in 12 recordings, so every behaviour-derived quantity is cut to the imaging
span before it is used.

### The stimulation records and the bar jumps

Lights, in the `_im.h5` of the stimulation set: `stim_pos` per frame, `A`, `B` or `inter-trial`,
and `fb_roi_X_photostim`, the share of column X's pixels inside the light. Every recording of both
lines holds 10 lights, 5 at A and 5 at B alternating from A, the first at 62.3 s (61.7 to 65.6 s),
each 100 frames (99 to 116), 30.1 s (29.8 to 34.9 s), with 60.0 s (59.9 to 60.2 s) between them, the
light covering 5 columns (4 to 7). Every column's share is zero on every inter-trial frame, so the
first frame after a light is clean of it. 300 lights in the CsChrimson flies and 170 in the
control flies. The light's power is not in the files. The paper gives about 50 mW (its S7).

Bar jumps, in `stimid` of the behaviour without light: 3.3 V for 98.6% of samples, closed loop,
10.0 V for a jump of plus 90° and 6.7 V for minus 90°, the code's map taking values strictly
between 9 and 11 and between 5 and 8. Every one of the 43 recordings holds 5 jumps of each sign,
1.99 s each, so 270 jumps in the FC2 flies and 160 in the EPG flies. The stimulation set's
`stimid` stays at 0.0 V, so it holds no bar jumps.

### Per recording

Every recording of a set has the same frames, duration and protocol, so the full table of 90 rows
is in `reports/bio/mussellspires2024_scout/recordings_table.md`: line, fly, recording, frames,
seconds imaged, frame period, tdTomato, bouts, seconds in bouts, jumps of each sign and lights at
each site. In short: each FC2 or EPG recording is 1,535.5 s with 5 jumps of each sign and no light,
and each stimulation recording is 962.7 s with 5 lights at each site and no jump.

### The stable stretches, rebuilt and checked

The authors' menotaxis bouts are rebuilt from the behaviour alone by the code's rule (below), with
the simplification written here, and checked before any use against the 169 bout goals the
authors deposited in `ED_Fig_2f_epg_fc2`, as Aarushi ruled. A first pass counted 170 and missed
three goals by 3° to 15°. Each miss was a bout crossing the imaging span's end or lying wholly past
it, since the authors class and average on imaging frames only. With bouts cut to the imaging span
and those without a frame dropped, all 17 flies with bouts match the authors' count, 169 bouts of
169, and every goal lies within 1.0° of theirs, a median of 0.42° for each fly's largest
difference. The rest is their averaging over imaging frames against the 50 Hz samples here. The
rule is used from here on.

| set | flies with bouts | bouts | bouts per fly | median bout | in bouts within imaging |
|---|---|---|---|---|---|
| FC2, no light | 10 of 15 | 54 | 0 0 0 0 0 1 1 3 3 4 5 5 7 11 14 | 111 s, 37 to 813 | 128.3 of 691.0 min, 18.6% |
| EPG, no light | 7 of 9 | 115 | 0 0 3 4 5 11 19 29 44 | 51 s, 21 to 338 | 128.0 of 409.5 min, 31.3% |
| FC2, CsChrimson | 14 of 16 | 72 | 0 0 1 1 1 1 1 1 2 4 4 7 9 10 15 15 | 59 s, 24 to 350 | 86.2 of 481.4 min, 17.9% |
| FC2, control | 8 of 10 | 15 | 0 0 1 1 1 1 2 2 3 4 | 102 s, 47 to 220 | 27.8 of 272.8 min, 10.2% |

In the FC2 flies without light, 33 of the 54 bouts are in the 6 GCaMP7f flies, 10 to 15, and 21
in the 9 sytGCaMP7f flies, of which flies 3, 4, 7, 8 and 9 hold none.

### The authors' derived quantities, and how the code computes each

None of these is in the deposit. Each is computed by the code from the deposited columns, and the
scout can recompute each.

| quantity | how the code computes it | where |
|---|---|---|
| dF/F0 per ROI | (F less F0) over F0, F0 the mean of the ROI's lowest 5% of frames over the recording | `read_data.ROI.normalize_over_time` |
| FC2 phase and amplitude | the population vector of the 16 columns' dF/F0: each frame less its minimum, divided by its sum, as weights on unit vectors at the column centres, the angle in degrees and the length from 0 to 1 | `ROI.get_pva`, `FanShapedBody.process_data` |
| EPG phase | the Fourier phase at a period of 8.5 glomeruli over bridge glomeruli 2 to 17, with its power, and beside it a population vector on the 16 ellipsoid body wedges the glomeruli map to | `Bridge.process_data`, `get_eb_proj` |
| bump size | the mean dF/F0 over the ROIs, and the maximum less the minimum, per frame | `process_data` |
| phase offset | per recording, the circular mean of phase less bar position over frames with the bar within 135° of the front and forward speed above 1 mm/s, subtracted to give `phase_offset_subtracted`, and in the stimulation set over frames between lights only | `analysis_plot.subtract_offset` |
| velocities | forward, side and heading velocity, the gradient of each unwrapped channel times the sampling rate, the ball's degrees converted to mm at 7.9375 mm diameter, and their centred 0.5 s boxcar means | `read_data.Walk` |
| 2D path | integrated from forward and side velocity with the bar position as heading | `Walk` |
| menotaxis bouts and their goals | the path simplified by Ramer, Douglas and Peucker at 25 mm, each segment longer than 200 mm a bout, its goal the circular mean of the bar position over its samples walking above 1 mm/s | `analysis_plot.get_fixation_events_df`, parameters in `EPG_FC2.ipynb` |
| menotaxis strength | the mean vector length and direction of the bar position over sliding windows of 30, 60 and 120 s of walking samples, `r_30`, `r_60` and `r_120` | `analysis_plot.get_sliding_mean_vector` |
| bar-jump trials | runs of `stimid` strictly between 9 and 11 for plus 90° and between 5 and 8 for minus 90°, padded 30 s. Per jump: the bar's position during it, the goal as the bar's circular mean over the 5 s before, the bar's mean 5 to 10 s after and its distance from that goal, forward speed and the bar's circular spread before and after, the phase zeroed to its mean over the 1 s before, its mean over 1 to 2 s after, and the mean amplitude over the jump's 2 s | `epg_fc2_im.get_bar_jump_trials` |
| the jumps used in Fig. 1 | the bar within 135° of the front during the jump, the fly back within 45° of its goal after, the mean amplitude above 0.3, and the jump inside a menotaxis bout | `EPG_FC2.ipynb` |
| circular correlation | per fly, phase against bar position over walking frames with the bar within 135° of the front | `epg_fc2_im.get_corr_df` |
| the light's site | `photostim_phase`, the population vector of the 16 columns' shares inside the light | `fc2_stim.extra_pre_processing` |
| stimulation trials | each light padded 60 s. Per light: the mean FC2 phase and mean bar position over its 30 s on walking frames, the most lit column, and the heading zeroed to the fly's mean heading under the light at site A | `fc2_stim.get_photostim_trials` |

### What the mouse checklist asks that the fly lacks

Read against the Phase 1a gate's checklist (#92) and against what the mouse instrument used from
each mouse dataset, plainly:

| the mouse has | the fly deposit |
|---|---|
| Trials with one timeline, sample, delay and go cue, and a read at the delay's end | No trials. 25.6 or 16.0 minutes of continuous walking, with lights or bar jumps on a fixed clock. Any window is cut by rule, a bout, a light or a jump. |
| An instructed side on every trial, so the axis is trained on two classes and its ends sit at plus and minus 1 | No instruction. The goal is the fly's own, a continuous angle. The ring needs no training, since its phase is read by the population vector, but there are no two classes to fix its scale, and the two written sites A and B are the nearest thing, in the stimulated flies only. |
| An outcome on every trial, correct or incorrect, for a score half | No outcome. Heading is continuous. The authors' nearest, the fly back within 45° of its goal after a jump, is a behavioural class per jump, and the brief keeps it as counts. |
| Units recorded together, at least 40 by decision 5, as single units | 16 ROIs a fly, each pooling many neurons of one cell type. No single cells, and no count of cells per ROI. |
| 50 ms bins | 0.199 s frames without light and 0.297 s under stimulation, 4 and 6 mouse bins. |
| Silenced or pushed trials with onset and duration recoverable per trial | Yes. Every light's frames are labelled with their columns, and every jump's samples are marked in `stimid`. |
| Pushes graded in size, the margin read across a series | No. One light power at two sites, and jumps of one size, 90°, in two signs. |
| Undisturbed trials beside the pushed ones, for the drift | Yes, in different flies: the 43 recordings without light hold no light at all. In the stimulated recordings every inter-trial frame lies within 60 s of a light, and the paper suspects the imaging laser alone may drive CsChrimson (its S7). |
| A store on a line, two wells and a hill | A ring. Whether it has preferred places is the question this scout asks whether the data can answer. |
| The same push channel and readout in the same animal | No. EPG and FC2 are in different flies, and the lights and the bar jumps are in different flies. The two push channels never meet in one fly. |
| A data dictionary from the files' own fields | Yes, each folder's README gives every column, and this note records where the files differ from it. |

### Traps

- Two file layouts in one deposit, fixed for the behaviour and the unlit imaging and table for the
  stimulation imaging, whose names sit in pickled attributes.
- The behaviour runs past the imaging by up to 943 s, and bouts must be cut to the imaging span to
  match the authors (above).
- The tdTomato channel is empty in 22 of the 43 unlit recordings, all of flies 10 to 15 of FC2 and
  4 to 9 of EPG.
- The two FC2 indicators, sytGCaMP7f in flies 1 to 9 and GCaMP7f in 10 to 15, hold very different
  amounts of menotaxis, 21 bouts against 33.
- The frame rates measured, 5.03 Hz and 3.36 Hz, differ from the paper's 4.95 Hz and 3.32 Hz.
- The EPG phase the authors use is a Fourier phase over the bridge, not the population vector the
  brief asks for, so the two are reported side by side.
- The imaging laser may itself drive CsChrimson (the earlier note's S7), which falls on every
  inter-trial window of the stimulated flies.
- Raw data are on request only.

## 4. The one question

Run on 25 November 2026 under the spec Aarushi approved at her second reading (D-266,
`docs/bio/2026-11-25_d266_mussellspires2024_scout_spec.md`), by
`scripts/bio/scout_mussellspires2024_step4.py`, in under two minutes, with the record in
`reports/bio/mussellspires2024_scout/step4.json`. Neural positions only. No position is set against
behaviour on any light, jump or bout. Two checks outside the spec, each the rule's own rate by
chance, were run after by `scout_mussellspires2024_checks.py` (`checks_outside_spec.json`), and
Aarushi kept both after the run as the chance rates of their rules, each beside the share it
tests. Every interval is over 1,000 resamples of flies.

After the run, on seeing the figures, Aarushi ruled that for EPG the authors' Fourier phase is the
primary read and the population vector sits beside it, since the vector understates the jump
movement in some flies. The approved spec read EPG by the population vector first, as the brief
asked. By her further ruling the EPG rows of 4a, 4b and 4d and the sham-onset check were recomputed
on the Fourier phase before #221's merge, the amendment D-267
(`scripts/bio/scout_mussellspires2024_epg_fourier.py`, `step4_epg_fourier.json`). Step 4 ran again
unchanged with only EPG's phase swapped, the amplitude, its floor and the readability mask staying
the vector's, and every number outside EPG came out identical to the spec's run. The EPG rows below
give the Fourier phase first and the population vector beside it, as the spec ran it, and the
ruling applies from here on, to the instrument and to any lock.

### 4a. Reading the goal

| set | frame | ROIs or units | flies read | R (deg² or units²) | square root of R | as a share of the largest separation | sigma (per √s) | one-frame jitter | floor | lightless frames under the floor |
|---|---|---|---|---|---|---|---|---|---|---|
| FC2, no light | 0.199 s | 16 columns | 10 of 15 | 49.4 (41.0 to 67.1) | 7.0° (6.4 to 7.9) | 0.039 of 180° | 11.5° (9.4 to 15.1) | 11.0° | 0.34 (0.32 to 0.38) | 34% (17 to 64%) |
| EPG, no light, Fourier phase | 0.199 s | 16 glomeruli | 7 of 9 | 145 (98 to 262) | 12.1° (9.9 to 16.2) | 0.067 | 26.9° (24.9 to 30.3) | 15.5° | 0.47 (0.40 to 0.51) | 6% (1 to 15%) |
| EPG, no light, population vector as the spec ran | 0.199 s | 16 wedges | 7 of 9 | 126 (84 to 180) | 11.2° (9.1 to 13.4) | 0.062 | 25.9° (22.3 to 27.6) | 14.6° | the same | the same |
| FC2, control | 0.297 s | 16 columns | 7 of 10 | 240 (167 to 384) | 15.5° (12.9 to 19.6) | 0.086 | 5.2°, no sigma in 3 flies | 22.7° | 0.32 (0.28 to 0.34) | 55% (29 to 88%) |
| FC2, CsChrimson | 0.297 s | 16 columns | 1 of 16 | 111 | 10.5° | 0.058 | no sigma | 14.7° | 0.30 (0.28 to 0.51) | 87% (21 to 93%) |
| Chen 2021 | 0.05 s | 127 units | 135 sessions | 0.542 | 0.74 | 0.37 of 2 | 0.893 | | | |
| Inagaki 2019 | 0.05 s | 48 units | 21 sessions | 1.83 | 1.35 | 0.68 of 2 | 1.66 | | | |

The fly's numbers are medians over flies, the floors and shares medians over recordings with their
range. Without light the FC2 phase is read to a reading error of 7.0°, 0.039 of the half ring,
against the mouse's 0.37 and 0.68 of the gap between its trained ends, so the ring's goal is read
about ten times more finely for its range than the plan, and its multi-lag line is positive in
every fly. Its lags of 1 to 8 frames span 1.6 s against the mouse's 0.4 s. The EPG phase reads to
12.1° on the authors' Fourier phase, 11.2° on the population vector, and its floor removes 6% of
frames. The FC2 phase without light loses 34% of each recording's
frames under the floor, 25% of its stable frames, and the authors' 0.3 would remove 26%.

Under the stimulation protocol the bump cannot be read between the lights. The lights mark 31% of
each stimulation recording unreadable, and 87% of the rest of a CsChrimson recording and 55% of a
control recording fall under the floor, so a median 91% of a CsChrimson recording and 69% of a
control recording cannot be read. The CsChrimson flies' bump between lights is low, a median
amplitude per fly over its frames outside the lights of 0.16 to 0.24 in 14 of 16 flies, against
0.25 to 0.38 in 9 of the 10 control flies. Only one CsChrimson fly has the 100 readable
stable frames outside the lights and the 30 s after them that its own R needs, so the other 15 take
the control flies' median, 240 deg², as the spec sets. The control flies' R rests on 70 to 234
frames each, and three of them have no sigma.

The replication of the authors' reading, an instrument check and not a test, used for nothing
else. Per fly, the circular correlation of phase with bar position by their rule, against their
`ED_Fig_1a`:

| line | flies | ours less theirs, median and range | the population vector instead |
|---|---|---|---|
| FC2 | 15 | 0.000, from -0.006 to 0.043 (fly 3, 0.522 against 0.479) | the same phase, the same values |
| EPG | 9 | 0.001, from 0.000 to 0.003, on their Fourier phase | lower in 6 flies, fly 8 0.39 and fly 4 0.72 against 0.86 and 0.92 |

The FC2 read is theirs. The EPG population vector on the 16 wedges is a worse read of the heading
than the authors' Fourier phase in some flies, which matters for 4d below.

### 4b. Drift

| lag | FC2 phase | heading, FC2 flies | EPG phase, Fourier | EPG phase, vector | heading, EPG flies |
|---|---|---|---|---|---|
| 0.2 s | 123 (84 to 156) | 296 (192 to 365) | 243 (224 to 375) | 214 (170 to 271) | 272 (184 to 326) |
| 1.0 s | 222 (172 to 380) | 1,009 (737 to 1,235) | 1,132 (881 to 1,307) | 924 (762 to 968) | 890 (550 to 1,070) |
| 3.2 s | 437 (313 to 990) | 1,728 (1,089 to 2,122) | 2,268 (1,891 to 2,762) | 1,871 (1,497 to 2,325) | 1,713 (987 to 2,319) |
| 8.9 s | 564 (425 to 727) | 1,825 (1,081 to 3,605) | 4,667 (2,442 to 6,012) | 4,224 (2,131 to 4,891) | 3,800 (1,754 to 4,774) |
| 20.9 s | 431 (284 to 859), 8 flies | 1,686 (1,162 to 2,195) | 8,024 (2,487 to 14,334) | 7,792 (2,243 to 13,270) | 8,188 (2,173 to 12,380) |
| 39.3 s | 612 (359 to 1,084), 5 flies | 1,501 (1,233 to 3,543) | 4,139 (1,587 to 15,504), 6 flies | 2,901 (1,561 to 15,338), 6 flies | 2,728 (2,197 to 14,375) |
| 60 s | 899, 2 flies, not read | 3,493, 2 flies, not read | 385 (214 to 3,294), 5 flies | 319 (97 to 3,236), 5 flies | 1,015 (24 to 3,195) |

The variance of the change in square degrees, the median over flies. The FC2 phase's variance grows
from 123 deg² at one frame to about 550 by 7 to 9 s and stays between about 400 and 600 to 39 s,
a spread of about 23°, while the heading's in the same stretches grows to about 1,600 by 3 s, a
spread of 40°, and stays there. Within the authors' stable stretches the goal bump wanders less
than the heading at every lag. Only 2 FC2 flies have runs that reach 60 s, so the spec's rule for
the lag at which the variance stops growing cannot be read for FC2, and the flattening from about
7 s is a description, not the rule's reading. In the EPG flies phase and heading run together, as
a compass should, to about 8,000 deg² at 21 to 26 s, then fall, since only the runs with the
steadiest heading reach the longest lags. The rule, applied as written, puts the EPG phase's and
the heading's stop at the first lag, because the interval at 60 s, from 5 flies, holds every
shorter lag's value. That is the long lags' selection and not a plateau, and it is not read as one.

### 4c. Landings after the direct push

The pushes are 30 s lights, and the landing is the phase at the first frame after the light ends.

| | CsChrimson, site A | CsChrimson, site B | control, site A | control, site B |
|---|---|---|---|---|
| lights, flies | 150, 16 | 150, 16 | 85, 10 | 85, 10 |
| landings readable | 58 | 46 | 37 | 38 |
| confirmed by amplitude | 42 | 28 | 28 | 28 |
| first frame's amplitude over the pre-light mean | 0.73 (0.57 to 0.99) | 0.72 (0.52 to 0.91) | 0.76 (0.47 to 1.01) | 0.75 (0.54 to 1.01) |
| landing less the site, median | -17° (-33 to 0) | 10° (-8 to 30) | 44° (-47 to 83) | -35° (-112 to -3) |
| landing less the pre-light goal, median | 38° (-36 to 58) | -6° (-33 to 24) | -4° (-29 to 29) | -15° (-29 to 11) |
| pre-light goal to site, median distance | 111° | 87° | 83° | 84° |
| D-260's share, lights 45° or more apart | 0.78 (0.57 to 0.89) | 0.54 (0.39 to 0.80) | -0.07 (-0.60 to 0.19) | -0.02 (-0.17 to 0.26) |
| share in the 0.25 to 0.75 band, by point and by interval | 22 and 0 | 14 and 2 | 7 and 1 | 2 and 0 |
| seconds to settle, median | 2.1 (1.5 to 3.1) | 3.0 (1.5 to 5.5) | 2.4 (1.2 to 5.4) | 6.2 (0.6 to 11.6) |
| settled phase less the pre-light goal, median | 4° | -3° | -8° | -11° |
| classed lights, apart | 135, 15 | 110, 40 | 63, 22 | 59, 26 |
| returns, holds, neither | 130, 1, 4 | 100, 2, 6 | 55, 1, 7 | 53, 0, 6 |

Over both sites: on the 85 CsChrimson lights at least 45° from the pre-light goal with a readable
landing, the landing sits a median share of 0.69 (0.54 to 0.82) of the way from the fly's goal
before the light to the written site, quartiles 0.42 and 0.91, against -0.03 (-0.17 to 0.21) on the
54 control lights. The median distance from the site at the first clean frame is 29° in the
CsChrimson flies and 90° in the controls. The light moves the bump in the CsChrimson flies and not
in the controls. After the light, the phase returns: 230 of 245 classed CsChrimson lights, 94%
(93 to 97%), come back within 1.96 times the square root of R of the pre-light goal within the
60 s gap, 3 hold at the site, 10 do neither and 2 have no readable settled phase, and the settled
phase sits a median 0.1° from the pre-light goal. The controls, which the light did not move, return
on 89% (81 to 96%). Read against the controls by the spec's medians of signed differences, the
CsChrimson landing less the pre-light goal exceeds the controls' by 29° (5 to 44) over both sites,
and per site the landings less the site differ by -62° at A (-108 to 16) and 45° at B (13 to 133).
As distances, the median landing lies 29° from the site and 52° from the pre-light goal in the
CsChrimson flies, and 90° and 41° in the controls.

Two limits. Only 104 of 300 CsChrimson landings and 75 of 170 control landings are readable, the
first frame after the light being under the floor in the rest, and its amplitude is about three
quarters of the pre-light amplitude. And the return reading rests on a median 13% of readable
frames in a CsChrimson gap, against 43% in a control gap.

Outside the spec, kept by Aarushi as the chance rate of the return rule, beside the share it
tests. The same rule with the
pre-light goal replaced by its antipode, 180° away, a place nothing gives the phase a reason to
visit: 33% (21 to 45%) of CsChrimson lights and 51% (43 to 56%) of control lights come within the
bound of the antipode at some frame of the gap, against 94% and 89% of the pre-light goal. So the
return is far above what the rule gives by chance, and the chance rate is high, because with most
frames unreadable and the bound near 30° the five-frame mean passes through much of the ring in
60 s. The site itself is reached on 53% (43 to 64%) of CsChrimson lights after the light.

The distribution of goals, in the unlit FC2 flies, 54 stretches in 10 flies, 28,266 frames:

| test | stretches | U² | p | peaks at twice the uniform density |
|---|---|---|---|---|
| pooled, column frame, the reading of the landscape | 54 | 20.8 | 0.42 | none |
| pooled, bar frame, secondary, goals against the cue | 54 | 16.7 | 0.52 | none |
| per fly, own neural frame | 1 to 14 each | | 8 flies testable, 2 with p under 0.05, fly 2 (4 stretches, 0.045) and fly 15 (5, 0.0005) | 0 or 1 a fly, 6 flies with 1 |

In the column frame, the frame shared across flies, the 54 stretches sit where stretches placed
anywhere on the ring would, and so they do in the bar's frame. Two of eight testable flies place
their own stretches together, each such fly's one peak holding all its stretches, which is a fly
returning to one goal and not a place shared across flies. The test's power is set by 54 stretches,
and U² cannot see places a column apart. Beside it and in the same form, the stimulation set's
stretches outside the lights and the 30 s after: 15 in the control flies (column frame p 0.55, bar
frame 0.68) and 58 in the CsChrimson flies (0.48 and 0.28), on 1,088 and 951 frames.

### 4d. The input push

The FC2 and EPG bumps are in different flies, so every number here compares the FC2 flies with the
EPG flies, two populations, never two phases on one jump.

| | FC2 flies, +90° | FC2 flies, -90° | EPG flies, +90° | EPG flies, -90° |
|---|---|---|---|---|
| jumps, flies | 135, 15 | 135, 15 | 80, 9 | 80, 9 |
| readable | 116 | 107 | 72 | 74 |
| the phase moves beyond the read bound | 85, 73% (67 to 80) | 82, 77% (67 to 86) | 65, 90% (80 to 96) | 68, 92% (83 to 99) |
| beyond one square root of R, the brief's words | 96, 83% (76 to 89) | 93, 87% (81 to 93) | 65, 90% (79 to 96) | 68, 92% (84 to 99) |

Over both sizes the FC2 phase moves on 75% (70 to 80%) of readable jumps in the FC2 flies and the
EPG phase on 91% (84 to 96%) in the EPG flies, with median movements of 20° and 76°, the EPG
counts the same on the Fourier phase as on the vector. Flipped to the jump's sign, the median per
fly is 11° in the FC2 flies, from -10° to 29°, and 62° in the EPG flies on the Fourier phase, from
-1° to 107°, 65° on the vector, from 1° to 84°. By the authors' selection on the bar and the amplitude, with their phase, these
reproduce their `ED_Fig_3e` per fly within 5° in 13 of 15 FC2 flies, fly 1 by 7° and fly 3 by 5.2°,
and within 3° in all 9 EPG flies.
On the same readable jumps and the same rule, the Fourier phase moves on exactly the jumps the
vector does, 65 and 68, and its per-fly movement lies within 5° of the vector's in 7 of 9 flies, fly
5 reading 107° against 84° and fly 7 75° against 65°. The version of this note in #221's first
commit set the vector's 0.8° and 84° in flies 9 and 5 against the authors' 28° and 140°, which
compared the reads on different jumps, the authors' selected ones against every readable one, and
so overstated the difference. The Fourier phase is still the better heading read by the phase-to-bar
correlation of 4a, fly 8 reading 0.86 on it against 0.39 on the vector. The R of FC2 flies 3, 4, 7,
8 and 9 and EPG flies 1 and 9 is their population's median, as the spec sets.

Outside the spec, kept by Aarushi as the chance rate of the jump rule, beside the shares it tests:
the bound's rate with no jump. At sham onsets 30 s before
each jump, with the same windows, R and bound, the FC2 phase moves on 56% (48 to 63%) of 216 and the
EPG phase on 54% (45 to 63%) of 160 on the Fourier phase and 58% (51 to 65%) on the vector, by a
median 12° and 19°. The read bound leaves out the drift
over the 2 s between the windows' centres, about 16° at the FC2 sigma. Against that rate the jump
moves the EPG phase far more often and far further, and the FC2 phase somewhat more often and a
little further. By Aarushi's ruling after the run, any registered rule on the jumps carries the
drift over those 2 s in its bound, the read error alone being too narrow a bound for a phase that
drifts.

The authors' classes, counted beside and never joined per jump:

| | FC2, +90° | FC2, -90° | EPG, +90° | EPG, -90° |
|---|---|---|---|---|
| bar within 135° of the front | 98 | 94 | 56 | 58 |
| inside a menotaxis bout | 27 | 24 | 21 | 20 |
| mean amplitude above 0.3 | 106 | 101 | 78 | 80 |
| corrected, back within 45° of the goal | 44 | 44 | 45 | 26 |
| uncorrected | 91 | 91 | 35 | 54 |
| all four | 10 | 8 | 6 | 8 |

Aarushi saw the four figures on 25 November 2026 (D-37). Under D-267 the read error, the drift and
the bar-jump figures were redrawn with EPG on the Fourier phase and the vector beside it, the
landings figure unchanged, and Aarushi saw the redrawn three on 26 November 2026. They are in
`reports/bio/mussellspires2024_scout/figures/`: the read error beside the mouse's with the
amplitudes and floors (`d266_fig1_read.png`), the drift curves with the heading's
(`d266_fig2_drift.png`), the landings against the site and the pre-light goal with the return count
(`d266_fig3_landings.png`), and the bar-jump shares with the movement per fly
(`d266_fig4_bar_jumps.png`).

## 5. The verdict

- The goal can be read per frame: yes without light, and no between the lights. Without light the
  FC2 phase reads to 7.0°, 0.039 of the half ring against the mouse's 0.37, above a floor of 0.34
  that leaves 34% of each recording unreadable (17 to 64%), and the EPG phase to 12.1° on the
  authors' Fourier phase with 6% unreadable. Under the stimulation protocol the lights take 31% of each recording and the floor
  87% of the rest in the CsChrimson flies, so 91% of a CsChrimson recording cannot be read.
- The landscape's shape is testable on these data: yes for whether the ring holds a written place,
  and not yet for whether its floor has preferred places. The direct push moves the bump a share of
  0.69 of the way to the site against -0.03 in the controls, and the phase returns to its old goal
  after 94% of 245 classed lights, with 3 holds, against 33% for the rule by chance, on 13% of
  readable frames, which is not the flat ring's answer. The uniformity test reads
  54 stretches in 10 flies as stretches placed anywhere, p 0.42 in the column frame, a test too weak
  in stretches and too coarse in angle to say the floor is flat.
- The return after the light has two readings: a wall at the old goal, the store's valley pulling
  the phase back, or a reset by the ongoing heading, the fly still steering on its old goal and the
  heading channel writing that heading back into the goal once the light ends. Neural positions
  alone cannot tell them apart, and this is the first claim a lock would separate.
- Both push channels are present and readable: yes, in different flies. 300 lights in 16 CsChrimson
  flies, 104 landings readable, beside 170 control lights, and 270 bar jumps in 15 FC2 flies and 160
  in 9 EPG flies, 223 and 146 readable. The jumps move the EPG phase on 91% and the FC2 phase on 75%
  of readable jumps, against 54% and 56% at sham onsets.
- What a lock would look like: the fly held out, since a fly's recordings share its ROIs, its offset
  and its goals. Within each line a seed splits the flies into a fit and a score half, 8 and 8 of
  the CsChrimson flies, 5 and 5 controls, and the unlit FC2 and EPG flies the same way, the score
  half's list hashed before anything is read from it. On the fit half, before a rule is written:
  4c's landing share and return and hold shares against the controls and against the antipode's
  rate, 4d's moved shares against the sham onsets' rate in each population, and 4b's multi-lag R
  and sigma as the ring instrument's read. The stimulation set's readable share is a limit a lock
  would carry, since a score half of 8 CsChrimson flies holds about 50 readable landings.

A proposal and not a design, the instrument being a separate document after the scout. The ring
instrument would be the mouse's with its line closed into a circle. The drift that a spline on the
line gives the mouse would become a periodic spline on the circle, its knots evenly spaced and its
first and last joined, so that a flat ring, wells at any places and a single valley are all one
family, and the same grid filter would run on a circular grid, each step's transition wrapped at
plus and minus 180°. The read would be the population vector's phase with a reading error from the
multi-lag R, frames under the floor entering as missing reads rather than as reads with a large
error. What transfers unchanged: the multi-lag line for R and sigma (D-110, D-125, D-123), the
filter's grid and its forward pass, D-260's share and D-210's band read on the arc between two
places, the resampling over the unit held out, and the lock's split and hash. What does not: there
are no instructed ends, so the scale is the ring's own degrees, the hill between two wells becomes
whatever the periodic spline finds, and the comparator's read, PFL3, is a later question on the
electrophysiology left unextracted here.
