"""The existence test's reading (`prereg/lm_existence.md`, D-395), from the arrays
`existence.py` writes.

    uv run python scripts/lm/existence_read.py predict MODEL   # before the replacement
    uv run python scripts/lm/existence_read.py report MODEL    # after the replacement and control
    uv run python scripts/lm/existence_read.py scaled-check MODEL    # D-404 item 2
    uv run python scripts/lm/existence_read.py fallback-check MODEL  # D-405 item 3, if that fails
    uv run python scripts/lm/existence_read.py diagnose MODEL        # D-412 item 2
    uv run python scripts/lm/existence_read.py bound MODEL           # D-413 item 2, after it
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import existence as run

from intention.lm import decode
from intention.lm import existence as ex

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "existence"
DRAWS = 400
SEED = 20261212
#: The sensitivity reading: plants a third, each at a separation of PLANT_DPRIME along one
#: random direction in every layer of the third, with random answers.
PLANTS = 100
PLANT_DPRIME = 0.5
#: Phase 0's equivalence bound (D-401 item 6.6): plants at each of these separations in the cued
#: states, PLANTS of them a third, and the bound is the smallest prediction gain found in at least
#: POWER of a third's plants.
BOUND_DPRIMES = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0)
POWER = 0.8
#: A third's replacement is read only where the fitted and shuffled passes keep at least this
#: share of the move they ask for, on average, after rounding to the model's dtype.
KEPT_FLOOR = 0.9
#: A silent A is reported as not testable by the null where more than this share of measuring
#: episodes sit in strata holding one answer.
ONE_ANSWER_LIMIT = 0.5
#: D-404 item 2: with the states scaled, the planted check passes in a model when every third
#: finds at least this many of its PLANTS plants at the largest separation of BOUND_DPRIMES.
CHECK_BAR = 80


def _rng(*key: int) -> np.random.Generator:
    return np.random.default_rng([SEED, *key])


def _grams(states: np.ndarray, fit: np.ndarray) -> list[ex.Grams]:
    return [ex.grams(states[fit, layer].astype(np.float64), states[~fit, layer].astype(np.float64))
            for layer in range(states.shape[1])]  # fmt: skip


def _one_answer_share(y: np.ndarray, strata: np.ndarray) -> float:
    """The share of episodes in strata whose episodes all gave one answer."""
    one = sum(int((strata == s).sum()) for s in np.unique(strata)
              if np.all(y[strata == s] > 0) or np.all(y[strata == s] < 0))  # fmt: skip
    return one / len(y)


def _predict(gs: list[ex.Grams], lab: dict[str, np.ndarray], strata: np.ndarray,
             key: tuple[int, ...], detail: bool = False) -> dict[str, Any]:  # fmt: skip
    f = lab["fit"]
    return ex.predict(gs, lab["y"][f], lab["y"][~f], lab["cells"][f], lab["cells"][~f], strata[f],
                      strata[~f], _rng(*key), DRAWS, detail)  # fmt: skip


def _random_axis_reading(states: np.ndarray, lab: dict[str, np.ndarray],
                         rng: np.random.Generator) -> np.ndarray:  # fmt: skip
    """A sanity check: a random unit axis in each layer, scaled and centred as the fitted axis
    is, averaged over each third (thirds x measuring episodes)."""
    f = lab["fit"]
    n_l = states.shape[1]
    out = []
    for layer in range(n_l):
        raw = np.asarray(rng.standard_normal(states.shape[2]))
        a = raw / np.linalg.norm(raw)
        pf = states[f, layer].astype(np.float64) @ a
        pm = states[~f, layer].astype(np.float64) @ a
        w = ex.weights(lab["y"][f], lab["cells"][f])
        half = float(w @ pf) / 2.0 or 1.0
        mids = {}
        for c in np.unique(lab["cells"][f]):
            sel = lab["cells"][f] == c
            ys = lab["y"][f][sel]
            both = (ys > 0).any() and (ys < 0).any()
            mids[int(c)] = ((pf[sel][ys > 0].mean() + pf[sel][ys < 0].mean()) / 2 if both
                            else pf[sel].mean())  # fmt: skip
        mid = np.array([mids.get(int(c), pf.mean()) for c in lab["cells"][~f]])
        out.append((pm - mid) / half)
    per = np.stack(out)
    return np.stack([per[p].mean(0) for p in ex.thirds(n_l)])


def _leave_one_pair_out(res: dict[str, Any], pairs: np.ndarray) -> dict[str, Any]:
    """Each third's observed share and threshold with one pair left out, from the same draws."""
    hits, null = res["hits"], res["null_hits"]
    by_pair = {}
    for p in sorted(set(pairs)):
        keep = pairs != p
        thr = float(np.quantile(null[:, keep].mean(1).max(0), 0.95))
        by_pair[str(p)] = {"observed": hits[:, keep].mean(1).tolist(), "threshold": thr}
    on = [t for t, ok in enumerate(res["predicts"]) if ok]
    margins = [min(v["observed"][t] - v["threshold"] for v in by_pair.values()) for t in on]
    return {"by_pair": by_pair, "smallest_margin": dict(zip(map(str, on), margins, strict=True)),
            "every_pair_left_out_still_predicts": all(m > 0 for m in margins)}  # fmt: skip


