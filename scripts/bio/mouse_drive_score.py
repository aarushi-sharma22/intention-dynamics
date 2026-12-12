"""The registered drive test on held-out trials: its score stage, its dry run and its rehearsal on
read data (`prereg/bio_mouse_drive.md`, D-385, D-388, D-389, D-390, and the threat review of 12
December 2026).

It is a test on held-out trials, never on held-out animals: every reserve mouse also has trials in
a read (D-390 item 6). D-391 sets what each reading counts as: a cell's hit is its interval wholly
above 0, and a miss in a cell its twins did not power is reported as not informative (item 4). The
rival reading is registered only when the twins at the spread of 0.388 cover the true rival alone
at least 80% of the time under each rival (item 5). The control share is set against the units
recorded, and 000363's late two sided cell is read again on its 40-unit sessions alone as a
described line (item 2).

The cells come from ``mouse_drive_cells``, the one source the twins were sized on. The score stage
decodes the reserve's silenced outcomes through the lock's one exempt function,
``heldout.score_held_out``, at each session's declared trials, counts them by cell, instructed
side and outcome, and reads every registered reading from those counts and the open control
counts. It keeps those counts per session, the readings, the commit and the tag, and nothing per
trial. It runs only with the token ``--on-her-word score`` given after her "score", only with all
three datasets named, only once, only when every file the path imports or reads is unchanged
since the protocol's tag, and only when the dry run's checks pass first.

The dry run builds every reserve cell's declared trials, sets them against the twins' record and
the bookkeeping, checks that every declared trial is a silenced trial, verifies Chen's raw files
against the manifest, and decodes nothing.

The rehearsal runs the decoding and the readings on read trials only (D-389 item 10): D-264's late
score half in 000363 at D-264's own rows, and D-131's Inagaki score half at D-131's own rows,
decoded again through the same exempt function and checked count for count against the kept
records, then the positive and negative controls, a one-mouse sham, and the refusals. The reserve's
selection runs in the dry run, not here, and Chen's raw-file decode runs nowhere before "score".

    uv run python scripts/bio/mouse_drive_score.py dry-run OUT PROCESSED_ROOT DATASET [DATASET ...]
    uv run python scripts/bio/mouse_drive_score.py rehearse OUT PROCESSED_ROOT DATASET [DATASET ...]
    uv run python scripts/bio/mouse_drive_score.py score OUT PROCESSED_ROOT DATASET [DATASET ...] \\
        --on-her-word score
"""

from __future__ import annotations

import gzip
import json
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d259_prediction as d259
import fly_hold_drive as hd
import mouse_drive as md
import mouse_drive_cells as mc
import mouse_drive_twins as mdt
import named_datasets as nd

from intention.bio.data import chen2021, registry
from intention.bio.data import format as fmt
from intention.bio.data.registry import REPO_ROOT
from intention.bio.fit import analysis_set
from intention.bio.score import heldout

NAMED = ("map2024", "inagaki2019", "chen2021")
RULING = "D-388 item 3, D-389 item 10"
TOKEN = ("--on-her-word", "score")
TAG = "prereg-bio-mouse-drive-v1"
#: Frozen at the tag besides every repository module the score path has imported: the protocol,
#: the packages the lock and the loaders live in, and every record the path reads (threat review
#: R2 and I1).
FROZEN_PATHS = (
    "prereg/bio_mouse_drive.md",
    "src/intention/bio/data",
    "src/intention/bio/score",
    "src/intention/bio/fit",
    "reports/bio/prediction_split/unseen_trials.json",
    "reports/bio/mouse_drive/numbers.json.gz",
    "reports/bio/mouse_drive/summary.json",
    "reports/bio/mouse_drive/twins/numbers.json.gz",
    "reports/bio/mouse_drive/twins/summary.json",
    "reports/bio/inagaki_fit/runs/score.json.gz",
    "reports/bio/d259/runs/gate.json.gz",
    "reports/bio/d259/runs/score.json.gz",
)
OUT = REPO_ROOT / "reports" / "bio" / "mouse_drive" / "score_stage"
TWINS_RECORD = mdt.OUT / "numbers.json.gz"
NEGATIVE_DRAWS = 200
FALSE_ALARM_UPPER = 0.10
RIVAL_BAR = 0.80
DESCRIBED_FORTY = "map_late_both"
Cell = list[dict[str, Any]]


