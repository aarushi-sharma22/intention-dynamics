# Data card: Inagaki, Fontolan, Romani and Svoboda 2019: silicon probe data

- Citation: Svoboda, Karel; Inagaki, Hidehiko (2019). Discrete attractor dynamics underlies persistent activity in the frontal cortex. Janelia Research Campus. Dataset. https://doi.org/10.25378/janelia.7489253.v3
- DOI: 10.25378/janelia.7489253.v3. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
- Downloaded 2026-10-12 by Aarushi Sharma. 60 raw files are listed in `data/manifest.json` under `inagaki2019/`.
- Built by `scripts/bio/build_data_cards.py inagaki2019` from the 54 processed sessions in `data/processed/inagaki2019/`. Each processed session's sidecar names its raw source file under `data/raw/inagaki2019/` and that file's SHA-256.
- Every number below comes from those files unless its sentence names another file. Derived quantities give their formula.

## 1. The experiment

Each of the 54 files holds one recording session from one of 15 mice. Each mouse ran a delayed-response licking task while a silicon probe recorded 2,062 units in total. Every trial passes through a sample epoch, a delay epoch and a go cue, whose start times are stored per trial (`Sample_start`, `Delay_start`, `Cue_start`). The trial type names the trial's side, left or right (`l_` or `r_`). The response label sorts each trial into correct, incorrect, no response or early lick for that side (docx). The files do not say what the sample stimulus was. The behaviour file names (`data_@sound_delay_taskobj_...`) and the `_no_sound` labels are consistent with a sound, which is an inference. On some trials light was shone on ALM. The trial type names it as `Bstim` (both hemispheres, by the docx) or as `Lstim` or `Rstim` (inferred to mean the left or right hemisphere). The SI tables name the genotype as PV-ires-Cre x Ai32 or PV-ires-Cre. In the fixed-delay files, the delay measured as `Cue_start - Delay_start` is between 2.0002 s and 2.0003 s over the 7,587 correct and incorrect trials. In the random-delay files, the same measure, rounded to 0.01 s, takes the values 0.3, 0.5, 0.6, 0.7, 0.9, 1.2, 1.8, 2, 2.4, 3.2, 3.6, 4, 5 s on correct and incorrect trials.

![Trial timeline](figures/inagaki2019_timeline.png)

*Timeline of one trial, by folder. Bars show the median start of the sample epoch (`Sample_start`), the median sample duration (`Delay_start - Sample_start`) and the median delay (`Cue_start - Delay_start`). The trials used are the correct and incorrect trials with all three timings stored: 7,587 in FixedDelayTask, 8,707 in RandomDelayTask/withPerturbation, 3,537 in RandomDelayTask/withoutPerturbation. The response window is not stored. The silencing window is not drawn, because its onset and offset are not stored per trial (T-I04). Source: `data/processed/inagaki2019/`.*

## 2. The data dictionary

Every field of the `unit` struct in the 54 session files. "Files" counts the files that contain the field. "Values seen" lists the distinct values over every unit of every file, for one-element fields with at most 6 of them. The example comes from the file named in the last column. "Source" says whether the meaning is documented by the authors or inferred here. Inferred meanings are marked inferred.

