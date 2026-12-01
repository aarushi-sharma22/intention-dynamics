"""M5's twins for the mouse (`prereg/bio_measure_m5.md`): 000363's score half simulated at its size
and read as the protocol reads it, the trial's binned rates projected onto the late-delay coding
direction with no per-trial decode.

The size, from records only: each of the 28 mice's sessions with their undisturbed score-half
trials by instructed side, counted from the lock's list and the lock build (D-291), and each
session's ALM units from the processing records, or the spike estimate, 142 of the 173 sessions
having a count. The cells, the toy's model: baseline rates from Inagaki's card (grade B), tuning
shapes as configured (grade D, D-84). No session's own tuning is
recorded, and deriving it would read the fit half again, which the brief forbids. The plan starts at
the instructed end, +1 or -1, and moves at D-205's sigma, 1.234 a root second, the median of its
record, in these regimes:

- free diffusion,
- a valley at the net stiffness 0.28 per s, D-205's fitted stiffness less the decoder's blur,
- switches to the other end at once, at a rate r, for the kurtosis,
- switches completed over a ramp of 1 to 3 s at the same rate, for E.

Spikes are Poisson in 0.05 s bins over the 1.2 s delay. The coding direction is the right less left
mean count over the delay's last 0.4 s on a random half of each session's trials, scaled so those
means sit at +1 and -1, and the other half is read.

    uv run python scripts/bio/m5_mouse_twins.py [DATASETS]
"""

from __future__ import annotations

import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure_m5 as m5

from intention.bio.toy.cells import draw_cells
from intention.bio.toy.config import load_config

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "m5_twins"
SEED = 20261201
DT, BINS, LATE = 0.05, 24, 8
SIGMA, K_NET = 1.234, 0.28
RATES = (0.2, 0.5, 1.0, 2.0)
KURT_LAGS = (5, 12, 20)