# --- what each cell is -------------------------------------------------------------------------


def reading_of(name: str) -> str:
    """The protocol's label: full removal for the two sided cells of 000363 and Chen, a lower
    bound for one sided cells and every Inagaki cell, a sham for SC043."""
    if name.startswith("sham_"):
        return "sham"
    if name.startswith("inagaki") or not name.endswith("_both"):
        return "lower bound"
    return "full removal"


def full_of(name: str) -> str | None:
    """The full-removal cell a lower-bound cell is ordered below: same dataset, epoch, mapping."""
    for site in ("_left", "_right"):
        if name.endswith(site) and not name.startswith("sham_"):
            return name[: -len(site)] + "_both"
    return None


# --- the read cells, for the rehearsal ----------------------------------------------------------


def map_read(root: Path) -> list[dict[str, Any]]:
    """D-264's read cells at D-264's own rows: each model-based session's score-half silenced
    trials at the late light's median timing (``d259_prediction._late_rows``)."""
    gate = d259.read("gate")
    if gate is None:
        raise FileNotFoundError("D-259's gate record is missing")
    model = [x["session"] for x in gate["sessions"] if x["group"] == d259.MODEL]
    out = []
    for sid in model:
        session = fmt.read_session(root / "map2024" / f"{sid}.npz")
        rows = d259._late_rows(session, sid, "score", gate["light"])
        site = np.asarray(session.trials["perturbation_site"])[rows]
        labels = mc._labels(session, rows, [f"map_late_{str(x)[4:]}" for x in site])
        out.append({
            "dataset": "map2024", "session": sid, "mouse": session.sidecar.subject_id,
            "labels": labels, "control": md.undisturbed_by_side(session, fit_only=True),
        } | mc.forty(session))  # fmt: skip
    return out


def inagaki_read(root: Path) -> list[dict[str, Any]]:
    """D-131's read rows: Inagaki's both-ALM trials at 0.2 and 0.3 mW in D-131's score half."""
    with gzip.open(md.INAGAKI_RECORD, "rt", encoding="utf-8") as fh:
        record = {s["session"]: s for s in json.load(fh)["sessions"]}
    out = []
    for npz in sorted((root / "inagaki2019").glob("*.npz")):
        session = fmt.read_session(npz)
        sid = session.sidecar.session_id
        if sid not in record:
            continue
        _, by = md.inagaki_declared(session, int(record[sid]["path"]["trials"]))
        labels = {i: (f"inagaki_early_{p:g}", s) for i, (p, s) in by.items()
                  if any(np.isclose(p, x) for x in md.POWERS)}  # fmt: skip
        if labels:
            out.append({
                "dataset": "inagaki2019", "session": sid, "mouse": session.sidecar.subject_id,
                "labels": labels, "control": md.undisturbed_by_side(session, fit_only=False),
            } | mc.forty(session))  # fmt: skip
    return out


# --- decoding, only through the lock's exempt function --------------------------------------------


def counter(labels: dict[int, tuple[str, str]]) -> Callable[[dict[int, tuple[str, str]]], Any]:
    """The function ``score_held_out`` calls: counts by cell, instructed side and outcome, with
    the outcomes outside the four kinds and the sides outside left and right counted beside
    (threat review I3), nothing per trial."""

    def count(outcomes: dict[int, tuple[str, str]]) -> dict[str, Any]:
        out: dict[str, Any] = {"cells": {}, "other": {}}
        for trial, (outcome, _actual) in outcomes.items():
            cell, side = labels[trial]
            by = out["cells"].setdefault(cell, {s: md.empty() for s in md.SIDES})
            if side in by and outcome in md.KINDS:
                by[side][outcome] += 1
            else:
                key = f"{cell} {side} {outcome}"
                out["other"][key] = out["other"].get(key, 0) + 1
        return out

    return count


def decode(entry: dict[str, Any]) -> dict[str, Any]:
    """One session's declared trials decoded through ``heldout.score_held_out``."""
    labels = entry["labels"]
    return heldout.score_held_out(entry["dataset"], entry["session"], sorted(labels),
                                  counter(labels))  # fmt: skip


