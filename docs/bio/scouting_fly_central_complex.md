# Scouting note: fly datasets for a held internal variable

Written on 2026-10-31 on the pattern of the Finkelstein and Guo notes, for the fly slot. The
Anderson lab's line-attractor datasets are not fly. All three deposits are mouse hypothalamus, DANDI
gives the species of every file as Mus musculus, the house mouse, and what they hold is recorded in
the first section below because they may serve the mouse engine. The fly targets are then three
central complex datasets in which a persistent variable is held as a bump on a ring of neurons: the
heading bump of Kim et al. 2017, the stored goal of Mussells Pires et al. 2024 and the goal and PFL3
cells of Westeinde et al. 2024. Kim 2017 and Mussells Pires 2024 are scouted in full. Westeinde 2024
has no public deposit and is scouted from its paper. Metadata were read through the DANDI, Figshare,
Zenodo, Dryad, GitHub and NCBI E-utilities APIs. Eight small files were fetched, listed under the
sources. Nothing was registered and nothing was fitted. Each item says which source states it, or
that it is not stated.

Sources read:

- S1. The Janelia Figshare collection "Ring attractor dynamics in the Drosophila central brain",
  10.25378/janelia.c.3924055.v1, read through Figshare's API: the collection's description and
  its 9 items with their sizes, licences and MD5 digests.
- S2. The collection's code archive, `ringattractor.zip`, 748,696 B, MD5
  1d7e7d6d91a9413f1cd3afb8e40e180c matching Figshare's, SHA-256
  712382f1eab5f3c37ff036b260adb7e60dc807336c96ef39b468455c2f39aec1. Fetched with no account into
  `data/raw/kim2017_scout/` of the rp-3-expts checkout, outside git, and read as text with
  Python's zipfile from a script kept outside that directory: `README.md`,
  `License, Data Agreement.md`, `MAIN.m` and the analysis scripts. Nothing was extracted or run.
  Beside it, the README of github.com/hrouault/RingAttractor, read through GitHub.
- S3. The member listings of two processed zips of S1, `04._powerbox_bump_shifting.zip`
  (6,007,486,622 B) and `10._powerbox-flow2.zip` (6,919,981,736 B), read from each zip's central
  directory by 4 HTTP range requests. No other part of those zips was read except S4 and S5.
- S4. One session's file from the first of those zips,
  `bump_v1_ss96x3_20160329b_204601_compact.mat`, 12,635,236 B, fetched alone by range requests,
  its CRC-32 matching the zip's, SHA-256
  3dd8023d82692fc31bbae5de1967e323cec0a408717f87d69df4ecd52f6e4115. Figshare gives an MD5 for
  the whole zip only. It sits in `data/raw/kim2017_scout/f04_20160329b/` and was read read-only
  with scipy under `python -I`. It is the smallest compact file of the 13 flies the bump-shifting
  script lists.
- S5. One session's file from the second zip, `20160815_d_compact.mat`, 18,186,970 B, fetched the
  same way, CRC-32 matching, SHA-256
  6f12940fb7591b5b1de5f7c15388560a8ee568c8ad0d0e1ac0fcfab976b953f5, in
  `data/raw/kim2017_scout/f10_20160815d/`. It is the smallest compact file of the 11 flies of
  the two-site power protocol.
- S6. The abstract of Kim, Rouault, Druckmann and Jayaraman, Science 356, 849 (2017),
  10.1126/science.aal4835, through PubMed E-utilities. The paper at science.org refused with HTTP
  403, and it is not in PubMed Central, so its Methods, Results and figures were not read. A PDF
  that a web search offered at escholarship.org turned out to be Kim et al. 2019, not this paper.
- S7. Mussells Pires, Zhang, Parache, Abbott and Maimon, Nature (2024), "Converting an allocentric
  goal into an egocentric steering signal", 10.1038/s41586-023-07006-3, read in full text as
  PMC10881393 through E-utilities.
