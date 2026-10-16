# Scouting note: Chen et al. 2021, CRCNS alm-7

Written on 2026-10-16, before any Chen file is fetched (#94, D-74). Nothing was downloaded
from Zenodo. Each item says which source states it, or that it is not determinable yet.
The trap ledger's Chen section turns these into expectations to check when the files are
opened.

Sources read:

- S1. The CRCNS alm-7 pages, crcns.org/data-sets/motor-cortex/alm-7 and its "About" page.
- S2. The CRCNS data description, `crcns_alm-7_data_description.pdf`, version 0.3, 29 July
  2022, fetched from crcns.org.
- S3. The Zenodo record 10.5281/zenodo.6713616, read through Zenodo's metadata API and its
  zip preview. No file was fetched.
- S4. Chen, Kang, Lindsey, Druckmann and Li (2021), Cell 184:3717, STAR Methods, in the
  PMC author manuscript PMC8312479.
- S5. `Demo_get_performance.m` and `Demo_get_trial_aligned_raster_PSTH.m`. Their Zenodo
  MD5s match the alm-3 copies already on disk, which were read instead.
- S6. github.com/druckmann-lab/Dual_ALM_RNN, the modelling code S4 names.

| Item | What the sources say | Status |
|---|---|---|
| Probes | Two 64-channel Cambridge NeuroTech H2 acute probes, 2 shanks, 25 µm spacing, Intan RHD2164 sampled at 20 kHz. Waveform snippets are 30 samples at 20 kHz. | Stated by S4, S2 |
| Both hemispheres in one session | Yes. One probe in each of left and right ALM, inserted before each session. Each unit carries a `hemisphere` field. | Stated by S4, S2, S3 |
| Units per session | 19,736 single units over 135 sessions, "71±3.6, mean ± s.e.m." per region and session, and more than 20. 17,949 pyramidal, 1,073 FS, 714 intermediate and excluded. The per-session distribution is not given. | Stated by S4. Distribution not determinable |
| Sessions and mice | 135 sessions. 39 mice by S1 to S3 (9 VGAT-ChR2-EYFP, 30 PV-IRES-Cre x Rosa26-LSL-ReaChR). S4 says 43. Tasks: standard 59, reversed contingency 14, reversed tactile 21, fully reversed 41 sessions. | Stated, with the mouse count in conflict |
| Photoinhibition sites | Code 1 left ALM, 1 spot. Code 2 right ALM, 1 spot. Code 3 bilateral ALM, 4 spots (S2). S4 gives one spot at 2.5 mm anterior and 1.5 mm lateral of bregma for one side, and 8 sites stepped by a galvo, 2 to 3 mm anterior and 1 to 2 mm lateral, for both. | Stated, with the bilateral spot count in conflict |
| Timing | Early delay, 800 ms with a 200 ms ramp-down (S2). S4: from delay onset to 0.9 s before the go cue, 0.8 s with a 200 ms linear ramp, delay 1.7 s. S4 also describes late-delay unilateral photoinhibition, which S2's code list does not name. | Stated |
| Power | 1.5 mW average. One side: 40 Hz sinusoid. Both sides: constant light, peak set for 1.5 mW average per site. Lasers at 473 or 593.5 nm. Late delay: 0.1 to 0.5 mW. The trace's `laser_power` is in mW. | Stated by S4, S2 |
| Trial counts | Photoinhibition on 40% of trials during recording. Per-session counts are not given. | Fraction stated by S4. Counts not determinable |
| File format | MATLAB `obj` structs, `data_structure_<session>.mat` and `meta_data_<session>.mat`, the alm-3 layout with differences: units add `manual_quality_score`, `depth` and `hemisphere`. The trace holds `aom_input_trace` and `laser_power` only, with no lick trace, described as [trialNum x 100000]. | Stated by S2 |
| Zenodo layout | 31 files, 74,146,783,058 B: eight `datafiles_N_of_8.zip`, 18 loose `data_structure_BAYLORGC*_2019_*.mat`, whose 18 metadata files are the whole of `datafiles_6_of_8.zip`, then `analyses_scripts.zip` (35 MB), the two demos, `meta_animal_info.m` and `Data_description.pdf`. The other seven zips are too large for Zenodo's preview. | Stated by S3. Contents of seven zips not determinable |
| Licence | CC BY 4.0. | Stated by S3 |
| Fields the authors' code reads | The demos read `trialTypeStr`, `trialTypeMat` (rows HitR, HitL, ErrR, ErrL, NoLickR, NoLickL, LickEarly, StimTrials), `trialIds`, `trialStartTimes`, `trialPropertiesHash.keyNames` and `.value` (the three timings and `GoodTrials`), and each unit's `eventTimes` and `eventTrials`. The analysis scripts, including `analysis_compile_all_data_2ALM_behavior.m`, are inside `analyses_scripts.zip`. S6 loads only data it generates. | Demos stated by S5. Analysis scripts not determinable |

The whole archive is 74.1 GB, above the 5 GB that needs Aarushi's approval in one go.
