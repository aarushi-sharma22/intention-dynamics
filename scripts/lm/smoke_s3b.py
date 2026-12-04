"""S3b, the cue withdrawn from the readout alone (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-300), on
the gate's instrument and S3's collection settings, a pilot reading whose intervals are set by the
10 development pairs.

The episodes are S2's at a gap of 256, regenerated from their seed and checked against S2's record,
the control twins with them. Four conditions, each a separate forward pass of every episode:

- cue_goans: the go line, the chat template's closing and the answer may not attend to the cue, so
  every position of the gap still can;
- cue_ans: the answer position alone may not attend to the cue;
- filler_goans and filler_ans: the same positions blocked instead from the cue-length span of filler
  starting at the cue's end, the span S3's filler mask blocked at k of 0, the control for removing
  that much context without the cue.

Every blocked position comes after the gap, so the gap's states are S2's: each pass checks its gap
bands against S2's saved states. Each pass keeps the band means in every layer in half precision and
the readout's logit difference. The reading calibrates the decoder-free measure on each condition's
go-line and answer cells with 400 draws of random labels and no plant before any real label is read,
at 1,000 when the upper end falls between 9% and 11% (D-300), then reports behaviour and, at the go
line and the answer, the trace as a fraction of a template change, its family-wise significance and
the mean twin difference as a share of S2's.

    uv run python scripts/lm/smoke_s3b.py collect MODEL
    uv run python scripts/lm/smoke_s3b.py read MODEL
    uv run python scripts/lm/smoke_s3b.py combine          # reports/lm/smoke/s3b_256.json
"""

from __future__ import annotations

import gc
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_gate2 as g2
import smoke_s3 as s3
import smoke_twins as tw

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
GAP = 256
S2_SEED = 20261208
SEED = 20261213
CONDS = ("cue_goans", "cue_ans", "filler_goans", "filler_ans")
READOUT = ("go, last token", "answer")
DRAWS = 400
MODELS = ("qwen2.5-3b", "gemma-2-2b")


def cdir(name: str) -> Path:
    return tw.DATA / f"s3b_{name}_{GAP}"


def queries_and_keys(ep: task.Episode, cond: str) -> tuple[np.ndarray, tuple[int, int]]:
    """The blocked query positions and the key span for one condition."""
    mask, where = cond.split("_")
    queries = np.arange(ep.go[0], len(ep.ids)) if where == "goans" else np.array([ep.answer])
    if mask == "cue":
        return queries, ep.cue
    span = ep.cue[1] - ep.cue[0]
    return queries, (ep.cue[1], ep.cue[1] + span)


def collect(name: str) -> int:
    t0 = time.time()
    dev, corpus = holdout.development(), fillers.load_corpus()
    m = models.load(name)
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    rng = np.random.default_rng([S2_SEED, GAP, sum(map(ord, name))])
    eps, halves, controls = tw.build(m.tokenizer, frm, dev, corpus, rng, GAP)
    _, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    same = (["/".join(e.pair) for e in eps] == s2meta["pairs"]
            and [e.template for e in eps] == s2meta["templates"]
            and [list(e.order) for e in eps] == s2meta["orders"]
            and [e.chosen for e in eps] == s2meta["chosen"] and halves == s2meta["halves"]
            and sorted(controls) == s2meta["control_rows"])  # fmt: skip
    assert same, "the regenerated episodes are S2's"
    rows = sorted(controls)
    run = eps + [controls[r] for r in rows]
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    before = [b for b, n in enumerate(names) if n not in READOUT]
    n_layers, width = instrument.n_layers(m), m.config.hidden_size
    layers = tuple(range(n_layers))
    dtype, device = next(m.parameters()).dtype, instrument.device_of(m)
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    out = {c: np.lib.format.open_memmap(d / f"{c}.npy", mode=mode, dtype=np.float16,
                                        shape=(len(run), len(names), n_layers, width))
           for c in CONDS}  # fmt: skip
    diffs = np.lib.format.open_memmap(d / "diffs.npy", mode=mode, dtype=np.float64,
                                      shape=(len(CONDS), len(run)))  # fmt: skip
    state = json.loads(prog.read_text(encoding="utf-8")) if resume else {"done": 0, "worst": 0.0}
    worst = float(state["worst"])
    s2 = np.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    s2_eps, s2_ctrl = s2["bands"], s2["control_bands"]
    for e in range(int(state["done"]), len(run)):
        ep = run[e]
        bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
        pos = np.concatenate(list(bd.values()))
        ref = (s2_eps[e] if e < len(eps) else s2_ctrl[e - len(eps)]).astype(float)
        causal = instrument.causal_mask(len(ep.ids), dtype, device)
        for c, cond in enumerate(CONDS):
            q, keys = queries_and_keys(ep, cond)
            logits, st = instrument.forward(m, ep, mask=instrument.blocked(causal, q, keys),
                                            save=(pos, layers))  # fmt: skip
            got = np.stack([s3._means(s, bd, names) for s in st], axis=1)
            out[cond][e] = got
            diffs[c, e] = instrument.readout(logits, frm, ep).diff
            # every blocked position is after the gap, so the gap's states are S2's
            worst = max(worst, float(np.abs(got[before].astype(float) - ref[before]).max()))
        if e % 10 == 9 or e == len(run) - 1:
            for arr in (*out.values(), diffs):
                arr.flush()
            prog.write_text(json.dumps({"done": e + 1, "worst": worst}) + "\n", encoding="utf-8")
        if e % 50 == 0:
            print(name, e, "of", len(run), round(time.time() - t0), "s", flush=True)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "s2_seed": S2_SEED, "bands": names,
            "conditions": list(CONDS), "episodes": len(eps), "control_rows": rows,
            "gap_bands_match_s2_max_abs": worst,
            "diffs": {c: diffs[k].tolist() for k, c in enumerate(CONDS)},
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def calibrate(raw: list[np.ndarray], groups: list[str], n_eps: int, signs: np.ndarray,
              draws: int) -> dict[str, Any]:  # fmt: skip
    """The decoder-free measure's family-wise false alarms over ``draws`` draws of random labels
    and no plant, under D-298's rule as D-300 amends it: an upper end between 9% and 11% sends the
    null to 1,000 draws, and the larger run decides."""

    def hit(draw: int) -> bool:
        lab = g2.synthetic(n_eps, np.random.default_rng([SEED, 100, draw]))
        s = np.sign(lab[0::2] - lab[1::2]).astype(float)
        obs, null = zip(*(decode.mean_difference(r * s[:, None], groups, signs) for r in raw),
                        strict=True)  # fmt: skip
        return bool((decode.standardised_family_p(np.array(obs), np.array(null))[1] < 0.05).any())

    return decode.calibrate_banded(hit, draws)


