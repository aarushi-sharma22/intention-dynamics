"""The reading of the Li 2016 recovery test on the fit half (D-506 item 2, D-507).

    uv run python scripts/bio/li2016_recovery_read.py plan
    uv run python scripts/bio/li2016_recovery_read.py read --ruling D-NNN [--root PROCESSED_ROOT]

``plan`` opens no data file. It lists the sessions the read covers and the trial counts the data
card gives them, the counts the twins were built on.

``read`` opens the fit half's silenced trials of codes 4, 8, 5 and 9, so it refuses to start unless
``--ruling`` names a row of docs/decisions.md, D-509 or later, that names Li 2016 and score. It
never selects a trial of the score half. It reads in two passes. The first bins only the undisturbed
trials of each session, which are not locked and which D-389 read once, and sets each session's
axis and unit. A session with fewer than 20 undisturbed trials or no axis drops out, as in the
forward model's standard read. If any remaining session's unit is not above zero the share is not
defined, and the read stops there with no silenced trial binned. The second pass bins the silenced
trials. Their outcome fields stay locked and are never read.

The read is the twins' (scripts/bio/li2016_recovery_twins.py), step for step, on real trials. Each
trial is cut from 1.7 s before its go cue, the delay, and binned at 50 ms with no smoothing. A
trial whose delay is not 1.7 s within half a bin is left out and counted. The axis is set on half
of each session's correct undisturbed trials by side, drawn with the project's training seed, which
then leave. Every other trial is projected on it, rescaled so that the training trials' last 100 ms
sits at plus and minus 1, and signed by its instructed side. A unit not recording a silenced trial
takes its mean over the undisturbed trials it records. A session's unit is the mean of its
remaining undisturbed reads over the whole delay.

Each mouse's share over the last 400 ms is its lit trials' reads over those 400 ms over its
undisturbed reads, pooled over its sessions with each session weighted by its lit trials. The point
is the mean of the mice's shares, and the 95% interval is that mean plus or minus Student's t on
mice less one degrees of freedom times their standard deviation over the root of their number
(D-507). The interval is compared with the forecast's, 0.545 to 0.670 as committed: wholly above,
wholly below, or overlapping. Under Aarushi's ruling on point 3 code 4 alone decides. Code 8, codes
4 and 8 pooled, and codes 5 and 9 are read the same way and described beside it, deciding nothing.
For each set the share pooled over sessions with an interval from 500 resamples of the sessions,
the time to 80% in 100 ms windows, Li's rule, the share at the go cue and the curve through the
delay are described too. The power and false-call rates the twins give code 4 are written beside
the result from reports/bio/li2016_recovery/twins_1000_mice_code4.json.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import math
import re
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.ndimage import gaussian_filter1d
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import li2016_recovery_prediction as pred
import li2016_recovery_twins as tw

from intention.bio.data import li2016
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import SETTINGS, _rates
from intention.bio.toy.cells import BASE_BIN_S, coarsen
from intention.bio.toy.routes import projection

Array = npt.NDArray[np.float64]
RAW = dataclasses.replace(SETTINGS, smooth_bins=1e-6)  # no smoothing, as in D-443
LEDGER = REPO_ROOT / "docs" / "decisions.md"
OUT = pred.OUT
TWINS = OUT / "twins_1000_mice_code4.json"
FIRST_RULING = 509  # the first row that can open the silenced trials for this test
T, OFF, BIN, LAST, BOOT, BAR = tw.T, tw.OFF, tw.BIN, tw.LAST, tw.BOOT, tw.BAR
TOL = BIN / 2  # a delay this far from 1.7 s leaves the read
MIN_ROWS = 20  # the standard read's floor on undisturbed trials
CODES = (4, 8, 5, 9)
SETS = {"code 4": (4,), "code 8": (8,), "codes 4 and 8": (4, 8), "codes 5 and 9": (5, 9),
        "code 5": (5,), "code 9": (9,)}  # fmt: skip
DECIDES = "code 4"
SEED = 20261229
ROC_REASON = (
    "Li 2016 Extended Data Fig. 7e: with four spots on the recorded side the ROC along the coding"
    " direction at the delay's end is 0.64 plus or minus 0.10 against 0.80 plus or minus 0.08 in"
    " control, 3 mice"
)


def ruled(ledger: str, row: str) -> str:
    """The ledger row ``row``, which must be D-509 or later and name Li 2016 and score."""
    found = re.fullmatch(r"D-(\d+)", row)
    if found is None or int(found.group(1)) < FIRST_RULING:
        raise SystemExit(f"{row} is not a ruling from D-{FIRST_RULING} on, so nothing opens")
    for line in ledger.splitlines():
        if line.startswith(f"| {row} |"):
            if "Li 2016" in line and "score" in line:
                return line
            raise SystemExit(f"{row} does not name Li 2016 and score, so nothing opens")
    raise SystemExit(f"{row} is not in {LEDGER.name}, so nothing opens")


def plan_rows() -> list[dict[str, Any]]:
    """The sessions the read covers, from the data card, with each set's fit-half lit trials."""
    rows = tw.sessions(CODES)
    sizes = {name: {x["session"]: x["lit"] for x in tw.sessions(codes)}
             for name, codes in SETS.items()}  # fmt: skip
    return [{"session": r["session"], "mouse": r["mouse"], "still": r["still"],
             "lit": {name: sizes[name].get(r["session"], 0) for name in SETS}}
            for r in rows]  # fmt: skip


