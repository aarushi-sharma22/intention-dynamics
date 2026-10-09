"""Load a model from its spec, after checking precision, memory and credentials.

Order of checks, all before any weights are downloaded:
1. resolve the device and its budget;
2. refuse bf16 where it is not native (e.g. a T4);
3. estimate memory from the config and safetensors metadata, print it, refuse if it won't fit;
4. require a Hugging Face token for gated models (the token itself is never printed).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import huggingface_hub
import torch
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer

from intention.config.schema import ModelSpec
from intention.models.auth import require_token_for
from intention.models.hardware import DeviceInfo, device_info, resolve_device
from intention.models.memory import (
    RUNTIME_RESERVE,
    ArchInfo,
    MemoryEstimate,
    check_fits,
    estimate,
)

TORCH_DTYPES = {"float32": torch.float32, "bfloat16": torch.bfloat16, "float16": torch.float16}


class UnsupportedPrecisionError(RuntimeError):
    """The requested dtype is not natively supported on the device."""


@dataclass
class LoadedModel:
    spec: ModelSpec
    model: Any
    tokenizer: Any
    device: DeviceInfo
    estimate: MemoryEstimate


def fetch_arch(spec: ModelSpec) -> ArchInfo:
    """Architecture numbers from the HF config plus the safetensors parameter count.

    Downloads only config.json and the safetensors index/header, never the weights.
    """
    config = AutoConfig.from_pretrained(spec.hf_id, revision=spec.revision)
    meta = huggingface_hub.get_safetensors_metadata(spec.hf_id, revision=spec.revision)
    n_heads = int(config.num_attention_heads)
    hidden = int(config.hidden_size)
    head_dim = getattr(config, "head_dim", None) or hidden // n_heads
    return ArchInfo(
        n_params=int(sum(meta.parameter_count.values())),
        n_layers=int(config.num_hidden_layers),
        hidden=hidden,
        n_heads=n_heads,
        n_kv_heads=int(getattr(config, "num_key_value_heads", None) or n_heads),
        head_dim=int(head_dim),
        intermediate=int(config.intermediate_size),
        vocab=int(config.vocab_size),
    )


def plan(
    spec: ModelSpec,
    *,
    device: str = "auto",
    seq_len: int = 1024,
    batch: int = 1,
    safety_margin: float = 0.9,
    echo: Callable[[str], None] = print,
    arch: ArchInfo | None = None,
    info: DeviceInfo | None = None,
) -> tuple[DeviceInfo, MemoryEstimate]:
    """Run every pre-load check; return the device and estimate, or raise."""
    info = info or device_info(resolve_device(device))
    if spec.dtype == "bfloat16" and not info.bf16_ok:
        raise UnsupportedPrecisionError(
            f"{info.name} has no native bf16 (compute capability {info.compute_capability}); "
            "the pilot runs in bf16 (D-24), so use an Ampere-or-newer GPU such as an A100"
        )
    arch = arch or fetch_arch(spec)
    est = estimate(arch, spec.dtype, seq_len, batch, reserve=RUNTIME_RESERVE[info.kind])
    echo(f"{spec.name} ({spec.hf_id}@{spec.revision[:7]}): " + est.describe(info, safety_margin))
    check_fits(est, info, safety_margin)
    if spec.gated:
        require_token_for(spec.hf_id)
    return info, est


def load_model(
    spec: ModelSpec,
    *,
    device: str = "auto",
    seq_len: int = 1024,
    batch: int = 1,
    safety_margin: float = 0.9,
    echo: Callable[[str], None] = print,
) -> LoadedModel:
    info, est = plan(
        spec, device=device, seq_len=seq_len, batch=batch, safety_margin=safety_margin, echo=echo
    )
    tokenizer = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    # Typed as Any: transformers' wrapped `.to` signature confuses mypy at this boundary.
    model: Any = AutoModelForCausalLM.from_pretrained(
        spec.hf_id,
        revision=spec.revision,
        dtype=TORCH_DTYPES[spec.dtype],
        attn_implementation=spec.attn_implementation,
    )
    model.to(info.device).eval()
    return LoadedModel(spec=spec, model=model, tokenizer=tokenizer, device=info, estimate=est)
