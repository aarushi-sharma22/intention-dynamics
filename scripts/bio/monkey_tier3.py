"""(e) of the monkey rules on the read half: the end position and the saccade, as option 1 (D-514).

    uv run python scripts/bio/monkey_tier3.py run ZIP READ_HALF_DIR POSITIONS_DIR

The trials are the read half's correct trials without current. A trial's last position is its
reading over the last 100 ms before its go cue on the line that left it out, from (a), in option
spacings, the first target of the pair on the plus side. Its landing is the eye at the first sample
after code 150, as in the authors' saccadeprecision.m, taken to screen pixels by their eye2deg
regression, pixel x and pixel y each fitted on both voltages and a constant over the trial's
calibration points. Their last step to degrees is left out, since it is nearly linear over the
target window and the axis below is scaled. The pair's axis on the screen is the line through its
two targets' mean landings in the session, scaled so the two means are 1 apart with the first
target on the plus side. Both are taken about their own target's means in the session. A session's
slope is the landings' on the last positions over its trials of both pairs, W's slope is the mean
over its 10 sessions with the 95% t interval, and the line is the 95th percentile of that mean over
400 deals of the landings within each target of each session. Bar: the lower end above zero and
the slope above the line. S is described with its own line.

Beside it, as checks: the same with the means and the deals taken within each target and wait,
and the same on the raw voltages. The target window confines a correct landing, which pulls the
slope toward zero (D-514), and the record gives the window's radius in target spacings.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt
import scipy.io as sio
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monkey_read_half as rh
import monkey_tier1 as t1

Array = npt.NDArray[np.float64]
OUT = rh.REPORT.parent / "tier3.json"
KEY = 5  # (e)'s deals, apart from (a)'s by their key


def calibration(pix_x: Array, pix_y: Array, volt_x: Array, volt_y: Array) -> Array:
    """The authors' eye2deg regression: a 2 by 3 map from voltages and a constant to pixels."""
    a = np.column_stack([volt_x, volt_y, np.ones(volt_x.size)])
    return np.vstack([np.linalg.lstsq(a, pix, rcond=None)[0] for pix in (pix_x, pix_y)])


def landing_sample(times: Array, codes: Array) -> int:
    """The first eye sample after the trial's one code 150."""
    at = codes[codes[:, 0] == 150, 1]
    assert at.size == 1, at
    return int(np.searchsorted(times, at[0], side="right"))


def along(points: Array, first: npt.NDArray[np.bool_]) -> tuple[Array, float]:
    """Positions on the line through the two targets' mean points, the means at plus and minus
    one half, and the distance between the means."""
    a, b = points[first].mean(axis=0), points[~first].mean(axis=0)
    gap = float(np.linalg.norm(a - b))
    return (points - (a + b) / 2) @ ((a - b) / gap) / gap, gap


def centred(values: Array, groups: npt.NDArray[np.int64]) -> Array:
    out = values.astype(float).copy()
    for g in np.unique(groups):
        out[groups == g] -= out[groups == g].mean()
    return out


def slope(x: Array, y: Array) -> float:
    return float(x @ y / (x @ x))


def dealt(x: Array, y: Array, groups: npt.NDArray[np.int64], *, si: int) -> Array:
    """The slope on 400 deals of ``y`` within each group."""
    out = np.empty(t1.DEALS)
    for k in range(t1.DEALS):
        rng = np.random.default_rng([t1.SEED, KEY, si, k])
        yk = y.copy()
        for g in np.unique(groups):
            at = np.flatnonzero(groups == g)
            yk[at] = y[rng.permutation(at)]
        out[k] = slope(x, yk)
    return out


