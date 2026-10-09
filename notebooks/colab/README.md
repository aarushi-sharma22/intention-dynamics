# Colab launchers

Thin launchers only. They clone the repo, install it with pinned dependencies (keeping Colab's
CUDA torch), mount Drive, read secrets from the Colab secrets manager, and call a runner.
No analysis or library code lives in notebooks. Outputs are stripped on commit (nbstripout).

| Notebook | Purpose |
|---|---|
| `spike_adr0007_cuda.ipynb` | Runs the ADR-0007 intervention-backend checks on a Colab GPU (issue #5). It reads the spike code from a Drive copy that is verified against a SHA-256 manifest; no GitHub token is needed. |

The general launchers arrive in M1 (issue `m1-colab`). For the general launchers, installing from the private repo will need either a
fine-grained, read-only GitHub token stored as a Colab secret (`GITHUB_TOKEN`), or the
Drive-copy-plus-manifest approach used by the spike notebook.
