"""D-242, the flattening test: does the one-line instrument read the landscape flatter than it is?

On the existing v2 twin records, the realistic toy's cached builds of the standard-task twins in the
Li setting, one file per truth (``run_toy_v2.py``'s cache, ``outputs/toy/v2/realistic/Li``), each
twin holds its decoded positions and its ball's own positions, binned alike, under variant A. The
same fit runs on both: the shared fit of the binned drift on the recovery pairs and the undisturbed
pairs at full weight (``routes.shared.fit``, w = 1). The ball's positions are first put in the
decode's units by the decode's own rule, each twin's correct drift trials' last 100 ms at +1 on
right trials and -1 on left, the truth's median tails standing in for a twin with fewer than five
correct trials a side, so that only the decode's bending and noise part the two fits.

Per truth, each fit's two plan wells are its stable points nearest -1 and +1 with one unstable
point between, the hill, and each well's depth is the rise of U = -integral of the drift from the
well to the hill. The lifetime is the store's median escape time between its wells
(``toy.predict.lifetime``) at the same sigma for both fits, the decoded positions' read sigma pooled
over twins, and beside it the true fit at the ball's own pooled sigma. Intervals are over 1,000
resamples of twins for the wells, the hill and the depths, and over 200 for the lifetimes, each
resample refitting both.

Writes reports/toy/toy_flattening_d242.md and its run file.

    caffeinate -i uv run python scripts/bio/toy_flattening_d242.py
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy import predict
from intention.bio.toy.routes import shared

CACHE = REPO_ROOT.parent / "rp3-v3" / "outputs" / "toy" / "v2" / "realistic" / "Li"
OUT = REPO_ROOT / "reports" / "toy" / "toy_flattening_d242.md"
RUN = REPO_ROOT / "reports" / "toy" / "runs" / "toy_flattening_d242.json.gz"
TRUTHS = ("two_wells", "slope_barrier", "cue_driven", "single_well", "line")
W = 1.0
RESAMPLES, LIFE_RESAMPLES, SEED = 1000, 200, 20261102
DT_S, RUNS, CAP_S = 0.001, 400, 600.0
KEYS = ("left", "hill", "right", "depth_left", "depth_right")


def _tails(p: shared.Paths) -> tuple[float, float] | None:
    """The mean of the last 100 ms of the correct drift trials, those whose ball ends on their
    instructed side, on right and on left, the trials the decode rescales on being correct ones.
    None when a side has fewer than five."""
    tail = np.flatnonzero(p.window)[-2:]
    d = p.drift_trials
    correct = d[np.sign(p.z[d, -1]) == p.side[d]]
    right, left = correct[p.side[correct] == 1], correct[p.side[correct] == -1]
    if right.size < 5 or left.size < 5:
        return None
    return float(p.z[np.ix_(right, tail)].mean()), float(p.z[np.ix_(left, tail)].mean())


def _rescaled(p: shared.Paths, tails: tuple[float, float]) -> shared.Paths:
    """The ball's positions in the decode's units, the correct trials' tails at +1 and -1."""
    right, left = tails
    g = 2.0 / (right - left)
    return replace(p, z=(2.0 * p.z - (right + left)) / (right - left), sigma=p.sigma * g,
                   R=max(p.R, 0.0) * g**2)  # fmt: skip


def load(cache: Path, truth: str) -> tuple[list[shared.Paths], list[shared.Paths], dict[str, Any]]:
    path = cache / f"{truth}.pkl"
    raw = path.read_bytes()
    built = pickle.loads(raw)  # the toy's own cache
    keep = [b for b in built["sessions"] if b["standard"] and not isinstance(b["A"], str)
            and not isinstance(b["A true"], str)]  # fmt: skip
    meta = {"file": str(path), "sha256": hashlib.sha256(raw).hexdigest(),
            "revision": built["revision"], "twins": len(built["sessions"]),
            "kept": len(keep)}  # fmt: skip
    tails = [_tails(b["A true"]) for b in keep]
    have = [t for t in tails if t is not None]
    pooled = (float(np.median([t[0] for t in have])), float(np.median([t[1] for t in have])))
    meta["pooled_tails"] = list(pooled)
    meta["twins_on_pooled_tails"] = sum(t is None for t in tails)
    true = [_rescaled(b["A true"], t if t is not None else pooled)
            for b, t in zip(keep, tails, strict=True)]  # fmt: skip
    return [b["A"] for b in keep], true, meta


def landscape(fit: Any) -> dict[str, float] | None:
    """The plan wells nearest -1 and +1, the one hill between them and each well's depth."""
    if fit.failure or fit.spline is None or len(fit.stable) < 2:
        return None
    left = min(fit.stable, key=lambda s: abs(s + 1))
    right = min(fit.stable, key=lambda s: abs(s - 1))
    between = [r for r in fit.ridges if left < r < right]
    if not left < right or len(between) != 1:
        return None
    hill = between[0]
    return {"left": float(left), "hill": float(hill), "right": float(right),
            "depth_left": float(-fit.spline.integral(left, hill)),
            "depth_right": float(fit.spline.integral(hill, right)),
            "lo": float(fit.lo), "hi": float(fit.hi)}  # fmt: skip


