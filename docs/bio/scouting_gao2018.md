# Scouting note: Gao et al. 2018, Zenodo 6647629 and 6653158

Written on 2026-10-29 for the scouting step of D-199, which planned one session of each scouted
dataset to be downloaded. No session was downloaded. Neither Zenodo record holds a session as
its own file, each session sitting inside a zip of 8.6 to 11.9 GB, and neither holds the ALM
recordings the project wants, which are on CRCNS alm-4 behind an account. So no data file was
read, nothing was registered and nothing was fitted. Later that day the one-session scout of
D-201 read CRCNS alm-4's file list (S6) and stopped there, as alm-4 holds the ALM sessions only
inside archives of 4.8 to 7.4 GB, so no session was fetched from CRCNS either. Each item says
which source states it, or that it is not stated.

Sources read:

- S1. Zenodo record 6647629, "Dataset (NWB format) from Gao et al (2018) A cortico-cerebellar
  loop for motor planning", published 2022-06-15, its only version, read with no account through
  zenodo.org/api/records/6647629 and through Zenodo's HTML preview of its zip, which lists every
  entry and its size. Zenodo's zip listing API answered 403. No data file was fetched.
- S2. Zenodo record 6653158, "Dataset (MATLAB format) from Gao et al (2018) A cortico-cerebellar
  loop for motor planning", published 2022-06-16, its only version, read the same way, with the
  previews of its four data zips and its script zip.
- S3. The data description attached to both records, `data description_ALM4_ver2022.pdf`, 7
  pages, 322,524 B, md5 52d47c36989db22c6593c962704f572e, matching Zenodo's listing on both. It
  was fetched outside the repository as documentation. Its first three pages repeat S1's
  description except for the mouse count, and the rest gives the MATLAB file format.
- S4. CRCNS alm-4, where the records' DOI 10.6080/K0NS0S26 resolves: the dataset page and its
  About page under crcns.org/data-sets/motor-cortex/alm-4, and its data description,
  `crcns_alm-4_data_description.pdf`, version 0.6 of 23 October 2018, 6 pages. CRCNS's general
  format note for the Svoboda lab, `Svoboda_lab_data_format_general.pdf`, version 0.9, which S3
  and S4 cite for the meta data file, was read too. No CRCNS data file was fetched, as that needs
  an account.
- S5. The paper, Gao, Davis, Thomas, Economo, Abrego, Svoboda, De Zeeuw and Li (2018), Nature
  563, 113 to 116, 10.1038/s41586-018-0633-x, read as the NIH author manuscript PMC6212318
  (NIHMS1504009) through NCBI's E-utilities: its main text, Methods, figure legends and Extended
  Data legends. The quotes below were checked against it. Its two supplementary PDFs, which would
  hold Supplemental Table 1 (the mice and the manipulated hemispheres) and the Supplementary
  Information, stop at PMC's download check and were not read. The publisher's version was not
  read.
- S6. CRCNS alm-4's `filelist.txt` and `checksums.md5`, read on 2026-10-29 through the repo's
  CRCNS client, `intention.bio.data.crcns`, logged in with Aarushi's CRCNS account, and saved
  outside the repository. The saved `filelist.txt` has the MD5 that `checksums.md5` lists for
  it, 3cb7544d58d6fbb734af22c824e843e2. No data file was fetched and no archive was opened or
  streamed. CRCNS's terms of use were not read for this note.

The project's interest in this paper is the push. Inagaki 2019 and Chen 2021 perturbed ALM
itself. Here ALM is recorded while the cerebellar nuclei (CN) on the other side are excited or
inhibited, a push from outside the store. But the ALM recordings are not in the two Zenodo
records. Both hold the same 185 sessions recorded in the CN, in NWB and in MATLAB, and point
elsewhere for the 54 ALM sessions: "(Data already available at:
http://dx.doi.org/10.6080/K0NS0S26)" (S1, S2, S3).

