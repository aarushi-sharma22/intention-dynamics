"""Twin power check for the registered mouse drive share on the unseen-trials reserve (D-385).

The reserve's cells, with their per-session trial counts from bookkeeping alone (labels and
counts, D-325), are given planted twins: each session's control trials and silenced trials are
drawn as binomial counts at a control rate with session spread and a silenced rate set by a
planted drive share. The recipe of ``mouse_drive.py`` then reads each twin, and the check reports
how often the interval excludes zero at each planted value, how often it covers the planted value,
its width, and for the early against late ordering how often a planted gap is found and how often a
null gap is called. No outcome is read: the MAP counts come from
``reports/bio/prediction_split/unseen_trials.json`` and the Inagaki counts from the open label
fields of the sessions D-131 did not read.

    uv run python scripts/bio/mouse_drive_twins.py run [OUT] [PROCESSED_ROOT]
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd
import mouse_drive as md

from intention.bio.data import format as fmt
from intention.bio.data import lock
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT

UNSEEN = REPO_ROOT / "reports" / "bio" / "prediction_split" / "unseen_trials.json"
OUT = REPO_ROOT / "reports" / "bio" / "mouse_drive" / "twins"
TWINS = 200
PLANTED = (0.0, 0.1, 0.2, 0.3)
GAPS = (0.0, 0.15, 0.3)
#: Control correct share among responded trials and the responded share, from the read data
#: (``mouse_drive.py``: MAP late fit-half undisturbed 0.820 and 661 of 894 silenced trials
#: responded, Inagaki 0.788 and 483 of 503).
SHAPE = {
    "map2024": {"control": 0.82, "responded": 0.74, "spread": 0.06},
    "inagaki2019": {"control": 0.79, "responded": 0.95, "spread": 0.06},
}
POWER_BAR = 0.80
FALSE_ALARM_UPPER = 0.10
COVERAGE_BAR = 0.85


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    z = 1.96
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return float(centre - half), float(centre + half)


# --- the reserve's cells -----------------------------------------------------------------------


def map_cells() -> dict[str, list[dict[str, Any]]]:
    """The MAP reserve by protocol and site: per session its mouse, silenced count and control
    count (the fit half's undisturbed trials, whose outcomes are open)."""
    rows = json.loads(UNSEEN.read_text(encoding="utf-8"))["map2024"]
    cells: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        protocol = {"early light": "early", "late light": "late"}.get(r["protocol"])
        if protocol is None or (protocol == "late" and r["scored_d264"]):
            continue
        for site in ("alm_both", "alm_left", "alm_right"):
            n = int(r["score_silenced"][site])
            if n == 0:
                continue
            cells.setdefault(f"map_{protocol}_{site[4:]}", []).append(
                {
                    "session": r["session"],
                    "mouse": r["mouse"],
                    "silenced": n,
                    "control": int(r["undisturbed"]["fit"]),
                    "dataset": "map2024",
                }
            )
    return cells


def inagaki_cells(root: Path) -> dict[str, list[dict[str, Any]]]:
    """Inagaki's reserve: the score-half trials D-131 did not read, both ALM at 0.2 or 0.3 mW in
    the fixed-delay task, per session with the session's undisturbed count. Label fields only."""
    import gzip  # noqa: PLC0415

    from intention.bio.fit import analysis_set  # noqa: PLC0415

    with gzip.open(md.INAGAKI_RECORD, "rt", encoding="utf-8") as fh:
        read = {s["session"] for s in json.load(fh)["sessions"]}
    cells: dict[str, list[dict[str, Any]]] = {}
    for npz in sorted((root / "inagaki2019").glob("*.npz")):
        session = fmt.read_session(npz)
        sid = session.sidecar.session_id
        t = session.trials
        halves = lock.listed("inagaki2019", sid)
        score = np.array([halves.get(int(i)) == "score" for i in t["trial_id"]], dtype=bool)
        if sid in read:
            score[analysis_set.build(session).rows["score half"]] = False
        site = np.asarray(t["perturbation_site"]) == "alm_both"
        label = np.asarray(t["perturbation_label_raw"])
        fixed = np.array(["half_delay" in x and "dd_" not in x for x in label], dtype=bool)
        power = np.asarray(t["perturbation_power"], dtype=float)
        control = int((~np.asarray(t["perturbed"], dtype=bool)).sum())
        for p in md.POWERS:
            n = int((score & site & fixed & np.isclose(power, p)).sum())
            if n == 0:
                continue
            cells.setdefault(f"inagaki_early_{p}", []).append(
                {
                    "session": sid,
                    "mouse": session.sidecar.subject_id,
                    "silenced": n,
                    "control": control,
                    "dataset": "inagaki2019",
                }
            )
    return cells


def describe(cells: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    return {
        name: {
            "sessions": len(rows),
            "mice": len({r["mouse"] for r in rows}),
            "silenced": sum(r["silenced"] for r in rows),
            "control": sum(r["control"] for r in rows),
        }
        for name, rows in cells.items()
    }


# --- the twins ----------------------------------------------------------------------------------


def twin(rows: list[dict[str, Any]], planted: float, rng: np.random.Generator) -> np.ndarray:
    """Per session, the four counts a twin yields: control responded and correct, silenced
    responded and correct."""
    shape = SHAPE[rows[0]["dataset"]]
    out = np.zeros((len(rows), 4), dtype=np.int64)
    for i, r in enumerate(rows):
        c = float(np.clip(rng.normal(shape["control"], shape["spread"]), 0.55, 0.98))
        s = c - planted * (c - md.CHANCE)
        rc = int(rng.binomial(r["control"], shape["responded"]))
        rs = int(rng.binomial(r["silenced"], shape["responded"]))
        out[i] = (rc, rng.binomial(rc, c), rs, rng.binomial(rs, s))
    return out


def drive_of(counts: np.ndarray) -> float:
    """D-376's drive share from pooled counts, columns as ``twin`` lays them out."""
    rc, cc, rs, cs = counts.sum(axis=0)
    c, s = cc / max(rc, 1), cs / max(rs, 1)
    return float((c - s) / (c - md.CHANCE)) if c > md.CHANCE else float("nan")


def read(counts: np.ndarray, mice: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    """The twin read: the point, the interval over sessions and over mice."""
    n = counts.shape[0]
    point = drive_of(counts)
    idx = rng.integers(0, n, (md.RESAMPLES, n))
    draws = np.array([drive_of(counts[row]) for row in idx])
    draws = draws[np.isfinite(draws)]
    over_sessions = np.percentile(draws, [2.5, 97.5]).tolist()
    labels = np.unique(mice)
    picks = rng.integers(0, labels.size, (md.RESAMPLES, labels.size))
    cluster = []
    for row in picks:
        rows = np.concatenate([np.flatnonzero(mice == labels[j]) for j in row])
        cluster.append(drive_of(counts[rows]))
    cl = np.array(cluster)
    cl = cl[np.isfinite(cl)]
    over_mice = np.percentile(cl, [2.5, 97.5]).tolist()
    return {"point": point, "over_sessions": over_sessions, "over_mice": over_mice}


def excludes_zero(iv: list[float]) -> bool:
    return iv[0] > 0 or iv[1] < 0


def covers(iv: list[float], value: float) -> bool:
    return iv[0] <= value <= iv[1]


def arm(name: str, rows: list[dict[str, Any]], planted: float) -> dict[str, Any]:
    rng = np.random.default_rng(hd.seed("mouse_drive_twins", name, planted))
    mice = np.array([r["mouse"] for r in rows])
    reads = [read(twin(rows, planted, rng), mice, rng) for _ in range(TWINS)]
    out: dict[str, Any] = {"cell": name, "planted": planted, "twins": TWINS}
    for key in ("over_sessions", "over_mice"):
        ex = sum(excludes_zero(r[key]) for r in reads)
        cov = sum(covers(r[key], planted) for r in reads)
        out[key] = {
            "excludes_zero": ex / TWINS,
            "excludes_zero_interval": wilson(ex, TWINS),
            "covers": cov / TWINS,
            "width": float(np.mean([r[key][1] - r[key][0] for r in reads])),
        }
    out["mean_point"] = float(np.mean([r["point"] for r in reads]))
    return out


def ordering(
    name: str, late: list[dict[str, Any]], early: list[dict[str, Any]], gap: float
) -> dict[str, Any]:
    """Late planted at 0.3 and early at 0.3 less ``gap``: how often the difference's interval
    over sessions excludes zero."""
    rng = np.random.default_rng(hd.seed("mouse_drive_twins", name, gap))
    found = 0
    widths = []
    for _ in range(TWINS):
        a, b = twin(late, 0.3, rng), twin(early, 0.3 - gap, rng)
        ia = rng.integers(0, a.shape[0], (md.RESAMPLES, a.shape[0]))
        ib = rng.integers(0, b.shape[0], (md.RESAMPLES, b.shape[0]))
        d = np.array([drive_of(a[x]) - drive_of(b[y]) for x, y in zip(ia, ib, strict=True)])
        d = d[np.isfinite(d)]
        lo, hi = np.percentile(d, [2.5, 97.5])
        found += bool(lo > 0 or hi < 0)
        widths.append(float(hi - lo))
    return {
        "arm": name,
        "gap": gap,
        "twins": TWINS,
        "found": found / TWINS,
        "found_interval": wilson(found, TWINS),
        "width": float(np.mean(widths)),
    }


def judge(arms: list[dict[str, Any]], orders: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each arm against the bars: at a planted 0 the share of intervals excluding zero has an
    upper end at or below 10%, at a planted value at or above 0.2 the share reaches 80%, and
    coverage reaches 85%. The ordering arms the same, the null gap and the planted gaps."""
    rows = []
    for a in arms:
        s = a["over_sessions"]
        if a["planted"] == 0:
            ok = s["excludes_zero_interval"][1] <= FALSE_ALARM_UPPER
            rule = "false alarm upper end at or below 10%"
        else:
            ok = s["excludes_zero"] >= POWER_BAR and s["covers"] >= COVERAGE_BAR
            rule = "power 80% and coverage 85%"
        rows.append({"arm": f"{a['cell']} at {a['planted']}", "rule": rule, "pass": bool(ok)})
    for o in orders:
        if o["gap"] == 0:
            ok = o["found_interval"][1] <= FALSE_ALARM_UPPER
            rule = "false alarm upper end at or below 10%"
        else:
            ok = o["found"] >= POWER_BAR
            rule = "power 80%"
        rows.append({"arm": f"{o['arm']} gap {o['gap']}", "rule": rule, "pass": bool(ok)})
    return rows


def run(root: Path) -> dict[str, Any]:
    clock = time.time()
    cells = {**map_cells(), **inagaki_cells(root)}
    arms = [arm(name, rows, p) for name, rows in cells.items() for p in PLANTED]
    orders = [
        ordering(
            "map_late_both_less_map_early_both", cells["map_late_both"], cells["map_early_both"], g
        )
        for g in GAPS
    ]
    orders += [
        ordering(
            "map_late_both_less_inagaki_0.3", cells["map_late_both"], cells["inagaki_early_0.3"], g
        )
        for g in GAPS
    ]
    return {
        "cells": describe(cells),
        "sessions": cells,
        "arms": arms,
        "ordering": orders,
        "judge": judge(arms, orders),
        "shape": SHAPE,
        "twins": TWINS,
        "seconds": round(time.time() - clock, 1),
    }


def print_summary(res: dict[str, Any]) -> None:
    for name, c in res["cells"].items():
        print(
            f"{name}: {c['sessions']} sessions, {c['mice']} mice,"
            f" {c['silenced']} silenced, {c['control']} control"
        )
    for a in res["arms"]:
        s, m = a["over_sessions"], a["over_mice"]
        print(
            f"{a['cell']} planted {a['planted']}: mean {a['mean_point']:.3f},"
            f" over sessions excludes 0 {s['excludes_zero']:.3f} covers {s['covers']:.3f}"
            f" width {s['width']:.3f}, over mice excludes 0 {m['excludes_zero']:.3f}"
            f" covers {m['covers']:.3f} width {m['width']:.3f}"
        )
    for o in res["ordering"]:
        print(f"{o['arm']} gap {o['gap']}: found {o['found']:.3f} width {o['width']:.3f}")
    for j in res["judge"]:
        print(f"{'pass' if j['pass'] else 'fail'}  {j['arm']}  ({j['rule']})")
    print(f"{res['seconds']} s")


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "run":
        print(__doc__)
        return 1
    out = Path(argv[1]) if len(argv) > 1 else OUT
    root = Path(argv[2]) if len(argv) > 2 else PROCESSED_ROOT
    res = run(root)
    hd.write(out / "numbers.json.gz", res)
    out.mkdir(parents=True, exist_ok=True)
    summary = {k: v for k, v in res.items() if k != "sessions"}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=float) + "\n")
    print_summary(res)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
