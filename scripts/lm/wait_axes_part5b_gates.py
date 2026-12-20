"""Part 5b's gates 2 and 3 on the trained Huginn (`docs/lm/2026-12-20_part5b_spec.md`).

    uv run python scripts/lm/wait_axes_part5b_gates.py gate2  # accuracy with the cue in view
    uv run python scripts/lm/wait_axes_part5b_gates.py gate3  # the margin at a wait of 4

They are Part 4's gates, on its read half, in its full passes and its batches, so that each episode
has one batch layout in both arms (D-499 item 2). `gate2` runs once the training has reached its
bar, and `gate3` once gate 2 has passed. Gate 3 runs to 64 iterations in the same passes. Its later
waits and the slot's states go to the data folder and are not read before gate 4's ruling (D-490
item 4). Both run on mains or on battery and wait below 30% of charge (D-503). Each keeps what it
has done, so a stopped run goes on from there, and refuses to run again once its record exists.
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
import wait_axes_part5b as before
import wait_axes_part5b_train as tr

from intention.lm import wait_axes as wa

GATE3_BAR = 0.10


def trained() -> tuple[dict[str, Any], Path]:
    """The record of a training that reached its bar on the declared pairs, and its last weights."""
    rec = tr.record()
    if rec.get("said") != "reached":
        raise SystemExit("the training has not reached its bar, so the gates do not run")
    now, done = tr.declared(), tr.BLOCK * len(rec["blocks"])
    if rec["stop_episodes"] != now["stop"]:
        raise SystemExit("the stopping set was declared again: run the training's `reread` first")
    if p4.fingerprint(tr.episodes("train")[:done]) != rec["trained_on"]:
        raise SystemExit("the training used a pair that has been dropped")
    return rec, tr.WEIGHTS / f"weights_{done}.pt"


def right(frm: Any, rows: list[dict[str, Any]], diff: np.ndarray) -> dict[str, Any]:
    """The accuracy, the mean over each pair's episodes, with the 95% t interval over the pairs."""
    pairs = ta.task_pairs(p4.TASK)
    first = np.array([r["correct"] == pairs[r["pair"]][0] for r in rows])
    ok = ((diff > 0) == first).astype(float)
    out: dict[str, Any] = wa.stat(wa.by_pair(ok, np.array([r["pair"] for r in rows])))
    return out


def scores(name: str, arm: str, reads: tuple[int, ...], keep: tuple[int, ...] = (),
           ) -> tuple[Any, list[dict[str, Any]], np.ndarray, dict[str, Any]]:  # fmt: skip
    """The score of each pair's first word less its second, after each iteration in `reads`, for
    every episode of the read half, from the trained weights."""
    rec, weights = trained()
    tr.hold()
    _, frm, rows = p4.read_half()
    model, low, _ = tr.ready()
    tr.put(low, torch.load(weights, map_location="cpu", weights_only=True))
    partial, kept = tr.WEIGHTS / f"{name}_partial.npz", tr.WEIGHTS / f"{name}_states.npy"
    diff, spent = np.full((len(rows), len(reads)), np.nan), 0.0
    if going := partial.exists():
        old = np.load(partial)
        if str(old["trained_on"]) != rec["trained_on"]:
            raise SystemExit(f"{partial.name} was made from other weights")
        diff, spent = old["diff"], float(old["spent"])
    states = None
    if keep:
        shape = (len(rows), len(keep), int(model.config.n_embd))
        mode: Any = "r+" if going else "w+"
        states = np.lib.format.open_memmap(kept, mode=mode, dtype=np.float16, shape=shape)
    pairs, every, t = ta.task_pairs(p4.TASK), p4.batches(rows), tr.clock()

    def save() -> None:
        if states is not None:
            states.flush()
        new = partial.with_name(f"{name}_new.npz")
        np.savez(new, diff=diff, spent=spent + tr.clock() - t, trained_on=rec["trained_on"])
        new.replace(partial)

    for k, part in enumerate(every):
        if not np.isnan(diff[part]).any():
            continue
        tr.hold(save)
        with torch.no_grad():
            got = p4.passes(model, rows, part, reads, arm=arm, keep=keep)
        for j, i in enumerate(part):
            a, b = pairs[rows[i]["pair"]]
            for c, n in enumerate(reads):
                one = got["scores"][n][j : j + 1]
                diff[i, c] = float(wa.difference(one, frm.words[a], frm.words[b])[0])
            if states is not None:
                states[i] = torch.stack([got["states"][n][j] for n in keep]).numpy()
        if k % 20 == 19 or k == len(every) - 1:
            save()
            print(time.strftime("%H:%M:%S"), "batch", k + 1, "of", len(every), flush=True)
    about = {
        "trained_episodes": tr.BLOCK * len(rec["blocks"]),
        "episodes": len(rows),
        "pass": "full, in Part 4's batches",
        "passes_s": round(spent + tr.clock() - t, 1),
        "paused_s": round(sum(tr.WAITED), 1),
    }
    return frm, rows, diff, about


def once(name: str) -> None:
    if (p4.OUT / f"part5b_{name}.json").exists():
        raise SystemExit(f"{name} is read once, and it has been")


def gate2() -> dict[str, Any]:
    once("gate2")
    frm, rows, diff, about = scores("gate2", "open", (p4.GATE2_STEPS,))
    acc = right(frm, rows, diff[:, 0])
    return {
        "decision": "D-498 item 1, D-503",
        "gate": 2,
        "iterations": p4.GATE2_STEPS,
        "accuracy": acc,
        "passes": acc["interval"][0] >= p4.GATE2_BAR,
        "bar": "lower end at or above 0.90",
    } | about


def gate3() -> dict[str, Any]:
    once("gate3")
    path = p4.OUT / "part5b_gate2.json"
    if not path.exists() or not json.loads(path.read_text(encoding="utf-8"))["passes"]:
        raise SystemExit("gate 3 runs only once gate 2 has passed")
    frm, rows, diff, about = scores("gate3", "cut", before.READS, before.KEEP)
    acc = right(frm, rows, diff[:, 0])
    margin = {"value": acc["value"] - 0.5, "interval": [x - 0.5 for x in acc["interval"]]}
    return {
        "decision": "D-498 item 1, D-503",
        "gate": 3,
        "iterations": before.READS[0],
        "margin": margin,
        "passes": margin["interval"][0] >= GATE3_BAR,
        "bar": "lower end at or above 0.10",
        "kept_and_not_read": "the waits of 8, 16, 32 and 48, and the slot's states",
    } | about


if __name__ == "__main__":
    steps = {"gate2": gate2, "gate3": gate3}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    record = steps[sys.argv[1]]()
    (p4.OUT / f"part5b_{sys.argv[1]}.json").write_text(
        json.dumps(record, indent=1) + "\n", encoding="utf-8"
    )
    print(json.dumps(record, indent=1), flush=True)
