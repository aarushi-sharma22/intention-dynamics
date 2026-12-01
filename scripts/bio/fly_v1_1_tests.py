"""Fly v1.1's tests (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281, amended by D-282), run
after the presets on the same clean commit, the 60° group's signed outside not read.

- Test A: the jumps preset's goal, its moved share at the bar jumps and at sham onsets, at the
  middle stiffness from the presets' record and at the low and high beside, against the flies'
  intervals, 48% to 63% and 70% to 80%. The miss closes if both lie within them.
- Its check: 200 engine flies of the `mussellspires2024` trial, 600 s each with no jump, read with
  the row's read error and random mask, each read by Measurement A's multi-lag line, their median
  sigma against the flies' whole-recording interval.
- The light preset beside v1's, a consequence of the goal changes and not a test.
- Test B's two predictions from the engine: the signed outside from the falloff row, 82.3° times
  2^(-148/w), with its range across w's interval, and the engine's own signed and unsigned outside
  from the partial preset, the unsigned against the flies' 30° as a second reading.
- The presets whose rows did not move, against v1's record at the tag engine-fly-v1.

    uv run python scripts/bio/fly_v1_1_tests.py

Writes `reports/bio/fly_v1_1/tests.json` and `reports/bio/fly_v1_1/tests.md`.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine_fly_presets as presets
import fly_v1_1_goal_changes as measure_a

from intention.bio.data.format import git_commit
from intention.bio.engine.fly import STIFFNESS, FlyTrial, run_fly
from intention.bio.engine.fly_presets import FLY_PRESETS, maimon_jumps
from intention.bio.engine.params import Parameters

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_v1_1"
MP = REPO / "reports" / "bio" / "mussellspires2024_scout"
CHECK_RUNS, CHECK_SECONDS, CHECK_SEED = 200, 600.0, 20261201
#: The presets whose rows did not move, and the jumps preset's compass, must come out as v1's.
UNMOVED = ("kim2017_bump_shifting", "kim2017_three_site", "kim2017_control", "kim2019_training")
NAMES = {
    "kim2017_bump_shifting": "Kim 2017's bump shifting",
    "kim2017_three_site": "three-site power",
    "kim2017_control": "the control flies",
    "kim2019_training": "Kim 2019's training",
    "maimon_jumps, compass": "the jumps preset's compass",
}


def jload(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def within(v: float, lo: float, hi: float) -> dict[str, Any]:
    gap = 0.0 if lo <= v <= hi else (v - hi if v > hi else v - lo)
    return {"value": v, "interval": [lo, hi], "within": lo <= v <= hi, "by": gap}


def check_sigma(p: Parameters, stiffness: str) -> dict[str, Any]:
    o = run_fly(
        FlyTrial("mussellspires2024", CHECK_SECONDS, stiffness=stiffness),
        CHECK_RUNS,
        seed=CHECK_SEED,
        params=p,
    )
    sig, negative = [], 0
    for k in range(o.read["goal"].shape[0]):
        rd = o.read["goal"][k]
        r = {
            "recording": f"engine {k}",
            "t": o.times,
            "readable": np.isfinite(rd),
            "phase": np.where(np.isfinite(rd), rd, 0.0),
            "abf_t": np.array([0.0]),
            "abf_stimid": np.array([0.0]),
            "dt": float(np.median(np.diff(o.times))),
        }
        s = measure_a.whole_noise([r]).get("sigma")
        if s is None:
            negative += 1
        else:
            sig.append(s)
    return {"median": float(np.median(sig)), "flies": len(sig), "negative_slope": negative}


def main() -> int:
    t0 = time.time()
    commit = git_commit(REPO)
    p = Parameters.load()
    rec = jload(REPO / "reports" / "engine" / "fly_v1_presets.json")
    if rec["commit"] != commit[:7]:
        print(f"the presets' record is at {rec['commit']}, not this commit {commit[:7]}")
        return 1
    v1 = json.loads(
        subprocess.run(
            ["git", "show", "engine-fly-v1:reports/engine/fly_v1_presets.json"],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    res, res1 = rec["results"], v1["results"]

    # Test A
    sham_f = jload(MP / "checks_outside_spec.json")["sham_onsets_FC2"]["moves"]
    moved_f = jload(MP / "step4.json")["4d"]["FC2"]["summary"]["both"]
    k_jumps = [pr.name for pr in FLY_PRESETS].index("maimon_jumps")
    test_a: dict[str, Any] = {}
    for stiff in STIFFNESS:
        goal = (
            res["maimon_jumps"]
            if stiff == "middle"
            else maimon_jumps(p, presets.RUNS, presets.SEED + 1000 * k_jumps, stiff)
        )["engine"]["goal"]
        test_a[stiff] = {
            "sham": within(goal["moved at sham onsets"]["value"], *sham_f["interval"]),
            "moved": within(goal["moved"]["value"], *moved_f["moved_interval"]),
            "sham_engine_interval": goal["moved at sham onsets"]["interval"],
            "moved_engine_interval": goal["moved"]["interval"],
        }
        print(f"Test A {stiff} done at {time.time() - t0:.0f} s", flush=True)
    mid = test_a["middle"]
    test_a["flies"] = {"sham": sham_f["share"], "moved": moved_f["moved_share"]}
    test_a["v1"] = {
        k: res1["maimon_jumps"]["engine"]["goal"][k]["value"]
        for k in ("moved", "moved at sham onsets")
    }
    test_a["closes"] = bool(mid["sham"]["within"] and mid["moved"]["within"])

    # its check
    whole = jload(OUT / "goal_changes.json")["whole_recording_noise"]["sigma"]
    check: dict[str, Any] = {"flies": whole}
    for stiff in STIFFNESS:
        c = check_sigma(p, stiff)
        check[stiff] = c | within(c["median"], *whole["interval"])
        print(f"check {stiff} done at {time.time() - t0:.0f} s", flush=True)
    check["met"] = bool(check["middle"]["within"])

    # the light, a consequence
    light = {
        "v1.1": res["maimon_light"],
        "v1": res1["maimon_light"],
        "before_d276_v1.1": res["maimon_light, before D-276"],
        "before_d276_v1": res1["maimon_light, before D-276"],
    }

    # Test B's two predictions
    mf = jload(OUT / "map_falloff.json")
    part = res["kim2019_partial"]
    inside = float(part["inside_set_deg"])
    w, (lo, hi) = mf["w_deg"], mf["w_interval_deg"]
    d = 148.0
    flies_abs = part["measured"]["outside"]
    test_b = {
        "distance_deg": d,
        "signed_predicted_deg": inside * 2.0 ** (-d / w),
        "signed_range_deg": [inside * 2.0 ** (-d / lo), inside * 2.0 ** (-d / hi)],
        "signed_engine_deg": part["outside, signed"],
        "unsigned_engine_deg": part["outside"],
        "unsigned_flies_deg": flies_abs,
        "unsigned": within(part["outside"]["value"], *flies_abs["interval"]),
        "inside_engine_deg": part["inside"],
        "w_deg": w,
        "w_interval_deg": [lo, hi],
        "signed_read": "not yet, by the spec's order",
    }

    # the presets nothing moved
    same = {name: res[name] == res1[name] for name in UNMOVED}
    same["maimon_jumps, compass"] = (
        res["maimon_jumps"]["engine"]["compass"] == res1["maimon_jumps"]["engine"]["compass"]
    )
    record = {
        "commit": commit[:7],
        "presets_record": rec["commit"],
        "test_a": test_a,
        "check": check,
        "light": light,
        "test_b": test_b,
        "unchanged_from_v1": same,
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tests.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    (OUT / "tests.md").write_text(report(record), encoding="utf-8")
    print(
        json.dumps(
            {
                "test_a": {s: {k: test_a[s][k] for k in ("sham", "moved")} for s in STIFFNESS},
                "closes": test_a["closes"],
                "check": {s: check[s] for s in STIFFNESS},
                "met": check["met"],
                "test_b": {
                    k: test_b[k]
                    for k in (
                        "signed_predicted_deg",
                        "signed_range_deg",
                        "signed_engine_deg",
                        "unsigned",
                    )
                },
                "unchanged": same,
            },
            indent=1,
        )
    )
    return 0


def pct(x: float) -> str:
    return f"{100 * x:.0f}%"


def wi(x: dict[str, Any]) -> str:
    return "within" if x["within"] else "outside"


def where(x: dict[str, Any]) -> str:
    """Where a value lies against the flies' interval, in points."""
    if x["within"]:
        return "lies within the flies' interval"
    side = "above" if x["by"] > 0 else "below"
    return f"lies {abs(x['by']) * 100:.0f} points {side} the flies' interval"


