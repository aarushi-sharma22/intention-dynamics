# D-222: Inagaki 2019 reproduced with the authors' method

Built by `scripts/bio/reproduce_inagaki_d222.py` at 4aacc1a, on our loaded data, the 20 fixed-delay sessions, reading what the authors read: spikes projected on a coding direction, with no per-trial decode, no filter and no held-out outcome. Every listed silenced trial's outcome reads locked and none is read. Intervals are 95% over 1,000 resamples of sessions.

## The method, in the authors' words

From bioRxiv 10.1101/203448 v3, read on 30 October 2026. Each line is one passage, verbatim.

- Methods, Coding direction analysis: "For each neuron, we calculated average spike rates in the contra and ipsi trials separately"
- Methods, Coding direction analysis: "We averaged wt during the last 600 ms of the delay epoch and normalized by its own norm to obtain the CD."
- Methods, Coding direction analysis: "We calculated CD based on randomly selected 20 % of unperturbed correct trials."
- Methods, Coding direction analysis: "To obtain trajectories along CD, we projected the spike rate in the remaining trials to the CD as an inner product."
- Methods, Coding direction analysis: "We calculated the median of each distribution (contra and ipsi) in unperturbed correct trials."
- Methods, Coding direction analysis: "The projection to CD was normalized by the difference of these two medians (ipsi peak at 0; contra peak at 1)"
- Methods, Coding direction analysis: "For Fig. 6e-h, and Extended Data Fig. 9e-g, we pooled trials from all sessions (with preparatory cells)"
- Methods, Coding direction analysis: "To analyze CD trajectories in incorrect trials, for Fig. 6 and Extended Data Fig. 9, we only analyzed sessions with more than 5 preparatory neurons"
- Methods, Extracellular recording data analysis: "Spikes were averaged over 100 ms with a 1 ms sliding window."
- Methods, Extracellular recording data analysis: "(600 ms after the onset of photoinhibition, see main text), we looked for the first time bin when selectivity in photoinhibition trials reached 80 % of the control selectivity."
- Methods, Photoinhibition (T-I29): "we photostimulated for 0.6 s (40 Hz photostimulation with a sinusoidal temporal profile) with 0.4 s ramping down, starting at the beginning of the delay epoch"
- Figure 2 legend: "Blue, contra trials (correct lick-right trials); red, ipsi trials (correct lick-left trials)."
- Figure 6 legend, e: "Trajectories along CD. Grand mean trajectories of unperturbed correct trials (left)."
- Figure 6 legend, g and h: "Distribution of endpoints in e. ... Median of the endpoint distributions in g."
- Results: "selectivity recovered (784 ± 259 ms, mean ± s.e.m.) to the trajectories of unperturbed trials on average"
- Results: "Endpoints of activity along CD were discrete for both perturbed and unperturbed trials with peaks at identical locations"
- Results, page 9 (T-I30): "(Performance, 87.0 ± 8.4 %, mean ± s.d.)"

## Differences from the authors' method

- Silenced trials are read whatever their outcome, since every listed silenced trial's outcome is locked. So they are not split into correct and incorrect as Figure 6e splits them, and they are not restricted to trials with a response, the authors' codes 1 to 4, as the unperturbed trials are. Their groups are by instructed side.
- Every unit of each session enters, and every session, where the authors pooled sessions with preparatory cells and read incorrect trials only in sessions with more than 5 preparatory neurons. The preprint's definition of a preparatory cell was not read here.
- Rates are 100 ms windows ending every 10 ms, where the authors slid the window by 1 ms. Each window covers the 100 ms before its end, and the preprint does not say where its window sits.
- Only trials that every unit of the session covers are kept (T-I18). The authors' handling of units that do not span the session is not stated.
- The 20% of unperturbed correct trials that build the coding direction are our own seeded draw, not the authors'.
- The powers, 0.2 and 0.3 mW, come from the data's trial labels (T-I05). The preprint's text names no power for this light and describes it by activity, "median activity 20 ~ 60 % of baseline".
- Recovery's control selectivity is the unperturbed trials with a response by instructed side, and a silenced condition's selectivity is its trials by instructed side, as the Stage 2 reproduction read them (D-105). The preprint does not name the trials of either.
- Contra is lick-right and ipsi lick-left, as the Figure 2 legend defines them, so the recording hemisphere, which the files do not give (T-I13), does not enter.

