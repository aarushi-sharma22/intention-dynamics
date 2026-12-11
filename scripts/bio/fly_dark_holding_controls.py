"""The controls on flies already read (D-372, phases 2 and 3), with the final code.

- Positive: Kim 2017's 10 visual-environment flies, their dark trials read by this protocol's
  read (`fly_dark_holding.phase_of` on the raw volumes, the flying volumes by D-273's screen from
  the trial's wing channels). The test should hit. In-sample for k, since K_HELD is their median.
- Negative: Kim 2019's CsChrimson flies that D-365 found not held, those whose k interval did not
  lie above 0. The test should not hit. Beside, the same on every fitted Kim 2019 fly. Their read
  is D-365's (the Kim 2019 reader normalises each wedge itself), and no wing channel of D-273's
  form is read there, so every volume counts as flying for them, which is stated in the record.
- Second negative: the positive-control flies with each trial's changes shuffled in time, SHUFFLES
  times, the hit share judged as a null under D-298 and D-300, and the same in runs of 8 volumes.
- T36: the k that `fly_prediction.k_fit` reads from twin flies of the positive control's shape (10
  flies, 10 dark trials of 15 s each) with no holding and a coloured read error, against the k it
  reads from twins holding at K_HELD with a white read error.

None of the 11 unseen flies is opened. Writes reports/bio/fly_dark_holding/controls.json.gz.

    python scripts/bio/fly_dark_holding_controls.py KIM2017_DIR KIM2019_ROOT [SHUFFLES]
"""

from __future__ import annotations

import gzip
import json
import subprocess
import sys
import time
import warnings
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_dark_holding as dh
import fly_dark_holding_twins as tw2
import fly_prediction as fp
import fly_prediction_dark_holding as dhold
import m5_readers as rd
import scout_kim2017_step4 as s4

REPO = fp.REPO
SEED = 20261211
VE = "visual environments"
T36_DRAWS = 200
T36_TRIALS, T36_TRIAL_S = 10, 15.0


def span_mean(bt: np.ndarray, x: np.ndarray, t0: np.ndarray, t1: np.ndarray) -> np.ndarray:
    """The plain mean of a channel sampled at times bt over each span from t0 to t1 (the wing
    channels, which are not angles), nan where a span holds no sample."""
    cs = np.concatenate([[0.0], np.cumsum(np.asarray(x, dtype=float))])
    lo, hi = np.searchsorted(bt, t0), np.searchsorted(bt, t1)
    out = (cs[hi] - cs[lo]) / np.maximum(hi - lo, 1)
    out[hi <= lo] = np.nan
    return np.asarray(out)


def ve_fly(z: zipfile.ZipFile, session: str) -> dict[str, Any]:
    """One visual-environment fly's dark trials by this protocol's read: D-365's reader for the
    volumes and the trial cuts, then `fly_dark_holding.phase_of` on each dark trial's raw volumes,
    and the flying volumes by D-273's screen on the trial's wing beat and frequency channels."""
    r = s4.load(z, f"01. visual environments/{session}_compact.mat")
    vol = rd.k17_volumes(r, session)
    f = np.asarray(r.FFF.F, dtype=float)
    v, _, _ = s4.volumes(f, vol["fpv"])
    darks, lrs = [], []
    for i, t in enumerate(np.atleast_1d(r.dark_trials)):
        bt = np.asarray(t.time, dtype=float).ravel()
        x = np.asarray(t.Xpos, dtype=float).ravel()
        h_b = np.rad2deg(np.unwrap(np.deg2rad(rd.bar_deg(x - 1))))
        tr = rd.k17_trial(vol, t, rd.bar_deg(x - 1))
        tm = (tr["t0"] + tr["t1"]) / 2
        img = v[tr["vol"]]
        ph, _, floor = dh.phase_of(img, f"{session}|dark{i}")
        lwb = span_mean(bt, np.asarray(t.lwb, dtype=float).ravel(), tr["t0"], tr["t1"])
        freq = span_mean(bt, np.asarray(t.freq, dtype=float).ravel(), tr["t0"], tr["t1"])
        flying = ~((lwb < 2) & (freq < 1))
        darks.append(
            {
                "phase": np.asarray(ph),
                "head": np.interp(tm, bt, h_b),
                "t": tm - bt[0],
                "dt": float(vol["dt"]),
                "flying": np.asarray(flying, dtype=bool),
                "floor": floor,
            }
        )
        lrs.append(np.interp(tm, bt, np.asarray(t.l_r, dtype=float).ravel()))
        if np.any(np.asarray(t.Ypos, dtype=float).ravel() > fp.BAR_Y):
            raise ValueError(f"{session}: a dark trial shows the bar")
    return {
        "darks": darks,
        "dt": vol["dt"],
        "loop_r": dhold.loop_r([d["head"] for d in darks], lrs),
        "flying_d273": float(np.mean(np.concatenate([d["flying"] for d in darks]))),
    }