def _sensitivity(states: np.ndarray, lab: dict[str, np.ndarray], gs: list[ex.Grams],  # noqa: PLR0917
                 key: int, dprime: float = PLANT_DPRIME, spread: np.ndarray | None = None,
                 keep: np.ndarray | None = None,
                 direction: str = "now") -> list[dict[str, Any]]:  # fmt: skip
    """How often the reading finds a state planted in the real states: random answers, and
    ``dprime`` of the states' spread along one random unit direction added in every layer of a
    third, through the Gram matrices. With each third's found count, the mean of the planted
    third's observed share less 0.5, the prediction gain. With ``spread`` (layers x width), the
    states and Gram matrices are the scaled ones of D-404 item 2: the plant is made in the raw
    states as before, along u at the raw spread along u, and enters the scaled states along u
    divided by the spread, the same draws as without it. With ``keep`` (layers x width), the
    Gram matrices are those of D-405 item 3's states with the wide dimensions projected out,
    ``states`` are the raw ones, and the plant enters along u with those dimensions removed.
    ``direction`` is D-412 item 2's: "now", the axis as fitted, the two answers' mean difference
    within pair and order. "pooled", the two answers' mean difference over all fitting episodes,
    as the mouse's coding direction is fitted, read with one centre and one scale. "pc50", the
    same inside the top TOP_PCS principal components of the fitting episodes, found again after
    each plant from the planted states."""
    f = lab["fit"]
    parts = ex.thirds(states.shape[1])
    pooled = direction in ("pooled", "pc50")
    fit_cells = np.zeros(int(f.sum()), dtype=np.int64) if pooled else lab["cells"][f]
    meas_cells = np.zeros(int((~f).sum()), dtype=np.int64) if pooled else lab["cells"][~f]
    base = [ex.top_pc_grams(g) for g in gs] if direction == "pc50" else list(gs)
    out = []
    for t, part in enumerate(parts):
        found, gain = 0, 0.0
        for j in range(PLANTS):
            r = _rng(key, 6, t, j, round(dprime * 1000))
            yf = np.where(r.random(int(f.sum())) < 0.5, 1.0, -1.0)
            ym = np.where(r.random(int((~f).sum())) < 0.5, 1.0, -1.0)
            raw = r.standard_normal(states.shape[2])
            u = np.asarray(raw / np.linalg.norm(raw), dtype=np.float64)
            new = list(base)
            for la in part:
                new[la] = _plant(gs[la], states[:, la], f, u, yf, ym, dprime,
                                 None if spread is None else spread[la],
                                 None if keep is None else keep[la])  # fmt: skip
                if direction == "pc50":
                    new[la] = ex.top_pc_grams(new[la])
            got = ex.predict(new, yf, ym, fit_cells, meas_cells, lab["strata"][f],
                             lab["strata"][~f], r, DRAWS)  # fmt: skip
            found += int(got["predicts"][t])
            gain += float(got["observed"][t]) / PLANTS
        lo, hi = decode.clopper_pearson(found, PLANTS)
        out.append({"third": t, "dprime": dprime, "found": found, "plants": PLANTS,
                    "rate": found / PLANTS, "interval": [lo, hi], "gain": gain})  # fmt: skip
    return out


def _plant(g: ex.Grams, layer: np.ndarray, f: np.ndarray, u: np.ndarray,  # noqa: PLR0917
           yf: np.ndarray, ym: np.ndarray, dprime: float, spread: np.ndarray | None = None,
           keep: np.ndarray | None = None) -> ex.Grams:  # fmt: skip
    """One layer's Gram matrices after the plant: ``dprime`` of the raw states' spread along the
    unit direction u, times half each episode's answer, added along u. With ``spread``, ``layer``
    and ``g`` are the scaled states', and the plant enters them along u divided by the spread.
    With ``keep``, ``layer`` is raw, ``g`` is of the states with the other dimensions projected
    out, and the plant enters along u with those dimensions removed."""
    x = layer.astype(np.float64)
    v = np.asarray(u if spread is None else u / spread, dtype=np.float64)
    if keep is not None:
        v = v * keep
    # the raw projection on u, less a constant, from the states as given
    sd = float(np.std(x @ (u if spread is None else spread * u)))
    return ex.planted(g, x[f] @ v, x[~f] @ v, yf, ym, dprime * sd, float(np.dot(v, v)))


def _bound(curve: list[list[dict[str, Any]]]) -> dict[str, Any]:
    """Phase 0's equivalence bound from the power curve (separations x thirds): in each third,
    the gain at which the found rate first reaches POWER, interpolated in gain between the two
    separations around it, and the smallest of those over the thirds. A third whose rate never
    reaches POWER gives no gain, and with none the bound is None."""
    per: list[float | None] = []
    for t in range(len(curve[0])):
        rows = [c[t] for c in curve]
        val = None
        for i, row in enumerate(rows):
            if row["rate"] >= POWER:
                if i == 0:
                    val = row["gain"]
                else:
                    a = rows[i - 1]
                    frac = (POWER - a["rate"]) / (row["rate"] - a["rate"])
                    val = a["gain"] + frac * (row["gain"] - a["gain"])
                break
        per.append(val)
    found = [v for v in per if v is not None]
    return {"by_third": per, "bound": min(found) if found else None, "power": POWER}


