"""Scout of Kim, Rouault, Druckmann and Jayaraman 2017 (Janelia figshare collection 3924055), step
3: the inventory of the four processed archives from their files. Counts, settings and timings
only. No bump position is read and nothing is set against behaviour.

Every compact file of every zip is read from inside its zip, never extracted, with scipy under
``python -I``. A session's protocol is the one whose script lists it in the code archive
(`ringattractor.zip`, the protocol scripts named in MAIN.m).

Writes reports/bio/kim2017_scout/inventory.json and prints a summary per protocol.

    python -I scripts/bio/scout_kim2017_inventory.py PROCESSED_DIR CODE_ZIP
"""

from __future__ import annotations

import collections
import io
import json
import re
import sys
import warnings
import zipfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
import scipy.io as sio

OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "kim2017_scout"
SCRIPTS = {
    "bump shifting": ("codes/da_MutualInhibition_optogenetics05_main.m", "Fig. 2, 3B, 3D"),
    "control, no CsChrimson": (
        "codes/da_MutualInhibition_optogenetics08_no_CsChrimson.m",
        "Fig. 3C-D, S2C, S2D, S2F",
    ),
    "two-site power": ("codes/da_MutualInhibition_optogenetics10_flow3.m", "Fig. 4E-G"),
    "three-site power": ("codes/da_MutualInhibition_optogenetics10_flow2.m", "Fig. S4C-E"),
    "dose-response": ("codes/da_MutualInhibition_optogenetics07_CMPT2W_cal.m", "Fig. S2B"),
    "two sites at once": ("codes/da_MutualInhibition_optogenetics07_CMPT2W_2w.m", "Fig. S2G"),
    "behaviour": ("codes/da_MutualInhibition_optogenetics12_OPTOBHV03.m", "Fig. S2E"),
    "visual environments": ("codes/da_01_visual_environments.m", "Fig. 1G-L"),
    "visual shifting": ("codes/da_02_jump_vs_flow.m", "Fig. 4A-C"),
}
STIM_FIELDS = (
    "powerBox_stm_pos_ref",
    "powerBox_stm_pos_2nd",
    "powerBox_stm_pwr_ref",
    "powerBox_stm_pwr_2nd",
    "stm_1st_tw",
    "stm_2nd_tw",
    "roi_ind_1st_stm",
    "roi_ind_2nd_stm",
)


def key_of(name: str) -> str:
    m = re.search(r"(20\d{6})_?([a-z]\d?)", Path(name).name)
    return m.group(1) + m.group(2) if m else Path(name).stem


def lists(code_zip: Path) -> dict[str, str]:
    z = zipfile.ZipFile(code_zip)
    out: dict[str, str] = {}
    for protocol, (path, _) in SCRIPTS.items():
        txt = z.read(path).decode("utf-8", "replace")
        quoted = " ".join(re.findall(r"'([^'\n]*20\d{6}_?[a-z]\d?[^'\n]*)'", txt))
        for d, letter in re.findall(r"(20\d{6})_?([a-z]\d?)", quoted):
            out.setdefault(d + letter, protocol)
    return out


def arr(x: Any) -> np.ndarray:
    return np.atleast_1d(np.asarray(x))


def num(x: Any) -> float | None:
    try:
        a = np.asarray(x, dtype=float).ravel()
        return float(a[0]) if a.size else None
    except (TypeError, ValueError):
        return None


def spread(v: Sequence[float | None]) -> dict[str, float] | None:
    a = np.asarray([x for x in v if x is not None], dtype=float)
    if not a.size:
        return None
    return {
        "n": int(a.size),
        "min": float(a.min()),
        "median": float(np.median(a)),
        "max": float(a.max()),
    }