def entries(local: Path, monkey: str) -> tuple[Any, Any]:
    """A function from a trial's target, setting and place to its times, eye, codes and
    calibration points, and the open file."""
    if monkey == "W":
        got = sio.loadmat(local, variable_names=["params", "behavior"])
        p, beh = got["params"][0, 0], got["behavior"]
        conds = [rh.numbers(str(np.asarray(x).ravel()[0])) for x in p["cond_uStimChan"].ravel()]
        angles = [rh.numbers(str(np.asarray(x).ravel()[0]))[0]
                  for x in p["cond_targetAngle"].ravel()]  # fmt: skip

        def w_trial(angle: int, cond: str, place: int) -> dict[str, Any]:
            ci = ["-".join(map(str, c)) for c in conds].index(cond)
            b = beh[ci, 0, angles.index(angle), place][0, 0]
            info = b["trialinfo"][0, 0]

            def one(k: str) -> Array:
                return np.asarray(info[k], dtype=float).ravel()

            return {"times": np.asarray(b["times"], dtype=float).ravel(),
                    "eye": np.asarray(b["eyedat"], dtype=float),
                    "codes": np.asarray(b["codes"], dtype=float)[:, :2],
                    "calib": [one(k) for k in ("calibPixX", "calibPixY", "calibVoltX",
                                               "calibVoltY")],
                    "window": one("targWinRad")[0], "length": one("saccadeLength")[0]}  # fmt: skip

        return w_trial, None
    f = h5py.File(local, "r")

    def text(ref: Any) -> str:
        return "".join(chr(int(v)) for v in np.asarray(f[ref]).ravel())

    p = f["params"]
    conds_s = [rh.numbers(text(r)) for r in np.asarray(p["cond_uStimChan"]).ravel()]
    angles_s = [rh.numbers(text(r))[0] for r in np.asarray(p["cond_targetAngle"]).ravel()]
    beh_s = f["behavior"]

    def s_trial(angle: int, cond: str, place: int) -> dict[str, Any]:
        ci = ["-".join(map(str, c)) for c in conds_s].index(cond)
        g = f[beh_s[place, angles_s.index(angle), 0, ci]]
        assert isinstance(g, h5py.Group)
        info = g["trialinfo"]

        def one(k: str) -> Array:
            return np.asarray(info[k], dtype=float).ravel()

        times = np.asarray(g["times"], dtype=float).ravel()
        eye = np.asarray(g["eyedat"], dtype=float)
        eye = eye if eye.shape == (3, times.size) else eye.T
        codes = np.asarray(g["codes"], dtype=float)
        codes = (codes if codes.shape[0] == 3 else codes.T)[:2].T
        length = one("saccadeLength")[0] if "saccadeLength" in info else np.nan  # not in S
        return {"times": times, "eye": eye, "codes": codes,
                "calib": [one(k) for k in ("calibPixX", "calibPixY", "calibVoltX", "calibVoltY")],
                "window": one("targWinRad")[0], "length": length}  # fmt: skip

    return s_trial, f


def session(d: dict[str, Any], pz: dict[str, Any], trial: Any) -> dict[str, Any]:
    """Every read-half trial without current of both pairs: its last position, landing and
    groups."""
    rows: dict[str, list[Any]] = {k: [] for k in ("last", "pix", "volt", "target", "wait", "first",
                                                  "pair", "window", "length")}  # fmt: skip
    for p, pair in enumerate(t1.PAIRS):
        idx = pz[f"p{p}_control_idx"]
        last = t1.tail(pz[f"p{p}_control_pos"], d["go"][idx])
        for i, x in zip(idx, last, strict=True):
            one = trial(int(d["angle"][i]), str(d["cond"][i]), int(d["place"][i]))
            go3 = rh.first_after(one["codes"], 3, 0.0)
            assert abs(rh.START_S + rh.BIN_S * rh.bin_of(go3) - d["go_s"][i]) < 1e-9
            j = landing_sample(one["times"], one["codes"])
            volt = one["eye"][:2, j]
            rows["last"].append(float(x))
            rows["volt"].append(volt)
            rows["pix"].append(calibration(*one["calib"]) @ np.append(volt, 1.0))
            rows["target"].append(int(d["angle"][i]))
            rows["wait"].append(float(d["wait"][i]))
            rows["first"].append(bool(d["angle"][i] == pair[0]))
            rows["pair"].append(p)
            rows["window"].append(one["window"])
            rows["length"].append(one["length"])
    return {k: np.array(v) for k, v in rows.items()}