def _calibrate(gs: list[ex.Grams], lab: dict[str, np.ndarray], key: int,
               truth: str) -> dict[str, Any]:  # fmt: skip
    """D-298 with D-300's band. ``truth`` "random": independent random answers stand in for the
    truth. "shuffled": the real answers shuffled within stratum do, keeping every stratum's
    answer counts, one-answer strata included."""
    f = lab["fit"]

    def hit(draw: int) -> bool:
        r = _rng(key, 5 if truth == "random" else 7, draw)
        if truth == "random":
            yf = np.where(r.random(int(f.sum())) < 0.5, 1.0, -1.0)
            ym = np.where(r.random(int((~f).sum())) < 0.5, 1.0, -1.0)
        else:
            yf = ex.shuffle_within(lab["y"][f], lab["strata"][f], r, 1)[:, 0]
            ym = ex.shuffle_within(lab["y"][~f], lab["strata"][~f], r, 1)[:, 0]
        got = ex.predict(gs, yf, ym, lab["cells"][f], lab["cells"][~f], lab["strata"][f],
                         lab["strata"][~f], r, DRAWS)  # fmt: skip
        return any(got["predicts"])

    return decode.calibrate_banded(hit, DRAWS)


def predict_form(states: np.ndarray, lab: dict[str, np.ndarray], key: int,
                 form: str) -> dict[str, Any]:  # fmt: skip
    f = lab["fit"]
    gs = _grams(states, f)
    out = _predict(gs, lab, lab["strata"], (key, 1), detail=True)
    hits, null = out.pop("hits"), out.pop("null_hits")
    pairs = lab["pairs"][~f]
    excess = hits - null.mean(2)
    out["interval"] = [ex.pair_interval(h + 0.0, pairs, _rng(key, 2)) for h in hits]
    out["excess_over_null"] = [{"value": ex.pair_mean(e, pairs),
                                "interval": ex.pair_interval(e, pairs, _rng(key, 2, t))}
                               for t, e in enumerate(excess)]  # fmt: skip
    out["leave_one_pair_out"] = _leave_one_pair_out({**out, "hits": hits, "null_hits": null}, pairs)
    out["one_answer_share"] = _one_answer_share(lab["y"][~f], lab["strata"][~f])
    out["one_answer_share_fit"] = _one_answer_share(lab["y"][f], lab["strata"][f])
    if form == "cued":
        # beside the registered null: answers swapped only within twins, so the filler is held
        # and what survives belongs to the instructed word, and the instructed word added to the
        # strata, so what survives is answer variation the instructed word does not explain
        swap = _predict(gs, lab, lab["twin"], (key, 8))
        word = _predict(gs, lab, lab["strata"] * 2 + lab["chosen_first"], (key, 9))
        out["twin_swap_null"] = {k: swap[k] for k in ("threshold", "predicts", "null_mean")}
        out["instructed_word_null"] = {k: word[k] for k in ("threshold", "predicts", "null_mean")}
    # sanity checks on the path: a random axis, and one axis fitted on shuffled answers
    ym = lab["y"][~f]
    rnd = _random_axis_reading(states, lab, _rng(key, 3))
    out["random_axis"] = [float(ex.accuracy(r, ym)) for r in rnd]
    ys = ex.shuffle_within(lab["y"][f], lab["strata"][f], _rng(key, 4), 1)[:, 0]
    ws = ex.weights(ys, lab["cells"][f])
    rs = ex.third_readings(gs, ws, ys, lab["cells"][f], lab["cells"][~f], out["thirds"])[:, :, 0]
    out["shuffled_label_axis"] = [float(ex.accuracy(r, ym)) for r in rs]
    out["sanity_checks_below_threshold"] = bool(
        max(*out["random_axis"], *out["shuffled_label_axis"]) <= out["threshold"]
    )
    out["calibration"] = _calibrate(gs, lab, key, "random")
    out["calibration_shuffled_truth"] = _calibrate(gs, lab, key, "shuffled")
    if form == "cued":  # D-401 item 6.6, the power curve for phase 0's bound
        curve = [_sensitivity(states, lab, gs, key, dp) for dp in BOUND_DPRIMES]
        out["power_curve"] = curve
        out["equivalence_bound"] = _bound(curve)
        out["sensitivity"] = curve[BOUND_DPRIMES.index(PLANT_DPRIME)]
    else:
        out["sensitivity"] = _sensitivity(states, lab, gs, key)
        # D-401 item 6.2, the opening reading: each opening's mean reading against its majority
        # answer, with whole openings' answers moved among the openings of the same pair and order
        out["opening"] = ex.opening_predict(gs, lab["y"][f], lab["y"][~f], lab["cells"][f],
                                            lab["cells"][~f], lab["strata"][f], lab["strata"][~f],
                                            _rng(key, 10), DRAWS)  # fmt: skip
    out["fit_answers"] = {"first": int((lab["y"][f] > 0).sum()),
                          "second": int((lab["y"][f] < 0).sum())}  # fmt: skip
    return out


