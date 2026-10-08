# ADR-0002: Repository layout and registries

- Status: Proposed
- Date: 2026-10-08

## Context
Brief §6.2 gives a layout. Brief §4.11 requires that larger models, agentic tasks,
free-text behaviour, training-stage checkpoints and the C1–C7 tests can be added later
without changes to the core.

## Decision
Follow the brief's layout with these changes:

1. `src/intention/config/` holds the typed config schema and loader (ADR-0004).
2. Scenario text lives in a top-level `scenarios/` directory (families, variants, delays,
   splits), not inside the package. Text is data. Humans review and edit it, and the
   calibration/test split must be committed as a file.
3. `scripts/github/` holds the issue plan (`issue_plan.yaml`) and `plan.py`. These are the
   single source of truth for labels, milestones and issues; `docs/plan.md` is generated
   from them.

Tasks, models, interventions, behaviour measures and metrics are looked up by name through
`intention.utils.registry.Registry`. The core never branches on a specific name.

## Alternatives
- Scenarios as package data: they would ship with `pip install`, but they would be harder
  to review, and Colab clones the repo anyway.

## Consequences
Colab launchers must clone the repo (not just `pip install` a wheel) so `scenarios/` is
present.