def timed(trials: np.ndarray) -> npt.NDArray[np.bool_]:
    """Trials with a go cue and a delay of 1.7 s within half a bin."""
    go = trials["t_go"].astype(float)
    delay = go - trials["t_delay_start"].astype(float)
    ok: npt.NDArray[np.bool_] = np.isfinite(go) & np.isfinite(delay) & (np.abs(delay - T) <= TOL)
    return ok


def sided(trials: np.ndarray) -> npt.NDArray[np.int8]:
    side: npt.NDArray[np.int8] = np.where(trials["lick_side_instructed"] == "right", 1, -1).astype(
        np.int8
    )
    return side


def binned_rates(
    session: Any, rows: npt.NDArray[np.int64]
) -> tuple[npt.NDArray[np.int32], npt.NDArray[np.bool_], Array]:
    """Counts of ``rows`` over the delay in 10 ms bins, the units recording them, and the
    starts of the 50 ms bins."""
    cut = session.trials["t_go"][rows].astype(float) - T
    counts = analysis_set.base_counts(session, rows, cut, round(T / BASE_BIN_S), BASE_BIN_S)
    present = analysis_set.recording(session, rows)
    starts: Array = np.arange(round(T / RAW.bin_s), dtype=float) * RAW.bin_s
    return counts, present, starts


def still_part(session: Any) -> dict[str, Any]:
    """The first pass: the axis and unit of one session from its undisturbed trials alone."""
    t = session.trials
    sid = session.sidecar.session_id
    out: dict[str, Any] = {"session": sid, "mouse": session.sidecar.subject_id,
                           "units": len(session.units["unit_id"])}  # fmt: skip
    plain = ~np.asarray(t["perturbed"], dtype=bool)
    usable = plain & np.isin(t["outcome"], ("correct", "incorrect"))
    usable &= np.isin(t["lick_side_instructed"], ("left", "right"))
    rows = np.flatnonzero(usable & timed(t)).astype(np.int64)
    out["undisturbed_off_delay"] = int((usable & ~timed(t)).sum())
    if rows.size < MIN_ROWS:
        return out | {"dropped": f"{rows.size} undisturbed trials, under {MIN_ROWS}"}
    side = sided(t[rows])
    correct = t["outcome"][rows] == "correct"
    counts, present, starts = binned_rates(session, rows)
    rates, _ = _rates(counts, present, RAW)
    inside = starts + RAW.bin_s <= T + 1e-9
    window = (starts >= T - RAW.window_s - 1e-9) & inside
    end = (starts >= T - RAW.end_s - 1e-9) & inside
    train = projection.split(side, correct, RAW.train_fraction,
                             reading.seed_of(li2016.DATASET, sid, "training"))  # fmt: skip
    got = projection._project(rates, side, train, window, end)
    if isinstance(got, str):
        return out | {"dropped": f"no axis, the {got}"}
    direction, z, (a, b) = got
    others = np.setdiff1d(np.arange(rows.size), train)
    still = side[others, None] * z[others]
    return out | {"still": still, "unit": float(still.mean()), "direction": direction,
                  "map": (a, b), "rates_still": rates, "present_still": present,
                  "training": int(train.size), "undisturbed": int(others.size)}  # fmt: skip


def lit_part(session: Any, part: dict[str, Any], halves: dict[int, str]) -> dict[str, Any]:
    """The second pass: the fit half's silenced trials of codes 4, 8, 5 and 9 of one session,
    projected on its axis. Outcome fields are not read."""
    t = session.trials
    code = np.array([li2016.code_of(str(x)) for x in t["perturbation_label_raw"]])
    fit = np.array([halves.get(int(i)) == "fit" for i in t["trial_id"]])
    named = np.asarray(t["perturbed"], dtype=bool) & fit & np.isin(code, CODES)
    known = np.isin(t["lick_side_instructed"], ("left", "right"))
    rows = np.flatnonzero(named & known & timed(t)).astype(np.int64)
    left_out = {"no side": int((named & ~known).sum()),
                "off delay": int((named & known & ~timed(t)).sum())}  # fmt: skip
    lit = np.zeros((0, part["still"].shape[1]))
    if rows.size:
        counts, present, _ = binned_rates(session, rows)
        rates = lit_rates(counts, present, part["rates_still"], part["present_still"])
        a, b = part["map"]
        z = a * np.einsum("c,ctb->tb", part["direction"], rates) + b
        lit = sided(t[rows])[:, None] * z
    light = {}
    for name in ("perturbation_onset_s_derived", "perturbation_full_power_s_derived"):
        if name in (t.dtype.names or ()) and rows.size:
            v = t[name][rows].astype(float)
            if name == "perturbation_onset_s_derived":
                v = v - t["t_delay_start"][rows].astype(float)
            light[name] = [float(np.nanmin(v)), float(np.nanmedian(v)), float(np.nanmax(v))]
    return {"lit": lit, "lit_code": code[rows], "left_out": left_out, "light": light}


