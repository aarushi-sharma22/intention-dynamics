"""The read half of Soldado-Magraner 2025, dealt and binned (the monkey rules, D-512).

    uv run python scripts/bio/monkey_read_half.py extract ZIP OUT_DIR

The halves are dealt by `prereg/monkey_soldado_halves.json` from the files of correct trials, and
only the read half's trials are binned and written. Each session file is copied out of the archive
to a temporary folder and read there. Monkey W's files are in the older MATLAB format, which loads
every trial of a variable at once, so the held-out trials sit in memory while a file is read. None
of them is binned, kept or written. Monkey S's file is read trial by trial, and only the read
half's trials are touched. The folders stats and figures are never opened, and the files of error
trials are not read here, since the rules use them only for the behaviour.

Reading of the halves rule, fixed here before any neural value is read. A cell is one target with
one condition, the condition being the set of electrodes stimulated, none for the control. Cells
are sorted by target angle and then by the electrode numbers, both as numbers, so the control comes
first within each target in both monkeys. Monkey S stores its control last, so its stored order is
not the sorted one. Trials keep their stored order along the files' trial axis, where the empty
places are all at the end.

Counts are summed from the spike trains in 50 ms bins from 800 ms before the pulse, the grid of
the files' own rates. The rates are stored as whole numbers below 256 a second in Monkey W, so a
bin of more than 12 spikes is cut short there, and the trains are used instead. A trial keeps its
bins up to its go cue. The go cue is the first code 3 after the pulse, which follows the design's
go cue by about 19 ms, and it is placed on the bin edge at or before it. Each trial's design go cue
is checked against it. The target ends at the pulse less the design's time before the pulse
(preStimFix), which is a bin edge in every setting. The electrodes the authors mark as shorted, and
every electrode stimulated in the session, are left out of every trial of that session. Monkey W's
shorted files list the electrodes to keep. Monkey S's list a mask for each array, the recording
array on the first 96 rows and the stimulating array on the last 96, with 1 for shorted, as the
authors' code reads them.
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import time
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt
import scipy.io as sio

REPO = Path(__file__).resolve().parents[2]
HALVES = REPO / "prereg" / "monkey_soldado_halves.json"
REPORT = REPO / "reports" / "bio" / "monkey_soldado" / "read_half.json"
SEED = 20261223
BIN_S, START_S, MS = 0.05, -0.8, 50
PREFIX = "PFC_uStim_data/data/"
CLOSED = ("/stats/", "/figures/")
IntArray = npt.NDArray[np.int64]


def deal(n: int, m: int, s: int, c: int) -> npt.NDArray[np.bool_]:
    """The read half of one cell of ``n`` trials, as a mask over their stored places."""
    order = np.random.default_rng([SEED, m, s, c]).permutation(n)
    read = np.zeros(n, dtype=bool)
    read[order[0::2]] = True
    if n % 2 and c % 2:
        read = ~read
    return read


def numbers(text: str) -> tuple[int, ...]:
    """The whole numbers in a condition's label, '265  281' giving (265, 281)."""
    return tuple(int(v) for v in re.findall(r"\d+", text))


def bin_of(t: float) -> int:
    """The index of the bin edge at or before ``t`` seconds after the pulse."""
    return int(np.floor((t - START_S) / BIN_S + 1e-6))


def counts(train: npt.NDArray[Any], bins: int) -> npt.NDArray[np.int16]:
    """Channels x 1 ms trains summed into ``bins`` bins of 50 ms."""
    out = np.zeros((train.shape[0], bins * MS), dtype=np.int32)
    upto = min(train.shape[1], bins * MS)
    out[:, :upto] = train[:, :upto]
    summed: npt.NDArray[np.int16] = (
        out.reshape(train.shape[0], bins, MS).sum(axis=2).astype(np.int16)
    )
    return summed


@dataclass
class Trial:
    cond: tuple[int, ...]
    angle: int
    place: int
    pre_s: float
    go_s: float  # the bin edge at or before the first code 3 after the pulse
    design_go_s: float
    off_code_s: float  # the first code 100, the target's end in the event codes
    key: Any = None  # where the trial sits in the file


@dataclass
class Session:
    name: str
    monkey: str
    channels: IntArray  # the electrode number of each row
    keep: npt.NDArray[np.bool_]
    trials: list[Trial] = field(default_factory=list)


def first_after(codes: npt.NDArray[np.float64], code: int, after: float) -> float:
    hit = [t for c, t in codes if int(c) == code and t > after]
    return float(hit[0]) if hit else float("nan")


