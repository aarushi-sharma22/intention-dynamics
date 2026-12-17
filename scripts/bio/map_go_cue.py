"""Whether the lick in DANDI 000363 is tied more strongly to the state just after the go cue than
just before it, stage by stage (docs/bio/2026-12-17_map_go_cue_rules.md, D-454).

    uv run python scripts/bio/map_go_cue.py columns  # gate 1, one session's open trials
    uv run python scripts/bio/map_go_cue.py video    # which trials move, streamed
    uv run python scripts/bio/map_go_cue.py drop     # gates 2 and 3, from the video alone
    uv run python scripts/bio/map_go_cue.py describe # when and how far they move, described only

The gates run in this order and the test stops at the first that fails. ``video`` keeps each
trial's first movements and the jaw and nose around the cue, under data/processed/map2024_go_cue/,
and no source file. These stages use the trials table of a stored session and none of its spikes.
"""

from __future__ import annotations

import json
import sys
import time
from dataclasses import dataclass
from multiprocessing import Pool as Workers
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import forward_bars as bars

from intention.bio import go_cue
from intention.bio.data import map2024
from intention.bio.data.format import read_session
from intention.bio.data.registry import PROCESSED_ROOT
from intention.bio.fit import reading
from intention.bio.toy.routes import projection

DATASET, WORKERS = "map2024", 2
OUT = Path(__file__).resolve().parents[2] / "reports" / "bio" / "go_cue"
KEPT = PROCESSED_ROOT / "map2024_go_cue"
#: The tongue from the still stretch to the last lick that counts, the nose in the still stretch,
#: and the jaw over the whole trial, since its jitter is the session's.
SPANS: dict[str, tuple[float, float] | None] = {
    "jaw": None,
    "nose": go_cue.STILL_S,
    "tongue": (go_cue.STILL_S[0], go_cue.LICK_S + 0.02),
}


@dataclass(frozen=True)
class Table:
    """The test's trials in one session, from its trials table alone."""

    animal: str
    ids: Any
    go: Any
    side: Any
    correct: Any
    train: Any


def names() -> list[str]:
    return [r["session"] for r in bars.read_layout()[DATASET]["sessions"]]


def table(sid: str) -> Table:
    s = read_session(PROCESSED_ROOT / DATASET / f"{sid}.npz")
    rows, _ = d399.ROWS[DATASET](s)
    side = np.where(s.trials["lick_side_instructed"][rows] == "right", 1, -1).astype(np.int8)
    correct = s.trials["outcome"][rows] == "correct"
    train = np.zeros(rows.size, dtype=bool)
    seed = reading.seed_of(DATASET, sid, "training")
    train[projection.split(side, correct, bars.RAW.train_fraction, seed)] = True
    return Table(s.sidecar.subject_id, s.trials["trial_id"][rows].astype(np.int64),
                 s.trials["t_go"][rows].astype(float), side, correct, train)  # fmt: skip


def frames(sid: str, t: Table) -> dict[str, Any]:
    asset = {a.session_id: a for a in map2024.assets()}[sid]
    return map2024.tracked(asset, ids=t.ids, go=t.go, spans=SPANS)