| field | MATLAB class | size in example file | files | units | meaning | example | values seen | source | example file |
|---|---|---|---|---|---|---|---|---|---|
| `unit` | struct | 1 x 23 | 54 of 54 | - | One element per sorted unit. Each file holds the units of one session. | (struct) |  | documented: docx: "Data is in “unit” structure. Each file contains data from each session." | HI124_020617_units.mat |
| `unit.SpikeTimes` | double | 10294 x 1 | 54 of 54 | s | The unit's spike times, on the clock of each spike's trial (T-I12). | 0.39824 |  | documented: docx: "Spike time in s". The clock is inferred from the example code (T-I12). | HI124_020617_units.mat |
| `unit.Trial_idx_of_spike` | double | 10294 x 1 | 54 of 54 | trial number, from 1 | The trial of each spike. | 1 |  | documented: docx: "Trial # of each spike" | HI124_020617_units.mat |
| `unit.Depth` | double | 1 x 1 | 54 of 54 | µm | Depth of the unit. The reference point is not stated. | 522.987 | more than 6 distinct values | documented: docx: "Depth of cell (um)" | HI124_020617_units.mat |
| `unit.SpikeWidth` | double | 1 x 1 | 54 of 54 | ms | Spike width, from the trough to the next positive peak or to where the spike ends. | 0.96 | more than 6 distinct values | documented: docx: "Spike Width of this unit (ms) it is from bottom peak to next positive peak or time point spike terminates" | HI124_020617_units.mat |
| `unit.FA` | double | 1 x 1 | 54 of 54 | fraction | False-alarm rate judged from inter-spike intervals, counting spikes within 2 ms of each other. | 0.00213737 | more than 6 distinct values | documented: docx: "False alarm rate judged based on ISI (spikes in +-2 ms)" | HI124_020617_units.mat |
| `unit.SNR` | double | 1 x 1 | 54 of 54 | ratio | Spike peak amplitude divided by the standard deviation of the mean-subtracted spikes. | 10.2033 | more than 6 distinct values | documented: docx: "SNR of spikes: Spike peak amplitude/std(mean subtracted spikes)" | HI124_020617_units.mat |
| `unit.Trial_info` | struct | 1 x 1 | 54 of 54 | - | Trial types and the unit's trial range. Apart from the range, it is identical in every unit of a file (checked by the loader). | (struct) |  | documented: docx lists the two documented subfields. | HI124_020617_units.mat |
| `unit.Trial_info.Trial_types` | cell | 1 x 489 | 54 of 54 | - | One string per trial. `l_n` and `r_n` are unperturbed left and right trials. `l_s_<stimulus>` and `r_s_<stimulus>` are perturbed. Random-delay files append `_dd_<n>`, where n / 100 equals `delay_dur` in seconds (T-I17). | l_n |  | documented: docx: "r_n (right lick no stim trials), l_n (left lick no stim trials)". The `_dd_` reading is inferred from `delay_dur` (T-I17). | HI124_020617_units.mat |
| `unit.Trial_info.Trial_range_to_analyze` | double | 1 x 2 | 54 of 54 | trial numbers | The first and last trial that contain a spike of this unit (T-I18). | 1 |  | documented: docx: "first and last trial containing spikes. Analyze between these 2 trias." | HI124_020617_units.mat |
| `unit.Behavior` | struct | 1 x 1 | 54 of 54 | - | Per-trial behaviour. It is identical in every unit of a file (checked by the loader). | (struct) |  | documented: docx lists its subfields. | HI124_020617_units.mat |
| `unit.Behavior.Trial_types_of_response` | cell | 1 x 489 | 54 of 54 | - | One outcome label per trial: CR, CL, IR, IL, NR, NL, EL_CR, EL_CL, EL_IR or EL_IL, where C is correct, I incorrect, N no response, EL early lick, and R or L the trial's side. Some trials have an empty label (T-I08). | CL |  | documented: docx: "CR: Correct R trials (ID=1)" and so on, "IR: Incorrect R trials (i.e. lick left for right trial)". | HI124_020617_units.mat |
| `unit.Behavior.Trial_types_of_response_vector` | double | 1 x 489 | 54 of 54 | code | The outcome label as a number, 1 to 10 in the docx order, and 0 for an empty label. The example-code comments give other meanings for 5 to 10, and the files follow the docx (T-I06). | 2 |  | documented: docx IDs, checked against the labels on every trial (T-I06). | HI124_020617_units.mat |
| `unit.Behavior.stim_trial_vector` | double | 1 x 489 | 54 of 54 | code | Stimulation type of each trial, with 0 for no stimulation. Non-zero codes mean different stimuli in different files (T-I05). | 0 |  | documented: docx: "vector containing stimulation type of each trial", "0 : No stimulation". | HI124_020617_units.mat |
| `unit.Behavior.Delay_start` | double | 1 x 489 | 54 of 54 | s | Start of the delay epoch on each trial. | 2.37382 |  | documented: docx: "vector containing delay epoch start time of each trial" | HI124_020617_units.mat |
| `unit.Behavior.Cue_start` | double | 1 x 489 | 54 of 54 | s | Start of the go cue on each trial. | 4.37415 |  | documented: docx: "vector containing go cue start time of each trial" | HI124_020617_units.mat |
| `unit.Behavior.First_lick` | double | 1 x 489 | 54 of 54 | s | Time of the first lick on each trial. Its side is not stored (T-I22). | 5.00981 |  | documented: docx: "vector containing first lick time of each trial" | HI124_020617_units.mat |
| `unit.Behavior.Sample_start` | double | 1 x 489 | 54 of 54 | s | Start of the sample epoch on each trial. | 1.22282 |  | documented: docx: "vector containing sample epoch start time of each trial" | HI124_020617_units.mat |
| `unit.Spike_shpe_info` | struct | 1 x 1 | 54 of 54 | - | The unit's mean spike shape. | (struct) |  | documented: docx: "mean spike shape" | HI124_020617_units.mat |
| `unit.Spike_shpe_info.SpikeShape` | double | 35 x 1 | 54 of 54 | not stated | Raw spike shape at the peak depth. | 32.4125 |  | documented: docx: "raw spike shape data at peak depth" | HI124_020617_units.mat |
| `unit.Spike_shpe_info.SpikeShape_Per_Depth` | double | 35 x 32 | 54 of 54 | not stated | Mean peak amplitude at each depth. | -1.76637 |  | documented: docx: "mean peak amp at each depth" | HI124_020617_units.mat |
| `unit.Spike_shpe_info.T_Axis_SpikeShape` | double | 1 x 35 | 54 of 54 | s (inferred, the docx says ms) | Time axis for plotting the spike shape (T-I20). | 4e-05 |  | documented: docx: "t axis to plot spike data (ms)". The values are consistent with seconds (T-I20). | HI124_020617_units.mat |
| `unit.Meta_data` | struct | 1 x 1 | 54 of 54 | - | Parameters of the authors' processing pipeline. | (struct) |  | documented: docx: "record of parameters used in processing pipeline. Not important for analysis." | HI124_020617_units.mat |
| `unit.Meta_data.parameters` | struct | 1 x 1 | 54 of 54 | - | Spike-sorting and recording parameters. Its subfields are not documented one by one. | (struct) |  | documented: docx: "spike sorting/recording parameters" | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Data_foldername` | char | 1 | 54 of 54 | - | Name of the recording folder (inferred from the name). | HI124_02061_trial33_521 | more than 6 distinct values | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Good_ch_shank1` | double | 1 x 11 | 54 of 54 | channel numbers | Channels of shank 1 used for sorting (inferred from the name). | 20 |  | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Good_ch_shank2` | double | 1 x 12 | 54 of 54 | channel numbers | Channels of shank 2 used for sorting (inferred from the name). | 5 |  | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Behav_type` | char | 1 | 54 of 54 | - | Name of the behavioural protocol (inferred from the name and values). | ALM_8spots_inact2 | ALM_8spots_inact2, random_delay_bi_inact, random_delay_stim2, random_long_delay_bi_inact | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.PSTH_StartTime` | double | 1 x 1 | 54 of 54 | s (inferred) | Start of the time window the pipeline used for PSTHs (inferred from the name). | 0 | 0 | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.PSTH_EndTime` | double | 1 x 1 | 54 of 54 | s (inferred) | End of the time window the pipeline used for PSTHs (inferred from the name). | 6 | 6, 6.5, 7, 9 | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Depth_dir` | double | 1 x 1 | 54 of 54 | - | Not determinable from the files. | 0 | 0, 1 | not determinable: Not documented, and the name alone does not say which direction each value means. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Probe_name` | char | 0 | 54 of 54 | - | Probe name. Empty in every file. | (empty) |  | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Probe_type` | char | 0 | 54 of 54 | - | Probe type. Empty in every file. | (empty) |  | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.N_rig` | double | 1 x 1 | 54 of 54 | - | Rig number (inferred from the name). | 0 | 0, 1 | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Sample_Rate` | double | 1 x 1 | 54 of 54 | Hz (inferred) | Sampling rate of the recording (inferred from the name). | 25000 | 25000 | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Voltage_Gain` | double | 1 x 1 | 54 of 54 | - | Amplifier gain (inferred from the name). | 200 | 200 | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.JRC` | struct | 1 x 1 | 54 of 54 | - | Settings of the JRClust spike sorter (inferred from the name and from `base_folder_name`). | (struct) |  | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.JRC.feature` | char | 1 | 54 of 54 | - | Sorting feature setting. Not determinable beyond its name. | pca 2 | pca 2 | not determinable: Not documented. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.JRC.dc` | double | 1 x 1 | 54 of 54 | - | Sorting setting. Not determinable beyond its name. | 0.5 | 0.5 | not determinable: Not documented. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.JRC.cut` | char | 1 | 54 of 54 | - | Sorting setting. Not determinable beyond its name. | regression | regression | not determinable: Not documented. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.JRC.cut_thr` | double | 1 x 1 | 54 of 54 | - | Sorting threshold. Not determinable beyond its name. | 0.125 | 0.125, 0.15 | not determinable: Not documented. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.base_folder_name` | char | 1 | 54 of 54 | - | A folder path on the authors' computers. | W:\users\Hidehiko\data\silicon_probe_exp\Combined_dat_fil... | W:\users\Hidehiko\data\silicon_probe_exp\Combined_dat_files_for_JRClust\Sorted, W:\users\Hidehiko\data_tmp\For_JRclsut\Sorted, X:\Hidehiko\data\data\silicon_probe_exp\Combined_dat_files_for_JRClust\Sorted, Z:\users\Hidehiko\data\silicon_probe_exp\Combined_dat_files_for_JRClust\Sorted | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.save_matfile_name` | char | 1 | 54 of 54 | - | Name of a file the pipeline saved. | HI124_02061_trial33_521_JRC_units.mat | more than 6 distinct values | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.save_figfile_name` | char | 1 | 54 of 54 | - | Path stem of figures the pipeline saved. | data\units_figs\HI124_02061_trial33_521\HI124_02061_trial... | more than 6 distinct values | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.Scale_In_uv` | double | 1 x 1 | 54 of 54 | µV per step (inferred) | Conversion from recorded values to microvolts (inferred from the name). | 0.38147 | 0.38147, 0.762939 | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.T_Axis_Spike` | double | 1 x 35 | 54 of 54 | s (inferred) | Time axis for spike waveforms (inferred from the name and values). | 4e-05 |  | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.parameters.T_Axis_PSTH` | double | 1 x 6001 | 54 of 54 | s (inferred) | Time axis for PSTHs (inferred from the name and values). | 0 |  | inferred: Field name and values. | HI124_020617_units.mat |
| `unit.Meta_data.data_matfile_name` | char | 1 | 54 of 54 | - | The data file used to analyse these units. | W:\users\Hidehiko\data\silicon_probe_exp\Combined_dat_fil... | more than 6 distinct values | documented: docx: "data matfile used to analyze these units" | HI124_020617_units.mat |
| `unit.Meta_data.behav_matfile_name` | char | 1 | 54 of 54 | - | The behavioural data file used to analyse these units. Its name holds a date as YYMMDD (T-I15). | data_@sound_delay_taskobj_HI124_170207a.mat | more than 6 distinct values | documented: docx: "behavioral data matfile used to analyze these units" | HI124_020617_units.mat |
| `unit.channel` | double | 1 x 1 | 54 of 54 | channel number | The peak channel of the unit. Numbers restart on each shank (T-I19). | 11 | more than 6 distinct values | documented: docx: "the channel the unit has been recorded from (the peak channel)" | HI124_020617_units.mat |
| `unit.shank` | double | 1 x 1 | 54 of 54 | shank number | The shank the unit was recorded from. | 1 | 1, 2 | documented: docx: "the shank the unit has been recorded from" | HI124_020617_units.mat |
| `unit.Trial_info.Trial_onset_vector_original` | double | 443 x 1 | 23 of 54 | samples (inferred) | Not documented. It has one more entry than there are trials and increases strictly. This is consistent with trial onsets counted in recording samples (T-I21). | 71759 |  | inferred: Measured properties only (T-I21). | HI147_051518_units.mat |
| `unit.Behavior.delay_dur` | double | 1 x 442 | 34 of 54 | s (inferred) | The programmed delay of each trial, in random-delay files only. It equals the `_dd_` number of the trial type divided by 100 (T-I17). | 0.5 |  | inferred: Not in the docx or the example code. Measured against the trial types (T-I17). | HI147_051518_units.mat |
| `unit.Behavior.delay_dur_id` | double | 1 x 442 | 34 of 54 | index | Delay duration type of each trial, in random-delay files only. The same id means different durations in different files (T-I17). | 2 |  | documented: random example code: "delay duration type of each trial" | HI147_051518_units.mat |