def lit_rates(counts: Any, present: Any, still_rates: Array, still_present: Any) -> Array:
    """Rates of the silenced trials, a unit not recording one taking its mean over the
    undisturbed trials it records."""
    binned = coarsen(counts, round(RAW.bin_s / BASE_BIN_S))
    rates: Array = gaussian_filter1d(binned.astype(float) / RAW.bin_s, RAW.smooth_bins, axis=2,
                                     mode="nearest")  # fmt: skip
    for u in np.flatnonzero(~present.all(axis=1)):
        mine = still_present[u]
        rates[u, ~present[u]] = still_rates[u, mine].mean(axis=0) if mine.any() else 0.0
    return rates


def share(parts: list[dict[str, Any]], codes: tuple[int, ...],
          rng: np.random.Generator) -> dict[str, Any] | None:  # fmt: skip
    """The twins' reading of one set of codes over the sessions that have any of them."""
    use = [(p, p["lit"][np.isin(p["lit_code"], codes)]) for p in parts]
    use = [(p, lit) for p, lit in use if lit.shape[0]]
    if not use:
        return None
    count = len(use)
    unit = np.array([p["unit"] for p, _ in use])
    lit_n = np.array([lit.shape[0] for _, lit in use])
    w_sess = lit_n / lit_n.sum()
    still_mean = sum(w * p["still"].mean(axis=0) / u
                     for w, (p, _), u in zip(w_sess, use, unit, strict=True))  # fmt: skip
    norm = [lit / u for (_, lit), u in zip(use, unit, strict=True)]
    lit_mean = np.concatenate(norm).mean(axis=0)
    bins = lit_mean.size
    t = (np.arange(bins) + 0.5) * BIN
    after = t > OFF
    windows = (lit_mean[after] / still_mean[after]).reshape(-1, 2).mean(axis=1)
    below = np.flatnonzero(windows < BAR)
    stays = 0.05 if not below.size else 0.05 + 0.1 * (below[-1] + 1)
    if below.size and below[-1] == windows.size - 1:
        stays = math.inf
    up = np.flatnonzero(windows >= BAR)
    still_last = np.array([p["still"][:, -LAST:].mean() / u
                           for (p, _), u in zip(use, unit, strict=True)])  # fmt: skip
    sums = np.array([n[:, -LAST:].mean(axis=1).sum() for n in norm])
    den = lit_n * still_last
    boot = rng.integers(0, count, (BOOT, count))
    lo, hi = np.percentile(sums[boot].sum(axis=1) / den[boot].sum(axis=1), [2.5, 97.5])
    mice = sorted({p["mouse"] for p, _ in use})
    mouse_of = np.array([mice.index(p["mouse"]) for p, _ in use])
    each = np.bincount(mouse_of, sums) / np.bincount(mouse_of, den)
    point = float(each.mean())
    interval = None
    if each.size > 1:
        half = float(student.ppf(0.975, each.size - 1)) * each.std(ddof=1) / math.sqrt(each.size)
        interval = (point - half, point + half)
    return {"sessions": count, "mice": len(mice), "lit_trials": int(lit_n.sum()),
            "undisturbed_trials": int(sum(p["still"].shape[0] for p, _ in use)),
            "share_last_400ms": point, "mouse_interval": interval,
            "mouse_shares": dict(zip(mice, each.tolist(), strict=True)),
            "pooled_over_sessions": float(sums.sum() / den.sum()),
            "session_interval": (float(lo), float(hi)),
            "time_to_80_s": None if math.isinf(stays) else stays,
            "li_rule_s": 0.05 + 0.1 * float(up[0]) if up.size else None,
            "share_at_go": float(windows[-1]), "windows_after_light": windows.tolist(),
            "curve": {"bin_mid_s": t.tolist(), "lit": lit_mean.tolist(),
                      "undisturbed": still_mean.tolist()}}  # fmt: skip