## 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposits | Zenodo 6647629 holds `datafiles_NWB.zip`, 11,886,183,325 B, md5 fb41644843d71b3d0c078f76b1e6c227, and S3, 11,886,505,849 B in all (S1). Zenodo 6653158 holds `datafiles_1_of_4.zip` to `datafiles_4_of_4.zip`, of 11,443,344,530, 8,591,181,273, 9,260,149,333 and 9,268,156,363 B, `analyses_scripts.zip` of 339,877,520 B, and S3, 38,903,031,543 B in all (S2). The paper names no deposit: "Raw and processed data are available from the corresponding author upon reasonable request" (S5, Data availability). | Stated by S1, S2, S5 |
| What the records hold | The same 185 CN sessions from 18 mice in both: 185 `.nwb` files in the NWB zip, and 185 `data_structure_*.mat` files with 185 `meta_data_*.mat` files across the four MATLAB zips, the session names matching one to one, recorded from 25 July 2016 to 21 May 2017 (S1, S2 previews). This matches "185 sessions (18 mice), CN recording. In some sessions, ALM photoinhibition was tested" (S1, S2, S3). No ALM session is in either record. | Read in the S1 and S2 previews |
| ALM sessions | "34 sessions (9 mice), ALM recording during fastigial or dentate photoactivation" and "20 sessions (4 mice), ALM recording during DCN photoinhibition", "(Data already available at: http://dx.doi.org/10.6080/K0NS0S26)" (S1, S2, S3). That DOI is CRCNS alm-4, in MATLAB: "Total size of the data is about 13 GB" and "A CRCNS.org account is required" (S4). Its file list puts the photoactivation and the photoinhibition sessions in separate archives, each in MATLAB and again in NWB (S6), listed in the table below. | Stated by S1 to S4, listed in S6. Not in the Zenodo records |
| Licence | Zenodo's licence id `cc-by-4.0`, CC BY 4.0, on both records (S1, S2), which covers the CN release. CRCNS alm-4 names no licence on the pages read. It asks users to cite the paper and the dataset (S4). The terms a CRCNS account signs up to were not read. | CC BY 4.0 stated for the Zenodo records. For the ALM sessions not stated, as for Finkelstein (T-F01) |
| One session alone | Not possible from either Zenodo record or from CRCNS alm-4. Each Zenodo session is an entry inside a zip of 8.6 to 11.9 GB, and Zenodo lists an md5 for each zip only (S1, S2). CRCNS alm-4 needs an account (S4), and beyond the account it holds the ALM sessions only inside four `.tar.gz` archives of 4.8 to 7.4 GB, with `checksums.md5` giving one MD5 per archive, so no single session can be fetched alone or matched against it (S6). | Stated by S1, S2, S4, read in S6 |
| Format of the records | NWB files named `<mouse>_<date>.nwb`, two of them `_pene1` and `_pene2` of one day, from 464.3 kB to 515.6 MB, median 93.2 MB, about 23.0 GB unpacked by the preview's sizes (S1). MATLAB session objects from 0.19 to 591.0 MB (S2). | Read in the S1 and S2 previews |
| Format of the ALM files | MATLAB session objects in the Svoboda lab layout that the Chen scouting note lists for alm-7: `trialTypeStr` and `trialTypeMat`, `trialPropertiesHash` with `PoleInTime`, `PoleOutTime`, `CueTime`, `GoodTrials` and `PhotostimulationType`, `timeSeriesArrayHash` with the laser traces, and `eventSeriesHash` with each unit's `eventTimes`, `eventTrial`, `waveform`, `depth`, `channel` and `cellType` (S3, S4). CRCNS alm-4 also holds NWB copies of both sets of ALM sessions beside the MATLAB files (S6). | Stated by S3, S4, listed in S6. No file read |
| Code | `analyses_scripts.zip` holds CN analysis scripts and two compiled `.mat` files, all on CN data (S2 preview). CRCNS alm-4 holds its own `analyses_scripts.zip` beside each set of ALM sessions, whose contents were not read (S6). "Software used for data analysis is available from the corresponding author upon reasonable request" (S5). | Stated by S2, S5, listed in S6 |
| Authors | Eight in the paper: Zhenyu Gao, Courtney Davis, Alyse M. Thomas, Michael N. Economo, Amada M. Abrego, Karel Svoboda, Chris I. De Zeeuw and Nuo Li (S5), matching the citation in S1 to S4. Both records list one creator, Nuo Li of Baylor College of Medicine, and the dataset's own citation is "Li N (2018)" (S1 to S4). | Stated |

