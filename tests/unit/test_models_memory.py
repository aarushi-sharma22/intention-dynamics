from __future__ import annotations

import pytest

from intention.models.hardware import DeviceInfo, bf16_supported
from intention.models.memory import (
    GIB,
    ArchInfo,
    InsufficientMemoryError,
    check_fits,
    estimate,
)

ARCH = ArchInfo(
    n_params=1_000_000,
    n_layers=4,
    hidden=64,
    n_heads=8,
    n_kv_heads=2,
    head_dim=8,
    intermediate=256,
    vocab=1000,
)


def _device(budget_bytes: int, name: str = "small mock device") -> DeviceInfo:
    return DeviceInfo("cpu", name, budget_bytes, "mocked for the test", bf16_ok=True)


def test_estimate_matches_the_documented_formula() -> None:
    est = estimate(ARCH, "bfloat16", seq_len=10, batch=2)
    b = 2
    assert est.weights == 1_000_000 * b
    assert est.kv_cache == 2 * 4 * 2 * 8 * 10 * 2 * b
    attention = 2 * 8 * 10 * 10 * (4 + 2 * b)
    mlp = 2 * 10 * 256 * b * 3
    hidden = 2 * 10 * 64 * b * 4
    logits = 2 * 10 * 1000 * (4 + b)
    assert est.activations == attention + mlp + hidden + logits
    assert est.total == est.weights + est.kv_cache + est.activations


def test_runtime_reserve_is_added_to_the_total() -> None:
    plain = estimate(ARCH, "bfloat16", 10)
    reserved = estimate(ARCH, "bfloat16", 10, reserve=GIB)
    assert plain.reserve == 0
    assert reserved.total == plain.total + GIB
    assert "runtime reserve 1.00 GiB" in reserved.describe(_device(4 * GIB), 0.9)


def test_fp32_doubles_the_weights() -> None:
    assert estimate(ARCH, "float32", 10).weights == 2 * estimate(ARCH, "bfloat16", 10).weights


def test_kv_cache_scales_linearly_with_sequence_length() -> None:
    assert estimate(ARCH, "bfloat16", 20).kv_cache == 2 * estimate(ARCH, "bfloat16", 10).kv_cache


def test_refuses_on_a_small_mocked_device() -> None:
    est = estimate(ARCH, "bfloat16", 10)
    with pytest.raises(InsufficientMemoryError, match="refusing to start"):
        check_fits(est, _device(budget_bytes=1_000), safety_margin=0.9)


def test_fits_on_a_large_mocked_device_and_reports_the_verdict() -> None:
    est = estimate(ARCH, "bfloat16", 10)
    info = _device(budget_bytes=4 * GIB)
    check_fits(est, info, safety_margin=0.9)  # does not raise
    assert "fits" in est.describe(info, 0.9)
    assert "GiB" in est.describe(info, 0.9)


def test_safety_margin_is_applied() -> None:
    est = estimate(ARCH, "bfloat16", 10)
    info = _device(budget_bytes=int(est.total / 0.95))  # fits at 100%, not at 90%
    check_fits(est, info, safety_margin=1.0)
    with pytest.raises(InsufficientMemoryError):
        check_fits(est, info, safety_margin=0.9)


@pytest.mark.parametrize("margin", [0.0, -0.1, 1.5])
def test_invalid_safety_margin_is_rejected(margin: float) -> None:
    with pytest.raises(ValueError, match="safety_margin"):
        check_fits(estimate(ARCH, "bfloat16", 10), _device(GIB), margin)


@pytest.mark.parametrize(("capability", "ok"), [((7, 5), False), ((8, 0), True), ((9, 0), True)])
def test_cuda_bf16_needs_ampere_or_newer(capability: tuple[int, int], ok: bool) -> None:
    # A T4 is (7, 5): torch reports emulated bf16 as supported, the pilot must not use it.
    assert bf16_supported("cuda", capability) is ok


def test_mps_and_cpu_run_bf16() -> None:
    assert bf16_supported("mps", None)
    assert bf16_supported("cpu", None)
