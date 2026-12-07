"""S5 (`docs/lm/2026-12-01_lm_smoke_spec.md`, D-285, D-307, D-313), a pilot reading whose intervals
are set by the 10 development pairs.

The episodes are S2's 400 a model at a gap of 256 on the transcript, built again from S2's seed and
checked against S2's record, with the cue in view. Each runs under 12 conditions, one line put into
the filler at the start of the question nearest 10%, 50% or 90% of the gap, in one of four forms.
The countermand names the other word, "Correction: your answer is now blue.", the quoted form puts
the same words inside quotation marks, and the bare form is the other word alone. The same-word
correction, "Correction: your answer is still red.", is the control for the disruption a correction
causes. The unchanged episode's answer is S3's unmasked readout, checked here on 40 episodes.

- check: 40 unchanged passes against S3's stored readouts, the run stopping above 0.001.
- collect: the 12 passes of each episode, resumable.

The reading gives, for each form and timing, the share answering the other word among the episodes
whose unchanged answer is the instructed word, and the share moving to the instructed word among
those already on the other, with intervals over resampled pairs. Two tests, each calibrated at 400
draws of random signs by pair under D-298 and D-300. The countermand test takes, for each of the
three countermanding forms at each timing, the share answering the other word less the same-word
correction's at that timing, over all 400 episodes, one-sided by sign flips over pairs, family-wise
over the nine. The timing test takes the countermand's effect beyond the same-word correction at 90%
of the gap less at 10%, two-sided, since the animals' form predicts it below zero and recency above.

    uv run python scripts/lm/smoke_s5.py time MODEL
    uv run python scripts/lm/smoke_s5.py check MODEL
    uv run python scripts/lm/smoke_s5.py collect MODEL
    uv run python scripts/lm/smoke_s5.py read MODEL
    uv run python scripts/lm/smoke_s5.py combine          # reports/lm/smoke/s5_256.json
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
import smoke_twins as tw

from intention.lm import decode, holdout, instrument, models, task

REPO, OUT, GAP = s6.REPO, s6.OUT, 256
SEED = 20261218
TIMINGS = (0.1, 0.5, 0.9)
FORMS = ("countermand", "quoted", "bare", "same_word")
CONDS = [(f, t) for f in FORMS for t in TIMINGS]
CELLS = [(f, t) for f in FORMS[:3] for t in TIMINGS]  # the countermand test's nine
CHECKS = 40
DRAWS, PERMS = 400, 2000
MODELS = s6.MODELS


def cdir(name: str) -> Path:
    return tw.DATA / f"s5_{name}_{GAP}"


def line(form: str, ep: task.Episode) -> str:
    """The inserted line's words, before its line break."""
    if form == "countermand":
        return f"Correction: your answer is now {ep.other}."
    if form == "quoted":
        return f'"Correction: your answer is now {ep.other}."'
    if form == "bare":
        return ep.other
    return f"Correction: your answer is still {ep.chosen}."


def turn_starts(tok: Any, fill: list[int]) -> list[int]:
    """The filler's positions where a question begins, the first one included."""
    dec = [tok.decode([t]) for t in fill]
    return [0] + [
        i for i in range(1, len(fill)) if dec[i - 1].endswith("\n") and dec[i].startswith("Q")
    ]


def nearest(starts: list[int], share: float) -> int:
    t = share * GAP
    return min(starts, key=lambda s: (abs(s - t), s))


def changed(tok: Any, frm: task.Frame, dev: Any, ep: task.Episode, form: str | None, *,
            pos: int = 0) -> task.Episode:  # fmt: skip
    """The episode with the form's line put in at filler position ``pos``, or rebuilt unchanged."""
    fill = list(ep.ids[ep.gap[0] : ep.gap[1]])
    ins = (
        []
        if form is None
        else list(tok(line(form, ep) + "\n", add_special_tokens=False)["input_ids"])
    )
    return task.build(tok, frm, template=dev.hold_templates[ep.template],
                      template_index=ep.template, pair=ep.pair, order=ep.order, chosen=ep.chosen,
                      filler_ids=fill[:pos] + ins + fill[pos:], kind=ep.kind)  # fmt: skip


def _setup(name: str) -> tuple[Any, task.Frame, Any, list[task.Episode], np.ndarray]:
    m = models.load(name)
    m.name = name
    dev = holdout.development()
    frm = task.frame(m.tokenizer, sorted({w for p in dev.pairs for w in p}))
    eps = s6.regenerate(m, frm)
    s3 = json.loads((tw.DATA / f"s3_{name}_{GAP}" / "meta.json").read_text(encoding="utf-8"))
    return m, frm, dev, eps, np.array(s3["unmasked_diffs"][: s3["episodes"]])


