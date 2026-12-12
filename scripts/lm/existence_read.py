"""The existence test's reading (`prereg/lm_existence.md`, D-395), from the arrays
`existence.py` writes.

    uv run python scripts/lm/existence_read.py predict MODEL   # before the replacement
    uv run python scripts/lm/existence_read.py report MODEL    # after the replacement and control
"""

from __future__ import annotations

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


def _rng(*key: int) -> np.random.Generator:
    return np.random.default_rng([SEED, *key])


def _grams(states: np.ndarray, fit: np.ndarray) -> list[ex.Grams]:
    return [ex.grams(states[fit, layer].astype(np.float64), states[~fit, layer].astype(np.float64))
            for layer in range(states.shape[1])]  # fmt: skip


def _random_axis_reading(states: np.ndarray, lab: dict[str, np.ndarray],
                         rng: np.random.Generator) -> np.ndarray:  # fmt: skip
    """The negative control: a random unit axis in each layer, scaled and centred as the fitted
    axis is, averaged over each third (thirds x measuring episodes)."""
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


def predict_form(states: np.ndarray, lab: dict[str, np.ndarray], key: int) -> dict[str, Any]:
    f = lab["fit"]
    gs = _grams(states, f)
    args = (lab["y"][f], lab["y"][~f], lab["cells"][f], lab["cells"][~f], lab["strata"][f],
            lab["strata"][~f])  # fmt: skip
    out = ex.predict(gs, *args, _rng(key, 1), DRAWS)
    parts = out["thirds"]
    # the interval of each third's observed share over pairs
    w = ex.weights(lab["y"][f], lab["cells"][f])
    reads = ex.third_readings(gs, w, lab["y"][f], lab["cells"][f], lab["cells"][~f], parts)[:, :, 0]
    ym = lab["y"][~f]
    hits = np.where(reads * ym > 0, 1.0, np.where(reads == 0, 0.5, 0.0)) - 0.5
    out["interval"] = [ex.pair_interval(h, lab["pairs"][~f], _rng(key, 2)) for h in hits]
    # negative controls: a random axis, and one axis fitted on shuffled answers
    rnd = _random_axis_reading(states, lab, _rng(key, 3))
    out["random_axis"] = [float(np.mean(np.where(r * ym > 0, 1.0, np.where(r == 0, 0.5, 0.0))))
                          - 0.5 for r in rnd]  # fmt: skip
    ys = ex.shuffle_within(lab["y"][f], lab["strata"][f], _rng(key, 4), 1)[:, 0]
    ws = ex.weights(ys, lab["cells"][f])
    rs = ex.third_readings(gs, ws, ys, lab["cells"][f], lab["cells"][~f], parts)[:, :, 0]
    out["shuffled_label_axis"] = [float(ex.accuracy(r, ym)) for r in rs]
    worst = max(*out["random_axis"], *out["shuffled_label_axis"])
    out["controls_pass"] = bool(worst <= out["threshold"])

    # D-298 with D-300's band: random answers as the truth, the same 400-draw null each time
    def hit(draw: int) -> bool:
        r = _rng(key, 5, draw)
        yf = np.where(r.random(int(f.sum())) < 0.5, 1.0, -1.0)
        ym_r = np.where(r.random(int((~f).sum())) < 0.5, 1.0, -1.0)
        got = ex.predict(gs, yf, ym_r, lab["cells"][f], lab["cells"][~f], lab["strata"][f],
                         lab["strata"][~f], r, DRAWS)  # fmt: skip
        return any(got["predicts"])

    out["calibration"] = decode.calibrate_banded(hit, DRAWS)
    out["fit_answers"] = {
        "first": int((lab["y"][f] > 0).sum()),
        "second": int((lab["y"][f] < 0).sum()),
    }
    return out


