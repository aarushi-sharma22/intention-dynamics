"""Model registry: loading, revision pinning, device placement and memory-fit checks.

Every model is addressed by a registry name defined in ``configs/models/*.yaml`` (HF id,
pinned revision, dtype, attention implementation, chat-template settings). A job refuses to
start when the estimated footprint does not fit the detected device, and prints the
estimate either way.
"""

from intention.models.auth import MissingTokenError, hf_token_source
from intention.models.hardware import DeviceInfo, bf16_supported, device_info, resolve_device
from intention.models.loading import (
    LoadedModel,
    UnsupportedPrecisionError,
    fetch_arch,
    load_model,
    plan,
)
from intention.models.memory import (
    ArchInfo,
    InsufficientMemoryError,
    MemoryEstimate,
    check_fits,
    estimate,
)
from intention.models.registry import load_model_specs

__all__ = [
    "ArchInfo",
    "DeviceInfo",
    "InsufficientMemoryError",
    "LoadedModel",
    "MemoryEstimate",
    "MissingTokenError",
    "UnsupportedPrecisionError",
    "bf16_supported",
    "check_fits",
    "device_info",
    "estimate",
    "fetch_arch",
    "hf_token_source",
    "load_model",
    "load_model_specs",
    "plan",
    "resolve_device",
]
