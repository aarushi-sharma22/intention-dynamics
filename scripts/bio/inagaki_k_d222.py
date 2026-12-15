"""The pull k that Inagaki 2019's recovery after the light gives, from D-222's record alone.

    uv run python scripts/bio/inagaki_k_d222.py

Aarushi's question before D-441, item 3. The manipulation is a partial silencing of both sides, not
a push. The deficit is the share of the undisturbed separation that is missing, the two instructed
sides summed. Near a stable point it decays as exp(-k t). No recording is opened. The record holds
each deficit's interval over sessions and not its draws, so the draws here are normal and
independent, and the interval on k is approximate.
"""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "reports/bio/runs/inagaki_reproduction_d222.json.gz"
OUT = ROOT / "reports/bio/forward/inagaki_k_d222.json"
WAIT, RAMP_END, HALF = 2.0, 1.0, 0.05  # s into the delay, and half of a 100 ms window
SPAN = (WAIT - HALF) - RAMP_END  # from the window centred on light off to the one ending at the go
DRAWS = 20000


def two_option(a: np.ndarray, b: np.ndarray, t: float) -> np.ndarray:
    """k under f = (k/2)(x - x^3), from the share of the separation left at the two times."""
    x, y = 1 - a, 1 - b
    return np.asarray(2 / t * np.log((y / np.sqrt(1 - y**2)) / (x / np.sqrt(1 - x**2))))


def main() -> None:
    d = json.loads(gzip.decompress(RECORD.read_bytes()))
    rng = np.random.default_rng(0)
    t, c = np.array(d["times_s"]), {k: np.array(v) for k, v in d["curves"].items()}
    gap = c["unperturbed, instructed right"] - c["unperturbed, instructed left"]
    out: dict[str, object] = {"span_s": SPAN, "powers": {}}
    both = []
    for mw in ("0.2", "0.3"):
        point, draws = [], []
        for when in ("light off", "go cue"):
            v, z = 0.0, np.zeros(DRAWS)
            for side in ("right", "left"):
                e = d["push"][when][f"{mw} mW, instructed {side}"]
                v += e["value"]
                z += rng.normal(e["value"], (e["interval"][1] - e["interval"][0]) / 3.92, DRAWS)
            point.append(v)
            draws.append(z)
        ok = (draws[0] > 0) & (draws[0] < 1) & (draws[1] > 0) & (draws[1] < 1)
        with np.errstate(invalid="ignore"):
            line = np.log(draws[0] / np.where(ok, draws[1], 1)) / SPAN
        both.append(np.where(ok, line, np.nan))
        # the whole grand-mean curve from light off to the go cue, with and without a residue
        sep = c[f"{mw} mW, instructed right"] - c[f"{mw} mW, instructed left"]
        use = (t >= -WAIT + RAMP_END - 1e-9) & (t <= -HALF + 1e-9)
        x, y = t[use] - t[use][0], (1 - sep / gap)[use]
        zero = least_squares(lambda p, x=x, y=y: p[0] * np.exp(-p[1] * x) - y, [0.5, 1.0])
        free = least_squares(
            lambda p, x=x, y=y: p[2] + p[0] * np.exp(-p[1] * x) - y, [0.3, 2.0, 0.2]
        )
        full = {g: v["full power ends"]["value"] for g, v in d["table"].items()}
        start = 1 - (full[f"{mw} mW, instructed right"] - full[f"{mw} mW, instructed left"]) / (
            full["unperturbed, instructed right"] - full["unperturbed, instructed left"]
        )
        rec = d["recovery_sessions"][mw]["mean_s"]
        row = {
            "deficit_light_off": point[0], "deficit_go_cue": point[1],
            "k_line": float(np.log(point[0] / point[1]) / SPAN),
            "k_line_ci": np.nanpercentile(both[-1], [2.5, 97.5]).tolist(),
            "draws_used": float(ok.mean()),
            "k_two_option": float(two_option(np.array(point[0]), np.array(point[1]), SPAN)),
            "curve_k_to_zero": float(zero.x[1]), "curve_k_to_residue": float(free.x[1]),
            "curve_residue": float(free.x[2]),
            "deficit_full_power_end": float(start), "time_to_80_percent_s": rec,
            "k_from_time_to_80_percent": float(np.log(start / 0.2) / rec),
        }  # fmt: skip
        out["powers"][mw] = row  # type: ignore[index]
        print(mw, json.dumps(row, indent=1))
    ks = np.array([r["k_line"] for r in out["powers"].values()])  # type: ignore[attr-defined]
    pooled = np.mean(both, axis=0)
    out["k"], out["k_ci"] = float(ks.mean()), np.nanpercentile(pooled, [2.5, 97.5]).tolist()
    out["kT"], out["kT_ci"] = out["k"] * WAIT, [v * WAIT for v in out["k_ci"]]  # type: ignore
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("k", out["k"], out["k_ci"], "kT", out["kT"], out["kT_ci"])


if __name__ == "__main__":
    main()
