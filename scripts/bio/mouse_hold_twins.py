"""Planted twins for the mouse hold share (D-383, the rehearsal's twins under D-377).

Each arm plants a known truth in synthetic sessions shaped like Finkelstein 2021's read half
(sessions per area, mice, trials per group, the per-session spread of the instruction's change and
of the follow share, the per-trial noise of a position read over 0.4 s) at the level of positions
on an axis, and reads it with the protocol's own estimators in `mouse_hold.py`: the ratio of means
over sessions and over mice, the permutation null and its floor, the pre-window gate, the
admission, the persisting share, the ordering rule. 1,000 datasets an arm. Nulls are judged under
D-298 and D-300 (a false hit rate whose interval's upper end lies above 10% fails), power arms
against 80%. The arms are named in the protocol's threat table.

    python -I scripts/bio/mouse_hold_twins.py run [OUT_DIR] [DATASETS] [ARM ...]
    python -I scripts/bio/mouse_hold_twins.py estimate
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_hold_drive as hd
import mouse_hold as mh

OUT = hd.REPO / "reports" / "bio" / "mouse_hold" / "twins"
DATASETS = 1000
FALSE_HIT_MAX, POWER_MIN, COVERAGE_MIN = 0.10, 0.80, 0.85

# the read half's shape, from the draft and the rerun of 11 December 2026
SHAPE: dict[str, Any] = {
    "sessions": 14,  # sessions per area
    "mice": 5,
    "trials": (15, 40),  # plain trials per side in the denominator half
    "distractor_trials": (10, 35),
    "A_mean": 1.3,  # the instruction's change along the axis, mean over sessions
    "A_sd": 0.8,  # and its spread over sessions
    "f_sd": 0.3,  # the per-session spread of the follow share
    "level_sd": 1.0,  # a trial's level, shared by its windows
    "window_sd": 0.9,  # the read noise of one 0.4 s window
    "ramp": 0.3,  # the preparatory ramp, position per second toward the go cue
}
ONSET = {"early": -1.6, "late": -0.8}
INSTRUCTION = -mh.INSTRUCTION_BEFORE_GO_S
PULSE_S = 0.4


def share(flags: list[bool]) -> dict[str, Any]:
    """A share of datasets with its 95% Wilson interval."""
    n = len(flags)
    hits = int(sum(bool(f) for f in flags))
    if n == 0:
        return {"share": float("nan"), "interval": [float("nan"), float("nan")], "n": 0, "hits": 0}
    z = 1.96
    p_hat = hits / n
    centre = (p_hat + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p_hat * (1 - p_hat) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return {"share": p_hat, "interval": [centre - half, centre + half], "n": n, "hits": hits}


def response(t: np.ndarray, onset: float, tau: float | None) -> np.ndarray:
    """A unit response to a 0.4 s pulse at `onset`: rising through the pulse, then flat (tau None)
    or decaying with time constant tau from the pulse's end."""
    x = np.clip((t - onset) / PULSE_S, 0, 1)
    if tau is not None:
        after = np.maximum(t - onset - PULSE_S, 0)
        x = x * np.exp(-after / tau)
    return np.asarray(x)


def windows_for(onset: float) -> dict[str, tuple[float, float]]:
    out = {
        "pre": (onset - mh.PRE_S, onset),
        "read": (onset + mh.READ_FROM_S, onset + mh.READ_TO_S),
    }
    if -onset >= mh.PERSIST_S[1]:
        out["persist"] = (onset + mh.PERSIST_S[0], onset + mh.PERSIST_S[1])
    return out


def trial_positions(  # noqa: PLR0917
    rng: np.random.Generator,
    n: int,
    windows: dict[str, tuple[float, float]],
    right: bool,
    distractor: float | None,
    spec: dict[str, Any],
    session: dict[str, Any],
) -> dict[str, np.ndarray]:
    """Positions of n trials in each window: the ramp, the instruction's response on lick-right
    trials (size A), the distractor's response on distractor trials (size f times A, decaying
    with tau_d where planted), a per-trial level, an offset where planted, and read noise."""
    level = rng.normal(0, SHAPE["level_sd"], n)
    out = {}
    offset_scale = np.ones(n)
    disengaged = np.zeros(n, dtype=bool)
    if distractor is not None and spec.get("disengaged_share"):
        disengaged = rng.random(n) < spec["disengaged_share"]
    for name, (t0, t1) in windows.items():
        t = (t0 + t1) / 2
        width = t1 - t0
        base = SHAPE["ramp"] * (t - INSTRUCTION) * np.ones(n)
        if right:
            base = base + session["A"] * response(np.array([t]), INSTRUCTION, None)[0]
        if distractor is not None:
            f = np.where(disengaged, 1.0, session["f"])
            base = (
                base + f * session["A"] * response(np.array([t]), distractor, spec.get("tau_d"))[0]
            )
            if spec.get("offset"):
                # a level offset of the distractor group that relaxes toward the ramp
                since_pre = max(t - (distractor - mh.PRE_S), 0)
                base = base + spec["offset"] * np.exp(-since_pre / spec.get("tau_r", 0.5))
            base = base - np.where(disengaged, spec.get("disengaged_offset", 0.0), 0.0)
        noise = rng.normal(0, SHAPE["window_sd"] * np.sqrt(mh.PRE_S / width), n)
        out[name] = base + level * offset_scale + noise
    return out