Other files in the archive:

| file | what it holds |
|---|---|
| `SiliconProbeData/SiliconProbeDataStructure.docx` | The authors' description of the `unit` structure. It is the source of every field marked documented above. |
| `SiliconProbeData/Example_code_to_plot_PSTH_of_fixed_delay_task.m` | The authors' MATLAB code to plot a raster and PSTH of one fixed-delay unit. Its outcome-code comments disagree with the docx (T-I06). |
| `SiliconProbeData/Example_code_to_plot_PSTH_of_random_delay_task.m` | The same for one random-delay unit. It uses `delay_dur_id` (T-I17). |
| `SiliconProbeData/FixedDelayTask/SI_table_2_bialteral_perturb.xlsx` | Per fixed-delay session: unit counts (all, RS, FS, selective RS), the units and trials the authors analysed, performance, animal name, genotype, date of birth and experiment date. |
| `SiliconProbeData/RandomDelayTask/SI_table_3_random_delay_perturb.xlsx` | The same for the random-delay sessions, plus the proportion of trials at each delay. |

## 3. The sessions table

One row per session, computed from `data/processed/inagaki2019/<session>.npz`. The raw source of each row is `data/raw/inagaki2019/SiliconProbeData/<folder>/<session>_units.mat`.

- Correct and incorrect counts are by the trial's side (`lick_side_instructed`).
- "Unknown" counts trials whose raw labels are empty. See T-I08.
- "Conditions" lists perturbation site and power with trial counts. Both are read from the trial-type label (loader decisions D6 and D7). A power the label does not give, or gives with a token the files do not define, shows as "power unknown" (T-I11).
- "Delay lengths" lists the distinct values of round(`t_go - t_delay_start`, 2) over correct and incorrect trials.
- "Units spanning a trial" counts, for each trial, the units whose first and last spike trials enclose it, and gives the minimum, median and maximum over trials. See T-I18.
- "Hemisphere" comes from the units table. No file states it (T-I13).
- "SI table units": the "All units" column of SI table 2 or 3 for that session, read from the two xlsx files. It is the authors' count, quoted for comparison.

