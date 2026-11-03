# Scouting note: Guo et al. 2017, DANDI 000009

Written on 2026-10-29 on the pattern of the Finkelstein note. One session file was downloaded, a
left ALM session with thalamic silencing, and one thalamic session was looked at by range requests
alone. Nothing was registered and nothing was fitted. Each item says which source states it, or
that it is not stated. Where the sources disagree with each other the row says so, and where they
disagree with the brief that asked for this note the list after the sources says so.

Sources read:

- S1. DANDI 000009, "Maintenance of persistent activity in a frontal thalamocortical loop", read
  through DANDI's API with no account: the dandiset's record, the metadata of the published
  version 0.220126.1903 at api.dandiarchive.org/api/dandisets/000009/versions/0.220126.1903/, and
  the asset listing of all 173 files with their sizes, digests and per-file metadata.
- S2. One session's file,
  `sub-anm00322807/sub-anm00322807_ses-20170627T094303_ecephys+ogen.nwb`, 1,579,772 B, SHA-256
  matching DANDI's digest 1dd1742264c7693352df68595b78512804bd4230f896bcdce69d3f8095b02364. Its
  electrode group, light site and trial columns were read first by 4 HTTP range requests of 128
  KiB on that file. It was then fetched with no account into `data/raw/guo2017_scout/` of the
  rp-3-expts checkout, outside git, and read read-only with h5py.
- S3. The paper, Guo, Inagaki, Daie, Druckmann, Gerfen and Svoboda, Nature 545, 181 (2017),
  10.1038/nature22324, read as the HHMI author manuscript in PubMed Central, PMC6431254, in full
  text: the main text, the Methods and the legends of the figures and Extended Data. The quotes
  below were checked against it. The publisher's typeset version was not read.
- S4. The manuscript's Supplementary Information and Supplementary Tables 1 and 2, from Europe
  PMC's supplementary files for PMC6431254. Table 1 gives each figure panel's mice, recording and
  light. It was read as an image and as the text of the Supplementary Information, which repeats
  it.
- S5. A second session's file,
  `sub-anm00313111/sub-anm00313111_ses-20170627T094219_ecephys+ogen.nwb`, 1,985,708 B, read by 3
  HTTP range requests of 128 KiB and not downloaded.
- S6. The DataCite record of 10.6080/K03F4MH2, the data DOI that S3 gives, read through
  ezid.cdlib.org.

S2 was chosen for the push from outside ALM. Among the extracellular sessions with light that S4
lists, three kinds cross the loop. ALM was recorded while the thalamus was silenced in
VGAT-ChR2-EYFP mice (Fig. 3a to e at 10 mW, Fig. 5 at 0.5 mW). The thalamus was recorded while ALM
was silenced in PV-IRES-Cre x Ai32 mice (Fig. 6). ALM was recorded while ALM was silenced in 3
PV-IRES-Cre x Ai32 mice (Fig. 6e). S1 does not say which area a file recorded, so the choice was
made among the 29 files of the 5 VGAT-ChR2-EYFP mice that S1 lists. S5, the largest of them, was
read first on the guess that more bytes mean more units, and its electrode group reads
"brain_region: Thalamus". S2, the largest file of another of those mice, reads "brain_region: ALM"
and holds 44 trials of thalamic silencing at 10 mW, the condition of Fig. 3a to e. S2 holds no ALM
silencing, and S4 lists no ALM recording in which both sites were silenced.

Against the brief:

- The published version 0.220126.1903 holds 173 files, 31 subjects and 12,919,706,852 B, which is
  12.9 GB (S1). This agrees.
- The licence is CC-BY-4.0, given as "spdx:CC-BY-4.0" on the published version, which has its own
  DOI, 10.48324/dandi.000009/0.220126.1903, and is marked valid (S1). This agrees, and the missing
  licence of T-F01 does not recur here.
- The authors do not agree. The brief gives Guo, Inagaki, Li, Gerfen and Svoboda. S1's
  contributors and citation, S3's byline and S6's creators all give Guo, Inagaki, Daie, Druckmann,
  Gerfen and Svoboda. Nuo Li is thanked in S3's acknowledgements and is not an author.
