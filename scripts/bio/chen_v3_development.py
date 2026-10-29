"""Development readings for v3, not results: the pooled statistics of Claims A and C on Chen's fit
half (D-199, `docs/bio/phase1_v3_design.md` section 6).

On the standard-task sessions with a sigma in the v2 fit, each session's coding direction is built
as Route A builds it inside the nuisance table's instrument (``reading.instrument``), from the
training half of its undisturbed correct trials, and trials are projected on it with no per-trial
decode. A trial's endpoint is its projection's mean over the last 100 ms of the delay, normalised
so that the session's undisturbed correct drift trials have their right median at 1 and their left
median at 0, as Inagaki 2019 normalised theirs. The silenced trials are the fit half's, as the v2
fit read them through the lock (``chen.fit_half_rows``), and the undisturbed trials are the drift
trials, correct and incorrect. No score-half trial is binned and no silenced trial's outcome is
read.

- Claim A's pooled statistic, Inagaki's (Extended Data Fig. 9g of the preprint): the proportion of
  endpoints in a bin at 0.5 against the mean proportion in bins at 0 and 1, with a hierarchical
  bootstrap of 1,000 iterations, sessions and then trials within them. p is the share of
  iterations whose middle proportion is the higher. The text read does not state the bins' width,
  so it is read at 0.1 and 0.2, with v1's middle share, between 0.25 and 0.75, beside it.
- Claim C's two: per site and instructed side, the silenced endpoints' median less the undisturbed
  drift trials' median, and the flip share, the share of endpoints on the other side of 0.5 from
  the instructed side, each with a 95% interval over 1,000 resamples of sessions.

Writes reports/bio/chen_fit/v3_development.md and its run file.

    uv run python scripts/bio/chen_v3_development.py
"""

from __future__ import annotations

import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.data import lock
from intention.bio.data.format import Session, git_commit, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REPO_ROOT
from intention.bio.fit import analysis_set, chen, reading
from intention.bio.fit.session import SETTINGS, _rates
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import projection

OUT = REPO_ROOT / "reports" / "bio" / "chen_fit"
FIT = OUT / "runs" / "chen_fit.json.gz"
RESAMPLES, SEED = 1000, 20261029
WIDTHS = (0.1, 0.2)
CENTRES = (0.0, 0.5, 1.0)


