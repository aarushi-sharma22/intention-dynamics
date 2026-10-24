# The bio model

The bio model is a formal model of how a goal is formed, held, used and released, built
from published mouse and fly recordings with causal perturbations. It is a circuit with
named parts (a store, a depth signal, a gate, a comparator, a readout), one shared
equation, and shared quantities (margin, lifetime). It is the object the formalisation is
written in and the object the language-model experiments are built from. Each part is
grounded in a published causal result, and the model is ours. It is not a calibration
exercise and it is not new neuroscience.

## The phases, by part

The model is built in phases, one part per phase.

| Phase | Part | Data | Status |
|---|---|---|---|
| 1 | store, the landscape that holds a plan | mouse ALM: Inagaki 2019, Li 2016 | 1a passed its gate, 1b not started |
| 2 to 6 | cue, gate, comparator, readout, in an order not yet written | not yet chosen | not started |

The charter, `docs/charter.md`, gives each part's role.

## The current phase

Phase 1a, the data work, loaded both datasets into one common format and described
them, without modelling. It passed its gate on 16 October 2026 (D-83), and its gate issue
holds the acceptance checklist. Phase 1b, the fitting, waits for the ten decisions in the
prereg shell (#70 to #77, #88, #89).

## Where things live

| What | Where |
|---|---|
| Loaders, common format, registry, CRCNS client | `src/intention/bio/data/` |
| Data card and figure builders | `src/intention/bio/reports/` |
| Download, verification, processing and report scripts | `scripts/bio/` |
| Raw files, not in git, checked against the manifest | `data/raw/<dataset>/`, `data/manifest.json` |
| Dataset citations, licences and sources | `data/registry.yaml` |
| Processed sessions, not in git | `data/processed/<dataset>/` |
| The common format and the no-data-in-git rule | `docs/adr/0010-bio-package.md` |
| Data cards and the cross-dataset page | `reports/data_cards/` |
| Silenced trials per Li session | `reports/data_cards/li2016_silencing_counts.md` |
| Trap ledger | `docs/bio/traps.md` |
| Decisions and open items | `docs/decisions.md` |
| Preregistration shell | `prereg/bio_phase1.md` |
| Phase 1b plan | [phase1b_plan.md](phase1b_plan.md) |
| Scouting note for Chen 2021, not yet fetched | `docs/bio/scouting_chen2021.md` |
| Scouting note for Finkelstein 2021, one session read | `docs/bio/scouting_finkelstein2021.md` |
| Progress page | `reports/progress/index.html` |
| Toy mouse: package, settings and outputs | `src/intention/bio/toy/`, `configs/bio/toy_mouse.yaml`, `reports/toy/` |
| Rule C6, shared by the Li loader and the toy | `src/intention/bio/laser_rule.py` |
| Tests, on synthetic fixtures | `tests/bio/` |