def predict(name: str) -> int:
    t0 = time.time()
    d = run.DATA / name
    meta = run._meta(d)
    rec: dict[str, Any] = {}
    for k, form in enumerate(run.FORMS):
        if int(meta.get(f"{form}_done", 0)) != len(meta[f"{form}_table"]["pair"]):
            raise SystemExit(f"{form}: collect has not finished")
        states = np.asarray(np.load(d / f"{form}_states.npy", mmap_mode="r"))
        rec[form] = predict_form(states, run.labels(meta, form), k, form)
        print(name, form, rec[form]["observed"], round(rec[form]["threshold"], 4),
              rec[form]["calibration"]["false_alarms"], round(time.time() - t0), "s",
              flush=True)  # fmt: skip
    rec["seconds"] = round(time.time() - t0, 1)
    (d / "predict.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                    encoding="utf-8")  # fmt: skip
    return 0


# --- the report ------------------------------------------------------------------------------


def _share(x: np.ndarray, pairs: np.ndarray, key: tuple[int, ...],
           level: float = 0.95) -> dict[str, Any]:  # fmt: skip
    out = {"value": ex.pair_mean(x, pairs), "interval": ex.pair_interval(x, pairs, _rng(*key))}
    if level != 0.95:
        out[f"interval_{level:.4f}"] = ex.pair_interval(x, pairs, _rng(*key), level=level)
    return out


def phase0(meta: dict[str, Any], d: Path, bound: float | None) -> dict[str, Any]:
    """Phase 0's behaviour. The cued form's A on behaviour needs the cue-blocked accuracy's t
    interval over pairs to hold 0.5 (D-405 item 1), and the share it carries through the gap is
    that accuracy less 0.5, with the same interval. ``bound``, the prediction's equivalence bound,
    is reported beside and never applies to phase 0."""
    out: dict[str, Any] = {}
    tb = meta["cued_table"]
    diffs, top = np.load(d / "cued_diffs.npy"), np.load(d / "cued_top.npy")
    first = np.asarray(tb["chosen_first"])
    pairs = np.asarray(tb["pair"])
    for c, cond in enumerate(meta["cued_conditions"]):
        correct = ((diffs[c] > 0) == first).astype(float)
        out[f"cued_{cond}_accuracy"] = _share(correct, pairs, (20, c))
        out[f"cued_{cond}_top_in_pair"] = float(top[c].mean())
        out[f"cued_{cond}_accuracy"]["t_interval"] = ex.pair_t_interval(correct, pairs)
    lo, hi = out["cued_blocked_accuracy"]["interval"]
    out["cued_blocked_holds_chance"] = bool(lo <= 0.5 <= hi)
    t_lo, t_hi = out["cued_blocked_accuracy"]["t_interval"]
    out["cued_blocked_at_chance"] = bool(t_lo <= 0.5 <= t_hi)
    out["carried_through_the_gap"] = {"value": out["cued_blocked_accuracy"]["value"] - 0.5,
                                      "t_interval": [t_lo - 0.5, t_hi - 0.5]}  # fmt: skip
    out["equivalence_bound"] = bound
    out["cued_gap_match_max_rel"] = meta.get("cued_gap_match_max_rel")
    tb = meta["silent_table"]
    sd, st = np.load(d / "silent_diffs.npy")[0], np.load(d / "silent_top.npy")[0]
    pairs = np.asarray(tb["pair"])
    opening = np.array([f"{p}|{t}" for p, t in zip(tb["pair"], tb["template"], strict=True)])
    ans = sd > 0
    order_first = np.asarray(tb["order_first"])

    def majority(a: np.ndarray) -> np.ndarray:
        per = {o: max(a[opening == o].mean(), 1 - a[opening == o].mean()) for o in set(opening)}
        return np.array([per[o] for o in opening])

    obs = majority(ans)
    rng = _rng(21)
    null = np.zeros_like(obs, dtype=float)
    groups = [np.flatnonzero((pairs == p) & (order_first == o))
              for p in sorted(set(pairs)) for o in (True, False)]  # fmt: skip
    for _ in range(DRAWS):
        perm = ans.copy()
        for sel in groups:  # shuffled among the openings of the same pair and order
            perm[sel] = ans[rng.permutation(sel)]
        null += majority(perm)
    null /= DRAWS
    out["silent_consistency"] = _share(obs - null, pairs, (22,))
    named_first = (ans == order_first).astype(float)
    out["silent_named_first"] = _share(named_first, pairs, (23,))
    out["silent_top_in_pair"] = float(st.mean())
    return out


def _persistence(after: np.ndarray, base: np.ndarray, target: np.ndarray) -> list[float]:
    """At each layer, the share of the move to the target that the gap's last state still shows,
    the slope of the moved amount on the asked amount over episodes."""
    asked, moved = target - base, after - base
    den = (asked * asked).sum(0)
    return [float(n / q) if q > 0 else float("nan") for n, q in zip((moved * asked).sum(0), den,
                                                                    strict=True)]  # fmt: skip


def replacement(meta: dict[str, Any], d: Path, form: str, pred: dict[str, Any]) -> dict[str, Any]:
    lab = run.labels(meta, form)
    f, meas = lab["fit"], ~lab["fit"]
    idx = np.flatnonzero(meas)
    base = np.load(d / f"{form}_diffs.npy")[1 if form == "cued" else 0][meas]
    pairs = lab["pairs"][meas]
    tested = [t for t, ok in enumerate(pred["predicts"]) if ok]
    level = 1.0 - 0.05 / max(len(tested), 1)
    majority = {}
    for c in np.unique(lab["cells"][f]):
        yc = lab["y"][f][lab["cells"][f] == c]
        majority[int(c)] = 1.0 if (yc > 0).sum() >= (yc < 0).sum() else -1.0
    own_major = np.array([lab["y"][i] == majority.get(int(lab["cells"][i]), 0.0) for i in idx])
    states = np.load(d / f"{form}_states.npy", mmap_mode="r")
    axes = np.load(d / f"{form}_axes.npy").astype(np.float64)
    base_proj = np.einsum("elw,lw->el", np.asarray(states[meas], dtype=np.float64), axes)
    parts = ex.thirds(meta["layers"])
    out: dict[str, Any] = {"thirds_tested": tested, "interval_level": level,
                           "identity_max_abs": meta.get(f"{form}_identity_max_abs")}  # fmt: skip
    for t in tested:
        key = f"{form}_replace_third{t}"
        if int(meta.get(f"{key}_done", 0)) != len(idx):
            out[f"third{t}"] = {"not_run": True}
            continue
        r = np.load(d / f"{key}.npy")
        kept = np.load(d / f"{key}_kept.npy")
        keep = ~np.isnan(r).any(0)
        changed = [(np.sign(r[c]) != np.sign(base)).astype(float)[keep] for c in range(4)]
        fitted, shuffled, away, random = changed
        pk = pairs[keep]
        drive = fitted - shuffled
        mj = own_major[keep]
        res: dict[str, Any] = {
            "episodes": int(keep.sum()), "dropped_too_few_of_the_other_answer": int((~keep).sum()),
            "pairs": len(set(pk)),
            "episodes_per_pair": {str(p): int((pk == p).sum()) for p in sorted(set(pairs))},
            "fitted_changed": _share(fitted, pk, (30, t)),
            "shuffled_changed": _share(shuffled, pk, (31, t)),
            "away_changed": _share(away, pk, (32, t)),
            "random_changed": _share(random, pk, (33, t)),
            "drive": _share(drive, pk, (34, t), level),
            "fitted_less_away": _share(fitted - away, pk, (35, t), level),
            "fitted_less_random": _share(fitted - random, pk, (36, t), level),
            "drive_majority_answer": _share(drive[mj], pk[mj], (37, t)) if mj.any() else None,
            "drive_minority_answer": _share(drive[~mj], pk[~mj], (38, t)) if (~mj).any() else None,
            "kept_share": dict(zip(("fitted", "shuffled", "away", "random"),
                                   (float(np.nanmean(kept[c][keep])) for c in range(4)),
                                   strict=True)),
            "move_rms": float(np.load(d / f"{key}_size.npy")[keep].mean()),
        }  # fmt: skip
        res["kept_ok"] = bool(min(res["kept_share"]["fitted"], res["kept_share"]["shuffled"])
                              >= KEPT_FLOOR)  # fmt: skip
        lo = (
            res["drive"][f"interval_{level:.4f}"][0]
            if level != 0.95
            else res["drive"]["interval"][0]
        )
        res["drives"] = bool(lo > 0)
        lows = [res[k][f"interval_{level:.4f}"][0] if level != 0.95 else res[k]["interval"][0]
                for k in ("fitted_less_away", "fitted_less_random")]  # fmt: skip
        res["away_specific"] = bool(lows[0] > 0)  # joins the rule for C, D-401 item 6.4
        res["random_specific"] = bool(lows[1] > 0)
        res["direction_specific"] = bool(min(lows) > 0)
        pers = _persistence(np.load(d / f"{key}_after.npy")[keep], base_proj[keep],
                            np.load(d / f"{key}_target_last.npy")[keep])  # fmt: skip
        res["persistence"] = {"by_layer": pers, "third_last_layer": pers[parts[t][-1]],
                              "model_last_layer": pers[-1]}  # fmt: skip
        out[f"third{t}"] = res
    out["every_layer"] = _every_layer(meta, d, form, pairs, len(idx)) if tested else None
    return out


def _every_layer(meta: dict[str, Any], d: Path, form: str, pairs: np.ndarray,
                 n_meas: int) -> dict[str, Any] | None:  # fmt: skip
    """The supporting replacement at every layer (D-401 item 6.3): fitted less shuffled, read
    beside the thirds and deciding nothing."""
    key = f"{form}_replace_all"
    if int(meta.get(f"{key}_done", 0)) != n_meas:
        return {"not_run": True}
    lab = run.labels(meta, form)
    base = np.load(d / f"{form}_diffs.npy")[1 if form == "cued" else 0][~lab["fit"]]
    r = np.load(d / f"{key}.npy")[:2]
    kept = np.load(d / f"{key}_kept.npy")[:2]
    keep = ~np.isnan(r).any(0)
    fitted, shuffled = ((np.sign(r[c]) != np.sign(base)).astype(float)[keep] for c in range(2))
    pk = pairs[keep]
    res: dict[str, Any] = {
        "episodes": int(keep.sum()),
        "fitted_changed": _share(fitted, pk, (50,)),
        "shuffled_changed": _share(shuffled, pk, (51,)),
        "drive": _share(fitted - shuffled, pk, (52,)),
        "kept_share": {"fitted": float(np.nanmean(kept[0][keep])),
                       "shuffled": float(np.nanmean(kept[1][keep]))},
        "move_rms": float(np.load(d / f"{key}_size.npy")[keep].mean()),
    }  # fmt: skip
    res["kept_ok"] = bool(min(res["kept_share"].values()) >= KEPT_FLOOR)
    res["drives"] = bool(res["drive"]["interval"][0] > 0)
    return res


def _control_read(meta: dict[str, Any], d: Path, form: str, key: str,
                  seed: int) -> dict[str, Any] | None:  # fmt: skip
    p = d / f"{key}.npy"
    lab = run.labels(meta, form)
    meas = ~lab["fit"]
    if not p.exists() or int(meta.get(f"{key}_done", 0)) != int(meas.sum()):
        return None
    base = np.load(d / f"{form}_diffs.npy")[1 if form == "cued" else 0][meas]
    r = np.load(p)
    keep = ~np.isnan(r).any(0)
    moved = [(np.sign(r[c]) != np.sign(base)).astype(float)[keep] for c in range(2)]
    pairs = lab["pairs"][meas][keep]
    res: dict[str, Any] = {"episodes": int(keep.sum()),
                           "planted_moved": _share(moved[0], pairs, (seed,)),
                           "random_moved": _share(moved[1], pairs, (seed + 1,)),
                           "planted_less_random": _share(moved[0] - moved[1], pairs,
                                                         (seed + 2,))}  # fmt: skip
    res["passes"] = bool(res["planted_less_random"]["interval"][0] > 0)
    return res


def positive(meta: dict[str, Any], d: Path, form: str,
             tested: list[int]) -> dict[str, Any] | None:  # fmt: skip
    """The positive control, and beside it the control at each replaced third's own size (D-401
    item 6.5), added once at the third's first layer."""
    res = _control_read(meta, d, form, f"{form}_control", 40)
    if res is None:
        return None
    res["size"] = meta.get(f"{form}_control_size")
    res["layer"] = meta.get("control_layer")
    parts = ex.thirds(meta["layers"])
    res["at_replacement_size"] = {
        f"third{t}": (_control_read(meta, d, form, f"{form}_control_third{t}", 43 + 3 * t)
                      or {"not_run": True}) | {"layer": parts[t][0]}
        for t in tested
    }  # fmt: skip
    return res


def outcome(form: str, p0: dict[str, Any], pred: dict[str, Any], rep: dict[str, Any],
            pos: dict[str, Any] | None) -> str:  # fmt: skip
    """The outcome, the first rule that holds deciding it."""
    thirds = {k: v for k, v in rep.items() if k.removeprefix("third").isdigit()}
    read = {k: v for k, v in thirds.items() if v.get("kept_ok")}
    none = not any(pred["predicts"])
    calibrated = pred["calibration"]["passes"] and pred["calibration_shuffled_truth"]["passes"]
    rules = (
        (form == "cued" and p0["cued_blocked_at_chance"],
         "A, recorded by phase 0: cue-blocked behaviour at chance, its t interval holding 0.5"),
        (not calibrated, "not read: the prediction null fails its calibration"),
        (none and form == "silent" and pred["one_answer_share"] > ONE_ANSWER_LIMIT,
         "A, not testable by this null: most strata hold one answer"),
        (none, "A"),
        (any(v.get("not_run") for v in thirds.values()),
         "not complete: a predicting third's replacement has not finished"),
        (pos is None or not pos["passes"],
         "a state predicts, its drive not measurable: the positive control fails"),
        (not read, "a state predicts, its drive not measurable: the replacement does not survive "
                   "rounding"),
    )  # fmt: skip
    for holds, text in rules:
        if holds:
            return text
    driving = {k: v for k, v in read.items() if v["drives"]}
    specific = [v for v in driving.values() if v["away_specific"]]
    if specific:
        if any(v["random_specific"] for v in specific):
            return "C"
        return "C, not shown apart from a random push of the same size"
    if driving:
        text = "B, the drive not shown apart from the away push"
    elif "third0" not in read:
        text = "B, from a later third: earlier layers may have read the gap"
    else:
        text = "B"
    sized = pos["at_replacement_size"] if pos else {}
    small = [k for k in read if not sized.get(k, {}).get("passes", False)]
    if small:
        text += (", and the control at the replacement's own size fails in " + ", ".join(small)
                 + ": the replacement may be too small to register")  # fmt: skip
    return text


def report(name: str) -> int:
    d = run.DATA / name
    meta = run._meta(d)
    pred = json.loads((d / "predict.json").read_text(encoding="utf-8"))
    p0 = phase0(meta, d, pred["cued"]["equivalence_bound"]["bound"])
    rec: dict[str, Any] = {"model": name, "protocol": "prereg/lm_existence.md",
                           "decision": "D-395", "label": "rehearsal, exploratory, no tag",
                           "phase0": p0, "forms": {}}  # fmt: skip
    for form in run.FORMS:
        rep = replacement(meta, d, form, pred[form])
        pos = positive(meta, d, form, rep["thirds_tested"])
        rec["forms"][form] = {"predict": pred[form], "replacement": rep,
                              "positive_control": pos,
                              "outcome": outcome(form, p0, pred[form], rep, pos)}  # fmt: skip
    clocks = ("collect_seconds", "fitproj_seconds", "replace_seconds", "control_seconds")
    rec["clock_seconds"] = {k: meta.get(k) for k in clocks}
    rec["clock_seconds"]["predict"] = pred.get("seconds")
    rec["state_max_abs"] = {f: max(meta.get(f"{f}_state_max_abs", [0.0])) for f in run.FORMS}
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / f"rehearsal_{name}.json.gz", "wt", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, indent=1, default=float) + "\n")
    print(json.dumps({f: rec["forms"][f]["outcome"] for f in run.FORMS}), flush=True)
    return 0


