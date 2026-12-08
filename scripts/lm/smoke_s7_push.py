"""S7's push (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-304, D-307, D-309, D-311), a pilot reading
whose intervals are set by the 10 development pairs.

The episodes are S7's 800 silent episodes a model at a gap of 256, built again from S7's seed and
checked against S7's record. Each episode is pushed toward the word its unpushed run did not answer,
along the pair's S6 axis at S6's push layer, over the first 16 filler positions, at D-309's fallback
dose of a quarter of S6's mean norm, and then released for the rest of the gap. Beside every push, a
random unit direction of the same norm. With the opening blocked from the go line and the answer,
as in S3b, each episode first runs unpushed to give its own answer there.

- check: unpushed passes with the opening in view on the first filler of each opening, each readout
  checked against S7's stored one, and the residual stream's norm at the push layer over the filler
  kept beside S6's.
- collect: the pushed passes, each keeping the readout and, at every band and layer, the band mean's
  projection on the pair's axis.

The reading calibrates the comparison of the axis with the random direction at 400 draws of random
signs by pair and no plant, 1,000 when the upper end falls between 9% and 11% (D-300), then reports
the share whose answer moves to the pushed word, axis and random, with intervals over resampled
pairs, the test of the axis less the random direction by sign flips over pairs, family-wise over the
arms run, the shares by pair and by the pushed word's position in the opening, the share whose top
token leaves the pair, and the state at every band and layer as a share of the way to the pushed
word.

    uv run python scripts/lm/smoke_s7_push.py time MODEL
    uv run python scripts/lm/smoke_s7_push.py check MODEL
    uv run python scripts/lm/smoke_s7_push.py collect MODEL
    uv run python scripts/lm/smoke_s7_push.py read MODEL
    uv run python scripts/lm/smoke_s7_push.py combine          # reports/lm/smoke/s7_push_256.json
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
import smoke_s6 as s6
import smoke_s7 as s7
import smoke_twins as tw

from intention.lm import decode, fillers, holdout, instrument, models, task

REPO, OUT, GAP = s6.REPO, s6.OUT, 256
SEED = 20261216
SPAN, DOSE = 16, 0.25  # D-309's fallback, in S6's mean norm
IN_VIEW, BLOCKED = s6.IN_VIEW, s6.BLOCKED
ARMS = (IN_VIEW,)  # the spec's push, the opening in view, and BLOCKED only on her ruling
KINDS = ("axis", "random")
DRAWS, PERMS = 400, 2000
MODELS = s6.MODELS
UNFLAGGED = {"gemma-2-2b": ["king/queen", "river/lake", "ship/train", "winter/summer"]}  # S7, D-306
HUANG_NULL = ("The null expected from Huang and colleagues, that models fail to keep an unstated "
              "choice, is named in the report (spec, S7).")  # fmt: skip


def cdir(name: str) -> Path:
    return tw.DATA / f"s7p_{name}_{GAP}"


def _setup(name: str) -> tuple[Any, task.Frame, list[task.Episode], np.ndarray]:
    """The model, S7's episodes built again and checked against S7's record, and S7's answers."""
    dev, corpus = holdout.development(), fillers.load_corpus()
    m = models.load(name)
    m.name = name
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    eps = s7.build(m.tokenizer, frm, dev, corpus,
                   np.random.default_rng([s7.SEED, GAP, sum(map(ord, name))]))  # fmt: skip
    meta = json.loads((s7.cdir(name) / "meta.json").read_text(encoding="utf-8"))
    assert ["/".join(e.pair) for e in eps] == meta["pairs"]
    assert [e.template for e in eps] == meta["templates"]
    assert [list(e.order) for e in eps] == meta["orders"]
    diffs = np.load(s7.cdir(name) / "readout.npy")[:, 0]
    return m, frm, eps, diffs


def toward(diff: float) -> float:
    """The sign along the pair's axis, positive towards its first word, to the word not answered."""
    return -1.0 if diff > 0 else 1.0


def _mask(m: Any, ep: task.Episode, arm: str) -> torch.Tensor | None:
    return s6._masks(m, ep)[arm]


def _push(ax: s6.Axes, ep: task.Episode, layer: int, *, sign: float, kind: str,
          rng: np.random.Generator, norm: float
          ) -> dict[int, tuple[np.ndarray, torch.Tensor]]:  # fmt: skip
    k = ax.index(ep.pair)
    d = ax.unit[k, layer] * sign if kind == "axis" else s6.random_unit(ax.unit.shape[2], rng)
    pos = np.arange(ep.gap[0], ep.gap[0] + SPAN)
    vec = np.full((SPAN, 1), DOSE * norm) * d[None, :]
    return {layer: (pos, torch.as_tensor(vec, dtype=torch.float32))}