def cells_of(entries: list[dict[str, Any]], counts: list[dict[str, Any]]) -> dict[str, Cell]:
    """Per cell, its sessions as ``mouse_drive`` reads them: mouse, control and silenced counts."""
    cells: dict[str, Cell] = {}
    for e, c in zip(entries, counts, strict=True):
        for name, silenced in c["cells"].items():
            clean = {s: {k: int(silenced[s].get(k, 0)) for k in md.KINDS} for s in md.SIDES}
            row = {"session": e["session"], "mouse": e["mouse"], "control": e["control"],
                   "silenced": clean, "forty": e.get("forty")}  # fmt: skip
            cells.setdefault(name, []).append(row)
    return cells


def tally(entries: list[dict[str, Any]], counts: list[dict[str, Any]]) -> dict[str, Any]:
    """Per cell, the declared trials, the trials counted in the four kinds, and the shortfall."""
    out: dict[str, dict[str, int]] = {}
    for e, c in zip(entries, counts, strict=True):
        for cell, _side in e["labels"].values():
            out.setdefault(cell, {"declared": 0, "counted": 0})["declared"] += 1
        for cell, by in c["cells"].items():
            out.setdefault(cell, {"declared": 0, "counted": 0})["counted"] += sum(
                sum(v.values()) for v in by.values()
            )
    for x in out.values():
        x["short"] = x["declared"] - x["counted"]
    return out


# --- the registered readings ----------------------------------------------------------------------


def above_zero(iv: Any) -> bool | None:
    return None if iv is None else bool(iv[0] > 0)


def excludes_zero(iv: Any) -> bool | None:
    return None if iv is None else bool(iv[0] > 0 or iv[1] < 0)


def covers(iv: Any, v: float) -> bool | None:
    return None if iv is None else bool(iv[0] <= v <= iv[1])


def rival_chances(arms: list[dict[str, Any]], spread: dict[str, float]) -> dict[str, Any]:
    """D-391 item 5: under each rival and at each spread, the share of twins whose interval covers
    the true rival and not the other, and whether the rival reading is registered: both chances
    at the unweighted spread at or above 80%."""
    names = {round(v, 6): k for k, v in mdt.RIVALS.items()}
    out: dict[str, Any] = {}
    for a in arms:
        key = "unweighted" if np.isclose(a["between"], spread["unweighted"]) else "weighted"
        rival = names[round(a["planted"], 6)]
        out.setdefault(key, {})[rival] = a["rivals"][f"covers {rival} only"]
    at = out.get("unweighted", {})
    out["registered"] = len(at) == len(mdt.RIVALS) and all(v >= RIVAL_BAR for v in at.values())
    return out


def twins_status() -> dict[str, Any]:
    """From the twins' record: each cell's power table row with its powered flag, each
    difference's pass at each spread, and the rivals' chances (threat review R7, D-391 item 5)."""
    with gzip.open(TWINS_RECORD, "rt", encoding="utf-8") as fh:
        rec = json.load(fh)
    return {
        "power_table": rec["power_table"],
        "differences_pass": rec["differences_pass"],
        "rivals": rival_chances(rec["rivals"], rec["spread"]),
    }


def verdict(name: str, r: dict[str, Any]) -> str:
    """D-391 item 4, for each cell whose counted readings include an interval above 0: a hit when
    its interval lies wholly above 0, a miss when it does not and the twins powered the cell, and
    a miss that is not informative when they did not. Other cells are read for their ordering or
    described."""
    if r["reading"] == "sham":
        return "described"
    if name not in mdt.PREDICTION:
        return "read for its ordering"
    if r["above_zero"] is None:
        return "no interval"
    if r["above_zero"]:
        return "hit"
    return "miss" if r["powered"] else "miss, not informative"


