# Project charter

Kept by hand and updated at every weekly review and whenever a gate closes
(CONTRIBUTING.md). The progress page reads it. Where the repository holds no text yet,
the charter says so instead of filling the gap.

## 1. Question and law

When a language model is about to lie, is the intention held inside the model, or does
the model keep re-reading the text that gives it a reason to lie? The programme proposes a
law of intention: the strength of an intention rises with the number of later decisions
that depend on its outcome. It tests the law on lying and self-preservation.

## 2. Four framing questions

Not yet written in the repository.

## 3. The law's two hypotheses

Not yet written in the repository.

## 4. The bio model

A formal model of how a goal is formed, held, used and released, built from published
mouse and fly recordings with causal perturbations.

| Part | One sentence | Built from | Phase | Status |
|---|---|---|---|---|
| store | The landscape that holds a plan. | Mouse ALM recordings: Inagaki et al. 2019, Li et al. 2016 | 1 | in progress |
| cue | not yet written | not yet chosen | not yet written | not started |
| gate | not yet written | not yet chosen | not yet written | not started |
| comparator | not yet written | not yet chosen | not yet written | not started |
| readout | not yet written | not yet chosen | not yet written | not started |

| Input | One sentence |
|---|---|
| depth | not yet written |
| push | not yet written |
| current state | not yet written |

The parts and inputs are as Aarushi listed them on 2026-10-15. The bio brief of
2026-10-14 names a store, a depth signal, a gate, a comparator and a readout.

## 5. Phases and gates

Bio Phase 1 builds the store. Phase 1a, the data work with no modelling, is in progress.
Its gate is the Phase 1a acceptance checklist, which #67 will open as an issue. Phase 1b,
the fitting, waits for decisions #70 to #77. Phases 2 to 6 are not yet written in the
repository.

The language-model arm is running PoC A, a one-day proof of concept (D-27). Sessions A
and A2 ran on 2026-10-12. The session B results have not reached the repository (#62).
The full-pilot milestones M0 to M7 are all open.

## 6. Decisions pending

Bio: Phase 1 decisions 1 to 8 (#70 to #77). Trap T-I28, HI107's opsin, waits for the
authors. The CRCNS credentials for Li (D-53). O-13, the rest of the DANDI download.

Language model: #26 pilot models and thresholds, #29 approval of lie propensity, #33
cut-offs and sample sizes, and #35 preregistration sign-off. O-3, O-9, O-11 and O-12 in
docs/decisions.md.

Reviews: #69, #78 and #81 wait for approval.
