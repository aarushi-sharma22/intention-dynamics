"""Part 5b of the wait axes (D-497, D-498), before any training: the untrained Huginn's margins
after the cut, read once on Part 4's read half as description
(`docs/lm/2026-12-20_part5b_spec.md`). They decide nothing.

    uv run python scripts/lm/wait_axes_part5b.py cut        # the shortened pass against a full one
    uv run python scripts/lm/wait_axes_part5b.py rounding   # the full pass against itself
    uv run python scripts/lm/wait_axes_part5b.py untrained  # the margins at waits of 4 to 48

`cut` compares scores and reads no answer. It failed its bar on 20 December 2026, so `untrained`
uses Part 4's full pass. `rounding` asks whether the full pass differs from itself as much when only
the batch is split, and reads no answer either. `untrained` keeps what it has done, so a stopped run
goes on from there, and refuses to run again once its record exists. Only the read half is loaded.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_audit as ta
import wait_axes_part4 as p4

from intention.lm import huginn as hg
from intention.lm import wait_axes as wa

DATA = p4.DATA.parent / "part5b"
READS = (20, 24, 32, 48, 64)
KEEP = (16, 17, 20, 24, 32, 48, 64)
AGREE = 0.25  # as for Part 4b's shared start (D-493 item 3)


def batch(model: Any, rows: list[dict[str, Any]], part: list[int],
          ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:  # fmt: skip
    """The tokens, the slots, the cue words' spans and the starting states of one batch, as
    Part 4 makes them."""
    dev = torch.device("mps")
    lengths = [len(rows[i]["ids"]) for i in part]
    ids = torch.full((len(part), max(lengths)), int(model.config.pad_token_id), dtype=torch.long)
    for j, i in enumerate(part):
        ids[j, : lengths[j]] = torch.tensor(rows[i]["ids"])
    state = hg.start(model, lengths, [rows[i]["seed"] for i in part], max(lengths))
    return (ids.to(dev), torch.tensor(lengths, device=dev) - 1,
            torch.tensor([rows[i]["word"] for i in part], device=dev), state)  # fmt: skip


def cut() -> dict[str, Any]:
    """The shortened pass against Part 4's full pass on the same episodes, two batches, the one
    with the shortest prompts and the one with the longest, and the time of each."""
    _, _, rows = p4.read_half()
    _, model, _ = p4.load()
    hg.dense_attention(model)
    every = p4.batches(rows)
    rec: dict[str, Any] = {"decision": "D-498 item 1", "bar": AGREE, "largest_difference": {}}
    took = {"full": 0.0, "short": 0.0}
    with torch.no_grad():
        hg.cut_pass(model, *batch(model, rows, every[0]), (17,))  # the first pass is slower
        for name, part in (("shortest", every[0]), ("longest", every[-1])):
            got = {}
            for how in ("full", "short"):
                torch.mps.synchronize()
                t = time.time()
                got[how] = (
                    p4.passes(model, rows, part, READS, arm="cut")["scores"]
                    if how == "full"
                    else hg.cut_pass(model, *batch(model, rows, part), READS)["scores"]
                )
                torch.mps.synchronize()
                took[how] += time.time() - t
            rec["largest_difference"][name] = {
                str(n): float((got["full"][n] - got["short"][n].cpu()).abs().max()) for n in READS
            }
    worst = max(v for d in rec["largest_difference"].values() for v in d.values())
    per = {k: v / (2 * p4.BATCH) for k, v in took.items()}
    rec |= {
        "passes": worst <= AGREE,
        "seconds_an_episode": {k: round(v, 2) for k, v in per.items()},
        "hours_for_the_read_half": {k: round(v * len(rows) / 3600, 2) for k, v in per.items()},
        "gpu_gb_peak": round(torch.mps.driver_allocated_memory() / 1e9, 2),
    }
    return rec


def rounding() -> dict[str, Any]:
    """Part 4's full pass on the two batches of `cut`, against the same episodes in two batches of
    four and one at a time. Only the batch's shape changes, so every difference is rounding."""
    _, _, rows = p4.read_half()
    _, model, _ = p4.load()
    hg.dense_attention(model)
    every = p4.batches(rows)
    out: dict[str, Any] = {}
    for name, part in (("shortest", every[0]), ("longest", every[-1])):
        ref = p4.passes(model, rows, part, READS, arm="cut")["scores"]
        for size in (4, 1):
            split = [p4.passes(model, rows, part[k : k + size], READS, arm="cut")["scores"]
                     for k in range(0, len(part), size)]  # fmt: skip
            out[f"{name}, batches of {size}"] = {
                str(n): float((ref[n] - torch.cat([g[n] for g in split])).abs().max())
                for n in READS
            }
    short = json.loads((p4.OUT / "part5b_cut.json").read_text(encoding="utf-8"))
    return {"decision": "D-498 item 1", "largest_difference_of_the_full_pass_from_itself": out,
            "largest_difference_of_the_shortened_pass": short["largest_difference"]}  # fmt: skip