def readings(cells: dict[str, Cell], status: dict[str, Any] | None = None) -> dict[str, Any]:
    """Every registered reading from the counts. Each cell: its drive share, its registered
    interval, whether the interval lies wholly above 0 (the registered one-way reading, threat
    review R10, with an interval wholly below 0 flagged apart), whether it covers each
    prediction, and whether the twins found the cell powered. 000363's early two sided cell:
    which rival the interval covers. Each one sided cell against its two sided cell on the paired
    interval: a violation when the interval of the two sided less the one sided lies wholly below
    0. The three differences with their twins' pass. The sham with the caveat of D-390 item 2."""
    status = status or {}
    power = status.get("power_table", {})
    out: dict[str, Any] = {"cells": {}, "orderings": {}, "differences": {}, "caveats": []}
    for name, sessions in sorted(cells.items()):
        r = md.summarise(name, sessions, reading_of(name))
        iv = r["over_mice_t"]
        r["above_zero"] = above_zero(iv)
        r["below_zero"] = None if iv is None else bool(iv[1] < 0)
        r["predictions"] = {f"{v:g}": covers(iv, v) for v in mdt.PREDICTION.get(name, ())}
        r["powered"] = power.get(name, {}).get("powered")
        r["verdict"] = verdict(name, r)
        out["cells"][name] = r
    early = out["cells"].get("map_early_both")
    if early is not None:
        hit = {k: covers(early["over_mice_t"], v) for k, v in mdt.RIVALS.items()}
        out["rivals"] = (
            "no interval" if None in hit.values()
            else "both" if all(hit.values())
            else "neither" if not any(hit.values())
            else f"{next(k for k, v in hit.items() if v)} only"
        )  # fmt: skip
        chances = status.get("rivals", {})
        out["rival_chances"] = chances
        out["rivals_registered"] = chances.get("registered")
    for name in sorted(cells):
        full = full_of(name)
        if full is None or full not in cells:
            continue
        diff = md.paired_difference(cells[full], cells[name],
                                    hd.seed("mouse_drive_score", full, name))  # fmt: skip
        iv = diff.get("interval_t")
        out["orderings"][f"{full} less {name}"] = diff | {
            "violation": None if iv is None else bool(iv[1] < 0),
            "below": None if iv is None else bool(iv[0] > 0),
        }
    passes = status.get("differences_pass", {})
    for pair, a, b in mdt.PAIRS:
        if a not in cells or b not in cells:
            continue
        diff = md.difference(cells[a], cells[b], hd.seed("mouse_drive_score", pair))
        iv = diff.get("interval_t")
        diff["excludes_zero"] = excludes_zero(iv)
        diff["twins_pass"] = {k.split(", ")[-1]: v["pass"] for k, v in passes.items()
                              if k.startswith(pair + ",")}  # fmt: skip
        if pair.startswith("map_early_both"):
            diff["covers_gap"] = {"0.55 (rival A)": covers(iv, mdt.RIVAL_GAP),
                                  "0 (rival B)": covers(iv, 0.0)}  # fmt: skip
        out["differences"][pair] = diff
    lower = {n: r["drive"] for n, r in out["cells"].items()
             if r["reading"] == "lower bound" and r["drive"] is not None}  # fmt: skip
    for name, r in out["cells"].items():
        if r["reading"] != "sham" or r["drive"] is None:
            continue
        above = sorted(n for n, v in lower.items() if r["drive"] > v)
        if above:
            out["caveats"].append(
                f"{name}: the sham's drive share {r['drive']:.3f} is above the lower-bound"
                f" cells {', '.join(above)} (D-390 item 2)"
            )
    return out


# --- the units, D-391 item 2 -------------------------------------------------------------------


def control_share(sessions: list[dict[str, Any]], seed: int) -> dict[str, Any]:
    """The control share of a group of sessions, the mean of the two sides' responded shares,
    with a t interval over sessions from RESAMPLES session draws."""
    from scipy import stats  # noqa: PLC0415

    if not sessions:
        return {"sessions": 0, "mice": 0, "responded": 0, "share": None, "interval_t": None,
                "_draws": np.zeros(0)}  # fmt: skip
    centre = md.side_mean(sessions, "control", md.SIDES)
    rng = np.random.default_rng(seed)
    draws = [md.side_mean(md.resample(sessions, "sessions", rng), "control", md.SIDES)
             for _ in range(md.RESAMPLES)]  # fmt: skip
    kept = np.array([d for d in draws if d is not None], dtype=float)
    n = len(sessions)
    out: dict[str, Any] = {
        "sessions": n, "mice": len({s["mouse"] for s in sessions}),
        "responded": sum(s["control"][x]["correct"] + s["control"][x]["incorrect"]
                         for s in sessions for x in md.SIDES),
        "share": centre, "interval_t": None,
    }  # fmt: skip
    if centre is not None and n >= 2 and kept.size >= 2:
        half = float(stats.t.ppf(0.975, n - 1)) * float(np.std(kept, ddof=1))
        half *= float(np.sqrt(n / (n - 1)))
        out["interval_t"] = [centre - half, centre + half]
    out["_draws"] = kept
    return out


