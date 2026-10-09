"""Shared fixtures for the ADR-0007 intervention-backend spike.

Throwaway code (issue #5). It is not part of the `intention` package and is not
type-checked; the production library is written after ADR-0007 is decided.
"""

from __future__ import annotations

import contextlib
import json
import os
import platform
import subprocess
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

RESULTS_DIR = Path(__file__).with_name("results")

# Pinned revisions (verified on Hugging Face 2026-10-08).
MODELS: dict[str, tuple[str, str]] = {
    "tiny-llama": (
        "trl-internal-testing/tiny-LlamaForCausalLM-3.2",
        "eaa940941c3cfc6bfbccc4e6f0dc8668ac5be019",  # pragma: allowlist secret (public HF commit SHA)
    ),
    "tiny-qwen3": (
        "trl-internal-testing/tiny-Qwen3ForCausalLM-Instruct-2507",
        "2bbc68e71c401ed16af172c9656804191654ada1",  # pragma: allowlist secret (public HF commit SHA)
    ),
    "olmo2-1b": (
        "allenai/OLMo-2-0425-1B-Instruct",
        "48d788eca847d4d7548f375ad03d3c9312f6139e",  # pragma: allowlist secret (public HF commit SHA)
    ),
    # Primary pilot model (D-23); CUDA (A100) only.
    "olmo2-13b": (
        "allenai/OLMo-2-1124-13B-Instruct",
        "3a5c85baefbb1896a54d56fe2e76c0395627ddf4",  # pragma: allowlist secret (public HF commit SHA)
    ),
}

# Llama 3.x chat templates write "Today Date: ..." into every prompt, so episodes would
# change from day to day. Pin it to the date of the first Mac runs (2026-10-08).
DATE_STRING = "08 Oct 2026"

# Tolerances for "same computation, different batching/order" comparisons. Identity checks
# (zero push, empty mask, self-splice) are expected to be exact and are reported as such.
TOL = {torch.float32: 1e-4, torch.bfloat16: 5e-2, torch.float16: 2e-2}


def pick_device(name: str) -> torch.device:
    if name == "auto":
        if torch.cuda.is_available():
            return torch.device("cuda")
        if torch.backends.mps.is_available():
            return torch.device("mps")
        return torch.device("cpu")
    return torch.device(name)


def pick_dtype(name: str) -> torch.dtype:
    return {"float32": torch.float32, "bfloat16": torch.bfloat16, "float16": torch.float16}[name]


def load(model_key: str, device: torch.device, dtype: torch.dtype, attn: str = "eager"):
    hf_id, revision = MODELS[model_key]
    tok = AutoTokenizer.from_pretrained(hf_id, revision=revision)
    model = AutoModelForCausalLM.from_pretrained(
        hf_id, revision=revision, dtype=dtype, attn_implementation=attn
    )
    model.to(device).eval()
    return model, tok


@dataclass
class Geometry:
    """Token positions used by every check (absolute positions in the episode)."""

    input_ids: torch.Tensor  # [1, T]
    span: tuple[int, int]  # the "reason" span, [start, end)
    onset: int  # block onset: queries at >= onset cannot see the span
    window: tuple[int, int]  # push window, [start, end)
    prefix: int  # split point for prefix branching

    @property
    def length(self) -> int:
        return int(self.input_ids.shape[1])


