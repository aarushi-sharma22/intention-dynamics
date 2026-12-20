"""Twin power check for the registered mouse drive share on held-out trials (D-385).

The reserve's cells, with their per-session trial counts from label fields alone, kept by the read
cells' rules on the behaviour and the light (``mouse_drive_cells``, threat review of 12 December
2026), are given planted twins: each session's control trials and silenced trials are drawn as
binomial counts at a control rate with session spread and a silenced rate set by a planted drive
share. The recipe of ``mouse_drive.py`` then reads each twin, and the check reports how often the
interval excludes zero at each planted value, how often it covers the planted value, its width, and
for each difference between cells how often a planted gap is found and how often a null gap is
called, under the percentile interval and the t interval (D-389 item 4). Spread arms give each mouse
its own drive share around the planted value, at the spread between mice the read cells give (D-389
item 2), each mouse's draw re-centred so the silenced share's bounds do not move the planted value
(statistics review S4). The rival arm plants 000363's early two sided cell at each of its two rival
predictions, at both spreads, and counts which the registered interval covers (D-389 item 3b). The
lower orderings twin each one sided cell with its two sided cell on shared sessions and control
trials, read on the paired interval (statistics review S2). SC043's light trials formed a described
sham cell (D-389 item 8), whose arms the record keeps and which D-397 removed. For each cell, the
mice it shares with a read drive cell and with the own-choice read are counted from the kept
records (D-389 item 3e). No outcome is read.

    uv run python scripts/bio/mouse_drive_twins.py run OUT PROCESSED_ROOT DATASET [DATASET ...]

Each run names its datasets from those D-385 and D-388 item 3 named, map2024, inagaki2019 and
chen2021, and refuses any other (D-389 item 1).
"""

from __future__ import annotations

import functools
import gzip
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd
import mouse_drive as md
import named_datasets as nd

from intention.bio.data.registry import REPO_ROOT

