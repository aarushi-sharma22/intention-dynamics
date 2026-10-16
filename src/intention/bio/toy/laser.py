"""The fake laser trace and rule C6 applied to it (Stage 1 brief, section 2.5, D-84, D-85).

A step holds ``step_peak_mw`` from onset to the end of full power, then falls linearly to
zero over the ramp. A sinusoid is a raised cosine, peak (1 - cos(2 pi f (t - onset))) / 2
at ``sinusoid_hz`` from onset, whose amplitude falls linearly to zero over the ramp. Each
sample gains Gaussian noise whose standard deviation grows with the power,
sigma(t) = sigma0 + kappa P(t), where P is the noiseless power (D-87). The trace is sampled at
``sample_rate_hz`` from sample onset to ``trace_end_s``.

The protocol gives the true values: the onset, the end of full power, light off, the peak,
and the number of rises, which for a sinusoid is the number of cycles whose noiseless
crest reaches the edge share of the peak and for a step is one. Rule C6 runs on the trace
with any thresholds, and each error is the measured value minus the true one.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from itertools import product
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio import laser_rule
from intention.bio.toy.config import ToyConfig, repo_path
from intention.bio.toy.simulate import Light

Array = npt.NDArray[np.float64]
KINDS = ("step", "sinusoid")
MEASURES = ("onset_s", "full_end_s", "off_s", "peak_mw", "rises")


@dataclass(frozen=True)
class Noise:
    """Laser noise that grows with power: a standard deviation of sigma0_mw + kappa P(t)
    mW on a sample whose noiseless power is P(t) mW."""

    sigma0_mw: float
    kappa: float

    def sd(self, power: Array) -> Array:
        return self.sigma0_mw + self.kappa * power


def noise_models(config: ToyConfig) -> tuple[Noise, Noise]:
    """(default, stress) noise from the Li laser-noise lookup (D-85, D-87).

    sigma0 is Li's median standard deviation before light onset. kappa is derived as
    kappa = (plateau - sigma0) / step_peak_mw, so the noise on a constant-light plateau at
    the step's peak equals ``plateau``: Li's plateau median for the default, and its
    plateau 95th percentile for the stress level of the threshold sweep.
    """
    data = json.loads(repo_path(config.laser.noise_json).read_text(encoding="utf-8"))
    sigma0 = float(data["toy_default_noise_mw"])
    peak = config.laser.step_peak_mw
    median = float(data["plateau_sd_mw"]["p50"])
    stress = float(data["toy_sweep_noise_mw"])
    return Noise(sigma0, (median - sigma0) / peak), Noise(sigma0, (stress - sigma0) / peak)


def peak_of(kind: str, config: ToyConfig) -> float:
    return config.laser.step_peak_mw if kind == "step" else config.laser.sinusoid_peak_mw


def clean_trace(kind: str, light: Light, config: ToyConfig) -> tuple[Array, Array]:
    """The noiseless trace: sample times from sample onset, and power in mW."""
    if kind not in KINDS:
        raise ValueError(f"unknown trace kind {kind!r}")
    t = np.arange(0.0, config.laser.trace_end_s, 1.0 / config.laser.sample_rate_hz)
    envelope = light.profile(t)
    if kind == "step":
        return t, peak_of(kind, config) * envelope
    phase = 2 * np.pi * config.laser.sinusoid_hz * (t - light.onset_s)
    cosine = (1 - np.cos(phase)) / 2
    return t, peak_of(kind, config) * envelope * cosine


def fake_trace(
    kind: str, light: Light, config: ToyConfig, noise: Noise, rng: np.random.Generator
) -> tuple[Array, Array]:
    t, p = clean_trace(kind, light, config)
    return t, p + rng.standard_normal(t.size) * noise.sd(p)


def true_values(kind: str, light: Light, config: ToyConfig, edge: float) -> dict[str, float]:
    """The protocol's values. The true rise count is rule C6's count on the noiseless trace
    with no wait below the line, which counts each cycle that reaches the edge."""
    rises = 1.0
    if kind == "sinusoid":
        t, p = clean_trace(kind, light, config)
        exact = laser_rule.Thresholds(edge=edge, full=0.9, floor_mw=0.0, min_dip_s=0.0)
        rises = float(laser_rule.derive_light(t, p, exact)[4])
    return {
        "onset_s": light.onset_s,
        "full_end_s": light.full_end_s,
        "off_s": light.off_s,
        "peak_mw": peak_of(kind, config),
        "rises": rises,
    }


def measure(t: Array, p: Array, thresholds: laser_rule.Thresholds) -> dict[str, float] | str:
    """Rule C6's values for one trace, or its reason code when it finds no whole light."""
    light = laser_rule.derive_light(t, p, thresholds)
    if isinstance(light, str):
        return light
    onset, full, ramp, peak, rises, _ = light
    if not np.isfinite(full):
        return "trace_ends_before_off"
    return {
        "onset_s": onset,
        "full_end_s": onset + full,
        "off_s": onset + full + ramp,
        "peak_mw": peak,
        "rises": rises,
    }


def threshold_grid(config: ToyConfig) -> list[laser_rule.Thresholds]:
    s = config.laser.sweep
    return [
        laser_rule.Thresholds(edge=e, full=f, floor_mw=fl, min_dip_s=d)
        for e, f, fl, d in product(s.edge, s.full, s.floor_mw, s.min_dip_s)
    ]


def sweep(
    config: ToyConfig,
    light: Light,
    *,
    noise: Noise,
    traces: int,
    seed: int,
    grid: list[laser_rule.Thresholds] | None = None,
) -> list[dict[str, Any]]:
    """For each kind and each set of thresholds, the errors of rule C6 on ``traces`` noisy
    traces: per measure, the median and the largest absolute error, and the count of traces
    where the rule found no whole light. The same noisy traces serve every threshold."""
    rows = []
    for kind in KINDS:
        rng = np.random.default_rng([seed, KINDS.index(kind)])
        noisy = [fake_trace(kind, light, config, noise, rng) for _ in range(traces)]
        for th in grid or threshold_grid(config):
            truth = true_values(kind, light, config, th.edge)
            errors: dict[str, list[float]] = {m: [] for m in MEASURES}
            failed = 0
            for t, p in noisy:
                got = measure(t, p, th)
                if isinstance(got, str):
                    failed += 1
                    continue
                for m in MEASURES:
                    errors[m].append(got[m] - truth[m])
            row: dict[str, Any] = {
                "kind": kind,
                "sigma0_mw": noise.sigma0_mw,
                "kappa": noise.kappa,
                **vars(replace(th)),
            }
            row["no_whole_light"] = failed
            for m in MEASURES:
                e = np.abs(np.asarray(errors[m]))
                row[f"{m}_median_abs_error"] = float(np.median(e)) if e.size else float("nan")
                row[f"{m}_max_abs_error"] = float(e.max()) if e.size else float("nan")
            rows.append(row)
    return rows


def measured_lights(
    kind: str, light: Light, config: ToyConfig, noise: Noise, seeds: list[int]
) -> list[dict[str, float] | str]:
    """Rule C6's reading, with its default thresholds, of one fake trace per seed: one per
    silenced trial in a toy session."""
    out: list[dict[str, float] | str] = []
    for seed in seeds:
        t, p = fake_trace(kind, light, config, noise, np.random.default_rng(seed))
        out.append(measure(t, p, laser_rule.DEFAULTS))
    return out
