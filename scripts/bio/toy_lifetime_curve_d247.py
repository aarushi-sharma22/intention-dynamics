"""D-247, the lifetime the error curve defines. Nothing here is a result about mice except the
mice's curve it sets the twins beside, which is D-226's fit of Inagaki's undisturbed trials.

D-226 and D-239 carried a lifetime to an error slope and back through a constant hazard, the share
switched by delay d being 1 - 2^(-d / lifetime) (``inagaki_delay_errors_exploratory.predicted``),
so the 36.5 s behaviour asked for is a slope read as a lifetime and not the first-passage lifetime
the law defines. This runs the ball itself across Inagaki's thirteen delays, so the curve carries
the ball's own hazard.

The twins are D-246's one-store twins of Chen's 58 standard-task sessions: Chen's fitted store
(``fk.store_at(1.0)``), the ball held at its instructed side's stable point through the sample and
run from there at the session's multi-lag read sigma, read against the store's unstable point, and
lapses on 2.2% of trials, the share D-246 set. Each twin runs 500 times from each stable point to
5.0 s and is read at each of the thirteen delays, as D-221 ran the engine, a run read at an earlier
delay being a trial whose go cue comes then, since the store is static and nothing perturbs it.
Its error share at a delay is the lapse share plus the ball's wrong-side share times one less the
lapse share, a lapse sending the lick to the wrong side whatever the store holds (D-246).

1. The curves. The twins' error share at each delay, the mean over twins, with its 95% interval
   over 1,000 resamples of twins, beside Inagaki's within-session curve from D-226, each session's
   a + (1 - a) F(d) under D-226's Weibull fit averaged over sessions weighted by their trials,
   with its interval over D-226's own 1,000 resamples of sessions, refitted here.
2. The shape. D-226's Weibull fit run on the twins' errors, each twin its own share a of errors
   no switch makes and lambda and k shared, each twin's 1,000 runs its trials at each delay, with
   k's 95% interval over 1,000 resamples of twins, beside the mice's k of 2.46 (1.25 to 33.9).
3. The lifetime the curve defines. Every session's sigma times one shared factor, the twins run on
   a grid of factors, 0.2 to 1.6 in 31 steps even in log and 1 itself, with the same random
   numbers at every factor, and the ball's wrong-side share interpolated in log factor between
   them. The factor is the one at which the twins' curve best fits the mice's by likelihood over
   Inagaki's 250 session-by-delay cells, each session's error rate a + (1 - a) W(d), W the twins'
   mean wrong-side share at that factor and a the session's own share of errors no switch makes,
   as D-226 fits a, so that the lapses, which are Chen's mice's, do not enter the fit. Its 95%
   interval is over 1,000 resamples drawing Inagaki's sessions and Chen's twins apart. The
   lifetime is the store's median escape time between the plan wells at the pooled read sigma
   times the factor, run as D-226 ran the 5.8 s at the pooled read sigma and as D-239 set its
   factor, its interval through each resample's pooled sigma and factor, the lifetime carried
   from a grid of sigmas each run in full by interpolating log lifetime against log sigma. The
   shape of step 2 is fitted again at the factor, and the fit's negative log-likelihood is set
   beside D-226's Weibull and constant-hazard fits of the same cells.

The reading, fixed before the run, D-247's two readings put in numbers, with the third case named
before the run. If the twins' k at the curve's factor has its 95% interval wholly below the mice's
lower end, 1.254, the ball's curve has a shape the mice's errors do not, a shape the ball cannot
produce, and the row says so as the open problem in its sharpest form rather than resolving it.
Otherwise k does not tell the shapes apart, and if the factor's interval holds 1 the store at the
read sigma fits the mice's curve, so the misfit was a slope read as a lifetime. If it does not, the
shapes are not told apart and the curve asks for a store with a different noise than the read
sigma, so the misfit is real in level and is restated at the curve's lifetime. In every case the
curve's lifetime enters the parameter table as the law's lifetime, grade C, with the factor and
the 5.8 s at the read sigma beside it.

Writes reports/toy/toy_lifetime_curve_d247.md and its run file.

    caffeinate -i uv run python scripts/bio/toy_lifetime_curve_d247.py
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
import chen_lifetime_exploratory as life
import engine_depth_d226 as d226
import inagaki_delay_errors_exploratory as ide

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2 import twins as v2_twins

D226 = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "depth_d226.json.gz"
D246 = REPO_ROOT / "reports" / "toy" / "runs" / "toy_hemispheres_d246.json.gz"
OUT = REPO_ROOT / "reports" / "toy" / "toy_lifetime_curve_d247.md"
RUN = REPO_ROOT / "reports" / "toy" / "runs" / "toy_lifetime_curve_d247.json.gz"
RUNS_PER_SIDE, RESAMPLES, SEED = 500, 1000, 20261102
D226_SEED = 20261030  # D-226's own resamples of Inagaki's sessions
FACTORS = np.unique(np.concatenate([np.geomspace(0.2, 1.6, 31), [1.0]]))
FINE = np.geomspace(FACTORS[0], FACTORS[-1], 281)
LIFE_GRID = 9
SALT = "lifetime curve d247"


def _gz(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def wrong(job: tuple[v2_twins.Twin, list[float], list[float]]) -> np.ndarray:
    """One twin's ball wrong-side share at each delay, (factors, delays), the same random numbers
    at every factor."""
    twin, factors, delays = job
    land = fk.store_at(1.0)
    timing = ss.Timing(twin.sample_s, max(delays), 0.0, 0.0, 0.0)
    side = np.repeat(np.array([-1, 1], dtype=np.int8), RUNS_PER_SIDE)
    site = np.zeros(side.size, dtype=np.int8)
    held = round(twin.sample_s / ss.DT_S)
    cols = [held + round(d / ss.DT_S) for d in delays]
    out = np.empty((len(factors), len(delays)))
    for j, f in enumerate(factors):
        z = fk.ball(land, timing, side, site, f * twin.sigma, push=None,
                    seed=ss.seed_of(twin.session, SALT, "ball"), config=fk.config())  # fmt: skip
        out[j] = (fk.sides(land, z[:, cols]) != side[:, None]).mean(axis=0)
    return out


def weibull(job: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]) -> dict[str, Any]:
    """D-226's two fits on one set of cells, constant hazard first as the Weibull's start."""
    s, d, e, n, m = job
    xc, fc = d226.fit(s, d, e, n, sessions=m, weibull=False)
    xw, fw = d226.fit(s, d, e, n, sessions=m, weibull=True, x0=np.concatenate([xc, [0.0]]))
    return {"a": 1 / (1 + np.exp(-xw[:m])), "lambda": float(np.exp(xw[m])),
            "k": float(np.exp(xw[m + 1])), "nll": fw, "nll_constant": fc}  # fmt: skip


def mice_resample(job: tuple[np.ndarray, tuple[Any, ...], np.ndarray, list[float]]) -> Any:
    """One of D-226's resamples of Inagaki's sessions, refitted as D-226 refits it, and the
    curve it gives at each delay, the sessions weighted by their trials."""
    pick, (s, d, e, n), xc, delays = job
    m = xc.size - 1
    rows = np.concatenate([np.flatnonzero(s == i) for i in pick])
    relabel = np.concatenate([np.full((s == i).sum(), j) for j, i in enumerate(pick)])
    args = (relabel, d[rows], e[rows], n[rows])
    bc, _ = d226.fit(*args, sessions=m, weibull=False, x0=np.concatenate([xc[pick], [xc[m]]]))
    bw, _ = d226.fit(*args, sessions=m, weibull=True, x0=np.concatenate([bc, [0.0]]))
    a = 1 / (1 + np.exp(-bw[:m]))
    w = np.array([n[rows][relabel == j].sum() for j in range(m)])
    k = float(np.exp(bw[m + 1]))
    return curve_of(a, w, float(np.exp(bw[m])), k, delays), k


def curve_of(a: np.ndarray, w: np.ndarray, lam: float, k: float, delays: list[float]) -> Any:
    f = 1 - np.exp(-((lam * np.asarray(delays)) ** k))
    abar = float(np.dot(a, w) / w.sum())
    return abar + (1 - abar) * f


def twin_cells(err: np.ndarray, delays: list[float]) -> tuple[Any, ...]:
    """The twins' cells for D-226's fit, each twin's runs its trials at every delay."""
    t, k = err.shape
    n = np.full(t * k, 2.0 * RUNS_PER_SIDE)
    return (np.repeat(np.arange(t), k), np.tile(np.asarray(delays, dtype=float), t),
            err.ravel() * n, n)  # fmt: skip