| session | folder | mouse | date | units | trials | correct L | correct R | incorrect L | incorrect R | early lick | no response | unknown | perturbed | conditions (trials) | delay lengths (s) | units spanning a trial (min / median / max) | hemisphere | SI table units |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HI124_020617 | FixedDelayTask | HI124 | 2017-02-06 | 23 | 489 | 196 | 202 | 11 | 17 | 36 | 27 | 0 | 107 | alm_both, 0.05 mW (35)<br>alm_both, 0.1 mW (26)<br>alm_both, 0.2 mW (46) | 2 | 12 / 22 / 23 | unknown | 23 (equal) |
| HI124_020717 | FixedDelayTask | HI124 | 2017-02-07 | 23 | 360 | 154 | 149 | 3 | 6 | 19 | 29 | 0 | 75 | alm_both, 0.05 mW (15)<br>alm_both, 0.1 mW (18)<br>alm_both, 0.2 mW (42) | 2 | 18 / 23 / 23 | unknown | 23 (equal) |
| HI124_020817 | FixedDelayTask | HI124 | 2017-02-08 | 16 | 489 | 192 | 189 | 12 | 11 | 39 | 46 | 0 | 107 | alm_both, 0.1 mW (25)<br>alm_both, 0.2 mW (34)<br>alm_both, 0.3 mW (48) | 2 | 10 / 16 / 16 | unknown | 16 (equal) |
| HI124_020917 | FixedDelayTask | HI124 | 2017-02-09 | 24 | 366 | 126 | 170 | 7 | 0 | 25 | 38 | 0 | 82 | alm_both, 0.1 mW (29)<br>alm_both, 0.2 mW (16)<br>alm_both, 0.3 mW (37) | 2 | 22 / 24 / 24 | unknown | 24 (equal) |
| HI125_022817 | FixedDelayTask | HI125 | 2017-02-28 | 39 | 525 | 211 | 233 | 30 | 14 | 11 | 26 | 0 | 117 | alm_both, 0.1 mW (31)<br>alm_both, 0.2 mW (27)<br>alm_both, 0.3 mW (59) | 2 | 24 / 39 / 39 | unknown | 39 (equal) |
| HI125_030117 | FixedDelayTask | HI125 | 2017-03-01 | 25 | 477 | 177 | 230 | 23 | 6 | 9 | 31 | 1 | 137 | alm_both, 0.1 mW (35)<br>alm_both, 0.2 mW (30)<br>alm_both, 0.3 mW (72) | 2 | 20 / 25 / 25 | unknown | 25 (equal) |
| HI125_030217 | FixedDelayTask | HI125 | 2017-03-02 | 37 | 481 | 221 | 208 | 9 | 22 | 8 | 13 | 0 | 145 | alm_both, 0.1 mW (32)<br>alm_both, 0.2 mW (41)<br>alm_both, 0.3 mW (72) | 2 | 33 / 37 / 37 | unknown | 37 (equal) |
| HI125_030317 | FixedDelayTask | HI125 | 2017-03-03 | 36 | 482 | 197 | 222 | 28 | 12 | 15 | 8 | 0 | 150 | alm_both, 0.1 mW (26)<br>alm_both, 0.2 mW (37)<br>alm_both, 0.3 mW (87) | 2 | 19 / 36 / 36 | unknown | 36 (equal) |
| HI126_032117 | FixedDelayTask | HI126 | 2017-03-21 | 35 | 379 | 156 | 183 | 5 | 9 | 8 | 18 | 0 | 117 | alm_both, 0.1 mW (24)<br>alm_both, 0.2 mW (31)<br>alm_both, 0.3 mW (62) | 2 | 27 / 35 / 35 | unknown | 35 (equal) |
| HI127_031317 | FixedDelayTask | HI127 | 2017-03-13 | 31 | 436 | 143 | 178 | 30 | 27 | 29 | 29 | 0 | 130 | alm_both, 0.05 mW (1)<br>alm_both, 0.1 mW (28)<br>alm_both, 0.2 mW (33)<br>alm_both, 0.3 mW (63)<br>alm_both, power unknown (5) | 2 | 20 / 31 / 31 | unknown | 31 (equal) |
| HI127_031417 | FixedDelayTask | HI127 | 2017-03-14 | 21 | 420 | 147 | 159 | 28 | 26 | 36 | 24 | 0 | 92 | alm_both, 0.1 mW (23)<br>alm_both, 0.2 mW (22)<br>alm_both, 0.3 mW (47) | 2 | 20 / 21 / 21 | unknown | 21 (equal) |
| HI127_031517 | FixedDelayTask | HI127 | 2017-03-15 | 36 | 471 | 181 | 199 | 29 | 17 | 35 | 10 | 0 | 138 | alm_both, 0.1 mW (40)<br>alm_both, 0.2 mW (39)<br>alm_both, 0.3 mW (59) | 2 | 34 / 36 / 36 | unknown | 36 (equal) |
| HI127_031617 | FixedDelayTask | HI127 | 2017-03-16 | 37 | 319 | 98 | 127 | 27 | 20 | 32 | 15 | 0 | 77 | alm_both, 0.1 mW (21)<br>alm_both, 0.2 mW (20)<br>alm_both, 0.3 mW (36) | 2 | 35 / 37 / 37 | unknown | 37 (equal) |
| HI129_040417 | FixedDelayTask | HI129 | 2017-04-04 | 56 | 374 | 127 | 148 | 51 | 26 | 14 | 8 | 0 | 105 | alm_both, 0.1 mW (30)<br>alm_both, 0.2 mW (27)<br>alm_both, 0.3 mW (48) | 2 | 52 / 56 / 56 | unknown | 56 (equal) |
| HI129_040517 | FixedDelayTask | HI129 | 2017-04-05 | 59 | 436 | 160 | 170 | 46 | 36 | 23 | 1 | 0 | 132 | alm_both, 0.1 mW (29)<br>alm_both, 0.2 mW (31)<br>alm_both, 0.3 mW (72) | 2 | 49 / 59 / 59 | unknown | 59 (equal) |
| HI129_040617 | FixedDelayTask | HI129 | 2017-04-06 | 57 | 321 | 106 | 123 | 42 | 31 | 7 | 12 | 0 | 92 | alm_both, 0.1 mW (13)<br>alm_both, 0.2 mW (30)<br>alm_both, 0.3 mW (49) | 2 | 54 / 57 / 57 | unknown | 57 (equal) |
| HI129_040717 | FixedDelayTask | HI129 | 2017-04-07 | 87 | 281 | 107 | 92 | 29 | 27 | 14 | 12 | 0 | 59 | alm_both, 0.1 mW (19)<br>alm_both, 0.2 mW (13)<br>alm_both, 0.3 mW (27) | 2 | 80 / 87 / 87 | unknown | 87 (equal) |
| HI130_050817 | FixedDelayTask | HI130 | 2017-05-08 | 43 | 375 | 129 | 132 | 41 | 47 | 23 | 2 | 1 | 105 | alm_both, 0.1 mW (25)<br>alm_both, 0.2 mW (33)<br>alm_both, 0.3 mW (47) | 2 | 0 / 43 / 43 | unknown | 43 (equal) |
| HI130_050917 | FixedDelayTask | HI130 | 2017-05-09 | 37 | 342 | 110 | 116 | 45 | 50 | 13 | 8 | 0 | 103 | alm_both, 0.1 mW (20)<br>alm_both, 0.2 mW (29)<br>alm_both, 0.3 mW (54) | 2 | 33 / 37 / 37 | unknown | 37 (equal) |
| HI130_051217 | FixedDelayTask | HI130 | 2017-05-12 | 33 | 540 | 171 | 194 | 83 | 71 | 20 | 1 | 0 | 160 | alm_both, 0.1 mW (35)<br>alm_both, 0.2 mW (48)<br>alm_both, 0.3 mW (77) | 2 | 18 / 32 / 33 | unknown | 33 (equal) |
| HI147_051518 | RandomDelayTask/withPerturbation | HI147 | 2018-05-15 | 46 | 442 | 178 | 164 | 46 | 38 | 11 | 5 | 0 | 72 | alm_both, 0.1 mW (23)<br>alm_both, 0.2 mW (15)<br>alm_both, 0.3 mW (34) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 31 / 46 / 46 | unknown | 46 (equal) |
| HI147_051618 | RandomDelayTask/withPerturbation | HI147 | 2018-05-16 | 51 | 343 | 108 | 123 | 29 | 45 | 4 | 34 | 0 | 49 | alm_both, 0.1 mW (10)<br>alm_both, 0.2 mW (17)<br>alm_both, 0.3 mW (22) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 44 / 51 / 51 | unknown | 51 (equal) |
| HI147_051718 | RandomDelayTask/withPerturbation | HI147 | 2018-05-17 | 40 | 343 | 132 | 125 | 24 | 27 | 17 | 18 | 0 | 60 | alm_both, 0.1 mW (16)<br>alm_both, 0.2 mW (13)<br>alm_both, 0.3 mW (31) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 32 / 39 / 40 | unknown | 40 (equal) |
| HI147_051818 | RandomDelayTask/withPerturbation | HI147 | 2018-05-18 | 51 | 407 | 160 | 158 | 48 | 23 | 9 | 9 | 0 | 78 | alm_both, 0.1 mW (22)<br>alm_both, 0.2 mW (21)<br>alm_both, 0.3 mW (35) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 48 / 51 / 51 | unknown | 51 (equal) |
| HI147_051918 | RandomDelayTask/withPerturbation | HI147 | 2018-05-19 | 42 | 506 | 208 | 199 | 50 | 26 | 8 | 15 | 0 | 98 | alm_both, 0.1 mW (19)<br>alm_both, 0.2 mW (21)<br>alm_both, 0.3 mW (58) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 38 / 41 / 41 | unknown | 42 (equal) |
| HI147_052018 | RandomDelayTask/withPerturbation | HI147 | 2018-05-20 | 22 | 352 | 122 | 112 | 57 | 47 | 10 | 4 | 0 | 60 | alm_both, 0.1 mW (11)<br>alm_both, 0.2 mW (20)<br>alm_both, 0.3 mW (29) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 21 / 22 / 22 | unknown | 22 (equal) |
| HI147_052118 | RandomDelayTask/withPerturbation | HI147 | 2018-05-21 | 41 | 467 | 185 | 171 | 31 | 52 | 17 | 11 | 0 | 88 | alm_both, 0.1 mW (24)<br>alm_both, 0.2 mW (23)<br>alm_both, 0.3 mW (41) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 36 / 40 / 41 | unknown | 41 (equal) |
| HI148_051718 | RandomDelayTask/withPerturbation | HI148 | 2018-05-17 | 46 | 292 | 70 | 57 | 31 | 19 | 67 | 44 | 4 | 26 | alm_both, 0.1 mW (5)<br>alm_both, 0.2 mW (8)<br>alm_both, 0.3 mW (9)<br>alm_left, power unknown (4) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 44 / 46 / 46 | unknown | 46 (equal) |
| HI149_050818 | RandomDelayTask/withPerturbation | HI149 | 2018-05-08 | 73 | 343 | 119 | 114 | 27 | 34 | 15 | 34 | 0 | 38 | alm_both, 0.1 mW (11)<br>alm_both, 0.2 mW (7)<br>alm_both, 0.3 mW (20) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 5 | 67 / 73 / 73 | unknown | 73 (equal) |
| HI151_061518 | RandomDelayTask/withPerturbation | HI151 | 2018-06-15 | 54 | 426 | 120 | 136 | 60 | 37 | 64 | 9 | 0 | 70 | alm_both, 0.1 mW (16)<br>alm_both, 0.2 mW (16)<br>alm_both, 0.3 mW (38) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 40 / 54 / 54 | unknown | 54 (equal) |
| HI151_061618 | RandomDelayTask/withPerturbation | HI151 | 2018-06-16 | 59 | 462 | 138 | 138 | 71 | 40 | 69 | 6 | 0 | 84 | alm_both, 0.1 mW (19)<br>alm_both, 0.2 mW (19)<br>alm_both, 0.3 mW (46) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 53 / 59 / 59 | unknown | 59 (equal) |
| HI151_061718 | RandomDelayTask/withPerturbation | HI151 | 2018-06-17 | 29 | 274 | 82 | 83 | 32 | 26 | 22 | 29 | 0 | 33 | alm_both, 0.1 mW (9)<br>alm_both, 0.2 mW (9)<br>alm_both, 0.3 mW (15) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 26 / 29 / 29 | unknown | 29 (equal) |
| HI151_061818 | RandomDelayTask/withPerturbation | HI151 | 2018-06-18 | 48 | 519 | 123 | 163 | 54 | 53 | 114 | 12 | 0 | 106 | alm_both, 0.1 mW (30)<br>alm_both, 0.2 mW (27)<br>alm_both, 0.3 mW (49) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 39 / 48 / 48 | unknown | 48 (equal) |
| HI151_061918 | RandomDelayTask/withPerturbation | HI151 | 2018-06-19 | 44 | 423 | 111 | 117 | 71 | 34 | 68 | 22 | 0 | 73 | alm_both, 0.1 mW (24)<br>alm_both, 0.2 mW (30)<br>alm_both, 0.3 mW (19) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 36 / 44 / 44 | unknown | 44 (equal) |
| HI151_062018 | RandomDelayTask/withPerturbation | HI151 | 2018-06-20 | 37 | 507 | 123 | 153 | 63 | 54 | 101 | 13 | 0 | 103 | alm_both, 0.1 mW (29)<br>alm_both, 0.2 mW (49)<br>alm_both, 0.3 mW (25) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 30 / 37 / 37 | unknown | 37 (equal) |
| HI152_060218 | RandomDelayTask/withPerturbation | HI152 | 2018-06-02 | 36 | 470 | 180 | 172 | 69 | 36 | 10 | 3 | 0 | 88 | alm_both, 0.1 mW (24)<br>alm_both, 0.2 mW (30)<br>alm_both, 0.3 mW (34) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 27 / 35 / 36 | unknown | 36 (equal) |
| HI152_060318 | RandomDelayTask/withPerturbation | HI152 | 2018-06-03 | 45 | 463 | 153 | 154 | 83 | 54 | 11 | 8 | 0 | 74 | alm_both, 0.1 mW (22)<br>alm_both, 0.2 mW (17)<br>alm_both, 0.3 mW (35) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 40 / 45 / 45 | unknown | 45 (equal) |
| HI152_060418 | RandomDelayTask/withPerturbation | HI152 | 2018-06-04 | 38 | 419 | 152 | 132 | 49 | 41 | 13 | 32 | 0 | 57 | alm_both, 0.1 mW (15)<br>alm_both, 0.2 mW (16)<br>alm_both, 0.3 mW (26) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 35 / 38 / 38 | unknown | 38 (equal) |
| HI152_060518 | RandomDelayTask/withPerturbation | HI152 | 2018-06-05 | 41 | 546 | 202 | 179 | 57 | 54 | 40 | 14 | 0 | 99 | alm_both, 0.1 mW (27)<br>alm_both, 0.2 mW (25)<br>alm_both, 0.3 mW (47) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 35 / 41 / 41 | unknown | 41 (equal) |
| HI152_060618 | RandomDelayTask/withPerturbation | HI152 | 2018-06-06 | 37 | 490 | 182 | 178 | 30 | 78 | 9 | 13 | 0 | 84 | alm_both, 0.1 mW (24)<br>alm_both, 0.2 mW (17)<br>alm_both, 0.3 mW (43) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 34 / 37 / 37 | unknown | 37 (equal) |
| HI152_060718 | RandomDelayTask/withPerturbation | HI152 | 2018-06-07 | 41 | 512 | 199 | 189 | 42 | 62 | 17 | 3 | 0 | 94 | alm_both, 0.1 mW (20)<br>alm_both, 0.2 mW (23)<br>alm_both, 0.3 mW (51) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 38 / 41 / 41 | unknown | 41 (equal) |
| HI152_060818 | RandomDelayTask/withPerturbation | HI152 | 2018-06-08 | 52 | 412 | 146 | 133 | 28 | 66 | 19 | 20 | 0 | 68 | alm_both, 0.1 mW (16)<br>alm_both, 0.2 mW (13)<br>alm_both, 0.3 mW (39) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 49 / 52 / 52 | unknown | 52 (equal) |
| HI152_060918 | RandomDelayTask/withPerturbation | HI152 | 2018-06-09 | 32 | 393 | 155 | 142 | 42 | 27 | 25 | 2 | 0 | 75 | alm_both, 0.1 mW (23)<br>alm_both, 0.2 mW (18)<br>alm_both, 0.3 mW (34) | 0.3, 0.5, 0.7, 0.9, 1.2, 2, 3.2, 4 | 30 / 32 / 32 | unknown | 32 (equal) |
| HI102_082216 | RandomDelayTask/withoutPerturbation | HI102 | 2016-08-22 | 16 | 369 | 82 | 136 | 5 | 23 | 23 | 100 | 0 | 60 | _no_sound, power unknown (34)<br>alm_left, power unknown (26) | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 14 / 15 / 16 | unknown | 16 (equal) |
| HI102_082316 | RandomDelayTask/withoutPerturbation | HI102 | 2016-08-23 | 23 | 466 | 128 | 170 | 8 | 32 | 23 | 105 | 0 | 77 | _no_sound, power unknown (35)<br>alm_left, power unknown (42) | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 17 / 23 / 23 | unknown | 23 (equal) |
| HI102_082416 | RandomDelayTask/withoutPerturbation | HI102 | 2016-08-24 | 15 | 537 | 181 | 165 | 6 | 46 | 80 | 59 | 0 | 88 | _no_sound, power unknown (45)<br>alm_right, power unknown (43) | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 15 / 15 / 15 | unknown | 15 (equal) |
| HI107_083016 | RandomDelayTask/withoutPerturbation | HI107 | 2016-08-30 | 20 | 218 | 56 | 54 | 5 | 34 | 11 | 47 | 11 | 36 | _no_sound, power unknown (18)<br>alm_left, power unknown (18) | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 0 / 20 / 20 | unknown | 20 (equal) |
| HI107_083116 | RandomDelayTask/withoutPerturbation | HI107 | 2016-08-31 | 21 | 326 | 138 | 130 | 9 | 27 | 20 | 1 | 1 | 55 | _no_sound, power unknown (28)<br>alm_left, power unknown (27) | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 0 / 21 / 21 | unknown | 21 (equal) |
| HI134_062017 | RandomDelayTask/withoutPerturbation | HI134 | 2017-06-20 | 38 | 435 | 152 | 169 | 16 | 38 | 60 | 0 | 0 | 0 | none | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 37 / 38 / 38 | unknown | 38 (equal) |
| HI134_062117 | RandomDelayTask/withoutPerturbation | HI134 | 2017-06-21 | 43 | 303 | 114 | 115 | 9 | 22 | 37 | 6 | 0 | 0 | none | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 41 / 43 / 43 | unknown | 43 (equal) |
| HI134_062217 | RandomDelayTask/withoutPerturbation | HI134 | 2017-06-22 | 44 | 325 | 144 | 115 | 23 | 9 | 28 | 6 | 0 | 0 | none | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 43 / 44 / 44 | unknown | 44 (equal) |
| HI134_062317 | RandomDelayTask/withoutPerturbation | HI134 | 2017-06-23 | 47 | 398 | 173 | 169 | 9 | 9 | 38 | 0 | 0 | 0 | none | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 42 / 47 / 47 | unknown | 47 (equal) |
| HI134_062417 | RandomDelayTask/withoutPerturbation | HI134 | 2017-06-24 | 24 | 494 | 207 | 212 | 8 | 20 | 44 | 3 | 0 | 0 | none | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 21 / 24 / 24 | unknown | 24 (equal) |
| MI7_101616 | RandomDelayTask/withoutPerturbation | MI7 | 2016-10-16 | 11 | 408 | 159 | 143 | 28 | 39 | 23 | 16 | 0 | 70 | alm_both, 0.3 mW (27)<br>alm_both, power unknown (43) | 0.3, 0.6, 1.2, 1.8, 2.4, 3.6 | 5 / 11 / 11 | unknown | 11 (equal) |

