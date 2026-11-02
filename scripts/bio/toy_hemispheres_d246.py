"""D-246, the hemisphere control rebuilt with two calibrations taken from the real data. Nothing
here is a result about mice except the real rates it sets beside the twins', from D-243's record.

D-245's twins missed two things the mice have (`reports/toy/toy_hemispheres_d245.md`): the mice
lick wrong on 7.0% of trials where neither hemisphere crossed, the twins almost never, and each real
hemisphere crosses on about 30% of trials, the twins' on 16% to 23%. Both kinds of twin are rebuilt
(``intention.bio.toy.hemispheres``) with D-245's R knobs and, for two stores, D-245's pull, which
gives the pair the mice's lifetime, and two settings calibrated for each kind:

- each hemisphere's read noise, a multiplier on its cells' R knob, set by bisection so that its
  crossing rate, pooled over twins as D-243 pools it, matches the real one, 29.6% on the left and
  31.4% on the right,
- lapses, trials whose lick goes to the wrong side whatever the store holds, at the share that
  brings the twins' wrong licks on trials where neither hemisphere crossed to the real 7.0%: a lapse
  adds an error only where the store made none, so the share is (7.0% less the twins' rate without
  lapses) over (one less that rate).

The multipliers are set without lapses, the lapse share from a run at those multipliers, and the
table from a final run with both, whose crossing rates and no-crossing error rate are reported as
reached. The reading, fixed before the run, as D-246 gives it: a kind matches a rate when the real
rate lies inside its 95% interval. If one kind matches both the one-crossed and the both-crossed
follow rates, it is the picture. If both kinds match both, or each matches one, the test cannot
tell. If no kind matches both and one matches neither, something else is missing, to be named.

Writes reports/toy/toy_hemispheres_d246.md and its run file.

    caffeinate -i uv run python scripts/bio/toy_hemispheres_d246.py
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
import toy_hemispheres_d245 as d245

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import hemispheres as hm
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import twins as v2_twins

D245 = REPO_ROOT / "reports" / "toy" / "runs" / "toy_hemispheres_d245.json.gz"
OUT = REPO_ROOT / "reports" / "toy" / "toy_hemispheres_d246.md"
RUN = REPO_ROOT / "reports" / "toy" / "runs" / "toy_hemispheres_d246.json.gz"
RESAMPLES, SEED = 1000, 20261102
STEPS = 7
MODES = ("one", "two")


def _build(job: tuple[v2_twins.Twin, str, float, float, float, dict[str, float]]) -> Any:
    twin, mode, lam, kappa, lapse, info = job
    got = hm.build(twin, fk.config(), mode=mode, lam=lam, kappa=kappa, lapse=lapse, info=info)
    return got if isinstance(got, str) else d243.counts(got, d245.HILLS)


def run_all(
    pool: ProcessPoolExecutor, twins: list[v2_twins.Twin], *, mode: str, lam: dict[str, float],
    kappa: float, lapse: float, info: dict[str, float],
) -> list[dict[str, float]]:  # fmt: skip
    jobs = [(t, mode, lam[t.session], kappa, lapse, info) for t in twins]
    return [c for c in pool.map(_build, jobs) if not isinstance(c, str)]


def pooled(per: list[dict[str, float]], num: str, den: str) -> float:
    return float(sum(c[num] for c in per) / sum(c[den] for c in per))


def calibrate(
    pool: ProcessPoolExecutor, twins: list[v2_twins.Twin], *, mode: str, lam: dict[str, float],
    kappa: float, target: dict[str, float],
) -> dict[str, Any]:  # fmt: skip
    """Each hemisphere's multiplier, by bisection on its log between 0.05 and 2, the crossing rate
    falling as the multiplier, and with it the read's information, rises. Both run together."""
    lo = {h: np.log(0.05) for h in target}
    hi = {h: np.log(2.0) for h in target}
    tried = []
    for _ in range(STEPS):
        info = {h: float(np.exp((lo[h] + hi[h]) / 2)) for h in target}
        per = run_all(pool, twins, mode=mode, lam=lam, kappa=kappa, lapse=0.0, info=info)
        got = {h: pooled(per, f"{h} crossed", "trials") for h in target}
        tried.append({"info": info, "crossed": got})
        for h, aim in target.items():
            if got[h] > aim:
                lo[h] = np.log(info[h])  # too noisy: more information
            else:
                hi[h] = np.log(info[h])
    best = {}
    for h, aim in target.items():
        gaps = [abs(x["crossed"][h] - aim) for x in tried]
        best[h] = tried[int(np.argmin(gaps))]["info"][h]
    return {"tried": tried, "info": best}


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    prior = d245._gz(D245)
    real = prior["real"]
    lam = {k["session"]: k["lam"] for k in prior["knobs"]}
    kappa = float(prior["kappa"]["kappa"])
    target = {"left": real["left crossed"]["share"], "right": real["right crossed"]["share"]}
    no_cross = real["neither"]["share"]
    twins = [t for t in v2_twins.load()[0] if t.standard]
    out: dict[str, Any] = {"commit": commit, "kappa": kappa, "targets": {"crossed": target,
                           "neither wrong": no_cross}, "modes": {}}  # fmt: skip
    with ProcessPoolExecutor(max_workers=3) as pool:
        for mode in MODES:
            k = kappa if mode == "two" else 0.0
            cal = calibrate(pool, twins, mode=mode, lam=lam, kappa=k, target=target)
            base = pooled(run_all(pool, twins, mode=mode, lam=lam, kappa=k, lapse=0.0,
                                  info=cal["info"]), "neither, lick wrong", "neither")  # fmt: skip
            lapse = max((no_cross - base) / (1 - base), 0.0)
            per = run_all(pool, twins, mode=mode, lam=lam, kappa=k, lapse=lapse, info=cal["info"])
            draws = np.random.default_rng(SEED).integers(0, len(per), size=(RESAMPLES, len(per)))
            out["modes"][mode] = {
                "calibration": cal, "base_neither_wrong": base, "lapse": lapse,
                "twins": len(per), "result": d245.summary(per, draws),
            }  # fmt: skip
    rows = d245.ROWS
    match = {m: {key: bool(out["modes"][m]["result"][key]["interval"][0] <= real[key]["share"]
                           <= out["modes"][m]["result"][key]["interval"][1])
                 for key in ("one", "both follow")} for m in MODES}  # fmt: skip
    full = {m: all(match[m].values()) for m in MODES}
    some = {m: any(match[m].values()) for m in MODES}
    if full["one"] != full["two"]:
        kind = "one" if full["one"] else "two"
        reading = f"the {kind}-store twins match both rates and are the picture"
    elif full["one"] and full["two"]:
        reading = "both kinds match both rates, so the test cannot tell"
    elif some["one"] and some["two"]:
        reading = "each kind matches one rate, so the test cannot tell"
    else:
        reading = "no kind matches both rates and one matches neither, so something else is missing"
    out |= {"real": real, "match": match, "reading": reading, "seconds": time.time() - start}
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out, rows)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any], rows: Any) -> list[str]:
    m1, m2 = r["modes"]["one"], r["modes"]["two"]
    table = [f"| {label} | {d245._s(r['real'].get(key))} | {d245._s(m1['result'][key])} | "
             f"{d245._s(m2['result'][key])} |" for key, label, _, _ in rows]  # fmt: skip

    def setting(m: dict[str, Any]) -> str:
        i = m["calibration"]["info"]
        return (f"the read's information on the left {i['left']:.3f} and on the right "
                f"{i['right']:.3f} of D-245's, and lapses on {100 * m['lapse']:.1f}% of trials, "
                "the no-crossing error rate without them "
                f"{100 * m['base_neither_wrong']:.1f}%")  # fmt: skip

    t = r["targets"]
    return [
        "# D-246, the hemisphere control with lapses and each hemisphere's noise calibrated",
        "",
        f"Built by `scripts/bio/toy_hemispheres_d246.py` at {r['commit'][:7]}. Nothing here is a "
        "result about mice except the real column, which is D-243's record. Both kinds of twin "
        "keep D-245's R knobs, and the two stores D-245's pull, "
        f"{r['kappa']:.2f} per second, which gives the pair the mice's lifetime. Each is "
        "calibrated to two real rates: each hemisphere's crossing rate, "
        f"{100 * t['crossed']['left']:.1f}% on the left and {100 * t['crossed']['right']:.1f}% on "
        "the right, by a multiplier on that hemisphere's cells' R knob, and the wrong licks on "
        f"trials where neither crossed, {100 * t['neither wrong']:.1f}%, by lapses, trials whose "
        "lick goes to the wrong side whatever the store holds. One store: "
        f"{setting(m1)}. Two stores: {setting(m2)}. The rows below are from the final run with "
        "both settings, its crossing and no-crossing rates as reached. Intervals are 95% over "
        "1,000 resamples of sessions for the real data and of twins for the twins.",
        "",
        "| quantity | real, D-243 | one store | two stores |",
        "|---|---|---|---|",
        *table,
        "",
        "The reading fixed before the run, as D-246 gives it: a kind matches a rate when the real "
        "rate lies inside its 95% interval. One store matches the one-crossed rate: "
        f"{'yes' if r['match']['one']['one'] else 'no'}, the both-crossed rate: "
        f"{'yes' if r['match']['one']['both follow'] else 'no'}. Two stores: "
        f"{'yes' if r['match']['two']['one'] else 'no'} and "
        f"{'yes' if r['match']['two']['both follow'] else 'no'}. So {r['reading']}.",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