- ALM and the thalamus were recorded, with unilateral silencing of ALM or of the thalamus in the
  delay (S3). This agrees. S3 also recorded SNr, 227 units over 23 sessions, and S4 also lists
  silencing of M1, contralateral ALM and vM1 in smaller experiments. The thalamic silencing covers
  the whole delay and ends at the go cue (S3, S2).

## 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | DANDI 000009 is the only deposit found. S3 says "Data sets will be shared at CRCNS.ORG in the NWB format" under DOI 10.6080/K03F4MH2, but that DOI's record is titled "CRCNS.org ssc-8TBD", dated 2016, and points to no dataset (S6). | Stated by S1, S3, S6 |
| Licence | "spdx:CC-BY-4.0" on the published version, which has a DOI and status Valid (S1). | Stated by S1. No blocker |
| Size and access | 173 files, 12,919,706,852 B, 31 subjects, open access with no account (S1). 137 extracellular files from 348,280 B to 9,006,620 B, median 1,171,364 B, 214,609,412 B in all, and 36 whole-cell files from 139,408,680 B to 926,960,432 B, 12,705,097,440 B in all, so the whole-cell files hold 98% of the bytes (S1). | Stated by S1 |
| Format | NWB 2.1.0, one file per subject and session. Extracellular files end `_ecephys+ogen.nwb` (116 files, from 15 mice listed as "Ai32 x PV-Cre" and 5 as "VGAT-ChR2-EYFP") or `_ecephys.nwb` (21 files, from 2 mice listed as "Ai35D x GAD2_Cre" and 2 as "C57BL6"). Whole-cell files end `_behavior+icephys+ogen.nwb`, from 4 "Ai32 x PV-Cre" and 3 "VGAT-ChR2-EYFP" mice (S1). | Stated by S1, read in S2 |
| Dates | The 137 extracellular files carry session times on 2017-06-27 within nine minutes of each other, 09:34 to 09:43, and S2's `session_start_time` repeats its file name's time (S1, S2). These cannot be recording times, so the recording date is not stored. | Read in S1 and S2, recording date not stated |
| Spikes | Spike times per unit, `units/spike_times` with an index, with `cell_type`, position in mm and mean waveforms (S2). No observation intervals, so a unit's recording span is not stored. Spikes are stored only inside trial windows, 0 of 161,331 outside, and the trial windows abut with no gap (S2). | Read in S2 |
| Sessions | 137 extracellular files (S1) against S3's 57 ALM, 73 thalamic and 23 SNr sessions, 153 in all. S3's study uses 71 mice against S1's 31 subjects, and S4 lists mice with no recording, those of Fig. 1c and 1d and the muscimol experiments. Which area a file recorded is not in S1's metadata, only in each file's electrode group (S2, S5). | In conflict by 16 sessions, area per file not determinable without reading every file |

