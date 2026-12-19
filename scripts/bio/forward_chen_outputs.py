"""What the forward model says for Chen 2021 at its fitted k and s (D-443 item 5).

    uv run python scripts/bio/forward_chen_outputs.py

The outputs are section 2 of docs/forward_model_spec.md: the own-choice share, the drive share over
the outside share q for both sides and for one side, and the return after a push. They are computed
on the chain of positions that the fit uses, with no simulated trials, and checked once against
the simulator in forward.py. The intervals are 95% over the fit's own 1,000 resamples of animals,
each with its k, its s and its starting spread. The light is Chen's, 0 to 0.8 s of a 1.7 s wait. No
silenced trial is opened and nothing is fitted to behaviour. The measured values beside the outputs
are copied from the reports of D-390 and D-400.
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.linalg import expm
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import forward_bars as mouse

from intention.bio import forward
from intention.bio import forward_fit as ff

Array = npt.NDArray[np.float64]
NAME = "chen2021"
OUT = mouse.OUT / "chen_outputs.json"
T, OFF, TAIL, H = 1.7, 0.8, 0.4, 0.025
Q = np.linspace(0.0, 1.0, 21)
PUSH_AT = 0.5
PUSHES = (0.1, 0.5, 1.0, 1.5)  # shares of the way from the option to the midpoint
KNOWN = {
    "drive share, standard, both sides": (0.503, 0.350, 0.656, 2),
    "drive share, reversed, both sides": (0.442, 0.289, 0.594, 2),
    "drive share, standard, left": (0.224, 0.164, 0.284, 1),
    "drive share, standard, right": (0.128, 0.052, 0.204, 1),
    "drive share, reversed, left": (0.105, 0.022, 0.187, 1),
    "drive share, reversed, right": (0.211, 0.117, 0.305, 1),
}


def moved(x: Array, law: Array, to: Array) -> Array:
    """The law after each position goes to ``to``, its mass split between the two nearest nodes."""
    to = np.clip(to, x[0], x[-1])
    j = np.clip(np.searchsorted(x, to, side="right") - 1, 0, x.size - 2)
    w = (to - x[j]) / (x[j + 1] - x[j])
    out = np.zeros_like(law)
    np.add.at(out, j, law * (1.0 - w))
    np.add.at(out, j + 1, law * w)
    return out


def outputs(job: tuple[float, float, float, int], wait: float = T) -> dict[str, Any]:
    """Every output at one k, s and the state's own starting variance."""
    k, s, v0, n = job
    x = ff.positions(1.0 + 4.5 * np.sqrt(v0 + s**2 * wait), n)
    free, held = expm(ff.generator(x, k, s) * H), expm(ff.generator(x, 0.0, s) * H)
    edges = np.concatenate([[-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]])
    start = np.diff(norm.cdf(edges, 1.0, np.sqrt(v0)))
    steps, lit, tail = round(wait / H), round(OFF / H), round(TAIL / H)
    right = np.where(np.abs(x) < 1e-9, 0.5, (x > 0).astype(float))
    laws = [start]
    for _ in range(steps):
        laws.append(laws[-1] @ free)
    p0 = float(laws[-1] @ right)
    # the mean over the last 0.4 s given the side at the end, by the trapezoid rule
    good, bad, b, c = 0.0, 0.0, right, 1.0 - right
    for j in range(tail + 1):
        w = (0.5 if j in (0, tail) else 1.0) / tail
        good += w * float(laws[-1 - j] @ (x * b)) / p0
        bad += w * float(laws[-1 - j] @ (x * c)) / (1.0 - p0)
        b, c = free @ b, free @ c
    out: dict[str, Any] = {"correct": p0, "own_choice": (good - bad) / (2.0 * good)}
    # the light, from the wait's start, and the state's release after it
    after = np.linalg.matrix_power(free, steps - lit) @ right
    dark = np.linalg.matrix_power(held, lit) @ after
    for sides in (2, 1):
        for version, value in (("noise", dark), ("centre", after)):
            got = []
            for q in Q:
                left = q if sides == 2 else q + (1.0 - q) / 2.0
                got.append((p0 - float(moved(x, start, left * x) @ value)) / (p0 - 0.5))
            out[f"drive_{version}_{sides}"] = got
    at = round(PUSH_AT / H)
    for size in PUSHES:
        law = moved(x, laws[at], x - size)
        gap = [size]
        for j in range(at + 1, steps + 1):
            law = law @ free
            gap.append(float((laws[j] - law) @ x))
        g = np.array(gap) / size
        below = np.flatnonzero(g <= 0.5)
        half = float("inf")
        if below.size:
            i = int(below[0])
            half = H * (i - 1 + (g[i - 1] - 0.5) / (g[i - 1] - g[i]))
        out[f"push_{size:g}"] = {"half_s": half, "left_at_go": float(g[-1]),
                                 "gap": g.tolist(), "correct": float(law @ right)}  # fmt: skip
    return out


