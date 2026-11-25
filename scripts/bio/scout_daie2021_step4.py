"""D-265, step 4 of the Daie 2021 scout on the deposit: the plan axis and its blur (4a), where
the pushes land (4b) and their return (4c), as the approved spec sets them
(`docs/bio/2026-11-25_d265_daie2021_scout_spec.md`). Positions only: no trial is chosen by its
outcome and no position is set against one.

Per session, sessions 15 and 57 left out: the axis from half of each instructed side's control
trials, every outcome, seeded by the session's number, over the delay's last 600 ms and over the
cells more than 30 µm from every target, scaled so the training trials' last 100 ms sit at minus
and plus one. The held-out control trials give the single-frame read and the half-gap time. Each
group's direction is fixed by the spec's threshold, its photostimulated trials read from the first
clean frame, the first starting 0.2 s or more after the pulse ends, as a share of the gap under
D-260's rule against the held-out control means at the same frame.

Writes reports/bio/daie2021_scout/step4.json.

    uv run python -I scripts/bio/scout_daie2021_step4.py DATA_FILE
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import scout_daie2021 as inv

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "daie2021_scout"
LEFT_OUT = {15: "its epochs leave no delay", 57: "it records no stimulation times"}
AXIS_S, ENDS_S, CLEAN_S, NEAR_UM, TARGET_UM, CLEAR = 0.6, 0.1, 0.2, 30.0, 10.0, 0.75
BAND = (0.25, 0.75)
GRID = np.round(np.arange(-1.2, 3.101, 0.05), 3)  # seconds from the delay's start
RESAMPLES = 1000


def seed(*parts: object) -> int:
    return int(
        hashlib.sha256("/".join(["daie2021", *map(str, parts)]).encode()).hexdigest()[:16], 16
    )


def split(n: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    idx = rng.permutation(n)
    return np.sort(idx[: n // 2]), np.sort(idx[n // 2 :])


def share(stim: np.ndarray, own: np.ndarray, other: np.ndarray) -> np.ndarray:
    """D-260's share of the gap per frame, 0 at the own side's control mean, 1 at the other's."""
    return np.asarray((stim - own) / (other - own), dtype=float)