def against(interval: tuple[float, float] | None, low: float, top: float) -> str:
    """Where the mouse interval lies against the forecast's interval."""
    if interval is None:
        return "no interval"
    if interval[0] > top:
        return "wholly above"
    if interval[1] < low:
        return "wholly below"
    return "overlaps"


def beside() -> dict[str, Any]:
    """Code 4's power with full restoration and false calls with none, from its twins."""
    twins = json.loads(TWINS.read_text(encoding="utf-8"))
    full, none = twins["arms"]["full"]["by_spread"], twins["arms"]["none"]["by_spread"]
    return {
        "source": str(TWINS.relative_to(REPO_ROOT)),
        "power_full_restoration": {sd: full[sd]["mice"]["refutes_forecast"] for sd in full},
        "false_calls_either_side": {sd: none[sd]["mice"]["refutes_either"] for sd in none},
    }


def read(root: Path, row: str) -> dict[str, Any]:
    """Both passes over the sessions the plan names."""
    from intention.bio.data import lock  # noqa: PLC0415
    from intention.bio.data.format import read_session  # noqa: PLC0415

    ruling = ruled(LEDGER.read_text(encoding="utf-8"), row)
    began = time.time()
    plan = plan_rows()
    sessions: list[Any] = []
    parts: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []
    for r in plan:
        s = read_session(root / li2016.DATASET / f"{r['session']}.npz")
        if s.sidecar.subject_id != r["mouse"]:
            raise SystemExit(f"{r['session']}: the card's mouse and the file's differ")
        part = still_part(s)
        (dropped if "dropped" in part else parts).append(part)
        if "dropped" not in part:
            sessions.append(s)
    record: dict[str, Any] = {"decision": "D-506 item 2, D-507", "ruling": row,
                              "ruling_row": ruling, "dropped": dropped}  # fmt: skip
    if any(p["unit"] <= 0 for p in parts):
        record["stopped"] = "a session's unit is not above zero, no silenced trial binned"
        lit4 = {r["session"]: r["lit"]["code 4"] for r in plan}
        record["sessions"] = [{"session": p["session"], "mouse": p["mouse"], "units": p["units"],
                               "unit": p["unit"], "undisturbed": p["undisturbed"],
                               "training": p["training"],
                               "last_400ms": float(p["still"][:, -LAST:].mean()),
                               "code_4_lit_on_card": lit4[p["session"]]}
                              for p in parts]  # fmt: skip
        return record
    for s, p in zip(sessions, parts, strict=True):
        p.update(lit_part(s, p, lock.listed(li2016.DATASET, s.sidecar.session_id)))
    made = json.loads((OUT / "prediction.json").read_text(encoding="utf-8"))
    low, top = made["share_last_400ms_interval"]
    rng = np.random.default_rng(SEED)
    sets = {}
    for name, codes in SETS.items():
        got = share(parts, codes, rng)
        if got is not None:
            got["against_forecast"] = against(got["mouse_interval"], low, top)
            got["decides"] = name == DECIDES
        sets[name] = got
    record |= {
        "forecast": made["share_last_400ms"], "forecast_interval": [low, top],
        "sets": sets, "beside_code_4": beside(),
        "why_code_8_and_the_pool_decide_nothing": ROC_REASON,
        "per_session": [{k: p[k] for k in ("session", "mouse", "units", "training",
                                            "undisturbed", "unit", "left_out", "light")}
                        | {"lit_by_code": {int(c): int((p["lit_code"] == c).sum())
                                           for c in CODES}} for p in parts],
        "seconds": round(time.time() - began, 1),
    }  # fmt: skip
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=("plan", "read"))
    parser.add_argument("--ruling", default="")
    parser.add_argument("--root", type=Path, default=PROCESSED_ROOT)
    args = parser.parse_args()
    if args.step == "plan":
        plan = plan_rows()
        print(len(plan), "sessions,", len({r["mouse"] for r in plan}), "mice,",
              sum(r["still"] for r in plan), "undisturbed trials")  # fmt: skip
        for name in SETS:
            n = [r for r in plan if r["lit"][name]]
            print(name, len(n), "sessions", len({r["mouse"] for r in n}), "mice",
                  sum(r["lit"][name] for r in n), "lit trials")  # fmt: skip
        return
    record = read(args.root, args.ruling)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "read_fit_half.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: record[k] for k in ("ruling", "dropped") if k in record}))
    if "stopped" in record:
        print(record["stopped"])
        return
    for name, got in record["sets"].items():
        if got is not None:
            print(
                name,
                json.dumps(
                    {
                        k: got[k]
                        for k in (
                            "sessions",
                            "mice",
                            "lit_trials",
                            "share_last_400ms",
                            "mouse_interval",
                            "against_forecast",
                            "decides",
                        )
                    }
                ),
            )


if __name__ == "__main__":
    main()