CRCNS alm-4's `filelist.txt` lists 12 files, 25,007,980,729 B in all, and `checksums.md5` gives
an MD5 for each of the other 11 and one for `filelist.txt` (S6). The two `datafiles.tar.gz`
archives hold the MATLAB files and come to 12,818,316,239 B, which matches the "about 13 GB" on
the CRCNS page (S4). With the NWB copies and the scripts, the full set is 25.0 GB. Sizes are
those of `filelist.txt` and MD5s those of `checksums.md5`.

| File on CRCNS alm-4 (S6) | Size (B) | MD5 |
|---|---|---|
| `ALM_recording_DCN_photoactivation/datafiles.tar.gz` | 7,418,147,322 | 12e9d7af630523ed2511826eeacf6b48 |
| `ALM_recording_DCN_photoactivation/NWB_files.tar.gz` | 6,930,729,211 | 392938f137664ad73ab29dc8b5b5f3fc |
| `ALM_recording_DCN_photoactivation/analyses_scripts.zip` | 348,724,322 | 601f4b52198614dbd4761a64d2658698 |
| `ALM_recording_DCN_photoinhibition/datafiles.tar.gz` | 5,400,168,917 | 5123dc96df58457f853e2deb5ce479c7 |
| `ALM_recording_DCN_photoinhibition/NWB_files.tar.gz` | 4,848,772,006 | 283ac3b851a837f93b8acc9b835c6b77 |
| `ALM_recording_DCN_photoinhibition/analyses_scripts.zip` | 61,062,496 | 4639a8478bc307fb3a5a4b8f2a53fb58 |
| `Demo_get_performance.m` | 3,485 | 4a70eb60033dbd4c0ed7c1bdde137872 |
| `Demo_get_trial_aligned_raster_PSTH.m` | 4,216 | 717e87873bc8169ca35518ec974e1c63 |
| `docs/crcns_alm-4_data_description.docx` | 41,316 | 3b48240a8d48e50c2dcec44eb0585620 |
| `docs/crcns_alm-4_data_description.pdf` | 220,787 | f29c22cd449c1b7d1567005bdb5493d6 |
| `docs/MATNWB_Tutorial_Documentation.pdf` | 105,740 | 0943321109a93187013af087a3b97e22 |
| `checksums.md5` | 911 | not listed, as it is the checksum file |

