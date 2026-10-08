"""Experiment tracking: W&B helpers and artifact manifests.

Only configs, metadata and small summaries go to W&B. Large tensors stay on local disk or
Google Drive; W&B records their paths and checksums.
Planned modules: ``wandb_run``, ``manifest``, ``provenance``.
"""