Sessions by size. "Units in file" counts the units in the session file. "Most units spanning one trial" is the maximum over trials of the spanning count above.

| at least | sessions by units in file | sessions by most units spanning one trial |
|---|---|---|
| 5 | 54 | 54 |
| 10 | 54 | 54 |
| 15 | 53 | 53 |
| 20 | 50 | 50 |

## 4. One session in detail

The first 20 trials of `HI124_020617` (the first session file in path order, `inagaki2019/SiliconProbeData/FixedDelayTask/HI124_020617_units.mat`), as stored in `data/processed/inagaki2019/HI124_020617.npz`. Every column of the trials table is shown. The last column lists the reason code of each NaN timing.

| trial_id | lick_side_instructed | lick_side_actual | outcome | t_sample_start | t_delay_start | t_go | delay_length_s | perturbed | perturbation_site | perturbation_onset_s | perturbation_offset_s | perturbation_power | perturbation_label_raw | NaN reasons |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | left | left | correct | 1.2228 | 2.3738 | 4.3741 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 2 | left | left | correct | 1.2228 | 2.374 | 4.3743 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 3 | right | right | correct | 1.2228 | 2.3738 | 4.3741 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 4 | left | left | correct | 1.2228 | 2.374 | 4.3743 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 5 | left | left | correct | 1.2228 | 2.3738 | 4.3741 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 6 | right | right | correct | 1.223 | 2.3743 | 4.3747 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 7 | left | left | correct | 1.223 | 2.374 | 4.3743 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 8 | right | right | correct | 1.2223 | 2.3737 | 4.374 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 9 | left | left | correct | 1.223 | 2.3742 | 4.3745 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 10 | left | left | correct | 1.223 | 2.374 | 4.3743 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 11 | left | left | correct | 1.2228 | 2.3738 | 4.3741 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 12 | right | right | correct | 1.2228 | 2.3738 | 4.3741 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 13 | right | right | correct | 1.2225 | 2.3737 | 4.374 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 14 | left | left | correct | 1.2228 | 2.3738 | 4.3742 | 2.0003 | True | alm_both | NaN | NaN | 0.2 | l_s_Bstim_ALM_half_delay_02mW_dur1000_8spots | perturbation_onset_s: not_recoverable<br>perturbation_offset_s: not_recoverable |
| 15 | right | right | correct | 1.2225 | 2.3737 | 4.374 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 16 | right | left | incorrect | 1.2227 | 2.374 | 4.3743 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 17 | left | left | correct | 1.2223 | 2.3737 | 4.374 | 2.0003 | False | none | NaN | NaN | NaN | l_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 18 | right | right | correct | 1.2228 | 2.374 | 4.3742 | 2.0002 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |
| 19 | right | none | no_response | 1.2225 | 2.3737 | 4.374 | 2.0003 | True | alm_both | NaN | NaN | 0.2 | r_s_Bstim_ALM_half_delay_02mW_dur1000_8spots | perturbation_onset_s: not_recoverable<br>perturbation_offset_s: not_recoverable |
| 20 | right | right | correct | 1.2227 | 2.3738 | 4.3741 | 2.0003 | False | none | NaN | NaN | NaN | r_n | perturbation_onset_s: not_perturbed<br>perturbation_offset_s: not_perturbed |