## 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Task | Pole location discrimination with the whiskers, the two pole positions "5 mm apart along the anterior-posterior axis and were constant across sessions", reported by licking left or right (S5, Behavior). One mapping from cue to lick throughout, so the cue and the lick differ only on error trials. | Stated by S5 |
| Epochs | A sample of 1.3 s, from the pole's movement onset to 0.1 s after its retraction began, then "The delay epoch (durations, 1.3 s)", then a 0.1 s go cue at 3.4 kHz and a 1.5 s window to lick (S5, Behavior). S1 to S4 give the same 1.3 s sample and delay. Each trial's `PoleInTime`, `PoleOutTime` and `CueTime` are stored, so each trial's delay can be measured in a file (S3, S4). | Stated by S1 to S5 |
| Delay | One length, 1.3 s, in every source. No second delay is named, within or across sessions. | Stated as one value. Variation not stated, no file read |
| Early licks | "Licking early during the trial was punished by a loud alarm sound", a 0.05 s siren, then a timeout of 1 to 1.2 s (S5). Whether the delay restarts, as it does in Finkelstein (T-F05), is not stated. | Stated by S5, the restart not stated |
| Stimulation codes in the ALM files | `PhotostimulationType` 0, no stimulation. 1 and 2, fastigial photoactivation contralateral to the ALM recording, in the sample or in the delay, 500 ms of 5 ms pulses at 20 Hz. 3 and 4, the same for the dentate nucleus. 5 and 6, "DCN photoinhibition (contralateral to ALM recording)" in the delay, for 500 ms or 1.3 s, a 40 Hz cosine. NaN and other codes are to be discarded (S3, S4, paraphrased). Codes 7 to 10, left, right or bilateral ALM and bilateral M1 photoinhibition, belong to the CN recordings (S3). Which codes each ALM session holds is not stated. | Stated by S3, S4 |
| Photoactivation | ChR2 from AAV2-hSyn1-(h134R)ChR2-EYFP injected in the fastigial or the dentate nucleus, light through an implanted fibre, so one nucleus on one side. "pulses of light (5 ms pulse duration) delivered at 20 Hz and a range of peak powers (5, 10, 15mW)", reported as "average powers (0.5, 1, 1.5 mW)" and "measured at the fiber tip", starting "at the beginning of a task epoch" and lasting 0.455 s, 10 pulses, or 1.255 s, 26 pulses (S5, CN ChR2 photo-activation). The ALM recordings used the early delay (S5, main text and Fig 4d), which leaves about 0.8 s of the 1.3 s delay after the light. Fig 4d gives a laser power of 0.5 to 1.5 mW. Whether a session used one power or several is not stated. | Stated by S3, S5 |
| Inhibition of the CN | ChR2 in Purkinje cells (L7-cre × Ai32), light on the cerebellar cortex through a cranial window at 3 mm posterior and 2 mm lateral of lambda, which "silenced fastigial activity" in the characterisation recordings (S5). During ALM recordings, "Photo-inhibition (average power, 1.5 or 4.5 mW) started at the beginning of the delay epoch and continued for 1.3 sec", with a linear ramp of 100 to 200 ms at its end, contralateral to ALM (S5). S1 to S4 give 4.5 mW only. Code 5, 500 ms, is in S3 and S4 but not in S5's account of the ALM recordings. | Stated, the powers in conflict |
| ALM photoinhibition | In the deposits only during CN recordings, codes 7 to 10, in VGAT-ChR2-EYFP mice, 1.5 mW per site, 1.3 s from the delay's start (S1 to S3, S5). S5's Extended Data Fig 10a shows "ALM recording during bilateral ALM photo-inhibition", and 10c holds "Bilateral ALM photo-inhibition trials only (n=690)", but no source read lists those ALM recordings in a deposit. | Stated by S5. Deposit not stated |
| Share of trials | "During ALM recordings, photostimulation was deployed on 33% of the trials" (S5, in both CN sections). A masking flash was given (S5). | Stated by S5 |
| Laser per trial | Each trial's `PhotostimulationType`, and a trace in `timeSeriesArrayHash.value{(1)}.valueMatrix` with `aom_input_trace` and `laser_power`, where "Channel 2 is laser power delivered into tissue in units of mW" (S3, S4). Whether every ALM file holds both channels is not checked. | Stated by S3, S4. No file read |
| Outcomes per trial | `trialTypeMat`, with its rows named in `trialTypeStr`, for example "HitR", "HitL" and "Photostim", and a correct or an error lick left (S3, S4). Rows for no response and for an early lick are not named. `GoodTrials` marks trials to discard (S3, S4). S5 leaves "lick early trials and no lick trials" out of performance, and says no-lick trials "were rare and typically occurred at the end of a session". | Correct and error stated. No response and early lick not stated in the format |
| Behaviour | Fastigial photoactivation in the delay "biased future movements to either the contralateral or ipsilateral direction in individual mice", and "Incorrect choices were induced even when the photostimuli ceased 800 ms before the movement". Dentate photoactivation had little effect on the choice, p = 0.06. Inhibition of the CN in the delay also caused incorrect choices (S5, main text). Shares by power are shown only in plots. | Stated by S5, numbers in plots only |

