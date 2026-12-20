"""Part 5b's fine-tune of Huginn on the rule task (`docs/lm/2026-12-20_part5b_spec.md`).

It runs on the Mac, in blocks under 4 hours (D-499 item 1), on mains or on battery (D-502).

    uv run python scripts/lm/wait_axes_part5b_train.py step    # gate 1: one step's memory and time
    uv run python scripts/lm/wait_axes_part5b_train.py block   # the next 2,000 episodes and a check
    uv run python scripts/lm/wait_axes_part5b_train.py again   # sets a training aside, after a drop
    uv run python scripts/lm/wait_axes_part5b_train.py reread  # the checks on a new stopping set

`step` takes two training steps on the longest wait, keeps the second one's numbers and throws the
weights away. `block` goes on from the last saved step and refuses to run once a check has stopped
the training. It saves every 500 episodes, and stops there if a pair has been dropped. Off mains
with less than 30% of charge it saves and waits, and goes on once the Mac is on mains. After a drop
the data are declared again, and `block` goes on only if the episodes trained on so far are
unchanged. If they are not, training has used the dropped pair and starts again from the beginning
(D-500), with the earlier weights and record set aside by `again`. After a drop among the 30
stopping pairs training does not start again. `reread` reads every earlier check again on the new
set, from the weights saved at it, and keeps the earlier reading beside it, and `block` refuses
until that is done (D-501). Part 4's halves are not loaded here.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wait_axes_part4 as p4
import wait_axes_part5b_data as data

from intention.lm import huginn as hg
from intention.lm import huginn_train as ht

SEED, RANK, RATE, CLIP = data.SEED, 16, 1e-4, 1.0
BLOCK, LIMIT, BAR, SAVE = 2000, 12_000, 0.95, 500
FLOOR = 30  # the least charge, in percent, at which it goes on without mains
WEIGHTS = data.DATA
WAITED: list[float] = []  # the seconds of each wait for mains
SIZE = 2 * data.PER_BATCH


def episodes(name: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = json.loads((data.DATA / f"{name}.json").read_text("utf-8"))
    if p4.fingerprint(rows) != declared()[name]:
        raise SystemExit(f"the {name} episodes are not the declared ones")
    return rows


def scores(model: Any, part: list[dict[str, Any]], wait: int) -> torch.Tensor:
    """The slot's scores for one batch at a wait, under the cut."""
    dev = model.transformer.wte.weight.device
    lengths = [len(r["ids"]) for r in part]
    ids = torch.full((len(part), max(lengths)), int(model.config.pad_token_id), dtype=torch.long)
    for j, r in enumerate(part):
        ids[j, : lengths[j]] = torch.tensor(r["ids"])
    state = hg.start(model, lengths, [r["seed"] for r in part], max(lengths))
    return ht.scores_at(
        model,
        ids.to(dev),
        torch.tensor(lengths, device=dev) - 1,
        torch.tensor([r["word"] for r in part], device=dev),
        state,
        hg.OPEN_STEPS + wait,
    )


def declared() -> dict[str, str]:
    """The declared fingerprints, once every dropped pair has been replaced (D-500)."""
    rec = json.loads(data.DECLARED.read_text(encoding="utf-8"))
    if len(data.dropped()) != len(rec.get("dropped", [])):
        raise SystemExit("a pair was dropped, and the episodes have to be declared again")
    if any(rec["checks_against_both_halves_words"].values()):
        raise SystemExit("a check against both halves' words is not at 0")
    out: dict[str, str] = rec["fingerprints"]
    return out


def may_go_on(began: dict[str, str] | None = None) -> None:
    """D-500 and D-502."""
    if began is not None and declared() != began:
        raise SystemExit("a pair was dropped, and the episodes were declared again")
    hold()


def low() -> bool:
    """Whether the Mac is off mains with less charge than FLOOR."""
    power = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, check=True)
    charge = re.search(r"(\d+)%", power.stdout)
    return "AC Power" not in power.stdout and charge is not None and int(charge[1]) < FLOOR


def hold(keep: Callable[[], None] | None = None) -> None:
    """Off mains and low on charge, saves through `keep` and waits until the Mac is on mains."""
    if not low():
        return
    t = time.monotonic()
    if keep is not None:
        keep()
    print(time.strftime("%H:%M:%S"), f"paused below {FLOOR}% off mains", flush=True)
    while low():
        time.sleep(30)
    WAITED.append(time.monotonic() - t)
    print(time.strftime("%H:%M:%S"), "going on", flush=True)


