# D-225: Chen 2021 reproduced with the authors' method

Built by `scripts/bio/reproduce_chen_d225.py` at 5fa1c17, on our loaded data, the standard and fully reversed sessions, 59 and 41 analysed, 49 and 31 kept by the authors' exclusions. Spikes only, with no per-trial decode, no filter and no held-out outcome: every silenced trial's outcome reads locked and none is read. Intervals are 95% over 1,000 resamples of sessions.

## The method, in the authors' words

From Chen, Kang, Lindsey, Druckmann and Li 2021, Cell 184:3717, the PMC author manuscript PMC8312479, read on 30 October 2026 through NCBI's E-utilities. Each line is one passage, verbatim.

- STAR Methods, Choice decoder (CD): "we first esimated CDt at different time points during the delay epoch (in 10 ms steps) using part of control trials (correct trials only). Average spike counts were computed in 400-ms windows in 10-ms steps."
- STAR Methods, Choice decoder (CD): "CDt is the difference in the mean response vectors"
- STAR Methods, Choice decoder (CD): "We averaged the CDt's from the delay epoch to obtain one CD. This fixed CD was used for activity projections in all relevant analysis."
- STAR Methods, Choice decoder (CD): "During the delay epoch, the direction of CDt was stable (correlation of CDt's between the early delay epoch vs. late delay epoch, 0.80 ± 0.01, mean ± s.e.m.)."
- STAR Methods, Neuronal selectivity: "we first determined each neuron's preferred trial type using spike counts from a subset of the control trials (a random split half of the control trials"
- STAR Methods, Neuronal selectivity: "correct trials only), selectivity was calculated as the spike rate difference between preferred over non-preferred trial type on the remaining data (both correct and incorrect trials)."
- STAR Methods, Neuronal selectivity: "the selectivity calculation was performed 30 times"
- STAR Methods, Neuronal selectivity: "This selectivity calculation was performed in analysis windows of 200ms during different times of the task (in 1 ms steps)."
- STAR Methods, Neuronal selectivity: "(Wilcoxon rank sum test, p<0.05, corrected by Bonferroni-Holm correction for multiple comparisons)"
- STAR Methods, Modularity: "we calculated the fraction of trial-type selectivity retained in a hemisphere during photoinhibition of the other hemisphere (the first 0.8 s of the delay epoch)."
- STAR Methods, Modularity: "Sessions in which recording in one of the hemispheres had poor yield (n<5 delay selective single units, 6 sessions) or poor control trial selectivity (average selectivity <0.5 spikes/s during the early delay epoch or <1 spikes/s during the late delay epoch, 15 sessions) were not included in the analysis."
- STAR Methods, Recovery of selectivity after photoinhibition: "we calculated trial-type selectivity during the last time bin before the 'go' cue (last 200 ms of the delay epoch)."
- STAR Methods, Recovery of selectivity after photoinhibition: "for each session we averaged the fraction of selectivity recovered in both hemispheres."
- STAR Methods, Photoinhibition: "We photoinhibited for 0.8 s, including a 200 ms linear ramp during offset"
- STAR Methods, Spiking activity: "We concentrated our analyses on the putative pyramidal neurons."
- Results, Figure 4: "Selectivity recovered on average at the end of the delay epoch (control trial selectivity, 2.87 spikes/s; photoinhibition, 2.24 spikes/s), and behavioral choice was only slightly affected (control, 83.9% correct, photoinhibition 77.3%, n=79 sessions, 27 mice)."
- Results, Figure 4: "Recovery of selectivity was coordinated across hemispheres where selectivity recovered to the same degree in both hemispheres"
- Results, Figure S2G: "After bilateral photoinhibition, trial-type selectivity in both hemispheres was abolished"
- Figure 2 legend, D: "Modularity of left ALM versus right ALM. Dots, sessions. 49 sessions, 17 mice."

## Differences from the authors' method

- Silenced trials are grouped by their instructed lick, the trial type, and read whatever their outcome, since the lock holds every silenced trial's outcome. Trials without a lick or with an early lick cannot be told apart among them and stay in.
- Selectivity is in 200 ms windows ending every 10 ms, where the authors stepped by 1 ms. A neuron's preferred side is set from its mean rate over the delay in the half, a window the paper does not name.
- The response epoch for the delay-selectivity test is the 1.0 s after the go cue, a length the paper does not state.
- The choice decoder is built on a random half of the correct control trials, where the paper says part of them, and its early and late halves of the delay give the correlation the paper reports between early and late.
- The light's end comes from the laser trace, 0.768 s after the delay's start at the median, against the stated 0.8 s.
- The data description's exclusions CE5 to CE8 are applied to every trial (D-137), and only trials with the 1.7 s delay enter.

