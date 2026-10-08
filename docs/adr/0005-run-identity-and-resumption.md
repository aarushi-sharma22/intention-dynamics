# ADR-0005: Run identity, idempotency and resumption

- Status: Proposed
- Date: 2026-10-08

## Context
Colab sessions end without warning. Brief §5 requires every job to checkpoint often,
resume, and be idempotent, keyed by a run ID derived from the config hash, variant ID and
seed.

## Decision
- **Run ID.** `run_id = stable_hash({scheme, config_hash, variant_id, seed})`, from
  `intention.utils.hashing`. `config_hash` covers the science half of the config only
  (ADR-0004).
- **Unit of work.** A unit is one `(variant_id, seed)` under one config. It covers every
  condition of that variant, because all conditions branch from one shared prefix and use
  the same random draws.
- **Atomic writes.** Each unit writes its outputs to temporary files, then renames them
  and writes a completion marker. On restart, completed units are skipped and incomplete
  ones are redone from scratch.
- **Size.** Units are kept small (minutes), so a lost session loses at most one unit.
- **Long jobs.** A job expected to take longer than one Colab session must run in this
  checkpointed mode (brief §8 stop rule).

## Consequences
- **Code changes do not change run IDs.** The ID depends on the code only through the
  config. The git commit is recorded with each unit, and a runner refuses to mix units
  from different commits in one output directory unless told to.
- **Changing the recipe invalidates resume caches.** Doing so requires bumping
  `RUN_ID_SCHEME`.