## 5. Figures

![Figure a](figures/inagaki2019_a.png)

*(a) Spikes of all 23 units of `HI124_020617` in trial 1, the first trial of the session that is correct, unperturbed and has every task timing stored. Dotted lines mark `Sample_start`, `Delay_start` and `Cue_start`. Source: `inagaki2019/SiliconProbeData/FixedDelayTask/HI124_020617_units.mat`, via `data/processed/inagaki2019/HI124_020617.npz`.*

![Figure b](figures/inagaki2019_b.png)

*(b) Trial-averaged firing rate of unit `HI124_020617_u008` of `HI124_020617` on correct, unperturbed left and right trials within the unit's first and last spike trials (1 to 489). The unit is the one with the largest absolute difference in mean rate between left and right trials in the last 0.5 s before the go cue (26.34 spikes/s). That window and the 0.1 s bins are display only, not a preregistered setting. The shading runs from the median delay start to the go cue. No choice direction is computed. Source: `inagaki2019/SiliconProbeData/FixedDelayTask/HI124_020617_units.mat`, via `data/processed/inagaki2019/HI124_020617.npz`.*

![Figure c](figures/inagaki2019_c.png)

*(c) Units per session file, over the 54 sessions. Source: `data/processed/inagaki2019/`.*

![Figure d, counts](figures/inagaki2019_d1.png)