def untrained() -> dict[str, Any]:
    """The margin over chance, the accuracy less one half, at each wait, with the 95% t interval
    over the 20 pairs, and how often the top word at the slot is the answer or the cue. The slot's
    states are kept in the data folder and not read."""
    short = json.loads((p4.OUT / "part5b_cut.json").read_text(encoding="utf-8"))["passes"]
    if (p4.OUT / "part5b_untrained.json").exists():
        raise SystemExit("the untrained margins are read once, and they have been")
    _, frm, rows = p4.read_half()
    _, model, _ = p4.load()
    hg.dense_attention(model)
    DATA.mkdir(parents=True, exist_ok=True)
    partial, kept = DATA / "untrained_partial.npz", DATA / "untrained_states.npy"
    pairs, t0 = ta.task_pairs(p4.TASK), time.time()
    going = partial.exists() and kept.exists()
    old = dict(np.load(partial)) if going else {}
    diff = old.get("diff", np.full((len(rows), len(READS)), np.nan))
    top = old.get("top", np.zeros((len(rows), len(READS)), dtype=int))
    mode: Any = "r+" if going else "w+"
    shape = (len(rows), len(KEEP), int(model.config.n_embd))
    states = np.lib.format.open_memmap(kept, mode=mode, dtype=np.float16, shape=shape)
    every = p4.batches(rows)
    for k, part in enumerate(every):
        if not np.isnan(diff[part]).any():
            continue
        with torch.no_grad():
            got = (
                hg.cut_pass(model, *batch(model, rows, part), READS, KEEP)
                if short
                else p4.passes(model, rows, part, READS, arm="cut", keep=KEEP)
            )
        for c, n in enumerate(READS):
            scores = got["scores"][n].cpu()
            for j, i in enumerate(part):
                a, b = pairs[rows[i]["pair"]]
                diff[i, c] = float(wa.difference(scores[j : j + 1], frm.words[a], frm.words[b])[0])
                best, right = int(scores[j].argmax()), rows[i]["correct"]
                wrong = b if right == a else a
                top[i, c] = 1 if best in frm.words[right] else 2 if best in frm.words[wrong] else 0
        for j, i in enumerate(part):
            states[i] = torch.stack([got["states"][n][j] for n in KEEP]).cpu().numpy()
        if k % 20 == 19 or k == len(every) - 1:
            states.flush()
            np.savez(partial, diff=diff, top=top)
            print(time.strftime("%H:%M:%S"), "batch", k + 1, "of", len(every), flush=True)
    return summary(rows, diff, top) | {
        "pass": "shortened" if short else "full, as in Part 4",
        "wall_s": round(time.time() - t0, 1),
    }


def summary(rows: list[dict[str, Any]], diff: np.ndarray, top: np.ndarray) -> dict[str, Any]:
    pairs = ta.task_pairs(p4.TASK)
    pair = np.array([r["pair"] for r in rows])
    temps = np.array([r["template"] for r in rows])
    first = np.array([r["correct"] == pairs[r["pair"]][0] for r in rows])
    right = ((diff > 0) == first[:, None]).astype(float)
    sign = np.where(first, 1.0, -1.0)
    by_wait = {}
    for c, n in enumerate(READS):
        by_wait[str(n - hg.OPEN_STEPS)] = {
            "iterations": n,
            "margin": wa.stat(wa.by_pair(right[:, c], pair) - 0.5),
            "score_toward_the_answer": wa.stat(wa.by_pair(diff[:, c] * sign, pair)),
            "margin_by_template": {str(t): float(right[temps == t, c].mean() - 0.5)
                                   for t in np.unique(temps)},
            "top_word": {"the answer": int((top[:, c] == 1).sum()),
                         "the cue": int((top[:, c] == 2).sum()),
                         "neither": int((top[:, c] == 0).sum())},
        }  # fmt: skip
    return {"decision": "D-498 item 1", "description_only": True, "episodes": len(rows),
            "by_wait": by_wait, "states_kept_and_not_read": list(KEEP)}  # fmt: skip


if __name__ == "__main__":
    steps = {"cut": cut, "rounding": rounding, "untrained": untrained}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    record = steps[sys.argv[1]]()
    (p4.OUT / f"part5b_{sys.argv[1]}.json").write_text(
        json.dumps(record, indent=1) + "\n", encoding="utf-8"
    )
    print(json.dumps(record, indent=1), flush=True)