def profile(w_fine: np.ndarray, cells: tuple[Any, ...], m: int) -> np.ndarray:
    """The negative log-likelihood of the cells at each fine factor, each session's a at its
    best by bisection on the derivative, the likelihood being convex in a."""
    s, di, e, n = cells
    wc = np.clip(w_fine[:, di], 0.0, 1 - 1e-9)
    onehot = np.zeros((s.size, m))
    onehot[np.arange(s.size), s] = 1.0
    lo = np.zeros((w_fine.shape[0], m))
    hi = np.full_like(lo, 0.95)
    for _ in range(40):
        a = (lo + hi) / 2
        ac = a[:, s]
        p = np.clip(ac + (1 - ac) * wc, 1e-12, 1 - 1e-12)
        g = (-e * (1 - wc) / p + (n - e) / (1 - ac)) @ onehot
        hi = np.where(g > 0, a, hi)
        lo = np.where(g > 0, lo, a)
    ac = ((lo + hi) / 2)[:, s]
    p = np.clip(ac + (1 - ac) * wc, 1e-12, 1 - 1e-12)
    out: np.ndarray = -np.sum(e * np.log(p) + (n - e) * np.log(1 - p), axis=1)
    return out


def fine(err: np.ndarray) -> np.ndarray:
    """The twins' mean wrong-side share, (factors, delays), carried to the fine factors."""
    mean = err.mean(axis=0)
    x, xf = np.log(FACTORS), np.log(FINE)
    return np.stack([np.interp(xf, x, mean[:, j]) for j in range(mean.shape[1])], axis=1)