def session(f: h5py.File, i: int) -> dict[str, Any]:  # noqa: PLR0915  # one session's steps in order
    d = f["data"]

    def get(k: str) -> Any:
        return inv.mat(f, d[k][i, 0])

    number = i + 1
    R, L, dist, ep = get("R"), get("L"), get("distance"), get("epochs")  # noqa: N806
    dt = float(np.ravel(get("dt_si"))[0])
    ti = R[0].shape[0]
    t = np.arange(ti) * dt
    d0, cue = float(np.ravel(ep["sample"])[-1]), float(np.ravel(ep["cue"])[0])
    near = np.min(np.stack([np.ravel(x) for x in dist]), axis=0) < NEAR_UM
    kept = ~near
    rng = np.random.default_rng(seed(number, "axis"))
    tr_r, ho_r = split(R[0].shape[2], rng)
    tr_l, ho_l = split(L[0].shape[2], rng)
    w600 = (t >= cue - AXIS_S - 1e-9) & (t < cue - 1e-9)
    w100 = (t >= cue - ENDS_S - 1e-9) & (t < cue - 1e-9)
    xr, xl = R[0][:, kept, :], L[0][:, kept, :]
    direction = xr[w600][:, :, tr_r].mean(axis=(0, 2)) - xl[w600][:, :, tr_l].mean(axis=(0, 2))
    direction = direction / np.linalg.norm(direction)

    def raw(x: np.ndarray) -> np.ndarray:  # frames by trials
        return np.asarray(np.einsum("tnk,n->tk", x[:, kept, :], direction), dtype=float)

    a_r = raw(R[0][:, :, tr_r])[w100].mean()
    a_l = raw(L[0][:, :, tr_l])[w100].mean()

    def pos(x: np.ndarray) -> np.ndarray:
        return np.asarray(2 * (raw(x) - (a_r + a_l) / 2) / (a_r - a_l), dtype=float)

    zr, zl = pos(R[0][:, :, ho_r]), pos(L[0][:, :, ho_l])
    read = (np.sum(zr > 0, axis=1) + np.sum(zl < 0, axis=1)) / (zr.shape[1] + zl.shape[1])
    mr, ml = zr.mean(axis=1), zl.mean(axis=1)
    gap = mr - ml
    final = gap[w100].mean()
    rel = t - d0
    up = np.flatnonzero((gap >= final / 2) & (t >= float(np.ravel(ep["sample"])[0])))
    half = float(rel[up[0]]) if up.size else None
    in_delay = (t >= d0) & (t < cue)
    curve = np.interp(
        GRID, rel[in_delay | (t < d0)], read[in_delay | (t < d0)], left=np.nan, right=np.nan
    )
    curve[rel[in_delay][-1] < GRID] = np.nan
    sr, sl = zr.std(axis=1, ddof=1), zl.std(axis=1, ddof=1)
    # each cell's selectivity over the delay on every control trial, by instruction alone
    xd_r, xd_l = R[0][in_delay], L[0][in_delay]
    sel = (xd_r.mean(axis=(0, 2)) - xd_l.mean(axis=(0, 2))) / (
        np.concatenate([xd_r, xd_l], axis=2).std(axis=(0, 2)) + 1e-9
    )
    stim = ep["stim"]
    groups = []
    for g in range(len(R) - 1):
        if not (R[g + 1].size and L[g + 1].size):
            continue
        s1 = float(np.ravel(stim[g])[1])
        onset = float(np.ravel(stim[g])[0]) - d0
        k0 = int(np.flatnonzero(t >= s1 + CLEAN_S - 1e-9)[0])
        frames = np.arange(k0, int(np.flatnonzero(t < cue - 1e-9)[-1]) + 1)
        targets = np.ravel(dist[g]) < TARGET_UM
        signs = np.sign(sel[targets])
        right_share = float(np.mean(signs > 0)) if targets.any() else 0.0
        cls = "right" if right_share >= CLEAR else "left" if right_share <= 1 - CLEAR else "mixed"
        pr, pl = pos(R[g + 1]), pos(L[g + 1])
        sides = {}
        for side, z, own_m, oth_m, own_sd, oth_sd, ctrl in (
            ("right", pr, mr, ml, sr, sl, zr),
            ("left", pl, ml, mr, sl, sr, zl),
        ):
            m = z.mean(axis=1)
            sh = share(m, own_m, oth_m)
            # the landing's interval over resampled photostimulated and held-out control trials
            brng = np.random.default_rng(seed(number, g, side, "boot"))
            boots = []
            for _ in range(RESAMPLES):
                zi = z[:, brng.integers(0, z.shape[1], z.shape[1])][k0].mean()
                ci = ctrl[:, brng.integers(0, ctrl.shape[1], ctrl.shape[1])][k0].mean()
                boots.append((zi - ci) / (oth_m[k0] - ci))
            within = np.abs(m - own_m) <= own_sd
            within |= np.abs(m - oth_m) <= oth_sd
            back = np.flatnonzero(within[frames])
            sides[side] = {
                "trials": int(z.shape[1]),
                "landing": float(sh[k0]),
                "landing_interval": np.percentile(boots, [2.5, 97.5]).tolist(),
                "num": float(m[k0] - own_m[k0]),
                "den": float(oth_m[k0] - own_m[k0]),
                "path": [float(x) for x in sh[frames]],
                "return_frames": int(back[0]) if back.size else None,
                "frames_to_cue": int(frames.size),
            }
        if cls == "mixed":
            pushed = max(sides, key=lambda s: sides[s]["landing"])
        else:
            pushed = "left" if cls == "right" else "right"
        groups.append(
            {
                "group": g + 1,
                "onset_s": onset,
                "class": cls,
                "clean_s_from_cue": float(t[k0] - cue),
                "targets_right_share": right_share,
                "pushed": pushed,
                "same": "right" if pushed == "left" else "left",
                "sides": sides,
            }
        )
    return {
        "session": number,
        "dt_s": dt,
        "excluded_share": float(near.mean()),
        "cells_kept": int(kept.sum()),
        "read_curve": [None if np.isnan(x) else float(x) for x in curve],
        "read_at_cue": float(read[in_delay][-1]),
        "half_gap_s": half,
        "final_gap": float(final),
        "groups": groups,
    }


def main(argv: list[str]) -> int:
    path = Path(argv[1])
    rows = []
    with h5py.File(path, "r") as f:
        for i in range(f["data"]["R"].shape[0]):
            if i + 1 in LEFT_OUT:
                continue
            rows.append(session(f, i))
            print(f"session {i + 1}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    record = {
        "grid_s": GRID.tolist(),
        "left_out": {str(k): v for k, v in LEFT_OUT.items()},
        "sessions": rows,
    }
    (OUT / "step4.json").write_text(json.dumps(record), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