- S8. Zenodo record 10145317, "Mussells Pires et al, Converting an allocentric goal into an
  egocentric steering signal [Data]", read through Zenodo's API, its 453 B `README.md`, and the
  listing of all 819 members of its `processed_data.zip` by 4 range requests.
- S9. Five members of S8's zip, each fetched alone by range requests into its own new directory
  under `data/raw/mussellspires2024_scout/`, each CRC-32 matching: the `README.md` (963 B) and
  `summary.csv` (2,689 B) of `shared_data/FC2_stimulation/`, the `README.md` (960 B) and
  `summary.csv` (1,701 B) of `shared_data/EPG_FC2_imaging/`, and one FC2 stimulation recording's
  imaging file, `2022_02_06_0002_im.h5`, 1,034,141 B, SHA-256
  a32fc77855ebf37f9b6e957e6407572de685ab1546b6182ffd6f5286a2cb2187, read with h5py. Zenodo gives
  an MD5 for the whole zip only.
- S10. Westeinde, Kellogg, Dawson, Lu, Hamburg, Midler, Druckmann and Wilson, Nature (2024),
  "Transforming a head direction signal into a goal-oriented steering command",
  10.1038/s41586-024-07039-2, full text as PMC10881397. Beside it, the listing of
  github.com/wilson-lab/WesteindeWilson_AnalysisCode through GitHub's API, and searches of
  Zenodo, Dryad, DANDI and Figshare for the first author that found no data deposit.
- S11. Noorman, Hulse, Jayaraman, Romani and Hermundstad, Nature Neuroscience (2024),
  10.1038/s41593-024-01766-5, full text as PMC11537979, and its Figshare record
  10.25378/janelia.26169355 through the API. Read for question zero.
- S12. Papers that describe Kim 2017, read for that only: Kim, Hermundstad, Romani, Abbott and
  Jayaraman, Nature (2019), PMC8115876, and Turner-Evans et al., Neuron (2020), PMC8356802.
- S13. The Anderson lab deposits DANDI 001037, 001097 and 001131 through DANDI's API (version
  metadata and the asset listings with per-file metadata), and their papers in full text: Vinograd
  et al. 2024, PMC11499281, Liu et al. 2024, PMC11499253, Mountoufaris et al. 2024, PMC11490375,
  and Nair et al. 2023, PMC9990527.
- S14. For the set-aside list: the data statements of Jung et al. 2020, PMC6981076, Chiu et al.
  2025, PMC12296262, and Deutsch et al. 2020, PMC7787663, DANDI 000289 and Basnak et al. 2025,
  PMC12321575, and the Figshare record of Dan et al. 2024, 10.25378/janelia.25655817.

Against the brief:

- Mussells Pires 2024 is from the Maimon lab at Rockefeller, with Abbott, not the Jayaraman lab.
  The byline is Mussells Pires, Zhang, Parache, Abbott and Maimon in S7 and S8, and its code is
  archived as "MaimonLab/Converting_allo_goal_to_ego_steering" (S8).
- Westeinde 2024 pushes its cells chemogenetically, with ATP onto P2X2 channels, and not
  optogenetically, and its data are on request only (S10).
- Kim 2017's paper refused, so its protocol is read here from the deposit's own code and files.

## The Anderson lab deposits, which are mouse