def factor_resample(job: tuple[Any, ...]) -> tuple[float, float]:
    """One joint resample: Inagaki's sessions and Chen's twins drawn apart, the factor that fits
    best and the twins' pooled read sigma."""
    pick, tpick, (s, di, e, n), err, sig, wt = job
    rows = np.concatenate([np.flatnonzero(s == i) for i in pick])
    relabel = np.concatenate([np.full((s == i).sum(), j) for j, i in enumerate(pick)])
    nll = profile(fine(err[tpick]), (relabel, di[rows], e[rows], n[rows]), len(pick))
    return float(FINE[int(np.argmin(nll))]), d226.pooled_sigma(sig[tpick], wt[tpick])


def mice_stage(
    pool: ProcessPoolExecutor, arr: tuple[Any, ...], delays: list[float], picks: list[Any]
) -> dict[str, Any]:
    """D-226's Weibull fit of the mice, its curve at each delay and both over its resamples."""
    s, d, e, n = arr
    m = int(s.max()) + 1
    mice = weibull((s, d, e, n, m))
    w_sess = np.array([n[s == i].sum() for i in range(m)])
    xc, _ = d226.fit(s, d, e, n, sessions=m, weibull=False)
    boot = list(pool.map(mice_resample, [(p, arr, xc, delays) for p in picks], chunksize=20))
    iv = np.percentile([b[0] for b in boot], [2.5, 97.5], axis=0).tolist()
    return {"k": mice["k"], "lambda": mice["lambda"], "nll": mice["nll"],
            "nll_constant": mice["nll_constant"],
            "k_interval": np.percentile([b[1] for b in boot], [2.5, 97.5]).tolist(),
            "curve": curve_of(mice["a"], w_sess, mice["lambda"], mice["k"], delays).tolist(),
            "curve_interval": iv}  # fmt: skip


