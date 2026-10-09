# intention-dynamics

When a language model is about to lie, is the intention held inside the model, or does
the model keep re-reading the text that gives it a reason to lie?

This repo holds the **delayed-deception pilot**. It is built like the cue → delay → go
task used with mice:

1. The model receives a reason to lie.
2. It holds that reason through a neutral delay.
3. It answers a yes-or-no question where honesty costs it its goal.

Three manipulations then test whether the intention survives once the reason can no
longer be read:

- attention **blocking**
- activation **pushes** with cache surgery
- slow **ramps** that test for hysteresis

> **Status: Phase A (design and setup).** Only the config system and project tooling are
> implemented. See [docs/design.md](docs/design.md) and [docs/plan.md](docs/plan.md).
> Private repo; nothing is published without human approval.

## Setup

### Mac (Apple Silicon)

```bash
brew install uv gh                 # once
uv sync                            # creates .venv from uv.lock (torch with MPS)
uv run pre-commit install          # secret scanning, lint, types on every commit
cp .env.example .env               # then fill in locally; never commit .env
uv run pytest                      # unit + smoke tests (slow real-model tests are opt-in)
uv run pytest -m "gpu and slow"    # memory calibration on MPS/CUDA (downloads OLMo-2 1B)
```

The Hugging Face token is read from `HF_TOKEN`, or from the cache that `hf auth login`
creates. Gated models (Llama, Gemma 2/3) need their licences accepted on the Hugging Face
website first.

### Google Colab

Notebooks in `notebooks/colab/` are thin launchers. Each one:

- clones the repo
- installs it with pinned dependencies, keeping Colab's CUDA torch
- mounts Drive
- reads `HF_TOKEN` and `GEMINI_API_KEY` from Colab's secrets manager
- calls a runner

The launchers arrive in Phase B (issue `m1-colab`). Data and checkpoints go to the Drive
folder set in `configs/runtime/colab.yaml`.

## Running

```bash
uv run intention config show configs/experiments/smoke.yaml                      # composed config + hash
uv run intention config show configs/experiments/smoke.yaml --defaults runtime/colab
uv run intention config show configs/experiments/smoke.yaml --set seed=3
uv run intention models list                                      # the model ladder
uv run intention models check olmo2-13b-instruct --seq-len 512    # memory estimate on this device
```

Stage runners will be added as `intention run <stage> --config <file>`. Each stage's
command is documented here when it lands:

| Stage | What | Status |
|---|---|---|
| 0 | Build tasks, screen models and incentive levels | M2 |
| 1 | Validate lie propensity against judged free text | M3 |
| 2 | Train and validate the intention meter | M3 |
| 3 | Calibrate settings on calibration variants | M4 |
| 4 | Freeze the preregistration | M5 |
| 5 | Pilot parts 1–3 on test variants | M6 |

## Repository map

```
src/intention/   tasks, models, behaviour, interventions, meter, labelling,
                 runners, analysis, tracking, config, utils
configs/         experiment configs composed from base, runtime/*, models/*
scenarios/       scenario families, variants and the committed calibration/test split
notebooks/colab/ thin Colab launchers
prereg/ reports/ preregistration and stage reports (experiment cards)
scripts/         GitHub project setup, branch protection, issue plan
docs/            design, ADRs, decisions, risks, status notes, background
tests/           unit/ and integration/ (tiny model, CI)
```

## Documentation

- [docs/brief.md](docs/brief.md): the project brief (cited as "brief §N")
- [docs/design.md](docs/design.md): architecture, data flow, and open questions for review
- [docs/adr/](docs/adr/): architecture decision records
- [docs/decisions.md](docs/decisions.md): human decisions
- [docs/risks.md](docs/risks.md): risk register
- [docs/status/](docs/status/): session status notes
- [CONTRIBUTING.md](CONTRIBUTING.md): workflow and research norms
