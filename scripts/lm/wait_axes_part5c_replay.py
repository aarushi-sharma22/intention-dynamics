"""Part 5c's two replays of Part 5b's first 50 steps (`docs/lm/2026-12-20_part5c_spec.md`, D-505).

    uv run python scripts/lm/wait_axes_part5c_replay.py plain    # as Part 5b ran
    uv run python scripts/lm/wait_axes_part5c_replay.py warmup   # with the rising learning rate

Each starts from the pretrained model with the adapters as Part 5b drew them, takes Part 5b's first
50 steps on the same batches, records each part's share of the squared gradient at every step and
throws the weights away. Each is read once, on mains alone (D-504). `plain` is checked against
block one's log and stops at its first step if that is more than 1% away, and `warmup` runs only
after `plain` has. No check is read and Part 4's halves are not loaded.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wait_axes_part4 as p4
import wait_axes_part5b_train as tr

STEPS, READ, BAR, RISE, NEAR = 50, (26, 50), 0.01, 100, 0.01
PARTS = ("prelude", "core", "coda")
SAVED = tr.WEIGHTS / "block1_end_with_step_log.pt"
BLOCK_ONE = p4.OUT / "part5b_block1_gradients.json"
OUT = p4.OUT / "part5c_replay.json"


def rate(arm: str, k: int) -> float:
    """The learning rate at step k, counted from 1: Part 5b's, or one rising in a straight line
    from a hundredth of it at step 1 to all of it at step RISE."""
    return tr.RATE if arm == "plain" else tr.RATE * min(k, RISE) / RISE


def squares(weights: dict[str, torch.nn.Parameter]) -> dict[str, float]:
    """The sum of the squared gradients, by part and by layer, before any scaling."""
    out: dict[str, float] = {}
    for name, p in weights.items():
        if p.grad is None:
            raise SystemExit(f"{name} has no gradient")
        s = float(torch.linalg.vector_norm(p.grad.float()) ** 2)
        for g in (name.split(".")[0], ".".join(name.split(".")[:2])):
            out[g] = out.get(g, 0.0) + s
    return out


def one(model: Any, weights: dict[str, torch.nn.Parameter], opt: torch.optim.Optimizer,
        part: list[dict[str, Any]], wait: int,
        ) -> tuple[float, float, dict[str, float]]:  # fmt: skip
    """Part 5b's step, `tr.one_step`, with the squared gradients read before the scaling."""
    opt.zero_grad(set_to_none=True)
    got = tr.scores(model, part, wait)
    loss = torch.nn.functional.cross_entropy(
        got, torch.tensor([r["answer"] for r in part], device=got.device)
    )
    loss.backward()  # type: ignore[no-untyped-call]
    split = squares(weights)
    size = torch.nn.utils.clip_grad_norm_(weights.values(), tr.CLIP)
    if not (torch.isfinite(loss) and torch.isfinite(size)):
        raise SystemExit("the loss or the gradient is not a number")
    if abs(sum(split[g] for g in PARTS) ** 0.5 - float(size)) > 1e-3 * float(size):
        raise SystemExit("the parts' squares do not add up to the whole length")
    opt.step()
    return float(loss.detach()), float(size), split


def shares(split: dict[str, float]) -> dict[str, float]:
    total = sum(split[g] for g in PARTS)
    return {g: split[g] / total for g in split}


def over(rows: list[dict[str, Any]]) -> dict[str, float]:
    """Each part's share over steps READ, the mean of its share at each of them."""
    got = rows[READ[0] - 1 : READ[1]]
    return {g: sum(r["share"][g] for r in got) / len(got) for g in got[0]["share"]}


def says(arms: dict[str, Any]) -> str | None:
    """What D-505 reads from the two replays."""
    if "plain" not in arms or "warmup" not in arms:
        return None
    if arms["plain"]["core_over_steps_26_to_50"] >= BAR:
        return "the reason is not borne out: nothing trains, and the part returns for a ruling"
    if arms["warmup"]["core_over_steps_26_to_50"] >= BAR:
        return "warmup is adopted for training"
    return "warmup is not adopted"


def record() -> dict[str, Any]:
    if OUT.exists():
        rec: dict[str, Any] = json.loads(OUT.read_text(encoding="utf-8"))
        return rec
    return {"decision": "D-505", "bar": {"part": "core", "steps": list(READ), "share": BAR},
            "arms": {}, "says": None}  # fmt: skip


def log() -> list[list[float]]:
    """Block one's loss and whole length at each step, from the file the gradients record read."""
    want = json.loads(BLOCK_ONE.read_text(encoding="utf-8"))["source"]
    if f"sha256:{hashlib.sha256(SAVED.read_bytes()).hexdigest()}" != want:
        raise SystemExit("block one's saved log is not the one its gradients record read")
    got: list[list[float]] = torch.load(SAVED, map_location="cpu", weights_only=True)["log"]
    return [list(x) for x in got[:STEPS]]


def replay(arm: str) -> dict[str, Any]:
    rec = record()
    if arm in rec["arms"]:
        raise SystemExit(f"the {arm} replay has been read")
    if arm == "warmup" and "plain" not in rec["arms"]:
        raise SystemExit("the plain replay runs first")
    tr.may_go_on(tr.declared())
    before = log()
    rows = tr.episodes("train")[: STEPS * tr.SIZE]
    model, weights, opt = tr.ready()
    out: list[dict[str, Any]] = []
    began = time.monotonic()
    for k in range(1, STEPS + 1):
        tr.hold()
        part = rows[(k - 1) * tr.SIZE : k * tr.SIZE]
        for g in opt.param_groups:
            g["lr"] = rate(arm, k)
        loss, size, split = one(model, weights, opt, part, part[0]["wait"])
        out.append({"step": k, "wait": part[0]["wait"], "rate": rate(arm, k), "loss": loss,
                    "length": size, "share": shares(split)})  # fmt: skip
        print(time.strftime("%H:%M:%S"), arm, k, "loss", round(loss, 3), "length",
              round(size, 1), "core", f"{out[-1]['share']['core']:.2g}", flush=True)  # fmt: skip
        if arm == "plain" and k == 1 and abs(size / before[0][1] - 1) > NEAR:
            raise SystemExit(f"step 1's length is {size:.2f}, not block one's {before[0][1]:.2f}")
    got: dict[str, Any] = {
        "steps": out,
        "over_steps_26_to_50": over(out),
        "core_over_steps_26_to_50": over(out)["core"],
        "seconds": round(time.monotonic() - began - sum(tr.WAITED), 1),
    }
    if arm == "plain":
        got["against_block_one"] = {
            "step_1_length": [out[0]["length"], before[0][1]],
            "largest_relative_difference_loss": max(
                abs(r["loss"] / b[0] - 1) for r, b in zip(out, before, strict=True)
            ),
            "largest_relative_difference_length": max(
                abs(r["length"] / b[1] - 1) for r, b in zip(out, before, strict=True)
            ),
        }
    rec["arms"][arm] = got
    rec["says"] = says(rec["arms"])
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return rec


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in {"plain", "warmup"}:
        raise SystemExit(__doc__)
    rec = replay(sys.argv[1])
    arm = rec["arms"][sys.argv[1]]
    print(json.dumps({k: v for k, v in arm.items() if k != "steps"} | {"says": rec["says"]},
                     indent=1))  # fmt: skip


if __name__ == "__main__":
    main()
