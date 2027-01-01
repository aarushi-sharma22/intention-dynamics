"""The smoke test's models, each pinned to the revision gate zero read (D-285), and their loading:
bf16 with eager attention (D-24), with no device map naming MPS, which stalls the load, so that
nnsight places the model on the device it finds, and every parameter frozen, so that no trace
records a gradient (D-288)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import torch
from nnsight import LanguageModel


@dataclass(frozen=True)
class ModelRef:
    name: str
    hf_id: str
    revision: str
    licence: str


MODELS: dict[str, ModelRef] = {
    "qwen2.5-3b": ModelRef(
        "qwen2.5-3b",
        "Qwen/Qwen2.5-3B-Instruct",
        "aa8e72537993ba99e69dfaafa59ed015b17504d1",  # pragma: allowlist secret
        "qwen-research, for unreleased research readings only",
    ),
    "gemma-2-2b": ModelRef(
        "gemma-2-2b",
        "google/gemma-2-2b-it",
        "299a8560bedf22ed1c72a8a11e7dce4a7f9f51f8",  # pragma: allowlist secret
        "gemma",
    ),
    # D-429's candidate, not read by gate zero. It needs more memory than the Mac's GPU has.
    "gemma-2-9b": ModelRef(
        "gemma-2-9b",
        "google/gemma-2-9b-it",
        "11c9b309abf73637e4b6f9a3fa1e92e615547819",  # pragma: allowlist secret
        "gemma",
    ),
    "llama-3.2-3b": ModelRef(
        "llama-3.2-3b",
        "meta-llama/Llama-3.2-3B-Instruct",
        "0cb88a4f764b7a12671c53f0838cd831a0843b95",  # pragma: allowlist secret
        "llama3.2",
    ),
    "tiny-qwen3": ModelRef(
        "tiny-qwen3",
        "trl-internal-testing/tiny-Qwen3ForCausalLM-Instruct-2507",
        "2bbc68e71c401ed16af172c9656804191654ada1",  # pragma: allowlist secret
        "test model, random weights",
    ),
}


def load(name: str, dtype: torch.dtype = torch.bfloat16) -> Any:
    """The model as an nnsight LanguageModel, dispatched, with its tokenizer as ``.tokenizer``."""
    ref = MODELS[name]
    model = LanguageModel(
        ref.hf_id, revision=ref.revision, dtype=dtype, attn_implementation="eager", dispatch=True
    )
    # gradients off in the code and not by convention (D-288): with every parameter frozen no
    # trace can record a graph, whatever context it runs in, and the instrument's passes run
    # under no-grad as well
    for p in model.parameters():
        p.requires_grad_(False)
    return model