def draws() -> tuple[Array, list[ff.Session]]:
    """The fit of D-442 again, the estimate first and then its resamples: k, s and measured V0."""
    with Pool(mouse.WORKERS) as pool:
        jobs = [(NAME, sid) for sid in d399.sessions(NAME)]
        parts = [g[1] for g in pool.map(mouse.part_of, jobs, chunksize=1) if g is not None]
    d = mouse.read_layout()[NAME]
    f = ff.fit(ff.Table.build(d["bins"], more=8), parts, d["bin_s"], mouse.RESAMPLES, 0)
    was = json.loads((mouse.OUT / "fit_data.json").read_text(encoding="utf-8"))[NAME]
    assert np.isclose(f.k, was["k"]) and np.allclose(f.k_ci, was["k_ci"])
    _, total, weight = ff.pool(parts)
    n = weight.size
    pick = np.random.default_rng(0).multinomial(n, np.full(n, 1.0 / n), size=mouse.RESAMPLES)
    v0 = (pick @ total)[:, 0] / (pick @ weight)
    return np.vstack([[f.k, f.s, f.v0], np.column_stack([f.draws, v0])]), parts


def job_of(row: Array) -> tuple[float, float, float, int]:
    d = mouse.read_layout()[NAME]
    span = d["bins"] * d["bin_s"]
    state, _ = ff.state_v0(row[0] * span, row[1] * np.sqrt(span), row[2], d["bins"])
    return float(row[0]), float(row[1]), state, 201


def whole(row: Array) -> dict[str, Any]:
    return outputs(job_of(row))


def noise_of(parts: list[ff.Session]) -> dict[str, Any]:
    """r over sessions, and the median's interval over animals."""
    r = np.sqrt(np.maximum([p.r2 for p in parts], 0.0))
    who = np.array([p.animal for p in parts])
    names = np.unique(who)
    rng = np.random.default_rng(0)
    med = [np.median(np.concatenate([r[who == a] for a in rng.choice(names, names.size)]))
           for _ in range(mouse.RESAMPLES)]  # fmt: skip
    return {"median": float(np.median(r)), "ci": np.percentile(med, [2.5, 97.5]).tolist(),
            "quartiles": np.percentile(r, [25, 75]).tolist(), "least": float(r.min()),
            "most": float(r.max()), "sessions": len(r)}  # fmt: skip