def shape_stage(
    pool: ProcessPoolExecutor, share: np.ndarray, delays: list[float], tdraws: np.ndarray
) -> dict[str, Any]:
    """D-226's Weibull fit on the twins' error shares, (twins, delays), and their mean curve,
    both over resamples of twins."""
    t = share.shape[0]
    point = weibull((*twin_cells(share, delays), t))
    fits = list(pool.map(weibull, [(*twin_cells(share[i], delays), t) for i in tdraws],
                         chunksize=20))  # fmt: skip
    means = np.array([share[i].mean(axis=0) for i in tdraws])
    return {"k": point["k"], "lambda": point["lambda"],
            "k_interval": np.percentile([f["k"] for f in fits], [2.5, 97.5]).tolist(),
            "curve": share.mean(axis=0).tolist(),
            "curve_interval": np.percentile(means, [2.5, 97.5], axis=0).tolist()}  # fmt: skip


def lifetime_stage(pool: ProcessPoolExecutor, sigma: float, targets: np.ndarray) -> dict[str, Any]:
    """The store's lifetime at ``sigma`` and over the resamples' sigmas ``targets``, through a
    grid of sigmas each run in full, log lifetime interpolated against log sigma."""
    grid = np.unique(np.concatenate([[sigma], np.geomspace(
        targets.min() * 0.97, targets.max() * 1.03, LIFE_GRID)]))  # fmt: skip
    lives = np.array(list(pool.map(d226._lifetime, grid.tolist())))
    boot = np.exp(np.interp(np.log(targets), np.log(grid), np.log(lives)))
    return {"sigma": sigma, "lifetime_s": float(lives[int(np.argmin(np.abs(grid - sigma)))]),
            "interval": np.percentile(boot, [2.5, 97.5]).tolist(), "grid": grid.tolist(),
            "grid_lifetimes": lives.tolist()}  # fmt: skip


def chen_twins() -> tuple[list[v2_twins.Twin], np.ndarray, np.ndarray]:
    """The 58 standard-task twins, their read sigmas and their drift trials, D-226's weights."""
    twins = [t for t in v2_twins.load()[0] if t.standard]
    rows = {r["session"]: r for r in life._fit()["sessions"] if not r["failure"]}
    sig = np.array([t.sigma for t in twins])
    wt = np.array([float(rows[t.session]["drift_trials"]) for t in twins])
    assert np.allclose(sig, [rows[t.session]["sigma"] for t in twins])
    return twins, sig, wt


