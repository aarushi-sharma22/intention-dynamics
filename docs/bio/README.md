# The bio model

The bio model is a formal model of how a goal is formed, held, used and released. It is
built from published mouse and fly recordings with causal perturbations. Phase 1 builds
the store, the landscape that holds a plan, from mouse ALM recordings. Phase 1a, the
current phase, loads the data and describes it. It does no modelling.

The rest of this page (the phases by part, and where every artefact lives) arrives with
issue #67.

## Planned for Phase 1b

### Measuring the silencing window from activity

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