def units_check(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """D-391 item 2's check, from open control outcomes alone: in each group of the reserve, the
    control share in 40-unit sessions against the sessions with fewer, each with its t interval
    over sessions, and the difference with a Welch t interval over sessions. A mouse can have
    sessions in both, so the unit is the session."""
    out: dict[str, Any] = {}
    for group in sorted({e["group"] for e in entries}):
        rows = [e for e in entries if e["group"] == group]
        part = {}
        for flag, key in ((True, "40 units or more"), (False, "fewer than 40")):
            sessions = [e for e in rows if e["forty"] is flag]
            part[key] = control_share(sessions, hd.seed("mouse_drive_score", "units", group, key))
        a, b = part["40 units or more"], part["fewer than 40"]
        diff = None
        if (
            a["share"] is not None
            and b["share"] is not None
            and min(a["sessions"], b["sessions"]) >= 2
        ):
            centre = a["share"] - b["share"]
            diff = {"point": centre, "interval_t": md.difference_t(
                centre, a["_draws"], b["_draws"], a["sessions"], b["sessions"])}  # fmt: skip
        for x in part.values():
            x.pop("_draws")
        out[group] = part | {"40 or more less fewer": diff}
    return out


def described_forty(cells: dict[str, Cell]) -> dict[str, Any] | None:
    """D-391 item 2's described line: 000363's late two sided cell on its 40-unit sessions
    alone, read as every cell is, with no pass or fail."""
    rows = [s for s in cells.get(DESCRIBED_FORTY, []) if s.get("forty")]
    if not rows:
        return None
    r = md.summarise(f"{DESCRIBED_FORTY}_forty", rows, "described")
    return {k: r[k] for k in ("sessions", "mice", "control_share", "silenced_share", "drive",
                              "over_mice_t", "over_sessions", "no_response_rate")}  # fmt: skip


# --- the negative control -------------------------------------------------------------------------


def negative(cell: Cell, rng: np.random.Generator) -> Cell:
    """Each session's silenced counts replaced by an equal draw, per instructed side and without
    replacement, of its own control trials, which leave the control: a cell whose true drive is 0
    by construction, on the real cell's sessions, mice and sizes."""
    out = []
    for s in cell:
        control, silenced = {}, {}
        for side in md.SIDES:
            have = np.array([s["control"][side][k] for k in md.KINDS], dtype=np.int64)
            n = min(int(sum(s["silenced"][side].values())), int(have.sum()))
            drawn = rng.multivariate_hypergeometric(have, n) if n else np.zeros_like(have)
            silenced[side] = {k: int(x) for k, x in zip(md.KINDS, drawn, strict=True)}
            control[side] = {k: int(x) for k, x in zip(md.KINDS, have - drawn, strict=True)}
        out.append({**s, "control": control, "silenced": silenced})
    return out


def negative_run(cell: Cell, name: str) -> dict[str, Any]:
    """The negative control once, read in full, then NEGATIVE_DRAWS times for its false alarm on
    the registered one-way reading."""
    rng = np.random.default_rng(hd.seed("mouse_drive_score", "negative", name))
    once = md.summarise(f"negative_{name}", negative(cell, rng), "negative control")
    hits = 0
    for k in range(NEGATIVE_DRAWS):
        iv = md.t_interval(negative(cell, rng), hd.seed("mouse_drive_score", "negative", name, k))
        hits += bool(above_zero(iv))
    return {
        "once": {k: once[k] for k in ("drive", "over_mice_t", "over_sessions", "sessions", "mice")},
        "once_above_zero": above_zero(once["over_mice_t"]),
        "draws": NEGATIVE_DRAWS,
        "false_alarm": hits / NEGATIVE_DRAWS,
        "false_alarm_wilson": mdt.wilson(hits, NEGATIVE_DRAWS),
        "passes": mdt.wilson(hits, NEGATIVE_DRAWS)[1] <= FALSE_ALARM_UPPER,
    }


# --- the frozen check -----------------------------------------------------------------------------


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(REPO_ROOT), *args],
                          capture_output=True, text=True, check=False)  # fmt: skip


def frozen_files() -> list[str]:
    """Every repository module this process has imported, and FROZEN_PATHS, relative to the
    repository's root."""
    root = REPO_ROOT.resolve()
    mods = set()
    for m in list(sys.modules.values()):
        f = getattr(m, "__file__", None)
        if f and Path(f).resolve().is_relative_to(root):
            rel = Path(f).resolve().relative_to(root).as_posix()
            if rel.startswith(("scripts/", "src/")):
                mods.add(rel)
    return sorted(mods | set(FROZEN_PATHS))