def read_w(path: Path, shorted: Path, name: str) -> tuple[Session, Any]:
    got = sio.loadmat(path, variable_names=["params", "behavior", "spiketrain"])
    p = got["params"][0, 0]
    conds = [numbers(str(np.asarray(x).ravel()[0])) for x in p["cond_uStimChan"].ravel()]
    angles = [numbers(str(np.asarray(x).ravel()[0]))[0] for x in p["cond_targetAngle"].ravel()]
    channels = np.asarray(p["channels"])[:, 0].astype(np.int64)
    keep_list = sio.loadmat(shorted)["channelsKeep"].ravel().astype(np.int64)
    keep = np.isin(channels, keep_list)
    sess = Session(name, "W", channels, keep)
    beh, train = got["behavior"], got["spiketrain"]
    for ci, _, ti, place in np.ndindex(beh.shape):
        b = beh[ci, 0, ti, place]
        if not b.size:
            continue
        info = b[0, 0]["trialinfo"][0, 0]
        codes = np.asarray(b[0, 0]["codes"], dtype=float)[:, :2]
        pre = float(np.asarray(info["preStimFix"]).ravel()[0]) / 1000
        go_design = (float(np.asarray(info["postStimFix"]).ravel()[0])
                     + float(np.asarray(info["xippmexStimDur"]).ravel()[0])) / 1000  # fmt: skip
        go3 = first_after(codes, 3, 0.0)
        sess.trials.append(Trial(conds[ci], angles[ti], place, pre,
                                 START_S + BIN_S * bin_of(go3), go_design,
                                 first_after(codes, 100, -1.0), (ci, ti, place)))  # fmt: skip
    return sess, train


def read_s(path: Path, shorted: Path, name: str) -> tuple[Session, Any]:
    f = h5py.File(path, "r")

    def text(ref: Any) -> str:
        return "".join(chr(int(v)) for v in np.asarray(f[ref]).ravel())

    p = f["params"]
    conds = [numbers(text(r)) for r in np.asarray(p["cond_uStimChan"]).ravel()]
    angles = [numbers(text(r))[0] for r in np.asarray(p["cond_targetAngle"]).ravel()]
    channels = np.asarray(p["channels"])[0].astype(np.int64)
    masks = sio.loadmat(shorted)
    shorted_rows = np.concatenate([np.asarray(masks[k][0, 0]).ravel()
                                   for k in ("shortchmaskrec", "shortchmaskstim")])  # fmt: skip
    assert shorted_rows.size == channels.size == 192
    sess = Session(name, "S", channels, shorted_rows == 0)
    beh = f["behavior"]  # trials x targets x amplitudes x conditions, MATLAB's order reversed
    for place, ti, _, ci in np.ndindex(beh.shape):
        g = f[beh[place, ti, 0, ci]]
        if isinstance(g, h5py.Dataset):
            continue
        info = g["trialinfo"]

        def one(k: str, info: Any = info) -> float:
            return float(np.asarray(info[k]).ravel()[0])

        codes = np.asarray(g["codes"], dtype=float)
        codes = (codes if codes.shape[0] == 3 else codes.T)[:2].T
        pre = one("preStimFix") / 1000
        go_design = (one("fixDuration") - one("targetOnsetDelay") - one("targetDuration")) / 1000
        go3 = first_after(codes, 3, 0.0)
        sess.trials.append(Trial(conds[ci], angles[ti], place, pre,
                                 START_S + BIN_S * bin_of(go3), go_design - pre,
                                 first_after(codes, 100, -1.0), (place, ti, ci)))  # fmt: skip
    return sess, f


def dealt(sess: Session, m: int, s: int) -> dict[tuple[int, tuple[int, ...]], dict[str, Any]]:
    """Each cell's index, its trials in stored order and its read mask."""
    cells: dict[tuple[int, tuple[int, ...]], list[Trial]] = {}
    for t in sess.trials:
        cells.setdefault((t.angle, t.cond), []).append(t)
    out = {}
    for c, key in enumerate(sorted(cells)):
        trials = sorted(cells[key], key=lambda t: t.place)
        assert [t.place for t in trials] == list(range(len(trials)))
        out[key] = {"c": c, "trials": trials, "read": deal(len(trials), m, s, c)}
    return out