def with_all_flying(fly: dict[str, Any]) -> dict[str, Any]:
    """A Kim 2019 fly with every volume counted as flying, since no wing channel of D-273's form
    is read there (stated in the record)."""
    darks = [d | {"flying": np.ones(np.asarray(d["phase"]).size, dtype=bool)} for d in fly["darks"]]
    return fly | {"darks": darks, "flying_not_read": True}


def k_from_twins(arm: dict[str, Any], rng: np.random.Generator) -> list[float]:
    """T36: `fly_prediction.k_fit` on T36_DRAWS twin flies of the positive control's shape, each
    at a visual-environment fly's instrument, under ``arm``."""
    src = tw2.source_flies("ve")
    ks = []
    for _ in range(T36_DRAWS):
        f = dict(src[rng.integers(0, len(src))])
        n = round(T36_TRIAL_S / tw2.DT)
        reads = []
        for _t in range(T36_TRIALS):
            hd = tw2.heading(arm, n, tw2.DT, rng)
            z = tw2.path(arm, f, n, tw2.DT, h=hd, rng=rng)
            reads.append(tw2.vector_read(arm, tw2.bump_of(arm, z, hd), f, tw2.DT, rng))
        line = fp.line_fit(reads, tw2.DT)
        ks.append(fp.k_fit(reads, tw2.DT, line["sigma"], line["R"])["k"])
    return ks


def score_set(flies: dict[str, dict[str, Any]]) -> dict[str, Any]:
    per = {}
    for name, rd_out in flies.items():
        darks = [{k: d[k] for k in ("phase", "head", "flying") if k in d} for d in rd_out["darks"]]
        dt = float(rd_out["dt"])
        sc = dh.score_fly(darks, dt)
        reads = [
            fp.corrected(dh.masked(d), d["head"], sc["fit"]["g"], float(d["head"][0]))
            for d in darks
        ]
        line = fp.line_fit(reads, dt)  # D-365's own rule for the exploratory k: lags 1 to 8
        own = fp.k_fit(reads, dt, line["sigma"], line["R"])
        sc["own_k_exploratory"] = own["k"]
        sc["loop_r"] = rd_out["loop_r"]
        sc["dark_trials"] = len(darks)
        if "flying_d273" in rd_out:
            sc["flying_d273"] = rd_out["flying_d273"]
        if rd_out.get("flying_not_read"):
            sc["flying_not_read"] = True
        per[name] = sc
    return {"per_fly": per, "test": dh.test(per)}