def check(name: str, mode: str) -> int:
    """The planted check through a refitted axis, reading no outcome. ``mode`` "scaled", D-404
    item 2: the cued states scaled dimension by dimension. "fallback", D-405 item 3: the raw cued
    states with each layer's dimensions of spread above ten times its median projected out. The
    power curve's plants are made again at the same draws, with the bar, each layer's ten largest
    dimensions by spread and their share of the total variance, and in the fallback the
    dimensions removed."""
    t0 = time.time()
    d = run.DATA / name
    meta = run._meta(d)
    form = "cued"
    lab = run.labels(meta, form)
    raw = np.load(d / f"{form}_states.npy", mmap_mode="r")
    extra: dict[str, Any] = {}
    if mode == "scaled":
        states, _, spread = ex.scale_states(raw, lab["fit"])
        gs = _grams(states, lab["fit"])
        kw: dict[str, Any] = {"spread": spread}
    else:
        kept, keep, spread = ex.drop_wide(raw, lab["fit"])
        gs = _grams(kept, lab["fit"])
        del kept
        states = np.asarray(raw)
        kw = {"keep": keep}
        extra = {"ratio": ex.WIDE_RATIO, "width": int(keep.shape[1]),
                 "removed_by_layer": [int((~k).sum()) for k in keep],
                 "removed_dims": [[int(i) for i in np.flatnonzero(~k)] for k in keep]}  # fmt: skip
    key = run.FORMS.index(form)
    curve = []
    for dp in BOUND_DPRIMES:
        curve.append(_sensitivity(states, lab, gs, key, dp, **kw))
        print(name, "d'", dp, [c["found"] for c in curve[-1]], round(time.time() - t0), "s",
              flush=True)  # fmt: skip
    by_third = [c["found"] >= CHECK_BAR for c in curve[-1]]
    rec = {"decision": "D-404 item 2" if mode == "scaled" else "D-405 item 3", "model": name,
           "mode": mode, "form": form,
           "episodes": len(lab["y"]), "fitting_episodes": int(lab["fit"].sum()),
           "bar": {"dprime": BOUND_DPRIMES[-1], "found_at_least": CHECK_BAR, "plants": PLANTS},
           "passes_by_third": by_third, "passes": all(by_third), "power_curve": curve,
           "equivalence_bound": _bound(curve), "largest_spreads": ex.largest_spreads(spread),
           **extra, "seconds": round(time.time() - t0, 1)}  # fmt: skip
    text = json.dumps(rec, indent=1, default=float) + "\n"
    (d / f"{mode}_check.json").write_text(text, encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{mode}_check_{name}.json").write_text(text, encoding="utf-8")
    print(name, "passes" if rec["passes"] else "fails", by_third, flush=True)
    return 0


#: D-412 item 2's three directions, each read at the bar's separation on the scaled states.
DIRECTIONS = ("now", "pooled", "pc50")


def diagnose(name: str) -> int:
    """D-412 item 2: the planted check at the largest separation, 1.0, on the scaled cued states,
    through each of the three directions, the same plants at the same draws as the scaled check, so
    the first direction gives the scaled check's last row again. Reads cached states only."""
    t0 = time.time()
    d = run.DATA / name
    lab = run.labels(run._meta(d), "cued")
    raw = np.load(d / "cued_states.npy", mmap_mode="r")
    states, _, spread = ex.scale_states(raw, lab["fit"])
    gs = _grams(states, lab["fit"])
    key, dp = run.FORMS.index("cued"), BOUND_DPRIMES[-1]
    rows = {}
    for direction in DIRECTIONS:
        rows[direction] = _sensitivity(states, lab, gs, key, dp, spread=spread,
                                       direction=direction)  # fmt: skip
        print(name, direction, [c["found"] for c in rows[direction]], round(time.time() - t0),
              "s", flush=True)  # fmt: skip
    meets = {k: all(c["found"] >= CHECK_BAR for c in v) for k, v in rows.items()}
    rec = {"decision": "D-412 item 2", "model": name, "form": "cued", "states": "scaled",
           "episodes": len(lab["y"]), "fitting_episodes": int(lab["fit"].sum()),
           "top_pcs": ex.TOP_PCS, "dprime": dp, "bar": CHECK_BAR, "plants": PLANTS,
           "found": rows, "meets_in_every_third": meets,
           "seconds": round(time.time() - t0, 1)}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1, default=float) + "\n"
    (OUT / f"diagnosis_{name}.json").write_text(text, encoding="utf-8")
    print(name, meets, flush=True)
    return 0


