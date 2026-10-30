# D-227: Finkelstein 2021 reproduced with the authors' method

Built by `scripts/bio/reproduce_finkelstein_d227.py` at cf0d8b7, on our loaded data, 72 ALM sessions with a choice mode, by recorded hemisphere {'left': 50, 'right': 22}, the choice mode by {'outcomes matched': 64, 'four categories': 8}. Spikes only, with no per-trial decode, no filter and no held-out outcome: every distractor trial's outcome reads locked and none is read, and the behaviour is S5's one-session table. Intervals are 95% over 1,000 resamples of sessions.

## The method, in the authors' words

From bioRxiv 10.1101/2019.12.14.876425 v1, read on 30 October 2026 through the fetch tool, since its published version's Methods are behind a paywall and Europe PMC returned an error. Each line is one passage, verbatim.

- Methods, Population dynamics in neural activity space: "Choice mode was defined as a n × 1 vector of trial-averaged spike rate differences of n neurons"
- Methods, Population dynamics in neural activity space: "averaged within a 0.2 s window at the end of the Delay epoch, before the Go cue"
- Methods, Population dynamics in neural activity space: "Specifically, we used 4 categories of trials (correct left and error right trials"
- Methods, Population dynamics in neural activity space: "both resulting in lick-left outcome;"
- Methods, Population dynamics in neural activity space: "correct right and error left trials"
- Methods, Population dynamics in neural activity space: "both resulting in lick-right outcome), with the same number of trials in each category."
- Methods, Population dynamics in neural activity space: "If a session did not have at least 10 trials in the smallest category (including trials with distractors), we matched the number of trials with left and right outcome, irrespective if they came from correct or error trials."
- Methods, Population dynamics in neural activity space: "was normalized by its ℓ2 norm, resulting in a vector of weights (one weight per neuron)"
- Methods, Population-average spike rate and selectivity: "Baseline activity was defined as the trial-averaged activity computed on correct lick-left trials"
- Methods, Population-average spike rate and selectivity: "without photostimulation, averaged over the 1 s window preceding the sample epoch"
- Methods: "Spike rates were computed in 5 ms time bins, with spike-time in each trial defined relative to the Go cue."
- Methods: "The projections to each mode were smoothed with a causal sliding boxcar window of length 0.5 s with 0.1 s steps."
- Methods: "the resulting averaged projection was normalized to its maximum value reached at any time before the Go cue on lick-right correct trials."
- Methods, Distractor impact on Choice mode: "We aligned the trajectories to distractor onset and subtracted the projection on control correct trials (lick-left trials without distractors)."
- Methods, Distractor impact on Choice mode: "This was done separately for trials with distractors delivered during early-delay or late-delay."
- Methods, Distractor impact on Choice mode: "We limited this analysis to 0.8 s from distractor onset"
- Methods, Behavioral data analysis: "we calculated, for each session, the change in proportion of lick-right responses on trials with stimulus or distractors relative to control trials"
- Figure 2 legend, E and F: "Session-averaged neural activity of left ALM projected on Stimulus (E, all trials) and Choice (F, correct trials only) modes in response to vS1 photostimulation."
- Results, Figure 2A: "Distractors during sample or early delay significantly increased lick-right responses compared to no-stimulus trials."
- Results, Figure 2B: "strong early-delay distractors often resulted in a right lick, while late-delay distractors did not affect behavior"
- Results, Figure 2F: "distractors delivered during delay did not initiate lick-right trajectories in ALM"
- Methods: "distractor-trained mice with strong distractors (n = 4 mice, 67 sessions)"

## Differences from the authors' method

- The choice mode is built from plain trials alone, where the authors' four categories include distractor trials, whose outcomes the lock holds.
- Distractor trials are grouped by onset, pulse and instructed side whatever their outcome, so they are not split into correct and switching trials as Figure 2F splits them, and the trajectories of Figure 2F, correct trials only, cannot be drawn for them.
- Every unit the file holds enters, of every quality, and every ALM session of either hemisphere, where Figure 2E and F show left ALM. The preprint's unit criteria were not read.
- Rates are counted in the 0.5 s boxcar directly, which equals averaging 5 ms bins over it, and the baseline is each neuron's rate over the 1 s before the sample's start, 2.85 s before the go cue (T-F02).
- Only trials with the 2 s delay within 0.01 s enter (T-F05).
- The behavioural flip rate is S5's alone, by Aarushi's answer, since every other distractor outcome is locked (D-172, D-188, D-192).

