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

### (c) The mirror decision in Route B's feature-consistency check (D-98)

NeuralFlow's own mirror check flips the second half-fit when each half's initial
distribution p0 peaks on opposite sides of the centre. When p0 has two nearly equal peaks, as
on two_wells, that comparison can flip a half that is not mirrored (T-T09). The proposal: on
the toy, the mirror decision uses the sign of the halves' decoded maps onto the true z. On real
data it uses the sign of each half's coding-direction projection, fixed before Route B runs.
The package's rule stays unchanged. Our script applies the decision before the comparison and
records it beside the package's answer. A proposal to select the last epoch below the
threshold, in place of the first crossing, is held, because the run that raised it cannot
support it.

### (d) Route B's stopping rule (D-98)

Each half-fit stops at the first epoch where its loss has moved by less than 0.5% of its change
since epoch 0 over the last 10 epochs, with a cap of 200 epochs, whichever comes first. The
feature-consistency check is computed and reported as a diagnostic but does not select the
epoch. The rule is to be fixed on the toy before the grid, and its decision is issue #118 (D-99).
On two_wells at 100 cells, sigma 0.3, it stopped the two halves at epochs 82 and 105
(`reports/toy/route_b_150_epochs.md`). When the rule is met, our fit script ends the half-fit
by its own mechanism, with no package change, and records the stopping epoch and the reason.