def readings(s: dict[str, Any], *, si: int, by_wait: bool, space: str) -> dict[str, Any]:
    """A session's slope, its 400 dealt slopes and the window in target spacings."""
    pos, gaps = np.empty(s["last"].size), []
    for p in range(len(t1.PAIRS)):
        at = s["pair"] == p
        pos[at], gap = along(s[space][at], s["first"][at])
        gaps.append(gap)
    groups = (s["target"] * 10 + (s["wait"] > min(s["wait"])) if by_wait else s["target"]).astype(
        np.int64
    )
    x, y = centred(s["last"], groups), centred(pos, groups)
    return {"slope": slope(x, y), "dealt": dealt(x, y, groups, si=si), "trials": int(x.size),
            "gaps": gaps, "landing_sd": float(y.std()), "last_sd": float(x.std())}  # fmt: skip


def summary(rows: dict[str, dict[str, Any]], names: list[str]) -> dict[str, Any]:
    v = np.array([rows[n]["slope"] for n in names])
    mean, n = float(v.mean()), v.size
    half = float(stats.t.ppf(0.975, n - 1) * v.std(ddof=1) / np.sqrt(n))
    line = float(np.percentile(np.mean([rows[n]["dealt"] for n in names], axis=0), t1.LEVEL))
    return {"slope": mean, "interval": [mean - half, mean + half], "dealt_line": line,
            "passes": bool(mean - half > 0 and mean > line),
            "session_slopes": dict(zip(names, v.tolist(), strict=True))}  # fmt: skip


def run(zip_path: str, read_dir: str, pos_dir: str) -> int:
    files = sorted(Path(read_dir).glob("*.npz"))
    out: dict[str, Any] = {"rules": "docs/bio/2026-12-20_monkey_rules.md (e), option 1 (D-514)"}
    per: dict[str, dict[str, dict[str, Any]]] = {"registered": {}, "by_wait": {}, "volts": {}}
    window: dict[str, Any] = {}
    with zipfile.ZipFile(zip_path) as z, tempfile.TemporaryDirectory() as tmp:
        for si, path in enumerate(files):
            t0 = time.time()
            d = t1.load(path)
            with np.load(Path(pos_dir) / path.name) as f:
                pz = {k: f[k] for k in f.files}
            local = Path(tmp) / "one.mat"
            with z.open(f"{rh.PREFIX}correct/{path.stem}.mat") as raw, local.open("wb") as fh:
                shutil.copyfileobj(raw, fh, 1 << 22)
            trial, handle = entries(local, d["monkey"])
            s = session(d, pz, trial)
            if handle is not None:
                handle.close()
            for name, by_wait, space in (("registered", False, "pix"), ("by_wait", True, "pix"),
                                         ("volts", False, "volt")):  # fmt: skip
                per[name][path.stem] = readings(s, si=si, by_wait=by_wait, space=space)
            gaps = per["registered"][path.stem]["gaps"]
            ecc = sorted({v for v in s["length"].tolist() if np.isfinite(v)})
            window[path.stem] = {"radius_pixels": sorted(set(s["window"].tolist())),
                                 "target_eccentricity_pixels": ecc,
                                 "mean_landings_apart_pixels": gaps,
                                 "radius_in_target_spacings": [float(max(s["window"]) / g)
                                                               for g in gaps]}  # fmt: skip
            print(path.stem, round(time.time() - t0, 1), "s", flush=True)
    w = [f.stem for f in files if f.stem.startswith("W")]
    sname = [f.stem for f in files if f.stem.startswith("S")]
    for name, rows in per.items():
        out[f"W_{name}"] = summary(rows, w)
        out[f"S_{name}"] = {n: {"slope": rows[n]["slope"],
                                "dealt_line": float(np.percentile(rows[n]["dealt"], t1.LEVEL)),
                                "trials": rows[n]["trials"]} for n in sname}  # fmt: skip
    out["trials"] = {n: per["registered"][n]["trials"] for n in per["registered"]}
    out["spread_about_target_means"] = {
        n: {"landing_target_spacings": per["registered"][n]["landing_sd"],
            "last_position_option_spacings": per["registered"][n]["last_sd"]}
        for n in per["registered"]}  # fmt: skip
    out["window"] = window
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    brief = {k: v for k, v in out.items() if k.startswith(("W_", "S_"))}
    print(json.dumps(brief, indent=1))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] != "run":
        raise SystemExit(str(__doc__))
    raise SystemExit(run(*sys.argv[2:]))