def _life(fit: Any, mark: dict[str, float], sigma: float, seed: int) -> float:
    median, _ = predict.lifetime(
        lambda z: fit.spline(np.clip(z, mark["lo"], mark["hi"])),
        lambda z: np.full(np.shape(z), sigma), (mark["left"], mark["right"]),
        lo=mark["lo"], hi=mark["hi"], dt=DT_S, runs=RUNS, cap_s=CAP_S, seed=seed,
    )  # fmt: skip
    return float(median)


def pooled_sigma(paths: list[shared.Paths]) -> float:
    w = np.array([p.drift_trials.size for p in paths], dtype=float)
    s = np.array([p.sigma for p in paths])
    return float(np.sqrt(np.sum(w * s**2) / w.sum()))


def _resample(job: tuple[str, str, list[list[int]], float | None]) -> list[dict[str, Any]]:
    cache, truth, draws, sigma = job
    dec, true, _ = load(Path(cache), truth)
    out = []
    for k, d in enumerate(draws):
        row: dict[str, Any] = {}
        for arm, paths in (("decoded", dec), ("true", true)):
            fit = shared.fit([paths[i] for i in d], W)
            mark = landscape(fit)
            row[arm] = mark
            if sigma is not None and mark is not None:
                row[f"{arm}_life"] = _life(fit, mark, sigma, SEED + k)
        out.append(row)
    return out


def one_truth(cache: Path, truth: str, pool: ProcessPoolExecutor) -> dict[str, Any]:
    dec, true, meta = load(cache, truth)
    fits = {"decoded": shared.fit(dec, W), "true": shared.fit(true, W)}
    marks = {a: landscape(f) for a, f in fits.items()}
    sig = {"decoded": pooled_sigma(dec), "true": pooled_sigma(true)}
    lives: dict[str, float | None] = {}
    if marks["decoded"] and marks["true"]:
        md, mt = marks["decoded"], marks["true"]
        lives = {"decoded": _life(fits["decoded"], md, sig["decoded"], SEED),
                 "true at the read sigma": _life(fits["true"], mt, sig["decoded"], SEED),
                 "true at its own sigma": _life(fits["true"], mt, sig["true"], SEED)}  # fmt: skip
    rng = np.random.default_rng(SEED)
    draws = rng.integers(0, len(dec), size=(RESAMPLES, len(dec))).tolist()
    chunks = [draws[i::3] for i in range(3)]
    life_on = bool(lives)
    jobs: list[tuple[str, str, list[list[int]], float | None]] = [
        (str(cache), truth, c, None) for c in chunks
    ]
    if life_on:
        life_draws = draws[:LIFE_RESAMPLES]
        jobs += [(str(cache), truth, life_draws[i::3], sig["decoded"]) for i in range(3)]
    got = list(pool.map(_resample, jobs))
    boot = [r for g in got[:3] for r in g]
    life_boot = [r for g in got[3:] for r in g]
    both = [r for r in boot if r["decoded"] and r["true"]]
    summary: dict[str, Any] = {}
    for key in KEYS:
        dvals = np.array([r["decoded"][key] for r in both])
        tvals = np.array([r["true"][key] for r in both])
        summary[key] = {
            "decoded": np.percentile(dvals, [2.5, 97.5]).tolist() if both else None,
            "true": np.percentile(tvals, [2.5, 97.5]).tolist() if both else None,
            "decoded_less_true": np.percentile(dvals - tvals, [2.5, 97.5]).tolist()
            if both
            else None,
        }
    if life_on:
        pairs = [r for r in life_boot if "decoded_life" in r and "true_life" in r]
        d = np.array([r["decoded_life"] for r in pairs])
        t = np.array([r["true_life"] for r in pairs])
        summary["lifetime"] = {"decoded": np.percentile(d, [2.5, 97.5]).tolist(),
                               "true at the read sigma": np.percentile(t, [2.5, 97.5]).tolist(),
                               "ratio": np.percentile(d / t, [2.5, 97.5]).tolist(),
                               "resamples": len(pairs)}  # fmt: skip
    ratio = np.array([d.sigma / t.sigma for d, t in zip(dec, true, strict=True)])
    tsig = np.array([t.sigma for t in true])
    low = tsig < np.median(tsig)
    twin_sigma = {"read_median": float(np.median([d.sigma for d in dec])),
                  "true_median": float(np.median(tsig)),
                  "ratio_quartiles": np.percentile(ratio, [25, 50, 75]).tolist(),
                  "ratio_low_half": float(np.median(ratio[low])),
                  "ratio_high_half": float(np.median(ratio[~low]))}  # fmt: skip
    return {"truth": truth, "meta": meta, "marks": marks, "sigma": sig, "lifetimes": lives,
            "twin_sigma": twin_sigma,
            "intervals": summary, "resamples_with_both": len(both),
            "stable": {a: list(f.stable) for a, f in fits.items()},
            "ridges": {a: list(f.ridges) for a, f in fits.items()}}  # fmt: skip


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=CACHE)
    args = ap.parse_args()
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    with ProcessPoolExecutor(max_workers=3) as pool:
        results = [one_truth(args.cache, t, pool) for t in TRUTHS]
    run = {"commit": commit, "w": W, "results": results, "seconds": time.time() - start}
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(run, fh)
    lines = note(run)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def _iv(x: list[float] | None, fmt: str = "{:+.3f}") -> str:
    return "" if x is None else f"{fmt.format(x[0])} to {fmt.format(x[1])}"


