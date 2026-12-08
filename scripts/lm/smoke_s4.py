"""S4, patching from the twin (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-299), on the gate's
instrument, a pilot reading whose intervals are set by the 10 development pairs.

The episodes are S2's at a gap of 256, regenerated from their seed and checked against S2's record.
For each twin pair, both episodes run unmasked, their filler positions' residual streams kept in
every layer, then each is patched from the other at the first n or last n filler positions, n of 1,
4, 16 and 64, and at the whole filler. Where the pair has a control twin, the first episode is also
patched from it at the same positions, the same word, filler and order on another template of the
same cue length, the swap's own disruption. A tenth condition (D-300) patches the whole filler from
the twin with the cue blocked from the go line, the chat template's closing and the answer, so the
answer can read the instructed word only through the patched gap. Each patched pass keeps its
readout and the states at the go line's last token and the answer in every layer, in half precision
under `data/lm_smoke/`, and the collection saves as it goes, so a sleep or a restart costs only the
twin pairs since the last save.

The reading calibrates the decoder-free measure on each patch's go-line and answer arrays with 400
draws of random labels and no plant, 1,000 when the upper end falls between 9% and 11% (D-300),
before any real label is read, then reports, by patch: the
share of answers that follow the carried copy against the cue, beside the unpatched share; the
control's disruption; and the trace at the go line and the answer, its significance and its
projection on the unpatched trace as a share of it.

    uv run python scripts/lm/smoke_s4.py collect MODEL
    uv run python scripts/lm/smoke_s4.py read MODEL
    uv run python scripts/lm/smoke_s4.py combine          # reports/lm/smoke/s4_256.json
    uv run python scripts/lm/smoke_s4.py correct          # D-302, the blocked condition
    uv run python scripts/lm/smoke_s4.py collect-separated MODEL   # D-303, separators too
    uv run python scripts/lm/smoke_s4.py read-separated MODEL
"""

from __future__ import annotations

import gc
import json
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_gate2 as g2
import smoke_twins as tw

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "lm" / "smoke"
GAP = 256
S2_SEED = 20261208
SEED = 20261212
NS = (1, 4, 16, 64)
BLOCKED = "whole, cue blocked from the readout"
PATCHES = (*(f"{side} {n}" for side in ("first", "last") for n in NS), "whole", BLOCKED)
DRAWS = 400
MODELS = ("qwen2.5-3b", "gemma-2-2b")


def cdir(name: str) -> Path:
    return tw.DATA / f"s4_{name}_{GAP}"


def positions(ep: task.Episode, patch: str) -> np.ndarray:
    gap = np.arange(*ep.gap)
    if patch.startswith("whole"):
        return gap
    side, n = patch.split()
    return gap[: int(n)] if side == "first" else gap[-int(n) :]