| Item | What the sources say | Status |
|---|---|---|
| Species | All three deposits give Mus musculus, "House mouse", as their only species, and every file's subject is male mouse in 001037 and 001131 (S13). The papers name C57BL/6N mice with Esr1-Cre and VMHvl recordings (S13). | Stated. Not fly |
| 001037, Vinograd et al. 2024 | "Causal evidence of a line attractor encoding an affective state", CC-BY-4.0, version 0.260609.1402, 13 files, 57,928,476 B, 12 subjects (S13). Seven files are "Simplified 2-photon calcium imaging export during observation of aggression and optogenetic activation of rSLDS-defined neural dimensions", one adding "some optional 8 ISI perturbation sessions may be absent when not uploaded". Five are one-photon miniscope sessions during engagement and observation of aggression, and one is a two-trial observation session (S13). | Stated by S13 |
| 001037's perturbation | Holographic activation of neurons on the integration dimension: "Repeated pulses of optogenetic stimulation (2 s, 20 Hz, 5 mW) were delivered with a 20 s interstimulus interval (ISI)", and an Extended Data legend compares "1mW per neurons (blue) and 5mW per neuron (red)" (S13). The abstract: "On-manifold perturbations yielded integration of optogenetic stimulation pulses and persistent activity that drove the system along the line attractor, while transient off-manifold perturbations were followed by rapid relaxation back into the attractor." Two powers, a recovery window between pulses, and 7 or 8 mice by the legends (S13). | Stated by S13. Whether every file holds the pulse times was not checked |
| 001097, Liu et al. 2024 | "Encoding of female mating dynamics by a hypothalamic line attractor", CC-BY-4.0, version 0.260624.0330, 107 files, 413,704,897 B, 26 subjects (S13). Sessions named `WT_3d_mating_d1` to `d3`, `WT_7d_mating_d1` to `d7`, `OVX_3d_mating`, receptive and primed sessions, and `wireless_opto`. Files read "Neural: z-scored fluorescence at 10.0 Hz" or raw fluorescence (S13). | Stated by S13 |
| 001097 across days | The paper images "the same animals during daily mating tests (n = 6 mice)" over 3 to 7 days, and was "able to obtain data from 1 sexually receptive day and 2 unreceptive days and to align neurons from those recordings across days" (S13). That is experience across days in the same mice, not training on a task. The wireless optogenetics drove Sf1 cells in the male partner to end copulation (S13), not the female's own cells. | Stated by S13 |
| 001131, Mountoufaris et al. 2024 | "A line attractor encoding a persistent internal state requires neuropeptide signaling", CC-BY-4.0, version 0.260601.1203, 10 files, 115,455,468 B, 10 subjects, five control and five mutant mice in resident-intruder sessions (S13). The paper's own statement reads "will be deposited in the DANDI repository and can be shared by the lead contact upon reasonable request" (S13). | Stated by S13 |
| Nair et al. 2023 | The first line-attractor paper says "Source data used in this paper will be shared by the lead contact upon request" (S13), and DANDI's search for VMHvl returned nothing. | No deposit found |

## A. Kim et al. 2017, Janelia Figshare collection 3924055

### 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | The Figshare collection, published 2017-11-30, which says "All source code and data to reproduce the results can be found in this collection" (S1). It also points to research.janelia.org/jayaraman/KimRouaultScience2017_Downloads/ and to github.com/hrouault/RingAttractor, which holds only the simulation and bump-fitting code (S1, S2). | Stated by S1 |
| Licence | "CC BY-NC 4.0" on all 9 items (S1). The archive's data agreement: "You may use, copy, modify, display and distribute the Data for any non-commercial research or educational purpose", and "Any redistribution of the Data must contain or reference these terms" (S2). | Stated by S1, S2. Non-commercial only |
| Size and access | 431,375,480,720 B in all, open with no account (S1). Processed data in 4 zips of 2,153,783,308, 6,007,486,622, 6,919,981,736 and 1,956,660,792 B, 17,037,912,458 B in all. Raw data in 4 zips of 103,738,485,681, 128,895,452,292, 138,021,105,299 and 43,681,776,294 B. Each experiment is one zip, so one session can be had only by range requests on its zip, as here (S3 to S5). Over the 5 GB that needs approval in one go, unless fetched member by member. | Stated by S1 |
| Format | MATLAB 5.0 MAT files, four per session: `_behavior.mat`, `_imageStack.mat`, `_compact.mat` and `_Bayesian.mat` (S3, S4). Zip 04 holds 42 compact, 42 behaviour, 42 image-stack and 23 Bayesian files, and zip 10 holds 21 of each kind (S3). | Read in S3, S4 |
| Digests | MD5 per zip only (S1). | Stated by S1 |

