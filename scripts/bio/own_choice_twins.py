"""Planted twins for the own-choice share (D-387), the table in `prereg/bio_goal_test_v2.md`.

Each twin is planted at the level of the projections, on the real sessions' structure as the
mouse run recorded it: each present session's read-half counts per side, its two values and its
pooled spread, and its incorrect-trial count. A twin draws fresh read-half correct trials about
the two true values, so the input and behaviour values and the separation are estimated again in
every twin, draws each mouse's true share about the planted share with a mouse effect, draws the
incorrect trials at that share of the way from the input value to the behaviour value, and reads
them with the recipe's own functions. The axis is not refitted: its noise moves a session's true
separation, which the twins vary directly. The kinds twins pair a planted own-choice share with a
planted drive share on the late 000363 both-ALM reserve counts and record the fixed calls. No data
file is opened: the inputs are the record of the mouse run and the reserve's counts.

After D-389 item 9 the twins are planted on the fixed recipe: the axis with the mean rate removed
(9a), and in 000363 the state of both hemispheres together beside the drive share of removing both
(9b). The kinds twin calls the drive share with its registered interval over mice and draws each
mouse's drive about the planted one with the spread between mice at 0, at the weighted estimate
and at the unweighted one (D-390 item 1), and the bar for a planted copy and a planted goal in use
is 80% (D-389 9e).

    uv run python scripts/bio/own_choice_twins.py run [OUT] [MOUSE_RECORD]
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd
import mouse_drive_twins as mdt
import own_choice as oc

from intention.bio.data.registry import REPO_ROOT

OUT = REPO_ROOT / "reports" / "bio" / "own_choice" / "twins_run3"
RECORD = REPO_ROOT / "reports" / "bio" / "own_choice" / "run3" / "mouse_numbers.json.gz"
#: The axis the twins take their sessions' shapes from, the fixed recipe's (D-389 9a).
AXIS = "rate removed"
TWINS = 200
#: The states the twins are planted on, one per dataset, the labelled plan state.
CELLS = (
    ("inagaki2019", "fixed delay", "ALM"),
    ("finkelstein2021", "task", "ALM left"),
    ("map2024", "late-light sessions", "left ALM"),
    ("chen2021", "standard", "left ALM"),
    ("map2024", "late-light sessions", oc.BOTH),
)
#: The own-choice cell the kinds twin pairs with the late both-ALM drive cells: same task, same
#: part of the delay, same state (D-389 9b, 9c).
KINDS_CELL = ("map2024", "late-light sessions", oc.BOTH)
KIND_BAR = 0.8  # D-389 9e
MOUSE_EFFECT = 0.15  # the spread of the mice's true shares about the planted one (review S4, S10)
TOL = 0.05
POINT_BAR = 0.85
COVER_NOMINAL = 0.95
REFUSE_BAR = 0.9
FALSE_HIGH_UPPER = 0.10
#: The threshold twin the statistics review asked for (S9, S10): a true share of 0.5 at three
#: separations and three mouse counts, three sessions a mouse.
EDGE_D = (0.4, 0.6, 2.0)
EDGE_MICE = (3, 5, 7)
EDGE_SESSIONS = 3
#: Planted (own choice, drive) pairs: the three kinds far from the thresholds, then pairs at the
#: thresholds (statistics review S24, behaviour review on seed 8).
KINDS = (
    (0.8, 0.3, "goal in use"),
    (0.8, 0.0, "copy"),
    (0.2, 0.0, "input follower"),
    (0.5, 0.3, None),
    (0.8, 0.1, None),
    (0.6, 0.2, None),
    (0.55, 0.12, None),
    (0.45, 0.08, None),
)


def shapes(
    record: dict[str, Any], dataset: str, task: str, state: str, axis: str = AXIS
) -> list[dict[str, Any]]:
    """Per present session on ``axis``: mouse, read-half counts, the two values, the pooled spread
    and the incorrect counts, from the mouse run's record."""
    out = []
    for r in record["sessions"]:
        if r["dataset"] != dataset or r["task"] != task:
            continue
        for s in r["states"]:
            if s.get("name") != state or "refused" in s or axis not in s:
                continue
            v = s[axis]["late"]["separation"]
            if not v["present"] or not s[axis]["late"].get("shares"):
                continue
            gap = v["v_right"] - v["v_left"]
            out.append(
                {
                    "mouse": r["mouse"],
                    "n_left": v["n_left"],
                    "n_right": v["n_right"],
                    "v_left": v["v_left"],
                    "v_right": v["v_right"],
                    "sd": gap / v["d"] if v["d"] > 0 else abs(gap),
                    "n_err": s[axis]["late"]["shares"]["n"],
                    "err_left": s["trials"]["incorrect_by_instruction"]["left"],
                }
            )
    return out