def frozen() -> tuple[bool, str, dict[str, Any]]:
    """Whether the tag exists and holds every frozen file, and whether every frozen file is
    committed and unchanged since it, with nothing untracked beside them. Refuses too when this
    script's checkout is not the one the package is imported from (threat review I10)."""
    info: dict[str, Any] = {"tag": TAG}
    here = Path(__file__).resolve().parents[2]
    if here != REPO_ROOT.resolve():
        return False, f"this script's checkout {here} is not the package's {REPO_ROOT}", info
    tag = _git("rev-parse", "-q", "--verify", f"refs/tags/{TAG}^{{commit}}")
    if tag.returncode != 0:
        return False, f"the tag {TAG} does not exist", info
    info["tag_commit"] = tag.stdout.strip()
    info["head"] = _git("rev-parse", "HEAD").stdout.strip()
    files = frozen_files()
    info["files"] = files
    missing = [f for f in files if _git("cat-file", "-e", f"{TAG}:{f}").returncode != 0]
    if missing:
        return False, f"not in {TAG}: {', '.join(missing[:5])}", info
    if _git("diff", "--quiet", TAG, "--", *files).returncode != 0:
        return False, f"the frozen files differ from {TAG}", info
    loose = _git("status", "--porcelain", "--untracked-files=all", "--", *files).stdout.strip()
    if loose:
        return False, f"the frozen files are not clean: {loose.splitlines()[0]}", info
    return True, f"unchanged since {TAG} at {info['tag_commit']}", info


# --- the checks before any decode -----------------------------------------------------------------


def twins_sizes() -> dict[str, dict[str, int]]:
    """Each cell's per-session declared counts as the twins' record keeps them."""
    with gzip.open(TWINS_RECORD, "rt", encoding="utf-8") as fh:
        sessions = json.load(fh)["sessions"]
    return {cell: {r["session"]: int(r["silenced"]) for r in rows}
            for cell, rows in sessions.items()}  # fmt: skip


def checks(root: Path, entries: list[dict[str, Any]]) -> dict[str, Any]:
    """The checks the score stage passes before its first decode (threat review I2, I4, I9):
    every cell matches the twins' record session by session, every 000363 session's trials before
    the rule match the bookkeeping, every declared trial is a silenced trial in its session file
    and none of D-131's read trials is declared, and Chen's raw files match the manifest."""
    out: dict[str, Any] = {}
    mine: dict[str, dict[str, int]] = {}
    for e in entries:
        for cell, _side in e["labels"].values():
            per = mine.setdefault(cell, {})
            per[e["session"]] = per.get(e["session"], 0) + 1
    twins = twins_sizes()
    out["cells_match_twins"] = mine == twins
    out["cells_differing"] = sorted(c for c in set(mine) | set(twins)
                                    if mine.get(c) != twins.get(c))  # fmt: skip
    maps = [e for e in entries if e["dataset"] == "map2024"]
    matching = sum(e["matches_bookkeeping"] for e in maps)
    out["map_sessions_matching_bookkeeping"] = [matching, len(maps)]
    with gzip.open(md.INAGAKI_RECORD, "rt", encoding="utf-8") as fh:
        read = {s["session"] for s in json.load(fh)["sessions"]}
    not_silenced, read_declared, sources = 0, 0, []
    for e in entries:
        session = fmt.read_session(root / e["dataset"] / f"{e['session']}.npz")
        t = session.trials
        index = {int(i): k for k, i in enumerate(t["trial_id"].tolist())}
        rows = np.array([index[i] for i in e["labels"]], dtype=np.int64)
        not_silenced += int((~np.asarray(t["perturbed"], dtype=bool)[rows]).sum())
        if e["dataset"] == "inagaki2019" and e["session"] in read:
            done = set(analysis_set.build(session).rows["score half"].tolist())
            read_declared += sum(int(r) in done for r in rows)
        if e["dataset"] == "chen2021":
            # the session file and its metadata file, the pair the decode verifies
            sources += chen2021.source_paths(session.sidecar.source_files[0].path)
    out["declared_not_silenced"] = not_silenced
    out["declared_read_by_d131"] = read_declared
    verified: int | str
    try:
        registry.require_verified(sources)
        verified = len(set(sources))
    except registry.ManifestError as e:
        verified = f"failed: {str(e).splitlines()[0]}"
    out["chen_raw_files_verified"] = verified
    out["pass"] = bool(
        out["cells_match_twins"] and matching == len(maps) and not_silenced == 0
        and read_declared == 0 and isinstance(verified, int)
    )  # fmt: skip
    return out