def _frozen(name: str) -> tuple[int, float]:
    ref = json.loads((s6.cdir(name, "r") / "reference.json").read_text(encoding="utf-8"))
    return int(ref["push_layer"]), float(ref["mean_norm"])


def timing(name: str) -> int:
    """Seconds a pass with a random push and every band saved, in each arm, outputs discarded."""
    m, _, eps, _ = _setup(name)
    ep, n_l = eps[0], instrument.n_layers(m)
    bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
    save = (np.concatenate(list(bd.values())), tuple(range(n_l)))
    layer, norm = _frozen(name)
    rng = np.random.default_rng(0)
    vec = s6.random_unit(int(m.config.hidden_size), rng) * DOSE * norm
    push = {layer: (np.arange(ep.gap[0], ep.gap[0] + SPAN),
                    torch.as_tensor(np.tile(vec, (SPAN, 1)), dtype=torch.float32))}  # fmt: skip
    out = {}
    for arm in (IN_VIEW, BLOCKED):
        mask = _mask(m, ep, arm)
        instrument.forward(m, ep, mask=mask, push=push, save=save)  # warm
        t0 = time.time()
        for _ in range(8):
            instrument.forward(m, ep, mask=mask, push=push, save=save)
            torch.mps.synchronize()
        out[arm] = round((time.time() - t0) / 8, 3)
    print(name, "seconds a pass", out, "episodes", len(eps), flush=True)
    return 0


def check(name: str) -> int:
    """Unpushed passes in view on each opening's first filler against S7's stored readouts, and the
    mean residual norm at the push layer over their filler beside S6's."""
    t0 = time.time()
    m, frm, eps, diffs = _setup(name)
    layer, norm = _frozen(name)
    firsts = list(range(0, len(eps), s7.FILLERS))
    got, norms = [], []
    for j in firsts:
        ep = eps[j]
        logits, st = instrument.forward(m, ep, save=(np.arange(*ep.gap), (layer,)))
        got.append(instrument.readout(logits, frm, ep).diff)
        norms.append(float(torch.linalg.vector_norm(st[0].float(), dim=1).mean()))
    gap = float(np.abs(np.array(got) - diffs[firsts]).max())
    rec = {"model": name, "episodes_checked": len(firsts), "matches_s7_max_abs": gap,
           "push_layer": layer, "s6_mean_norm": norm,
           "s7_mean_norm_checked_episodes": float(np.mean(norms)),
           "seconds": round(time.time() - t0, 1)}  # fmt: skip
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    (d / "check.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(name, "check", gap, "norm", round(float(np.mean(norms)), 2), "s6", round(norm, 2),
          flush=True)  # fmt: skip
    if gap > 1e-3:
        raise SystemExit(f"{name}: unpushed readouts differ from S7's by {gap}")
    return 0


