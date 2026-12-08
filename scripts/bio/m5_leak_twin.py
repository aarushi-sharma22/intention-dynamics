"""M5's leak twin (D-342, `prereg/bio_measure_m5_v2.md`): v1's twins with the share of the scene's
motion that the bump does not follow added to the read offset, at each subset's size and at the
readers' layout.

The bump follows the scene with a gain g and a lag, as M5 v2's checks read them on flies already
read (`reports/bio/m5_v2/reader_checks.json.gz`): the bump's change against the change of the scene
averaged over 0.5 s and taken 0.5 s before. The read offset is the bump's angle less the scene's,
so with a held offset m it is m plus g s_lag less s_vol, where s_vol is the scene's angle over the
volume, as the readers take it, and s_lag the scene averaged over 0.5 s, 0.5 s before. The leak is
g s_lag less s_vol, and it is zero only when g is 1 and the scene does not move.

The scene's paths are the read flies' own, from the same stretches the gains were read on: Kim
2017's ten visual-environment flies' bar trials from their 2nd s, for M1, and OFFSET04's ten
flies' natural-scene trials before the first training, from their 2nd s, for both of M3's
conditions, borrowed for the scenes that are not reliable. Each twin animal is one read fly, its
gain and its paths. An M1 stretch is a window of a read trial. An M3 stretch of 119 s is longer
than a read trial of 59 s, so it is built from blocks of the read fly's leak, each block a read
trial's leak from a random volume to its end, its changes joined end to end.

The held offset is v1's (`m5_twins.py`): free diffusion, the valley at the scene's pull, drift and
jumps, with v1's read error and unreadable share. M1's stretches are 38 or 39 volumes, at even odds,
the whole volumes the reader finds in the 5 s before a jump (D-344). Each dataset is read as v1
reads it at the primary lag: E's interval wholly below 1, confinement, wholly above 1, drift, and
the median kurtosis over animals above v1's calibrated threshold, jumps.

The configurations:
- free, no leak, the control at this layout,
- free, leak, the null of D-342, judged under D-298 and D-300,
- valley, drift and jumps with the leak, each read for whether it is still detected,
- two sensitivities of the null: each fly at its least-squares gain, and every fly at the
  dataset's median orthogonal gain.

Writes reports/bio/m5_v2/leak_twin_<subset>.json.

    python -I scripts/bio/m5_leak_twin.py KIM2017_DIR KIM2019_PLASTICITY_PUB SUBSET [DATASETS]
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
import m5_readers as rd
import m5_twins as tw
import measure_m5 as m5

k17, k19 = rd.k17, rd.k19
REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "m5_v2"
CHECKS = OUT / "reader_checks.json.gz"
SEED = 20261208
LAG_S, SMOOTH_S, FROM_S = 0.5, 0.5, 1.0
RESAMPLES = 1000
#: v1's calibrated kurtosis thresholds and primary lags in volumes.
THRESHOLD = {"m1": 3.11, "m3_janelia": 3.05, "m3_unreliable": 3.06}
PRIMARY = {"m1": 10, "m3_janelia": 18, "m3_unreliable": 18}
M1_LENGTHS = (38, 39)
CONFIGS = (
    ("free, no leak", "free", None),
    ("free, leak", "free", "orthogonal"),
    ("valley, leak", "valley", "orthogonal"),
    ("drift, leak", "drift", "orthogonal"),
    ("jumps, leak", "jumps", "orthogonal"),
    ("free, leak at least-squares gains", "free", "least_squares"),
    ("free, leak at the median gain", "free", "median"),
)
NULLS = ("free, no leak", "free, leak", "free, leak at least-squares gains",
         "free, leak at the median gain")  # fmt: skip


def unwrapped(s_vol: np.ndarray, s_lag: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The scene's path unwrapped, and the lagged scene on the same branch."""
    u = np.rad2deg(np.unwrap(np.deg2rad(s_vol)))
    return np.asarray(u), np.asarray(u + k17.wrap(s_lag - u))