## Their stated numbers beside ours

| quantity | theirs | ours |
|---|---|---|
| selectivity at the delay's end, control and after unilateral silencing | 2.87 and 2.24 spikes per second, 79 sessions | +2.57 (+2.41 to +2.77) and +2.25 (+2.05 to +2.45), 80 sessions |
| correct on control trials and on silenced trials | 83.9% and 77.3% | 83.3% on control trials. The silenced trials' outcomes are locked and not read |
| correlation of the decoder between early and late delay | 0.80 ± 0.01 | +0.84 (+0.83 to +0.86) over sessions and hemispheres |
| modularity, standard task | 49 sessions, a continuum (Figure 2D) | left ALM +0.65 (+0.57 to +0.72), median 0.62, right ALM +0.39 (+0.32 to +0.46), median 0.36, 49 sessions |
| bilateral silencing | selectivity "abolished" in both hemispheres (Figure S2G) | the table below |
| recovery coordinated across hemispheres | "to the same degree in both hemispheres" | the correlation in the table below |

## Recovery after unilateral silencing, per hemisphere

Selectivity as a fraction of the control's, during the light's first 0.8 s of the delay and in the delay's last 200 ms.

| silenced | the silenced hemisphere during the light | the other hemisphere during the light | the silenced hemisphere at the go cue | the other hemisphere at the go cue | the session, both averaged | correlation of the two hemispheres' fractions |
|---|---|---|---|---|---|---|
| left ALM | +0.01 (-0.02 to +0.04) | +0.46 (+0.37 to +0.55) | +0.85 (+0.77 to +0.93) | +0.85 (+0.79 to +0.91) | +0.85 (+0.79 to +0.91) | +0.33 |
| right ALM | +0.02 (-0.01 to +0.05) | +0.57 (+0.49 to +0.66) | +0.91 (+0.84 to +0.98) | +0.87 (+0.79 to +0.96) | +0.89 (+0.83 to +0.96) | +0.59 |

| both ALM silenced | during the light | at the go cue |
|---|---|---|
| left ALM | -0.01 (-0.05 to +0.02) | +0.46 (+0.40 to +0.52) |
| right ALM | +0.01 (-0.01 to +0.04) | +0.44 (+0.38 to +0.51) |

## Along each hemisphere's choice decoder

Positions as a share of the choice separation, 0 at the control trials' left mean and 1 at their right mean in the same 400 ms window, pooled as the sum over sessions of each session's difference over the sum of its separations. During the light is the window from 0.1 to 0.5 s into the delay, inside full power. Light off is the window centred on the median light off. Moved is each side's shift toward the other side.

| hemisphere | silenced | right-instructed during the light | left-instructed during the light | right moved at light off | left moved at light off | right moved at the go cue | left moved at the go cue |
|---|---|---|---|---|---|---|---|
| left ALM | left ALM | -0.01 (-0.30 to +0.33) | +0.01 (-0.29 to +0.32) | +0.75 (+0.57 to +0.91) | +0.04 (-0.10 to +0.19) | +0.10 (+0.01 to +0.17) | +0.03 (-0.06 to +0.12) |
| left ALM | right ALM | +0.80 (+0.66 to +0.97) | +0.15 (+0.02 to +0.26) | +0.21 (+0.12 to +0.28) | +0.25 (+0.18 to +0.33) | +0.11 (+0.02 to +0.19) | -0.04 (-0.13 to +0.05) |
| left ALM | both ALM | -0.00 (-0.29 to +0.31) | +0.01 (-0.30 to +0.32) | +0.80 (+0.63 to +0.96) | +0.14 (-0.03 to +0.31) | +0.33 (+0.22 to +0.45) | +0.30 (+0.17 to +0.42) |
| right ALM | left ALM | +0.68 (+0.57 to +0.79) | +0.13 (+0.03 to +0.23) | +0.38 (+0.30 to +0.45) | +0.14 (+0.03 to +0.24) | +0.07 (+0.00 to +0.13) | +0.00 (-0.07 to +0.08) |
| right ALM | right ALM | +0.60 (+0.28 to +0.92) | +0.57 (+0.24 to +0.89) | +0.20 (+0.08 to +0.31) | +0.55 (+0.43 to +0.68) | +0.11 (+0.00 to +0.20) | -0.05 (-0.13 to +0.04) |
| right ALM | both ALM | +0.57 (+0.26 to +0.88) | +0.57 (+0.24 to +0.88) | +0.35 (+0.20 to +0.49) | +0.59 (+0.45 to +0.74) | +0.28 (+0.14 to +0.40) | +0.28 (+0.14 to +0.42) |
