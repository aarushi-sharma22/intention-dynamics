"""The sign check of the registered measurement of K (`prereg/bio_fly_k_measurement.md`, "The
sign"), run once before "score" on bump shifting's session 20160330b, read in D-273's step 4, with
no neural quantity.

Over the session's closed-loop stretches, the bar shown and the fly flying in each trial's first
second before the light, it reads the sign of the correlation between the wing-beat difference,
`L_R`, left less right as the authors' `initializeExpData.m` builds it, and the bar's angular
velocity. The bar's column is the brightest of the 88 columns of the pattern's last five rows at the
arena's x and y position, the authors' `get_visual_stim_v2_for_R`, whose columns run left to right,
and its velocity is the wrapped change of that column per second. Beside it, the change of the
arena's x index itself, and the protocol's own panel settings, its control mode and its gain and
bias, as the session records them.

The authors' code expects a fly turning right, its left wing beating wider, to see the bar move
left in closed loop, so the correlation should be negative. The script reads from the session's
compact file its trials' behaviour at 1 kHz (`behavior_original`), their panel settings and the
arena's patterns, and no ROI series. The behaviour file the protocol names is a MATLAB class object
that cannot be read outside MATLAB, and the compact file holds the same channels.

    python -I scripts/bio/fly_k_sign_check.py KIM2017_PROCESSED_DIR

Writes reports/bio/fly_k_measurement/sign_check.json.
"""

from __future__ import annotations

import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import scipy.io as sio

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_k_measurement" / "sign_check.json"
ZIP = "04._powerbox_bump_shifting.zip"
MEMBER = "04. powerbox bump shifting/bump_v1_ss96x3_20160330b_142409_compact.mat"
LIGHT_ONSET_S = 1.0  # each trial's light from 1.00 s, the bar shown until then (D-273's step 3)
COLUMNS = 88  # the pattern's columns and its x frames, one turn of the arena


def bar_column(pats: np.ndarray, validity: np.ndarray, x: int, y: int) -> float:
    """The bar's column, 1 to 88 left to right, in the authors' v2 reading, NaN if no bar. The
    session holds one pattern, rows by columns by x frames by y frames."""
    frame = np.asarray(pats[:, :COLUMNS, x - 1, y - 1], dtype=float)
    frame = np.where(np.asarray(validity)[:, :COLUMNS] == 0, 0.0, frame)
    rows = frame[-5:, :].mean(axis=0)
    return float(np.argmax(rows) + 1) if rows.max() > rows.min() else float("nan")


def main(argv: list[str]) -> int:
    z = zipfile.ZipFile(Path(argv[1]) / ZIP)
    r = sio.loadmat(io.BytesIO(z.read(MEMBER)), squeeze_me=True, struct_as_record=False)["result"]
    trials = np.atleast_1d(r.trials)
    lr_all, v_all, dx_all = [], [], []
    settings = set()
    cache: dict[tuple[int, int, int], float] = {}
    used = 0
    for t in trials:
        settings.add(
            (str(t.panel_control_mode), json.dumps(np.atleast_1d(t.panel_gain_bias).tolist()))
        )
        b = t.behavior_original
        time = np.asarray(b.time, dtype=float)
        time = time - time[0]
        pat = np.asarray(b.pattern_ind, dtype=int)
        x = np.asarray(b.Xpos, dtype=int)
        y = np.asarray(b.Ypos, dtype=int)
        lr = np.asarray(b.L_R, dtype=float)
        flying = (np.asarray(b.LWB, dtype=float) >= 2) | (np.asarray(b.Freq, dtype=float) >= 1)
        keep = (time < LIGHT_ONSET_S) & (np.asarray(b.Ypos, dtype=float) > 1.5) & flying
        if keep.sum() < 50:
            continue
        used += 1
        if np.any(pat != 1):
            raise ValueError("a second pattern, which the check does not read")
        for xx, yy in set(zip(x.tolist(), y.tolist(), strict=True)):
            if (1, xx, yy) not in cache:
                cache[(1, xx, yy)] = bar_column(r.Pats, r.pixel_validity, xx, yy)
        col = np.array([cache[(1, xx, yy)] for xx, yy in zip(x, y, strict=True)])
        dt = np.diff(time)
        dcol = (np.diff(col) + COLUMNS / 2) % COLUMNS - COLUMNS / 2
        dx = (np.diff(x.astype(float)) + COLUMNS / 2) % COLUMNS - COLUMNS / 2
        k = keep[1:] & keep[:-1] & np.isfinite(dcol) & (dt > 0)
        lr_all.append(lr[1:][k])
        v_all.append(dcol[k] / dt[k])
        dx_all.append(dx[k] / dt[k])
    per_trial = [float(np.corrcoef(a, c)[0, 1]) for a, c in zip(lr_all, v_all, strict=True)
                 if a.size > 2 and np.std(a) > 0 and np.std(c) > 0]  # fmt: skip
    lr_v, v, dx = np.concatenate(lr_all), np.concatenate(v_all), np.concatenate(dx_all)
    corr_bar = float(np.corrcoef(lr_v, v)[0, 1])
    corr_x = float(np.corrcoef(lr_v, dx)[0, 1])
    # the closed loop integrates the wing beats, so the velocity follows them with a lag: the
    # correlation at lags of 0 to 100 ms beside, on the trials' stretches pooled
    lags = {}
    for lag in (0, 10, 25, 50, 100):
        a, c = lr_v[: len(lr_v) - lag], v[lag:]
        lags[f"{lag} ms"] = float(np.corrcoef(a, c)[0, 1])
    record = {
        "session": "20160330b",
        "file": f"{ZIP}: {MEMBER}",
        "read": "behavior_original's time, pattern_ind, Xpos, Ypos, L_R, LWB and Freq, each "
        "trial's panel settings, and the result's Pats and pixel_validity, no ROI series",
        "trials": int(trials.size),
        "trials_with_a_closed_loop_stretch": used,
        "samples": int(lr_v.size),
        "panel_settings": [{"mode": m, "gain_bias": json.loads(g)} for m, g in sorted(settings)],
        "corr_L_R_bar_column_velocity": corr_bar,
        "corr_L_R_bar_column_velocity_by_lag": lags,
        "corr_L_R_x_index_velocity": corr_x,
        "per_trial": {
            "trials": len(per_trial),
            "negative": int(sum(c < 0 for c in per_trial)),
            "median": float(np.median(per_trial)),
        },
        "expected_by_the_code": "negative: a right turn, L_R above zero, moves the bar left",
        "match": bool(corr_bar < 0),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