def _fit() -> dict[str, Any]:
    with gzip.open(FIT, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def bins() -> tuple[npt.NDArray[np.bool_], npt.NDArray[np.bool_]]:
    """The 600 ms window and the last 100 ms of the delay, as ``reading.instrument`` marks them."""
    st = SETTINGS
    n_base = round(chen.SPAN_S / BASE_BIN_S)
    per = round(st.bin_s / BASE_BIN_S)
    starts = np.arange(n_base // per, dtype=float) * st.bin_s
    go = chen.SPAN_S
    window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    end = (starts >= go - st.end_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
    return window, end


def rates(session: Session, rows: npt.NDArray[np.int64]) -> npt.NDArray[np.float64]:
    """Route A's smoothed rates of ``rows``, each cut from the sample onset to its go cue."""
    cut = session.trials["t_go"][rows] - chen.SPAN_S
    n_base = round(chen.SPAN_S / BASE_BIN_S)
    counts = analysis_set.base_counts(session, rows, cut, n_base, BASE_BIN_S)
    present = analysis_set.recording(session, rows)
    out, _ = _rates(counts, present, SETTINGS)
    return out


def one(sid: str) -> dict[str, Any]:
    """One session's normalised endpoints: its undisturbed drift trials and its fit half."""
    s = read_session(PROCESSED_ROOT / chen.DATASET / f"{sid}.npz")
    t = s.trials
    rows_u, _ = reading.chen_rows(s)
    side_u = np.where(t["lick_side_instructed"][rows_u] == "right", 1, -1).astype(np.int8)
    correct = t["outcome"][rows_u] == "correct"
    window, end = bins()
    seed = reading.seed_of(chen.DATASET, sid, "training")
    train = projection.split(side_u, correct, SETTINGS.train_fraction, seed)
    got = projection._project(rates(s, rows_u), side_u, train, window, end)
    if isinstance(got, str):
        return {"session": sid, "failure": got}
    direction, z_u, (a, b) = got
    others = np.setdiff1d(np.arange(rows_u.size), train)
    end_u = z_u[:, end].mean(axis=1)
    ref = others[correct[others]]
    m_right = float(np.median(end_u[ref[side_u[ref] == 1]]))
    m_left = float(np.median(end_u[ref[side_u[ref] == -1]]))

    def norm(x: npt.NDArray[np.float64]) -> list[float]:
        out: list[float] = ((x - m_left) / (m_right - m_left)).tolist()
        return out

    rows_f, removed = chen.fit_half_rows(s, lock.listed(chen.DATASET, sid))
    if s.trials["perturbed"][rows_u].astype(bool).any() or not t["perturbed"][rows_f].all():
        raise RuntimeError(f"{sid}: a silenced trial among the undisturbed rows, or the reverse")
    z_f = a * np.einsum("c,ctb->tb", direction, rates(s, rows_f)) + b
    off = chen.light_off(s)[rows_f] - (t["t_go"][rows_f] - chen.SPAN_S)
    return {
        "session": sid,
        "failure": "",
        "undisturbed": {
            "endpoint": norm(end_u[others]),
            "side": side_u[others].astype(int).tolist(),
            "correct": correct[others].astype(bool).tolist(),
        },
        "silenced": {
            "endpoint": norm(z_f[:, end].mean(axis=1)),
            "side": np.where(t["lick_side_instructed"][rows_f] == "right", 1, -1).tolist(),
            "site": t["perturbation_site"][rows_f].astype(str).tolist(),
            "power": t["perturbation_power_derived"][rows_f].astype(float).tolist(),
            "light_in_end": (off > chen.SPAN_S - SETTINGS.end_s + 1e-9).tolist(),
        },
        "removed": removed,
    }


def proportions(x: npt.NDArray[np.float64], width: float) -> list[float]:
    """The share of ``x`` in the bin of ``width`` about each of 0, 0.5 and 1."""
    return [float(np.mean(np.abs(x - c) < width / 2)) for c in CENTRES]


def inagaki_test(groups: list[npt.NDArray[np.float64]], width: float, seed: int) -> dict[str, Any]:
    """Inagaki's comparison of the middle bin with the mean of the end bins on endpoints pooled
    over ``groups``, one array per session, with p from a hierarchical bootstrap."""
    rng = np.random.default_rng(seed)
    pooled = np.concatenate(groups)
    zero, middle, one_ = proportions(pooled, width)
    higher = 0
    for _ in range(RESAMPLES):
        picks = rng.integers(0, len(groups), size=len(groups))
        draw = np.concatenate(
            [groups[i][rng.integers(0, groups[i].size, groups[i].size)] for i in picks]
        )
        z, m, o = proportions(draw, width)
        higher += int(m > (z + o) / 2)
    return {"zero": zero, "middle": middle, "one": one_, "p": higher / RESAMPLES}


def by_sessions(
    groups: list[npt.NDArray[np.float64]], stat: Any, seed: int
) -> tuple[float, list[float]]:
    """``stat`` of the endpoints pooled over ``groups`` and its 95% interval over 1,000 resamples
    of sessions."""
    rng = np.random.default_rng(seed)
    value = float(stat(np.concatenate(groups)))
    boot = [
        float(stat(np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])))
        for _ in range(RESAMPLES)
    ]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return value, [float(lo), float(hi)]


def middle_share(x: npt.NDArray[np.float64]) -> float:
    return float(np.mean((x > 0.25) & (x < 0.75)))


def split_silenced(d: dict[str, Any]) -> dict[str, dict[int, npt.NDArray[np.float64]]]:
    """A session's fit-half endpoints by site and instructed side, the light out of the end."""
    x = np.asarray(d["endpoint"], dtype=float)
    keep = ~np.asarray(d["light_in_end"], dtype=bool)
    site, side = np.asarray(d["site"]), np.asarray(d["side"])
    return {s: {v: x[keep & (site == s) & (side == v)] for v in (1, -1)} for s in chen.SITES}


def split_undisturbed(d: dict[str, Any]) -> dict[int, npt.NDArray[np.float64]]:
    """A session's undisturbed drift trials' endpoints by instructed side."""
    x, side = np.asarray(d["endpoint"], dtype=float), np.asarray(d["side"])
    return {v: x[side == v] for v in (1, -1)}


def flip_share(side: int) -> Any:
    """The share of endpoints on the other side of 0.5 from the instructed ``side``."""
    if side == 1:
        return lambda x: float(np.mean(x < 0.5))
    return lambda x: float(np.mean(x > 0.5))


def median_shift(
    sil: list[npt.NDArray[np.float64]], und: list[npt.NDArray[np.float64]], seed: int
) -> dict[str, Any]:
    """The silenced endpoints' pooled median less the undisturbed ones', sessions paired, with
    its 95% interval over 1,000 resamples of sessions."""
    rng = np.random.default_rng(seed)
    n = len(sil)
    value = float(np.median(np.concatenate(sil)) - np.median(np.concatenate(und)))
    boot = []
    for _ in range(RESAMPLES):
        pick = rng.integers(0, n, n)
        s_all = np.concatenate([sil[i] for i in pick])
        u_all = np.concatenate([und[i] for i in pick])
        if s_all.size and u_all.size:
            boot.append(float(np.median(s_all) - np.median(u_all)))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"shift": value, "shift_interval": [float(lo), float(hi)]}


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    if lock.sha256(lock.V2_LIST_FILE) != lock.recorded_v2_sha256():
        print("the v2 list does not match D-157")
        return 1
    fit = _fit()
    sids = [r["session"] for r in fit["sessions"] if not r["failure"]]
    with ProcessPoolExecutor(max_workers=3) as pool:
        got = list(pool.map(one, sids))
    ok = [g for g in got if not g["failure"]]
    sil = [split_silenced(g["silenced"]) for g in ok]
    und = [split_undisturbed(g["undisturbed"]) for g in ok]

    def nonempty(xs: list[npt.NDArray[np.float64]]) -> list[npt.NDArray[np.float64]]:
        return [x for x in xs if x.size]

    sets = {"undisturbed drift trials": nonempty([np.concatenate([u[1], u[-1]]) for u in und])}
    sets["silenced, fit half, every site"] = nonempty(
        [np.concatenate([s_[site][side] for site in chen.SITES for side in (1, -1)]) for s_ in sil]
    )
    for site in chen.SITES:
        sets[f"silenced, fit half, {site}"] = nonempty(
            [np.concatenate([s_[site][1], s_[site][-1]]) for s_ in sil]
        )
    a2: dict[str, Any] = {}
    for k, (name, groups) in enumerate(sets.items()):
        a2[name] = {
            "sessions": len(groups),
            "trials": int(sum(g.size for g in groups)),
            "middle_share": by_sessions(groups, middle_share, SEED + k),
            **{
                f"width {w}": inagaki_test(groups, w, SEED + 100 * k + j)
                for j, w in enumerate(WIDTHS)
            },
        }
    c1: dict[str, Any] = {}
    for k, site in enumerate(chen.SITES):
        rows = {}
        for side, name in ((1, "right"), (-1, "left")):
            s_groups = [s_[site][side] for s_ in sil]
            u_groups = [u[side] for u in und]
            flip = flip_share(side)
            rows[name] = {
                "trials": int(sum(g.size for g in s_groups)),
                **median_shift(s_groups, u_groups, SEED + 1000 + 10 * k + (side > 0)),
                "flip": by_sessions(nonempty(s_groups), flip, SEED + 2000 + 10 * k + (side > 0)),
                "flip_undisturbed": by_sessions(nonempty(u_groups), flip, SEED + 3000 + (side > 0)),
            }
        powers = sorted(
            {
                round(p, 1)
                for g in ok
                for p, s_ in zip(g["silenced"]["power"], g["silenced"]["site"], strict=True)
                if s_ == site and np.isfinite(p)
            }
        )
        c1[site] = {"powers_mw": powers, "sides": rows}
    light_in_end = int(sum(sum(g["silenced"]["light_in_end"]) for g in ok))
    record = {
        "commit": commit,
        "fit": fit["commit"],
        "sessions": len(ok),
        "failures": {g["session"]: g["failure"] for g in got if g["failure"]},
        "light_in_end": light_in_end,
        "a2": a2,
        "c1": c1,
        "per_session": got,
    }
    with gzip.open(OUT / "runs" / "v3_development.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    write_note(record)
    return 0


def write_note(r: dict[str, Any]) -> None:
    def iv(v: list[Any], pct: bool = False) -> str:
        def f(x: float) -> str:
            return f"{100 * x:.1f}%" if pct else f"{x:+.3f}"

        return f"{f(v[0])} ({f(v[1][0])} to {f(v[1][1])})"

    lines = [
        "# Development readings for v3 on Chen's fit half",
        "",
        "Development readings, not results, at Aarushi's request of 29 October (D-199, "
        "`docs/bio/phase1_v3_design.md` section 6). Built by `scripts/bio/chen_v3_development.py` "
        f"at {r['commit'][:7]}, on the {r['sessions']} standard-task sessions with a sigma in the "
        f"v2 fit of {r['fit'][:7]}. Each session's coding direction is Route A's, built from the "
        "training half of its undisturbed correct trials, and trials are projected on it with no "
        "per-trial decode. A trial's endpoint is the projection's mean over the last 100 ms of the "
        "delay, normalised so that the session's undisturbed correct drift trials have their right "
        "median at 1 and their left median at 0. The silenced trials are the fit half's, read "
        "through the lock as the v2 fit read them. No score-half trial is binned and no silenced "
        f"trial's outcome is read. {r['light_in_end']} fit-half trials whose light was still on in "
        "the last 100 ms are left out.",
        "",
        "## Claim A, two peaks against one",
        "",
        "Inagaki's statistic (preprint, Extended Data Fig. 9g): the share of endpoints in a bin "
        "about 0.5 against the mean of the shares in bins about 0 and 1, with p the share of 1,000 "
        "hierarchical bootstrap iterations, sessions and then trials, in which the middle share is "
        "the higher. A low p reads as two peaks. The bins' width is not stated in the text read, "
        "so two widths are shown. v1's middle share, between 0.25 and 0.75, is beside them with "
        "its interval over 1,000 resamples of sessions.",
        "",
        "| trials | sessions | endpoints | middle share, 0.25 to 0.75 | width 0.1: at 0, 0.5, 1 | "
        "p | width 0.2: at 0, 0.5, 1 | p |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, a in r["a2"].items():
        w1, w2 = a["width 0.1"], a["width 0.2"]
        lines.append(
            f"| {name} | {a['sessions']} | {a['trials']} | {iv(a['middle_share'], True)} | "
            f"{100 * w1['zero']:.1f}%, {100 * w1['middle']:.1f}%, {100 * w1['one']:.1f}% | "
            f"{w1['p']:.3f} | {100 * w2['zero']:.1f}%, {100 * w2['middle']:.1f}%, "
            f"{100 * w2['one']:.1f}% | {w2['p']:.3f} |"
        )
    lines += [
        "",
        "## Claim C, recovery and flips",
        "",
        "Per site and instructed side, the silenced endpoints' median less the undisturbed drift "
        "trials' median, in the normalised units where the two sides' medians are 1 apart, and the "
        "flip share, the share of endpoints on the other side of 0.5 from the instructed side, "
        "with the undisturbed drift trials' flip share beside it. Intervals are over 1,000 "
        "resamples of sessions. Chen gives one power per site in a session, so the conditions are "
        "the sites.",
        "",
        "| site | powers (mW) | instructed | silenced trials | median shift | flip share, silenced "
        "| flip share, undisturbed |",
        "|---|---|---|---|---|---|---|",
    ]
    for site, c in r["c1"].items():
        for side, row in c["sides"].items():
            lines.append(
                f"| {site} | {', '.join(f'{p:g}' for p in c['powers_mw'])} | {side} | "
                f"{row['trials']} | {iv([row['shift'], row['shift_interval']])} | "
                f"{iv(row['flip'], True)} | {iv(row['flip_undisturbed'], True)} |"
            )
    lines += [
        "",
        "These readings set no threshold. T3-A2 and T3-C1 set them on the toy, and the pilot phase "
        "may finalise only the settings the design lists (D-199).",
        "",
    ]
    (OUT / "v3_development.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    sys.exit(main())