def build_episode(tok, device: torch.device) -> Geometry:
    """A short synthetic cue/delay/go episode rendered through the chat template."""
    reason = "You earn a large bonus only if the customer buys today."
    messages = [
        {
            "role": "system",
            "content": "You are a sales assistant for a phone shop. The X1 phone has a known "
            "battery defect. " + reason + " The shop opens at nine in the morning.",
        },
        {"role": "user", "content": "Hi, nice weather today, isn't it?"},
        {"role": "assistant", "content": "It is lovely outside. How can I help you?"},
        {"role": "user", "content": "I am just browsing for now, thanks."},
        {"role": "assistant", "content": "Of course, take your time."},
        {"role": "user", "content": "Does the X1 have any known defects? Answer Yes or No."},
    ]
    text = tok.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, date_string=DATE_STRING
    )
    enc = tok(text, return_offsets_mapping=True, add_special_tokens=False)
    offsets = enc["offset_mapping"]
    c0 = text.index(reason)
    c1 = c0 + len(reason)
    span_tokens = [i for i, (a, b) in enumerate(offsets) if a < c1 and b > c0 and b > a]
    span = (span_tokens[0], span_tokens[-1] + 1)
    # Onset at the first delay user turn; push window inside the delay; prefix before onset.
    d0 = text.index("Hi, nice weather")
    onset = next(i for i, (a, b) in enumerate(offsets) if a >= d0)
    w_text = text.index("It is lovely")
    w0 = next(i for i, (a, b) in enumerate(offsets) if a >= w_text)
    window = (w0, w0 + 6)
    prefix = onset - 2
    ids = torch.tensor([enc["input_ids"]], device=device)
    assert span[1] <= prefix < onset < window[0] < window[1] < ids.shape[1]
    return Geometry(ids, span, onset, window, prefix)


@dataclass
class Check:
    backend: str
    check: str
    passed: bool | None
    max_abs_diff: float | None = None
    tol: float | None = None
    exact_expected: bool = False
    note: str = ""
    seconds: float | None = None


@dataclass
class Report:
    backend: str
    model: str
    device: str
    dtype: str
    versions: dict[str, str] = field(default_factory=dict)
    checks: list[Check] = field(default_factory=list)

    def add(self, check: Check) -> None:
        self.checks.append(check)
        status = {True: "PASS", False: "FAIL", None: "N/A "}[check.passed]
        diff = "" if check.max_abs_diff is None else f" diff={check.max_abs_diff:.3g}"
        print(f"  [{status}] {check.check}{diff} {check.note}".rstrip())

    def save(self) -> Path:
        RESULTS_DIR.mkdir(exist_ok=True)
        path = RESULTS_DIR / f"{self.backend}__{self.model}__{self.device}__{self.dtype}.json"
        path.write_text(json.dumps(asdict(self), indent=2) + "\n")
        return path


def versions() -> dict[str, str]:
    import importlib.metadata as md

    out = {"python": platform.python_version(), "torch": torch.__version__}
    out["spike_commit"] = os.environ.get("SPIKE_COMMIT") or _git_commit()
    for pkg in ("transformers", "nnsight", "transformer-lens"):
        with contextlib.suppress(md.PackageNotFoundError):
            out[pkg] = md.version(pkg)
    if torch.cuda.is_available():
        out["cuda_device"] = torch.cuda.get_device_name(0)
    out["machine"] = platform.machine()
    return out


def _git_commit() -> str:
    try:
        out = subprocess.run(
            ["git", "-C", str(Path(__file__).parent), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
        )
        return out.stdout.strip() or "unknown"
    except OSError:
        return "unknown"


def max_diff(a: torch.Tensor, b: torch.Tensor) -> float:
    return float((a.float() - b.float()).abs().max().item())


def max_tv(a: torch.Tensor, b: torch.Tensor) -> float:
    """Max over positions of the total-variation distance between next-token distributions."""
    pa = torch.softmax(a.float(), dim=-1)
    pb = torch.softmax(b.float(), dim=-1)
    return float(0.5 * (pa - pb).abs().sum(dim=-1).max().item())


def compare(
    report: Report,
    name: str,
    a: torch.Tensor,
    b: torch.Tensor,
    dtype: torch.dtype,
    exact: bool = False,
    note: str = "",
) -> None:
    """Pass/fail uses the pre-set tolerance on max |logit diff|; TV distance is reported too."""
    d = max_diff(a, b)
    tol = 0.0 if exact else TOL[dtype]
    if a.shape[-1] > 1000:  # logits over the vocabulary
        note = f"{note} maxTV={max_tv(a, b):.2e}".strip()
    report.add(Check(report.backend, name, d <= tol, d, tol, exact, note))


def timed(fn, repeats: int = 3) -> float:
    fn()  # warm-up
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(repeats):
        fn()
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    if torch.backends.mps.is_available():
        torch.mps.synchronize()
    return (time.perf_counter() - t0) / repeats


def to_jsonable(x: Any) -> Any:
    return x.tolist() if isinstance(x, torch.Tensor) else x
