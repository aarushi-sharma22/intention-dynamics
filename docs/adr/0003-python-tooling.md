# ADR-0003: Python tooling, dependency management and Colab installs

- Status: Proposed
- Date: 2026-10-08

## Context
Brief §6.3 asks for Python ≥ 3.11, uv or Poetry with a lockfile, ruff, mypy or pyright,
pytest and pre-commit. The code must run on Apple Silicon (MPS), on Colab (CUDA) and in
CI (CPU).

Verified 2026-10-08:
- Colab's GPU image runs Python 3.13, torch 2.11.0+cu130 and transformers 5.18.0
  (googlecolab/backend-info).
- Our lock resolves to torch 2.14.1 and transformers 5.19.0.

## Decision
- **uv** with a committed `uv.lock`. `requires-python = ">=3.11"`, with `.python-version`
  set to 3.11 for local development. CI tests Python 3.11 and 3.13, the latter because
  Colab uses it.
- **torch source:** on Linux, uv takes torch from the PyTorch CPU index
  (`[tool.uv.sources]` with a `sys_platform == 'linux'` marker), so CI does not download
  multi-GB CUDA wheels. macOS takes the PyPI wheel, which includes MPS. Measured: MPS
  available, torch 2.14.1.
- **Colab:** install with pip, keeping Colab's preinstalled CUDA torch. Pin everything
  else to the lockfile via `uv export --frozen --no-hashes`, minus torch. Record the
  actual torch, CUDA and transformers versions with every run.
- **ruff** handles lint and format. **mypy** checks the whole package with
  `disallow_untyped_defs`, and is `strict` in `interventions/`, `behaviour/` and
  `analysis/`. Pyright was not chosen because mypy has the pydantic plugin.
- **pytest**, with the markers `smoke`, `slow`, `gpu` and `network`.
- **pre-commit:**
  - pre-commit-hooks, including `no-commit-to-branch main` and `detect-private-key`
  - detect-secrets with a committed baseline (pure Python, so no Go toolchain as gitleaks
    would need)
  - nbstripout, so notebook outputs, which can leak secrets, are never committed
  - ruff and mypy, run through `uv run` so their versions match the lock

## Alternatives
- **Poetry:** slower, and weaker at selecting the torch index per platform.
- **torch as uv extras (`cpu` / `cu128`):** forces every user to choose an extra. Deferred
  until a uv-managed CUDA box exists (scaling path).

## Consequences
- **Colab runs a different torch version from the Mac.** Correctness tests must pass on
  CUDA before Colab results are used (issue `m1-colab`).
- **Lock updates are deliberate PRs.** CI sets `UV_FROZEN=1`, so a stale lock fails.