## 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Epochs | "During the subsequent delay epoch (1.2 or 1.3s)" (S3, main text). In the Methods, "the pole moved within reach of the whiskers (0.2 s travel time) (Fig. 1a) for 1 second, after which it was retracted (0.2 s retraction time)", "The sample epoch (1.3 s total) was the time from onset of pole movement to 0.1 s after the pole started to retract", and "The delay epoch lasted for another 1.2 seconds after completion of pole retraction (1.3 s or 1.2 s total)" (S3). In S2, `pole_out_time` minus `pole_in_time` is 1.300 to 1.310 s, and `cue_start_time` minus `pole_out_time` is 1.300 to 1.310 s, on all 178 performing trials without an early lick. | Stated by S3, measured in S2, in conflict on what `pole_out_time` marks (Traps) |
| Delay | Two lengths in S3, 1.2 or 1.3 s, with no statement of which sessions had which. S2 is a 1.3 s session, fixed on every trial without an early lick. Within a session the delay varies only through early licks. On all 35 of S2's early-lick trials the stored sample or delay runs longer, the delay past 1.31 s on 13 of them, to 4.11 s at most, and the pole's stay past 1.31 s on 25, to 13.41 s at most. | Stated by S3, measured in S2. One delay per session |
| Early licks | "Licking early during the trial (‘lick early’ trials) was punished by an ‘alarm’ sound", then a timeout, and early-lick and no-response trials "were excluded from analyses" (S3). Whether the delay restarts is not stated. S2's lengthened epochs are consistent with a restart. | Stated by S3, restart not stated |
| Silencing of the thalamus | "To silence thalamus, the photostimuli were delivered through a 200 μm diameter optical fiber" with "a continuous photostimulus with a 100 ms linear ramp at the offset", lasting 1.2 to 1.3 s with the ramp and "starting at the beginning of the delay epoch and terminating at the end of delay epoch" (S3, Photoinhibition). Unilateral, left. For the ALM recordings of Fig. 3a to e, "Photoinhibition 10 mW" at "fiber: bregma AP -1.5, ML 0.85, DV 4.0 mm" in VGAT-ChR2-EYFP mice, and for Fig. 5, "Photostimulation 0.5 mW" at the same fiber (S4). "We used 20-fold weaker photostimuli" for Fig. 5 (S3). The power is at the fiber's tip (S3, Extended Data Fig. 2). | Stated by S3, S4 |
| Silencing of ALM | Through a clear skull cap, by exciting PV interneurons in PV-IRES-Cre x Ai32 mice, "for 1.3 s, including the 100 ms ramp, starting at the beginning of the epoch", with "40 Hz photostimulation with a sinusoidal temporal profile (1.5mW average power)" (S3). Unilateral, left. S4 gives "Photoinhibition 0.75 or1.5mW (ALM)" for the behaviour of Fig. 1c, the same two powers for the thalamic recordings of Fig. 6, and 0.75 to 1.5 mW for the ALM recordings of Fig. 6e. | Stated by S3, S4, in conflict on power (one value in S3, two in S4) |
| Other sites | M1 and contralateral ALM at 1 mW during whole-cell recording in ALM, and vM1 at 1.5 mW in one mouse during thalamic recording (S4). | Stated by S4 |
| Light in S2 | One site, named "left-Thalamus" at "coordinate_ap: -1.50", "coordinate_ml: -0.90" and "coordinate_dv: -4.10", 473 nm. `photo_stim_power`, "(mW) stimulation power", is 10 on 44 trials and 0 on 179, and `photo_stim_period` reads "delay" on the 44. No onset, offset, ramp or laser trace is stored, `acquisition` and `stimulus` are empty, and the galvo coordinates are 0 on every trial (S2). | Read in S2. Power per trial stored, timing not stored |
| Light's timing in S2 | From ALM's own rate, summed over units on 26 silenced and 95 undisturbed trials in 10 ms bins from `pole_out_time`, the silenced rate is a third of the undisturbed one in the bin centred at 0.015 s and zero or near zero from 0.035 to 0.145 s. It exceeds the undisturbed rate from 0.205 to 0.235 s, sits between 0.13 and 0.93 of it from 0.255 to 1.245 s, and is about twice it from 1.275 to 1.345 s, across the go cue at 1.300 s. S3 gives 8.2 ms from light onset to the fall of ALM's spike rates, so the light starts within about 10 ms of `pole_out_time` and ends near the go cue. | Not stored, inferred from spikes in S2, descriptive only |
| Share of trials | "Photoinhibition was deployed on 25%" of trials for Fig. 1, 3a to f and 6 (S3). In S2, 44 of 213 performing trials, 20.7%. | Stated by S3, measured in S2 |
| Per-trial labels | `type` (lick left, lick right, non-performing), `response` (correct, incorrect, early lick, no response, N/A), `stim_present`, `is_good`, `photo_stim_period`, `photo_stim_power`, and the trial, pole and cue times (S2). No lick is stored, so an early lick's side and time, and the first lick after the cue, are unknown. | Read in S2 |
| Behaviour under thalamic silencing | In S3's Fig. 1d, in Gad2-IRES-Cre mice with ChR2 in the reticular nucleus, thalamic silencing "reduced performance for contralateral trials and caused a small improvement in performance for ipsilateral trials", with contra and ipsi taken from the silenced left side. S3 states no behaviour for the VGAT-ChR2-EYFP mice of Fig. 3. In S2, a right lick ends 17 of 17 silenced lick-left trials with a response and no early lick, and 17 of 18 silenced lick-right trials, against 23 of 65 and 39 of 62 undisturbed. | Stated by S3 for other mice, counted in S2, in the opposite direction (Traps) |

