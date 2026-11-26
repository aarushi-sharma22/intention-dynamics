"""Scout of Mussells Pires et al. 2024 (Zenodo 10145317), step 3: the inventory of the deposit.
Counts, durations and ranges only. No phase is read and nothing is set against behaviour.

The deposit's files are pandas tables in PyTables layout, whose column names sit in pickled
attributes. They are read here with h5py, the names taken as strings from the attribute bytes by
pattern, and nothing is unpickled.

Writes reports/bio/mussellspires2024_scout/inventory.json and prints a summary.

    python -I scripts/bio/scout_mussellspires2024.py EXTRACTED_ROOT ZIP_PATH
"""

from __future__ import annotations

import collections
import csv
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

import h5py
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "mussellspires2024_scout"
#: the code's bar-jump map (`epg_fc2_im.get_bar_jump_trials`), strict bounds as `get_trials_df`
JUMPS = {"+90": (9.0, 11.0), "-90": (5.0, 8.0)}
FOLDERS = ("EPG_FC2_imaging", "FC2_stimulation")


def names(raw: bytes) -> list[str]:
    """Column names from a protocol-0 pickle of a list of strings, read as text."""
    return re.findall(r"V([^\n]*)\np\d+\n", bytes(raw).decode("utf-8", "replace"))


def table(path: Path) -> dict[str, np.ndarray]:
    """Every column of a pandas frame_table at key 'df', with categorical codes decoded."""
    out: dict[str, np.ndarray] = {}
    with h5py.File(path, "r") as f:
        if "table" not in f["df"]:
            # pandas' fixed layout: the names are plain string datasets, one block per dtype
            g = f["df"]
            for b in range(int(g.attrs["nblocks"])):
                cols = [c.decode() for c in g[f"block{b}_items"][:]]
                vals = g[f"block{b}_values"][:]
                for j, c in enumerate(cols):
                    out[c] = np.asarray(vals[:, j])
            out["_index"] = np.asarray(g["axis1"][:])
            return out
        t = f["df"]["table"]
        for block in [n for n in t.dtype.names if n.startswith("values_block")]:
            cols = names(t.attrs[f"{block}_kind"])
            arr = t[block]
            meta = t.attrs.get(f"{block}_meta", b"")
            for j, c in enumerate(cols):
                out[c] = np.asarray(arr[:, j])
            if b"category" in bytes(meta) and len(cols) == 1:
                cats = f["df"]["meta"][block]["meta"]["table"][:]
                lut = {int(i): v.decode() for i, v in cats}
                out[cols[0]] = np.array([lut.get(int(x), "") for x in out[cols[0]]])
        out["_index"] = np.asarray(t["index"])
    return out


def runs(mask: np.ndarray) -> list[tuple[int, int]]:
    """Start and end (exclusive) of each run of True."""
    m = np.concatenate([[False], mask.astype(bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1), strict=True))


def spread(x: list[float]) -> dict[str, float]:
    a = np.asarray(x, dtype=float)
    a = a[np.isfinite(a)]
    if not a.size:
        return {"n": 0}
    q = np.percentile(a, [0, 25, 50, 75, 100])
    return {"n": int(a.size), "min": q[0], "q1": q[1], "median": q[2], "q3": q[3], "max": q[4]}