def clock() -> float:
    """Seconds that leave out the waits for mains and any sleep of the Mac."""
    return time.monotonic() - sum(WAITED)


def ready() -> tuple[Any, dict[str, torch.nn.Parameter], torch.optim.Optimizer]:
    _, model, _ = p4.load()
    hg.dense_attention(model)
    weights = ht.add_low_rank(model, RANK, SEED)
    return model, weights, torch.optim.AdamW(weights.values(), lr=RATE)


def one_step(model: Any, weights: dict[str, torch.nn.Parameter], opt: torch.optim.Optimizer,
             part: list[dict[str, Any]], wait: int) -> tuple[float, float]:  # fmt: skip
    """One step on the answer token's loss. Returns the loss and the gradient's size before it is
    held to CLIP, and stops if either is not a number."""
    opt.zero_grad(set_to_none=True)
    got = scores(model, part, wait)
    loss = torch.nn.functional.cross_entropy(
        got, torch.tensor([r["answer"] for r in part], device=got.device)
    )
    loss.backward()  # type: ignore[no-untyped-call]
    size = torch.nn.utils.clip_grad_norm_(weights.values(), CLIP)
    if not (torch.isfinite(loss) and torch.isfinite(size)):
        raise SystemExit("the loss or the gradient is not a number")
    opt.step()
    return float(loss.detach()), float(size)


