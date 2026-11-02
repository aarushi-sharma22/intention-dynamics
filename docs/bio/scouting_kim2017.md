# Scouting note: Kim et al. 2017, the fly slot's candidate (draft)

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
return does not follow the fly's turning. A bump that returns to a place an input set is a valley set
by an input, a cue-set well in the project's landscapes, the fly's form of cue_driven and not a
flat ring. The stepped powers of the power protocols are the graded push no mouse dataset held, so
the push's size against its effect, and a margin, can be read there. Every power tested in the two
power sessions read moved the bump to the second site, so the threshold, if there is one, lies
below 4.8 and would need the sessions not yet read. The engine's fly slot would need a ring
coordinate, a push of set site and power, and a cue-set well whose centre the last visual input
sets.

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