## 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Probes and area | 32-channel NeuroNexus A4x8 or 64-channel Cambridge NeuroTech H2 probes, one probe inserted 0.9 to 1.11 mm deep at 2.5 mm anterior and 1.5 mm lateral of bregma (S5, Electrophysiology). The raw traces are described as 32 channels (S3). Which probe each session used is not stated. | Stated by S5 |
| Hemispheres recorded and stimulated | One ALM a session. "In 10 mice, recordings were from the left ALM. In 2 mice, recordings were from the right ALM. ALM recordings were always contralateral to the side of CN manipulations" (S5), as the codes say too (S3, S4). All CN stimulation is on one side. Of the 13 photoactivation mice, 3 had the left fastigial and the right dentate nucleus, 3 the right fastigial and the left dentate, tested on separate days, 3 the right fastigial only and 4 the right dentate only (S5). Which of them carried ALM recordings is in Supplemental Table 1, not read. The 12 mice counted by hemisphere match neither S5's 10 and 4 mice with ALM recordings nor S1 to S4's 9 and 4. Whether a file states its hemisphere is not stated: S3 and S4 send the reader to the lab's general format note, which names a meta data template no source read shows. | Stated by S5. Per session not determinable |
| Units in total | "For ALM recordings during behavior (Fig 2), 1309 single-units were recorded in 10 mice across 39 sessions", 1194 putative pyramidal, 82 fast-spiking and 33 of intermediate width, which were excluded. "9 of the 10 mice were tested with CN ChR2 photo-activation during ALM recordings", 912 pyramidal neurons. "For ALM recordings during CN photo-inhibition (Fig 3, Extended Data Fig 5), 490 single-units were recorded in 4 mice across 19 sessions", 454 pyramidal (S5). That is 33.6 single units a session on average in the first set and 25.8 in the second. | Stated by S5 |
| Units per trial | Not computed, as no session was downloaded. The paper restricted its population analysis to "the recording sessions with > 5 neurons recorded simultaneously for > 5 trials per condition", 28 of 39 sessions, holding 8 to 46 neurons recorded simultaneously (S5, Methods). The Chen card's count, the median over the trials used of the units recording a trial, cannot exceed the units a session holds, so on the paper's count no session reaches Inagaki's 48, beside Chen's 127. Entries in `eventSeriesHash` may be "one single unit or multi-unit site" (S3, S4), so a file may count more than the paper did, as Finkelstein's ALM file counted 106 units with its multi-units and 41 without. The 19 sessions with CN inhibition have no stated range. | Not computed. The paper's range stated by S5 |
| Recording span | Each spike carries its trial in `eventTrial` (S3, S4), which is what the project's count needs, a unit's span running from the first to the last trial holding one of its spikes (D-72). No per-unit observation interval is described. | Stated by S3, S4 |
| Unit labels | `cellType` "pyramidal" or "FS", or empty when unclassified, `depth` in µm, `channel`, and waveform snippets 30 samples long (S3, S4). | Stated by S3, S4 |

## 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per session | Not stated in any source read, and no ALM file was read. | Not stated |
| By condition | 33% of trials stimulated during ALM recordings (S5). Pooled over sessions, Extended Data Fig 10d holds "fastigial photo-activation trials (n=337)" (S5). Dentate trials and trials with CN inhibition are not counted. The 690 bilateral ALM photo-inhibition trials of 10c come from ALM recordings no deposit lists. | Stated by S5 for fastigial trials only |
| Error trials | Not stated. | Not stated |
| Sessions | 34 and 20 ALM sessions by S1 to S4, 39 and 19 by S5, 28 of the 39 in the paper's population analysis (S5). | Stated, in conflict |