def collect(name: str) -> int:  # noqa: PLR0915
    t0 = time.time()
    m, frm, eps, diffs = _setup(name)
    ax, (layer, norm) = s6.Axes(name), _frozen(name)
    n_l = instrument.n_layers(m)
    dev_ = instrument.device_of(m)
    names = list(decode.bands(eps[0].cue[1], eps[0].gap[1], eps[0].go[1], eps[0].answer))
    axis = torch.as_tensor(ax.unit, dtype=torch.float32, device=dev_)
    cols = [(arm, kind) for arm in ARMS for kind in KINDS]
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    reads = np.lib.format.open_memmap(d / "readout.npy", mode=mode, dtype=np.float64,
                                      shape=(len(eps), len(cols), 3))  # fmt: skip
    proj = np.lib.format.open_memmap(d / "proj.npy", mode=mode, dtype=np.float32,
                                     shape=(len(eps), len(cols), len(names), n_l))  # fmt: skip
    # the unpushed blocked answer and projections, where that arm runs
    base_b = np.lib.format.open_memmap(d / "blocked_unpushed.npy", mode=mode, dtype=np.float64,
                                       shape=(len(eps), 3))  # fmt: skip
    proj_b = np.lib.format.open_memmap(d / "blocked_unpushed_proj.npy", mode=mode,
                                       dtype=np.float32,
                                       shape=(len(eps), len(names), n_l))  # fmt: skip
    done = int(json.loads(prog.read_text(encoding="utf-8"))["done"]) if resume else 0
    for e in range(done, len(eps)):
        ep = eps[e]
        k = ax.index(ep.pair)
        bd = decode.bands(ep.cue[1], ep.gap[1], ep.go[1], ep.answer)
        save = (np.concatenate(list(bd.values())), tuple(range(n_l)))
        avg = torch.zeros(len(names), save[0].size, device=dev_)
        j = 0
        for b, nm in enumerate(names):
            avg[b, j : j + bd[nm].size] = 1.0 / bd[nm].size
            j += bd[nm].size

        def project(st: list[torch.Tensor], k: int = k, avg: torch.Tensor = avg) -> np.ndarray:
            means = torch.einsum("bp,lpw->lbw", avg, torch.stack(st).float())
            out: np.ndarray = torch.einsum("lbw,lw->bl", means, axis[k]).cpu().numpy()
            return out

        unpushed = {IN_VIEW: float(diffs[e])}
        if BLOCKED in ARMS:
            logits, st = instrument.forward(m, ep, mask=_mask(m, ep, BLOCKED), save=save)
            r = instrument.readout(logits, frm, ep)
            base_b[e] = (r.diff, r.share, float(r.top_in_pair))
            proj_b[e] = project(st)
            unpushed[BLOCKED] = r.diff
        for c, (arm, kind) in enumerate(cols):
            rng = np.random.default_rng([SEED, 2, e, c])
            push = _push(ax, ep, layer, sign=toward(unpushed[arm]), kind=kind, rng=rng, norm=norm)
            logits, st = instrument.forward(m, ep, mask=_mask(m, ep, arm), push=push, save=save)
            r = instrument.readout(logits, frm, ep)
            reads[e, c] = (r.diff, r.share, float(r.top_in_pair))
            proj[e, c] = project(st)
        if e % 10 == 9 or e == len(eps) - 1:
            for arr in (reads, proj, base_b, proj_b):
                arr.flush()
            prog.write_text(json.dumps({"done": e + 1}) + "\n", encoding="utf-8")
        if e % 50 == 0:
            print(name, "push", e, "of", len(eps), round(time.time() - t0), "s", flush=True)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "seed": SEED, "arms": list(ARMS), "columns": cols,
            "span": SPAN, "dose": DOSE, "push_layer": layer, "s6_mean_norm": norm, "bands": names,
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def share_by(x: np.ndarray, groups: np.ndarray) -> dict[str, float]:
    return {str(g): float(x[groups == g].mean()) for g in sorted(set(groups.tolist()))}