def read(k_twins: list[float], k_mice: list[float], factor: list[float]) -> str:
    """The reading fixed before the run."""
    if k_twins[1] < k_mice[0]:
        return "shape"
    if factor[0] <= 1.0 <= factor[1]:
        return "slope"
    return "level"


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    start = time.time()
    lapse = float(_gz(D246)["modes"]["one"]["lapse"])
    prior = _gz(D226)["hazard"]
    cells = ide.counts()
    delays = sorted({x for mine in cells.values() for x in mine})
    s, d, e, n = d226.arrays(cells)
    di = np.searchsorted(delays, d)
    m = len(cells)
    twins, sig, wt = chen_twins()
    pooled = d226.pooled_sigma(sig, wt)
    rng = np.random.default_rng(SEED)
    tdraws = rng.integers(0, len(twins), size=(RESAMPLES, len(twins)))
    sdraws = rng.integers(0, m, size=(RESAMPLES, m))
    old = np.random.default_rng(D226_SEED)
    picks = [old.integers(0, m, m) for _ in range(RESAMPLES)]
    out: dict[str, Any] = {"commit": commit, "lapse": lapse, "delays": delays,
                           "factors": FACTORS.tolist(), "pooled_sigma": pooled}  # fmt: skip
    with ProcessPoolExecutor(max_workers=3) as pool:
        # the ball at every factor, (twins, factors, delays)
        err = np.stack(list(pool.map(wrong, [(t, FACTORS.tolist(), delays) for t in twins])))
        print(f"balls run, {time.time() - start:.0f} s", flush=True)

        # 1. the mice's curve, D-226's fit and its resamples
        mice = mice_stage(pool, (s, d, e, n), delays, picks)
        print(f"mice refitted, {time.time() - start:.0f} s", flush=True)

        # 3. the factor the curve asks for, its interval, then the twins at that factor
        nll = profile(fine(err), (s, di, e, n), m)
        best = float(FINE[int(np.argmin(nll))])
        jobs = [(sdraws[b], tdraws[b], (s, di, e, n), err, sig, wt) for b in range(RESAMPLES)]
        fb = np.array(list(pool.map(factor_resample, jobs, chunksize=20)))
        at_best = np.stack(list(pool.map(wrong, [(t, [best], delays) for t in twins])))[:, 0]
        print(f"factor fitted, {time.time() - start:.0f} s", flush=True)

        # 2. the twins' shape at the read sigma and at the curve's factor
        one = int(np.flatnonzero(np.isclose(FACTORS, 1.0))[0])
        shapes = {label: shape_stage(pool, lapse + (1 - lapse) * w_ball, delays, tdraws)
                  for label, w_ball in (("read", err[:, one]), ("curve", at_best))}  # fmt: skip
        print(f"shapes fitted, {time.time() - start:.0f} s", flush=True)

        # the lifetime at the curve's factor, through a grid of sigmas run in full
        lifetime = lifetime_stage(pool, pooled * best, fb[:, 0] * fb[:, 1])
    print(f"lifetimes run, {time.time() - start:.0f} s", flush=True)

    # the fitted curve at the factor, each session's a from the profile
    w_sess = np.array([n[s == i].sum() for i in range(m)])
    curve_fit = fit_curve(fine(err), best, (s, di, e, n), w_sess)
    factor_iv = np.percentile(fb[:, 0], [2.5, 97.5]).tolist()
    reading = read(shapes["curve"]["k_interval"], prior["k_interval"], factor_iv)
    out |= {
        "mice": mice | {"k_interval_d226": prior["k_interval"],
                        "trials": [float(n[di == j].sum()) for j in range(len(delays))]},
        "twins": len(twins), "shapes": shapes,
        "factor": {"best": best, "interval": factor_iv, "nll": float(nll.min()),
                   "nll_read": float(nll[int(np.argmin(np.abs(FINE - 1.0)))]),
                   "profile": nll.tolist(), "fine": FINE.tolist(), "curve": curve_fit},
        "lifetime": lifetime | {"read_s": float(_gz(D226)["law"]["lifetime_s"])},
        "reading": reading, "seconds": time.time() - start,
    }  # fmt: skip
    RUN.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(RUN, "wt", encoding="utf-8") as fh:
        json.dump(out, fh, default=float)
    lines = note(out)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


def fit_curve(w_fine: np.ndarray, best: float, cells: tuple[Any, ...], w_sess: np.ndarray) -> Any:
    """The mice's curve as the factor's fit gives it: each session's a at its best under the
    twins' wrong-side share at the factor, averaged over sessions weighted by their trials."""
    s, di, e, n = cells
    m = w_sess.size
    w = w_fine[int(np.argmin(np.abs(FINE - best)))]
    grid = np.linspace(0.0, 0.95, 1901)
    a = np.empty(m)
    for i in range(m):
        mine = s == i
        p = np.clip(grid[:, None] + (1 - grid[:, None]) * w[di[mine]][None, :], 1e-12, 1 - 1e-12)
        ll = np.sum(e[mine] * np.log(p) + (n[mine] - e[mine]) * np.log(1 - p), axis=1)
        a[i] = grid[int(np.argmax(ll))]
    abar = float(np.dot(a, w_sess) / w_sess.sum())
    return (abar + (1 - abar) * w).tolist()


def _p(x: float) -> str:
    return f"{100 * x:.1f}%"