def one_session(  # noqa: PLR0917
    rng: np.random.Generator, spec: dict[str, Any], mouse: str, sid: str, f: float, null_axis: bool
) -> dict[str, Any]:
    """One session's numbers on one axis, by the protocol's arithmetic on planted positions."""
    amp = (
        0.0
        if null_axis
        else max(0.05, rng.normal(spec.get("A_mean", SHAPE["A_mean"]), SHAPE["A_sd"]))
    )
    amp = amp * spec.get("A_scale", {}).get(sid, 1.0)
    session = {"A": amp, "f": f}
    lo, hi = SHAPE["trials"]
    n_r, n_l = (int(x) for x in rng.integers(int(lo), int(hi), 2))
    n_d = int(rng.integers(int(SHAPE["distractor_trials"][0]), int(SHAPE["distractor_trials"][1])))
    wi = windows_for(INSTRUCTION)
    pr = trial_positions(rng, n_r, wi, True, None, spec, session)
    pl = trial_positions(rng, n_l, wi, False, None, spec, session)
    ic = float((pr["read"] - pr["pre"]).mean() - (pl["read"] - pl["pre"]).mean())
    row: dict[str, Any] = {"session": sid, "mouse": mouse, "instruction_change": ic, "f": f}
    for name, onset in ONSET.items():
        w = windows_for(onset)
        plain = trial_positions(rng, n_l, w, False, None, spec, session)
        dis = trial_positions(rng, n_d, w, False, onset, spec, session)
        d_plain = plain["read"] - plain["pre"]
        d_dis = dis["read"] - dis["pre"]
        change = float(d_dis.mean() - d_plain.mean())
        row[name] = {
            "trials": n_d,
            "distractor_change": change,
            "pre_difference": float(dis["pre"].mean() - plain["pre"].mean()),
            "follow": change / ic if ic else float("nan"),
            "null_changes": mh.permutation_null(d_dis, d_plain, rng),
            "persisting_change": (
                float(
                    (dis["persist"] - dis["pre"]).mean() - (plain["persist"] - plain["pre"]).mean()
                )
                if "persist" in w
                else float("nan")
            ),
        }
    return row


def dataset(rng: np.random.Generator, spec: dict[str, Any]) -> list[dict[str, Any]]:
    n_sessions = spec.get("sessions", SHAPE["sessions"])
    n_mice = spec.get("mice", SHAPE["mice"])
    rows = []
    mouse_effect = {f"m{m}": rng.normal(0, spec.get("mouse_sd", 0.0)) for m in range(n_mice)}
    null_axis = rng.random(n_sessions) < spec.get("null_axis_share", 0.0)
    for k in range(n_sessions):
        mouse = f"m{k % n_mice}"
        f = spec["f"] + mouse_effect[mouse] + rng.normal(0, spec.get("f_sd", SHAPE["f_sd"]))
        if spec.get("dominant") and k == 0:
            f = spec["dominant"]["f"]
        rows.append(one_session(rng, spec, mouse, f"s{k}", f, bool(null_axis[k])))
    return rows