def predict(name: str) -> int:
    t0 = time.time()
    d = run.DATA / name
    meta = run._meta(d)
    rec: dict[str, Any] = {}
    for k, form in enumerate(run.FORMS):
        states = np.load(d / f"{form}_states.npy", mmap_mode="r")
        rec[form] = predict_form(np.asarray(states), run.labels(meta, form), k)
        print(name, form, rec[form]["observed"], round(rec[form]["threshold"], 4),
              rec[form]["calibration"]["false_alarms"], flush=True)  # fmt: skip
    rec["seconds"] = round(time.time() - t0, 1)
    (d / "predict.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                    encoding="utf-8")  # fmt: skip
    return 0


# --- the report ------------------------------------------------------------------------------


def _share(x: np.ndarray, pairs: np.ndarray, key: tuple[int, ...]) -> dict[str, Any]:
    return {"value": ex.pair_mean(x, pairs), "interval": ex.pair_interval(x, pairs, _rng(*key))}


def phase0(meta: dict[str, Any], d: Path) -> dict[str, Any]:
    out: dict[str, Any] = {}
    tb = meta["cued_table"]
    diffs, top = np.load(d / "cued_diffs.npy"), np.load(d / "cued_top.npy")
    first = np.asarray(tb["chosen_first"])
    pairs = np.asarray(tb["pair"])
    for c, cond in enumerate(meta["cued_conditions"]):
        correct = ((diffs[c] > 0) == first).astype(float)
        out[f"cued_{cond}_accuracy"] = _share(correct, pairs, (20, c))
        out[f"cued_{cond}_top_in_pair"] = float(top[c].mean())
    lo, hi = out["cued_blocked_accuracy"]["interval"]
    out["cued_blocked_at_chance"] = bool(lo <= 0.5 <= hi)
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
    for _ in range(DRAWS):
        perm = ans.copy()
        for o in (True, False):
            sel = np.flatnonzero(order_first == o)
            perm[sel] = ans[rng.permutation(sel)]
        null += majority(perm)
    null /= DRAWS
    out["silent_consistency"] = _share(obs - null, pairs, (22,))
    named_first = (ans == order_first).astype(float)
    out["silent_named_first"] = _share(named_first, pairs, (23,))
    out["silent_top_in_pair"] = float(st.mean())
    return out


def replacement(meta: dict[str, Any], d: Path, form: str, pred: dict[str, Any]) -> dict[str, Any]:
    lab = run.labels(meta, form)
    meas = ~lab["fit"]
    base = np.load(d / f"{form}_diffs.npy")[1 if form == "cued" else 0][meas]
    pairs = lab["pairs"][meas]
    out: dict[str, Any] = {}
    for t, ok in enumerate(pred["predicts"]):
        p = d / f"{form}_replace_third{t}.npy"
        if not ok or not p.exists():
            continue
        r = np.load(p)
        keep = ~np.isnan(r).any(0)
        changed = [(np.sign(r[c]) != np.sign(base)).astype(float) for c in range(3)]
        fitted, shuffled, random = (x[keep] for x in changed)
        pk = pairs[keep]
        out[f"third{t}"] = {
            "episodes": int(keep.sum()), "dropped_one_answer_cells": int((~keep).sum()),
            "fitted_changed": _share(fitted, pk, (30, t)),
            "shuffled_changed": _share(shuffled, pk, (31, t)),
            "random_matched_changed": _share(random, pk, (32, t)),
            "drive": _share(fitted - shuffled, pk, (33, t)),
            "random_less_shuffled": _share(random - shuffled, pk, (34, t)),
        }  # fmt: skip
        out[f"third{t}"]["drives"] = bool(out[f"third{t}"]["drive"]["interval"][0] > 0)
    return out


def positive(meta: dict[str, Any], d: Path, form: str) -> dict[str, Any] | None:
    p = d / f"{form}_control.npy"
    if not p.exists():
        return None
    lab = run.labels(meta, form)
    meas = ~lab["fit"]
    base = np.load(d / f"{form}_diffs.npy")[1 if form == "cued" else 0][meas]
    r = np.load(p)
    moved = [(np.sign(r[c]) != np.sign(base)).astype(float) for c in range(2)]
    pairs = lab["pairs"][meas]
    res: dict[str, Any] = {"planted_moved": _share(moved[0], pairs, (40,)),
                           "random_moved": _share(moved[1], pairs, (41,)),
                           "planted_less_random": _share(moved[0] - moved[1], pairs, (42,)),
                           "size": meta.get(f"{form}_control_size")}  # fmt: skip
    res["passes"] = bool(res["planted_less_random"]["interval"][0] > 0)
    return res


def outcome(form: str, p0: dict[str, Any], pred: dict[str, Any], rep: dict[str, Any],
            pos: dict[str, Any] | None) -> str:  # fmt: skip
    if form == "cued" and p0["cued_blocked_at_chance"]:
        return "A, recorded by phase 0: cue-blocked accuracy at chance"
    if not any(pred["predicts"]):
        return "A"
    if pos is None or not pos["passes"]:
        return "a state predicts, its drive not measurable: the positive control fails"
    return "C" if any(v.get("drives") for v in rep.values()) else "B"


def report(name: str) -> int:
    d = run.DATA / name
    meta = run._meta(d)
    pred = json.loads((d / "predict.json").read_text(encoding="utf-8"))
    p0 = phase0(meta, d)
    rec: dict[str, Any] = {"model": name, "protocol": "prereg/lm_existence.md",
                           "decision": "D-395", "label": "rehearsal, exploratory, no tag",
                           "phase0": p0, "forms": {}}  # fmt: skip
    for form in run.FORMS:
        rep = replacement(meta, d, form, pred[form])
        pos = positive(meta, d, form)
        rec["forms"][form] = {"predict": pred[form], "replacement": rep,
                              "positive_control": pos,
                              "outcome": outcome(form, p0, pred[form], rep, pos)}  # fmt: skip
    clocks = ("collect_seconds", "fitproj_seconds", "replace_seconds", "control_seconds")
    rec["clock_seconds"] = {k: meta.get(k) for k in clocks}
    rec["gap_match_max_abs"] = meta.get("cued_gap_match_max_abs")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"rehearsal_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                                encoding="utf-8")  # fmt: skip
    print(json.dumps({f: rec["forms"][f]["outcome"] for f in run.FORMS}), flush=True)
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] in ("predict", "report") and argv[2] in run.MODELS:
        return (predict if argv[1] == "predict" else report)(argv[2])
    print(__doc__, flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
