# Scouting note: Dan, Hulse, Kappagantula, Jayaraman and Hermundstad 2024, Janelia figshare 25655817

This dataset images the compass bump, EPG neurons of the 60D05 line, not the goal bump. The scout
stopped at its licence gate by Aarushi's ruling of 26 November 2026 (D-272), and nothing was
downloaded. Nothing is committed, pushed or sent, and no store is fitted.

The paper is Dan, Hulse, Kappagantula, Jayaraman and Hermundstad 2024, Neuron, doi
10.1016/j.neuron.2024.04.036. It was chosen for the fly's cross-species prediction row: the mouse
gate's gain fell as the plan settled, and the fly's prediction is that the compass's response to a
scene jump differs between a goal just learned and a goal long held. Tethered flying flies learn a
goal heading under laser punishment in a visual arena.

Licence: CC BY-NC 4.0, non-commercial use only, as the Kim 2017 note flags it.

## 1. The licence

The record's licence, verbatim, read through Figshare's public API on 26 November 2026,
`api.figshare.com/v2/articles/25655817`: "CC BY-NC 4.0",
https://creativecommons.org/licenses/by-nc/4.0/. The record is version 1, doi
10.25378/janelia.25655817.v1, published on 25 April 2024. The record is saved under
`data/raw/dan2024_scout/record/` outside git. The code is on GitHub, HermundstadLab/flyVisualLearning
(Zenodo 10.5281/zenodo.11062515), and was not read.

## 2. What the record holds

15 files, 11,318,826,674 B, none downloaded, sizes and MD5s from the record:

| file | bytes | MD5 |
|---|---|---|
| `Preproc_AllFly_60D05_NoLaser_CaImaging_FlightBehaviorData.mat` | 4,771,514,566 | 7bd74fa8c2cdef8dd4f8045eb0d0fee7 |
| `Preproc_AllFly_SS00090_KirSilenced_Laser_FlightBehaviorData.mat` | 354,981,403 | 38bdbf5050ad83d54b13b82d9035f8f7 |
| `Preproc_AllFly_SS00090_ParentalControl_Laser_FlightBehaviorData.mat` | 282,903,884 | 4f97e85f4e4670d61118b3348f28014b |
| `Preproc_AllFly_SS00096_KirSilenced_Laser_FlightBehaviorData.mat` | 294,079,629 | 2e4eaab840dfd552f8ca03a217069fa2 |
| `Preproc_AllFly_SS00096_ParentalControl_Laser_FlightBehaviorData.mat` | 289,297,763 | 547c5b1e4c3c61e9854fb8ea024733b4 |
| `Preproc_AllFly_WT_Laser_FlightBehaviorData.mat` | 474,882,483 | 42d3f100e8907307048267ce505ffb34 |
| `Preproc_AllFly_WT_NoLaser_FlightBehaviorData.mat` | 596,884,046 | cfb1f9448b6c5fea4d930cb0fdab3bea |
| `ProcJumpData_AllFly_60D05_NoLaser_CaImaging_FlightBehaviorData.mat` | 3,981,733,219 | 2d8dfb8222f9e036111eacf84a94a9cd |
| `Segmented_AllFly_60D05_NoLaser_CaImaging_FlightBehaviorData.mat` | 21,031,657 | 558daf33064c9a79b101814387cebebc |
| `Segmented_AllFly_SS00090_KirSilenced_Laser_FlightBehaviorData.mat` | 36,615,097 | d5c7930862b86776c4e73c8fbb07839e |
| `Segmented_AllFly_SS00090_ParentalControl_Laser_FlightBehaviorData.mat` | 29,059,500 | ac10ea8ede24e12bafd544472ec9ad8b |
| `Segmented_AllFly_SS00096_KirSilenced_Laser_FlightBehaviorData.mat` | 29,122,989 | a45c4912c36ee3dae208dc4920ee898b |
| `Segmented_AllFly_SS00096_ParentalControl_Laser_FlightBehaviorData.mat` | 29,179,603 | 48a2f95a0dedb15d00e7ea811ba8a8cd |
| `Segmented_AllFly_WT_Laser_FlightBehaviorData.mat` | 66,662,564 | 2c0d4b32793dccc6946d07804f14de28 |
| `Segmented_AllFly_WT_NoLaser_FlightBehaviorData.mat` | 60,878,271 | 0bf29bebf4e4706b92b726a11b3f0c39 |

The record's own description of the layout: each file holds structures indexed by fly and trial,
the preprocessed files with the scene's position `x`, the wing-beat difference `wba` and frequency
`wbf`, `time`, binary `laser` and `puff` channels, `trialType` "'naive', 'train', or 'probe'", and
`bgsubF`, background-subtracted fluorescence "(only for 60D05 flies)", the segmented files with the
saccades, fixations and drift, the performance score `PI` and the time spent at each scene position,
and the jump files with "fluorescence for 32 wedges in the ellipsoid body", the population vector
before and after the authors' offset correction, its strength, and the bump's jumps against the
scene.

## 3. The premise failure

The record's file descriptors say: "Punishment ('Laser'; 'NoLaser'): indicates whether or not
flies underwent laser training". Every compass-imaging file is a 60D05 file, and every 60D05 file is
"NoLaser". The flies whose compass was imaged were never trained. Their trials still carry the
labels naive, train and probe, but no laser was delivered, so those labels mark phases of the
protocol and not learning. The flies that were trained, WT, SS00090 and SS00096 under "Laser",
have behaviour only. The earlier fly scout had recorded the same file name
(`docs/bio/scouting_fly_central_complex.md`, its S14).

So the dataset cannot carry the goal-change question it was chosen for. A read of the compass
through a session in untrained flying flies would repeat what the EPG flies of Mussells Pires 2024
gave (D-266, D-267), and Aarushi stopped the scout before any download.

## 4. The verdict

- The state can be read: not read, nothing downloaded.
- The dataset's goal change is readable: no. The imaged flies were never trained, and the trained
  flies have no imaging.
- A lock: none. The cross-species prediction row, the compass's response to a scene jump in a goal
  just learned against a goal long held, cannot be scored on these deposited data.