def d_of(sh: dict[str, Any]) -> float:
    return float((sh["v_right"] - sh["v_left"]) / sh["sd"])


def scale_to(shs: list[dict[str, Any]], d: float) -> float:
    """The gap scale that sets the cell's median true separation to ``d``."""
    return d / max(float(np.median([d_of(s) for s in shs])), 1e-9)


def twin_session(
    sh: dict[str, Any], planted: float, rng: np.random.Generator, *, d_scale: float = 1.0,
    n_err: int | None = None, early_planted: float | None = None, with_null: bool = False,
) -> dict[str, Any]:  # fmt: skip
    """One session's twin as a row ``oc.pool`` reads: read-half projections drawn about the two
    true values (their gap scaled by ``d_scale``), incorrect trials at ``planted`` of the way from
    the input value to the behaviour value, and the shuffled-label floor when asked for."""
    mid = (sh["v_left"] + sh["v_right"]) / 2
    half = (sh["v_right"] - sh["v_left"]) / 2 * d_scale
    vl, vr = mid - half, mid + half
    read = {
        "left": rng.normal(vl, sh["sd"], sh["n_left"]),
        "right": rng.normal(vr, sh["sd"], sh["n_right"]),
    }
    v = oc.separation(read["left"], read["right"])
    n = sh["n_err"] if n_err is None else min(n_err, sh["n_err"])
    n_l = round(n * sh["err_left"] / max(sh["n_err"], 1))
    instructed = np.array(["left"] * n_l + ["right"] * (n - n_l))
    actual = np.where(instructed == "left", "right", "left")
    v_in = np.where(instructed == "left", vl, vr)
    v_beh = np.where(instructed == "left", vr, vl)
    x = rng.normal(v_in + planted * (v_beh - v_in), sh["sd"])
    late: dict[str, Any] = {"separation": v}
    if n >= oc.MIN_ERRORS:
        s = oc.shares_of(x, instructed, actual, v)
        late["shares"] = as_shares(s, instructed)
        if with_null:
            late["null"] = oc.shuffled_null(read, n, v, rng)
    early: dict[str, Any] = {"separation": v}
    if early_planted is not None and n >= oc.MIN_ERRORS:
        xe = rng.normal(v_in + early_planted * (v_beh - v_in), sh["sd"])
        early["shares"] = as_shares(oc.shares_of(xe, instructed, actual, v), instructed)
    return {"mouse": sh["mouse"], "state": {"late": late, "early": early}}


def as_shares(s: np.ndarray, instructed: np.ndarray) -> dict[str, Any]:
    """A session's shares the way the recipe records them, per instructed side."""
    return {
        "mean": float(s.mean()),
        "n": int(s.size),
        "by_instruction": {k: float(s[instructed == k].mean()) for k in oc.SIDES
                           if (instructed == k).any()},
        "by_instruction_n": {k: int((instructed == k).sum()) for k in oc.SIDES},
    }  # fmt: skip


def one_twin(
    shs: list[dict[str, Any]], planted: float, rng: np.random.Generator, **kw: Any
) -> list[dict[str, Any]]:
    """Every session of one twin, each mouse at its own true share about the planted one."""
    mice = sorted({s["mouse"] for s in shs})
    own = dict(zip(mice, rng.normal(planted, MOUSE_EFFECT, len(mice)), strict=True))
    return [twin_session(sh, float(own[sh["mouse"]]), rng, **kw) for sh in shs]