#: D-413 item 2: the separations at which the best direction's planted check is run again.
BOUND_SEPARATIONS = (2.0, 4.0, 8.0, 16.0)


def best_direction(found: dict[str, list[dict[str, Any]]]) -> str:
    """D-413 item 2's best direction from the diagnosis at 1.0: the most plants found in its worst
    third, then the most in all thirds, then the first in DIRECTIONS' order."""

    def key(d: str) -> tuple[int, int, int]:
        counts = [c["found"] for c in found[d]]
        return min(counts), sum(counts), -DIRECTIONS.index(d)

    return max(found, key=key)


def _curve_bound(curve: list[list[dict[str, Any]]]) -> dict[str, Any]:
    """The smallest separation whose plants are found in at least CHECK_BAR of PLANTS in every
    third, with the largest separation below it that misses, None where none reaches it."""
    hit = [all(c["found"] >= CHECK_BAR for c in row) for row in curve]
    i = next((k for k, h in enumerate(hit) if h), None)
    if i is None:
        return {"bound": None, "above": curve[-1][0]["dprime"], "at_bound": None}
    below = curve[i - 1][0]["dprime"] if i > 0 else None
    return {"bound": curve[i][0]["dprime"], "largest_below_that_misses": below,
            "at_bound": curve[i]}  # fmt: skip