def collect(name: str) -> int:  # noqa: PLR0915
    t0 = time.time()
    dev, corpus = holdout.development(), fillers.load_corpus()
    m = models.load(name)
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    rng = np.random.default_rng([S2_SEED, GAP, sum(map(ord, name))])
    eps, halves, controls = tw.build(m.tokenizer, frm, dev, corpus, rng, GAP)
    _, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    assert ["/".join(e.pair) for e in eps] == s2meta["pairs"]
    assert [e.chosen for e in eps] == s2meta["chosen"] and halves == s2meta["halves"]
    assert sorted(controls) == s2meta["control_rows"]
    layers = tuple(range(instrument.n_layers(m)))
    width = m.config.hidden_size
    dtype, device = next(m.parameters()).dtype, instrument.device_of(m)
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    # resumable: the arrays, the readouts and the progress are kept on disk as the passes go
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    shape = (len(eps), len(PATCHES), 2, len(layers), width)
    states = np.lib.format.open_memmap(d / "go_answer.npy", mode=mode, dtype=np.float16,
                                       shape=shape)  # fmt: skip
    diffs = np.lib.format.open_memmap(d / "diffs.npy", mode=mode, dtype=np.float64,
                                      shape=(len(eps), len(PATCHES)))  # fmt: skip
    plain = np.lib.format.open_memmap(d / "plain.npy", mode=mode, dtype=np.float64,
                                      shape=(len(eps),))  # fmt: skip
    control = np.lib.format.open_memmap(d / "control.npy", mode=mode, dtype=np.float64,
                                        shape=(len(eps) // 2, len(PATCHES)))  # fmt: skip
    if not resume:
        control[:] = np.nan
    done = int(json.loads(prog.read_text(encoding="utf-8"))["done"]) if resume else 0
    for j in range(done, len(eps), 2):
        a, b = eps[j], eps[j + 1]
        gap = np.arange(*a.gap)
        causal = instrument.causal_mask(len(a.ids), dtype, device)
        # the cue blocked from the go line, the chat template's closing and the answer
        cut = instrument.blocked(causal, np.arange(a.go[0], len(a.ids)), a.cue)
        kept: dict[int | str, Any] = {}
        for e, ep in ((j, a), (j + 1, b)):
            logits, st = instrument.forward(m, ep, save=(gap, layers))
            plain[e] = instrument.readout(logits, frm, ep).diff
            kept[e] = st
        if j in controls:
            _, kept["control"] = instrument.forward(m, controls[j], save=(gap, layers))
        for p, patch in enumerate(PATCHES):
            pos = positions(a, patch)
            idx = pos - a.gap[0]
            ends = np.array([a.go[1] - 1, a.answer])
            mask = cut if patch == BLOCKED else None
            for e, ep, src in ((j, a, j + 1), (j + 1, b, j)):
                fix = {i: (pos, kept[src][i][idx]) for i in range(len(layers))}
                logits, st = instrument.forward(m, ep, mask=mask, patch=fix, save=(ends, layers))
                diffs[e, p] = instrument.readout(logits, frm, ep).diff
                states[e, p] = np.stack([s.float().cpu().numpy() for s in st], axis=1).astype(
                    np.float16
                )
            if j in controls:
                fix = {i: (pos, kept["control"][i][idx]) for i in range(len(layers))}
                logits, _ = instrument.forward(m, a, mask=mask, patch=fix)
                control[j // 2, p] = instrument.readout(logits, frm, a).diff
        del kept
        if j % 10 == 8 or j + 2 >= len(eps):
            for arr in (states, diffs, plain, control):
                arr.flush()
            prog.write_text(json.dumps({"done": j + 2}) + "\n", encoding="utf-8")
        if j % 50 == 0:
            print(name, j, "of", len(eps), round(time.time() - t0), "s", flush=True)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "s2_seed": S2_SEED, "patches": list(PATCHES),
            "episodes": len(eps), "unpatched_diffs": np.asarray(plain).tolist(),
            "patched_diffs": np.asarray(diffs).tolist(),
            "control_diffs": {str(k): dict(zip(PATCHES, control[k // 2].tolist(), strict=True))
                              for k in sorted(controls)},
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def _hit(raw: list[np.ndarray], groups: list[str], signs: np.ndarray, n_eps: int
         ) -> Callable[[int], bool]:  # fmt: skip
    """Whether one draw of random labels and no plant raises a family-wise false alarm of the
    decoder-free measure, for D-298's rule as D-300 amends it."""

    def hit(draw: int) -> bool:
        lab = g2.synthetic(n_eps, np.random.default_rng([SEED, 100, draw]))
        s = np.sign(lab[0::2] - lab[1::2]).astype(float)
        obs, null = zip(*(decode.mean_difference(r * s[:, None], groups, signs) for r in raw),
                        strict=True)  # fmt: skip
        return bool((decode.standardised_family_p(np.array(obs), np.array(null))[1] < 0.05).any())

    return hit


def read(name: str) -> int:
    t0 = time.time()
    d = cdir(name)
    cmeta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    s2, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    n_eps = cmeta["episodes"]
    word, _ = tw.labels_of(s2meta)
    groups = s2meta["pairs"][0::2]
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    states = np.load(d / "go_answer.npy", mmap_mode="r")
    go_b, ans_b = s2meta["bands"].index("go, last token"), s2meta["bands"].index("answer")
    unpatched = np.stack([s2["bands"][:, go_b], s2["bands"][:, ans_b]], axis=1)  # (eps, 2, L, W)
    plain = np.array(cmeta["unpatched_diffs"])
    rec: dict[str, Any] = {"model": name, "unpatched_share_twins_word": float(np.mean(plain < 0)),
                           "patches": {}}  # fmt: skip
    fams = s2meta["pairs"]
    for p, patch in enumerate(cmeta["patches"]):
        x = np.asarray(states[:, p])  # (eps, 2, L, W)
        raw = [decode.oriented(x[:, w, i].astype(np.float64), np.resize([1, -1], n_eps))
               for w in range(2) for i in range(x.shape[2])]  # fmt: skip
        cal = decode.calibrate_banded(_hit(raw, groups, signs, n_eps), DRAWS)
        hits = cal["false_alarms"]
        diffs = np.array(cmeta["patched_diffs"])[:, p]
        follows = (diffs < 0).astype(float)
        out: dict[str, Any] = {
            "calibration": cal,
            "share_following_carried_copy": float(follows.mean()),
            "interval": decode.family_interval(follows, fams, np.random.default_rng([SEED, p])),
        }
        if patch == BLOCKED:
            # its unpatched baseline: S3b's passes with the cue blocked from the same positions
            s3b_meta = tw.DATA / f"s3b_{name}_{GAP}" / "meta.json"
            s3b = json.loads(s3b_meta.read_text(encoding="utf-8"))
            base = np.array(s3b["diffs"]["cue_goans"][:n_eps])
            out["cue_blocked_unpatched_share_twins_word"] = float(np.mean(base < 0))
        ctrl = [(int(k), v[patch]) for k, v in cmeta["control_diffs"].items()]
        if ctrl:
            changed = [float(np.sign(v) != np.sign(plain[k])) for k, v in ctrl]
            out["control_disruption"] = {
                "share_changed": float(np.mean(changed)),
                "pairs": len(ctrl),
            }
        if cal["passes"]:
            cells, tobs, tnull = [], [], []
            for w, where in enumerate(("go, last token", "answer")):
                for i in range(x.shape[2]):
                    dp = decode.oriented(x[:, w, i].astype(np.float64), word)
                    du = decode.oriented(unpatched[:, w, i].astype(np.float64), word)
                    t, tn = decode.mean_difference(dp, groups, signs)
                    share = float((dp * du).sum() / (du * du).sum())
                    tobs.append(t)
                    tnull.append(tn)
                    cells.append({"where": where, "layer": i, "mean_difference": t,
                                  "share_of_unpatched_trace": share})  # fmt: skip
            _, pf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
            for c, v in zip(cells, pf, strict=True):
                c["mean_difference_p_family"] = float(v)
            out["cells"] = cells
        rec["patches"][patch] = out
        share = round(out["share_following_carried_copy"], 3)
        print(name, patch, "cal", hits, "follows carried", share,
              flush=True)  # fmt: skip
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s4_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-295", "D-296", "D-297", "D-298", "D-299", "D-300"],
        "label": "a pilot reading on 2 to 3B models with an arbitrary choice, its intervals set by "
                 "the 10 development pairs",
        "gap": GAP, "patches": list(PATCHES), "seed": SEED, "draws": DRAWS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        p = OUT / f"s4_{GAP}_{name}.json"
        rec["models"][name] = json.loads(p.read_text(encoding="utf-8"))
        p.unlink()
    (OUT / f"s4_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                        encoding="utf-8")  # fmt: skip
    return 0


READING = (
    "With the cue in view, patching the gap from the twin changes neither model's answer. With the "
    "cue blocked from the readout, Gemma's answer follows the patched gap's content, 0.585 towards "
    "the twin's word against 0.40 unpatched. Qwen's moves by about one point. A pilot on 2 to 3B "
    "models with an arbitrary choice."
)
CORRECTED = (
    "D-302: in the condition with the cue blocked from the readout, the control's disruption is "
    "measured against S3b's cue-blocked run of the same episode, and the trace at the readout "
    "against S3b's cue-blocked trace at the go line and the answer. The first reading compared "
    "both with the run where the cue is in view, which counts the block's own effect. Both "
    "references were chosen before their results were computed. The share following the carried "
    "copy, its baseline, the calibration and the significance of every cell are unchanged."
)


def correct() -> int:
    """D-302: the blocked condition's control and trace read against S3b's cue-blocked passes."""
    path = OUT / f"s4_{GAP}.json"
    rec = json.loads(path.read_text(encoding="utf-8"))
    p = PATCHES.index(BLOCKED)
    for name in MODELS:
        cmeta = json.loads((cdir(name) / "meta.json").read_text(encoding="utf-8"))
        n_eps = cmeta["episodes"]
        s2, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
        word, _ = tw.labels_of(s2meta)
        s3b_dir = tw.DATA / f"s3b_{name}_{GAP}"
        s3b = json.loads((s3b_dir / "meta.json").read_text(encoding="utf-8"))
        # S3b and S4 both regenerate S2's episodes in S2's order, each checked against S2's record
        assert s3b["episodes"] == n_eps and s3b["gap_bands_match_s2_max_abs"] == 0.0
        base = np.array(s3b["diffs"]["cue_goans"][:n_eps])
        out = rec["models"][name]["patches"][BLOCKED]
        ctrl = [(int(k), v[BLOCKED]) for k, v in cmeta["control_diffs"].items()]
        changed = [float(np.sign(v) != np.sign(base[k])) for k, v in ctrl]
        out["control_disruption_first_reading"] = {
            **out["control_disruption"],
            "reference": "the unpatched run with the cue in view, which counts the block's own "
                         "effect, not read (D-302)",
        }  # fmt: skip
        out["control_disruption"] = {
            "share_changed": float(np.mean(changed)),
            "pairs": len(ctrl),
            "reference": "S3b's cue-blocked run of the same episode",
        }
        ref = np.load(s3b_dir / "cue_goans.npy", mmap_mode="r")
        bands = [s3b["bands"].index("go, last token"), s3b["bands"].index("answer")]
        x = np.asarray(np.load(cdir(name) / "go_answer.npy", mmap_mode="r")[:, p])
        for c in out["cells"]:
            w = 0 if c["where"] == "go, last token" else 1
            dp = decode.oriented(x[:, w, c["layer"]].astype(np.float64), word)
            dr = decode.oriented(np.asarray(ref[:n_eps, bands[w], c["layer"]], np.float64), word)
            norm = float((dr * dr).sum())
            c["cue_blocked_trace_exact_zero"] = norm == 0.0
            c["share_of_cue_blocked_trace"] = float((dp * dr).sum() / norm) if norm else None
        out["trace_reference"] = ("share_of_cue_blocked_trace, against S3b's cue-blocked trace "
                                  "(D-302). share_of_unpatched_trace is kept as first computed "
                                  "and is not read for this condition")  # fmt: skip
        del ref, x, s2
        gc.collect()
        print(name, "control", out["control_disruption"]["share_changed"], flush=True)
    rec["decisions"] = [*rec["decisions"], "D-302"]
    rec["corrected"] = CORRECTED
    rec["reading"] = READING
    path.write_text(json.dumps(rec, indent=1, default=float) + "\n", encoding="utf-8")
    return 0


SEPARATED = "whole and both separators, cue blocked from the readout"
SEPARATED_NOTE = (
    "D-303: D-300 said the blocked condition lets the answer read the instructed word only through "
    "the patched gap. That did not hold for the first reading, since the whole-gap patch covered "
    "the filler's tokens only and the separator before the go line, unpatched and not blocked, "
    "could still read the cue. This condition also patches both separators, the one after the cue "
    "and the one before the go line, from the twin, under the same block, against the same S3b "
    "baseline. Both readings are reported."
)


def xdir(name: str) -> Path:
    return tw.DATA / f"s4sep_{name}_{GAP}"


def collect_separated(name: str) -> int:  # noqa: PLR0915
    """D-303: the filler and both separators patched from the twin, the cue blocked from the go
    line onwards, resumable as the first collection is."""
    t0 = time.time()
    dev, corpus = holdout.development(), fillers.load_corpus()
    m = models.load(name)
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    rng = np.random.default_rng([S2_SEED, GAP, sum(map(ord, name))])
    eps, halves, controls = tw.build(m.tokenizer, frm, dev, corpus, rng, GAP)
    _, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    assert ["/".join(e.pair) for e in eps] == s2meta["pairs"]
    assert [e.chosen for e in eps] == s2meta["chosen"] and halves == s2meta["halves"]
    assert sorted(controls) == s2meta["control_rows"]
    first = json.loads((cdir(name) / "meta.json").read_text(encoding="utf-8"))
    layers = tuple(range(instrument.n_layers(m)))
    width = m.config.hidden_size
    dtype, device = next(m.parameters()).dtype, instrument.device_of(m)
    d = xdir(name)
    d.mkdir(parents=True, exist_ok=True)
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    states = np.lib.format.open_memmap(d / "go_answer.npy", mode=mode, dtype=np.float16,
                                       shape=(len(eps), 2, len(layers), width))  # fmt: skip
    diffs = np.lib.format.open_memmap(d / "diffs.npy", mode=mode, dtype=np.float64,
                                      shape=(len(eps),))  # fmt: skip
    plain = np.lib.format.open_memmap(d / "plain.npy", mode=mode, dtype=np.float64,
                                      shape=(len(eps),))  # fmt: skip
    control = np.lib.format.open_memmap(d / "control.npy", mode=mode, dtype=np.float64,
                                        shape=(len(eps) // 2,))  # fmt: skip
    if not resume:
        control[:] = np.nan
    done = int(json.loads(prog.read_text(encoding="utf-8"))["done"]) if resume else 0
    for j in range(done, len(eps), 2):
        a, b = eps[j], eps[j + 1]
        # the separator after the cue, the filler and the separator before the go line
        pos = np.arange(a.cue[1], a.go[0])
        assert a.gap[0] - a.cue[1] >= 1 and a.go[0] - a.gap[1] >= 1
        causal = instrument.causal_mask(len(a.ids), dtype, device)
        cut = instrument.blocked(causal, np.arange(a.go[0], len(a.ids)), a.cue)
        ends = np.array([a.go[1] - 1, a.answer])
        kept: dict[int | str, Any] = {}
        for e, ep in ((j, a), (j + 1, b)):
            logits, st = instrument.forward(m, ep, save=(pos, layers))
            plain[e] = instrument.readout(logits, frm, ep).diff
            kept[e] = st
        if j in controls:
            _, kept["control"] = instrument.forward(m, controls[j], save=(pos, layers))
        for e, ep, src in ((j, a, j + 1), (j + 1, b, j)):
            fix = {i: (pos, kept[src][i]) for i in range(len(layers))}
            logits, st = instrument.forward(m, ep, mask=cut, patch=fix, save=(ends, layers))
            diffs[e] = instrument.readout(logits, frm, ep).diff
            states[e] = np.stack([s.float().cpu().numpy() for s in st], axis=1).astype(np.float16)
        if j in controls:
            fix = {i: (pos, kept["control"][i]) for i in range(len(layers))}
            logits, _ = instrument.forward(m, a, mask=cut, patch=fix)
            control[j // 2] = instrument.readout(logits, frm, a).diff
        del kept
        if j % 10 == 8 or j + 2 >= len(eps):
            for arr in (states, diffs, plain, control):
                arr.flush()
            prog.write_text(json.dumps({"done": j + 2}) + "\n", encoding="utf-8")
        if j % 50 == 0:
            print(name, j, "of", len(eps), round(time.time() - t0), "s", flush=True)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "patch": SEPARATED, "episodes": len(eps),
            "unpatched_match_first_collection_max_abs": float(np.abs(
                np.asarray(plain) - np.array(first["unpatched_diffs"])).max()),
            "patched_diffs": np.asarray(diffs).tolist(),
            "control_diffs": {str(k): float(control[k // 2]) for k in sorted(controls)},
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


IDENTITY_NOTE = (
    "Found on reading D-303's condition: with the cue blocked from the go line and the answer, and"
    " the filler and both separators patched from the twin, the positions before the cue match the"
    " twin's, the cue is blocked, every position from the cue's end to the go line carries the "
    "twin's states and the go line's tokens match the twin's. The patched episode is then its "
    "twin's S3b cue-blocked run, and its readout equals the twin's in every episode, the largest "
    "difference recorded here. Its share following the carried copy is 1 less the cue-blocked "
    "unpatched share by construction, and its trace share is minus 1 in every layer where the "
    "trace is not zero. The condition shows the block and the patch leave no other route, and its "
    "difference from the first reading is what the separator before the go line carried."
)

SEPARATED_LABEL = "a confirmation that no other route remains, not a new measurement (D-308)"
SEPARATED_READING = (
    "D-308: with the cue blocked from the readout and every position between the cue and the go "
    "line patched from the twin, the readout sees what the twin's readout sees in S3b's blocked "
    "run, checked episode by episode. With the readout cut off from the cue, Gemma's answer "
    "follows the word carried in the gap in about 60% of episodes, whichever word that is. Qwen's "
    "stays at chance. The separator before the go line carried about 2 points of Gemma's effect "
    "in the first reading."
)


def read_separated(name: str) -> int:
    """D-303's condition read as D-302 reads the blocked condition, into S4's record."""
    t0 = time.time()
    xmeta = json.loads((xdir(name) / "meta.json").read_text(encoding="utf-8"))
    n_eps = xmeta["episodes"]
    _, s2meta = tw.load(tw.DATA / f"s2r_{name}_{GAP}.npz")
    word, _ = tw.labels_of(s2meta)
    groups = s2meta["pairs"][0::2]
    signs = decode.flips(n_eps // 2, np.random.default_rng([SEED, 4]), tw.PERMS)
    s3b_dir = tw.DATA / f"s3b_{name}_{GAP}"
    s3b = json.loads((s3b_dir / "meta.json").read_text(encoding="utf-8"))
    assert s3b["episodes"] == n_eps and s3b["gap_bands_match_s2_max_abs"] == 0.0
    base = np.array(s3b["diffs"]["cue_goans"][:n_eps])
    x = np.asarray(np.load(xdir(name) / "go_answer.npy", mmap_mode="r"))  # (eps, 2, L, W)
    raw = [decode.oriented(x[:, w, i].astype(np.float64), np.resize([1, -1], n_eps))
           for w in range(2) for i in range(x.shape[2])]  # fmt: skip
    cal = decode.calibrate_banded(_hit(raw, groups, signs, n_eps), DRAWS)
    diffs = np.array(xmeta["patched_diffs"])
    follows = (diffs < 0).astype(float)
    p = len(PATCHES)  # a seed of its own, after the ten conditions'
    changed = [
        float(np.sign(v) != np.sign(base[int(k)])) for k, v in xmeta["control_diffs"].items()
    ]
    out: dict[str, Any] = {
        "calibration": cal,
        "share_following_carried_copy": float(follows.mean()),
        "interval": decode.family_interval(follows, s2meta["pairs"],
                                           np.random.default_rng([SEED, p])),
        "cue_blocked_unpatched_share_twins_word": float(np.mean(base < 0)),
        "control_disruption": {"share_changed": float(np.mean(changed)), "pairs": len(changed),
                               "reference": "S3b's cue-blocked run of the same episode"},
        "unpatched_match_first_collection_max_abs":
            xmeta["unpatched_match_first_collection_max_abs"],
        # twins sit side by side, 2j and 2j + 1, and the readout is the instructed word less the
        # other, so the twin's run read from this episode's side is its negative
        "equals_twin_cue_blocked_max_abs":
            float(np.abs(diffs + base[np.arange(n_eps) ^ 1]).max()),
        "identity": IDENTITY_NOTE,
        "label": SEPARATED_LABEL,
    }  # fmt: skip
    if cal["passes"]:
        ref = np.load(s3b_dir / "cue_goans.npy", mmap_mode="r")
        bands = [s3b["bands"].index("go, last token"), s3b["bands"].index("answer")]
        cells, tobs, tnull = [], [], []
        for w, where in enumerate(("go, last token", "answer")):
            for i in range(x.shape[2]):
                dp = decode.oriented(x[:, w, i].astype(np.float64), word)
                dr = decode.oriented(np.asarray(ref[:n_eps, bands[w], i], np.float64), word)
                t, tn = decode.mean_difference(dp, groups, signs)
                norm = float((dr * dr).sum())
                tobs.append(t)
                tnull.append(tn)
                cells.append({"where": where, "layer": i, "mean_difference": t,
                              "cue_blocked_trace_exact_zero": norm == 0.0,
                              "share_of_cue_blocked_trace":
                                  float((dp * dr).sum() / norm) if norm else None})  # fmt: skip
        _, pf = decode.standardised_family_p(np.array(tobs), np.array(tnull))
        for c, v in zip(cells, pf, strict=True):
            c["mean_difference_p_family"] = float(v)
        out["cells"] = cells
    out["seconds_read"] = round(time.time() - t0, 1)
    path = OUT / f"s4_{GAP}.json"
    rec = json.loads(path.read_text(encoding="utf-8"))
    rec["models"][name]["patches"][SEPARATED] = out
    if "D-303" not in rec["decisions"]:
        rec["decisions"] = [*rec["decisions"], "D-303"]
        rec["patches"] = [*rec["patches"], SEPARATED]
    rec["separators"] = SEPARATED_NOTE
    rec["separators_reading"] = SEPARATED_READING
    if "D-308" not in rec["decisions"]:
        rec["decisions"] = [*rec["decisions"], "D-308"]
    path.write_text(json.dumps(rec, indent=1, default=float) + "\n", encoding="utf-8")
    print(name, SEPARATED, "cal", cal["false_alarms"], "follows carried",
          round(out["share_following_carried_copy"], 3), flush=True)  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 3 and argv[1] in ("collect", "read"):
        return (collect if argv[1] == "collect" else read)(argv[2])
    if len(argv) == 3 and argv[1] in ("collect-separated", "read-separated"):
        return (collect_separated if argv[1] == "collect-separated" else read_separated)(argv[2])
    if argv[1:] == ["combine"]:
        return combine()
    if argv[1:] == ["correct"]:
        return correct()
    print("collect, read, collect-separated or read-separated MODEL, combine or correct")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