## 5. What the test would be

A proposal, read against the four claims D-199 registers separately. What this dataset adds is
the push. A fastigial or dentate pulse, or inhibition of the CN, moves ALM's state from outside
ALM, which neither Inagaki 2019 nor Chen 2021 gave the project. The paper's averages already
speak to it. After fastigial photoactivation "Selective persistent and ramping activity was
abolished in most ALM neurons", "Fastigial photo-activation resulted in a collapse of activity
trajectories", and it "altered ALM preparatory activity long (>1 s) after cessation of the
photostimulus", while "activity quickly recovered after dentate photo-activation" (S5). None of
this is a reading of the store, and none of it was computed here.

| Claim | Model-based | Pooled |
|---|---|---|
| A, more than one resting state along the plan axis | The store against single_well by path likelihood needs a position decoded on each trial. At 8 to 46 units a session (S5) the decode would be blurrier than Inagaki's at 48, where v1 was blind (D-131). Not testable. | Two peaks against one in the endpoints along the coding direction over the last 100 ms of the delay on stimulated trials, pooled over sessions. Codes 2 and 4 end about 0.5 s into the delay, so their endpoints come about 0.7 s after the light. Code 6 runs to the go cue with its ramp inside the last 100 ms, so its endpoints are read under the light. Testable in principle, the counts unmeasured. |
| B, the state follows the plan and not the cue | A lick-indexed well against a cue-indexed well needs sessions where the cue and the lick are mapped differently. The pole positions "were constant across sessions" with one mapping (S5), so no session qualifies. Not testable. | On plain error trials, the share of endpoints on the lick's side. Testable in principle, the error trials per session unknown. On pushed trials the paper reports, after a fastigial push, "ALM activity no longer predicts future movement directions after a fastigial perturbation" (S5, Extended Data Fig 10d). |
| C, a push past the margin flips, a push short of it recovers | The predicted flip share by site and power, fit half against score half, needs the per-session fits that the unit count rules out under A. Not testable. | Recovery endpoints after the push against the undisturbed endpoints, by site and power, against a continuum, and the flip share against push strength. This is the test the dataset is for: two sites, fastigial and dentate, three average powers in the paper, 0.5, 1 and 1.5 mW, about 0.8 s of delay after the light, and the laser power stored per trial (S3, S5). Whether sessions hold more than one power is not stated. Code 6 trials leave no time after the light. |
| D, errors grow with the delay at the rate the lifetime sets | One delay, 1.3 s (S1 to S5). Not testable. | Not testable, for the same reason. |

What a first look at one ALM file would read: the codes present, the laser power on each
stimulated trial, the trials by code and outcome, whether no-response and early-lick trials are
marked, the measured delays, and the units recording each trial by D-72. None of it can be read
from the Zenodo records, or from CRCNS alm-4 without opening one of its archives (S6).

## 6. Traps

- The ALM sessions are not in Zenodo 6647629 or 6653158. Both hold only the 185 CN sessions and
  point to CRCNS alm-4, which needs an account (S1 to S4). D-199's plan of one session from these
  records cannot yield an ALM session. This note first named the account as the only block on
  CRCNS, which S6 corrects. CRCNS alm-4 holds the ALM sessions only inside four `.tar.gz`
  archives of 4.8 to 7.4 GB, and its `checksums.md5` gives one MD5 per archive, so no single
  session can be fetched alone or matched against it (S6). D-201's one-session scout stopped at
  the listing for that reason.
- The "about 13 GB" on the CRCNS page (S4) is the two MATLAB archives alone, 12,818,316,239 B.
  CRCNS alm-4 also holds NWB copies of both sets and two script zips, 25,007,980,729 B in all
  (S6).
- No licence is named for the ALM sessions on CRCNS (S4). The Zenodo records' CC BY 4.0 covers
  the CN release (S1, S2).