def recording(folder: Path, rec: str, fly: str, genotype: str) -> dict[str, Any]:
    im = table(folder / f"{rec}_im.h5")
    abf = table(folder / f"{rec}_abf.h5")
    t = im["t"].astype(float)
    dt = np.diff(t)
    roi = collections.Counter(
        m.group(1) for c in im if (m := re.match(r"([a-z]+_c\d)_roi_\d+_F$", c))
    )
    tb = abf["t"].astype(float)
    row: dict[str, Any] = {
        "genotype": genotype,
        "recording": rec,
        "fly": fly,
        "im_columns": [c for c in im if not c.startswith("_")],
        "abf_columns": [c for c in abf if not c.startswith("_")],
        "frames": int(t.size),
        "duration_s": float(t[-1] - t[0]),
        "frame_period_s": float(np.median(dt)),
        "frame_period_range_s": [float(dt.min()), float(dt.max())],
        "rois_per_channel": dict(roi),
        "abf_samples": int(tb.size),
        "abf_period_s": float(np.median(np.diff(tb))),
        "abf_duration_s": float(tb[-1] - tb[0]),
        "im_t_first_last": [float(t[0]), float(t[-1])],
        "abf_t_first_last": [float(tb[0]), float(tb[-1])],
        "ranges": {
            c: [float(np.nanmin(abf[c])), float(np.nanmax(abf[c]))]
            for c in ("heading", "side", "forw", "xstim", "stimid", "temp")
            if c in abf
        },
        "nan_share": {
            c: float(np.mean(~np.isfinite(v.astype(float))))
            for c, v in {**abf, **im}.items()
            if not c.startswith("_") and v.dtype.kind == "f"
        },
    }
    f_cols = [c for c in im if c.endswith("_F")]
    row["F_range"] = [
        float(np.nanmin([np.nanmin(im[c]) for c in f_cols])),
        float(np.nanmax([np.nanmax(im[c]) for c in f_cols])),
    ]
    row["F_all_nan_rois"] = [c for c in f_cols if not np.isfinite(im[c]).any()]
    sid = abf["stimid"].astype(float) if "stimid" in abf else None
    if sid is not None:
        vals = np.round(sid, 1)
        row["stimid_values"] = {
            str(k): int(v) for k, v in sorted(collections.Counter(vals.tolist()).items())
        }
        jumps = {}
        for name, (lo, hi) in JUMPS.items():
            rr = runs((sid > lo) & (sid < hi))
            jumps[name] = {
                "count": len(rr),
                "duration_s": spread([tb[e - 1] - tb[s] for s, e in rr]),
                "onset_s": [float(tb[s]) for s, _ in rr],
            }
        row["bar_jumps"] = jumps
    if "stim_pos" in im:
        pos = im["stim_pos"]
        lights = []
        for site in ("A", "B"):
            for s, e in runs(pos == site):
                share = np.stack([im[f"fb_roi_{j}_photostim"][s:e] for j in range(1, 17)], axis=1)
                lights.append(
                    {
                        "site": site,
                        "onset_s": float(t[s]),
                        "duration_s": float(t[e - 1] - t[s] + np.median(dt)),
                        "frames": int(e - s),
                        "columns_lit": int((share.max(axis=0) > 0).sum()),
                        "after_s": float(t[min(e, t.size - 1)] - t[e - 1]) if e < t.size else 0.0,
                    }
                )
        lights.sort(key=lambda x: x["onset_s"])
        inter = pos == "inter-trial"
        inter_share = np.stack([im[f"fb_roi_{j}_photostim"][inter] for j in range(1, 17)], axis=1)
        row["lights"] = lights
        row["light_counts"] = dict(collections.Counter(x["site"] for x in lights))
        row["inter_trial_share_max"] = float(inter_share.max()) if inter_share.size else None
        row["stim_pos_counts"] = dict(collections.Counter(pos.tolist()))
        # time from each light's end to the next light's onset, or to the recording's end
        gaps = []
        for k, x in enumerate(lights):
            end = x["onset_s"] + x["duration_s"]
            nxt = lights[k + 1]["onset_s"] if k + 1 < len(lights) else float(t[-1])
            gaps.append(nxt - end)
        row["light_gap_s"] = spread(gaps)
        row["first_light_s"] = lights[0]["onset_s"] - float(t[0]) if lights else None
    return row


def zip_listing(path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
    top: dict[str, dict[str, int]] = collections.defaultdict(lambda: {"files": 0, "bytes": 0})
    # the genotype folders nested under their experiment's folder, each name kept short
    second: dict[str, dict[str, dict[str, int]]] = collections.defaultdict(
        lambda: collections.defaultdict(lambda: {"files": 0, "bytes": 0})
    )
    exts: collections.Counter[str] = collections.Counter()
    for i in infos:
        parts = i.filename.split("/")
        if i.is_dir():
            continue
        k = parts[1] if parts[0] == "shared_data" and len(parts) > 2 else parts[0]
        top[k]["files"] += 1
        top[k]["bytes"] += i.file_size
        if parts[0] == "shared_data" and len(parts) > 3:
            second[parts[1]][parts[2]]["files"] += 1
            second[parts[1]][parts[2]]["bytes"] += i.file_size
        exts[Path(i.filename).suffix.lower()] += 1
    return {
        "members": len(infos),
        "files": sum(not i.is_dir() for i in infos),
        "uncompressed_bytes": sum(i.file_size for i in infos),
        "compressed_bytes": sum(i.compress_size for i in infos),
        "top": dict(top),
        "second": {k: dict(v) for k, v in second.items()},
        "extensions": dict(exts),
    }


def main(argv: list[str]) -> int:
    root, zpath = Path(argv[1]), Path(argv[2])
    listing = zip_listing(zpath)
    recs = []
    found: dict[str, list[str]] = {}
    for top in FOLDERS:
        hits = sorted(root.rglob(f"{top}/**/summary.csv"))
        found[top] = [str(h.relative_to(root)) for h in hits]
        for summary in hits:
            with summary.open() as fh:
                for r in csv.DictReader(fh):
                    folder = summary.parent / r["genotype"]
                    recs.append(recording(folder, r["rec_name"], r["fly_id"], r["genotype"]))
                    print(r["genotype"], r["rec_name"], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inventory.json").write_text(
        json.dumps({"zip": listing, "summaries": found, "recordings": recs}, indent=1) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