# --- the stages -----------------------------------------------------------------------------------


def score_stage(out: Path, root: Path, names: tuple[str, ...], token: tuple[str, ...]) -> int:
    """The test on held-out trials. Refuses without the token, without all three datasets, when
    it has run before, without the frozen tag, and when any check before decoding fails."""
    if tuple(token) != TOKEN:
        raise PermissionError("the reserve is opened only on her word: pass --on-her-word score")
    names = nd.check_all(names, NAMED, RULING)
    target = out / "score.json.gz"
    if target.exists():
        raise PermissionError(f"the score stage has run before: {target} exists")
    ok, why, info = frozen()
    if not ok:
        raise PermissionError(f"the score stage refuses: {why}")
    clock = time.time()
    entries, rule = mc.entries(root, names)
    pre = checks(root, entries)
    if not pre["pass"]:
        raise PermissionError(f"the score stage refuses before decoding: {pre}")
    counts = [decode(e) for e in entries]
    per_session = [
        {"dataset": e["dataset"], "session": e["session"], "mouse": e["mouse"],
         "control": e["control"], "silenced": c["cells"], "other": c["other"]}
        for e, c in zip(entries, counts, strict=True)
    ]  # fmt: skip
    res = {
        "stage": "score", "frozen": why, "frozen_info": info, "datasets": list(names),
        "rule": rule, "checks": pre, "tally": tally(entries, counts), "per_session": per_session,
        "readings": readings(cells_of(entries, counts), twins_status()),
        "units_check": units_check(entries),
        "described_40_units": described_forty(cells_of(entries, counts)),
        "seconds": round(time.time() - clock, 1),
    }  # fmt: skip
    hd.write(target, res)
    return 0


def dry_run(root: Path, names: tuple[str, ...]) -> dict[str, Any]:
    """Every reserve cell's declared trials and the checks the score stage passes before its
    first decode. Nothing is decoded."""
    entries, rule = mc.entries(root, names)
    declared: dict[str, dict[str, Any]] = {}
    for e in entries:
        for cell, _side in e["labels"].values():
            c = declared.setdefault(cell, {"trials": 0, "sessions": set(), "mice": set()})
            c["trials"] += 1
            c["sessions"].add(e["session"])
            c["mice"].add(e["mouse"])
    out: dict[str, Any] = {"datasets": list(names), "rule": rule, "cells": {}}
    for cell, c in sorted(declared.items()):
        out["cells"][cell] = {"trials": c["trials"], "sessions": len(c["sessions"]),
                              "mice": len(c["mice"])}  # fmt: skip
    by: dict[str, dict[str, int]] = {}
    for e in entries:
        d = by.setdefault(e["group"], dict.fromkeys(
            ("before", "removed_as_read", "removed_by_rule", "kept", "kept_with_few_units"),
            0))  # fmt: skip
        d["before"] += len(e["labels"]) + e.get("removed_as_read", 0) + e["removed_by_rule"]
        d["removed_as_read"] += e.get("removed_as_read", 0)
        d["removed_by_rule"] += e["removed_by_rule"]
        d["kept"] += len(e["labels"])
        d["kept_with_few_units"] += e["few_units"]
    out["by_group"] = by
    late = [
        e
        for e in entries
        if e["forty"] and any(c == DESCRIBED_FORTY for c, _ in e["labels"].values())
    ]
    out["described_40_units_cell"] = {
        "cell": DESCRIBED_FORTY, "sessions": len(late), "mice": len({e["mouse"] for e in late}),
        "trials": sum(c == DESCRIBED_FORTY for e in late for c, _ in e["labels"].values()),
    }  # fmt: skip
    out["units_check"] = units_check(entries)
    chen = [e for e in entries if e["dataset"] == "chen2021"]
    out["chen_fit_half_closed"] = sum(e["fit_half_closed"] for e in chen)
    out["checks"] = checks(root, entries)
    out["frozen_check_now"] = frozen()[1]
    out["decoded"] = 0
    return out