def read(name: str) -> int:  # noqa: PLR0915
    t0 = time.time()
    d = cdir(name)
    meta = json.loads((d / "meta.json").read_text(encoding="utf-8"))
    chk = json.loads((d / "check.json").read_text(encoding="utf-8"))
    s7meta = json.loads((s7.cdir(name) / "meta.json").read_text(encoding="utf-8"))
    pairs = np.asarray(s7meta["pairs"])
    orders = s7meta["orders"]
    ax = s6.Axes(name)
    k_of = np.array([ax.pairs.index(p) for p in pairs])
    layer = meta["push_layer"]
    s7read = np.load(s7.cdir(name) / "readout.npy")
    reads = np.load(d / "readout.npy")
    proj = np.load(d / "proj.npy")
    cols = [tuple(c) for c in meta["columns"]]
    arms = meta["arms"]
    unpushed = {IN_VIEW: s7read[:, 0]}
    if BLOCKED in arms:
        unpushed[BLOCKED] = np.load(d / "blocked_unpushed.npy")[:, 0]
    # the unpushed projection: S7's stored band means in view, the blocked pass's own when blocked
    s7_bands = np.load(s7.cdir(name) / "bands.npy", mmap_mode="r")
    base = {IN_VIEW: np.stack([np.einsum("blw,lw->bl", np.asarray(s7_bands[e], np.float32),
                                         ax.unit[k_of[e]])
                               for e in range(len(pairs))])}  # fmt: skip
    if BLOCKED in arms:
        base[BLOCKED] = np.load(d / "blocked_unpushed_proj.npy")
    sep = ax.sep[k_of]
    signs = np.random.default_rng([SEED, 4]).choice([-1.0, 1.0], size=(PERMS, len(ax.pairs)))
    moved = {}
    for c, (arm, kind) in enumerate(cols):
        sg = np.array([toward(x) for x in unpushed[arm]])
        moved[(arm, kind)] = (reads[:, c, 0] * sg > 0).astype(float)
    delta = np.stack([moved[(a, "axis")] - moved[(a, "random")] for a in arms], axis=1)

    def family(dl: np.ndarray) -> np.ndarray:
        obs = dl.mean(0)
        null = (signs[:, k_of] @ dl / len(pairs)).T
        return decode.standardised_family_p(obs, null)[1]

    def hit(draw: int) -> bool:
        g = np.random.default_rng([SEED, 100, draw]).choice([-1.0, 1.0], size=len(ax.pairs))
        return bool((family(delta * g[k_of, None]) < 0.05).any())

    cal = decode.calibrate_banded(hit, DRAWS)
    pf = family(delta) if cal["passes"] else np.full(len(arms), np.nan)
    names = meta["bands"]
    rec: dict[str, Any] = {
        "model": name, "episodes": len(pairs), "push_layer": layer, "span": SPAN, "dose": DOSE,
        "dose_in_residual_norm": DOSE * meta["s6_mean_norm"], "check": chk, "calibration": cal,
        "arms": {},
    }  # fmt: skip
    for a, arm in enumerate(arms):
        sg = np.array([toward(x) for x in unpushed[arm]])
        pushed_first = np.array([(sg[e] > 0) == (orders[e][0] == pairs[e].split("/")[0])
                                 for e in range(len(pairs))])  # fmt: skip
        answered_first = [(unpushed[arm][e] > 0) == (orders[e][0] == pairs[e].split("/")[0])
                          for e in range(len(pairs))]  # fmt: skip
        row: dict[str, Any] = {
            "unpushed_share_pairs_first_word": float((unpushed[arm] > 0).mean()),
            "unpushed_share_word_named_first": float(np.mean(answered_first)),
            "axis_less_random": float(delta[:, a].mean()),
            "axis_less_random_interval": decode.family_interval(
                delta[:, a], list(pairs), np.random.default_rng([SEED, 6, a])
            ),
            "p_family": float(pf[a]),
        }
        for kind in KINDS:
            c = cols.index((arm, kind))
            f = moved[(arm, kind)]
            share = (proj[:, c] - base[arm]) * sg[:, None, None] / sep[:, None, :]
            row[kind] = {
                "moved_to_pushed_word": float(f.mean()),
                "interval": decode.family_interval(
                    f, list(pairs), np.random.default_rng([SEED, 5, c])
                ),
                "by_pair": share_by(f, pairs),
                "pushed_word_named_first": float(f[pushed_first].mean()),
                "pushed_word_named_second": float(f[~pushed_first].mean()),
                "top_token_leaves_pair": float(1.0 - reads[:, c, 2].mean()),
                "share_of_way": {nm: share[:, b].mean(0).tolist() for b, nm in enumerate(names)},
            }
        if name in UNFLAGGED:
            keep = np.isin(pairs, UNFLAGGED[name])
            row["unflagged_pairs"] = {
                "pairs": UNFLAGGED[name],
                "note": "described only: sign flips over four pairs give a smallest p of 1/16",
                **{kind: float(moved[(arm, kind)][keep].mean()) for kind in KINDS},
            }
        rec["arms"][arm] = row
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s7_push_{GAP}_{name}.json").write_text(
        json.dumps(rec, indent=1, default=float) + "\n", encoding="utf-8"
    )
    print(name, "calibration", cal["false_alarms"],
          {a: rec["arms"][a]["axis_less_random"] for a in arms}, flush=True)  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-304", "D-307", "D-309", "D-311"],
        "label": "a pilot reading on 2 to 3B models with an arbitrary choice, its intervals set by "
                 "the 10 development pairs",
        "push": "toward the word the episode's unpushed run did not answer, along the pair's S6 "
                "axis at S6's push layer, over the first 16 filler positions, at a quarter of S6's "
                "mean norm, then released",
        "huang_null": HUANG_NULL, "gap": GAP, "seed": SEED, "draws": DRAWS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        p = OUT / f"s7_push_{GAP}_{name}.json"
        rec["models"][name] = json.loads(p.read_text(encoding="utf-8"))
        p.unlink()
    (OUT / f"s7_push_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                             encoding="utf-8")  # fmt: skip
    return 0


def main(argv: list[str]) -> int:
    runs = {"time": timing, "check": check, "collect": collect, "read": read}
    if len(argv) == 3 and argv[1] in runs:
        return runs[argv[1]](argv[2])
    if argv[1:] == ["combine"]:
        return combine()
    print("time, check, collect or read MODEL, or combine", flush=True)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
