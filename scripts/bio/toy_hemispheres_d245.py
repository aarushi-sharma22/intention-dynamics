"""D-245, the control for D-243's hemisphere test: one store read through two windows, or two stores
covering for each other? Nothing here is a result about mice except the real rates it sets beside
the twins', which come from D-243's record.

D-243 found, on Chen's undisturbed trials with each hemisphere read from its own units, that the
lick follows both hemispheres together more than either alone, a pattern one store read through two
noisy windows would also give. This runs the identical analysis on two kinds of twin of Chen's 58
standard-task sessions (``intention.bio.toy.hemispheres``), at each session's units, their split
between the hemispheres, its undisturbed trials and R:

- one store, one ball at the session's read sigma read by every cell,
- two stores, one ball for each hemisphere's cells at the session's read sigma, each pulled toward
  the well the other sits in, the pull kappa set first so that the pair's lifetime matches the
  mice's 36.5 s at the pooled read sigma (D-239), the lick read where the pair's mean ends.

Each twin's R knob brings the one-store twin's one-line R, read from all its cells, to its
session's, and the two-store twin uses the same knob. Each hemisphere is then decoded from its own
cells, and D-243's own counting runs on the drift trials (``chen_hemispheres_d243.counts``), the
hill at zero as it fell back to on the real data, each correct drift trial weighted as D-213
weighted them. Shares are pooled over twins with 95% intervals over 1,000 resamples of twins.

The reading fixed before the run: a kind of twin matches the real data when both the real
one-crossed and both-crossed follow rates lie inside its 95% intervals. If one kind matches it is
the picture, and if both do the test cannot tell.

Writes reports/toy/toy_hemispheres_d245.md and its run file.

    caffeinate -i uv run python scripts/bio/toy_hemispheres_d245.py
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chen_hemispheres_d243 as d243

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import hemispheres as hm
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2 import twins as v2_twins

FACTOR = REPO_ROOT / "reports" / "toy" / "runs" / "two_axis_sigma_factor.json.gz"
REAL = REPO_ROOT / "reports" / "bio" / "chen_fit" / "runs" / "exploratory_hemispheres_d243.json.gz"
OUT = REPO_ROOT / "reports" / "toy" / "toy_hemispheres_d245.md"
RUN = REPO_ROOT / "reports" / "toy" / "runs" / "toy_hemispheres_d245.json.gz"
RESAMPLES, SEED = 1000, 20261102
KAPPA_STEPS, LIFE_RUNS = 9, 400
HILLS = {"left": 0.0, "right": 0.0}
ROWS = (
    ("errors", "trials licked to the wrong side", "errors", "trials"),
    ("left crossed", "left ALM crossed", "left crossed", "trials"),
    ("right crossed", "right ALM crossed", "right crossed", "trials"),
    ("disagree", "the two disagree, one crossed", "disagree", "trials"),
    ("both", "both crossed", "both", "trials"),
    ("one", "one crossed: the lick follows the one that crossed",
     "disagree, lick follows the crossed one", "disagree"),
    ("both follow", "both crossed: the lick goes to the side they crossed to",
     "both, lick wrong", "both"),
    ("neither", "neither crossed: the lick goes to the wrong side", "neither, lick wrong",
     "neither"),
)  # fmt: skip


def _gz(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def calibrate_kappa(target: float, sigma: float) -> dict[str, Any]:
    """The pull kappa whose pair lifetime at ``sigma`` comes nearest ``target``, by bisection on
    log kappa between 1 and 16, the lifetime rising with kappa."""
    land = fk.store_at(1.0)
    lo, hi = np.log(1.0), np.log(16.0)
    tried = []
    for k in range(KAPPA_STEPS):
        kappa = float(np.exp((lo + hi) / 2))
        life = hm.pair_lifetime(land, sigma, kappa, runs=LIFE_RUNS, seed=SEED + k)
        tried.append({"kappa": kappa, "lifetime_s": life})
        if life > target:
            hi = np.log(kappa)
        else:
            lo = np.log(kappa)
    best = min(tried, key=lambda x: abs(np.log(x["lifetime_s"] / target)))
    return {"target_s": target, "sigma": sigma, "tried": tried, "kappa": best["kappa"],
            "lifetime_s": best["lifetime_s"]}  # fmt: skip


def _knob(twin: v2_twins.Twin) -> dict[str, Any]:
    cfg = fk.config()
    lam, reached, _ = ss.calibrate(lambda v: hm.full_reading(twin, cfg, v), twin.R)
    return {"session": twin.session, "lam": lam, "R": reached, "target": twin.R}


def _build(job: tuple[v2_twins.Twin, float, float]) -> dict[str, Any]:
    twin, lam, kappa = job
    cfg = fk.config()
    out: dict[str, Any] = {"session": twin.session}
    for mode in ("one", "two"):
        got = hm.build(twin, cfg, mode=mode, lam=lam, kappa=kappa)
        out[mode] = got if isinstance(got, str) else {
            "counts": d243.counts(got, HILLS), "errors_all": got["errors_all"]}  # fmt: skip
    return out


def summary(per: list[dict[str, float]], draws: np.ndarray) -> dict[str, Any]:
    for c in per:
        c["disagree"] = c["left only"] + c["right only"]
    out = {}
    for key, _, num, den in ROWS:
        n = np.array([c[num] for c in per])
        d = np.array([c[den] for c in per])
        boot = [n[k].sum() / d[k].sum() for k in draws if d[k].sum() > 0]
        out[key] = {"share": float(n.sum() / d.sum()) if d.sum() else None,
                    "interval": (np.percentile(boot, [2.5, 97.5]).tolist()
                                 if boot else None)}  # fmt: skip
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    factor = _gz(FACTOR)
    kappa = calibrate_kappa(float(factor["lifetime_s"]), float(factor["pooled_read_sigma"]))
    twins = [t for t in v2_twins.load()[0] if t.standard]
    with ProcessPoolExecutor(max_workers=3) as pool:
        knobs = list(pool.map(_knob, twins))
        lam = {k["session"]: k["lam"] for k in knobs}
        built = list(pool.map(_build, [(t, lam[t.session], kappa["kappa"]) for t in twins]))
    result: dict[str, Any] = {}
    failed: dict[str, list[str]] = {}
    for mode in ("one", "two"):
        ok = [b[mode]["counts"] for b in built if not isinstance(b[mode], str)]
        failed[mode] = [f"{b['session']}, {b[mode]}" for b in built if isinstance(b[mode], str)]
        draws = np.random.default_rng(SEED).integers(0, len(ok), size=(RESAMPLES, len(ok)))
        result[mode] = summary(ok, draws) | {"twins": len(ok)}
    real = _gz(REAL)["shares"]
    real_rows = {key: real[num] for key, _, num, _ in ROWS}
    verdict = {}
    for mode in ("one", "two"):
        inside = []
        for key in ("one", "both follow"):
            iv = result[mode][key]["interval"]
            inside.append(bool(iv and iv[0] <= real_rows[key]["share"] <= iv[1]))
        verdict[mode] = all(inside)
    run = {"commit": commit, "kappa": kappa, "knobs": knobs, "result": result, "real": real_rows,
           "verdict": verdict, "failed": failed, "seconds": time.time() - start}  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(run, fh, default=float)
    lines = note(run)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _s(x: dict[str, Any] | None) -> str:
    if not x or x["share"] is None:
        return "none"
    iv = x["interval"]
    return f"{100 * x['share']:.1f}% ({100 * iv[0]:.1f} to {100 * iv[1]:.1f})"


def note(r: dict[str, Any]) -> list[str]:
    k, res, real, ver = r["kappa"], r["result"], r["real"], r["verdict"]
    reached = [x["R"] / x["target"] for x in r["knobs"] if x["R"]]
    if ver["one"] and ver["two"]:
        reading = "Both kinds match, so the test cannot tell one store from two."
    elif ver["one"]:
        reading = (
            "Only the one-store twins match: the pattern is one store read through two windows."
        )
    elif ver["two"]:
        reading = (
            "Only the two-store twins match: the pattern is two stores covering for each other."
        )
    else:
        reading = "Neither kind matches both follow rates."
    rows = [f"| {label} | {_s(real.get(key))} | {_s(res['one'][key])} | {_s(res['two'][key])} |"
            for key, label, _, _ in ROWS]  # fmt: skip
    return [
        "# D-245, the control for D-243: one store read through two windows, or two stores?",
        "",
        f"Built by `scripts/bio/toy_hemispheres_d245.py` at {r['commit'][:7]}. Nothing here is a "
        "result about mice except the real column, which is D-243's record. The twins copy Chen's "
        f"standard-task sessions, {res['one']['twins']} one-store and {res['two']['twins']} "
        "two-store, each at its session's units, their split between the hemispheres, its "
        "undisturbed trials and its read sigma, each twin's R knob bringing its one-store twin's "
        f"one-line R to its session's, reached R over target {np.median(reached):.2f} at the "
        "median. The two stores' pull toward each other's well is "
        f"{k['kappa']:.2f} per second, which gives the pair a lifetime of {k['lifetime_s']:.1f} s "
        f"at the pooled read sigma {k['sigma']:.3f}, against the target {k['target_s']:.1f} s. "
        "Each hemisphere is read from its own cells and counted as D-243 counts the real data, "
        "the hill at zero, correct drift trials weighted as D-213 weighted them. Intervals are "
        "95% over 1,000 resamples of sessions for the real data and of twins for the twins.",
        "",
        "| quantity | real, D-243 | one store | two stores |",
        "|---|---|---|---|",
        *rows,
        "",
        "The reading fixed before the run: a kind of twin matches the real data when both the "
        "real one-crossed and both-crossed follow rates lie inside its 95% intervals. "
        f"One store: {'matches' if ver['one'] else 'does not match'}. Two stores: "
        f"{'matches' if ver['two'] else 'does not match'}. {reading}",
        "",
        "Twins left out: "
        + (", ".join(f"{m}: {', '.join(v)}" for m, v in r["failed"].items() if v) or "none") + ".",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
