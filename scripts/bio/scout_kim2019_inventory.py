"""Scout of Kim, Hermundstad, Romani, Abbott and Jayaraman 2019 (Janelia figshare 12106824), step
3: the inventory of the preprocessed archive. Counts, settings and timings only, and the authors'
own per-trial offsets listed as their quantity. No bump position is read by the scout and nothing
is set against behaviour.

A session's experiment and group are the ones whose init script lists it, with the comment above
it as the group's label. Each session file is read with scipy under ``python -I`` for its frames,
clock, channels and ROIs. The authors' offset files (`OFFSET04_data.mat`, `OFFSET07_data.mat`,
`OFFSET10_data.mat`) are read for their flies, trials and the per-trial durations.

Writes reports/bio/kim2019_scout/inventory.json and prints a summary.

    python -I scripts/bio/scout_kim2019_inventory.py EXTRACTED_PLASTICITY_PUB
"""

from __future__ import annotations

import collections
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import scipy.io as sio

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "kim2019_scout"
INITS = {
    "CsChrimson": "da_init_pub_CsChrimson.m",
    "inverse mapping": "da_init_pub_inverse_mapping.m",
    "natural scenes": "da_init_pub_natural_scenes.m",
    "partial mapping": "da_init_pub_partial_mapping.m",
}


def lists(root: Path) -> dict[str, dict[str, Any]]:
    """Each listed file's experiment, group label, position and the comment beside it."""
    out: dict[str, dict[str, Any]] = {}
    for exp, name in INITS.items():
        group = ""
        pos = 0
        for line in (root / name).read_text(errors="replace").splitlines():
            s = line.strip()
            m = re.match(r"'(plasticity_[^']+\.mat)'\s*(%.*)?$", s)
            if m:
                pos += 1
                out.setdefault(
                    m.group(1),
                    {
                        "experiment": exp,
                        "group": group,
                        "position": pos,
                        "comment": (m.group(2) or "").lstrip("% ").strip(),
                    },
                )
            elif (
                s.startswith("%") and not re.fullmatch(r"%+\s*\d*", s) and not set(s) <= {"%", " "}
            ):
                label = s.lstrip("% ").strip()
                if label and not label.startswith(("+", "-", "#")) and "means" not in label:
                    group = label
    return out


def num_array(x: Any) -> np.ndarray:
    try:
        return np.asarray(x, dtype=float).ravel()
    except (TypeError, ValueError):
        return np.array([])


def session(path: Path) -> dict[str, Any]:
    """One session's flattened file, `_for_R.mat`: the 16 ROI series per frame, the frame
    clock and plane, the behaviour channels and the trials."""
    d = sio.loadmat(path, squeeze_me=True, struct_as_record=False)
    t = num_array(d["TP_time"])
    z = num_array(d["TP_z"])
    tp = np.asarray(d["TP_data"])
    starts = num_array(d["trials_start_ind"])
    desc = [str(x) for x in np.atleast_1d(d["trials_description"])]
    fields = [str(x) for x in np.atleast_1d(d["behavior_data_field_list"])]
    beh = np.asarray(d["behavior_data"])
    dur = float(t[-1] - t[0]) if t.size > 1 else None
    return {
        "frames": int(t.size),
        "duration_s": dur,
        "frame_dt_s": float(np.median(np.diff(t))) if t.size > 1 else None,
        "planes": int(np.unique(z[np.isfinite(z)]).size),
        "rois": int(tp.shape[0]),
        "trials": int(starts.size),
        "trial_descriptions": desc,
        "behaviour_fields": fields,
        "behaviour_samples": int(beh.shape[1]) if beh.ndim == 2 else None,
        "behaviour_rate_hz": float(beh.shape[1] / dur) if beh.ndim == 2 and dur else None,
        "second_series": "TP_data2" in d,
    }


def offsets(path: Path) -> list[dict[str, Any]]:
    d = sio.loadmat(path, squeeze_me=True, struct_as_record=False)
    out = []
    for r in np.atleast_1d(d["all_results"]):
        dur = np.asarray(r.total_duration, dtype=float)
        labels = None
        for f in ("trials_description", "probes"):
            if hasattr(r, f):
                v = np.atleast_1d(getattr(r, f))
                labels = (
                    [str(x) for x in v]
                    if v.dtype == object or v.dtype.kind in "US"
                    else num_array(v).tolist()
                )
                break
        out.append(
            {
                "fly_file": str(r.fly_id),
                "trials": int(num_array(r.bump_offsets).size),
                "trial_starts_s": np.round(dur[0], 2).tolist() if dur.ndim == 2 else None,
                "trial_ends_s": np.round(dur[1], 2).tolist() if dur.ndim == 2 else None,
                "labels_field": labels,
                "bump_offsets_deg": np.round(num_array(r.bump_offsets), 2).tolist(),
                "circular_variance_of_offset": np.round(
                    num_array(r.circular_variance_of_diff_btw_xpos_and_TP_THs), 3
                ).tolist(),
                "roi_dff_shape_first_trial": list(np.shape(np.atleast_1d(r.roi_dFF)[0])),
                "bump_shift": {
                    f: np.round(num_array(getattr(r.BUMP_SHIFT, f)), 2).tolist()
                    for f in r.BUMP_SHIFT._fieldnames
                }
                if hasattr(r, "BUMP_SHIFT")
                else None,
            }
        )
    return out


def main(argv: list[str]) -> int:
    root = Path(argv[1])
    warnings.filterwarnings("ignore")
    listed = lists(root)
    data = root / "data" / "plasticity_pub" / "processed_data_sImageTimeStack"
    rows = []
    for f in sorted(p for p in data.glob("*_for_R.mat") if not p.name.startswith("._")):
        stack = f.name.replace("_for_R.mat", ".mat")
        row = {
            "file": f.name,
            "stack_file": stack,
            "stack_present": (data / stack).exists(),
            "bytes": f.stat().st_size,
        }
        row |= listed.get(stack, {"experiment": "not in an init script"})
        m = re.search(r"plasticity_(.+?)_(20\d{6})([a-z]\d?)_", f.name)
        row["line"], row["session"] = (m.group(1), m.group(2) + m.group(3)) if m else (None, f.stem)
        row |= session(f)
        rows.append(row)
        print(row["experiment"], row["session"], row["frames"], flush=True)
    offs = {
        p.name: offsets(p)
        for p in sorted(root.glob("OFFSET*_data.mat"))
        if not p.name.startswith("._")
    }
    listed_missing = sorted(set(listed) - {r["stack_file"] for r in rows})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inventory.json").write_text(
        json.dumps(
            {"sessions": rows, "offset_files": offs, "listed_but_missing": listed_missing}, indent=1
        )
        + "\n",
        encoding="utf-8",
    )
    by = collections.Counter((r["experiment"], r.get("group", "")) for r in rows)
    for k, v in sorted(by.items()):
        print(k, v)
    print("listed but missing:", len(listed_missing))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
