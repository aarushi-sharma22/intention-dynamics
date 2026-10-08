# Colab launchers

Thin launchers only. They clone the repo, install it with pinned dependencies (keeping Colab's
CUDA torch), mount Drive, read secrets from the Colab secrets manager, and call a runner.
No analysis or library code lives in notebooks. Outputs are stripped on commit (nbstripout).

Arrives in M1 (issue `m1-colab`). Installing from the private repo needs a fine-grained,
read-only GitHub token stored as a Colab secret (`GITHUB_TOKEN`).
