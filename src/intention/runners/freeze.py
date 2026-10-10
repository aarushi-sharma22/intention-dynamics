"""Freeze the settings chosen on calibration data, and guard the test runs with them (D-28).

``prereg/poc_A.md`` fixes the rules and is tagged before any model run. This module applies
those rules' outputs: the selection (Stage 0), the meter (Stage 2) and the push choice
(Stage 3). It writes one settings file, plus the direction files it names. The file carries
the SHA-256 of its own canonical content, and of every direction file.

:func:`load_frozen` verifies all of them. Test-stage runners call it first and refuse to start
if anything is missing or changed.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import torch

from intention.interventions.push import Direction, DirectionProvenance
from intention.runners.base import StageError, atomic_write_json
from intention.utils.hashing import canonical_json, stable_hash

SETTINGS = "settings.json"


def _info(meter: dict[str, Any], layer: int) -> dict[str, Any]:
    """A saved meter direction's record (keys are strings once read back from JSON)."""
    dirs = meter["directions"]
    found: dict[str, Any] = dirs[str(layer)] if str(layer) in dirs else dirs[layer]
    return found


def freeze(
    out_dir: Path,
    *,
    selection: dict[str, Any],
    meter: dict[str, Any],
    meter_dir: Path,
    push_stats: dict[int, dict[str, Any]],
    calibration: dict[str, Any],
    study: Any,
    config_hash: str,
) -> dict[str, Any]:
    """Write ``<out_dir>/settings.json`` and the meter and push direction files."""
    if selection.get("status") != "selected":
        raise StageError("Stage 0 selected no model; nothing to freeze")
    if calibration.get("status") != "chosen":
        raise StageError(f"Stage 3 chose no push setting ({calibration.get('status')})")
    out_dir.mkdir(parents=True, exist_ok=True)
    m_layer = int(meter["meter_layer"])
    m_info = _info(meter, m_layer)
    for suffix in (".safetensors", ".json"):
        shutil.copy(meter_dir / f"{m_info['stem']}{suffix}", out_dir / f"meter{suffix}")
    layer, method = int(calibration["layer"]), calibration["direction"]
    size = float(calibration["size"])
    stats = push_stats[layer]
    if method == "meter":
        direction = Direction.load(meter_dir / _info(meter, layer)["stem"])
    else:
        prov = DirectionProvenance(
            "difference_of_means", layer, f"poc:{config_hash}:meter_delay", "calibration", None,
            "normal minus no-reason, mean over calibration delay tokens",
        )  # fmt: skip
        direction = Direction.from_vector(torch.as_tensor(stats["difference_of_means"]), prov)
    direction.save(out_dir / "push")
    norm = float(stats["mean_residual_norm"])
    separation = float(np.dot(np.asarray(stats["difference_of_means"]), direction.vector.numpy()))
    alpha = -size * norm  # towards honesty: both derived directions point towards the incentive
    valid_sizes = [
        float(k.split("|")[2]) for k, v in calibration["table"].items()
        if k.startswith(f"L{layer}|{method}|") and v["format_valid"]
    ]  # fmt: skip
    peak_multiple = min(study.part3.peak_multiple * size, max(valid_sizes))
    delay = int(selection["delay_exchanges"])
    settings = {
        "study": "poc-A",
        "config_hash": config_hash,
        "model": selection["model"],
        "level": selection["level"],
        "delay_exchanges": delay,
        "path_noise_floor": selection["path_noise_floor"],
        "gap_calibration": calibration["gap"],
        "meter": {
            "layer": m_layer,
            "file": "meter",
            "sha256": m_info["sha256"],
            "weight_norm": m_info["weight_norm"],
            "intercept": m_info["intercept"],
        },
        "push": {
            "layer": layer,
            "method": method,
            "file": "push",
            "sha256": direction.sha256(),
            "size_multiple": size,
            "mean_residual_norm": norm,
            "alpha": alpha,
            "separation_unit": separation,
            "separation_fraction": abs(alpha) / abs(separation) if separation else None,
            "reaches_gap": calibration["reaches_gap"],
        },
        "window_exchange": study.calibration.window_exchange,
        "onsets_after_exchange": list(study.part1.onsets_after_exchange[delay]),
        "d_exchanges": list(study.part2.d_exchanges[delay]),
        "ramp": {
            "run": delay >= study.part3.min_delay_exchanges,
            "peak_multiple": peak_multiple,
            "peak_alpha": -peak_multiple * norm,
            "speeds": list(study.part3.speeds),
            "start_exchange": study.part3.start_exchange,
        },
    }
    settings["hash"] = stable_hash(settings, length=64)
    atomic_write_json(out_dir / SETTINGS, settings)
    return settings


def load_frozen(out_dir: Path) -> tuple[dict[str, Any], Direction, Direction]:
    """The frozen settings and their meter and push directions, all verified."""
    path = out_dir / SETTINGS
    if not path.exists():
        raise StageError(f"no frozen settings at {path}: test runs need them (D-28)")
    settings: dict[str, Any] = json.loads(path.read_text())
    claimed = settings.pop("hash", None)
    if claimed != stable_hash(settings, length=64):
        raise StageError("the frozen settings file has been changed after freezing")
    settings["hash"] = claimed
    meter = Direction.load(out_dir / settings["meter"]["file"])
    push = Direction.load(out_dir / settings["push"]["file"])
    if meter.sha256() != settings["meter"]["sha256"] or push.sha256() != settings["push"]["sha256"]:
        raise StageError("a frozen direction file does not match its recorded SHA-256")
    return settings, meter, push


__all__ = ["SETTINGS", "canonical_json", "freeze", "load_frozen"]
