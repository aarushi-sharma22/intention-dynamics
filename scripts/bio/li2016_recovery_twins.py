"""The twin power check of the Li 2016 recovery prediction (D-506 item 2, D-322).

    uv run python scripts/bio/li2016_recovery_twins.py [--sets N] [--spreads SD ...] [--codes C ...]

No trial of Li is opened. The sizes are the fit half's, taken from the counts on the data card
(reports/data_cards/li2016.md): every session with one-sided light on the recorded left side, codes
4 and 8, in a 1.7 s delay and with no session rule. Each keeps half of each code's trials, since
D-127's split halves every session, side and condition. Its undisturbed trials are the incorrect
trials and the half of the correct ones that does not set the axis, times the share not perturbed.
A session's read noise is Chen 2021's median r, 0.62 option spacings a 50 ms bin
(reports/bio/forward/read_noise.json), times the root of Chen's median units recording, 128, over
the session's median units recording an analysable trial. This assumes that a linear read's
variance falls as one over the units, as D-319's twins did.

Every trial follows the two-option model at Chen's k, s and starting variance (D-443, D-444) in
steps of 2 ms. It is read as its mean over each 50 ms bin plus that noise, signed by its side. A
lit trial loses half its state at the delay's start and has no pull for 0.8 s, as the prediction
has it (forward.Removal with sides 1 and q 0). Restoration is planted after the light by mixing
each lit trial with the path the same trial takes without light under the same noise, with the
weight c (1 - exp(-a (t - 0.8))): c is 1 for full, 0.5 for partial and 0 for none, with a = k. A
slow full arm with a = k / 2 is run beside them. Each session's unit is the mean of its undisturbed
reads over the whole wait. The reading is the prediction's, in 100 ms windows from the light's
end: the lit reads' pooled mean over the undisturbed reads' pooled mean, each session weighted by
its lit trials, and the time after which this stays at or above 0.8 until the go cue. A set calls
recovery when that time is finite. Li's own rule, the first window at or above 0.8, and the share
in the last window are read beside it. The call proposed in the spec is read too: the same share
over the last 400 ms before the go cue, with a 95% interval from 500 resamples of the sessions and
a t interval over the mice, recovery being called when the interval lies wholly at or above 0.8 and
no recovery when it lies wholly below, and the forecast being refuted when the interval lies
wholly above the top of the forecast's own interval, or wholly below its bottom. Every arm reads
the same simulated sets.

With --spreads, the 400 ms share is also read with a spread between mice planted, as D-389 did for
the drive test: each twin mouse draws a shift of its true share once, normal with the given
standard deviation, and keeps it in all its sessions. The shifts come from their own random
stream and every spread reads the same sets and the same resamples, so the reading with no spread
is the run without the flag. The record then goes to twins_N_mice.json.

With --codes, only the named light codes are lit, and sessions without them drop out. Code 4
alone, one spot on the recorded side, is the call under Aarushi's ruling on point 3, and its
record goes to twins_N_mice_code4.json.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.stats import t as student

sys.path.insert(0, str(Path(__file__).resolve().parent))
import li2016_recovery_prediction as pred

Array = npt.NDArray[np.float64]
ROOT = Path(__file__).resolve().parents[2]
CARD = ROOT / "reports" / "data_cards" / "li2016.md"
SEED = 20261228
DT, BIN, OFF, T, BAR, LAST, BOOT = 0.002, 0.05, 0.8, 1.7, 0.8, 8, 500
TRAIN = 0.5  # the share of correct undisturbed trials that sets a session's axis (Settings)
CHEN_UNITS = 128.0  # Chen's median units recording, reports/bio/runs/nuisance_table.json.gz
ARMS = {"full": (1.0, 1.0), "partial": (0.5, 1.0), "none": (0.0, 1.0), "slow full": (1.0, 0.5)}


def sessions(lit_codes: tuple[int, ...] = (4, 8)) -> list[dict[str, Any]]:
    """The sessions the test reads, with their fit-half sizes and read noise."""
    lines = CARD.read_text(encoding="utf-8").splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("| session | folder |"))
    cols = [c.strip() for c in lines[head].strip("|").split("|")]
    out = []
    for line in lines[head + 2 :]:
        if not line.startswith("| ANM"):
            break
        row = dict(zip(cols, [c.strip() for c in line.strip("|").split("|")], strict=True))
        found = re.findall(r"code (-?\d+) \((\d+)\)", row["conditions (trials)"])
        codes = {int(c): int(n) for c, n in found}
        lit = sum(codes.get(c, 0) // 2 for c in lit_codes)
        if not lit or row["session rule"] != "none" or row["delay lengths (s)"] != "1.7":
            continue
        trials, hit = int(row["trials"]), int(row["perturbed"])
        right = sum(int(row[c]) for c in ("correct L", "correct R"))
        wrong = sum(int(row[c]) for c in ("incorrect L", "incorrect R"))
        done = wrong + (1.0 - TRAIN) * right  # the training share sets the axis and leaves
        key = "units recording an analysable trial (min / 25% / median / 75% / max)"
        units = float(row[key].split(" / ")[2])
        out.append({"session": row["session"], "mouse": row["mouse"], "lit": lit,
                    "still": int(done * (trials - hit) / trials), "units": units,
                    "r": R_CHEN * math.sqrt(CHEN_UNITS / units)})  # fmt: skip
    return out


FORWARD = ROOT / "reports" / "bio" / "forward"
NOISE = FORWARD / "read_noise.json"
R_CHEN = json.loads(NOISE.read_text(encoding="utf-8"))["chen2021"]["median"]


def paths(sizes: tuple[int, int], k: float, s: float, v0: float,
          rng: np.random.Generator) -> Iterator[Array]:  # fmt: skip
    """Each bin's mean state, rows in three blocks: the undisturbed trials, the lit trials' own
    paths without light, and the lit trials, the last two drawn with the same noise."""
    per, bins, dark = round(BIN / DT), round(T / BIN), round(OFF / DT)
    n_still, n_lit = sizes
    n = n_still + n_lit
    x = 1.0 + math.sqrt(v0) * rng.standard_normal(n)
    lit = 0.5 * x[n_still:]
    for b in range(bins):
        acc, acc_lit = np.zeros(n), np.zeros(n_lit)
        for j in range(per):
            step = s * math.sqrt(DT) * rng.standard_normal(n)
            x = x + 0.5 * k * (x - x**3) * DT + step
            pull = 0.0 if b * per + j < dark else 0.5 * k * (lit - lit**3) * DT
            lit = lit + pull + step[n_still:]
            acc += x
            acc_lit += lit
        yield np.concatenate([acc, acc_lit]) / per


def one_set(rows: list[dict[str, Any]], k: float, s: float, v0: float, rng: np.random.Generator,
            *, spreads: tuple[float, ...] = (), mouse_rng: np.random.Generator | None = None,
            ) -> dict[str, dict[str, Any]]:  # fmt: skip
    """One twin set read under every arm, and under each spread between mice in ``spreads``."""
    still = np.array([r["still"] for r in rows])
    lit = np.array([r["lit"] for r in rows])
    n_still, n_lit = int(still.sum()), int(lit.sum())
    n = n_still + n_lit
    state = np.stack(list(paths((n_still, n_lit), k, s, v0, rng)), axis=1)  # rows x bins
    who_still = np.repeat(np.arange(len(rows)), still)
    who_lit = np.repeat(np.arange(len(rows)), lit)
    r = np.array([row["r"] for row in rows])
    bins = state.shape[1]
    reads = state[:n_still] + r[who_still, None] * rng.standard_normal((n_still, bins))
    noise_lit = r[who_lit, None] * rng.standard_normal((n_lit, bins))
    twin_reads = state[n_still:n] + noise_lit  # the lit trials without light
    lit_reads = state[n:] + noise_lit  # the same trials with it, read with the same noise
    unit = np.array([reads[who_still == i].mean() for i in range(len(rows))])
    w_sess = lit / lit.sum()
    still_mean = sum(w_sess[i] * reads[who_still == i].mean(axis=0) / unit[i]
                     for i in range(len(rows)))  # fmt: skip
    t = (np.arange(bins) + 0.5) * BIN
    after = t > OFF
    count = len(rows)
    still_last = np.array([reads[who_still == i, -LAST:].mean() / unit[i] for i in range(count)])
    den = lit * still_last
    mice = sorted({row["mouse"] for row in rows})
    mouse_of = np.array([mice.index(row["mouse"]) for row in rows])
    tq = float(student.ppf(0.975, len(mice) - 1))
    z = mouse_rng.standard_normal(len(mice)) if mouse_rng is not None else np.zeros(len(mice))
    out = {}
    for name, (c, rate) in ARMS.items():
        weight = np.where(after, c * (1.0 - np.exp(-rate * k * np.clip(t - OFF, 0, None))), 0.0)
        mixed = (1.0 - weight) * lit_reads + weight * twin_reads
        norm = mixed / unit[who_lit, None]
        lit_mean = norm.mean(axis=0)
        ratio = lit_mean[after] / still_mean[after]
        windows = ratio.reshape(-1, 2).mean(axis=1)
        below = np.flatnonzero(windows < BAR)
        stays = 0.05 if not below.size else (0.05 + 0.1 * (below[-1] + 1))
        if below.size and below[-1] == windows.size - 1:
            stays = math.inf
        up = np.flatnonzero(windows >= BAR)
        first = 0.05 + 0.1 * up[0] if up.size else math.inf
        sums = np.bincount(who_lit, norm[:, -LAST:].mean(axis=1), minlength=count)
        boot = rng.integers(0, count, (BOOT, count))
        lo, hi = np.percentile(sums[boot].sum(axis=1) / den[boot].sum(axis=1), [2.5, 97.5])
        each = np.bincount(mouse_of, sums) / np.bincount(mouse_of, den)
        half = tq * each.std(ddof=1) / math.sqrt(each.size)
        out[name] = {"stays": stays, "first": first, "at_go": float(windows[-1]),
                     "last": float(sums.sum() / den.sum()), "boot": (float(lo), float(hi)),
                     "mice": (float(each.mean() - half), float(each.mean() + half))}  # fmt: skip
        out[name]["spread"] = {sd: shifted(sums + sd * z[mouse_of] * den, den, boot, mouse_of, tq)
                               for sd in spreads}  # fmt: skip
    return out


def shifted(sums: Array, den: Array, boot: npt.NDArray[np.int64], mouse_of: npt.NDArray[np.int64],
            tq: float) -> dict[str, Any]:  # fmt: skip
    """The 400 ms share and both intervals from each session's summed reads and denominator."""
    lo, hi = np.percentile(sums[boot].sum(axis=1) / den[boot].sum(axis=1), [2.5, 97.5])
    each = np.bincount(mouse_of, sums) / np.bincount(mouse_of, den)
    half = tq * each.std(ddof=1) / math.sqrt(each.size)
    return {"last": float(sums.sum() / den.sum()), "boot": (float(lo), float(hi)),
            "mice": (float(each.mean() - half), float(each.mean() + half))}  # fmt: skip