def read_twin(rows: list[dict[str, Any]], name: str) -> dict[str, Any] | None:
    """The recipe's reading of one twin: the state's presence rule (the median d over every
    session, then the sessions and mice that pass with enough errors), then the pool."""
    present = oc._present(rows, "state")
    d_all = float(np.median([r["state"]["late"]["separation"]["d"] for r in rows]))
    if len(present) < oc.MIN_SESSIONS or len({r["mouse"] for r in present}) < oc.MIN_MICE:
        return None
    if not d_all >= oc.D_MIN:
        return None
    out = oc.pool(present, "state", "late", name)
    out["present"] = len(present)
    out["refused"] = len(rows) - len(present)
    if any(r["state"]["early"].get("shares") for r in present):
        out["early"] = oc.pool(present, "state", "early", name)
    return out


def summarise(reads: list[dict[str, Any]], planted: float, twins: int) -> dict[str, Any]:
    out: dict[str, Any] = {"read": len(reads), "too_thin": 1 - len(reads) / twins}
    if not reads:
        return out
    pts = np.array([r["share"] for r in reads])
    ivs = [r["over_mice"] for r in reads if r["over_mice"]]
    cover = sum(iv[0] <= planted <= iv[1] for iv in ivs)
    high = sum(oc.call(r) == "high" for r in reads)
    out |= {
        "mean": float(pts.mean()),
        "bias": float(pts.mean() - planted),
        "within_tol": float(np.mean(np.abs(pts - planted) <= TOL)),
        "within_0.1": float(np.mean(np.abs(pts - planted) <= 0.1)),
        "covers_over_mice": cover / len(ivs) if ivs else None,
        "covers_wilson": mdt.wilson(cover, len(ivs)) if ivs else None,
        "width_over_mice": float(np.mean([iv[1] - iv[0] for iv in ivs])) if ivs else None,
        "refusal_share": float(
            np.mean([r["refused"] / (r["refused"] + r["present"]) for r in reads])
        ),
        "calls": {
            c: float(np.mean([oc.call(r) == c for r in reads]))
            for c in ("high", "low", "undecided")
        },
        "false_high_wilson": mdt.wilson(high, len(reads)),
    }  # fmt: skip
    nulls = [r["null"] for r in reads if "null" in r]
    if nulls:
        out["floor_mean"] = float(np.mean([n["mean"] for n in nulls]))
        out["floor_width"] = float(np.mean([n["interval"][1] - n["interval"][0] for n in nulls]))
        out["floor_upper_above_0.1"] = float(np.mean([n["fails"] for n in nulls]))
    early = [r["early"]["share"] for r in reads if "early" in r]
    if early:
        out["early_mean"] = float(np.mean(early))
    return out


def arm(
    cell: tuple[str, str, str], shs: list[dict[str, Any]], twin: str, planted: float, **kw: Any
) -> dict[str, Any]:
    name = f"{'/'.join(cell)}/{twin}/{planted}"
    rng = np.random.default_rng(hd.seed("own_choice_twins", name))
    reads = []
    for _ in range(TWINS):
        got = read_twin(one_twin(shs, planted, rng, **kw), name)
        if got is not None:
            reads.append(got)
    head = {"cell": "/".join(cell), "twin": twin, "planted": planted, "twins": TWINS}
    return head | {"sessions": len(shs)} | summarise(reads, planted, TWINS)