### 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Preparation | "We combined two-photon calcium imaging in head-fixed flying flies with optogenetics to overwrite the existing population representation with an artificial one, which was then maintained by the circuit with naturalistic dynamics" (S6). | Stated by S6 |
| Protocols | `MAIN.m` and the scripts' fly lists name seven experiments (S2). Optogenetic bump shifting for Fig. 2 and 3, 13 flies. Its control without CsChrimson, 10 flies. A dose-response measure for Fig. S2B, 9 flies. Two sites lit at once for Fig. S2G, 10 flies. The power needed to make the bump jump between two sites for Fig. 4E to G, 11 flies, and between three sites for Fig. S4C to E, 10 flies. The behavioural effect of bump shifting for Fig. S2E, 10 flies. The first four sit in zip 04 and the two power experiments in zip 10, 13, 9, 10 and 10 sessions making zip 04's 42 and 11 and 10 making zip 10's 21 (S2, S3). | Read in S2, S3 |
| Bump shifting in S4 | 20 trials of 6.5 s ("duration: 6.5"). A bar is shown in closed loop before the light, the panel switches to a blank pattern 0.13 s after light onset, the light runs from 1.00 to 1.98 s of the trial at a power setting of 35 on one of 7 sites, and the trial runs on in the dark to 6.54 s, so 4.56 s are recorded in darkness after the light ends (S4). The code's comment reads "I used 35% stimulation" (S2). | Read in S4 |
| Graded power in S5 | The acquisition script stored in the file sets a reference light `pbpwr1 = 24`, `stim1 = 2.88` and `stim2 = 2.88` seconds, `no_stim_end = 5` seconds, and a grid `linspace(1,30,20)` for the second light (S5). Over the file's 15 trials the second light's stored power is 10, 8, 6, 5, 4.8, 5, 5.2, 6, 5.5, 5, 5.4, 5.2, 5, 5.2 and 5.2, values not on that grid, at ROI 11, after a reference light at ROI 6 or 2. Trial 0's windows run 9.35 to 12.55 s and 12.55 to 15.67 s, and 3.63 to 4.15 s are imaged after the second window on each trial. The panel is blank on all 15 trials (S5). The script's own comment calls the experiment "Flow vs. Jump", with "a following stimulation at one of 5 positions with varying power" (S2). How the trial powers were chosen is not stated. | Read in S5, rule for the powers not stated |
| Units of power | Settings with no unit in the files. Milliwatts are not stated in anything read. | Not stated |
| Per-trial labels | `TP_info.powerBox` with the lit rectangle, its power and whether it lights odd or even scan lines, `powerBoxStartFrame` and `powerBoxEndFrame`, and behaviour channels `Xpos`, `Ypos`, `LWB`, `RWB`, `L_R`, `Freq` and `Puff` at 1 kHz and at the imaging rate (S4). S5 adds the reference and second powers and positions, the two windows and the ROI each light hit. | Read in S4, S5 |
| Behaviour | Wingbeat amplitudes, their difference and frequency, and an air puff channel (S4). What the shifted bump did to steering is in Fig. S2E, which was not read. | Read in S4, result not read |