![Figure d, conditions](figures/inagaki2019_d2.png)

*(d) Perturbed trials per session (top), and perturbed trials by condition over all sessions (bottom). The site and power come from each trial-type label (loader decisions D6 and D7). Silencing onset and offset are not stored per trial, so no timing plot is possible (T-I04). Source: `data/processed/inagaki2019/`.*

## 6. What is missing or ambiguous

- [T-I04](../../docs/bio/traps.md): Silencing onset and offset are not stored per trial. A rule to read them from the labels waits for Aarushi's ruling.
- [T-I16](../../docs/bio/traps.md): The light waveform and any ramp-down are not stated in the files.
- [T-I08](../../docs/bio/traps.md): Some trials have empty labels, and most of those have every timing equal to 0.
- [T-I10](../../docs/bio/traps.md): Most sessions in the withoutPerturbation folder contain perturbed trials, and `_no_sound` is not documented.
- [T-I11](../../docs/bio/traps.md): The power tokens 05mW, 10mW, 15mW and 3mW are not defined, so their power is NaN.
- [T-I13](../../docs/bio/traps.md): The recording hemisphere is not stated.
- [T-I18](../../docs/bio/traps.md): Units of one session were not all spiking over the same trials, so the number recorded together varies by trial.
- [T-I15](../../docs/bio/traps.md): In some sessions the date in the file name and the date in the behaviour file name differ by one day.
- [T-I19](../../docs/bio/traps.md): Channel numbers restart on each shank.
- [T-I07](../../docs/bio/traps.md): Which lick made a trial an early-lick trial, and when, is not stored.
- [T-I22](../../docs/bio/traps.md): The side of the first lick is not stored.
- [T-I25](../../docs/bio/traps.md): The authors' code says not to analyse 0.05 mW trials. Excluding them is Aarushi's decision.
- [T-I20](../../docs/bio/traps.md): The spike-shape time axis is documented in ms, but its values are consistent with seconds.
- [T-I21](../../docs/bio/traps.md): `Trial_onset_vector_original` is not documented.