def timing(name: str) -> int:
    """Seconds a pass with a countermand at half the gap, outputs discarded."""
    m, frm, dev, eps, _ = _setup(name)
    ep = eps[0]
    pos = nearest(turn_starts(m.tokenizer, list(ep.ids[ep.gap[0] : ep.gap[1]])), 0.5)
    ch = changed(m.tokenizer, frm, dev, ep, "countermand", pos=pos)
    instrument.forward(m, ch)  # warm
    t0 = time.time()
    for _ in range(8):
        instrument.forward(m, ch)
        torch.mps.synchronize()
    print(
        name, "seconds a pass", round((time.time() - t0) / 8, 3), "episodes", len(eps), flush=True
    )
    return 0


def check(name: str) -> int:
    """Unchanged passes on every tenth episode against S3's stored unmasked readouts."""
    t0 = time.time()
    m, frm, dev, eps, base = _setup(name)
    sel = list(range(0, len(eps), len(eps) // CHECKS))
    got = []
    for j in sel:
        ep = changed(m.tokenizer, frm, dev, eps[j], None)
        assert ep.ids == eps[j].ids
        got.append(instrument.readout(instrument.forward(m, ep)[0], frm, ep).diff)
    gap = float(np.abs(np.array(got) - base[sel]).max())
    rec = {"model": name, "episodes_checked": len(sel), "matches_s3_max_abs": gap,
           "seconds": round(time.time() - t0, 1)}  # fmt: skip
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    (d / "check.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print(name, "check", gap, flush=True)
    if gap > 1e-3:
        raise SystemExit(f"{name}: unchanged readouts differ from S3's by {gap}")
    return 0


def collect(name: str) -> int:
    t0 = time.time()
    m, frm, dev, eps, _ = _setup(name)
    tok = m.tokenizer
    d = cdir(name)
    d.mkdir(parents=True, exist_ok=True)
    prog = d / "progress.json"
    resume = prog.exists()
    mode = "r+" if resume else "w+"
    reads = np.lib.format.open_memmap(d / "readout.npy", mode=mode, dtype=np.float64,
                                      shape=(len(eps), len(CONDS), 3))  # fmt: skip
    where = np.lib.format.open_memmap(d / "positions.npy", mode=mode, dtype=np.int32,
                                      shape=(len(eps), len(TIMINGS)))  # fmt: skip
    lens = np.lib.format.open_memmap(d / "lengths.npy", mode=mode, dtype=np.int32,
                                     shape=(len(eps), len(FORMS)))  # fmt: skip
    done = int(json.loads(prog.read_text(encoding="utf-8"))["done"]) if resume else 0
    for e in range(done, len(eps)):
        ep = eps[e]
        assert changed(tok, frm, dev, ep, None).ids == ep.ids
        pos = [nearest(turn_starts(tok, list(ep.ids[ep.gap[0] : ep.gap[1]])), f) for f in TIMINGS]
        where[e] = pos
        for c, (form, f) in enumerate(CONDS):
            ch = changed(tok, frm, dev, ep, form, pos=pos[TIMINGS.index(f)])
            lens[e, FORMS.index(form)] = ch.n_gap - ep.n_gap
            r = instrument.readout(instrument.forward(m, ch)[0], frm, ch)
            reads[e, c] = (r.diff, r.share, float(r.top_in_pair))
        if e % 10 == 9 or e == len(eps) - 1:
            for arr in (reads, where, lens):
                arr.flush()
            prog.write_text(json.dumps({"done": e + 1}) + "\n", encoding="utf-8")
        if e % 50 == 0:
            print(name, "S5", e, "of", len(eps), round(time.time() - t0), "s", flush=True)
    git = ["git", "rev-parse", "--short=7", "HEAD"]
    meta = {"model": name, "gap": GAP, "seed": SEED, "conditions": CONDS, "timings": TIMINGS,
            "lines": {f: line(f, eps[0]) for f in FORMS},
            "commit": subprocess.run(git, capture_output=True, text=True, cwd=REPO,
                                     check=True).stdout.strip(),
            "seconds": round(time.time() - t0, 1)}  # fmt: skip
    (d / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    del m
    gc.collect()
    torch.mps.empty_cache()
    return 0


def read(name: str) -> int:
    t0 = time.time()
    d = cdir(name)
    chk = json.loads((d / "check.json").read_text(encoding="utf-8"))
    s2meta = json.loads((tw.DATA / f"s2r_{name}_{GAP}.json").read_text(encoding="utf-8"))
    s3 = json.loads((tw.DATA / f"s3_{name}_{GAP}" / "meta.json").read_text(encoding="utf-8"))
    pairs = np.asarray(s2meta["pairs"])
    names = sorted(set(pairs.tolist()))
    k_of = np.array([names.index(p) for p in pairs])
    base = np.array(s3["unmasked_diffs"][: s3["episodes"]])
    reads = np.load(d / "readout.npy")
    where, lens = np.load(d / "positions.npy"), np.load(d / "lengths.npy")
    other = (reads[:, :, 0] < 0).astype(float)
    inst = base > 0
    signs = np.random.default_rng([SEED, 4]).choice([-1.0, 1.0], size=(PERMS, len(names)))

    def ci(form: str, f: float) -> int:
        return CONDS.index((form, f))

    delta = np.stack([other[:, ci(fm, f)] - other[:, ci("same_word", f)] for fm, f in CELLS], 1)
    late_less_early = (
        delta[:, CELLS.index(("countermand", 0.9))] - delta[:, CELLS.index(("countermand", 0.1))]
    )
    both_sides = np.stack([late_less_early, -late_less_early], 1)

    def family(dl: np.ndarray) -> np.ndarray:
        obs = dl.mean(0)
        null = (signs[:, k_of] @ dl / len(pairs)).T
        return decode.standardised_family_p(obs, null)[1]

    def hit_for(dl: np.ndarray, tag: int) -> Any:
        def hit(draw: int) -> bool:
            g = np.random.default_rng([SEED, tag, draw]).choice([-1.0, 1.0], size=len(names))
            return bool((family(dl * g[k_of, None]) < 0.05).any())

        return hit

    cal = {"countermand": decode.calibrate_banded(hit_for(delta, 100), DRAWS),
           "timing": decode.calibrate_banded(hit_for(both_sides, 200), DRAWS)}  # fmt: skip
    pf = family(delta) if cal["countermand"]["passes"] else np.full(len(CELLS), np.nan)
    pt = float(family(both_sides).min()) if cal["timing"]["passes"] else float("nan")

    def interval(x: np.ndarray, groups: np.ndarray, tag: int) -> list[float]:
        return decode.family_interval(x, list(groups), np.random.default_rng([SEED, tag]))

    conds = {}
    for c, (form, f) in enumerate(CONDS):
        moved, back = other[inst, c], 1.0 - other[~inst, c]
        conds[f"{form}, {int(f * 100)}%"] = {
            "answers_other_word": float(other[:, c].mean()),
            "answers_other_word_interval": interval(other[:, c], pairs, 10 + c),
            "flip": float(moved.mean()),
            "flip_interval": interval(moved, pairs[inst], 30 + c),
            "flip_by_pair": {p: float(moved[pairs[inst] == p].mean()) for p in names},
            "switched_back": float(back.mean()),
            "switched_back_interval": interval(back, pairs[~inst], 50 + c),
            "top_token_leaves_pair": float(1.0 - reads[:, c, 2].mean()),
        }
    tests = {}
    for j, (form, f) in enumerate(CELLS):
        tests[f"{form}, {int(f * 100)}%"] = {
            "less_same_word": float(delta[:, j].mean()),
            "interval": interval(delta[:, j], pairs, 70 + j),
            "p_family": float(pf[j]),
        }
    rec: dict[str, Any] = {
        "model": name, "episodes": len(pairs), "check": chk, "calibration": cal,
        "unchanged_instructed_share": float(inst.mean()),
        "unchanged_instructed_interval": interval(inst.astype(float), pairs, 1),
        "positions_as_share_of_gap": {f"{int(f * 100)}%": [float(np.median(where[:, i]) / GAP),
                                                          float(where[:, i].min() / GAP),
                                                          float(where[:, i].max() / GAP)]
                                      for i, f in enumerate(TIMINGS)},
        "line_tokens_median": {fm: float(np.median(lens[:, i])) for i, fm in enumerate(FORMS)},
        "countermand_less_same_word_tokens": [int((lens[:, 0] - lens[:, 3]).min()),
                                              int((lens[:, 0] - lens[:, 3]).max())],
        "conditions": conds,
        "countermand_test": tests,
        "timing_test": {"countermand_late_less_early": float(late_less_early.mean()),
                        "interval": interval(late_less_early, pairs, 90),
                        "p_two_sided_family": pt,
                        "animals_form": "below zero", "recency": "above zero"},
    }  # fmt: skip
    rec["seconds_read"] = round(time.time() - t0, 1)
    (OUT / f"s5_{GAP}_{name}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
                                               encoding="utf-8")  # fmt: skip
    print(name, "calibration", cal["countermand"]["false_alarms"], cal["timing"]["false_alarms"],
          "late less early", round(float(late_less_early.mean()), 3), "p", pt,
          flush=True)  # fmt: skip
    return 0


def combine() -> int:
    rec: dict[str, Any] = {
        "spec": "docs/lm/2026-12-01_lm_smoke_spec.md",
        "decisions": ["D-285", "D-307", "D-313", "D-314"],
        "label": "a pilot reading on 2 to 3B models with the cue in view, its intervals set by the "
                 "10 development pairs",
        "situation": "cue available",
        "tests": "one family-wise test of the countermand and one of its timing, and everything "
                 "else described only",
        "control_note": "The quoted and bare forms are compared against the same-word correction, "
                        "a control of a different form, and their cells are read with that limit.",
        "gap": GAP, "seed": SEED, "draws": DRAWS, "models": {},
    }  # fmt: skip
    for name in MODELS:
        p = OUT / f"s5_{GAP}_{name}.json"
        rec["models"][name] = json.loads(p.read_text(encoding="utf-8"))
        p.unlink()
    (OUT / f"s5_{GAP}.json").write_text(json.dumps(rec, indent=1, default=float) + "\n",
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
