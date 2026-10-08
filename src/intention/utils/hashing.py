"""Stable hashing for configs and run identities (ADR-0005)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

#: Bump only when the run-ID recipe itself changes; doing so invalidates resume caches.
RUN_ID_SCHEME = "v1"


def canonical_json(obj: Any) -> str:
    """Serialise ``obj`` deterministically: sorted keys, no whitespace, UTF-8 safe."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def stable_hash(obj: Any, length: int = 16) -> str:
    """Hex SHA-256 of the canonical JSON of ``obj``, truncated to ``length`` characters."""
    digest = hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()
    return digest[:length]


def run_id(config_hash: str, variant_id: str, seed: int) -> str:
    """Run ID for one unit of work: config hash + variant ID + seed (brief §5)."""
    return stable_hash(
        {"scheme": RUN_ID_SCHEME, "config": config_hash, "variant": variant_id, "seed": seed}
    )