def share_cell(a: dict[str, Any], key: str) -> str:
    e = a[f"{key}_engine_interval"]
    return f"{pct(a[key]['value'])} ({pct(e[0])} to {pct(e[1])}) | {wi(a[key])}"


def report(r: dict[str, Any]) -> str:
    a, c, b = r["test_a"], r["check"], r["test_b"]
    rows = [
        f"| {s} | {share_cell(a[s], 'sham')} | {share_cell(a[s], 'moved')} |" for s in STIFFNESS
    ]
    crow = [
        f"| {s} | {c[s]['median']:.2f} | {c[s]['flies']} | "
        f"{'within' if c[s]['within'] else 'outside'} |"
        for s in STIFFNESS
    ]
    lv11, lv1 = r["light"]["v1.1"], r["light"]["v1"]
    lrows = []
    for k, m in lv11["measured"].items():
        for s in ("low", "high"):
            lrows.append(
                f"| {k}, {s} stiffness | {presets.iv(lv1[f'stiffness {s}'][k])} | "
                f"{presets.iv(lv11[f'stiffness {s}'][k])} | {presets.iv(m)} |"
            )
    sm = a["middle"]
    lines = [
        "# Fly v1.1, the tests",
        "",
        f"Run by `scripts/bio/fly_v1_1_tests.py` at {r['commit']} after the presets at the same "
        "commit, by the spec's rules (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281, "
        "amended by D-282). The 60° group's signed outside was not read when this was written. "
        "The record is `reports/bio/fly_v1_1/tests.json`.",
        "",
        "## Test A, the goal's moved shares",
        "",
        "The jumps preset's goal with the goal changes, read by D-266's windows and bound with the "
        f"row's read error and mask. The flies: {pct(a['flies']['sham'])} at sham onsets "
        f"({pct(sm['sham']['interval'][0])} to {pct(sm['sham']['interval'][1])}) and "
        f"{pct(a['flies']['moved'])} at the jumps ({pct(sm['moved']['interval'][0])} to "
        f"{pct(sm['moved']['interval'][1])}). v1's engine: {pct(a['v1']['moved at sham onsets'])} "
        f"and {pct(a['v1']['moved'])}.",
        "",
        "| stiffness | sham onsets | against the flies | jumps | against the flies |",
        "|---|---|---|---|---|",
        *rows,
        "",
        f"At the middle stiffness the miss {'closes' if a['closes'] else 'does not close'}. "
        f"The sham rate {where(sm['sham'])}, and the moved share {where(sm['moved'])}.",
        "",
        "## Test A's check, the whole-recording sigma",
        "",
        f"{CHECK_RUNS} engine flies of 600 s each with no jump, read with the row's read error and "
        "random mask and by Measurement A's multi-lag line, against the flies' "
        f"{c['flies']['median']:.2f} ({c['flies']['interval'][0]:.2f} to "
        f"{c['flies']['interval'][1]:.2f}). The check is "
        f"{'met' if c['met'] else 'not met'} at the middle stiffness.",
        "",
        "| stiffness | median sigma | flies with a sigma | against the flies |",
        "|---|---|---|---|",
        *crow,
        "",
        "## The light on the goal, a consequence",
        "",
        "The goal changes act under the light and after it. Beside v1's engine and the record:",
        "",
        "| reading | v1 | v1.1 | measured |",
        "|---|---|---|---|",
        *lrows,
        "",
        "## Test B, the two predictions",
        "",
        f"The signed outside at {b['distance_deg']:.0f}° from the edge, from the falloff row: "
        f"{b['signed_predicted_deg']:.1f}°, with {b['signed_range_deg'][0]:.1f}° to "
        f"{b['signed_range_deg'][1]:.1f}° across w's interval, {b['w_interval_deg'][0]:.1f}° to "
        f"{b['w_interval_deg'][1]:.1f}°. The range is wide and a hit inside it weak. The engine's "
        "own signed outside, with its read and drift, is "
        f"{presets.iv(b['signed_engine_deg'], 1)} degrees. The flies' signed outside is read after "
        "this, in its own commit.",
        "",
        f"The unsigned outside, the engine's own under the falloff with its noise and mask: "
        f"{presets.iv(b['unsigned_engine_deg'], 1)} degrees, against the flies' "
        f"{presets.iv(b['unsigned_flies_deg'], 1)} degrees, read by D-274, a second reading. It "
        f"{'lies within' if b['unsigned']['within'] else 'lies outside'} the flies' interval.",
        "",
        "## The presets whose rows did not move",
        "",
        "Against v1's record at the tag engine-fly-v1: "
        + ", ".join(
            f"{NAMES.get(k, k)} {'identical' if v else 'changed'}"
            for k, v in r["unchanged_from_v1"].items()
        )
        + ".",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