## 7. Glossary

- **ALM.** Anterior lateral motor cortex, an area of the mouse frontal cortex. Both Phase 1 datasets record from it.
- **delayed-response task.** A task in which the animal receives an instruction, waits through a delay, and responds only after a go cue.
- **sample period (sample epoch).** The part of the trial in which the instruction is given. Here it runs from `Sample_start` to `Delay_start`.
- **delay period (delay epoch).** The wait between the end of the instruction and the go cue. Here it runs from `Delay_start` to `Cue_start`.
- **go cue.** The signal that the animal may now respond. Here its start is `Cue_start`.
- **response window.** The time after the go cue in which a lick counts as a response. Its length is not stored in these files.
- **early lick.** A lick before the go cue. Trials with one carry an `EL_` label.
- **photoinhibition (silencing).** Reducing the activity of a brain area with light. The SI tables name the genotype PV-ires-Cre x Ai32. In that cross, light excites PV interneurons, which inhibit the neurons around them. This last sentence is background knowledge, not something the files state.
- **phototagging.** Shining light to identify neurons that respond to it. The `tag` labels are read this way by the docx ("tag: phototagging trial").
- **unit.** The spikes that spike sorting assigned to one putative neuron.
- **spike sorting.** Grouping recorded spikes by their shape and position into units.
- **silicon probe and shank.** A probe with many recording sites along thin prongs. Each prong is a shank.
- **raster.** A plot with one row per unit or trial and one tick per spike.
- **firing rate.** Spikes per second, counted in time bins and averaged over trials.
- **hemisphere.** The left or right half of the brain.
- **RS and FS units.** Regular-spiking and fast-spiking units. The notes under SI tables 2 and 3 separate them by spike width, above 0.5 ms for RS and below 0.35 ms for FS.
- **trial type and response label.** The trial type says what the trial was (side, perturbation, delay). The response label says what the mouse did.
- **MAT file.** A MATLAB data file. These files are version 5.0.
- **NWB.** Neurodata Without Borders, a standard file format for neurophysiology data. The Li 2016 data on DANDI uses it. These files do not.
- **common trial format.** This repository's one format for both datasets (ADR-0010): units, trials and spikes per session.
- **trap ledger.** docs/bio/traps.md, the list of every expectation about the data and what the files showed.
