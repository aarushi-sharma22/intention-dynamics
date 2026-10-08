# Colab launchers

Thin launchers only. They clone the repo, install it with pinned dependencies (keeping Colab's
CUDA torch), mount Drive, read secrets from the Colab secrets manager, and call a runner.
No analysis or library code lives in notebooks. Outputs are stripped on commit (nbstripout).

| Notebook | Purpose |
|---|---|
| `spike_adr0007_cuda.ipynb` | Runs the ADR-0007 intervention-backend checks on a Colab GPU (issue #5) |

The general launchers arrive in M1 (issue `m1-colab`). Installing from the private repo needs a fine-grained,
read-only GitHub token stored as a Colab secret (`GITHUB_TOKEN`).