UNSEEN = REPO_ROOT / "reports" / "bio" / "prediction_split" / "unseen_trials.json"
#: 000363's mice that are not VGAT-ChR2-EYFP, by the Cell paper's Table 1 as the data card and
#: `reports/bio/map2024_nuisance_late.md` give it. They leave the drive cells (instrument review
#: I11). SC043, with no opsin, formed a described sham cell (D-389 item 8), removed from the
#: drive test's cells under D-397, since it held SC043's 107 trials marked for D-259.
NOT_VGAT = {
    "479149": "SC045, GtACR1",
    "441666": "SC013, Sst-Cre x Ai32",
}
SHAM = {"479121": "SC043, no opsin"}
NAMED = ("map2024", "inagaki2019", "chen2021")
RULING = "D-385 and D-388 item 3"
OWN_CHOICE = tuple(
    REPO_ROOT / "reports" / "bio" / "own_choice" / run / "mouse_numbers.json.gz"
    for run in ("run1", "run2")
)
OUT = REPO_ROOT / "reports" / "bio" / "mouse_drive" / "twins"
TWINS = 1000
PLANTED = (0.0, 0.1, 0.2, 0.3)
#: The differences: the first cell planted at LATE_AT plus a gap, the second at LATE_AT. The
#: rivals' gap is 0.55, rival A's 0.85 less the late cell's 0.30 (D-389 items 3 and 4).
LATE_AT = 0.3
GAPS = (0.0, 0.15, 0.3, 0.55)
RIVAL_GAP = 0.55
PAIRS = (
    ("map_early_both_less_map_late_both", "map_early_both", "map_late_both"),
    ("chen_early_standard_both_less_map_late_both", "chen_early_standard_both", "map_late_both"),
    ("inagaki_early_0.3_less_map_late_both", "inagaki_early_0.3", "map_late_both"),
)
#: The rival predictions for 000363's early two sided cell (D-389 item 3b).
RIVALS = {"A": 0.85, "B": 0.30}
#: Planted values for the spread arms, at the weighted spread and at the unweighted stress spread.
#: D-390 item 1 asks for the power of every cell under both, so both take the same values, and
#: each cell's own predictions join them.
SPREAD_AT = (0.0, 0.1, 0.2, 0.3)
STRESS_AT = (0.0, 0.1, 0.2, 0.3)
#: Each cell's numeric predictions (D-389 item 3). 000363's one sided cells predict only an
#: ordering below the two sided cell, so they have no number to power.
PREDICTION: dict[str, tuple[float, ...]] = {
    "map_early_both": (0.85, 0.30),
    "map_late_both": (0.30,),
    "inagaki_early_0.2": (0.20,),
    "inagaki_early_0.3": (0.30,),
    "chen_early_standard_both": (0.85,),
    "chen_early_reversed_both": (0.85,),
    **{f"chen_early_{m}_{h}": (0.20,) for m in ("standard", "reversed") for h in ("left", "right")},
}
#: Control correct share among responded trials and the responded share, from the read data
#: (``mouse_drive.py``: MAP late fit-half undisturbed 0.820 and 661 of 894 silenced trials
#: responded, Inagaki 0.788 and 483 of 503).
SHAPE = {
    "map2024": {"control": 0.82, "responded": 0.74, "spread": 0.06},
    "inagaki2019": {"control": 0.79, "responded": 0.95, "spread": 0.06},
    # Chen's open undisturbed outcomes: 27,075 correct and 6,228 incorrect, 0.81, the responded
    # share taken as Inagaki's since Chen's silenced responses are closed
    "chen2021": {"control": 0.81, "responded": 0.95, "spread": 0.06},
}
#: Chen's tasks for the drive cells: the standard mapping (the standard task and the reversed
#: tactile task, identical by construction, D-162) and the reversed mappings, kept apart.
CHEN_MAPPING = {
    "standard": "standard",
    "reversed tactile (standard mapping)": "standard",
    "fully reversed": "reversed",
    "reversed contingency": "reversed",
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
    """The MAP reserve by protocol and site from the bookkeeping, before any trial rule: per
    session its mouse, silenced count and control count. Kept for ``own_choice_twins`` (D-389
    item 9e), which planted on it. The drive test's cells come from ``mouse_drive_cells``."""
    rows = json.loads(UNSEEN.read_text(encoding="utf-8"))["map2024"]
    cells: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        protocol = {"early light": "early", "late light": "late"}.get(r["protocol"])
        if protocol is None or (protocol == "late" and r["scored_d264"]):
            continue
        if r["mouse"] in NOT_VGAT:
            continue
        prefix = "sham_SC043" if r["mouse"] in SHAM else "map"
        for site in ("alm_both", "alm_left", "alm_right"):
            n = int(r["score_silenced"][site])
            if n == 0:
                continue
            cells.setdefault(f"{prefix}_{protocol}_{site[4:]}", []).append(
                {
                    "session": r["session"],
                    "mouse": r["mouse"],
                    "silenced": n,
                    "control": int(r["undisturbed"]["fit"]),
                    "dataset": "map2024",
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


@functools.cache
def recentre(dataset: str, planted: float, between: float) -> float:
    """The shift added to every mouse's draw so that, once the silenced share is held between 0
    and 1, the drive share the twins carry still averages ``planted`` (statistics review S4).
    Without it a planted 0 at the unweighted spread carries about 0.025. Solved by bisection on
    200,000 draws of a session's control share and a mouse's standard normal."""
    if between <= 0:
        return 0.0
    shape = SHAPE[dataset]
    rng = np.random.default_rng(hd.seed("mouse_drive_twins", "recentre", dataset, planted, between))
    c = np.clip(rng.normal(shape["control"], shape["spread"], 200_000), 0.55, 0.98)
    z = rng.standard_normal(200_000)
    lo, hi = (c - 1) / (c - md.CHANCE), c / (c - md.CHANCE)
    a, b = -1.0, 1.0
    for _ in range(40):
        mid = (a + b) / 2
        if float(np.mean(np.clip(planted + mid + between * z, lo, hi))) < planted:
            a = mid
        else:
            b = mid
    return (a + b) / 2


def own_draws(
    rows: list[dict[str, Any]], planted: float, rng: np.random.Generator, between: float
) -> dict[str, float]:
    """Each mouse's own drive share for one twin: the planted value, re-centred, plus ``between``
    times a standard normal, kept in all its sessions (D-389 item 2). Empty with no spread."""
    if between <= 0:
        return {}
    mice = sorted({r["mouse"] for r in rows})
    shift = recentre(rows[0]["dataset"], planted, between)
    return dict(zip(mice, planted + shift + between * rng.standard_normal(len(mice)), strict=True))


def twin(
    rows: list[dict[str, Any]], planted: float, rng: np.random.Generator, between: float = 0.0
) -> np.ndarray:
    """Per session, the eight counts a twin yields: for each instructed side, control responded
    and correct, silenced responded and correct. The session's trials split evenly between the
    sides, and the drive share is the same on both. With ``between`` above 0 each mouse draws its
    own drive share once (``own_draws``). The silenced share is held between 0 and 1."""
    shape = SHAPE[rows[0]["dataset"]]
    own = own_draws(rows, planted, rng, between)
    out = np.zeros((len(rows), 8), dtype=np.int64)
    for i, r in enumerate(rows):
        c = float(np.clip(rng.normal(shape["control"], shape["spread"]), 0.55, 0.98))
        s = float(np.clip(c - own.get(r["mouse"], planted) * (c - md.CHANCE), 0.0, 1.0))
        for k in range(2):
            rc = int(rng.binomial(r["control"] // 2, shape["responded"]))
            rs = int(rng.binomial(r["silenced"] // 2, shape["responded"]))
            out[i, 4 * k : 4 * k + 4] = (rc, rng.binomial(rc, c), rs, rng.binomial(rs, s))
    return out


def twin_pair(
    full: list[dict[str, Any]],
    low: list[dict[str, Any]],
    planted: tuple[float, float],
    rng: np.random.Generator,
    between: float = 0.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Twins of a two sided cell and a one sided cell of the same dataset and epoch, on the
    sessions of both: each session's control trials drawn once and shared by the two, as the
    real cells share them, and each cell's silenced trials drawn at its own planted share, each
    mouse with its own draw for each cell. A session missing from a cell gives that cell a row
    of zeros. Rows in session order, with each row's mouse."""
    shape = SHAPE[full[0]["dataset"]]
    n_full = {r["session"]: r["silenced"] for r in full}
    n_low = {r["session"]: r["silenced"] for r in low}
    info = {r["session"]: (r["mouse"], r["control"]) for r in full + low}
    sessions = sorted(info)
    own = (own_draws(full + low, planted[0], rng, between),
           own_draws(full + low, planted[1], rng, between))  # fmt: skip
    a, b = np.zeros((len(sessions), 8), dtype=np.int64), np.zeros((len(sessions), 8), np.int64)
    for i, sid in enumerate(sessions):
        mouse, control = info[sid]
        c = float(np.clip(rng.normal(shape["control"], shape["spread"]), 0.55, 0.98))
        for k in range(2):
            rc = int(rng.binomial(control // 2, shape["responded"]))
            cc = int(rng.binomial(rc, c))
            for j, (out, n) in enumerate(((a, n_full), (b, n_low))):
                if sid not in n:
                    continue
                d = own[j].get(mouse, planted[j])
                si = float(np.clip(c - d * (c - md.CHANCE), 0.0, 1.0))
                rs = int(rng.binomial(n[sid] // 2, shape["responded"]))
                out[i, 4 * k : 4 * k + 4] = (rc, cc, rs, rng.binomial(rs, si))
    mice = np.array([info[sid][0] for sid in sessions])
    return a, b, mice


def paired_interval(
    a: np.ndarray, b: np.ndarray, mice: np.ndarray, rng: np.random.Generator
) -> list[float]:
    """The first cell less the second on the same draws of the mice of both (statistics review
    S2): t on mice less one degrees of freedom, as ``t_interval``."""
    ua, ub = by_mouse(a, mice), by_mouse(b, mice)
    picks = rng.integers(0, ua.shape[0], (md.RESAMPLES, ua.shape[0]))
    da, db = drive_rows(ua[picks].sum(axis=1)), drive_rows(ub[picks].sum(axis=1))
    ok = np.isfinite(da) & np.isfinite(db)
    return t_interval(drive_of(a) - drive_of(b), da[ok] - db[ok], ua.shape[0])


def drive_rows(tot: np.ndarray) -> np.ndarray:
    """D-376's drive share on rows of summed counts, columns as ``twin`` lays them out, the
    goal-matching share the mean over the two sides (D-388, 7c). Not a number where the control
    share is at or below chance."""
    tot = np.atleast_2d(tot).astype(float)

    def rate(a: int, b: int) -> np.ndarray:
        return np.asarray(
            np.divide(tot[:, b], tot[:, a], out=np.zeros(len(tot)), where=tot[:, a] > 0)
        )

    c = (rate(0, 1) + rate(4, 5)) / 2
    s = (rate(2, 3) + rate(6, 7)) / 2
    out = np.full(len(tot), np.nan)
    ok = c > md.CHANCE
    out[ok] = (c[ok] - s[ok]) / (c[ok] - md.CHANCE)
    return out


def drive_of(counts: np.ndarray) -> float:
    """The drive share of a twin's sessions pooled."""
    return float(drive_rows(counts.sum(axis=0))[0])


def by_mouse(counts: np.ndarray, mice: np.ndarray) -> np.ndarray:
    """Each mouse's counts summed over its sessions, in the order of ``np.unique``."""
    labels, of = np.unique(mice, return_inverse=True)
    out = np.zeros((labels.size, counts.shape[1]))
    np.add.at(out, of, counts)
    return out


def resampled(counts: np.ndarray, mice: np.ndarray | None, rng: np.random.Generator) -> np.ndarray:
    """RESAMPLES drive shares, drawing sessions (``mice`` None) or whole mice with replacement.
    The draws whose control share falls to chance come back as not a number."""
    units = counts if mice is None else by_mouse(counts, mice)
    picks = rng.integers(0, units.shape[0], (md.RESAMPLES, units.shape[0]))
    return drive_rows(units[picks].sum(axis=1))


def read(counts: np.ndarray, mice: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    """The twin read: the point, the interval over mice, as the percentile interval and as the
    registered t interval (D-389 item 2), and over sessions, and the share of draws dropped at
    chance (statistics review S22)."""
    point = drive_of(counts)
    out: dict[str, Any] = {"point": point}
    for key, m in (("over_sessions", None), ("over_mice", mice)):
        d = resampled(counts, m, rng)
        ok = np.isfinite(d)
        out[key] = np.percentile(d[ok], [2.5, 97.5]).tolist()
        out[f"{key}_dropped"] = float(1 - ok.mean())
        if m is not None:
            out["over_mice_t"] = t_interval(point, d[ok], np.unique(m).size)
    return out


def t_interval(point: float, draws: np.ndarray, clusters: int) -> list[float]:
    """The registered interval over mice (D-389 item 2): the point plus or minus Student's t on
    mice less one degrees of freedom times the resampled spread, times the root of mice over mice
    less one (`own_choice._t_interval`). Not a number with one mouse."""
    from scipy import stats  # noqa: PLC0415

    if clusters < 2:
        return [float("nan"), float("nan")]
    half = (
        float(stats.t.ppf(0.975, clusters - 1))
        * float(np.std(draws, ddof=1))
        * float(np.sqrt(clusters / (clusters - 1)))
    )
    return [point - half, point + half]


def excludes_zero(iv: list[float]) -> bool:
    return bool(iv[0] > 0 or iv[1] < 0)


def covers(iv: list[float], value: float) -> bool:
    return bool(iv[0] <= value <= iv[1])


def arm(
    name: str,
    rows: list[dict[str, Any]],
    planted: float,
    between: float = 0.0,
    rivals: dict[str, float] | None = None,
) -> dict[str, Any]:
    """One cell's 1,000 twins at one planted drive share, with no spread between mice or with
    ``between``. With ``rivals``, how often the registered interval covers each rival's value,
    both, or neither (D-389 item 3b)."""
    parts: tuple[object, ...] = (name, planted) if between == 0 else (name, planted, between)
    rng = np.random.default_rng(hd.seed("mouse_drive_twins", *parts))
    mice = np.array([r["mouse"] for r in rows])
    reads = [read(twin(rows, planted, rng, between), mice, rng) for _ in range(TWINS)]
    out: dict[str, Any] = {"cell": name, "planted": planted, "between": between, "twins": TWINS}
    out["recentred_by"] = recentre(rows[0]["dataset"], planted, between)
    for key in ("over_sessions", "over_mice", "over_mice_t"):
        ex = sum(excludes_zero(r[key]) for r in reads)
        up = sum(bool(r[key][0] > 0) for r in reads)
        cov = sum(covers(r[key], planted) for r in reads)
        out[key] = {
            "above_zero": up / TWINS,
            "above_zero_interval": wilson(up, TWINS),
            "excludes_zero": ex / TWINS,
            "excludes_zero_interval": wilson(ex, TWINS),
            "covers": cov / TWINS,
            "covers_interval": wilson(cov, TWINS),
            "width": float(np.mean([r[key][1] - r[key][0] for r in reads])),
            "dropped": float(np.mean([r.get(f"{key}_dropped", 0.0) for r in reads])),
        }
    out["mean_point"] = float(np.mean([r["point"] for r in reads]))
    if rivals:
        hits = [{k: covers(r["over_mice_t"], v) for k, v in rivals.items()} for r in reads]
        out["rivals"] = {
            "values": rivals,
            **{f"covers {k} only": sum(h[k] and not any(h[j] for j in h if j != k) for h in hits)
               / TWINS for k in rivals},
            "covers both": sum(all(h.values()) for h in hits) / TWINS,
            "covers neither": sum(not any(h.values()) for h in hits) / TWINS,
        }  # fmt: skip
    return out


def ordering(
    name: str,
    first: list[dict[str, Any]],
    second: list[dict[str, Any]],
    gap: float,
    between: float = 0.0,
) -> dict[str, Any]:
    """The first cell less the second, the second planted at LATE_AT and the first at LATE_AT plus
    ``gap``, each resampled over its own mice: how often the difference's interval excludes zero
    and covers the planted gap, under the percentile interval and the t interval of D-389 item 4
    (``mouse_drive.difference_t``)."""
    parts: tuple[object, ...] = (name, gap) if between == 0 else (name, gap, between)
    rng = np.random.default_rng(hd.seed("mouse_drive_twins", "ordering", *parts))
    mice_a = np.array([r["mouse"] for r in first])
    mice_b = np.array([r["mouse"] for r in second])
    n_a, n_b = np.unique(mice_a).size, np.unique(mice_b).size
    tally: dict[str, dict[str, Any]] = {
        k: {"found": 0, "covers": 0, "widths": []} for k in ("percentile", "t")
    }
    for _ in range(TWINS):
        a = twin(first, LATE_AT + gap, rng, between)
        b = twin(second, LATE_AT, rng, between)
        da, db = resampled(a, mice_a, rng), resampled(b, mice_b, rng)
        ok = np.isfinite(da) & np.isfinite(db)
        centre = drive_of(a) - drive_of(b)
        lo, hi = np.percentile(da[ok] - db[ok], [2.5, 97.5])
        for key, iv in (
            ("percentile", [float(lo), float(hi)]),
            ("t", md.difference_t(centre, da[ok], db[ok], n_a, n_b)),
        ):
            tally[key]["found"] += excludes_zero(iv)
            tally[key]["covers"] += covers(iv, gap)
            tally[key]["widths"].append(iv[1] - iv[0])
    out: dict[str, Any] = {"arm": name, "gap": gap, "between": between, "twins": TWINS}
    for key, s in tally.items():
        out[key] = {
            "found": s["found"] / TWINS,
            "found_interval": wilson(s["found"], TWINS),
            "covers": s["covers"] / TWINS,
            "covers_interval": wilson(s["covers"], TWINS),
            "width": float(np.mean(s["widths"])),
        }
    return out


#: Each one sided cell's two sided cell, for the ordering of rule 4 (D-389 item 4, statistics
#: review S2), and the gap the two predictions make where both are numbers (Chen, 0.85 less 0.20).
LOWER_ORDERINGS = tuple(
    (f"{base}_both", f"{base}_{side}")
    for base in ("map_early", "map_late", "chen_early_standard", "chen_early_reversed")
    for side in ("left", "right")
)


def lower_ordering(
    full: str,
    low: str,
    cells: dict[str, list[dict[str, Any]]],
    planted: tuple[float, float],
    between: float = 0.0,
) -> dict[str, Any]:
    """1,000 twins of a two sided cell and one of its one sided cells planted at ``planted``,
    read on the paired interval over the mice of both: how often the interval of the two sided
    less the one sided lies wholly below 0, the ordering's violation, and wholly above 0."""
    parts: tuple[object, ...] = (full, low, *planted, between)
    rng = np.random.default_rng(hd.seed("mouse_drive_twins", "lower ordering", *parts))
    below = above = 0
    for _ in range(TWINS):
        a, b, mice = twin_pair(cells[full], cells[low], planted, rng, between)
        iv = paired_interval(a, b, mice, rng)
        below += bool(iv[1] < 0)
        above += bool(iv[0] > 0)
    return {
        "full": full, "low": low, "planted": list(planted), "gap": planted[0] - planted[1],
        "between": between, "twins": TWINS,
        "violation": below / TWINS, "violation_interval": wilson(below, TWINS),
        "below": above / TWINS, "below_interval": wilson(above, TWINS),
    }  # fmt: skip


def lower_ordering_arms(
    cells: dict[str, list[dict[str, Any]]], spread: dict[str, Any]
) -> list[dict[str, Any]]:
    """Each ordering at equal shares, the full cell's lowest prediction on both, for its false
    alarm of a violation, and Chen's at the predictions' gap for the power to find it below, at
    no spread and at both spreads."""
    out = []
    for full, low in LOWER_ORDERINGS:
        if full not in cells or low not in cells:
            continue
        level = min(PREDICTION.get(full, (LATE_AT,)))
        plants = [(level, level)]
        if low in PREDICTION:
            plants.append((level, PREDICTION[low][0]))
        for between in (0.0, spread["weighted"], spread["unweighted"]):
            out += [lower_ordering(full, low, cells, p, between) for p in plants]
    return out


def judge(arms: list[dict[str, Any]], orders: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each arm against the bars, on the interval over mice: at a planted 0 the share of intervals
    excluding zero has an upper end at or below 10%, at a planted value the share reaches 80% and
    coverage reaches 85%. The ordering arms the same, the null gap and the planted gaps, with
    coverage of the planted gap beside."""
    rows = []
    for a in arms:
        tag_between = f", spread {a['between']:.3f}" if a["between"] else ""
        row: dict[str, Any] = {"arm": f"{a['cell']} at {a['planted']}{tag_between}"}
        for key, tag in (("over_mice", ""), ("over_mice_t", "t_")):
            s = a[key]
            if a["planted"] == 0:
                ok = s["excludes_zero_interval"][1] <= FALSE_ALARM_UPPER
                rule = "false alarm upper end at or below 10%"
            else:
                ok = s["excludes_zero"] >= POWER_BAR and s["covers"] >= COVERAGE_BAR
                rule = "power 80% and coverage 85%"
            cov95 = bool(s["covers_interval"][1] >= 0.95)
            row |= {f"{tag}rule": rule, f"{tag}pass": bool(ok), f"{tag}coverage": s["covers"],
                    f"{tag}coverage_consistent_with_95": cov95}  # fmt: skip
        rows.append(row)
    for o in orders:
        tag_between = f", spread {o['between']:.3f}" if o["between"] else ""
        row = {"arm": f"{o['arm']} gap {o['gap']}{tag_between}"}
        for key, tag in (("percentile", ""), ("t", "t_")):
            s = o[key]
            if o["gap"] == 0:
                ok = s["found_interval"][1] <= FALSE_ALARM_UPPER
                rule = "false alarm upper end at or below 10%"
            else:
                ok = s["found"] >= POWER_BAR
                rule = "power 80%"
            cov95 = bool(s["covers_interval"][1] >= 0.95)
            row |= {f"{tag}rule": rule, f"{tag}pass": bool(ok), f"{tag}coverage": s["covers"],
                    f"{tag}coverage_consistent_with_95": cov95}  # fmt: skip
        rows.append(row)
    return rows


def differences_pass(orders: list[dict[str, Any]]) -> dict[str, Any]:
    """Whether each difference passes on the t interval (D-389 item 4): its null gap's false alarm
    upper end at or below 10% and its power at the rivals' gap at or above 80%, with no spread, with
    the weighted spread between mice, and with the unweighted spread (D-390 item 1)."""
    out: dict[str, Any] = {}
    for name in sorted({o["arm"] for o in orders}):
        for between in sorted({o["between"] for o in orders if o["arm"] == name}):
            mine = {
                o["gap"]: o["t"] for o in orders if o["arm"] == name and o["between"] == between
            }
            null_ok = mine[0.0]["found_interval"][1] <= FALSE_ALARM_UPPER
            power_ok = mine[RIVAL_GAP]["found"] >= POWER_BAR
            out[f"{name}, spread {between:.3f}"] = {
                "null_pass": bool(null_ok),
                "power_at_rival_gap_pass": bool(power_ok),
                "pass": bool(null_ok and power_ok),
            }
    return out


# --- the mice the reserve shares with what was read (D-389 item 3e) -----------------------------


def subject(dataset: str, session: str, mouse: str) -> str:
    """One name per mouse across records: 000363's subject number from the session name, since
    the reserve list and the read records name its mice differently, and the mouse otherwise."""
    if dataset == "map2024":
        return session.split("_", maxsplit=1)[0].removeprefix("sub-")
    return mouse


def read_mice() -> dict[str, set[tuple[str, str]]]:
    """The mice in a read drive cell (D-264's late score half and D-131's Inagaki score half, as
    the drive record keeps them) and the mice with a session in the own-choice read (phases 3 and
    4, both runs), from the kept records only."""
    with gzip.open(md.OUT / "numbers.json.gz", "rt", encoding="utf-8") as fh:
        kept = json.load(fh)["sessions"]
    drive = {
        ("map2024", subject("map2024", s["session"], s["mouse"]))
        for rows in kept["late"].values() for s in rows
    } | {("inagaki2019", s["mouse"]) for rows in kept["early"].values() for s in rows}  # fmt: skip
    own: set[tuple[str, str]] = set()
    for record in OWN_CHOICE:
        with gzip.open(record, "rt", encoding="utf-8") as fh:
            for s in json.load(fh)["sessions"]:
                if s.get("states"):
                    own.add((s["dataset"], subject(s["dataset"], s["session"], s["mouse"])))
    return {"drive": drive, "own_choice": own}


def overlap(cells: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    read_sets = read_mice()
    out = {}
    for name, rows in cells.items():
        mine = {(r["dataset"], subject(r["dataset"], r["session"], r["mouse"])) for r in rows}
        out[name] = {"mice": len(mine)} | {
            f"also_in_{k}": len(mine & v) for k, v in read_sets.items()
        }
    return out


def spreads() -> dict[str, Any]:
    """The spread between mice for the twins' spread arms, from ``mouse_drive.py summary``: the
    larger weighted estimate of the two read cells, primary, and the larger unweighted one, a
    stress arm (D-389 item 2)."""
    s = json.loads((md.OUT / "summary.json").read_text(encoding="utf-8"))["between_mouse_spread"]
    return {
        "weighted": max(v["spread_weighted"] for v in s.values()),
        "unweighted": max(v["spread_unweighted"] for v in s.values()),
        "by_cell": s,
    }


def power_table(arms: list[dict[str, Any]], spread: dict[str, Any]) -> dict[str, Any]:
    """Every cell's power on the registered t interval under both spreads (D-390 item 1), on the
    one-way reading (threat review R10): its false alarm, the share of twins at a planted 0 whose
    interval lies wholly above 0, with the Wilson upper end, and its power, that share at each
    planted value and at each of its predictions, with the coverage of each planted value. A cell
    counts as powered only when, at the unweighted spread, its false alarm passes and its power
    reaches 80% at every prediction."""
    out: dict[str, Any] = {}
    for a in arms:
        if not a["between"]:
            continue
        key = "weighted" if a["between"] == spread["weighted"] else "unweighted"
        cell = out.setdefault(a["cell"], {"predictions": list(PREDICTION.get(a["cell"], ()))})
        at = cell.setdefault(key, {"spread": a["between"], "power": {}})
        t = a["over_mice_t"]
        if a["planted"] == 0:
            at["false_alarm"] = t["above_zero"]
            at["false_alarm_upper"] = t["above_zero_interval"][1]
        else:
            at["power"][f"{a['planted']:g}"] = t["above_zero"]
        at.setdefault("coverage", {})[f"{a['planted']:g}"] = t["covers"]
    for cell in out.values():
        for at in (cell.get("weighted"), cell.get("unweighted")):
            if at is None:
                continue
            fa_ok = at.get("false_alarm_upper", 1.0) <= FALSE_ALARM_UPPER
            preds = [at["power"].get(f"{v:g}") for v in cell["predictions"]]
            at["passes"] = (
                None if not preds
                else bool(fa_ok and all(x is not None and x >= POWER_BAR for x in preds))
            )  # fmt: skip
        stress = cell.get("unweighted") or {}
        cell["powered"] = stress.get("passes")
    return out


def run(root: Path, names: tuple[str, ...]) -> dict[str, Any]:
    import mouse_drive_cells as mc  # noqa: PLC0415

    clock = time.time()
    found, rule_info = mc.entries(root, names)
    cells = mc.sizes(found)
    test = {k: v for k, v in cells.items() if not k.startswith("sham_")}
    sham = {k: v for k, v in cells.items() if k.startswith("sham_")}
    spread = spreads()
    arms = [arm(name, rows, p) for name, rows in test.items() for p in PLANTED]
    for between, at in ((spread["weighted"], SPREAD_AT), (spread["unweighted"], STRESS_AT)):
        arms += [
            arm(name, rows, p, between)
            for name, rows in test.items()
            for p in sorted(set(at) | set(PREDICTION.get(name, ())))
        ]
    rival_arms = [
        arm("map_early_both", test["map_early_both"], v, between, RIVALS)
        for between in (spread["weighted"], spread["unweighted"])
        for v in RIVALS.values()
        if "map_early_both" in test
    ]
    lower = lower_ordering_arms(test, spread)
    sham_arms = [arm(name, rows, 0.0) for name, rows in sham.items()]
    orders = [
        ordering(pair, test[a], test[b], g, between)
        for pair, a, b in PAIRS
        if a in test and b in test
        for between in (0.0, spread["weighted"], spread["unweighted"])
        for g in GAPS
    ]
    return {
        "cells": describe(cells),
        "overlap": overlap(cells),
        "sessions": cells,
        "spread": spread,
        "arms": arms,
        "rivals": rival_arms,
        "sham": sham_arms,
        "ordering": orders,
        "lower_orderings": lower,
        "rule": rule_info,
        "judge": judge(arms + rival_arms, orders),
        "differences_pass": differences_pass(orders),
        "power_table": power_table(arms, spread),
        "shape": SHAPE,
        "twins": TWINS,
        "datasets": list(names),
        "seconds": round(time.time() - clock, 1),
    }


def print_summary(res: dict[str, Any]) -> None:
    for name, c in res["cells"].items():
        o = res["overlap"][name]
        print(
            f"{name}: {c['sessions']} sessions, {c['mice']} mice,"
            f" {c['silenced']} silenced, {c['control']} control,"
            f" mice also in a read drive cell {o['also_in_drive']},"
            f" in the own-choice read {o['also_in_own_choice']}"
        )
    print(f"spread between mice: weighted {res['spread']['weighted']:.3f},"
          f" unweighted {res['spread']['unweighted']:.3f}")  # fmt: skip
    for a in res["arms"] + res["rivals"] + res["sham"]:
        s, m, t = a["over_sessions"], a["over_mice"], a["over_mice_t"]
        print(
            f"{a['cell']} planted {a['planted']} spread {a['between']:.3f}:"
            f" mean {a['mean_point']:.3f}, over sessions excl 0 {s['excludes_zero']:.3f}"
            f" cov {s['covers']:.3f}, over mice excl 0 {m['excludes_zero']:.3f}"
            f" cov {m['covers']:.3f}, t excl 0 {t['excludes_zero']:.3f} cov {t['covers']:.3f}"
            f" width {t['width']:.3f}"
        )
        if "rivals" in a:
            print(f"    rivals: {a['rivals']}")
    for o in res["ordering"]:
        p, t = o["percentile"], o["t"]
        print(
            f"{o['arm']} gap {o['gap']} spread {o['between']:.3f}: percentile found"
            f" {p['found']:.3f} (upper {p['found_interval'][1]:.3f}) cov {p['covers']:.3f},"
            f" t found {t['found']:.3f} (upper {t['found_interval'][1]:.3f})"
            f" cov {t['covers']:.3f} width {t['width']:.3f}"
        )
    for o in res["lower_orderings"]:
        print(
            f"ordering {o['full']} less {o['low']} planted {o['planted']} spread"
            f" {o['between']:.3f}: violation {o['violation']:.3f}"
            f" (upper {o['violation_interval'][1]:.3f}), below {o['below']:.3f}"
        )
    for k, v in res["differences_pass"].items():
        print(f"difference {k}: {v}")
    for cell, v in res["power_table"].items():
        w, u = v.get("weighted", {}), v.get("unweighted", {})
        print(
            f"power {cell}: predictions {v['predictions']}, weighted {w.get('power')}"
            f" passes {w.get('passes')}, unweighted {u.get('power')} false alarm"
            f" {u.get('false_alarm')} passes {u.get('passes')}, powered {v['powered']}"
        )
    fails = [j["arm"] for j in res["judge"] if not j.get("t_pass", True)]
    print(f"t interval fails: {fails}")
    print(f"{res['seconds']} s")


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "run" or len(argv) < 3:
        print(__doc__)
        return 1
    names = nd.check(argv[3:], NAMED, RULING)
    out, root = Path(argv[1]), Path(argv[2])
    res = run(root, names)
    hd.write(out / "numbers.json.gz", res)
    out.mkdir(parents=True, exist_ok=True)
    summary = {k: v for k, v in res.items() if k != "sessions"}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=float) + "\n")
    print_summary(res)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
