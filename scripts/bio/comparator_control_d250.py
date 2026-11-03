"""D-250's twin control: does the decode alone make an averaged reading beat the go cue? Nothing
here is a result about mice except the real column, D-250's Chen record.

On Chen's undisturbed drift trials the leaky integral and the last 600 ms read the lick better than
the position at the go cue (D-250), but the go-cue reading is one 50 ms bin and carries the
decode's whole per-bin read error, so any average over bins could win by lowering it alone. This
runs D-250's lick fit on twins whose comparator is instant by construction: D-246's one-store twins
of Chen's 58 standard-task sessions, the ball on Chen's fitted store at each session's read sigma,
the lick read where the ball sits at the go cue against the store's unstable point, with D-246's
2.2% lapses, every cell decoded together at D-245's R knob as the twins' one-line R was set, with
D-245's and D-246's random numbers (``intention.bio.toy.hemispheres``). Each twin's drift trials and
their decoded delay go through D-250's cross-validation unchanged (``comparator_d250``), every twin
held out in turn, tau chosen for each held-out twin on the others.

The reading, fixed before the run as Aarushi ruled it. If on the twins the leaky integral beats the
go cue with an interval clear of zero, the decode alone produces the real data's win, and the
comparator's form stays out of the parameter table. If the go cue ties or wins on the twins, the
real data's win stands as the comparator's, and the leaky integral's entry to the table goes to
Aarushi. Beside it, not part of it: the twins' margin of the leaky integral over the go cue against
Chen's, 0.0740 (0.0544 to 0.0915).

Writes reports/toy/toy_comparator_control_d250.md and its run file.

    caffeinate -i uv run python scripts/bio/comparator_control_d250.py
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
import comparator_d250 as d250
import toy_hemispheres_d245 as d245
import toy_hemispheres_d246 as d246

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import hemispheres as hm
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2 import twins as v2_twins

OUT = REPO_ROOT / "reports" / "toy" / "toy_comparator_control_d250.md"
RUN = REPO_ROOT / "reports" / "toy" / "runs" / "toy_comparator_control_d250.json.gz"


def positions(job: tuple[v2_twins.Twin, float, float]) -> dict[str, Any]:
    """One twin's drift trials: the decoded delay and the lick to the right, the lick read at the
    go cue from the ball with lapses."""
    twin, lam, lapse = job
    cfg = fk.config()
    timing = ss.chen_timing(twin)
    land = fk.store_at(1.0)
    side, site = ss.layout(twin, hm.seed_of(twin, "layout"), {})
    cells = ss.knob(ss.draw(cfg, twin.units, hm.seed_of(twin, "cells")), lam)
    left = ss.hemispheres(twin.units, twin.left_share)
    z = fk.ball(land, timing, side, site, twin.sigma, push=None, seed=hm.seed_of(twin, "ball"),
                config=cfg)  # fmt: skip
    lick = fk.sides(land, z[:, -1])
    lapsed = np.random.default_rng(hm.seed_of(twin, "lapse")).random(side.size) < lapse
    lick = np.where(lapsed, -side, lick).astype(np.int8)
    base = ss.counts(cells, z, left, site, timing.light())
    dec = ss.decode(base, side, lick == side, np.zeros(side.size, dtype=bool), go=timing.go,
                    split_seed=hm.seed_of(twin, "training"))  # fmt: skip
    if isinstance(dec, str):
        return {"session": twin.session, "failure": dec}
    bin_s = ss.SETTINGS.bin_s
    delay = (dec.starts >= timing.sample_s - 1e-9) & (dec.starts + bin_s <= dec.go + 1e-9)
    zz = dec.z[np.ix_(dec.drift_trials, np.flatnonzero(delay))]
    ago = dec.go - (dec.starts[delay] + bin_s / 2)
    return {"session": twin.session, "failure": "", "z": zz.tolist(), "ago": ago.tolist(),
            "y": (lick[dec.drift_trials] == 1).astype(int).tolist()}  # fmt: skip


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    lam = {k["session"]: k["lam"] for k in d245._gz(d246.D245)["knobs"]}
    lapse = float(d245._gz(d246.RUN)["modes"]["one"]["lapse"])
    twins = [t for t in v2_twins.load()[0] if t.standard]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(positions, [(t, lam[t.session], lapse) for t in twins]))
    rows = [g for g in got if not g["failure"]]
    cv = d250.cross_validate(rows)
    twin = d250.lick_summary(cv) | {
        "sessions": len(rows), "failed": [f"{g['session']}, {g['failure']}" for g in got
                                         if g["failure"]]}  # fmt: skip
    real = d245._gz(d250.RUN)["lick"]["chen2021"]
    # the leaky integral less the go cue, per trial, whichever reading is best
    diff = np.array(cv["held"]["leaky"]) - np.array(cv["held"]["go cue"])
    n = np.array(cv["trials"], dtype=float)
    draws = np.random.default_rng(d250.SEED).integers(0, n.size, size=(d250.RESAMPLES, n.size))
    leaky_over_go = float(diff.sum() / n.sum())
    leaky_iv = np.percentile([diff[d].sum() / n[d].sum() for d in draws], [2.5, 97.5]).tolist()
    clear = bool(leaky_iv[0] > 0)
    out = {"commit": commit, "lapse": lapse, "twins": twin, "real": real,
           "leaky_over_go": leaky_over_go, "leaky_over_go_interval": leaky_iv,
           "instrument": clear, "seconds": time.time() - start}  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def note(r: dict[str, Any]) -> list[str]:
    t, real = r["twins"], r["real"]
    rows = []
    for nm in d250.READINGS:
        cells = []
        for x in (t, real):
            gap = "best"
            if nm != x["best"]:
                behind = d250._iv(x["behind_interval"][nm], fmt=".4f")
                gap = f"{x['behind_best'][nm]:.4f} ({behind})"
            cells.append(f"{x['per_trial'][nm]:.4f} | {gap}")
        rows.append(f"| {nm} | {cells[0]} | {cells[1]} |")
    iv = r["leaky_over_go_interval"]
    reading = (
        "the leaky integral beats the go cue on the twins with an interval clear of zero, so the "
        "decode alone produces the real data's win, and the comparator's form stays out of the "
        "parameter table"
        if r["instrument"]
        else "the go cue ties or wins against the leaky integral on the twins, so the real data's "
        "win stands as the comparator's, and the leaky integral's entry to the table goes to "
        "Aarushi"
    )
    return [
        "# D-250's twin control, the lick on twins whose comparator is instant",
        "",
        f"Built by `scripts/bio/comparator_control_d250.py` at {r['commit'][:7]}. Nothing here is "
        "a result about mice except the real column, D-250's Chen record. D-246's one-store twins "
        f"of Chen's {t['sessions']} standard-task sessions, the lick read from the ball at the go "
        f"cue with {100 * r['lapse']:.1f}% lapses, every cell decoded at D-245's R knob, through "
        "D-250's cross-validation. Intervals are 95% over 1,000 resamples of twins and of "
        "sessions.",
        "",
        "| reading | twins, held-out log-likelihood per trial | twins, behind the best | Chen, "
        "held-out log-likelihood per trial | Chen, behind the best |",
        "|---|---|---|---|---|",
        *rows,
        "",
        f"On the twins the leaky integral's tau is {t['tau']:.3f} s, against Chen's "
        f"{real['tau']:.3f} s. The leaky integral's margin over the go cue on the twins is "
        f"{r['leaky_over_go']:.4f}"
        + (f" ({d250._iv(iv, fmt='.4f')})" if iv else "")
        + f", against Chen's {real['behind_best']['go cue']:.4f} "
        f"({d250._iv(real['behind_interval']['go cue'], fmt='.4f')}). Twins left out: "
        f"{', '.join(t['failed']) or 'none'}.",
        "",
        f"The reading fixed before the run: {reading}.",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
