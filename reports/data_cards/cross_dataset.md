# Cross-dataset page: Inagaki 2019 and Li 2016

Built by `scripts/bio/build_cross_dataset.py` from the processed sessions in
`data/processed/inagaki2019/` and `data/processed/li2016/` and from `data/registry.yaml`.
Every number below is computed from those files. Each dataset's data card gives the
detail: `reports/data_cards/inagaki2019.md` and `reports/data_cards/li2016.md`.

## Side by side

|  | Inagaki 2019 | Li 2016 |
|---|---|---|
| source | Svoboda, Karel; Inagaki, Hidehiko (2019). Discrete attractor dynamics underlies persistent activity in the frontal cortex. Janelia Research Campus. Dataset. https://doi.org/10.25378/janelia.7489253.v3 Licence CC BY 4.0. | Li, Daie, Svoboda, Druckmann (2016). Data and simulations related to: Robust neuronal dynamics in premotor cortex during motor planning. CRCNS.org. http://dx.doi.org/10.6080/K0RB72JW Licence CRCNS.org terms of use. |
| sessions | 54 | 91 |
| mice | 15 | 19 |
| units by cell type | unknown 2,062 | pyramidal 1,409, FS 134, unclassified 36 |
| units by hemisphere | unknown 2,062 | left 1,579 |
| spikes stored | 45,670,311 | 8,476,791 |
| trials | 22,453 | 28,297 |
| performing flag | not_stored 22,453 | yes 22,792, no 5,505 |
| outcomes | correct 16,285, incorrect 3,546, no_response 1,061, early_lick 1,543, unknown 18 | correct 13,352, incorrect 4,917, no_response 442, early_lick 4,105, unknown 5,481 |
| delay lengths, correct and incorrect trials | 13 distinct values from 0.3 to 5 s | 1.3, 1.7 s |
| silenced trials | 4,293 | 9,719 |
| silenced trials by site | _no_sound 160, alm_both 3,973, alm_left 117, alm_right 43 | alm_both 2,904, alm_left 4,613, alm_right 2,202 |
| silencing window inferred from a label | 3,622 trials | 0 trials |
| silencing window measured from a laser trace | 0 trials | 8,938 trials |
| power from the label | 3,925 trials | 0 trials |
| power measured from the laser trace | 0 trials | 8,886 trials |
| sessions by opsin | Ai32 52, unclear: SI table 3 lists PV-ires-cre without Ai32 2 | ReaChR 44, VGAT-ChR2 47 |
| mice by opsin | Ai32 14, unclear: SI table 3 lists PV-ires-cre without Ai32 1 | ReaChR 8, VGAT-ChR2 11 |
| analysis exclusions | E1, 18 trials: outcome unknown, because the raw labels are empty (T-I08)<br>E2, 160 trials: the stimulus part of the label is exactly _no_sound (T-I10)<br>E3, 51 trials: power 0.05 mW (token 005mW), judged ineffective by the authors (T-I25)<br>E4, 156 trials: sample-period stimulation, out of Phase 1 scope (T-I10) | E5, 5,505 trials: non-performing trials, GoodTrials 0 in the CRCNS file (T-L15, T-L21)<br>E6, 331 trials: abrupt laser offset, marked DO NOT ANALYZE by the authors (T-L13)<br>E7, 159 trials: a silencing code but no light measured in the trace (T-L23)<br>E8, 52 trials: a laser trace that ends before the light does, so no light-off (T-L26) |
| sessions excluded whole | none | S1, 33 sessions: callosotomy, out of Phase 1 scope (T-L24) |
| units recording a trial (units_recording), median over sessions of the median | 37.5 | 14 |
| time base | Spike times and task timings are stored on each trial's own clock (loader decision D9, T-I12). | Spike times are stored from the session start and the loader subtracts each trial's start. Task timings are stored from the trial start (loader decisions C3, C8). |

## How each dataset silenced ALM, and where its files say so

The two datasets use different silencing methods (D-56).

Inagaki's session files name the stimulus in each trial-type label, such as
`Bstim_ALM_half_delay_03mW_dur1000_8spots`. They do not name the opsin, which comes from
the authors' SI tables, one genotype per mouse (D-49, T-I28). No laser trace is stored, so
the silencing window is inferred from the label by rule D-38 where the label allows it
(T-I04), and the power is read from the label's power token where the archive defines it
(D-42).

Li's CRCNS files give each trial a silencing code whose meaning, site, epoch, spots,
duration and ramp, is written out in the file (T-L13). The genotype comes from each
session's metadata (loader decision C9). The laser power is recorded on every trial, so
the silencing window and the peak power are measured from the trace by rule C6 (T-L14,
T-L20). In most Li sessions the light is modulated, and the Li card's section on the
light waveform counts the sessions of each kind.

## What differs, and what it means for Phase 1b

- Silencing timing. Inagaki's window is inferred from the label and the paper (D-38),
  while Li's is measured (rule C6). Decision 6, which moment counts as light off, reads
  both, and Li's measured windows show how far a stated duration and the light differ.
- Silencing power. Inagaki's power comes from labels and is NaN where a token is
  undefined (D-42). Li's is the measured peak, which depends on the number of spots.
  By the amended rule "Silencing as a model input" (D-47, D-70), the input's strength is
  the measured peak where a laser trace exists, so for Li, and the power label where it
  does not, so for Inagaki. Inagaki's labels and Li's measured peaks are not comparable in
  milliwatts, because the two datasets silence ALM with different methods and opsins.
  For that reason the model's push units are relative to each system's own separation
  between options, and no milliwatt value is carried from one dataset to the other.
- Sites. Li holds left, right and bilateral silencing in the same sessions, which is its
  Phase 1 role (D-62). The table gives each dataset's silenced trials by site.
- Performing. Li's authors flag non-performing trials and E5 reads the flag (D-55,
  T-L21). Inagaki's files hold no such flag, and E1 excludes trials whose labels are empty.
- Cell types. Li's files classify units as pyramidal, FS or unclassified (T-L19).
  Inagaki's files state no cell type. The authors' Li coding direction uses pyramidal
  units only, which the reproduction step matches. Which types enter our own fits is
  decision 10 of the prereg shell, not yet fixed (D-69).
- Callosotomy. Some Li sessions come from mice with a cut corpus callosum, recorded in the
  metadata and in the CCX codes 10 to 12 (T-L24). They are out of Phase 1 scope, because
  Li's Phase 1 role is one-sided against two-sided silencing in an intact brain, and
  session rule S1 excludes them (D-68). No Inagaki session has one.
- Silencing without measured light. Li trials whose code says silenced but whose trace
  shows no light belong to neither the silenced nor the undisturbed set, and rule E7
  excludes them (D-67). Li trials whose trace ends before the light does have no measured
  light-off, which the model reads the store's position at, and rule E8 excludes them
  from the silenced set (D-80). Inagaki stores no trace, so neither question arises there.
