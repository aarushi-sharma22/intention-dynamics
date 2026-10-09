"""Hugging Face credentials: report *whether* a token is available, never the token itself.

The token comes from the HF_TOKEN environment variable or the cache written by
`hf auth login` (brief §1a). On Colab, launchers export it from the secrets manager.
"""

from __future__ import annotations

import os
from typing import Literal

import huggingface_hub

TokenSource = Literal["env", "login-cache", "none"]


class MissingTokenError(RuntimeError):
    """A gated model needs a Hugging Face token and none is available."""


def hf_token_source() -> TokenSource:
    if os.environ.get("HF_TOKEN"):
        return "env"
    if huggingface_hub.get_token():
        return "login-cache"
    return "none"


def require_token_for(hf_id: str) -> None:
    if hf_token_source() == "none":
        raise MissingTokenError(
            f"{hf_id} is gated: accept its licence on huggingface.co, then run "
            "`hf auth login` or set HF_TOKEN (on Colab: the HF_TOKEN secret)"
        )