def edge_shape(base: list[dict[str, Any]], d: float) -> dict[str, Any]:
    """A median session of the base cell at a true separation of ``d``."""
    n_left = int(np.median([s["n_left"] for s in base]))
    n_right = int(np.median([s["n_right"] for s in base]))
    n_err = int(np.median([s["n_err"] for s in base]))
    return {"n_left": n_left, "n_right": n_right, "v_left": -d / 2, "v_right": d / 2, "sd": 1.0,
            "n_err": n_err, "err_left": n_err // 2}  # fmt: skip


def edge_twins(base: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A true share of exactly 0.5 at each separation and mouse count: bias, coverage and the
    false "high" rate with its Wilson upper end (statistics review, the one twin insisted on)."""
    out = []
    for d in EDGE_D:
        for m in EDGE_MICE:
            sh = edge_shape(base, d)
            shs = [sh | {"mouse": f"m{i}"} for i in range(m) for _ in range(EDGE_SESSIONS)]
            name = f"edge/{d}/{m}"
            rng = np.random.default_rng(hd.seed("own_choice_twins", name))
            reads = [r for _ in range(TWINS) if (r := read_twin(one_twin(shs, 0.5, rng), name))]
            row = {"d": d, "mice": m, "sessions": len(shs)} | summarise(reads, 0.5, TWINS)
            out.append(row)
    return out


def kinds_twin(
    shs: list[dict[str, Any]], late_cells: list[dict[str, Any]], between: float = 0.0,
    pairs: tuple[tuple[float, float, str | None], ...] = KINDS,
) -> list[dict[str, Any]]:  # fmt: skip
    """Planted pairs of own-choice share and drive share, called by the fixed thresholds: own
    choice on the cell's sessions, the drive share on the late 000363 both-ALM reserve counts with
    each mouse's drive drawn about the planted one with spread ``between``, called on the
    registered interval over mice (D-389 item 2)."""
    out = []
    mice = np.array([r["mouse"] for r in late_cells])
    for own, drive, want in pairs:
        rng = np.random.default_rng(hd.seed("own_choice_twins", "kinds", own, drive, between))
        kinds: dict[str, int] = {}
        n = 0
        for _ in range(TWINS):
            got = read_twin(one_twin(shs, own, rng), "kinds")
            if got is None:
                continue
            n += 1
            iv = mdt.read(mdt.twin(late_cells, drive, rng, between), mice, rng)["over_mice_t"]
            own_call = oc.call(got)
            drive_call = "high" if iv[0] > 0.1 else "low" if iv[1] < 0.1 else "undecided"
            kind = (
                "goal in use" if own_call == "high" and drive_call == "high"
                else "copy" if own_call == "high" and drive_call == "low"
                else "input follower" if own_call == "low"
                else "undecided"
            )  # fmt: skip
            kinds[kind] = kinds.get(kind, 0) + 1
        share = {k: v / max(n, 1) for k, v in sorted(kinds.items())}
        row = {"own": own, "drive": drive, "between": between, "want": want, "twins": n,
               "kinds": share}  # fmt: skip
        if want:
            row["called"] = share.get(want, 0.0)
        out.append(row)
    return out


def judge(
    arms: list[dict[str, Any]], kinds: list[dict[str, Any]], edge: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    rows = []
    for a in arms:
        t = a["twin"]
        label = f"{a['cell']} {t} {a['planted']}"
        if t == "fading":
            rows.append({"arm": label, "rule": "the state refused in 90% of twins",
                         "pass": a["too_thin"] >= REFUSE_BAR})  # fmt: skip
            continue
        if "mean" not in a:
            rows.append({"arm": label, "rule": "a number", "pass": False})
            continue
        cov = a["covers_wilson"]
        if t in ("full own choice", "input follower", "half way", "small denominator"):
            ok = a["within_0.1"] >= POINT_BAR and cov is not None and cov[1] >= COVER_NOMINAL
            rule = "point within 0.1 in 85%, coverage consistent with 95%"
        elif t == "few trials":
            ok, rule = a["within_0.1"] >= POINT_BAR, "point within 0.1 in 85%"
        elif t == "shuffled labels":
            rows.append({"arm": label, "rule": "the floor, reported", "pass": None})
            continue
        else:  # movement, the arithmetic of the two windows
            ok = abs(a.get("early_mean", 1.0)) <= 0.1 and abs(a["mean"] - 1.0) <= 0.1
            rule = "late near 1, early near 0"
        rows.append({"arm": label, "rule": rule, "pass": bool(ok)})
    for k in kinds:
        if k["want"]:
            rows.append({"arm": f"kinds own {k['own']} drive {k['drive']} spread {k['between']}",
                         "rule": f"called {k['want']} in {KIND_BAR:.0%}",
                         "pass": k["called"] >= KIND_BAR})  # fmt: skip
    for e in edge:
        fh = e.get("false_high_wilson")
        rows.append({"arm": f"edge 0.5, d {e['d']}, {e['mice']} mice",
                     "rule": "false high, Wilson upper end at most 10%",
                     "pass": None if fh is None else fh[1] <= FALSE_HIGH_UPPER})  # fmt: skip
    return rows


def run(record_path: Path) -> dict[str, Any]:
    clock = time.time()
    with gzip.open(record_path, "rt", encoding="utf-8") as fh:
        record = json.load(fh)
    arms: list[dict[str, Any]] = []
    cells_used = {}
    for cell in CELLS:
        shs = shapes(record, *cell)
        cells_used["/".join(cell)] = {
            "sessions": len(shs),
            "mice": len({s["mouse"] for s in shs}),
            "d_median": float(np.median([d_of(s) for s in shs])) if shs else None,
        }
        if len(shs) < oc.MIN_SESSIONS:
            continue
        arms += [
            arm(cell, shs, "full own choice", 1.0),
            arm(cell, shs, "input follower", 0.0),
            arm(cell, shs, "half way", 0.5),
            arm(cell, shs, "fading", 1.0, d_scale=scale_to(shs, 0.2)),
            arm(cell, shs, "few trials", 1.0, n_err=oc.MIN_ERRORS),
            arm(cell, shs, "small denominator", 0.8, d_scale=scale_to(shs, 0.6)),
            arm(cell, shs, "shuffled labels", 1.0, with_null=True),
            arm(cell, shs, "movement", 1.0, early_planted=0.0),
        ]
        print(f"{'/'.join(cell)}: {len(shs)} sessions, {round(time.time() - clock)} s", flush=True)
    edge = edge_twins(shapes(record, *CELLS[0]))
    print(f"edge: {round(time.time() - clock)} s", flush=True)
    late_cells = mdt.map_cells().get("map_late_both", [])
    both = shapes(record, *KINDS_CELL)  # 000363 late-light both ALM, beside the late drive cells
    spread = mdt.spreads()
    kinds: list[dict[str, Any]] = []
    if both and late_cells:
        kinds = kinds_twin(both, late_cells)
        wanted = tuple(k for k in KINDS if k[2] in ("copy", "goal in use"))
        for between in (spread["weighted"], spread["unweighted"]):
            kinds += kinds_twin(both, late_cells, between, wanted)
    print(f"kinds: {round(time.time() - clock)} s", flush=True)
    return {
        "design": {"twins": TWINS, "mouse_effect": MOUSE_EFFECT, "edge_d": EDGE_D,
                   "edge_mice": EDGE_MICE, "edge_sessions": EDGE_SESSIONS,
                   "record": "/".join(record_path.parts[-2:]), "axis": AXIS,
                   "kinds_cell": "/".join(KINDS_CELL),
                   "kind_bar": KIND_BAR, "spread": {k: v for k, v in spread.items()
                                                    if k != "by_cell"}},
        "cells": cells_used,
        "arms": arms,
        "edge": edge,
        "kinds": kinds,
        "judge": judge(arms, kinds, edge),
        "seconds": round(time.time() - clock, 1),
    }  # fmt: skip


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "run":
        print(__doc__)
        return 1
    out = Path(argv[1]) if len(argv) > 1 else OUT
    record = Path(argv[2]) if len(argv) > 2 else RECORD
    res = run(record)
    hd.write(out / "numbers.json.gz", res)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    for j in res["judge"]:
        verdict = "seen" if j["pass"] is None else "pass" if j["pass"] else "fail"
        print(f"{verdict}  {j['arm']}  ({j['rule']})")
    print(f"{res['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