def save(name: str, out: dict[str, Any]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def columns() -> None:
    """Gate 1: the range of each column on the open trials of one session."""
    t0, sid = time.time(), names()[0]
    t = table(sid)
    got = frames(sid, t)
    out: dict[str, Any] = {"session": sid, "trials": int(t.ids.size),
                           "untrusted": got["untrusted"], "bytes": got["bytes"]}  # fmt: skip
    for part in SPANS:
        seen = [g[1] for g in got[part] if g is not None]
        if not seen:
            raise SystemExit(f"{sid}: no frame of the {part} can be trusted")
        v = np.concatenate(seen)
        out[part] = {"frames": int(v.shape[0]), "missing": int((~np.isfinite(v)).sum())} | {
            c: [round(float(x), 4) for x in np.nanpercentile(v[:, i], [0, 1, 50, 99, 100])]
            for i, c in enumerate(("x", "y", "likelihood"))
        }
        like = v[:, 2]
        out[part]["confident"] = float((like > go_cue.CONFIDENT).mean())
        out[part]["between"] = float(((like > 0.1) & (like < go_cue.CONFIDENT)).mean())
    ranges = [out[p]["likelihood"] for p in SPANS]
    out["gate_1"] = all(r[0] >= 0.0 and r[4] <= 1.0 for r in ranges) and all(
        out[p][c][4] > 1.0 for p in SPANS for c in ("x", "y")
    )
    out["seconds"] = round(time.time() - t0)
    save("columns", out)


def video_of(sid: str) -> tuple[str, int, float]:
    t0, path = time.time(), KEPT / f"{sid}.npz"
    if path.is_file():
        return sid, 0, 0.0
    t = table(sid)
    got = frames(sid, t)
    m = go_cue.moves(got["tongue"], got["jaw"])
    n = round((go_cue.STILL_S[1] - go_cue.STILL_S[0]) / map2024.FRAME_S) - 1
    near = np.full((t.ids.size, 2, n, 3), np.nan, dtype=np.float32)
    first = np.full(t.ids.size, np.nan)
    for k in range(t.ids.size):
        for j, part in enumerate(("jaw", "nose")):
            g = got[part][k]
            if g is None:
                continue
            when = go_cue.times(g)
            a = int(np.searchsorted(when, go_cue.STILL_S[0] - 1e-9))
            piece = g[1][a : a + n]
            near[k, j, : piece.shape[0]] = piece
            first[k] = when[a]
    with (KEPT / f"{sid}.part").open("wb") as fh:
        np.savez_compressed(fh, ids=t.ids, tongue=m.tongue, jaw=m.jaw, jitter=m.jitter,
                            near=near, first=first)  # fmt: skip
    (KEPT / f"{sid}.part").rename(path)
    return sid, int(got["bytes"]), time.time() - t0


def video() -> None:
    """Every session's first movements, once gate 1 has passed."""
    if not json.loads((OUT / "columns.json").read_text())["gate_1"]:
        raise SystemExit("gate 1 has not passed")
    KEPT.mkdir(parents=True, exist_ok=True)
    t0, total, sids = time.time(), 0, names()
    with Workers(WORKERS) as pool:
        for i, (sid, size, took) in enumerate(pool.imap_unordered(video_of, sids), start=1):
            total += size
            done = f"{total / 1e9:.2f} GB in {time.time() - t0:.0f} s"
            print(f"{i} of {len(sids)} {sid} {size / 1e6:.0f} MB {took:.0f} s, {done}", flush=True)
    kept = sum(p.stat().st_size for p in KEPT.glob("*.npz"))
    save("video", {"sessions": len(sids), "read_bytes": total, "kept_bytes": kept,
                   "seconds": round(time.time() - t0)})  # fmt: skip


def stored(sid: str, t: Table) -> go_cue.Moves:
    with np.load(KEPT / f"{sid}.npz") as z:
        if not np.array_equal(z["ids"], t.ids):
            raise ValueError(f"{sid}: the trials differ")
        return go_cue.Moves(z["tongue"], z["jaw"], float(z["jitter"]))


def drop() -> None:
    """Gate 2, the tongue seen after the cue, and gate 3, the mice that remain."""
    rows = []
    for sid in names():
        t = table(sid)
        m = stored(sid, t)
        late = go_cue.STILL_S[1] + 1e-9
        rows.append({
            "session": sid, "animal": t.animal, "trials": int(t.ids.size),
            "judged": int(m.judged.sum()), "licks_seen": int((m.licks & m.judged).sum()),
            "tongue_moves": int((m.judged & (m.tongue <= late)).sum()),
            "jaw_moves": int((m.judged & (m.jaw <= late)).sum()),
            "jaw_moves_before_cue": int((m.judged & (m.jaw < 0)).sum()),
            "kept": int(m.still.sum()), "kept_train": int((m.still & t.train).sum()),
            "kept_correct": int((m.still & t.correct).sum()),
            "correct": int(t.correct.sum()),
            "remains": go_cue.remains(m.still, t.side, t.train), "jitter": m.jitter,
            "tongue_median_s": float(np.median(m.tongue[m.judged])) if m.judged.any() else None,
        })  # fmt: skip
    total = {k: sum(r[k] for r in rows) for k in rows[0] if isinstance(rows[0][k], int)}
    mice = sorted({r["animal"] for r in rows if r["remains"]})
    seen = total["licks_seen"] / total["judged"]
    out = total | {
        "mice": len({r["animal"] for r in rows}),
        "licks_seen_share": seen,
        "kept_share": total["kept"] / total["trials"],
        "gate_2": seen >= go_cue.SEEN_SHARE,
        "sessions_that_remain": sum(r["remains"] for r in rows),
        "trials_that_remain": sum(r["kept"] for r in rows if r["remains"]),
        "mice_that_remain": len(mice),
        "mice_at_most": len(
            {r["animal"] for r in rows if r["remains"] or r["judged"] < r["trials"]}
        ),
        "gate_3": len(mice) >= go_cue.MIN_MICE,
    }
    save("drop", {k: v for k, v in out.items() if k != "remains"} | {"sessions": rows})


def displaced(sid: str) -> tuple[Any, Any, float]:
    """The jaw's distance from its resting place around the cue, trials x frames, the frames' times
    and the session's jitter."""
    with np.load(KEPT / f"{sid}.npz") as z:
        xy, first, jitter = z["near"][:, 0, :, :2], z["first"], float(z["jitter"])
    when = first[:, None] + map2024.FRAME_S * np.arange(xy.shape[1])
    away = np.full(when.shape, np.nan)
    for k in np.flatnonzero(np.isfinite(first)):
        rest = np.median(xy[k][when[k] < 0], axis=0)
        away[k] = np.hypot(*(xy[k] - rest).T)
    return away, when, jitter


def describe() -> None:
    """When and how far the tongue and jaw move, and what other rules would keep. Described only:
    the approved rule decides gate 3, and none of these replaces it. The kept jaw points end 116 ms
    after the cue, so the jaw is judged up to there."""
    ts = {sid: table(sid) for sid in names()}
    ms = {sid: stored(sid, t) for sid, t in ts.items()}
    ds = {sid: displaced(sid) for sid in ts}
    tongue, jaw = (np.concatenate([getattr(m, p)[m.judged] for m in ms.values()])
                   for p in ("tongue", "jaw"))  # fmt: skip
    edges = np.round(np.arange(-0.2, 0.41, 0.04), 2)
    out: dict[str, Any] = {"judged": int(tongue.size), "bins_from_s": edges[:-1].tolist()}
    for name, v in (("tongue", tongue), ("jaw", jaw)):
        out[name] = {
            "quartiles_s": np.percentile(v, [25, 50, 75]).round(3).tolist(),
            "share_per_bin": (np.histogram(v, edges)[0] / v.size).round(3).tolist(),
            "before_cue": float((v < 0).mean()),
        }
    largest: dict[str, list[Any]] = {"before": [], "after": []}
    for sid, (away, when, _) in ds.items():
        ok = ms[sid].judged
        largest["before"].append(np.where(when < 0, away, 0.0)[ok].max(axis=1, initial=0.0))
        largest["after"].append(np.where(when >= 0, away, 0.0)[ok].max(axis=1, initial=0.0))
    out["jaw_largest_px"] = {
        k: np.percentile(np.concatenate(v), [25, 50, 75]).round(1).tolist()
        for k, v in largest.items()
    }
    out["jitter_px"] = np.nanpercentile([d[2] for d in ds.values()], [0, 50, 100]).round(2).tolist()
    rules = {"as approved": (5.0, 0.12), "jaw at 10 jitters": (10.0, 0.12),
             "jaw at 20 jitters": (20.0, 0.12), "tongue alone": (np.inf, 0.12),
             "as approved, still to 70 ms": (5.0, 0.07)}  # fmt: skip
    for name, (far, end) in rules.items():
        kept, sessions, mice = 0, 0, set()
        for sid, t in ts.items():
            away, when, jitter = ds[sid]
            with np.errstate(invalid="ignore"):
                out_of_rest = (away > far * jitter) & (when <= end + 1e-9)
            moves = (out_of_rest[:, 1:] & out_of_rest[:, :-1]).any(axis=1)
            still = ms[sid].judged & ~moves & ~(ms[sid].tongue <= end + 1e-9)
            kept += int(still.sum())
            if go_cue.remains(still, t.side, t.train):
                sessions += 1
                mice.add(t.animal)
        out[name] = {"kept": kept, "sessions_that_remain": sessions, "mice_that_remain": len(mice)}
    save("describe", out)


STAGES = {"columns": columns, "video": video, "drop": drop, "describe": describe}

if __name__ == "__main__":
    STAGES[sys.argv[1]]()