def _row(truth: str, arm: str, m: dict[str, float] | None, iv: dict[str, Any]) -> str:
    if m is None:
        return f"| {truth} | {arm} | no two wells with one hill between | | | | |"
    left = f"{m['depth_left']:.3f} ({_iv(iv['depth_left'][arm], '{:.3f}')})"
    right = f"{m['depth_right']:.3f} ({_iv(iv['depth_right'][arm], '{:.3f}')})"
    wells = f"{m['left']:+.3f} | {m['hill']:+.3f} | {m['right']:+.3f}"
    return f"| {truth} | {arm} | {wells} | {left} | {right} |"


def _life_row(r: dict[str, Any]) -> str:
    lv, iv = r["lifetimes"], r["intervals"].get("lifetime", {})
    sig = f"{r['sigma']['decoded']:.3f} | {r['sigma']['true']:.3f}"
    dec = f"{lv['decoded']:.1f} ({_iv(iv.get('decoded'), '{:.1f}')})"
    tru = f"{lv['true at the read sigma']:.1f} ({_iv(iv.get('true at the read sigma'), '{:.1f}')})"
    ratio = _iv(iv.get("ratio"), "{:.2f}")
    return f"| {r['truth']} | {sig} | {dec} | {tru} | {ratio} | {lv['true at its own sigma']:.1f} |"


def note(run: dict[str, Any]) -> list[str]:
    rows = [_row(r["truth"], arm, r["marks"][arm], r["intervals"])
            for r in run["results"] for arm in ("decoded", "true")]  # fmt: skip
    lives = [_life_row(r) for r in run["results"] if r["lifetimes"]]
    diffs = []
    for r in run["results"]:
        iv = r["intervals"]
        if r["resamples_with_both"]:
            diffs.append(f"| {r['truth']} | {r['resamples_with_both']} | "
                         f"{_iv(iv['depth_left']['decoded_less_true'])} | "
                         f"{_iv(iv['depth_right']['decoded_less_true'])} | "
                         f"{_iv(iv['hill']['decoded_less_true'])} |")  # fmt: skip
    meta = run["results"][0]["meta"]
    return [
        "# D-242, the flattening test: the landscape read on decoded positions and on the "
        "ball's own",
        "",
        f"Built by `scripts/bio/toy_flattening_d242.py` at {run['commit'][:7]} on the existing v2 "
        f"twin records, the realistic toy's cached builds at {meta['revision'][:7]}, Li setting, "
        f"{meta['kept']} standard-task twins a truth under variant A. Nothing here is a result "
        "about mice. Both fits are the shared fit on the recovery and undisturbed pairs at full "
        "weight, the ball's positions first put in the decode's units by the decode's rule. Depth "
        "is the rise of U, the negative integral of the drift, from a well to the hill, and the "
        "intervals are 95% over 1,000 resamples of twins.",
        "",
        "| truth | positions | left well | hill | right well | depth, left | depth, right |",
        "|---|---|---|---|---|---|---|",
        *rows,
        "",
        "## Decoded less true, over resamples where both fits keep two wells",
        "",
        "| truth | resamples | depth, left | depth, right | hill |",
        "|---|---|---|---|---|",
        *diffs,
        "",
        "## The read sigma against the ball's, twin by twin",
        "",
        "Each twin's read sigma over its ball's sigma in the decode's units, the median with the "
        "quartiles, and the median over the half of the twins with the lower and with the higher "
        "ball's sigma.",
        "",
        "| truth | median read sigma | median ball's sigma | ratio | lower half | higher half |",
        "|---|---|---|---|---|---|",
        *[f"| {r['truth']} | {r['twin_sigma']['read_median']:.3f} | "
          f"{r['twin_sigma']['true_median']:.3f} | "
          f"{r['twin_sigma']['ratio_quartiles'][1]:.2f} "
          f"({r['twin_sigma']['ratio_quartiles'][0]:.2f} to "
          f"{r['twin_sigma']['ratio_quartiles'][2]:.2f}) | "
          f"{r['twin_sigma']['ratio_low_half']:.2f} | {r['twin_sigma']['ratio_high_half']:.2f} |"
          for r in run["results"]],
        "",
        "## The lifetime each implies",
        "",
        "The median escape time between the wells, at the decoded positions' read sigma pooled "
        "over twins for both fits, with 95% intervals over 200 resamples of twins, and the true "
        "fit at the ball's own pooled sigma beside, both sigmas in the decode's units.",
        "",
        "| truth | read sigma | ball's sigma | decoded fit (s) | true fit at the read sigma (s) "
        "| decoded over true | true fit at the ball's sigma (s) |",
        "|---|---|---|---|---|---|---|",
        *lives,
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
