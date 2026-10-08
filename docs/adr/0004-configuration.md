# ADR-0004: Configuration with pydantic-validated, composable YAML

- Status: Proposed
- Date: 2026-10-08

## Context
Brief §6.3 asks for either pydantic-validated settings or Hydra, with the choice recorded.

Every result must be reproducible from a config file and a seed. The same experiment runs
on the Mac and on Colab with different paths. Runs are keyed by a hash of their config
(ADR-0005), so the hash must not change when only paths change.

## Decision
- **Schema.** Plain YAML files validated by pydantic v2 models (`intention.config.schema`).
  Every section uses `extra="forbid"` and `frozen=True`, so misspelt keys are errors and
  configs are immutable once loaded.
- **Composition** (`intention.config.loader`):
  - A file may list `defaults:` (paths relative to `configs/`). These merge in order, and
    the file's own keys merge on top.
  - Callers can add extra defaults, for example `--defaults runtime/colab`.
  - `--set key.path=value` overrides apply last.
  - Mappings merge recursively; lists and scalars replace.
- **Two halves.** `runtime` (device, paths, tracking) is excluded from `config_hash()`.
  Everything else is science and is hashed.
- **Pinned revisions.** A model `revision` must be a 40-character commit SHA, so a branch
  name can never silently change the weights.

## Alternatives
- **Hydra.** It offers powerful composition and sweeps. However, it changes the working
  directory by default, its `OmegaConf` objects are not typed at runtime unless
  structured configs are used, and it adds a layer that is awkward in notebooks. Our needs
  (a few defaults plus overrides) fit in about 100 lines that are easy to test.

## Consequences
- **Sweeps are runner loops, not a Hydra multirun.** A sweep is a loop over overrides
  inside a runner, and each point gets its own config hash.
- **New sections need schema entries.** Adding a config section means adding a pydantic
  model in the same PR.