def check(model: Any, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """The share of the 240 stop episodes in which the answer scores above the cue word, at the
    waits drawn for them, in the same batches every time."""
    right = top = 0
    with torch.no_grad():
        for k in range(0, len(rows), SIZE):
            hold()
            part = rows[k : k + SIZE]
            got = scores(model, part, part[0]["wait"]).cpu()
            for j, r in enumerate(part):
                right += int(got[j, r["answer"]] > got[j, r["other"]])
                top += int(got[j].argmax()) == r["answer"]
    return {"episodes": len(rows), "correct": right / len(rows), "answer_is_top": top / len(rows)}


def step() -> dict[str, Any]:
    may_go_on()
    rows = episodes("train")
    model, weights, opt = ready()
    part = max((rows[k : k + SIZE] for k in range(0, len(rows), SIZE)),
               key=lambda b: max(len(r["ids"]) for r in b))  # fmt: skip
    took = []
    for _ in range(2):
        torch.mps.synchronize()
        t = time.time()
        one_step(model, weights, opt, part, data.WAITS[1])
        torch.mps.synchronize()
        took.append(time.time() - t)
    return {
        "decision": "D-498 item 1, D-499",
        "gate": 1,
        "weights_trained": sum(p.numel() for p in weights.values()),
        "wait": data.WAITS[1],
        "seconds_a_step": [round(t, 1) for t in took],
        "seconds_an_episode": round(took[1] / SIZE, 2),
        "gpu_gb_held": round(torch.mps.driver_allocated_memory() / 1e9, 2),
        "gpu_gb_allowed": round(torch.mps.recommended_max_memory() / 1e9, 2),
        "weights_thrown_away": True,
    }


def saved(rec: dict[str, Any], done: int, every: list[dict[str, Any]], began: dict[str, str],
          ) -> tuple[int, dict[str, Any] | None]:  # fmt: skip
    """How far into the next block the training has come, and what was saved there. Refuses where a
    dropped pair was used (D-500)."""
    at, seen, old = 0, rec.get("trained_on"), None
    partial = WEIGHTS / "weights_partial.pt"
    if partial.exists():
        got = torch.load(partial, map_location="cpu", weights_only=True)
        if got["after"] == done:
            at, seen, old = got["at"], got["trained_on"], got
    if old is None and done:
        old = torch.load(WEIGHTS / f"weights_{done}.pt", map_location="cpu", weights_only=True)
    if seen is not None and p4.fingerprint(every[: done + at]) != seen:
        raise SystemExit("training has used a dropped pair, so it starts again: run `again` first")
    return at, old


def record() -> dict[str, Any]:
    path = p4.OUT / "part5b_training.json"
    if not path.exists():
        return {"decision": "D-498 item 1, D-499 to D-501", "seed": SEED, "blocks": []}
    rec: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return rec


def says(rec: dict[str, Any]) -> str | None:
    shares = [b["check"]["correct"] for b in rec["blocks"]]
    return ht.stops(shares, BLOCK * len(shares), bar=BAR, limit=LIMIT)


def put(weights: dict[str, torch.nn.Parameter], old: dict[str, Any]) -> None:
    for what, p in weights.items():
        p.data.copy_(old["weights"][what])


def reread() -> dict[str, Any]:
    """D-501: every check again on the newly declared stopping set, each from its own weights."""
    rec, began = record(), declared()
    if not rec["blocks"] or rec["stop_episodes"] == began["stop"]:
        raise SystemExit("the checks were read on the declared stopping set")
    may_go_on(began)
    saved(rec, BLOCK * len(rec["blocks"]), episodes("train"), began)
    rows = episodes("stop")
    model, weights, _ = ready()
    for b in rec["blocks"]:
        path = WEIGHTS / f"weights_{b['episodes']}.pt"
        put(weights, torch.load(path, map_location="cpu", weights_only=True))
        earlier = b["check"] | {"stop_episodes": rec["stop_episodes"]}
        b["earlier_checks"] = [*b.get("earlier_checks", []), earlier]
        b["check"] = check(model, rows)
    rec["stop_episodes"] = began["stop"]
    rec["said"] = says(rec)
    return rec


def block() -> dict[str, Any]:
    rec, began = record(), declared()
    if rec["blocks"] and rec["stop_episodes"] != began["stop"]:
        raise SystemExit("the stopping set was declared again: run `reread` first")
    if said := says(rec):
        raise SystemExit(f"the training has stopped: {said}")
    done = BLOCK * len(rec["blocks"])
    may_go_on(began)
    every, stop_rows = episodes("train"), episodes("stop")
    rows = every[done : done + BLOCK]
    partial = WEIGHTS / "weights_partial.pt"
    at, old = saved(rec, done, every, began)
    model, weights, opt = ready()
    log: list[tuple[float, float]] = []
    trained = 0.0
    if old is not None:
        put(weights, old)
        opt.load_state_dict(old["optimiser"])
        if at:
            log, trained = [tuple(x) for x in old["log"]], old["trained"]
            print("going on from episode", done + at, flush=True)

    def save(to: Path, **more: Any) -> None:
        kept = {"weights": {k: p.detach().cpu() for k, p in weights.items()},
                "optimiser": opt.state_dict()}  # fmt: skip
        torch.save(kept | more, to.with_suffix(".new"))
        to.with_suffix(".new").replace(to)

    def keep() -> None:
        save(partial, after=done, at=here, log=log, trained=trained + clock() - t,
             trained_on=p4.fingerprint(every[: done + here]))  # fmt: skip

    t, here = clock(), at
    for k in range(at, len(rows), SIZE):
        part = rows[k : k + SIZE]
        log.append(one_step(model, weights, opt, part, part[0]["wait"]))
        here = k + SIZE
        if here % 200 == 0:
            last = [x for x, _ in log[-25:]]
            print(time.strftime("%H:%M:%S"), done + here, "loss", round(sum(last) / len(last), 3),
                  flush=True)  # fmt: skip
        if here % SAVE < SIZE or here == len(rows):
            keep()
            may_go_on(began)
        hold(keep)
    trained += clock() - t
    done += len(rows)
    save(WEIGHTS / f"weights_{done}.pt")
    t = clock()
    checked = check(model, stop_rows)
    rec["blocks"].append(
        {
            "episodes": done,
            "loss_by_50_steps": [round(sum(x for x, _ in log[i : i + 50]) / len(log[i : i + 50]), 4)
                                 for i in range(0, len(log), 50)],
            "gradient_size_largest": round(max(g for _, g in log), 2),
            "steps_held_to_the_limit": sum(g > CLIP for _, g in log),
            "training_s": round(trained, 1),
            "check": checked,
            "check_s": round(clock() - t, 1),
            "paused_s": round(sum(WAITED), 1),
        }
    )  # fmt: skip
    rec["trained_on"], rec["stop_episodes"] = p4.fingerprint(every[:done]), began["stop"]
    rec["said"] = says(rec)
    return rec


def again() -> None:
    """Sets the weights and the record aside, unchanged, so that `block` starts from nothing."""
    to = WEIGHTS / f"set_aside_{len(list(WEIGHTS.glob('set_aside_*'))) + 1}"
    to.mkdir()
    for path in (*sorted(WEIGHTS.glob("weights_*.pt")), p4.OUT / "part5b_training.json"):
        if path.exists():
            path.replace(to / path.name)
            print("set aside", path.name, flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["again"]:
        again()
        raise SystemExit(0)
    steps = {"step": step, "block": block, "reread": reread}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    result = steps[sys.argv[1]]()
    name = "part5b_gate1.json" if sys.argv[1] == "step" else "part5b_training.json"
    (p4.OUT / name).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1), flush=True)