def bound(name: str) -> int:
    """D-413 item 2: the planted check at 2, 4, 8 and 16 through the direction that did best in
    D-412's diagnosis, on the scaled cued states, with the 1.0 row from the diagnosis, and the
    smallest separation found at the bar in every third, the model's equivalence bound. Beside
    it, the same curve for the rehearsal's own reading, the direction used now on the raw states,
    from 1.0, which the rehearsal's prediction used. Same plants at the same draws throughout."""
    t0 = time.time()
    d = run.DATA / name
    lab = run.labels(run._meta(d), "cued")
    diag = json.loads((OUT / f"diagnosis_{name}.json").read_text(encoding="utf-8"))
    best = best_direction(diag["found"])
    raw = np.load(d / "cued_states.npy", mmap_mode="r")
    key = run.FORMS.index("cued")
    states, _, spread = ex.scale_states(raw, lab["fit"])
    gs = _grams(states, lab["fit"])
    curve = [diag["found"][best]]
    for sep in BOUND_SEPARATIONS:
        curve.append(_sensitivity(states, lab, gs, key, sep, spread=spread, direction=best))
        print(name, best, sep, [c["found"] for c in curve[-1]], round(time.time() - t0), "s",
              flush=True)  # fmt: skip
    del states, gs
    raw_states = np.asarray(raw)
    raw_gs = _grams(raw_states, lab["fit"])
    reh = []
    for sep in (BOUND_DPRIMES[-1], *BOUND_SEPARATIONS):
        reh.append(_sensitivity(raw_states, lab, raw_gs, key, sep))
        print(name, "rehearsal", sep, [c["found"] for c in reh[-1]], round(time.time() - t0), "s",
              flush=True)  # fmt: skip
    rec: dict[str, Any] = {
        "decision": "D-413 item 2", "model": name, "form": "cued", "bar": CHECK_BAR,
        "plants": PLANTS, "best_direction": best,
        "best": {"states": "scaled", "direction": best, "curve": curve, **_curve_bound(curve)},
        "rehearsal": {"states": "raw", "direction": "now", "curve": reh, **_curve_bound(reh)},
        "seconds": round(time.time() - t0, 1),
    }  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    text = json.dumps(rec, indent=1, default=float) + "\n"
    (OUT / f"bound_{name}.json").write_text(text, encoding="utf-8")
    print(name, "bound", rec["best"]["bound"], "rehearsal bound", rec["rehearsal"]["bound"],
          flush=True)  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] == "bound" and argv[2] in run.MODELS:
        return bound(argv[2])
    if len(argv) == 3 and argv[1] == "diagnose" and argv[2] in run.MODELS:
        return diagnose(argv[2])
    if len(argv) == 3 and argv[1] in ("scaled-check", "fallback-check") and argv[2] in run.MODELS:
        return check(argv[2], argv[1].removesuffix("-check"))
    if len(argv) == 3 and argv[1] in ("predict", "report") and argv[2] in run.MODELS:
        return (predict if argv[1] == "predict" else report)(argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