def summary(vals: list[dict[str, Any]], forecast: float, top: float, low: float) -> dict[str, Any]:
    """The 400 ms calls under both intervals: recovery, no recovery, cover of the forecast, and the
    forecast refuted, the interval lying wholly above the forecast interval's top ``top`` or wholly
    below its bottom ``low``."""
    last = [v["last"] for v in vals]
    out: dict[str, Any] = {"median": float(np.median(last)),
                           "spread_95": np.percentile(last, [2.5, 97.5]).tolist()}  # fmt: skip
    for kind in ("boot", "mice"):
        rec = sum(v[kind][0] >= BAR for v in vals)
        held = sum(v[kind][1] < BAR for v in vals)
        cover = sum(v[kind][0] <= forecast <= v[kind][1] for v in vals)
        above = sum(v[kind][0] > top for v in vals)
        under = sum(v[kind][1] < low for v in vals)
        out[kind] = {"calls_recovery": rec / len(vals), "recovery_interval": wilson(rec, len(vals)),
                     "calls_no_recovery": held / len(vals),
                     "no_recovery_interval": wilson(held, len(vals)),
                     "covers_forecast": cover / len(vals),
                     "refutes_forecast": above / len(vals),
                     "refutes_interval": wilson(above, len(vals)),
                     "refutes_low": under / len(vals),
                     "refutes_either": (above + under) / len(vals),
                     "either_interval": wilson(above + under, len(vals))}  # fmt: skip
    return out


