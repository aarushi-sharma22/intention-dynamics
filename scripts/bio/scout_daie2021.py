"""Scout of Daie, Svoboda and Druckmann 2021, the inventory (step 3). Counts and positions only.

Reads the figshare file (doi 10.25378/janelia.13546157, CC BY 4.0) lazily through h5py, a MATLAB
v7.3 file whose arrays are stored transposed, and writes one record per session: the mouse and
field of view from the source file's name, the frame step, frames, neurons, the epochs, each
photostimulation group's targets, stimulation time and trials by instructed side, the outcome
counts per condition and side, the neurons near each group's targets, the signal's range on
control trials, any blanked frames, and, where the file does not record the rule by which a
group was chosen, its targeted cells' own selectivity on control trials in the delay, labelled as
inferred. No outcome is read against a position.

Writes reports/bio/daie2021_scout/inventory.json.

    uv run python -I scripts/bio/scout_daie2021.py DATA_FILE
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import h5py
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "daie2021_scout"
#: a cell this close to a target is taken as the target itself, in micrometres
TARGET_UM = 10.0
#: the paper's rule, as the brief states it, for cells coupled to a target by the light
NEAR_UM = 30.0


def mat(f: h5py.File, ref: Any) -> Any:
    """A MATLAB array in MATLAB's order, a cell as a list, a struct as a dict."""
    node = f[ref] if not isinstance(ref, (h5py.Dataset, h5py.Group)) else ref
    if isinstance(node, h5py.Group):
        return {k: mat(f, node[k]) for k in node}
    cls = node.attrs.get("MATLAB_class", b"").decode()
    if node.attrs.get("MATLAB_empty", 0):
        return np.zeros((0, 0, 0))  # an empty array: MATLAB stores its dimensions in its place
    v = node[()]
    if v.dtype == object:
        return [mat(f, r) for r in v.T.ravel()]
    if cls == "char":
        return "".join(map(chr, v.ravel()))
    return np.asarray(v).T


def session(f: h5py.File, i: int) -> dict[str, Any]:
    d = f["data"]

    def get(k: str) -> Any:
        return mat(f, d[k][i, 0])

    name = get("file")
    mouse = re.search(r"\\(st\w+?)\\", name)
    date = re.search(r"session_(\d{6})", name)
    fov = re.search(r"(\d+)um", name)
    dt = float(np.ravel(get("dt_si"))[0])
    R, L, CR, CL = get("R"), get("L"), get("CR"), get("CL")  # noqa: N806  # the file's own names
    dist, stim_xy, ep = get("distance"), get("stimXY"), get("epochs")
    ti, n = R[0].shape[0], R[0].shape[1]
    t = np.arange(ti) * dt
    sample = np.ravel(ep["sample"]).tolist()
    cue = float(np.ravel(ep["cue"])[0])
    # one session's epochs carry no stimulation times, recorded as none
    raw = ep.get("stim")
    if raw is None:
        stim: list[Any] = []
    else:
        stim = (
            [np.ravel(x).tolist() for x in raw]
            if isinstance(raw, list)
            else [[x] for x in np.ravel(raw)]
        )
    delay = (t >= sample[-1]) & (t < cue)
    ctrl = np.concatenate([R[0], L[0]], axis=2)
    finite = ctrl[np.isfinite(ctrl)]
    # each neuron's selectivity on control trials over the delay, right less left over the pooled sd
    r_mean, l_mean = np.nanmean(R[0][delay], axis=(0, 2)), np.nanmean(L[0][delay], axis=(0, 2))
    sd = np.nanstd(np.concatenate([R[0][delay], L[0][delay]], axis=2), axis=(0, 2)) + 1e-9
    sel = (r_mean - l_mean) / sd
    groups = []
    for g in range(len(R) - 1):
        dg = np.ravel(dist[g])
        xy = np.atleast_2d(stim_xy[g])
        k = xy.shape[0] if xy.shape[1] == 2 else xy.shape[1]
        targets = np.flatnonzero(dg < TARGET_UM)
        r_g, l_g = R[g + 1], L[g + 1]
        parts = [x for x in (r_g, l_g) if x.size]
        both = np.concatenate(parts, axis=2) if parts else np.zeros((0, 0, 0))
        groups.append(
            {
                "targets": int(k),
                "cells_within_10um": int(targets.size),
                "cells_within_30um": int((dg < NEAR_UM).sum()),
                "stim_time_s": stim[g] if g < len(stim) else None,
                "trials": {
                    "right": int(r_g.shape[2]) if r_g.size else 0,
                    "left": int(l_g.shape[2]) if l_g.size else 0,
                },
                "outcomes": {
                    "right": [int(np.sum(CR[g + 1])), int(np.size(CR[g + 1]) - np.sum(CR[g + 1]))],
                    "left": [int(np.sum(CL[g + 1])), int(np.size(CL[g + 1]) - np.sum(CL[g + 1]))],
                },
                "targeted_selectivity_inferred": [float(x) for x in sel[targets]],
                "nan_share": float(np.mean(~np.isfinite(both))) if both.size else None,
            }
        )
    return {
        "session": i + 1,
        "file": name,
        "mouse": mouse.group(1) if mouse else "",
        "date": date.group(1) if date else "",
        "fov_um": int(fov.group(1)) if fov else None,
        "dt_s": dt,
        "frames": int(ti),
        "neurons": int(n),
        "epochs": {"sample": sample, "cue": cue},
        "control_trials": {"right": int(R[0].shape[2]), "left": int(L[0].shape[2])},
        "control_outcomes": {
            "right": [int(np.sum(CR[0])), int(np.size(CR[0]) - np.sum(CR[0]))],
            "left": [int(np.sum(CL[0])), int(np.size(CL[0]) - np.sum(CL[0]))],
        },
        "signal": {
            "min": float(finite.min()),
            "p01": float(np.percentile(finite, 1)),
            "median": float(np.median(finite)),
            "p99": float(np.percentile(finite, 99)),
            "max": float(finite.max()),
            "zero_share": float(np.mean(finite == 0)),
            "nan_share": float(np.mean(~np.isfinite(ctrl))),
        },
        "xy_first": np.asarray(get("XY")).ravel()[:6].tolist(),
        "stim_xy": [np.asarray(x).round(1).tolist() for x in stim_xy],
        "groups": groups,
    }


def main(argv: list[str]) -> int:
    path = Path(argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    with h5py.File(path, "r") as f:
        n = f["data"]["R"].shape[0]
        rows = []
        for i in range(n):
            rows.append(session(f, i))
            print(f"session {i + 1} of {n}", flush=True)
    (OUT / "inventory.json").write_text(json.dumps({"sessions": rows}, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