## Behaviour by onset, against Figure 2B

The paper states no number by onset in its text: "strong early-delay distractors often resulted in a right lick, while late-delay distractors did not affect behavior". S5's lick-left trials, with 19 of 51 right licks without a distractor:

| onset | right licks | change from no distractor |
|---|---|---|
| presample | 56 of 58, 97% | +59 points |
| early | 35 of 55, 64% | +26 points |
| late | 25 of 63, 40% | +2 points |

## The distractor's impact on the choice mode, the authors' measure

Lick-left distractor trials less control correct lick-left trials, in units of the correct lick-right trajectory's largest value before the go cue, from the onset in 0.1 s steps of the 0.5 s causal boxcar, Full and Mini pooled. Left ALM, as Figure 2F shows, then every session. Each value at the onset already holds the 0.5 s before it.

| sessions | onset | +0.0 s | +0.1 s | +0.2 s | +0.3 s | +0.4 s | +0.5 s | +0.6 s | +0.7 s | +0.8 s |
|---|---|---|---|---|---|---|---|---|---|---|
| left | presample | -0.00 | -0.01 | -0.02 | -0.02 | -0.01 | -0.01 | +0.01 | +0.04 | +0.05 |
| left | early | +0.03 | +0.03 | +0.05 | +0.05 | +0.07 | +0.08 | +0.10 | +0.13 | +0.17 |
| left | late | -0.00 | +0.01 | +0.06 | +0.11 | +0.14 | +0.18 | +0.23 | +0.26 | +0.29 |
| all | presample | +0.42 | +0.42 | +0.38 | +0.40 | +0.41 | +0.37 | +0.40 | +0.47 | +0.45 |
| all | early | +0.68 | +0.76 | +0.85 | +0.93 | +1.10 | +1.15 | +1.13 | +1.22 | +1.35 |
| all | late | +1.15 | +1.18 | +1.33 | +1.56 | +1.75 | +1.93 | +2.21 | +2.38 | +2.54 |

## Collapse point and pull along the choice mode, D-224's reading

Each instructed side's position as a share of the choice separation, 0 at the plain lick-left trials' trajectory and 1 at the plain lick-right trials', correct and incorrect alike as the distractor trials are, so that both sides of the comparison hold their errors, as the Inagaki and Chen reproductions read it (D-222, D-225). The presample pulse ends before the sample, when the plain trials have no choice separation yet, so its share there is not defined. Left ALM leads, as the authors' Figure 2 does. In right ALM a few sessions' units are small, since each session's are set by its own correct lick-right trajectory's largest value before the go cue and in S5 and some others that value is small, so their positions run large and the pooled shares follow them, and right ALM and the pool of every session stand only as sensitivities. The mean separation, in the authors' units:

| sessions | n | at the early pulse's end | at the late pulse's end | at the go cue |
|---|---|---|---|---|
| left | 50 | 0.36 | 0.81 | 1.03 |
| right | 22 | 0.44 | 0.79 | 1.80 |
| all | 72 | 0.39 | 0.81 | 1.26 |

left ALM sessions, Full and Mini:

| onset | instructed | at the pulse's end | 0.8 s after onset | at the go cue |
|---|---|---|---|---|
| presample | left | not defined | not defined | +0.23 (+0.10 to +0.34) |
| presample | right | not defined | not defined | +0.80 (+0.67 to +0.89) |
| early | left | +0.03 (-0.40 to +0.35) | +0.17 (-0.07 to +0.37) | +0.27 (+0.14 to +0.38) |
| early | right | +0.49 (+0.14 to +0.78) | +0.63 (+0.37 to +0.84) | +0.82 (+0.70 to +0.93) |
| late | left | +0.02 (-0.17 to +0.19) | +0.11 (-0.07 to +0.27) | +0.11 (-0.08 to +0.27) |
| late | right | +0.58 (+0.36 to +0.76) | +0.61 (+0.41 to +0.76) | +0.61 (+0.41 to +0.76) |

left ALM sessions, Full pulses alone:

| onset | instructed | at the pulse's end | 0.8 s after onset | at the go cue |
|---|---|---|---|---|
| presample | left | not defined | not defined | +0.46 (+0.24 to +0.73) |
| presample | right | not defined | not defined | +0.94 (+0.70 to +1.13) |
| early | left | -0.53 (-2.53 to +0.64) | -0.21 (-1.31 to +0.52) | +0.31 (-0.04 to +0.61) |
| early | right | +0.10 (-1.28 to +0.84) | +0.35 (-0.07 to +0.76) | +0.95 (+0.75 to +1.19) |
| late | left | -0.16 (-0.51 to +0.16) | -0.15 (-0.57 to +0.18) | -0.15 (-0.55 to +0.19) |
| late | right | +0.17 (-0.22 to +0.55) | +0.17 (-0.26 to +0.49) | +0.17 (-0.27 to +0.49) |

right ALM sessions, Full and Mini:

| onset | instructed | at the pulse's end | 0.8 s after onset | at the go cue |
|---|---|---|---|---|
| presample | left | not defined | not defined | +3.91 (+0.21 to +6.52) |
| presample | right | not defined | not defined | +4.48 (+0.80 to +7.17) |
| early | left | +6.74 (-0.09 to +14.62) | +13.16 (-187.04 to +164.36) | +3.55 (+0.21 to +5.93) |
| early | right | +7.11 (+0.54 to +14.93) | +16.33 (-211.48 to +234.72) | +4.39 (+0.69 to +7.14) |
| late | left | +5.18 (+0.09 to +16.86) | +3.47 (+0.05 to +5.90) | +3.47 (+0.07 to +5.85) |
| late | right | +7.05 (+0.48 to +22.86) | +4.21 (+0.59 to +6.81) | +4.21 (+0.54 to +6.83) |

right ALM sessions, Full pulses alone:

| onset | instructed | at the pulse's end | 0.8 s after onset | at the go cue |
|---|---|---|---|---|
| presample | left | not defined | not defined | +0.78 (-0.38 to +1.76) |
| presample | right | not defined | not defined | +1.12 (+0.26 to +1.64) |
| early | left | +0.24 (-4.44 to +1.23) | +0.37 (-1.22 to +1.18) | +0.57 (-0.17 to +1.04) |
| early | right | +1.00 (-1.39 to +1.78) | +0.40 (-1.08 to +1.05) | +0.86 (+0.22 to +1.18) |
| late | left | +0.41 (-0.08 to +0.90) | +0.43 (-0.11 to +0.87) | +0.43 (-0.05 to +0.88) |
| late | right | +0.77 (+0.07 to +1.36) | +0.77 (+0.21 to +1.19) | +0.77 (+0.25 to +1.21) |

Every session, Full and Mini:

| onset | instructed | at the pulse's end | 0.8 s after onset | at the go cue |
|---|---|---|---|---|
| presample | left | not defined | not defined | +1.83 (+0.21 to +4.07) |
| presample | right | not defined | not defined | +2.40 (+0.77 to +4.70) |
| early | left | +2.36 (-0.15 to +6.31) | +2.23 (+0.07 to +11.82) | +1.70 (+0.22 to +3.56) |
| early | right | +2.99 (+0.37 to +7.03) | +3.40 (+0.49 to +18.63) | +2.50 (+0.75 to +4.73) |
| late | left | +1.57 (-0.02 to +5.50) | +1.57 (+0.05 to +3.50) | +1.57 (+0.04 to +3.44) |
| late | right | +2.69 (+0.50 to +7.51) | +2.30 (+0.55 to +4.43) | +2.30 (+0.56 to +4.40) |

Every session, Full pulses alone:

| onset | instructed | at the pulse's end | 0.8 s after onset | at the go cue |
|---|---|---|---|---|
| presample | left | not defined | not defined | +0.61 (+0.13 to +1.13) |
| presample | right | not defined | not defined | +1.02 (+0.71 to +1.31) |
| early | left | -0.21 (-1.85 to +0.60) | +0.02 (-0.72 to +0.64) | +0.43 (+0.05 to +0.77) |
| early | right | +0.47 (-0.67 to +1.11) | +0.37 (-0.17 to +0.79) | +0.91 (+0.68 to +1.11) |
| late | left | +0.09 (-0.24 to +0.41) | +0.13 (-0.25 to +0.45) | +0.13 (-0.22 to +0.44) |
| late | right | +0.43 (+0.10 to +0.77) | +0.46 (+0.09 to +0.75) | +0.46 (+0.08 to +0.75) |