def rehearse(root: Path, names: tuple[str, ...]) -> dict[str, Any]:
    """The decoding and the readings on read trials, checked against the kept records, then the
    controls, a one-mouse sham, and the refusals (D-389 item 10)."""
    clock = time.time()
    with gzip.open(md.OUT / "numbers.json.gz", "rt", encoding="utf-8") as fh:
        kept = json.load(fh)["sessions"]
    entries: list[dict[str, Any]] = []
    if "map2024" in names:
        entries += map_read(root)
    if "inagaki2019" in names:
        entries += inagaki_read(root)
    counts = [decode(e) for e in entries]
    cells = cells_of(entries, counts)
    log: dict[str, Any] = {"stage": "rehearsal on read trials", "datasets": list(names)}
    log["tally"] = tally(entries, counts)
    expect = {f"map_late_{site}": kept["late"][site] for site in mc.SITES}
    expect |= {f"inagaki_early_{p:g}": kept["early"][f"{p}"] for p in md.POWERS}
    same, differ = 0, []
    for name, sessions in cells.items():
        ref = {s["session"]: s for s in expect.get(name, [])}
        for s in sessions:
            r = ref.get(s["session"])
            if r is not None and r["silenced"] == s["silenced"] and r["control"] == s["control"]:
                same += 1
            else:
                differ.append(f"{name}/{s['session']}")
    log["against_records"] = {"sessions_equal": same, "sessions_differing": differ}
    # the readings, with read cells standing in for the reserve cells they share a shape with
    roles = dict(cells)
    roles["map_early_both"] = cells["inagaki_early_0.3"]  # stand-in: exercises rivals and gap
    rng = np.random.default_rng(hd.seed("mouse_drive_score", "sham role"))
    neg = negative(cells["map_late_both"], rng)
    mice = sorted({s["mouse"] for s in neg})
    one = max(mice, key=lambda m: sum(s["mouse"] == m for s in neg))
    roles["sham_SC043_late_both"] = [s for s in neg if s["mouse"] == one]
    log["roles"] = (
        "map_early_both is played by the read Inagaki 0.3 mW cell, to run the rival and"
        " difference readings, and the sham by one mouse's sessions of a negative-control draw"
        f" ({one}), to run the one-mouse path"
    )
    status = twins_status()
    first, second = readings(roles, status), readings(roles, status)
    log["readings"] = first
    log["deterministic"] = json.dumps(first, default=float) == json.dumps(second, default=float)
    log["positive_control"] = {
        name: {"drive": first["cells"][name]["drive"],
               "over_mice_t": first["cells"][name]["over_mice_t"],
               "above_zero": first["cells"][name]["above_zero"]}
        for name in ("map_late_both", "inagaki_early_0.3") if name in first["cells"]
    }  # fmt: skip
    log["described_40_units_on_a_negative_draw"] = described_forty({DESCRIBED_FORTY: neg})
    log["negative_control"] = {name: negative_run(cells[name], name)
                               for name in ("map_late_both", "inagaki_early_0.3")
                               if name in cells}  # fmt: skip
    refusals: dict[str, str] = {}
    attempts: tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...] = (
        ("without the token", names, ()),
        ("with one dataset", ("map2024",), TOKEN),
    )
    for label, asked, token in attempts:
        try:
            score_stage(OUT, root, asked, token)
            refusals[label] = "NOT refused"
        except (PermissionError, nd.UnnamedDatasetError) as e:
            refusals[label] = f"refused: {e}"
    refusals["frozen check now"] = frozen()[1]
    log["refusals"] = refusals
    log["seconds"] = round(time.time() - clock, 1)
    return log


def main(argv: list[str]) -> int:
    if len(argv) < 4 or argv[0] not in ("dry-run", "rehearse", "score"):
        print(__doc__)
        return 1
    stage, out, root = argv[0], Path(argv[1]), Path(argv[2])
    rest = argv[3:]
    token = tuple(rest[-2:]) if len(rest) >= 2 and rest[-2] == TOKEN[0] else ()
    names = nd.check(tuple(rest[: len(rest) - len(token)]), NAMED, RULING)
    if stage == "score":
        return score_stage(out, root, names, token)
    res = dry_run(root, names) if stage == "dry-run" else rehearse(root, names)
    out.mkdir(parents=True, exist_ok=True)
    target = out / ("dry_run.json" if stage == "dry-run" else "rehearsal.json")
    target.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "readings"}, indent=1, default=float))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
