# Bio model, Phase 1b plan

This page holds what Phase 1b will do with the Phase 1a data, recorded before any
silenced trial is analysed. Nothing on it is implemented in Phase 1a. The decisions that
must be fixed before fitting are in `prereg/bio_phase1.md`.

## Measuring the silencing window from activity

This plan is on record before any silenced trial is analysed (D-48). Nothing below is
implemented in Phase 1a.

The per-trial laser timing is not in the files (trap T-I04). It can be measured from the
recording itself. Silencing drives the recorded units towards zero, so the population
firing rate shows a dip, and the dip's edges mark light onset and offset. Phase 1b will
take six steps.

1. Before running, define a method that locates the dip edges from the session-averaged
   population firing rate on silenced trials. The method uses firing rate alone, never
   lick side or outcome.
2. Test the method first on the toy mouse, where the true onset and offset are known.
   Report the error as a range.
3. Test it second on the `half_delay` trials, where the preprint describes the timing.
   Report the gap between the measured and the described timing.
4. Write the measured edges into new fields, `perturbation_onset_s_measured` and
   `perturbation_offset_s_measured`. They never overwrite the label-derived or inferred
   fields.
5. Use the measured values as the model's timing. The reported error is carried into
   the read window (preregistration decision 8).
6. Replace them with the authors' logged timing, should the authors supply it. The
   measured values are then kept as a check.

The measured dip also bears on three open questions.
- The ramp-down shape bears on T-I04 and decision 6.
- HI107 is a mouse that the SI tables list without the opsin, so it should show no dip
  (T-I28).
- The unexplained labels bear on it too. Sample trials whose dip sits inside the sample
  period classify themselves.

Charlie reviews the method before it runs.

## Chen 2021 (D-74, D-75)

- Chen 2021 is loaded after the toy mouse and the Inagaki fit, into the same common format,
  with its own card. `docs/bio/scouting_chen2021.md` records what is known before then.
- Chen's modularity question, whether each hemisphere holds the plan alone and the two
  restore each other, is the first candidate for a second store variable in the mouse
  model. It is opened only if the one-variable store fails its preregistered held-out test
  on Chen in a way that one-sided against two-sided silencing explains. Until then it is
  out of scope.

## Silencing as an input with a site, a strength and a shape (D-76)

Silencing enters the model as an input with three properties. The site comes from the
label or the code. The strength is the power label or the measured peak (D-47, D-70,
D-71). The shape comes from the laser trace where one exists: a step, a ramp-down, or
modulated light. Chen's one-sided silencing is a 40 Hz sinusoid and its bilateral
silencing constant light, so its conditions differ in shape as well as site (T-C13). The
common format should record the shape per trial from the trace. Since D-77 it records the
light's rises and rise rate per trial, which stay descriptive until a separate decision
(D-78).

The toy mouse tests all four thresholds of rule C6, which reads Li's laser trace, on
synthetic traces with noise at the real level: 10% and 90% of the trial's peak, the
0.1 mW floor, and 2 ms below the 10% line before a rise counts (D-81).

## What the toy found about Route A (D-90)

The binned method on undisturbed trials alone cannot observe the ridge. On the toy,
undisturbed trials in the late delay sit in the wells, so the drift around the ridge is
interpolation (T-T02, found in the --small run of 16 October). A-plus, which also pools the
silenced trials' recovery phases from the measured light off, and Route B, which fits the
spikes directly, are the two responses.

## The error budget is the gate (D-111)

No estimator is adopted, no setting fixed and no preregistration value proposed without its
row in the error budget of the switching prediction (T-T11). Any new method, decoder or
setting is first described by which row of the budget it changes: the position, the
scaling, the drift, the noise, the light timing, the ridge reference or the forward
simulation.

## Decision 4: the switching score is pooled across sessions (D-112, D-113)

On the toy, the store's switching prediction with every quantity taken from the truth is the
best it can do. On two_wells it beats both rivals by 21.0 to 23.1 in log-likelihood pooled
over nine sessions and 528 scored silenced trials. Per session it cannot be told from the
rivals, even with that perfect information: at 200, 400 and 800 trials per session, about 26,
50 and 100 scored silenced trials each, a bootstrap interval over the sessions of that size
includes zero, and the store loses at least one session of each size. So the held-out test
on real data must be scored pooled across sessions, and the rule for pooling is part of
decision 4 (#73). Pooled over all nine toy sessions the interval still includes zero, -2.9 to
62.6 and -7.0 to 59.8 for the two light-off readings, with D-120's cue-driven rival, so the number of sessions the pooled
score needs is open as well.

The real sessions are no larger than the toy's middle size. The Inagaki card's 54 sessions
hold 218 to 546 trials each, median 421.5, of which 0 to 160 are perturbed, median 80. The
Li card's 91 sessions hold 113 to 413 trials, median 309, with 0 to 157 perturbed, median
109, and the 58 sessions that pass its session rules hold 211 to 413 trials, median 315,
with 48 to 157 perturbed, median 112. No real session reaches 800 trials. The perturbed
counts include conditions the analysis sets exclude, such as sample-period stimulation (E4)
and negative silencing codes (E6), so each session's scorable trials are fewer.

## Proposals for Charlie's review, not fixed (D-52)

### (a) Two routes to the store's variable

Phase 1b carries two routes to the store's variable from the start:

1. projection onto the coding direction
2. a direct fit to spikes with NeuralFlow (github.com/engellab/neuralflow, "The
   framework for inferring Langevin dynamics from spike data").

The toy mouse decides which route recovers the known landscape at real neuron counts.
It must be run at Li's unit counts as well as Inagaki's (D-73). Li's sessions record fewer
units per trial than Inagaki's. Each card gives the distribution of `units_recording`,
and the Li card gives it both over all trials and over the analysable set left after S1
and E5 to E8, to which decision 5 applies.

### (b) Four outcome classes for silenced trials

Predicted outcomes on silenced trials are scored against four classes, not two:
recover, switch, pause and rewind. The classes are as Aarushi named them, citing Yang et
al. 2025. Its bibliographic details were checked on Crossref: "Integrator dynamics in the
cortico-basal ganglia loop for flexible motor timing", Nature 649, 1244-1253,
doi:10.1038/s41586-025-09778-2, published online 19 November 2025. The paper's text was
not read, because it is paywalled. This proposal bears on decision 4 (#73), the score for
comparing predicted and observed switching.
