"""S3, cue withdrawn (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-298, D-299), on the gate's
instrument,
a pilot reading whose intervals are set by the 10 development pairs.

The episodes are S2's at a gap of 256, regenerated from their seed and checked against S2's record,
so every masked value sits beside S2's unmasked value for the same episode. For each k of 0, 1, 2,
4, 8, 16 and 64, two masks, each a separate forward pass of every episode and control twin:

- cue: every position from the cue's end plus k on may not attend to the cue;
- filler: the cue-length span of filler starting at the cue's end plus k is blocked from every
  position after it, the control for withdrawing that much context without the cue.

Each pass keeps the band means in every layer, in half precision, written to disk as it goes, and
the readout's logit difference. The reading then calibrates its nulls on these arrays with 400 draws
of random labels and no plant, before any real label is read: the decoder-free measure on every
condition and the decoder on three, the cue mask at k of 0 and 64 and the filler mask at 0. At each
k it reports behaviour, and at the bands wholly after the withdrawn point, the go line and the
answer, the trace as a fraction of a template change and the decoder's d prime, beside S2's.

    uv run python scripts/lm/smoke_s3.py collect MODEL      # the masked passes
    uv run python scripts/lm/smoke_s3.py read MODEL [COND ...]  # calibration, then the real labels
    uv run python scripts/lm/smoke_s3.py combine            # reports/lm/smoke/s3_256.json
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
import smoke_gate3 as g3
import smoke_s2_read as s2r
import smoke_twins as tw

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
GAP = 256
S2_SEED = 20261208
SEED = 20261211
KS = (0, 1, 2, 4, 8, 16, 64)
MASKS = ("cue", "filler")
DECODER_CALIBRATED = (("cue", 0), ("cue", 64), ("filler", 0))
DRAWS = 400
MODELS = ("qwen2.5-3b", "gemma-2-2b")
BAND_NOTE = (
    "upper end between 9% and 11%, reported as read: D-300's recalibration rule came in after it"
)


def cdir(name: str) -> Path:
    return tw.DATA / f"s3_{name}_{GAP}"


def queries_and_keys(ep: task.Episode, mask: str, k: int) -> tuple[np.ndarray, tuple[int, int]]:
    """The blocked query positions and the key span for one condition."""
    start = ep.cue[1] + k
    if mask == "cue":
        return np.arange(start, len(ep.ids)), ep.cue
    span = ep.cue[1] - ep.cue[0]
    return np.arange(start + span, len(ep.ids)), (start, start + span)


def collect(name: str) -> int:  # noqa: PLR0915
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
    longest_cue = max(e.cue[1] - e.cue[0] for e in run)
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    n_layers, width = instrument.n_layers(m), m.config.hidden_size
    layers = tuple(range(n_layers))
    dtype, device = next(m.parameters()).dtype, instrument.device_of(m)
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    # resumable: the arrays, the readouts and the progress are kept on disk as the passes go, so a
    # sleep or a restart costs only the episodes since the last save
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    out = {(mk, k): np.lib.format.open_memmap(d / f"{mk}_{k}.npy", mode=mode, dtype=np.float16,
                                              shape=(len(run), len(names), n_layers, width))
           for mk in MASKS for k in KS}  # fmt: skip
    conds = [(mk, k) for mk in MASKS for k in KS]
    diffs = np.lib.format.open_memmap(d / "diffs.npy", mode=mode, dtype=np.float64,
                                      shape=(len(conds), len(run)))  # fmt: skip
    plain = np.lib.format.open_memmap(
        d / "plain.npy", mode=mode, dtype=np.float64, shape=(len(run),)
    )
    state = json.loads(prog.read_text(encoding="utf-8")) if resume else {"done": 0, "worst": 0.0}
    worst = float(state["worst"])
    s2 = np.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    s2_eps, s2_ctrl = s2["bands"], s2["control_bands"]
    for e in range(int(state["done"]), len(run)):
        ep = run[e]
        bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
        pos = np.concatenate(list(bd.values()))
        # the unmasked pass: S2's behaviour for these episodes, and S2's states reproduced
        logits, st = instrument.forward(m, ep, save=(pos, layers))
        plain[e] = instrument.readout(logits, frm, ep).diff
        got = np.stack([_means(x, bd, names) for x in st], axis=1).astype(float)
        ref = s2_eps[e] if e < len(eps) else s2_ctrl[e - len(eps)]
        worst = max(worst, float(np.abs(got - ref.astype(float)).max()))
        causal = instrument.causal_mask(len(ep.ids), dtype, device)
        for c, (mk, k) in enumerate(conds):
            q, keys = queries_and_keys(ep, mk, k)
            logits, st = instrument.forward(m, ep, mask=instrument.blocked(causal, q, keys),
                                            save=(pos, layers))  # fmt: skip
            out[(mk, k)][e] = np.stack([_means(s, bd, names) for s in st], axis=1)
            diffs[c, e] = instrument.readout(logits, frm, ep).diff
        if e % 10 == 9 or e == len(run) - 1:
            for arr in (*out.values(), diffs, plain):
                arr.flush()
            prog.write_text(json.dumps({"done": e + 1, "worst": worst}) + "\n", encoding="utf-8")
        if e % 50 == 0:
            print(name, e, "of", len(run), round(time.time() - t0), "s", flush=True)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "s2_seed": S2_SEED, "bands": names, "ks": list(KS),
            "masks": list(MASKS), "episodes": len(eps), "control_rows": rows,
            "longest_cue": longest_cue,
            "s2_states_reproduced_max_abs": worst, "unmasked_diffs": np.asarray(plain).tolist(),
            "diffs": {f"{mk}_{k}": diffs[c].tolist() for c, (mk, k) in enumerate(conds)},
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def _means(state: torch.Tensor, bd: dict[str, np.ndarray], names: list[str]) -> np.ndarray:
    x = state.float()
    out = np.zeros((len(names), x.shape[-1]), dtype=np.float16)
    k = 0
    for b, n in enumerate(names):
        size = bd[n].size
        out[b] = x[k : k + size].mean(0).cpu().numpy().astype(np.float16)
        k += size
    return out


def calibrate_free(bands: np.ndarray, meta: dict[str, Any], signs: np.ndarray) -> dict[str, Any]:
    n_eps = meta["n_eps"]
    raw = [decode.oriented(bands[:n_eps, b, i].astype(np.float64), np.resize([1, -1], n_eps))
           for b in range(bands.shape[1]) for i in range(bands.shape[2])]  # fmt: skip
    groups = meta["pairs"][0::2]
    hits = 0
    for draw in range(DRAWS):
        lab = g2.synthetic(n_eps, np.random.default_rng([SEED, 100, draw]))
        s = np.sign(lab[0::2] - lab[1::2]).astype(float)
        obs, null = [], []
        for d in raw:
            t, tn = decode.mean_difference(d * s[:, None], groups, signs)
            obs.append(t)
            null.append(tn)
        hits += bool((decode.standardised_family_p(np.array(obs), np.array(null))[1] < 0.05).any())
    return decode.calibration_verdict(hits, DRAWS)


def read(name: str, only: list[str] | None = None) -> int:  # noqa: PLR0915
    t0 = time.time()
    d = cdir(name)
    cmeta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    _, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    n_eps = cmeta["episodes"]
    est = json.loads((OUT / "gate3.json").read_text(encoding="utf-8"))["estimator"]
    meta = {**s2meta, "n_eps": n_eps}
    split = tw.split_of(s2meta, s2r.SEED)  # S2's reading split (D-300)
    word, _ = tw.labels_of(s2meta)
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    names = cmeta["bands"]
    span = int(cmeta["longest_cue"])
    unmasked = np.array(cmeta["unmasked_diffs"][:n_eps])
    rec: dict[str, Any] = {"model": name, "estimator": est, "conditions": {},
                           "unmasked_accuracy": float(np.mean(unmasked > 0))}  # fmt: skip
    for mk in MASKS:
        for k in KS:
            if only and f"{mk}_{k}" not in only:
                continue
            arr = np.load(d / f"{mk}_{k}.npy", mmap_mode="r")
            bands = np.asarray(arr)
            cond: dict[str, Any] = {"free_calibration": calibrate_free(bands, meta, signs)}
            x = bands[:n_eps].reshape(n_eps, -1, bands.shape[-1])
            if (mk, k) in DECODER_CALIBRATED:
                cells = g3.Cells(x, s2meta, split, est, np.random.default_rng([SEED, 9]))
                g3.DRAWS = DRAWS
                raw = g3.calibrate(cells, n_eps, signs)
                cond["decoder_calibration"] = {
                    kk: decode.calibration_verdict(v["false_alarms"], v["draws"])
                    for kk, v in raw.items()
                }  # fmt: skip
                del cells
                gc.collect()
            diffs = np.array(cmeta["diffs"][f"{mk}_{k}"][:n_eps])
            cond["behaviour"] = {"accuracy": float(np.mean(diffs > 0)),
                                 "accuracy_interval": decode.family_interval(
                                     (diffs > 0).astype(float), s2meta["pairs"],
                                     np.random.default_rng([SEED, 5]))}  # fmt: skip
            if cond["free_calibration"]["passes"]:
                cells_out, tobs, tnull, zs = [], [], [], []
                for b, band in enumerate(names):
                    for i in range(bands.shape[2]):
                        xi = bands[:n_eps, b, i].astype(np.float64)
                        t, tn = decode.mean_difference(decode.oriented(xi, word),
                                                       s2meta["pairs"][0::2], signs)  # fmt: skip
                        ratio = tw.control_ratio(bands[:n_eps, b, i].astype(np.float64),
                                                 bands[n_eps:, b, i].astype(np.float64), s2meta,
                                                 np.random.default_rng([SEED, b, i]))  # fmt: skip
                        z = decode.unit_projections(xi, word, pairs=s2meta["pairs"],
                                                    templates=s2meta["templates"], split=split,
                                                    estimator=est, single=True)  # fmt: skip
                        tobs.append(t)
                        tnull.append(tn)
                        zs.append(z)
                        start = (
                            int(band.split()[2].rstrip(",")) if band.startswith("cue end") else None
                        )
                        after = start is None or start >= (k if mk == "cue" else k + span)
                        cells_out.append({"band": band, "layer": i, "read": after,
                                          "ratio_to_control": ratio, "mean_difference": t,
                                          "dprime": decode.dprime(z)})  # fmt: skip
                _, tpf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
                dp, dpf, live = decode.dprime_family(np.array(zs), signs)
                for c, p1, d1, p2, ok in zip(cells_out, tpf, dp, dpf, live, strict=True):
                    c.update({"mean_difference_p_family": float(p1), "dprime": float(d1),
                              "dprime_p_family": float(p2) if ok else None,
                              "exact_zero": bool(not ok)})  # fmt: skip
                cond["cells"] = cells_out
            rec["conditions"][f"{mk}_{k}"] = cond
            print(name, mk, k, "free cal", cond["free_calibration"]["false_alarms"], "accuracy",
                  round(cond["behaviour"]["accuracy"], 3), flush=True)  # fmt: skip
            del bands, x
            gc.collect()
    rec["s2_states_reproduced_max_abs"] = cmeta["s2_states_reproduced_max_abs"]
    rec["seconds_read"] = round(time.time() - t0, 1)
    tag = "_".join(only) if only else "all"
    path = OUT / f"s3_{GAP}_{name}_{tag}.json"
    path.write_text(json.dumps(rec, indent=1, default=float) + "\n", encoding="utf-8")
    return 0


def redecode(name: str, only: list[str] | None = None) -> int:
    """D-300: the decoder alone, read again on the saved arrays after the degenerate-cell fix and on
    S2's reading split. Its null is calibrated on the three conditions at 400 draws before the real
    labels, then d prime is read at every cell of every condition, the cells with no variation left
    out of the family and recorded as exact zeros. The decoder-free measure and behaviour are not
    touched."""
    t0 = time.time()
    d = cdir(name)
    cmeta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    _, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    n_eps = cmeta["episodes"]
    est = json.loads((OUT / "gate3.json").read_text(encoding="utf-8"))["estimator"]
    split = tw.split_of(s2meta, s2r.SEED)
    word, _ = tw.labels_of(s2meta)
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    names = cmeta["bands"]
    rec: dict[str, Any] = {"model": name, "split_seed": s2r.SEED, "conditions": {}}
    for mk in MASKS:
        for k in KS:
            if only and f"{mk}_{k}" not in only:
                continue
            bands = np.asarray(np.load(d / f"{mk}_{k}.npy", mmap_mode="r"))
            x = bands[:n_eps].reshape(n_eps, -1, bands.shape[-1])
            cond: dict[str, Any] = {}
            if (mk, k) in DECODER_CALIBRATED:
                cells = g3.Cells(x, s2meta, split, est, np.random.default_rng([SEED, 9]))
                g3.DRAWS = DRAWS
                raw = g3.calibrate(cells, n_eps, signs)
                cond["decoder_calibration"] = {
                    kk: decode.calibration_verdict(v["false_alarms"], v["draws"])
                    for kk, v in raw.items()
                }  # fmt: skip
                del cells
                gc.collect()
            zs, zero = [], []
            for c in range(x.shape[1]):
                xi = x[:, c].astype(np.float64)
                zero.append(not np.any(decode.oriented(xi, word)))
                zs.append(decode.unit_projections(xi, word, pairs=s2meta["pairs"],
                                                  templates=s2meta["templates"], split=split,
                                                  estimator=est, single=True))  # fmt: skip
            dp, dpf, live = decode.dprime_family(np.array(zs), signs)
            bad = [c for c in range(len(live)) if not live[c] and not zero[c]]
            assert not bad, f"cells left out that are not exact zeros: {bad}"
            n_l = bands.shape[2]
            cond["cells"] = [{"band": names[c // n_l], "layer": c % n_l, "dprime": float(dp[c]),
                              "dprime_p_family": float(dpf[c]) if live[c] else None,
                              "exact_zero": bool(zero[c])} for c in range(len(live))]  # fmt: skip
            rec["conditions"][f"{mk}_{k}"] = cond
            cal = cond.get("decoder_calibration", {}).get("decoder", {})
            print(name, mk, k, "decoder", cal.get("false_alarms", "-"), "exact zeros",
                  int((~live).sum()), round(time.time() - t0), "s", flush=True)  # fmt: skip
            del bands, x
            gc.collect()
    tag = "_".join(only) if only else "all"
    (OUT / f"s3d_{GAP}_{name}_{tag}.json").write_text(json.dumps(rec, indent=1, default=float)
                                                      + "\n", encoding="utf-8")  # fmt: skip
    return 0


def merge_decoder() -> int:
    """Put the corrected decoder into `s3_256.json` (D-300), the first reading's decoder calibration
    kept beside it, and add the two descriptive values reported with S3: the word's effect on the
    answer as a share of its unmasked size, and the mean twin difference as a share of S2's."""
    path = OUT / f"s3_{GAP}.json"
    rec = json.loads(path.read_text(encoding="utf-8"))
    rec["decisions"] = sorted({*rec["decisions"], "D-300"})
    rec["decoder_corrected"] = (
        "D-300: cells with no variation left out of the decoder's family and recorded as exact "
        "zeros, on S2's reading split, the decoder's null recalibrated and d prime read again; "
        "the decoder-free measure and behaviour unchanged"
    )
    rec["calibration_note"] = (
        "D-300 amends D-298 from S3b on: a null whose upper end falls between 9% and 11% is "
        "calibrated again at 1,000 draws and the larger run decides. It is not applied to S3, "
        "since a rule prompted by a result is not applied to that result, and S3's nulls in that "
        "band are reported as read, each marked"
    )
    s2 = json.loads((OUT / f"s2r_{GAP}.json").read_text(encoding="utf-8"))
    for name in MODELS:
        model = rec["models"][name]
        model["decoder_split_seed"] = s2r.SEED
        cmeta = json.loads((cdir(name) / "meta.json").read_text(encoding="utf-8"))
        n = cmeta["episodes"]
        un = np.array(cmeta["unmasked_diffs"][:n])
        effect = float(np.mean(un[0::2] + un[1::2]) / 2)
        model["unmasked_effect"] = effect
        s2c = {(c["band"], c["layer"]): c for c in s2["models"][name]["cells"]}
        parts = sorted(OUT.glob(f"s3d_{GAP}_{name}_*.json"))
        new: dict[str, Any] = {}
        for p in parts:
            new.update(json.loads(p.read_text(encoding="utf-8"))["conditions"])
        for cname, cond in model["conditions"].items():
            dd = np.array(cmeta["diffs"][cname][:n])
            cond["behaviour"]["effect_share"] = float(np.mean(dd[0::2] + dd[1::2]) / 2 / effect)
            fix = new[cname]
            if decode.in_band(cond["free_calibration"]):
                cond["free_calibration"]["note"] = BAND_NOTE
            if "decoder_calibration" in cond:
                cond["decoder_calibration_first_reading"] = cond.pop("decoder_calibration")
            if "decoder_calibration" in fix:
                cond["decoder_calibration"] = fix["decoder_calibration"]
                for v in cond["decoder_calibration"].values():
                    if decode.in_band(v):
                        v["note"] = BAND_NOTE
            by = {(c["band"], c["layer"]): c for c in fix["cells"]}
            for c in cond.get("cells", []):
                f = by[(c["band"], c["layer"])]
                c.update({"dprime": f["dprime"], "dprime_p_family": f["dprime_p_family"],
                          "exact_zero": f["exact_zero"]})  # fmt: skip
                ref = s2c[(c["band"], c["layer"])]["mean_difference"]
                c["share_of_s2_mean_difference"] = float(c["mean_difference"] / ref)
            if "cells" not in cond:
                cond["decoder_cells"] = fix["cells"]
        for p in parts:
            p.unlink()
    path.write_text(json.dumps(rec, indent=1, default=float) + "\n", encoding="utf-8")
    print("merged", path.name, flush=True)
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-290", "D-295", "D-296", "D-297", "D-298", "D-299"],
        "label": "a pilot reading, its intervals set by the 10 development pairs",
        "gap": GAP, "ks": list(KS), "seed": SEED, "draws": DRAWS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        merged: dict[str, Any] = {}
        for p in sorted(OUT.glob(f"s3_{GAP}_{name}_*.json")):
            part = json.loads(p.read_text(encoding="utf-8"))
            conds = merged.setdefault("conditions", {})
            conds.update(part.pop("conditions"))
            part.pop("seconds_read", None)
            merged.update(part)
            p.unlink()
        rec["models"][name] = merged
    (OUT / f"s3_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                        encoding="utf-8")  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] == "collect":
        return collect(argv[2])
    if len(argv) >= 3 and argv[1] == "read":
        return read(argv[2], argv[3:] or None)
    if len(argv) >= 3 and argv[1] == "decoder":
        return redecode(argv[2], argv[3:] or None)
    if argv[1:] == ["combine"]:
        return combine()
    if argv[1:] == ["merge-decoder"]:
        return merge_decoder()
    print("collect MODEL, read MODEL, decoder MODEL, combine or merge-decoder", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