def read(rows: list[dict[str, Any]], name: str, rng: np.random.Generator) -> dict[str, Any]:
    """The protocol's area numbers at one onset from the rows: follow over mice and over sessions,
    the null floor, the pre gate, the admission, the persisting share."""
    mouse_of = {r["session"]: r["mouse"] for r in rows}
    ic = {r["session"]: r["instruction_change"] for r in rows}
    dc = {r["session"]: r[name]["distractor_change"] for r in rows}
    follow = mh.ratio_boot(dc, ic, rng, mouse_of)
    pre = mh.boot({r["session"]: r[name]["pre_difference"] for r in rows}, rng, mouse_of)
    floor = mh.null_floor({r["session"]: r[name]["null_changes"] for r in rows}, ic)
    persist = mh.ratio_boot(
        {r["session"]: r[name]["persisting_change"] for r in rows}, dc, rng, mouse_of
    )
    return {
        "follow": follow,
        "follow_over_sessions": mh.ratio_boot(dc, ic, rng),
        "mean_of_ratios": float(np.nanmean([r[name]["follow"] for r in rows])),
        "leave_one_out": mh.leave_one_out(dc, ic),
        "admission": mh.admission(follow, mh.boot(ic, rng, mouse_of), pre, floor),
        "decays": bool(np.isfinite(persist["interval"][1]) and persist["interval"][1] < 1),
        "changes": (dc, ic),
    }


# --- the arms --------------------------------------------------------------------------------


def arms() -> dict[str, dict[str, Any]]:
    a: dict[str, dict[str, Any]] = {
        "full_follow": {"kind": "hold", "f": 1.0, "f_sd": 0.0},
        "nothing_moves": {"kind": "hold", "f": 0.0, "f_sd": 0.0},
        "group_offset_0.5": {"kind": "hold", "f": 0.0, "f_sd": 0.0, "offset": 0.5, "tau_r": 0.5},
        "group_offset_1.0": {"kind": "hold", "f": 0.0, "f_sd": 0.0, "offset": 1.0, "tau_r": 0.5},
        "disengaged_0.3": {
            "kind": "hold",
            "f": 0.3,
            "disengaged_share": 0.3,
            "disengaged_offset": 1.0,
        },
        "dominant_session": {
            "kind": "hold",
            "f": 0.3,
            "f_sd": 0.1,
            "dominant": {"f": 1.0},
            "A_scale": {"s0": 5.0},
        },
    }
    for tau in (0.2, 0.5, 1.0):
        a[f"transient_{tau}"] = {"kind": "hold", "f": 1.0, "f_sd": 0.0, "tau_d": tau}
    for share in (0.2, 0.4):
        a[f"null_axis_{share}"] = {"kind": "hold", "f": 0.7, "null_axis_share": share}
    for n in (12, 14, 20):
        a[f"order_0.7_0.9_{n}"] = {"kind": "order", "f": 0.7, "f_other": 0.9, "sessions": n}
        a[f"order_0.5_0.9_{n}"] = {"kind": "order", "f": 0.5, "f_other": 0.9, "sessions": n}
        a[f"order_null_0.8_{n}"] = {"kind": "order", "f": 0.8, "f_other": 0.8, "sessions": n}
    for mice in (5, 6, 8):
        a[f"coverage_{mice}_mice"] = {
            "kind": "coverage", "f": 0.7, "mice": mice, "sessions": 3 * mice, "mouse_sd": 0.15,
        }  # fmt: skip
    return a


def one_dataset(spec: dict[str, Any], rng: np.random.Generator) -> dict[str, Any]:
    rows = dataset(rng, spec)
    out: dict[str, Any] = {}
    if spec["kind"] in ("hold", "coverage"):
        for name in ONSET:
            r = read(rows, name, rng)
            lo, hi = r["follow"]["interval"]
            out[name] = {
                "follow": r["follow"]["mean"],
                "covers": bool(np.isfinite(lo) and lo <= spec["f"] <= hi),
                "covers_over_sessions": bool(
                    r["follow_over_sessions"]["interval"][0]
                    <= spec["f"]
                    <= r["follow_over_sessions"]["interval"][1]
                ),
                "admitted": r["admission"]["admitted"],
                "pre_gate_failed": not r["admission"]["pre_difference_covers_0"],
                "decays": r["decays"],
                "mean_of_ratios": r["mean_of_ratios"],
                "loo_min": r["leave_one_out"].get("min", float("nan")),
                "loo_max": r["leave_one_out"].get("max", float("nan")),
            }
    else:
        other = dict(spec) | {"f": spec["f_other"], "A_mean": 4.7, "mice": 5}
        rows_other = dataset(rng, other)
        name = mh.TEST_ONSET
        a, b = read(rows_other, name, rng)["changes"], read(rows, name, rng)["changes"]
        mouse_of = {r["session"]: r["mouse"] for r in rows} | {
            r["session"] + "_o": r["mouse"] + "_o" for r in rows_other
        }
        a = ({k + "_o": v for k, v in a[0].items()}, {k + "_o": v for k, v in a[1].items()})
        out[name] = {
            "ordered": mh.ratio_difference(a, b, rng, mouse_of).get("above_0", False),
            "ordered_over_sessions": mh.ratio_difference(a, b, rng).get("above_0", False),
        }
    return out