- No session can be fetched alone from Zenodo, and Zenodo lists md5 checksums for whole zips only
  (S1, S2).
- Session counts disagree. S1 to S4 give 20 ALM sessions in 4 mice with CN inhibition, S5 gives
  19 in 4 mice. S1 to S4 give 34 sessions in 9 mice with photoactivation, S5 39 sessions in 10
  mice, 9 of them photoactivated, and 28 sessions in its population analysis, which its Fig 4i
  labels "28 sessions, 10 mice". The records hold 185 CN sessions, S5 counts CN units "in 18 mice
  across 169 sessions".
- Mouse counts disagree. The records' text says "This dataset contains data from 31 mice" (S1,
  S2), S3 says 70 mice, the paper's whole study (S5), and S4 says 13 mice. S5 names 12 ALM mice
  by hemisphere.
- The photoactivation lasts 0.455 s, 10 pulses, in S1 to S5, and 500 ms in the codes of S3 and S4
  and in S5's Extended Data Fig 9a.
- The power of CN inhibition is 4.5 mW in S1 to S4, and 1.5 or 4.5 mW in S5 for the ALM
  recordings. Code 5, 500 ms of CN inhibition, is in the codes but not in S5's account of the ALM
  recordings.
- The 1.3 s CN inhibition ends at the go cue, with its ramp in the delay's last 100 to 200 ms. On
  code 6 trials there is no window after the light for Claim C, and Claim A's endpoints are read
  under the light.
- Fastigial photoactivation biases the lick to the contralateral side in some mice and to the
  ipsilateral side in others (S5), so a push's direction along the plan axis must be read per
  mouse.
- After a fastigial push the coding direction no longer predicted the lick (S5, Extended Data Fig
  10d). The push may move the state off the plan axis, and a pooled reading along it may miss
  where the state went.
- The task has one mapping from cue to lick, so the cue and the lick differ only on error trials
  (S5).
- The paper's unit counts are single units. The files may also hold multi-unit sites (S3, S4),
  and S5 excludes 33 units of intermediate width, so a file's count and the paper's may differ.
- Two probe types, of 32 and 64 channels, were used (S5), and which session used which is not
  stated.
- The paper's coding direction uses 400 ms windows in 10 ms steps and reads the lick from the
  last 400 ms of the delay (S5). Claim A's pooled reading uses the last 100 ms, a quarter of the
  spikes a trial.
- Trials with `GoodTrials` 0, and codes NaN "and others", are to be discarded (S3, S4).
- S5's Extended Data Fig 10c holds 690 bilateral ALM photo-inhibition trials with ALM recorded,
  but no deposit read lists those recordings.
- S5's supplementary files, with Supplemental Table 1, were not read.

## Can this data test the four claims?

Model-based tests: no. The paper counts 8 to 46 neurons recorded simultaneously in the 28
sessions it could analyse (S5), so its best session sits below Inagaki's 48 units recording a
trial, where the v1 instrument was blind at its blur (D-131), and far below Chen's 127. Most
sessions would also fall short of the 40 units recording a trial that decision 5 asks for and
the nuisance table applies. Multi-unit sites in the files could raise the count, which only a
file can show.

Pooled tests: not yet. The pooled tests of Claims A, B and C average along the coding direction
and need fewer units, and the paper's coding direction at 8 to 46 neurons, against Chen's 127
and Inagaki's 48, still separated the trial types (S5, Fig 4i). The push from the cerebellum, at
two sites and up to three powers with about 0.8 s of delay after it, is what Inagaki and Chen did
not give. But no ALM session is in either Zenodo record, the 54 that exist sit on CRCNS behind an
account with no licence named and inside archives of 4.8 to 7.4 GB (S6), and the trials by
condition, the powers each session used and the units recording each trial are unmeasured. One
ALM session from a CRCNS alm-4 archive would answer those. The one-session scout of D-201 stopped
at alm-4's file list, because no session there can be fetched alone. Claim D cannot be tested
either way, as there is one delay.