## Their stated numbers beside ours

| quantity | theirs | ours |
|---|---|---|
| performance on unperturbed trials | 87.0% ± 8.4% (mean ± s.d.) | 87.9% ± 7.7% over 20 sessions |
| recovery time after the light | 784 ± 259 ms (mean ± s.e.m.), powers not named | 471 ± 54 ms over 20 sessions, each session's mean over its powers |
| endpoints | "discrete for both perturbed and unperturbed trials with peaks at identical locations" | the medians below |

## Trial-averaged projections along the coding direction

Normalised so the ipsi median of unperturbed correct endpoints is 0 and the contra median 1, trials pooled over sessions, as Figure 6e. Times are the windows' centres.

| trials | n | sample start | delay start | full power ends | light off | go cue |
|---|---|---|---|---|---|---|
| unperturbed correct, contra | 1389 | +0.14 (-0.00 to +0.32) | +0.30 (+0.16 to +0.45) | +0.50 (+0.37 to +0.64) | +0.69 (+0.60 to +0.80) | +0.98 (+0.96 to +1.00) |
| unperturbed correct, ipsi | 1349 | +0.08 (-0.06 to +0.24) | -0.02 (-0.13 to +0.10) | -0.01 (-0.10 to +0.08) | -0.01 (-0.08 to +0.07) | +0.05 (+0.04 to +0.07) |
| unperturbed incorrect, licked right | 244 | +0.39 (+0.11 to +0.64) | +0.35 (+0.10 to +0.55) | +0.39 (+0.19 to +0.57) | +0.45 (+0.29 to +0.60) | +0.78 (+0.67 to +0.87) |
| unperturbed incorrect, licked left | 211 | +0.28 (+0.02 to +0.46) | +0.29 (+0.02 to +0.48) | +0.33 (+0.09 to +0.51) | +0.42 (+0.22 to +0.57) | +0.34 (+0.23 to +0.45) |
| unperturbed, instructed right | 1600 | +0.16 (+0.01 to +0.34) | +0.30 (+0.15 to +0.45) | +0.48 (+0.35 to +0.61) | +0.65 (+0.56 to +0.75) | +0.89 (+0.85 to +0.93) |
| unperturbed, instructed left | 1593 | +0.13 (-0.03 to +0.30) | +0.04 (-0.10 to +0.18) | +0.05 (-0.06 to +0.17) | +0.06 (-0.03 to +0.16) | +0.16 (+0.13 to +0.21) |
| 0.2 mW, instructed right | 200 | +0.16 (-0.00 to +0.34) | +0.29 (+0.15 to +0.44) | +0.22 (+0.06 to +0.37) | +0.63 (+0.46 to +0.82) | +0.93 (+0.85 to +1.01) |
| 0.2 mW, instructed left | 211 | +0.11 (-0.05 to +0.27) | +0.04 (-0.11 to +0.20) | +0.09 (-0.08 to +0.25) | +0.30 (+0.14 to +0.49) | +0.33 (+0.25 to +0.44) |
| 0.3 mW, instructed right | 350 | +0.19 (+0.02 to +0.38) | +0.27 (+0.10 to +0.45) | +0.13 (-0.07 to +0.33) | +0.61 (+0.40 to +0.85) | +0.93 (+0.87 to +0.99) |
| 0.3 mW, instructed left | 338 | +0.14 (-0.00 to +0.30) | +0.07 (-0.09 to +0.26) | +0.10 (-0.07 to +0.27) | +0.35 (+0.18 to +0.56) | +0.37 (+0.29 to +0.49) |

## Recovery along the coding direction after the light

From the end of full power, 0.6 s after the light's onset, to the first window whose silenced selectivity reaches 80% of the control's.

| power | sessions | recovered | mean ± s.e.m. over sessions | from the grand-mean selectivity |
|---|---|---|---|---|
| 0.2 mW | 19 | 18 | 401 ± 61 ms | 710 ms |
| 0.3 mW | 18 | 15 | 590 ± 80 ms | 1120 ms |

## Endpoints after bilateral silencing, against Figure 6g and 6h

The endpoint is the window ending at the go cue. The middle share is the share between 0.25 and 0.75.