def judge(arm: str, spec: dict[str, Any], results: list[dict[str, Any]]) -> dict[str, Any]:
    """The arm's summary and its verdict: pass, fail, or reported (no bar applies)."""
    n = len(results)
    out: dict[str, Any] = {"arm": arm, "datasets": n, "spec": spec}
    if spec["kind"] == "order":
        name = mh.TEST_ONSET
        mice = share([r[name]["ordered"] for r in results])
        over = share([r[name]["ordered_over_sessions"] for r in results])
        out |= {"ordered_over_mice": mice, "ordered_over_sessions": over}
        if spec["f"] == spec["f_other"]:
            out["verdict"] = "pass" if mice["interval"][1] <= FALSE_HIT_MAX else "fail"
        else:
            out["verdict"] = "pass" if mice["share"] >= POWER_MIN else "fail"
        return out
    for name in ONSET:
        f = np.array([r[name]["follow"] for r in results], dtype=float)
        out[name] = {
            "follow_mean": float(np.nanmean(f)),
            "follow_spread": float(np.nanstd(f)),
            "admitted": share([r[name]["admitted"] for r in results]),
            "pre_gate_failed": share([r[name]["pre_gate_failed"] for r in results]),
            "decays": share([r[name]["decays"] for r in results]),
            "coverage_over_mice": share([r[name]["covers"] for r in results]),
            "coverage_over_sessions": share([r[name]["covers_over_sessions"] for r in results]),
            "mean_of_ratios": float(np.nanmean([r[name]["mean_of_ratios"] for r in results])),
            "loo_range": [
                float(np.nanmean([r[name]["loo_min"] for r in results])),
                float(np.nanmean([r[name]["loo_max"] for r in results])),
            ],
        }
    late = out["late"]
    early = out["early"]
    if arm == "full_follow":
        out["verdict"] = "pass" if abs(late["follow_mean"] - 1) < 0.05 else "fail"
    elif arm == "nothing_moves" or arm.startswith("group_offset"):
        out["verdict"] = "pass" if late["admitted"]["interval"][1] <= FALSE_HIT_MAX else "fail"
    elif arm.startswith("transient"):
        # the early onset has room for the persisting window, the flag must catch the decay
        out["verdict"] = "pass" if early["decays"]["share"] >= POWER_MIN else "fail"
    elif spec["kind"] == "coverage":
        out["verdict"] = "pass" if late["coverage_over_mice"]["share"] >= COVERAGE_MIN else "fail"
    else:
        out["verdict"] = "reported"
    return out


def run_arm(args: tuple[str, dict[str, Any], int, Path]) -> dict[str, Any]:
    arm, spec, n, out_dir = args
    t0 = time.time()
    rng = np.random.default_rng(hd.seed("mouse_hold_twins", arm))
    results = [one_dataset(spec, rng) for _ in range(n)]
    verdict = judge(arm, spec, results) | {"seconds": time.time() - t0}
    hd.write(out_dir / f"{arm}.json.gz", {"summary": verdict, "datasets": results})
    print(
        arm, json.dumps({"verdict": verdict["verdict"], "seconds": verdict["seconds"]}), flush=True
    )
    return verdict


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("run", "estimate"):
        print(__doc__)
        return 2
    all_arms = arms()
    if argv[0] == "estimate":
        t0 = time.time()
        rng = np.random.default_rng(0)
        for arm, spec in all_arms.items():
            t = time.time()
            for _ in range(5):
                one_dataset(spec, rng)
            print(arm, f"{(time.time() - t) / 5:.2f} s a dataset")
        total = (time.time() - t0) / 5 * DATASETS
        print(f"estimate: {total:.0f} s single process for {DATASETS} datasets an arm")
        return 0
    out_dir = Path(argv[1]) if len(argv) > 1 else OUT
    n = int(argv[2]) if len(argv) > 2 else DATASETS
    chosen = argv[3:] or list(all_arms)
    out_dir.mkdir(parents=True, exist_ok=True)
    with Pool(3) as pool:
        verdicts = pool.map(run_arm, [(a, all_arms[a], n, out_dir) for a in chosen])
    (out_dir / "summary.json").write_text(
        json.dumps(
            {"datasets": n, "arms": {v["arm"]: v for v in verdicts}}, indent=1, default=float
        )
        + "\n"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