### 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Cells | The driver appears in file names only as "ss96" (S3). Which cell type it labels is not stated in anything read, the paper having refused. Later papers cite Kim 2017 for E-PG neurons, "as has been strongly suggested previously (Kim et al., 2017" (S12). | Not stated by the deposit |
| ROIs | 16 ROIs on the ellipsoid body image, plus one other ROI, in each trial of S4 and in S5 (S4, S5). The analysis code wraps their index around 16, treating them as a ring (S2, `da_MIO05.m`). Each ROI pools many neurons, so the units here are wedges of the ring, not cells. | Read in S2, S4, S5 |
| Time resolution | S4 stores 657 samples a trial at 0.01 s steps, in volumes of 9 frames of which 2 are discarded, so one volume each 0.09 s, computed here. S5 stores samples at a median 0.019 s, in volumes of 7 frames with 1 discarded, about 0.13 s a volume, computed here (S4, S5). | Read in S4, S5 |
| Traces | Fluorescence per ROI as `time_series`, with `_odd` and `_even` versions, since the light scans odd lines while even lines image (S4, and `da_MIO05.m` in S2). The values are not labelled as ΔF/F. The Bayesian files hold "the software used to fit multiple bumps on the ring" applied to each session (S2). | Read in S2, S4 |
| Outcomes | Steering from the wingbeat channels. No choice in a task, the held variable being the heading itself. | Read in S4 |

### 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per session | S4 holds 20 bump-shifting trials, S5 15 power trials (S4, S5). Other sessions not read. | Two sessions read |
| Per protocol | Flies per protocol from the scripts' lists, 9 to 13 (S2). Trial totals are not stated, the paper having refused. | Not stated |
| Light at the lit site, no fitting | In S4, during the last part of the light the even-line peak sits within one ROI of the lit ROI on 20 of 20 trials. From 2.0 to 4.5 s after the light it sits within one ROI of the lit ROI on 5 trials and within one ROI of the bump before the light on 6. On the 15 trials whose lit ROI was 3 or more ROIs from the bump, 3 stay near the lit ROI and 3 return near the start. Counted here from peaks of 3-ROI averages, as the deposited code finds them. In darkness the bump also moves with the fly's attempted turns, so this count does not by itself separate a return from drift. | Counted in S4, one fly |

### 5. What the test would be

A proposal. A ring is a flat valley floor closed on itself, and Kim's light writes the ball at a
new place on it. On a flat floor the ball should stay where the light left it, apart from the
moves the fly's own turns make, while on a floor broken into wells it should slide to the nearest
well. The test reads, in the 4.56 s of darkness after each light in the bump-shifting protocol,
where the phase goes, with the fly's turning from the wingbeat difference taken off it, and the
summed amplitude across the 16 ROIs beside it. The power protocols of zip 10 give the barrier:
whether a second light jumps the bump to its site or drags it along the ring, at stepped powers,
with about 4 s imaged afterwards. The engine would need a ring landscape, a push of set power and
site, and a reading of the phase with the fly's self-motion as an input, none of which the
mouse instrument has. With 16 wedges and a volume every 0.09 to 0.13 s, the phase is resolved to
22.5° a wedge before interpolation.

### 6. Traps

- The paper refused, so the protocols, figure numbers and fly counts come from the deposit's code
  and two files, and nothing was checked against the paper's text.
- Non-commercial licence only (S1, S2).
- Each experiment is one zip of 2 to 7 GB processed and 44 to 138 GB raw (S1), so a session needs
  range requests on its zip.
- The power is a setting with no unit (S4, S5), and the rule for the trial powers in S5 is not
  stated.
- The light and the imaging share the scan, odd lines lighting and even lines imaging (S4), so a
  trace's `_odd` version carries the light.
- In darkness the bump moves with the fly's turns, so a drift after the light mixes the floor's
  slope with self-motion.
- The 16 ROIs are drawn per session on the image (S4), so wedge 1 is not the same place across
  flies.
- The driver is named only "ss96" in the files, and the cell type is not stated in the deposit.
- The scripts read the no-CsChrimson control from a raw folder numbered 08, which is not among the
  deposited zips, while its processed files sit in zip 04 (S2, S3).

## B. Mussells Pires et al. 2024, Zenodo 10145317

### 1. Availability