def visual(res: Any) -> dict[str, Any]:
    """The visual-environments layout: whole-session series with trials indexed by kind."""
    md = res.meta_data
    ft = np.asarray(res.event_idx.TP_frame_time, dtype=float).ravel()
    f = np.asarray(res.FFF.F)
    kinds = {
        k: int(arr(getattr(res, k)).size)
        for k in ("dark_trials", "bar_trials", "cplx_trials")
        if hasattr(res, k)
    }
    return {
        "layout": "whole session",
        "trials": int(arr(md.trials).size),
        "trial_kinds": kinds,
        "rois_per_trial": [int(f.shape[0])],
        "frames_in_session": int(f.shape[1]),
        "frame_dt_s": spread([float(np.median(np.diff(ft)))]) if ft.size > 1 else None,
        "series": [x for x in res.FFF._fieldnames],
    }


def session(d: dict[str, Any]) -> dict[str, Any]:
    res = d["result"]
    if not hasattr(res, "trials"):
        return visual(res)
    trials = arr(res.trials)
    out: dict[str, Any] = {"trials": int(trials.size)}
    names, durations, patterns, nvol, fpv, disc, enable, on, off, powers, rects = (
        [] for _ in range(11)
    )
    frame_dt, behaviour_rate, rois, beh_channels = [], [], [], set()
    stim: dict[str, list[Any]] = collections.defaultdict(list)
    for t in trials:
        names.append(str(t.protocol_name))
        durations.append(num(t.duration))
        patterns.append(str(t.pattern_description))
        tp = t.TP_info
        nvol.append(num(getattr(tp, "n_volumes", None)))
        fpv.append(num(getattr(tp, "n_frames_per_volume", None)))
        disc.append(num(getattr(tp, "n_discarded_frames_per_volume", None)))
        enable.append(num(getattr(tp, "enablePowerBox", None)))
        on.append(num(getattr(tp, "powerBoxStartFrame", None)))
        off.append(num(getattr(tp, "powerBoxEndFrame", None)))
        pb = getattr(tp, "powerBox", None)
        powers.append(
            num(getattr(pb, "powers", None)) if pb is not None and hasattr(pb, "powers") else None
        )
        rect = getattr(pb, "rect", None) if pb is not None else None
        if rect is not None and np.size(rect) == 4:
            rects.append([float(x) for x in np.asarray(rect, dtype=float).ravel()])
        bd = getattr(t, "behavior_downsampled_to_TP", None)
        if bd is not None and np.size(getattr(bd, "time", [])) > 1:
            frame_dt.append(float(np.median(np.diff(np.asarray(bd.time, dtype=float).ravel()))))
        bo = getattr(t, "behavior_original", None)
        if bo is not None:
            beh_channels |= set(bo._fieldnames)
            if np.size(getattr(bo, "time", [])) > 1:
                behaviour_rate.append(
                    float(1 / np.median(np.diff(np.asarray(bo.time, dtype=float).ravel())))
                )
        r = arr(getattr(t, "ROIs", []))
        if r.size and hasattr(r[0], "ROI_A"):
            rois.append(int(arr(r[0].ROI_A).size))
        for f in STIM_FIELDS:
            if hasattr(t, f):
                stim[f].append(np.asarray(getattr(t, f), dtype=float).tolist())
    out |= {
        "protocol_names": sorted(set(names)),
        "trial_duration_s": spread(durations),
        "patterns": sorted(set(patterns)),
        "volumes_per_trial": spread(nvol),
        "frames_per_volume": sorted({x for x in fpv if x is not None}),
        "discarded_frames_per_volume": sorted({x for x in disc if x is not None}),
        "light_enabled_trials": int(sum(1 for x in enable if x == 1)),
        "light_start_frame": spread(on),
        "light_end_frame": spread(off),
        "power_settings": dict(collections.Counter(x for x in powers if x is not None)),
        "lit_rectangles": len({tuple(np.round(r, 3)) for r in rects}),
        "lit_rectangle_width": spread([r[2] for r in rects]) if rects else None,
        "lit_rectangle_height": spread([r[3] for r in rects]) if rects else None,
        "frame_dt_s": spread(frame_dt),
        "behaviour_rate_hz": spread(behaviour_rate),
        "rois_per_trial": sorted(set(rois))
        or (
            [int(arr(arr(res.ROIs)[0].ROI_A).size)]
            if hasattr(res, "ROIs") and hasattr(arr(res.ROIs)[0], "ROI_A")
            else []
        ),
        "behaviour_channels": sorted(beh_channels),
    }
    if stim:
        s: dict[str, Any] = {}
        for f, v in stim.items():
            flat = (
                np.concatenate([np.atleast_1d(np.asarray(x, dtype=float)).ravel() for x in v])
                if v
                else np.array([])
            )
            s[f] = {
                "values": int(flat.size),
                "distinct": sorted({round(float(x), 3) for x in flat if np.isfinite(x)})[:40],
            }
        out["power_protocol_fields"] = s
        ref = stim.get("powerBox_stm_pwr_ref", [])
        sec = stim.get("powerBox_stm_pwr_2nd", [])
        out["lights_per_trial"] = spread([float(np.size(x)) for x in sec]) if sec else None
        out["second_light_powers"] = (
            dict(
                collections.Counter(
                    round(float(x), 2)
                    for x in np.concatenate(
                        [np.atleast_1d(np.asarray(x, dtype=float)).ravel() for x in sec]
                    )
                )
            )
            if sec
            else None
        )
        out["reference_light_powers"] = (
            dict(
                collections.Counter(
                    round(float(x), 2)
                    for x in np.concatenate(
                        [np.atleast_1d(np.asarray(x, dtype=float)).ravel() for x in ref]
                    )
                )
            )
            if ref
            else None
        )
    return out