## 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Probes and areas | NeuroNexus probes of 32 channels or Janelia probes of 64 (S3). "Recordings were made from the left hemisphere." (S3). S2 has 64 channels in one group whose location reads "brain_region: ALM" and "hemisphere: left", with units at two `unit_z` values 0.25 mm apart, consistent with the Janelia probe's two shanks. S5 has 32 channels reading "brain_region: Thalamus". | Stated by S3, read in S2 and S5 |
| Hemispheres | Recorded: left only (S3). Silenced in the extracellular experiments: the left thalamus or left ALM, ipsilateral to the recording. Fig. 1's legend reads "Contra / ipsi refer to the photoinhibited left hemisphere" (S3). Contralateral ALM was silenced only during whole-cell recording (S4). S2's site, ML -0.90 and DV -4.10, differs from S4's fiber, ML 0.85 and DV 4.0, by 0.05 mm and 0.1 mm. | Stated by S3, S4, read in S2 |
| Units in total | "In ALM, 1214 single units were recorded across 57 behavioral sessions", "In thalamus, 790 single units were recorded across 73 behavioral sessions" and "In SNr, 227 single units were recorded across 23 behavioral sessions" (S3). That is 21.3 ALM units and 10.8 thalamic units a session on average, computed here and not stated. ALM units are split by spike width into 166 putative fast-spiking, 1006 putative pyramidal and 42 intermediate units, the last excluded, and 672 of the 790 thalamic units are kept as putative thalamic neurons (S3). Fig. 3 uses 314 ALM units with at least 5 silenced trials, from 3 mice, and Fig. 5 uses 160 units from 2 mice (S3, S4). | Stated by S3, S4 |
| Units per trial | Not stated by S3, which counts units per area and not units recorded together. By the Chen card's count, the median over the trials used of the units recording a trial, S2 holds 33 ALM units on its 127 undisturbed correct and incorrect trials, 29 counting only wide-spiking units. S2 stores no recording span, so a unit counts as recording a trial when its first spike is at or before the trial's start and its last spike at or after its end, as T-I18 did for Inagaki. Counting the units with at least one spike in the trial gives 28 and 24. 13 of the 127 trials come before the first unit's first spike at 250.16 s and hold none. On the 35 silenced correct and incorrect trials the median is 34, and 30 wide-spiking. S2 holds no thalamic units. S5, a thalamic session, holds 16 units in all, so at most 16 a trial. Beside Chen's 127 and Inagaki's 48. | Not stated by S3. Computed in S2 for ALM, bounded in S5 for the thalamus |
| Cell types | "Wide width spiking", 32 units in S2, and "Narrow width spiking", 4 units. S3's three classes by spike width, with the intermediate class excluded, are not carried into the file, which has two. | Read in S2, in conflict with S3 |
| Positions | `unit_x`, `unit_y` and `unit_z` in mm with no stated frame. In S2 `unit_x` is 1.25 for every unit while the electrode table's `x` is 0.9 for every channel, `unit_y` runs from -0.98 to -0.16 and `unit_z` takes 2.5 or 2.75. | Read in S2, frame not stated |
| Outcomes and side | Per trial, `type` and `response` (S2). On correct and incorrect trials the lick's side follows from the two. On early-lick trials it does not. | Read in S2 |

## 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per session | Not stated (S3). S2 holds 223 trials, 113 lick-left, 100 lick-right and 10 non-performing, the first 10, with `is_good` 0. Of the 213 performing trials, 98 are correct, 64 incorrect, 35 early lick and 16 no response. | Not stated, one session read |
| By trial type and light | In S2, undisturbed lick-left trials are 42 correct, 23 incorrect, 15 early lick and 12 no response, and undisturbed lick-right trials 39, 23, 12 and 3. Silenced lick-left trials are 0 correct, 17 incorrect, 3 early lick and 1 no response, and silenced lick-right trials 17, 1, 5 and 0. | Counted in S2 |
| Training trials | S2 holds 81 undisturbed correct trials without an early lick, 71 of them with units recording, 40 lick-left and 31 lick-right, half of which would train a decode. S3 computes selectivity on correct trials only. | One session read |
| Silenced and error trials | S2 holds 35 silenced trials with a response and no early lick, 34 of them with units recording, and 46 undisturbed incorrect trials, 43 with units recording. Undisturbed performance is 81 of 127, 63.8%, against S3's "mean percent correct 77.6%" over its behaviour sessions. | One session read |
| Beside the v2 toy | S3 gives 314 ALM units recorded under thalamic silencing at 10 mW in 3 mice and 160 at 0.5 mW in 2 mice. At S3's average of 21.3 ALM units a session that is about 15 and 7.5 sessions, and at S2's 35 responded silenced trials a session about 520 and 260 silenced trials. The 5 VGAT-ChR2-EYFP mice hold 29 extracellular files in S1, one read as ALM (S2) and one as thalamus (S5). Which of the other 27 are ALM sessions is held only in each file. | An estimate from one session and S3's totals |