def structure() -> list[list[tuple[int, int, int]]]:
    """Per mouse, its sessions as (left trials, right trials, ALM units), the score half's
    undisturbed trials only."""
    half = {}
    with (REPO / "prereg" / "bio_phase1_v3_map_heldout.tsv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            half[(r["session_id"], int(r["trial_id"]))] = r["half"]
    root = REPO / "reports" / "bio" / "map2024"
    with gzip.open(root / "lock_build.json.gz") as fh:
        lock = json.load(fh)
    with gzip.open(root / "spike_estimate.json.gz") as fh:
        est = json.load(fh)
    units = {f["session"]: f.get("alm_units", 0) for f in est["files"]}
    for name in ("process.json.gz", "process_late.json.gz"):  # the processed sessions' unit counts
        with gzip.open(root / name) as fh:
            for sess in json.load(fh)["sessions"]:
                units[sess["session"]] = sess["units"]
    mice: dict[str, list[tuple[int, int, int]]] = defaultdict(list)
    for f in lock["files"]:
        n = {"left": 0, "right": 0}
        for t, side, site in zip(f["trial_id"], f["side"], f["site"], strict=True):
            if site == "none" and half[(f["session"], int(t))] == "score":
                n[side] += 1
        u = units.get(f["session"], 0)
        if u > 0 and n["left"] + n["right"] > 0:
            mice[f["subject"]].append((n["left"], n["right"], u))
    return [mice[k] for k in sorted(mice)]


def latent(rng: np.random.Generator, start: np.ndarray, regime: str, rate: float) -> np.ndarray:
    n = start.size
    t = np.arange(BINS) * DT
    steps = rng.normal(0.0, SIGMA * np.sqrt(DT), (n, BINS))
    if regime == "valley":
        a = np.exp(-K_NET * DT)
        x = np.empty((n, BINS))
        x[:, 0] = start
        for j in range(1, BINS):
            x[:, j] = start + (x[:, j - 1] - start) * a + steps[:, j]
        return x
    x = start[:, None] + np.cumsum(steps, axis=1) - steps[:, :1]
    if regime in ("jumps", "drift"):
        lead = 3.0
        for i in range(n):
            k = rng.poisson(rate * (t[-1] + lead))
            for t0 in np.sort(rng.uniform(-lead, t[-1], k)):
                target = -2.0 * start[i]
                if regime == "jumps":
                    x[i] += target * (t >= t0)
                else:
                    x[i] += target * np.clip((t - t0) / rng.uniform(1.0, 3.0), 0.0, 1.0)
                start[i] = -start[i]
    return x


def dataset(mice: list[list[tuple[int, int, int]]], regime: str, rate: float,
            rng: np.random.Generator) -> list[m5.Sums]:  # fmt: skip
    cfg = load_config()
    animals = []
    for sessions in mice:
        stretches: list[np.ndarray] = []
        for left, right, u in sessions:
            cells = draw_cells(
                cfg.model_copy(update={"cells": cfg.cells.model_copy(update={"per_session": u})}),
                int(rng.integers(2**31)),
            )
            side = np.r_[-np.ones(left), np.ones(right)]
            z = latent(rng, side.copy(), regime, rate)
            counts = rng.poisson(cells.rates(z) * DT)  # (units, trials, bins)
            train = rng.random(side.size) < 0.5
            late = counts[:, :, -LATE:].mean(axis=2)
            m_r = late[:, train & (side > 0)].mean(axis=1)
            m_l = late[:, train & (side < 0)].mean(axis=1)
            w = m_r - m_l
            p = np.einsum("u,utb->tb", w, counts)
            mid, half = w @ (m_r + m_l) / 2, w @ (m_r - m_l) / 2
            if half <= 0:
                continue
            stretches += list((p[~train] - mid) / half)
        animals.append(m5.stretch_sums(stretches, BINS - 1, circular=False))
    return animals


def main(argv: list[str]) -> int:
    datasets = int(argv[1]) if len(argv) > 1 else 50
    mice = structure()
    rng = np.random.default_rng([SEED, 363])
    conds = [("free", 0.0), ("valley", 0.0)] + [(g, r) for g in ("jumps", "drift") for r in RATES]
    out: dict[str, Any] = {
        "mice": len(mice),
        "sessions": sum(map(len, mice)),
        "datasets": datasets,
        "lag_s": [round((k + 1) * DT, 2) for k in range(BINS - 1)],
        "conds": {},
    }
    for regime, rate in conds:
        es, lo, ks, klo, khi = [], [], [], [], []
        for _ in range(datasets):
            animals = dataset(mice, regime, rate, rng)
            e, _ = m5.dataset_ratio(animals, DT)
            ci = m5.interval(animals, DT, rng, resamples=500)
            kur, kci = m5.dataset_kurtosis(animals, rng, resamples=500)
            es.append(e)
            lo.append(ci[0])
            ks.append(kur)
            klo.append(kci[0])
            khi.append(kci[1])
        es_a, lo_a, ks_a = np.array(es), np.array(lo), np.array(ks)
        klo_a, khi_a = np.array(klo), np.array(khi)
        out["conds"][f"{regime} {rate:g}"] = {
            "e_median": np.nanmedian(es_a, axis=0).round(4).tolist(),
            "share_e_above_1": (lo_a > 1).mean(axis=0).round(3).tolist(),
            "kurtosis_median": {
                str(k): round(float(np.nanmedian(ks_a[:, k])), 3) for k in KURT_LAGS
            },
            "share_kurtosis_excluding_3": {
                str(k): round(float(((klo_a[:, k] > 3) | (khi_a[:, k] < 3)).mean()), 3)
                for k in KURT_LAGS
            },
        }  # fmt: skip
        c = out["conds"][f"{regime} {rate:g}"]
        print(f"{regime} {rate:g}: E at 0.6 s {c['e_median'][11]:.3f}, at 1.15 s "
              f"{c['e_median'][-1]:.3f}, E above 1 at 1.15 s {c['share_e_above_1'][-1]:.2f}, "
              f"kurtosis {c['kurtosis_median']}, excluding 3 {c['share_kurtosis_excluding_3']}",
              flush=True)  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "mouse.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