def note(r: dict[str, Any]) -> list[str]:
    mi, sh, fc, lf = r["mice"], r["shapes"], r["factor"], r["lifetime"]
    rows = []
    for j, dl in enumerate(r["delays"]):
        rows.append(
            f"| {dl:g} | {mi['trials'][j]:.0f} | {_p(mi['curve'][j])} "
            f"({_p(mi['curve_interval'][0][j])} to {_p(mi['curve_interval'][1][j])}) | "
            f"{_p(sh['read']['curve'][j])} ({_p(sh['read']['curve_interval'][0][j])} to "
            f"{_p(sh['read']['curve_interval'][1][j])}) | {_p(fc['curve'][j])} |"
        )
    k = {lab: f"{sh[lab]['k']:.2f} ({sh[lab]['k_interval'][0]:.2f} to "
              f"{sh[lab]['k_interval'][1]:.2f})" for lab in ("read", "curve")}  # fmt: skip
    readings = {
        "shape": "the twins' k at the curve's factor lies wholly below the mice's lower end, so "
        "the ball's curve has a shape the mice's errors do not: a shape the ball cannot produce. "
        "That is the open problem in its sharpest form, and it is stated here, not resolved",
        "slope": "k does not tell the shapes apart and the factor's interval holds 1, so the "
        "store at the read sigma fits the mice's curve: the misfit was a slope read as a lifetime",
        "level": "k does not tell the shapes apart and the factor's interval does not hold 1, so "
        "the curve asks for a store with a different noise than the read sigma: the misfit is "
        "real in level, restated at the curve's lifetime",
    }
    return [
        "# D-247, the lifetime the error curve defines",
        "",
        f"Built by `scripts/bio/toy_lifetime_curve_d247.py` at {r['commit'][:7]}. Nothing here "
        "is a result about mice except the mice's column, D-226's Weibull fit of Inagaki's "
        f"undisturbed trials, refitted here. The twins are D-246's one-store twins of Chen's "
        f"{r['twins']} standard-task sessions, the ball at each session's multi-lag read sigma "
        f"on Chen's fitted store, lapses on {_p(r['lapse'])} of trials, 500 runs from each "
        "stable point to 5.0 s read at each of Inagaki's thirteen delays. Intervals are 95% "
        "over 1,000 resamples of Inagaki's sessions for the mice and of twins for the twins.",
        "",
        "## The curves",
        "",
        "The mice's curve is each session's a + (1 - a) F(d) under D-226's Weibull fit, averaged "
        "over sessions weighted by their trials. The twins at the read sigma carry their lapses, "
        "which are Chen's mice's. The last column is the mice's curve as the factor's fit gives "
        "it, each session's own a with the twins' wrong-side share at the curve's factor.",
        "",
        "| delay (s) | Inagaki's trials | mice, D-226 | twins at the read sigma | "
        "fit at the curve's factor |",
        "|---|---|---|---|---|",
        *rows,
        "",
        "## The shape",
        "",
        f"D-226's Weibull fit on the twins' errors, each twin its own a: k = {k['read']} at the "
        f"read sigma and {k['curve']} at the curve's factor, against the mice's "
        f"{mi['k']:.2f} ({mi['k_interval'][0]:.2f} to {mi['k_interval'][1]:.2f}), D-226's "
        f"interval {r['mice']['k_interval_d226'][0]:.2f} to {r['mice']['k_interval_d226'][1]:.2f}.",
        "",
        "## The lifetime the curve defines",
        "",
        f"The shared factor on every session's sigma at which the twins' curve best fits the "
        f"mice's is {fc['best']:.3f} ({fc['interval'][0]:.3f} to {fc['interval'][1]:.3f}), the "
        f"pooled read sigma {r['pooled_sigma']:.3f} becoming {lf['sigma']:.3f}. The store's "
        f"first-passage lifetime there is {lf['lifetime_s']:.1f} s ({lf['interval'][0]:.1f} to "
        f"{lf['interval'][1]:.1f}), against {lf['read_s']:.1f} s at the read sigma (D-226) and the "
        "36.5 s the slope gave through a constant hazard (D-239). On Inagaki's cells, each "
        f"session with its own a, the twins' curve has a negative log-likelihood of "
        f"{fc['nll']:.2f} at the factor and {fc['nll_read']:.2f} at the read sigma, against "
        f"{mi['nll']:.2f} for D-226's Weibull and {mi['nll_constant']:.2f} for its constant "
        "hazard, the twins' curve and the constant hazard each with one shape parameter and the "
        "Weibull with two.",
        "",
        "## The reading",
        "",
        f"The reading fixed before the run: {readings[r['reading']]}.",
        "",
    ]  # fmt: skip


if __name__ == "__main__":
    sys.exit(main())