## 5. What the test would be

Thalamic silencing pushes on the store from outside ALM, through its input, where Inagaki 2019
and Chen 2021 both silence ALM itself. Guo's push has a different shape from theirs. The light
covers the whole delay and ends at the go cue (S3, S2). At 10 mW it silences ALM rather than
moving it along the plan axis, "ThalALM photoinhibition decreased ALM activity to 6% of control"
(S3), and S2's ALM rate is near zero from 0.035 to 0.145 s. ALM then rebounds and recovers in part
while the light is still on (S2, S3 Fig. 4b). At 0.5 mW ALM keeps most of its rate and loses
selectivity (S3, Fig. 5), which is closer to a push, but S4 places it in 2 mice and S2 does not
hold it. Each claim below is taken model-based and pooled.

| Claim | Model-based | Pooled |
|---|---|---|
| A, more than one resting state along the plan axis | No. The grid forward filter needs a decoded position on each trial, and S2 holds 33 units a trial, fewer than the 40 the nuisance table asks of a trial and fewer than Inagaki's 48, where the pooled reading error R was already 1.83 against Chen's 0.542 (`reports/bio/nuisance_table.md`). | Not as specified. On silenced trials the last 100 ms of the delay fall in the light's ramp, where S2's ALM rate runs from about a quarter of the undisturbed rate to about twice it, so the endpoints read the push and the rebound after it, not a state activity returned to. Under 0.5 mW the same window would read where activity rests under a weak push that is still on, which is another test and would need its own registration. |
| B, the state follows the plan and not the cue | No, for the reason given under A. | Yes in form. The endpoints are read on undisturbed trials, so the light's design does not matter. On incorrect trials the lick's side follows from `type` and `response`, and the coding direction comes from correct trials. S2 holds 43 undisturbed incorrect trials and 71 undisturbed correct ones with units recording. |
| C, a push past the margin flips and a push short of it recovers to one of the two states | No. A predicted flip share by site and power needs the store fitted to each session's decoded paths, which needs the units A lacks. | Recovery, no. The light ends at the go cue, so no delay is left in which activity could return to an undisturbed endpoint, where Inagaki's early light stopped 1 s into a 2 s delay (T-I29). Flip share by push strength, yes in form, from outcomes alone. S2 gives one condition, the left thalamus at 10 mW. S4 gives the thalamus at 0.5 mW and ALM at 0.75 or 1.5 mW in other mice, so site and power vary across mice and sessions, not within S2. |
| D, errors grow with the delay at the rate the store's lifetime sets | No. | No. S3 gives two delays, 1.2 and 1.3 s, and S2's is fixed within the session, so the delay changes only between sessions, and by 0.1 s. |

A unilateral push from outside should drive the state toward one well, so its flips should fall on
the trials whose plan was the other side. S2's outcomes are one-sided in that way, counted from the
stored outcomes with no fitting, on trials with a response and no early lick. Their direction is
the opposite of S3's Fig. 1d, which must be settled before any flip share is read (Traps).

| Condition, one session (S2), no fitting | Trials | Right licks | Share |
|---|---|---|---|
| Lick-left, no light | 65 | 23 | 35% |
| Lick-left, left thalamus at 10 mW | 17 | 17 | 100% |
| Lick-right, no light | 62 | 39 | 63% |
| Lick-right, left thalamus at 10 mW | 18 | 17 | 94% |

## 6. Traps