def segments(s_vol: np.ndarray, s_lag: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
    ok = np.isfinite(s_vol) & np.isfinite(s_lag)
    return [unwrapped(s_vol[r], s_lag[r]) for r in k17.runs(ok) if r.size > 1]


def bank_k17(root: Path) -> dict[str, list[tuple[np.ndarray, np.ndarray]]]:
    """Kim 2017's read visual-environment flies: each bar trial's scene from its 2nd s."""
    flies = json.loads(gzip.decompress(CHECKS.read_bytes()))["kim2017_visual_environments"]
    z = zipfile.ZipFile(root / "01._visual_environments.zip")
    out = {}
    for s in sorted(flies):
        r = k17.load(z, f"01. visual environments/{s}_compact.mat")
        vol = rd.k17_volumes(r, s)
        segs = []
        for t in np.atleast_1d(r.bar_trials):
            bar = rd.bar_deg(np.asarray(t.Xpos, dtype=float).ravel() - 1)
            tr = rd.k17_trial(vol, t, bar)
            bt = np.asarray(t.time, dtype=float).ravel()
            tv = tr["t1"] - LAG_S
            lag = rd.span_mean(bt, bar, tv - SMOOTH_S / 2, tv + SMOOTH_S / 2)
            keep = tr["t0"] >= bt[0] + FROM_S
            segs += segments(tr["bar"][keep], lag[keep])
        out[s] = segs
    return out


def bank_k19(root: Path) -> dict[str, list[tuple[np.ndarray, np.ndarray]]]:
    """Kim 2019's read OFFSET04 flies: each natural-scene trial before the first training, from
    its 2nd s, the volumes whose frames all lie inside it."""
    flies = json.loads(gzip.decompress(CHECKS.read_bytes()))["kim2019_offset04_gain"]
    inv = json.loads((REPO / "reports/bio/kim2019_scout/inventory.json").read_text())
    files = {r["session"]: r["file"] for r in inv["sessions"]}
    data_dir = root / "data" / "plasticity_pub" / "processed_data_sImageTimeStack"
    out = {}
    for s in sorted(flies):
        ses = k19.load(data_dir / files[s])
        vol = k19.volumes(ses)
        tb = ses["beh"][0]
        scene = (ses["beh"][2] / 44 * 180 + 180) % 360 - 180
        tv = vol["t"] - LAG_S
        lag = rd.span_mean(tb, scene, tv - SMOOTH_S / 2, tv + SMOOTH_S / 2)
        half = (k19.PLANES - 1) / 2 * float(np.median(np.diff(ses["t"])))
        segs = []
        for k in k19.scene_trials_before(ses, 9):
            m = (vol["t"] - half >= ses["ts"][k] + FROM_S) & (vol["t"] + half <= ses["te"][k])
            segs += segments(vol["scene"][m], lag[m])
        out[s] = segs
    return out


def gains(dataset: str) -> dict[str, dict[str, float]]:
    """Each read fly's gain, by orthogonal fit and least squares, at the 0.5 s lag."""
    d = json.loads(gzip.decompress(CHECKS.read_bytes()))
    out: dict[str, dict[str, float]] = {}
    if dataset == "kim2017":
        for s, r in d["kim2017_visual_environments"].items():
            out[s] = r["gain_bar_trials"][f"bar {LAG_S} s before"]
    else:
        for s, r in d["kim2019_offset04_gain"].items():
            out[s] = r["gain"][f"scene {LAG_S} s before"]
    med = float(np.median([g["orthogonal"] for g in out.values()]))
    return {s: {"orthogonal": g["orthogonal"], "least_squares": g["least_squares"], "median": med}
            for s, g in out.items()}  # fmt: skip


def window(segs: list[tuple[np.ndarray, np.ndarray]], n: int, rng: np.random.Generator
           ) -> tuple[np.ndarray, np.ndarray]:  # fmt: skip
    """n volumes of the scene and the lagged scene: one window of a segment long enough, else
    blocks of segments, each from a random volume to its end, their changes joined."""
    long = [g for g in segs if g[0].size >= n]
    if long:
        sv, sl = long[rng.integers(len(long))]
        i = rng.integers(sv.size - n + 1)
        return sv[i : i + n], sl[i : i + n]
    dv, dl = [np.zeros(1)], [np.zeros(1)]
    got = 1
    while got < n:
        sv, sl = segs[rng.integers(len(segs))]
        i = rng.integers(sv.size - 1)
        dv.append(np.diff(sv[i:]))
        dl.append(np.diff(sl[i:]))
        got += sv.size - 1 - i
    return np.cumsum(np.concatenate(dv))[:n], np.cumsum(np.concatenate(dl))[:n]


def held(p: dict[str, Any], regime: str, rng: np.random.Generator) -> np.ndarray:
    """v1's held offset for one animal, (stretches, frames), as `m5_twins.simulate` makes it."""
    dt, frames, n = p["dt"], p["frames"], p["stretches"]
    t = np.arange(frames) * dt
    steps = rng.normal(0.0, p["sigma"] * np.sqrt(dt), (n, frames))
    if regime == "valley":
        a = np.exp(-tw.PULL * dt)
        scale = np.sqrt((1 - a**2) / (2 * tw.PULL * dt))
        x = np.empty((n, frames))
        x[:, 0] = rng.normal(0.0, p["sigma"] / np.sqrt(2 * tw.PULL), n)
        for j in range(1, frames):
            x[:, j] = x[:, j - 1] * a + steps[:, j] * scale
        return x
    x = np.cumsum(steps, axis=1) - steps[:, :1]
    if regime in ("drift", "jumps"):
        x = x + tw.changes(rng, n, t, ramp=regime == "drift")
    return np.asarray(x)


def dataset(p: dict[str, Any], subset: str, regime: str, gain: str | None, *,
            banks: list[list[tuple[np.ndarray, np.ndarray]]], g: list[dict[str, float]],
            rng: np.random.Generator) -> list[m5.Sums]:  # fmt: skip
    animals = []
    lag = PRIMARY[subset]
    for a in range(p["animals"]):
        x = held(p, regime, rng)
        stretches = []
        for i in range(p["stretches"]):
            row = x[i]
            if subset == "m1":
                row = row[p["frames"] - M1_LENGTHS[rng.integers(2)] :]
            if gain is not None:
                sv, sl = window(banks[a], row.size, rng)
                row = row + g[a][gain] * sl - sv
            read = row + rng.normal(0.0, p["sqrt_r"], row.size)
            read[rng.random(row.size) < p["unreadable"]] = np.nan
            stretches.append(read)
        animals.append(m5.stretch_sums(stretches, lag, circular=True))
    return animals


def variance(a: m5.Sums) -> np.ndarray:
    """One animal's variance of the change at every lag, its stretches pooled, in square degrees,
    to set beside the read flies' offset at the primary lag (`reader_checks.json.gz`)."""
    n = a.n.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.asarray(a.s2.sum(0) / n - (a.s1.sum(0) / n) ** 2)


def wilson(k: int, n: int) -> list[float]:
    z = 1.959964
    c = (k + z * z / 2) / (n + z * z)
    h = z * np.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return [float(c - h), float(c + h)]


def verdict(lo_hi: list[float]) -> str:
    """D-298: a null fails if its interval's upper end is above 10%, is conservative if the
    interval lies wholly below 5%, and is valid otherwise. D-300: an upper end of 9 to 11% calls
    for 1,000 draws, which every run here has."""
    if lo_hi[1] > 0.10:
        return "fails"
    if lo_hi[1] < 0.05:
        return "conservative"
    return "valid"


def run(subset: str, n_data: int, root17: Path, root19: Path) -> dict[str, Any]:
    p = dict(tw.SUBSETS[subset])
    p["frames"] = max(M1_LENGTHS) if subset == "m1" else p["frames"]
    src = "kim2017" if subset == "m1" else "kim2019"
    bank = bank_k17(root17) if src == "kim2017" else bank_k19(root19)
    g_by = gains(src)
    flies = sorted(bank)
    banks, g = [bank[f] for f in flies], [g_by[f] for f in flies]
    j, thr = PRIMARY[subset] - 1, THRESHOLD[subset]
    res: dict[str, Any] = {
        "subset": subset, "params": p, "datasets": n_data, "resamples": RESAMPLES,
        "primary_lag_volumes": PRIMARY[subset], "kurtosis_threshold": thr,
        "flies": flies, "gains": g, "configs": {},
        "bank_volumes": {f: int(sum(s[0].size for s in bank[f])) for f in flies},
    }  # fmt: skip
    for ci, (name, regime, gain) in enumerate(CONFIGS):
        rng = np.random.default_rng([SEED, sum(map(ord, subset)), ci])
        below = above = jump = anyf = 0
        es, ks, ws, vs = [], [], [], []
        t0 = time.time()
        for _ in range(n_data):
            animals = dataset(p, subset, regime, gain, banks=banks, g=g, rng=rng)
            e, _ = m5.dataset_ratio(animals, p["dt"])
            lohi = m5.interval(animals, p["dt"], rng, resamples=RESAMPLES)
            k = float(np.nanmedian([m5.kurtosis(a)[j] for a in animals]))
            b, ab, ju = bool(lohi[1][j] < 1), bool(lohi[0][j] > 1), bool(k > thr)
            below, above, jump, anyf = below + b, above + ab, jump + ju, anyf + (b or ab or ju)
            es.append(e[j])
            ks.append(k)
            ws.append(lohi[1][j] - lohi[0][j])
            vs.append(float(np.median([variance(a)[j] for a in animals])))
        out: dict[str, Any] = {}
        for key, cnt in (("confinement", below), ("drift", above), ("jumps", jump),
                         ("any reading", anyf)):  # fmt: skip
            iv = wilson(cnt, n_data)
            out[key] = {"share": cnt / n_data, "interval": iv}
            if name in NULLS:
                out[key]["verdict"] = verdict(iv)
        out["e_median_q05_q95"] = [float(np.median(es)), *np.percentile(es, [5, 95]).tolist()]
        out["kurtosis_median_q05_q95"] = [float(np.median(ks)),
                                          *np.percentile(ks, [5, 95]).tolist()]  # fmt: skip
        out["variance_median_q05_q95"] = [float(np.median(vs)),
                                          *np.percentile(vs, [5, 95]).tolist()]  # fmt: skip
        out["share_width_ok"] = float(np.mean(np.asarray(ws) <= 0.4))
        out["seconds"] = round(time.time() - t0, 1)
        res["configs"][name] = out
        shares = {k: round(v["share"], 3) for k, v in out.items() if isinstance(v, dict)}
        print(subset, name, shares, out["seconds"], "s", flush=True)
    return res


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    subset = argv[3]
    n_data = int(argv[4]) if len(argv) > 4 else 1000
    git = ["git", "-C", str(REPO)]
    commit = subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.strip()  # fmt: skip
    # The outputs of runs queued beside this one are untracked files under reports/, so the tree
    # is read as clean when nothing outside reports/ differs from the commit, untracked code
    # included.
    dirty = subprocess.run([*git, "status", "--porcelain", "--", ".", ":(exclude)reports"],
                           capture_output=True, text=True, check=True).stdout.strip()  # fmt: skip
    t0 = time.time()
    res = run(subset, n_data, Path(argv[1]), Path(argv[2]))
    res |= {"commit": commit, "tree_clean": not dirty, "seconds": round(time.time() - t0, 1)}
    OUT.mkdir(parents=True, exist_ok=True)
    name = f"leak_twin_{subset}.json.gz" if n_data >= 1000 else f"leak_twin_{subset}_trial.json.gz"
    (OUT / name).write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