def extract(zip_path: str, out_dir: str) -> int:
    with HALVES.open(encoding="utf-8") as fh:
        assert json.load(fh)["seed"] == SEED
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rec: dict[str, Any] = {"rule": str(HALVES.relative_to(REPO)), "bin_s": BIN_S,
                           "start_s": START_S, "sessions": {}}  # fmt: skip
    with zipfile.ZipFile(zip_path) as z, tempfile.TemporaryDirectory() as tmp:
        names = sorted(i.filename for i in z.infolist()
                       if i.filename.startswith(PREFIX + "correct/")
                       and i.filename.endswith(".mat"))  # fmt: skip
        assert not any(c in n for n in names for c in CLOSED)
        for m, monkey in enumerate(("W", "S")):
            mine = [n for n in names if n.rpartition("/")[2].startswith(monkey)]
            for s, member in enumerate(mine):
                t0 = time.time()
                name = member.rpartition("/")[2].removesuffix(".mat")
                local, short = Path(tmp) / "one.mat", Path(tmp) / "short.mat"
                for src, dst in ((member, local),
                                 (f"{PREFIX}shortedchan/{name}_shorted.mat", short)):  # fmt: skip
                    with z.open(src) as raw, dst.open("wb") as fh:
                        shutil.copyfileobj(raw, fh, 1 << 22)
                sess, source = (read_w if monkey == "W" else read_s)(local, short, name)
                rec["sessions"][name] = write(sess, source, m, s, out)
                if monkey == "S":
                    source.close()
                del source
                print(name, round(time.time() - t0, 1), "s", flush=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


def write(sess: Session, source: Any, m: int, s: int, out: Path) -> dict[str, Any]:
    cells = dealt(sess, m, s)
    stimulated = sorted({e for t in sess.trials for e in t.cond if e})
    keep = sess.keep & ~np.isin(sess.channels, stimulated)
    read = [(cell["c"], t) for cell in cells.values()
            for t, r in zip(cell["trials"], cell["read"], strict=True) if r]  # fmt: skip
    bins = np.array([bin_of(t.go_s) for _, t in read])
    width = int(bins.max())
    data = np.full((len(read), int(keep.sum()), width), -1, dtype=np.int16)
    for i, (_, t) in enumerate(read):
        if sess.monkey == "W":
            train = np.asarray(source[t.key[0], 0, t.key[1], t.key[2]])
        else:
            place, ti, ci = t.key
            train = np.asarray(source[source["spiketrain"][place, ti, 0, ci]]).T
        assert train.shape[0] == sess.channels.size and train.shape[1] >= bins[i] * MS
        data[i, :, : bins[i]] = counts(train[keep], int(bins[i]))
    off = np.array([t.off_code_s + t.pre_s for _, t in read])
    np.savez_compressed(
        out / f"{sess.name}.npz", counts=data, bins=bins,
        angle=np.array([t.angle for _, t in read]),
        cond=np.array(["-".join(map(str, t.cond)) for _, t in read]),
        control=np.array([not any(t.cond) for _, t in read]),
        pre_s=np.array([t.pre_s for _, t in read]), go_s=np.array([t.go_s for _, t in read]),
        cell=np.array([c for c, _ in read]), place=np.array([t.place for _, t in read]),
        channels=sess.channels[keep],
    )  # fmt: skip
    go_off = Counter(round(t.go_s - t.design_go_s, 3) for _, t in read)
    waits = Counter((round(t.pre_s, 2), round(t.go_s + t.pre_s, 2)) for _, t in read)
    return {
        "monkey": sess.monkey, "m": m, "s": s, "trials_in_file": len(sess.trials),
        "trials_read": len(read), "cells": len(cells),
        "conditions": sorted({"-".join(map(str, k[1])) for k in cells}),
        "electrodes_in_file": int(sess.channels.size), "kept_by_shorted_list": int(sess.keep.sum()),
        "stimulated": stimulated, "electrodes_used": int(keep.sum()),
        "read_by_cell": [{"angle": k[0], "cond": "-".join(map(str, k[1])), "c": v["c"],
                          "trials": len(v["trials"]), "read": int(v["read"].sum())}
                         for k, v in cells.items()],
        "go_less_design_go_s": {str(k): v for k, v in sorted(go_off.items())},
        "read_by_pre_and_wait_s": [[*k, v] for k, v in sorted(waits.items())],
        "target_end_code_less_design_s_median": float(np.nanmedian(off)),
    }  # fmt: skip


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "extract":
        raise SystemExit(str(__doc__))
    raise SystemExit(extract(sys.argv[2], sys.argv[3]))