| Item | What the sources say | Status |
|---|---|---|
| Deposit | "Source data for scatter plots and tuning curves, minimally processed data (such as mean fluorescence time series) and immunohistochemistry stacks are available at 10.5281/zenodo.10145317. Raw data can be made available upon request" (S7). Code at 10.5281/zenodo.10232698 (S7, S8). | Stated by S7, S8 |
| Licence | "cc-by-4.0", open access (S8). | Stated by S8. No blocker |
| Size and access | Three files: `processed_data.zip` 27,034,052,162 B, `source_data.xlsx` 526,695 B and `README.md` 453 B, with MD5s (S8). The zip's 819 members hold uncompressed 24,955,012,045 B of immunohistochemistry, 20,840,645,223 B of electrophysiology, 2,119,150,007 B of the wind task, 310,888,277 B of EPG and FC2 imaging, 132,155,359 B of FC2 stimulation and smaller PFL3 folders (S8). The FC2 stimulation folder alone is under the 200 MB limit, by range requests. | Stated by S8 |
| Format | Per recording an `_abf.h5`, behaviour "50 Hz beahvior downsampled", and an `_im.h5`, imaging (S9). Both are pandas tables in PyTables layout, whose column names sit in pickled attributes. Here they were read as strings from the attribute bytes and nothing was unpickled (S9). | Read in S9 |
| Raw data | "Raw data are not uploaded for reasons of space, but can be made available upon request" (S8). | Stated by S8 |

### 2. What the task gives us

| Item | What the sources say | Status |
|---|---|---|
| Task | Head-fixed flies walk on a ball and hold an arbitrary heading to a bar in closed loop, called menotaxis (S7). The goal is the fly's own, not trained. | Stated by S7 |
| Goal set by light | "we co-expressed the red-shifted channelrhodopsin CsChrimson40 and sytGCaMP7f4 in FC2 neurons and used a two-photon laser to repeatedly reposition the FC2 bump at one of two locations, separated by approximately half the width of the fan-shaped body" (S7). "The stimulation period lasted 30 s and the inter-trial period lasted 60 s." "We used a stimulation power of ~50 mW in these experiments" (S7). | Stated by S7 |
| Protocol in S9 | 962.8 s of imaging: 62.3 s labelled inter-trial, then five lights at A and five at B, alternating, each about 30 s and each followed by about 60 s labelled inter-trial (S9). | Read in S9 |
| Between lights | "we positioned the stimulation ROI to a more anterior position in the brain, which lacked CsChrimson-tdTomato expression" (S7). | Stated by S7 |
| Graded strength | One power, two sites, one duration (S7, S9). | Stated. Not graded |
| Behaviour | "the behavioural angles flies stabilized for the two stimulation locations differed by 166°, on average" (S7). | Stated by S7 |
| Input push | In the EPG and FC2 imaging, the bar jumps by 90° either way, "The bar then remained static at this new location for 2 s, after which it returned to being under closed-loop control by the fly", five of each sign per recording (S7). The paper reads the FC2 phase as holding through the jump: "That the FC2 phase has the capacity to move by more than 90° within less than 2 s (the magnitude and duration of our bar jumps) suggests that the stability of the FC2 phase during virtual rotations was not due to the FC2 phase simply reflecting a low-pass filtered estimate of the fly's heading" (S7). | Stated by S7 |
| Per-sample labels | `stim_pos` reads 'A', 'B' or 'inter-trial', and `fb_roi_X_photostim` gives "fraction of pixels of column X imaging ROI that are inside the stimulation ROI" (S9). | Read in S9 |

### 3. What the recordings give us

| Item | What the sources say | Status |
|---|---|---|
| Cells and ROIs | FC2 neurons with sytGCaMP7f, 16 fan-shaped body column ROIs, raw fluorescence "(mean pixel value)" in the GCaMP and tdTomato channels (S7, S9). In the EPG and FC2 imaging, bridge glomeruli or columns, with "roi 1 and 18 for EPG recordings are absent" (S9). Each ROI pools many neurons. | Read in S9 |
| Time resolution | "The acquisition rate was 3.32 Hz" under stimulation (S7). S9 has 3,200 samples at a median 0.2973 s, 3.36 Hz. Imaging without light ran at "4.95 Hz" (S7). | Stated by S7, measured in S9 |
| Flies | FC2 stimulation: 16 CsChrimson flies in 30 recordings and 10 control flies in 17 (S9). EPG and FC2 imaging: 15 flies in 27 recordings in the FC2 line and 9 flies in 16 recordings in 60D05, the EPG recordings by elimination (S9). Fig. 2e shows "10 (out of the 16 total) CsChrimson-expressing flies" (S7). | Read in S9 |