- Under silencing of the left thalamus S2's mouse licks right on 34 of 35 trials. S3's Fig. 1d,
  and the "contralesional neglect" of S1's description and S3's abstract, put the bias the other
  way, toward the silenced side. Either S2's `type` labels are mirrored against S3's convention,
  or 10 mW in VGAT-ChR2-EYFP mice biases the other way from the Gad2-IRES-Cre mice of Fig. 1d.
  S3 states the bias's direction only for those mice, 9 sessions in 4 mice. S4 gives early-lick
  and no-response rates for 13 sessions of thalamic silencing without naming the mice or the
  lick's direction. One file cannot tell which.
- `pole_out_time` is described as "onset of pole moving out" (S2). S3's pole is in reach 1 s after
  0.2 s of travel, so it starts out 1.2 s after `pole_in_time`, and S3's sample ends 0.1 s later.
  In S2 the gap is 1.300 s, and ALM's rate falls 0.015 s after `pole_out_time` under a light S3
  starts at the delay's beginning. So `pole_out_time` sits where S3 puts the end of the sample,
  and either the column's description or S3's timing is off by 0.1 s.
- The electrode group's coordinates are not the recording's. S5's group reads "brain_region:
  Thalamus" with "coordinate_ap: 2.50" and "coordinate_ml: -1.50", ALM's coordinates and the same
  as S2's ALM group. Only `brain_region` tells the area.
- The signs of ML differ between sources. S2 gives left ALM ML -1.50 and the left thalamic site ML
  -0.90, while S4 gives the left thalamic fiber ML 0.85 and contralateral ALM "L -1.5mm".
- The light's onset, offset and ramp are not stored, only its power and the word "delay" (S2).
- The light covers the whole delay, so the last 100 ms of the delay on a silenced trial is the
  ramp, and S2's ALM rate there rises to about twice the undisturbed rate before the go cue.
- ALM rebounds under the light. S3 measures 20 to 120 ms after light onset because that window
  "excludes the subsequent transient rebound activity in thalALM and ALM observed during prolonged
  photoinhibition", and S2's rate exceeds the undisturbed one 0.205 to 0.235 s after
  `pole_out_time`.
- No recording span per unit. In S2 first spikes run from 250.16 to 997.40 s and last spikes from
  1296.30 to 1987.47 s, so the count of units recording a trial depends on how a span is inferred
  (T-I18).
- No licks are stored, so an early lick's side and time are unknown, and every early-lick trial in
  S2 has a lengthened sample or delay.
- 25 trials, the first 10 of them non-performing, come before the first spike, 13 of them
  undisturbed correct or incorrect trials.
- S2 holds one power. S4 places 0.5 mW in other mice, and whether any session holds two powers or
  two sites is not known from one file.
- The ALM power is 1.5 mW in S3's Methods and 0.75 or 1.5 mW in S4.
- 137 extracellular files against 153 sessions in S3. Whether the SNr sessions are among them was
  not checked.
- Undisturbed performance in S2 is 63.8%, against S3's mean of 77.6%.
- The file has two cell types and S3 three, so S3's exclusion of intermediate spike widths cannot
  be repeated from the label.
- The session times in S1 and S2 cannot be recording times, and the recording date is not stored.

## Can this data test the store?

Model-based tests: no. S2's ALM session holds 33 units a trial, 29 wide-spiking, beside Chen's 127
and Inagaki's 48, and S3's totals give 21.3 ALM units a session on average, so S2 holds more
units than the average session. The model-based instrument decodes a position on every trial, and
the nuisance table already asks for 40 units recording a trial. The light also runs to the go cue,
leaving no recovery window, and each session has one delay.

Pooled tests: not yet. They average along the coding direction across sessions, and 33 units a
trial is enough to build one. B can be read on undisturbed error trials, and the flip share by site
and power from outcomes alone. A as specified and C's recovery cannot be read, since the light
covers the whole delay, and D cannot, with two delays 0.1 s apart. Before B or the flip share, the
direction of S2's bias against S3 must be settled, and the ALM sessions with silencing must be
found file by file.

S2's outcomes were read for this note, the licks on its 35 silenced trials among them. If Guo is
ever scored, S2 belongs to the fit half by rule, as Finkelstein's S5 did (D-188).
