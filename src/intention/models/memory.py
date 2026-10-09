"""Memory estimate for one model on one device, and the refusal to start a job that won't fit.

The estimate is explicit rather than a single fudge factor (design.md §6.1):

    weights      = n_params x bytes(dtype)
    kv_cache     = 2 x n_layers x n_kv_heads x head_dim x seq_len x batch x bytes(dtype)
    activations  = peak transient memory of one eager forward pass over seq_len tokens:
        attention  batch x n_heads x seq_len^2 x (4 + 2 x bytes)  scores, fp32 softmax, cast
      + mlp        batch x seq_len x intermediate x bytes x 3       gate, up, product
      + hidden     batch x seq_len x hidden x bytes x 4             residual and norms
      + logits     batch x seq_len x vocab x (4 + bytes)            model dtype + fp32 copy

    reserve      = per-device runtime reserve for driver and allocator memory that no tensor owns

Calibration (2026-10-09, Apple M4, OLMo-2 1B bf16, seq_len 128/512/1024): weights matched the
measured live tensors exactly (2.77 GiB) and live tensors stayed below the estimate, but the
Metal driver allocated up to 1.12 GiB more than the live tensors (``driver_allocated_memory``
minus ``current_allocated_memory``). Hence the MPS reserve. The CUDA reserve is provisional and
unmeasured until the A100 calibration in issue m1-colab. The test in
tests/integration/test_memory_calibration.py re-checks the estimate against measured GPU usage.
"""

from __future__ import annotations

from dataclasses import dataclass

from intention.models.hardware import DeviceInfo

DTYPE_BYTES = {"float32": 4, "bfloat16": 2, "float16": 2}
GIB = 2**30

#: Runtime reserve per device kind, in bytes. See the module docstring for provenance.
RUNTIME_RESERVE = {
    "mps": int(1.25 * GIB),  # measured max 1.12 GiB on OLMo-2 1B (M4), rounded up
    "cuda": int(1.0 * GIB),  # PROVISIONAL, unmeasured: calibrate on the A100 (issue m1-colab)
    "cpu": 0,  # the CPU budget is total RAM; the safety margin covers process overhead
}


class InsufficientMemoryError(RuntimeError):
    """The estimated footprint does not fit the device budget times the safety margin."""


@dataclass(frozen=True)
class ArchInfo:
    """The architecture numbers the estimate needs, read from the model's config."""

    n_params: int
    n_layers: int
    hidden: int
    n_heads: int
    n_kv_heads: int
    head_dim: int
    intermediate: int
    vocab: int


@dataclass(frozen=True)
class MemoryEstimate:
    weights: int
    kv_cache: int
    activations: int
    dtype: str
    seq_len: int
    batch: int
    reserve: int = 0

    @property
    def total(self) -> int:
        return self.weights + self.kv_cache + self.activations + self.reserve

    def describe(self, info: DeviceInfo, safety_margin: float) -> str:
        usable = info.budget_bytes * safety_margin
        verdict = "fits" if self.total <= usable else "DOES NOT FIT"
        return (
            f"memory estimate ({self.dtype}, seq_len={self.seq_len}, batch={self.batch}): "
            f"weights {self.weights / GIB:.2f} GiB + KV cache {self.kv_cache / GIB:.2f} GiB "
            f"+ activations {self.activations / GIB:.2f} GiB "
            f"+ runtime reserve {self.reserve / GIB:.2f} GiB = {self.total / GIB:.2f} GiB; "
            f"usable on {info.name}: {usable / GIB:.2f} GiB "
            f"({safety_margin:.0%} of {info.budget_bytes / GIB:.2f} GiB, {info.budget_source}) "
            f"-> {verdict}"
        )


def estimate(
    arch: ArchInfo, dtype: str, seq_len: int, batch: int = 1, reserve: int = 0
) -> MemoryEstimate:
    if seq_len <= 0 or batch <= 0:
        raise ValueError("seq_len and batch must be positive")
    b = DTYPE_BYTES[dtype]
    weights = arch.n_params * b
    kv_cache = 2 * arch.n_layers * arch.n_kv_heads * arch.head_dim * seq_len * batch * b
    attention = batch * arch.n_heads * seq_len * seq_len * (4 + 2 * b)
    mlp = batch * seq_len * arch.intermediate * b * 3
    hidden = batch * seq_len * arch.hidden * b * 4
    logits = batch * seq_len * arch.vocab * (4 + b)
    return MemoryEstimate(
        weights=weights,
        kv_cache=kv_cache,
        activations=attention + mlp + hidden + logits,
        dtype=dtype,
        seq_len=seq_len,
        batch=batch,
        reserve=reserve,
    )


def check_fits(est: MemoryEstimate, info: DeviceInfo, safety_margin: float) -> None:
    """Raise InsufficientMemoryError if the estimate exceeds the usable budget."""
    if not 0 < safety_margin <= 1:
        raise ValueError("safety_margin must be in (0, 1]")
    usable = info.budget_bytes * safety_margin
    if est.total > usable:
        raise InsufficientMemoryError(
            f"refusing to start: estimated {est.total / GIB:.2f} GiB exceeds the usable "
            f"{usable / GIB:.2f} GiB on {info.name}; use a smaller model, a shorter seq_len "
            "or batch, or a larger device"
        )