### 4. Trial counts

| Item | What the sources say | Status |
|---|---|---|
| Per recording | S9 holds 10 lights, 5 at A and 5 at B, each with its 60 s window after (S9). Other recordings not read. | One recording read |
| In all | At 10 lights a recording, the 30 CsChrimson recordings would hold about 300 lights, an estimate from one file. | Estimate |

### 5. What the test would be

A proposal. The goal is a phase on the fan-shaped body's ring held through walking. The light
writes it at A or B for 30 s, and the 60 s after each light is imaged in the dark of the light
path, so the test reads whether the FC2 phase stays at the written site, returns to the fly's own
goal or spreads out once the light ends, against what a flat ring and a ring of wells predict.
The bar jumps give a second push, on the heading input, at plus and minus 90°, where the goal
should hold. With one power and two sites the push is not graded, so this dataset tests the
floor's shape after a push but not the margin.

### 6. Traps

- The imaging laser may itself drive CsChrimson: "We therefore suspect that at even low laser
  intensities we might have been optogenetically stimulating neurons to some extent", after "the
  middle columns of the fan-shaped body, which are located more superficially, sometimes appeared
  to be persistently active during the inter-trial period, irrespective of the fly's behaviour"
  (S7). That falls on the recovery window.
- The paper does not report the FC2 phase after the light ends. It reports behaviour and the
  phase during stimulation (S7).
- One power and one duration, so no graded push (S7, S9).
- The column names sit in pickled attributes, so reading the files needs pandas with pickle or a
  string read of the bytes, as here (S9).
- 3.32 Hz stated against 3.36 Hz measured in one file (S7, S9).
- Raw fluorescence, not ΔF/F, and a synaptically targeted indicator in FC2 (S7, S9).
- Raw data not deposited (S8).

## C. Westeinde et al. 2024, no public deposit

| Item | What the sources say | Status |
|---|---|---|
| Deposit | "The datasets generated and/or analysed during the current study are available from the corresponding author on reasonable request" (S10). The code repository holds analysis code only, 2,385 KB, in folders for imaging, electrophysiology, iontophoresis and the model (S10). Zenodo and Dryad searches for the first author returned nothing (S10). | Not deposited |
| Perturbation | "we expressed ATP-gated ion channels (P2X2 receptors) in these cells, and we activated them specifically using iontophoresis of ATP into the protocerebral bridge" for PFL2 cells, during electrophysiology (S10). Cue jumps: "the cue was instantaneously jumped every 60 s by ±90° or 180°" (S10). No optogenetic push on the goal is described. Whether the ATP pulses were graded is not stated in what was read. | Stated by S10 |
| Recordings | GCaMP imaging of "23 flies expressing GCaMP under the control of the PFL3 + 2 split-Gal4 line and 33 flies expressing GCaMP under the control of the PFL2 split-Gal4 line", in "10 min trials" with "30 s of darkness" between, and patch-clamp of PFL2 and PFL3 cells (S10). ROIs are bridge glomeruli (S10). | Stated by S10 |
| For this project | The paper reads the goal through its effect on PFL cells and not as a stored bump. It is set aside until data are deposited. | Set aside |

## Set aside

- Anderson lab fly work on persistent aggressive states is genetic and behavioural, with no
  dynamics deposit: Jung et al. 2020 imaged persistent pCd activity after P1 activation but states
  "Source data and analysis code supporting the current study have not been deposited in a public
  repository", Chiu et al. 2025 states "Data is included in the paper and the supplementary
  files", and Hoopfer et al. 2015 is behaviour (S14).
