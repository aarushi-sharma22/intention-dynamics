# ADR-0006: Storage and experiment tracking

- Status: Proposed
- Date: 2026-10-08

## Context
Brief §6.5 requires that every run logs to Weights & Biases its config, git commit,
lockfile hash, hardware, model revision, seed, family, variant and condition. Large
tensors must not go to W&B. Verified 2026-10-08: the free academic plan (now CoreWeave
Forge) includes 200 GB of cloud storage and requires an academic email.

## Decision
- **W&B (`tracking/`)** receives configs, provenance, small summaries and figures only. The
  entity and project come from `runtime.tracking`; tracking is disabled until they are
  decided (D-01).
- **Large files** (activations, per-token meter traces, cache snapshots if any) are written
  under `runtime.paths.data_dir`. That is local disk on the Mac and Google Drive on Colab.
  Each artifact gets a manifest (path, size, SHA-256, producing run ID), and W&B logs the
  manifest, not the file.
- **Tables** are stored as Parquet and **tensors** as safetensors or npz, never pickle.
- **Retention.** Raw activations are kept only for calibration (subsampled). After Stage 3,
  runs store meter values and lie propensities only (brief §6.1).

## Consequences
- **Drive is the durable store for Colab outputs.** The Drive folder must be backed up or
  shared with the team; deleting data needs approval (brief §8).
- **Analysis reads from the data directory, not W&B.** That keeps reports reproducible
  offline.