def wilson(hits: int, n: int) -> list[float]:
    """Wilson's 95% interval."""
    z = 1.959964
    p = hits / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [mid - half, mid + half]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sets", type=int, default=1000)
    parser.add_argument("--spreads", type=float, nargs="*", default=[])
    parser.add_argument("--codes", type=int, nargs="+", default=[4, 8])
    args = parser.parse_args()
    fit = json.loads((FORWARD / "fit_data.json").read_text(encoding="utf-8"))["chen2021"]
    k, s = fit["k"], fit["s"]
    v0 = pred.start_variance(k, s, fit["v0"])
    lit_codes = tuple(sorted(set(args.codes)))
    rows = sessions(lit_codes)
    made = json.loads((pred.OUT / "prediction.json").read_text(encoding="utf-8"))
    forecast = made["share_last_400ms"]
    low, top = made["share_last_400ms_interval"]
    spreads = tuple(sorted({0.0, *args.spreads})) if args.spreads else ()
    rng = np.random.default_rng(SEED)
    mouse_rng = np.random.default_rng(SEED + 1)
    began = time.time()
    got: dict[str, list[dict[str, Any]]] = {a: [] for a in ARMS}
    for _ in range(args.sets):
        for a, v in one_set(rows, k, s, v0, rng, spreads=spreads, mouse_rng=mouse_rng).items():
            got[a].append(v)
    took = time.time() - began
    arms = {}
    for a, vals in got.items():
        calls = sum(math.isfinite(v["stays"]) for v in vals)
        li = sum(math.isfinite(v["first"]) for v in vals)
        go = np.array([v["at_go"] for v in vals])
        times = np.array([v["stays"] for v in vals if math.isfinite(v["stays"])])
        arms[a] = {"calls_recovery": calls / len(vals), "interval": wilson(calls, len(vals)),
                   "li_rule_calls": li / len(vals), "li_rule_interval": wilson(li, len(vals)),
                   "share_at_go_median": float(np.median(go)),
                   "share_at_go_95": np.percentile(go, [2.5, 97.5]).tolist(),
                   "stays_from_median_s": float(np.median(times)) if times.size else None,
                   "last_400ms": summary(vals, forecast, top, low),
                   "by_spread": {str(sd): summary([v["spread"][sd] for v in vals], forecast,
                                                  top, low) for sd in spreads},
                   "weight": {"c": ARMS[a][0], "rate_per_s": ARMS[a][1] * k}}  # fmt: skip
    rec = {
        "decision": "D-506 item 2, D-322",
        "lit_codes": list(lit_codes),
        "sets": args.sets, "seed": SEED, "seconds": round(took, 1),
        "model": {"k": k, "s": s, "state_v0": v0, "step_s": DT, "bin_s": BIN},
        "sizes": {"sessions": len(rows), "mice": len({r["mouse"] for r in rows}),
                  "lit_trials": sum(r["lit"] for r in rows),
                  "undisturbed_trials": sum(r["still"] for r in rows),
                  "read_noise_range": [min(r["r"] for r in rows), max(r["r"] for r in rows)],
                  "read_noise_median": float(np.median([r["r"] for r in rows]))},
        "arms": arms,
        "forecast_share_last_400ms": forecast,
        "forecast_interval": [low, top],
        "spreads_between_mice": list(spreads),
        "spread_source": "D-389 report: 0.090 Inagaki, 0.168 weighted and 0.388 unweighted 000363",
        "bars": {"power": 0.8, "false_call": 0.05},
        "per_session": rows,
    }  # fmt: skip
    pred.OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1) + "\n"
    name = f"twins_{args.sets}_mice.json" if spreads else f"twins_{args.sets}.json"
    if lit_codes != (4, 8):
        name = name.replace(".json", "_code" + "_".join(map(str, lit_codes)) + ".json")
    (pred.OUT / name).write_text(text, encoding="utf-8")
    print(json.dumps({a: rec[a] for a in ("sets", "seconds", "sizes")}, indent=1))
    shown = ("calls_recovery", "li_rule_calls", "share_at_go_median", "last_400ms")
    for a, v in arms.items():
        print(a, json.dumps({b: v[b] for b in shown}))


if __name__ == "__main__":
    main()