def shuffle_set(
    flies: dict[str, dict[str, Any]], n: int, rng: np.random.Generator, block: int = 1
) -> dict[str, Any]:
    tests = []
    for _ in range(n):
        per = {}
        for name, rd_out in flies.items():
            darks = dh.shuffled_in_time(
                [{k: d[k] for k in ("phase", "head", "flying") if k in d} for d in rd_out["darks"]],
                rng,
                block,
            )
            per[name] = dh.score_fly(darks, float(rd_out["dt"]))
        tests.append(dh.test(per))
    hits = sum(1 for t in tests if t["hit"])
    iv = tw2.wilson(hits, n)
    return {
        "shuffles": n,
        "hit_share": hits / n,
        "interval": list(iv),
        "verdict_as_null": tw2.verdict(hits / n, iv),
        "mean_D_median": float(np.median([t["mean_D"] for t in tests if t["run"]])),
        "flies_scored_median": float(np.median([t["flies"] for t in tests])),
    }


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    k17_root, k19_root = Path(argv[1]), Path(argv[2])
    n_shuf = int(argv[3]) if len(argv) > 3 else 200
    git = ["git", "-C", str(REPO)]
    commit = subprocess.run(
        [*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    dirty = subprocess.run(
        [*git, "status", "--porcelain", "--", ".", ":(exclude)reports"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    t0 = time.time()
    inv17 = json.loads((REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
    z = zipfile.ZipFile(k17_root / "01._visual_environments.zip")
    ve = {}
    for s in sorted(x["session"] for x in inv17["sessions"] if x["protocol"] == VE):
        ve[f"kim2017|{s}"] = ve_fly(z, s)
    positive = score_set(ve)
    print("positive", json.dumps(positive["test"], default=float), flush=True)
    with gzip.open(REPO / "reports/bio/fly_prediction/dark_holding.json.gz") as fh:
        d365 = json.load(fh)
    not_held = {
        n
        for n, f in d365["flies"].items()
        if n.startswith("kim2019")
        and f["k_interval_2_5_97_5"][0] is not None
        and f["k_interval_2_5_97_5"][0] <= 0
    }
    inv19 = json.loads((REPO / "reports/bio/kim2019_scout/inventory.json").read_text())
    k19_all = {}
    for x in sorted(
        (x for x in inv19["sessions"] if x["experiment"] == "CsChrimson"),
        key=lambda x: x["session"],
    ):
        k19_all[f"kim2019|{x['session']}"] = with_all_flying(
            dhold.k19_fly(k19_root.joinpath(*dhold.K19_DATA, x["file"]))
        )
    negative = score_set({n: f for n, f in k19_all.items() if n in not_held})
    print("negative (not held)", json.dumps(negative["test"], default=float), flush=True)
    negative_all = score_set(k19_all)
    print("negative (all)", json.dumps(negative_all["test"], default=float), flush=True)
    rng = np.random.default_rng(SEED)
    shuffle = shuffle_set(ve, n_shuf, rng)
    print("shuffle", json.dumps(shuffle, default=float), flush=True)
    shuffle8 = shuffle_set(ve, n_shuf, rng, block=8)
    print("shuffle in 8-volume blocks", json.dumps(shuffle8, default=float), flush=True)
    colour = {n: dh.lag_curve(f["darks"], float(f["dt"])) for n, f in ve.items()}
    k_colour = k_from_twins({"k": 0.0, "colour_v": 100.0, "colour_s": 0.5}, rng)
    k_white = k_from_twins({"k": dh.K_HELD}, rng)
    print("T36 k from colour twins", np.nanpercentile(k_colour, [50, 5, 95]).round(3), flush=True)
    res = {
        "label": "controls on flies already read, D-372 phases 2 and 3",
        "k_held": dh.K_HELD,
        "design": dh.design(),
        "flying_d273_positive": {n: f["flying_d273"] for n, f in ve.items()},
        "k_fit_t36_colour_no_holding": {
            "median_q05_q95": np.nanpercentile(k_colour, [50, 5, 95]).tolist(),
            "draws": T36_DRAWS,
            "arm": {"k": 0.0, "colour_v": 100.0, "colour_s": 0.5},
        },
        "k_fit_t36_white_held": {
            "median_q05_q95": np.nanpercentile(k_white, [50, 5, 95]).tolist(),
            "draws": T36_DRAWS,
            "arm": {"k": dh.K_HELD},
        },
        "positive_in_sample_for_k": positive,
        "negative_not_held_d365": negative,
        "negative_all_kim2019": negative_all,
        "shuffle_positive": shuffle,
        "shuffle_positive_8_volume_blocks": shuffle8,
        "lag_curve_positive": colour,
        "not_held_flies": sorted(not_held),
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    dh.OUT.mkdir(parents=True, exist_ok=True)
    (dh.OUT / "controls.json.gz").write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