def read(name: str) -> int:
    t0 = time.time()
    d = cdir(name)
    cmeta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    _, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    s3meta = json.loads((s3.cdir(name) / "meta.json").read_text(encoding="utf-8"))
    s2 = json.loads((OUT / f"s2r_{GAP}.json").read_text(encoding="utf-8"))
    s2c = {(c["band"], c["layer"]): c for c in s2["models"][name]["cells"]}
    n_eps = cmeta["episodes"]
    word, _ = tw.labels_of(s2meta)
    groups = s2meta["pairs"][0::2]
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    names = cmeta["bands"]
    which = [names.index(b) for b in READOUT]
    un = np.array(s3meta["unmasked_diffs"][:n_eps])  # S2's behaviour, reproduced in S3
    effect = float(np.mean(un[0::2] + un[1::2]) / 2)
    rec: dict[str, Any] = {"model": name, "unmasked_accuracy": float(np.mean(un > 0)),
                           "unmasked_effect": effect,
                           "gap_bands_match_s2_max_abs": cmeta["gap_bands_match_s2_max_abs"],
                           "conditions": {}}  # fmt: skip
    for cond in CONDS:
        bands = np.asarray(np.load(d / f"{cond}.npy", mmap_mode="r"))
        n_l = bands.shape[2]
        raw = [decode.oriented(bands[:n_eps, b, i].astype(np.float64), np.resize([1, -1], n_eps))
               for b in which for i in range(n_l)]  # fmt: skip
        out: dict[str, Any] = {"free_calibration": calibrate(raw, groups, n_eps, signs, DRAWS)}
        dd = np.array(cmeta["diffs"][cond][:n_eps])
        out["behaviour"] = {
            "accuracy": float(np.mean(dd > 0)),
            "accuracy_interval": decode.family_interval((dd > 0).astype(float), s2meta["pairs"],
                                                        np.random.default_rng([SEED, 5])),
            "effect_share": float(np.mean(dd[0::2] + dd[1::2]) / 2 / effect),
        }  # fmt: skip
        if out["free_calibration"]["passes"]:
            cells, tobs, tnull = [], [], []
            for b in which:
                for i in range(n_l):
                    x = bands[:n_eps, b, i].astype(np.float64)
                    t, tn = decode.mean_difference(decode.oriented(x, word), groups, signs)
                    ratio = tw.control_ratio(x, bands[n_eps:, b, i].astype(np.float64), s2meta,
                                             np.random.default_rng([SEED, b, i]))  # fmt: skip
                    tobs.append(t)
                    tnull.append(tn)
                    ref = s2c[(names[b], i)]["mean_difference"]
                    cells.append({"band": names[b], "layer": i, "ratio_to_control": ratio,
                                  "mean_difference": t,
                                  "share_of_s2_mean_difference": float(t / ref)})  # fmt: skip
            _, pf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
            for cell, p in zip(cells, pf, strict=True):
                cell["mean_difference_p_family"] = float(p)
            out["cells"] = cells
        rec["conditions"][cond] = out
        print(name, cond, "free cal", out["free_calibration"]["false_alarms"], "accuracy",
              round(out["behaviour"]["accuracy"], 3), "effect share",
              round(out["behaviour"]["effect_share"], 3), flush=True)  # fmt: skip
        del bands
        gc.collect()
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s3b_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                                encoding="utf-8")  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-295", "D-296", "D-298", "D-299", "D-300"],
        "label": "a pilot reading on 2 to 3B models with an arbitrary choice, its intervals set by "
                 "the 10 development pairs",
        "gap": GAP, "conditions": list(CONDS), "seed": SEED, "draws": DRAWS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        p = OUT / f"s3b_{GAP}_{name}.json"
        rec["models"][name] = json.loads(p.read_text(encoding="utf-8"))
        p.unlink()
    (OUT / f"s3b_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                         encoding="utf-8")  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] in ("collect", "read"):
        return (collect if argv[1] == "collect" else read)(argv[2])
    if argv[1:] == ["combine"]:
        return combine()
    print("collect MODEL, read MODEL or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