def main(argv: list[str]) -> int:
    root, code_zip = Path(argv[1]), Path(argv[2])
    protocol_of = lists(code_zip)
    warnings.filterwarnings("ignore")
    record: dict[str, Any] = {"zips": {}, "sessions": []}
    for zp in sorted(root.glob("*.zip")):
        z = zipfile.ZipFile(zp)
        infos = [
            i
            for i in z.infolist()
            if not i.is_dir()
            and "__MACOSX" not in i.filename
            and not Path(i.filename).name.startswith("._")
        ]
        kinds: collections.Counter[str] = collections.Counter()
        for i in infos:
            n = Path(i.filename).name
            kinds[
                "compact"
                if n.endswith("_compact.mat")
                else "Bayesian"
                if "Bayes" in n
                else "behaviour"
                if n.endswith("_behavior.mat")
                else "image stack"
                if n.endswith("_imageStack.mat")
                else "other"
            ] += 1
        record["zips"][zp.name] = {
            "files": len(infos),
            "bytes_unpacked": sum(i.file_size for i in infos),
            "kinds": dict(kinds),
        }
        for i in infos:
            if not i.filename.endswith("_compact.mat"):
                continue
            k = key_of(i.filename)
            d = sio.loadmat(io.BytesIO(z.read(i)), squeeze_me=True, struct_as_record=False)
            row = {
                "zip": zp.name,
                "file": Path(i.filename).name,
                "session": k,
                # a fly is taken as a date and a letter, sessions a2 and a3 the same fly, inferred
                "fly_inferred": re.sub(r"\d$", "", k) if re.search(r"[a-z]\d$", k) else k,
                "protocol": protocol_of.get(k, "not in a protocol script"),
                "bytes": i.file_size,
            }
            res = d["result"]
            if hasattr(res, "meta_data") and hasattr(res.meta_data, "fly_info"):
                fi = res.meta_data.fly_info
                row["fly_info"] = {
                    f: str(getattr(fi, f))
                    for f in ("line", "age", "food", "comment")
                    if hasattr(fi, f)
                }
            row |= session(d)
            names = {Path(x.filename).name for x in infos}
            row["has_bayesian"] = any(key_of(n) == k and "Bayes" in n for n in names)
            record["sessions"].append(row)
            print(zp.name, k, row["protocol"], row["trials"], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "inventory.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
