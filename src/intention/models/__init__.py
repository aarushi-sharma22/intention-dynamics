"""Model registry: loading, revision pinning, device placement and memory-fit checks.

Every model is addressed by a registry name defined in ``configs/models/*.yaml`` (HF id,
pinned revision, dtype, attention implementation, answer-token variants). A job refuses to
start when the estimated footprint does not fit the detected device.
Planned modules: ``registry``, ``loading``, ``hardware``, ``memory``.
"""