- Deutsch et al. 2020, the Murthy lab's pC1 persistent state in females, states "All data
  generated or analysed during this study are included in the manuscript and supporting files",
  with no repository named (S14).
- DANDI 000289 and Basnak et al. 2025, E-PG imaging with cues of varying reliability and cue
  remapping within a session, 761,176,077,983 B, CC-BY-4.0, no optogenetic push (S14). Set aside
  for this question, kept for a learning question.
- Noorman et al. 2024, Figshare 26169355, 172,523,406 B, E-PG activity in "32 user-defined wedges"
  imaged at 10 Hz in darkness, in trials of 20 minutes, 5 a fly, with no push (S11). Used for
  question zero.
- Dan et al. 2024, Figshare 25655817, 11,318,826,674 B, CC BY-NC 4.0, visual learning in flight
  with trials labelled "'naive', 'train', or 'probe'", but the compass imaging file is
  "60D05_NoLaser", flies without the laser training (S14).
- Kim et al. 2019, data at research.janelia.org, an optogenetic shift of the bump's offset to a
  visual scene imaged before and after (S12). A remapping of the input, not of the floor.
- Turner-Evans et al. 2020, Janelia Figshare, chronic Kir and shibire perturbations, so no
  recovery window (S12).
- DANDI 000247, 000212 and 000250, Vijayan and Maimon egg-laying, a rise to threshold in a few
  oviDN neurons, too few for a population axis, and 000247 is an unpublished draft.
- DANDI 000727 and 001869, Clandinin lab whole-brain imaging during locomotion and looming, with
  no held variable and no push.

## The three questions

0. Shape: does the held variable sit on a ring with a flat floor or in discrete wells? A ring with
   a flat floor, for the E-PG heading bump, at the resolution tested. Noorman 2024 imaged 10 flies
   walking in darkness and found "there were no apparent signatures that the bump drifted to a
   discrete number of stereotypical orientations", and, fitting 8 and 16 Hz sinusoids to drift
   across starting orientations, "We did not see such fluctuations in the data" (S11). Kim 2017
   calls the representation "unique and persistent" and maintained "with naturalistic dynamics"
   (S6), a single bump that stays, but discreteness is not tested in what could be read. For the
   FC2 goal of Mussells Pires 2024 and the goal of Westeinde 2024 the shape is not stated (S7,
   S10).
1. Graded perturbation with a recovery window: yes for Kim 2017, a second light at stepped powers
   from 4.8 to 10 in one fly, a dose-response protocol in 9 flies and lights at 7 sites, with
   about 4 to 4.6 s imaged in darkness after the light (S2, S4, S5). For Mussells Pires 2024, a
   recovery window yes, 60 s imaged after each light, but not graded, one power of about 50 mW at
   two sites (S7, S9), with bar jumps at plus and minus 90° as a push on the input (S7). For
   Westeinde 2024, not deposited (S10).
2. Choice axis and activity axis: yes in form for Kim 2017 and Mussells Pires 2024. Both deposit
   per-ROI traces on a ring of 16 wedges or columns, every 0.09 to 0.13 s in Kim and at 3.36 Hz in
   Mussells Pires (S4, S5, S9). The choice-like axis is the ring's phase, and two states can be
   defined by the lit site against the bump before the light in Kim, or site A against site B in
   Mussells Pires. The activity level is the mean z-scored fluorescence over the 16 ROIs. The
   units are wedges pooling many neurons, not single cells. For Westeinde 2024, not deposited
   (S10).
3. The same animals through learning: no for all three (S1 to S10). Nearest are DANDI 000289's
   cue remapping within a session (S14), Kim 2019's imaging before and after an optogenetic shift
   of the visual map (S12), and Dan 2024, whose trained flies have behaviour only (S14). Among the
   mouse deposits, DANDI 001097 follows the same females over 3 to 7 mating days with neurons
   aligned across days, which is experience and not task training (S13).