| trials | n | median | middle share |
|---|---|---|---|
| unperturbed correct, contra | 1389 | +1.00 (+1.00 to +1.00) | 22.7% |
| unperturbed correct, ipsi | 1349 | +0.00 (+0.00 to +0.00) | 18.5% |
| unperturbed incorrect, licked right | 244 | +0.70 (+0.65 to +0.85) | 35.2% |
| unperturbed incorrect, licked left | 211 | +0.32 (+0.19 to +0.43) | 35.1% |
| unperturbed, instructed right | 1600 | +0.95 (+0.92 to +0.97) | 24.3% |
| unperturbed, instructed left | 1593 | +0.05 (+0.03 to +0.08) | 21.1% |
| 0.2 mW, instructed right | 200 | +0.99 (+0.91 to +1.10) | 19.5% |
| 0.2 mW, instructed left | 211 | +0.24 (+0.17 to +0.34) | 27.0% |
| 0.3 mW, instructed right | 350 | +0.97 (+0.92 to +1.03) | 22.0% |
| 0.3 mW, instructed left | 338 | +0.25 (+0.16 to +0.40) | 27.8% |

Counts in bins of 0.1, the end bins holding everything beyond -0.5 and 1.5.

| bin | unperturbed correct, contra | unperturbed correct, ipsi | 0.2 mW, instructed right | 0.2 mW, instructed left | 0.3 mW, instructed right | 0.3 mW, instructed left |
|---|---|---|---|---|---|---|
| -0.5 to -0.4 | 6 | 98 | 2 | 8 | 4 | 9 |
| -0.4 to -0.3 | 2 | 79 | 0 | 7 | 1 | 10 |
| -0.3 to -0.2 | 5 | 122 | 2 | 13 | 3 | 21 |
| -0.2 to -0.1 | 7 | 170 | 3 | 13 | 5 | 20 |
| -0.1 to -0.0 | 16 | 200 | 3 | 18 | 4 | 36 |
| -0.0 to +0.1 | 19 | 190 | 5 | 17 | 6 | 33 |
| +0.1 to +0.2 | 13 | 111 | 5 | 21 | 8 | 30 |
| +0.2 to +0.3 | 26 | 100 | 6 | 20 | 9 | 20 |
| +0.3 to +0.4 | 37 | 67 | 5 | 20 | 12 | 23 |
| +0.4 to +0.5 | 59 | 55 | 7 | 9 | 17 | 20 |
| +0.5 to +0.6 | 65 | 40 | 11 | 4 | 16 | 19 |
| +0.6 to +0.7 | 79 | 27 | 11 | 12 | 21 | 17 |
| +0.7 to +0.8 | 110 | 37 | 7 | 9 | 17 | 9 |
| +0.8 to +0.9 | 102 | 18 | 15 | 10 | 27 | 12 |
| +0.9 to +1.0 | 142 | 11 | 19 | 1 | 33 | 10 |
| +1.0 to +1.1 | 156 | 6 | 13 | 8 | 35 | 12 |
| +1.1 to +1.2 | 119 | 7 | 28 | 8 | 30 | 11 |
| +1.2 to +1.3 | 126 | 4 | 16 | 3 | 26 | 5 |
| +1.3 to +1.4 | 99 | 0 | 17 | 4 | 20 | 4 |
| +1.4 to +1.5 | 201 | 7 | 25 | 6 | 56 | 17 |

## The push along the coding direction

Each silenced group's mean shift from the unperturbed trials of its instructed side, toward the other side, as a share of the two unperturbed sides' separation at the same time. Light off is the window centred on the end of the ramp, 1.0 s into the delay, and the go cue the window ending at it.

| trials | at light off | at the go cue |
|---|---|---|
| the unperturbed sides' separation | 0.59 (0.53 to 0.66) | 0.73 (0.66 to 0.79) |
| 0.2 mW, instructed right | +0.04 (-0.19 to +0.23) | -0.05 (-0.15 to +0.06) |
| 0.2 mW, instructed left | +0.41 (+0.24 to +0.63) | +0.23 (+0.13 to +0.36) |
| 0.3 mW, instructed right | +0.07 (-0.30 to +0.35) | -0.05 (-0.14 to +0.04) |
| 0.3 mW, instructed left | +0.49 (+0.28 to +0.77) | +0.28 (+0.19 to +0.42) |