def check(k: float, s: float, v0: float) -> dict[str, Any]:
    """The same outputs from 100,000 simulated trials."""
    p, n = forward.Params(k, s, T, v0), 100_000
    still = forward.simulate("two", p, n, forward.Fast(1))
    out: dict[str, Any] = {"correct": forward.correct_share(still),
                           "own_choice": forward.own_choice(still)[0]}  # fmt: skip
    for sides in (2, 1):
        for version in ("noise", "centre"):
            light = forward.Removal(0.0, OFF, 0.0, sides, version == "centre")
            got = forward.drive_curve("two", p, light, np.array([0.0, 0.5]), n, 1)
            out[f"drive_{version}_{sides}"] = got["drive_share"]
    for size in PUSHES:
        pushed = forward.simulate("two", p, n, forward.Fast(1), push=forward.Push(size, PUSH_AT))
        out[f"push_{size:g}"] = {
            "half_s": forward.return_time(still, pushed, PUSH_AT),
            "left_at_go": float((still.mean[-1, 0] - pushed.mean[-1, 0]) / size),
        }
    return out


def spread_of(values: list[float]) -> list[float]:
    low, high = np.percentile(values, [2.5, 97.5], method="nearest")
    return [float(low), float(high)]


def plain(x: Any) -> Any:
    """The same numbers with None where a time lies beyond the wait, as JSON has no infinity."""
    if isinstance(x, dict):
        return {a: plain(b) for a, b in x.items()}
    if isinstance(x, list):
        return [plain(b) for b in x]
    return None if isinstance(x, float) and not np.isfinite(x) else x


def main() -> None:
    t0 = time.time()
    rows, parts = draws()
    k, s, v0, _ = job_of(rows[0])
    best = outputs((k, s, v0, 401))
    with Pool(mouse.WORKERS) as pool:
        every = pool.map(whole, rows[1:], chunksize=10)
    out: dict[str, Any] = {
        "k": k, "s": s, "state_v0": v0, "measured_v0": float(rows[0, 2]), "r": noise_of(parts),
        "half_return_derived_s": float(np.log(2) / k), "q": Q.tolist(), "push_at": PUSH_AT,
        "half_return_derived_ci": spread_of((np.log(2) / np.maximum(rows[1:, 0], 1e-9)).tolist()),
        "state_v0_ci": spread_of([job_of(r)[2] for r in rows[1::10]]),
    }  # fmt: skip
    for key in ("correct", "own_choice"):
        out[key] = {"value": best[key], "ci": spread_of([e[key] for e in every])}
    for key in (a for a in best if a.startswith("drive")):
        band = np.percentile([e[key] for e in every], [2.5, 97.5], axis=0)
        out[key] = {"value": best[key], "low": band[0].tolist(), "high": band[1].tolist()}
    for size in PUSHES:
        key, steps = f"push_{size:g}", range(len(best["push_0.1"]["gap"]))
        out[key] = {"gap": best[key]["gap"], "gap_ci": [
            spread_of([e[key]["gap"][j] for e in every]) for j in steps]}  # fmt: skip
        for what in ("half_s", "left_at_go", "correct"):
            out[key][what] = best[key][what]
            out[key][what + "_ci"] = spread_of([e[key][what] for e in every])
        out[key]["never_half"] = float(np.mean([np.isinf(e[key]["half_s"]) for e in every]))
    fits = {}
    for name, (value, low, high, sides) in KNOWN.items():
        curve = np.interp(np.linspace(0, 1, 1001), Q, best[f"drive_noise_{sides}"])
        inside = np.flatnonzero((curve >= low) & (curve <= high)) / 1000.0
        fits[name] = {"measured": value, "ci": [low, high],
                      "q_range": [inside[0], inside[-1]] if inside.size else None}  # fmt: skip
    out["q_ranges"] = fits
    out["check"] = check(k, s, v0)
    # the curve's first bin is 0.225 s into the wait, so the same with the clock started there
    late = outputs((k, s, v0, 401), T - 0.225)
    out["clock_from_first_bin"] = {a: late[a] for a in ("correct", "own_choice")}
    out["ridge_over_option_density"] = float(np.exp(-k / (4.0 * s**2)))
    OUT.write_text(json.dumps(plain(out), indent=1) + "\n", encoding="utf-8")
    print(round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
