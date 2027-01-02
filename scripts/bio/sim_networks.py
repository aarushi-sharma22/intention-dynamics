"""The simulation layer's networks and their training (docs/bio/2027-01-01_simulation_layer_spec.md,
D-515 item 3, D-516 item b, D-517 item 1).

    uv run python scripts/bio/sim_networks.py timing
    uv run python scripts/bio/sim_networks.py train TASK SEED
    uv run python scripts/bio/sim_networks.py train TASK SEED battery
    uv run python scripts/bio/sim_networks.py train TASK SEED block SECONDS

TASK is mouse or monkey. A leaky network of 256 softplus units in the form of Driscoll, Shenoy and
Sussillo 2024, h(t+1) = (1 - g) h(t) + g softplus(W_rec h(t) + W_in u(t) + b + noise), g = 0.2,
with a step of 25 ms, trained by Adam on their masked squared error. `timing` runs 500 training
steps of each task and writes the projected time of the full run. `train` trains one network for
one block by the spec's stopping rule, the bar of 90% correct at full strength on 2,048 new trials
met at two checks in a row, with a check every 500 steps and a cap of 200,000 steps. It saves a
checkpoint at every check and resumes from it, pauses when the block reaches 3.5 hours or the Mac
leaves mains power, and on stopping writes the weights under data/sim/ and the record under
reports/bio/sim/. It prints its status last: trained, cap, block or battery. With `battery`, on
Aarushi's word of 1 January, the block may run off mains but lasts at most 30 minutes and pauses
when the charge falls below 20%. With `block SECONDS` after the seed, the block on mains lasts at
most that long.

With SIM_VARIANT=noisy in the environment (spec sections 19 and 20, D-524), weights and records go
under data/sim/noisy/ and reports/bio/sim/noisy/, and each network's private unit noise is the
level its task's calibration record chose. Without it everything is as before.
"""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn

REPO = Path(__file__).resolve().parents[2]
VARIANT = os.environ.get("SIM_VARIANT", "")
if VARIANT not in ("", "noisy"):
    raise SystemExit(f"SIM_VARIANT is empty or noisy, not {VARIANT}")
WEIGHTS = REPO / "data" / "sim" / VARIANT  # an empty variant leaves the path as it is
RECORDS = REPO / "reports" / "bio" / "sim" / VARIANT
STEP_S = 0.025
N_UNITS = 256
GAMMA = 0.2
SIGMA_REC = 0.158
SIGMA_IN = math.sqrt(0.1)
DIAG = 0.8
LR = 1e-3
BATCH = 64
L2 = 1e-6
CHECK_EVERY = 500
TEST_TRIALS = 2048
CHUNK = 512
PASSES_TO_STOP = 2
MAX_STEPS = 200_000
TRAINED_SHARE = 0.90
BLOCK_S = 3.5 * 3600
BATTERY_BLOCK_S = 30 * 60
BATTERY_FLOOR = 20
GRACE = 4  # 100 ms of the response
FIX, SAMPLE, TARGET, RESPONSE = 20, 52, 4, 20
MOUSE_L = 68  # 1.7 s, Chen 2021
MONKEY_WAITS = (50, 62)  # 1.25 and 1.55 s, Monkey W
MONKEY_ANGLES = (45.0, 135.0, 225.0, 315.0)
TRIAL_SEEDS = {"mouse": 20270110, "monkey": 20270120}
THREADS = 3


@dataclass
class Batch:
    """Inputs (time, trial, 3), targets (time, trial, 3), loss weights (time, trial, 3), each
    trial's go step and its correct angle in radians."""

    u: torch.Tensor
    y: torch.Tensor
    w: torch.Tensor
    go: np.ndarray
    angle: np.ndarray


def make_batch(
    task: str,
    rng: np.random.Generator,
    n: int,
    *,
    waits: np.ndarray | None = None,
    strength: np.ndarray | None = None,
    angle_deg: np.ndarray | None = None,
) -> Batch:
    """A batch of the task's trials, drawn as in training unless waits, strengths or angles are
    given."""
    if task == "mouse":
        stim = SAMPLE
        if waits is None:
            waits = rng.integers(MOUSE_L // 2, MOUSE_L + 1, size=n)
        if strength is None:
            strength = rng.uniform(0.2, 1.6, size=n)
        if angle_deg is None:
            angle_deg = rng.choice([0.0, 180.0], size=n)
    else:
        stim = TARGET
        if waits is None:
            waits = rng.choice(MONKEY_WAITS, size=n)
        if strength is None:
            strength = np.ones(n)
        if angle_deg is None:
            angle_deg = rng.choice(MONKEY_ANGLES, size=n)
    waits = np.asarray(waits, dtype=int)
    go = FIX + stim + waits
    t_len = int(go.max()) + RESPONSE
    ang = np.deg2rad(np.asarray(angle_deg, dtype=float))
    u = np.zeros((t_len, n, 3), dtype=np.float32)
    y = np.zeros((t_len, n, 3), dtype=np.float32)
    w = np.zeros((t_len, n, 3), dtype=np.float32)
    steps = np.arange(t_len)[:, None]
    before_go = steps < go[None, :]
    in_stim = (steps >= FIX) & (steps < FIX + stim)
    resp = (steps >= go[None, :]) & (steps < go[None, :] + RESPONSE)
    graced = resp & (steps >= go[None, :] + GRACE)
    u[:, :, 0] = before_go
    u[:, :, 1] = in_stim * (strength * np.sin(ang))[None, :]
    u[:, :, 2] = in_stim * (strength * np.cos(ang))[None, :]
    y[:, :, 0] = before_go
    y[:, :, 1] = resp * np.sin(ang)[None, :]
    y[:, :, 2] = resp * np.cos(ang)[None, :]
    live = steps < (go[None, :] + RESPONSE)
    base = np.where(graced, 5.0, np.where(resp, 0.0, 1.0)) * live
    w[:, :, 0] = 2.0 * base
    w[:, :, 1] = base
    w[:, :, 2] = base
    u += (SIGMA_IN * rng.standard_normal(u.shape)).astype(np.float32) * live[:, :, None]
    return Batch(torch.from_numpy(u), torch.from_numpy(y), torch.from_numpy(w), go, ang)


class LeakyRNN(nn.Module):
    def __init__(self, seed: int, units: int = N_UNITS) -> None:
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        self.units = units
        self.w_rec = nn.Parameter(DIAG * torch.eye(units))
        self.w_in = nn.Parameter(torch.randn(units, 3, generator=g) / math.sqrt(3))
        self.b = nn.Parameter(torch.zeros(units))
        self.w_out = nn.Parameter(torch.randn(3, units, generator=g) / math.sqrt(units))
        self.b_out = nn.Parameter(torch.zeros(3))
        self.sigma_rec = SIGMA_REC  # the private noise on each unit's input, not a weight

    def forward(
        self,
        u: torch.Tensor,
        noise: torch.Tensor,
        *,
        silence: torch.Tensor | None = None,
        push: torch.Tensor | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Outputs (time, trial, 3) and states (time, trial, units). silence is a (time, trial,
        units) mask of 0 for silenced units, push a (time, trial, units) input added inside."""
        t_len, n, _ = u.shape
        h = torch.zeros(n, self.units)
        drive_in = u @ self.w_in.T + self.b
        hs = []
        for t in range(t_len):
            x = h @ self.w_rec.T + drive_in[t] + noise[t]
            if push is not None:
                x = x + push[t]
            h = (1 - GAMMA) * h + GAMMA * nn.functional.softplus(x)
            if silence is not None:
                h = h * silence[t]
            hs.append(h)
        states = torch.stack(hs)
        return states @ self.w_out.T + self.b_out, states


def noise_for(net: LeakyRNN, b: Batch, rng: np.random.Generator) -> torch.Tensor:
    shape = (*b.u.shape[:2], net.units)
    return torch.from_numpy((net.sigma_rec * rng.standard_normal(shape)).astype(np.float32))


def sigma_for(task: str) -> float:
    """The task's private unit noise: Driscoll's 0.158, or with SIM_VARIANT=noisy the level its
    calibration record chose."""
    if not VARIANT:
        return SIGMA_REC
    rec = json.loads((RECORDS / f"calibration_{task}.json").read_text(encoding="utf-8"))
    return float(rec["chosen_sigma"])


def loss_of(net: LeakyRNN, b: Batch, rng: np.random.Generator) -> torch.Tensor:
    noise = noise_for(net, b, rng)
    z, h = net(b.u, noise)
    mse = (b.w * (z - b.y) ** 2).sum() / b.w.sum()
    reg = L2 * (h**2).mean()
    for p in (net.w_rec, net.w_in, net.w_out):
        reg = reg + L2 * (p**2).sum()
    out: torch.Tensor = mse + reg
    return out


def response_angle(z: torch.Tensor, go: np.ndarray) -> np.ndarray:
    """Each trial's response angle, from the mean response output after the grace."""
    out = np.empty(go.size)
    zz = z.detach().numpy()
    for i, g in enumerate(go):
        seg = zz[g + GRACE : g + RESPONSE, i, 1:]
        s, c = seg.mean(axis=0)
        out[i] = math.atan2(s, c)
    return out


def correct(task: str, z: torch.Tensor, b: Batch) -> np.ndarray:
    tol = math.pi / 2 if task == "mouse" else math.pi / 10
    diff = np.angle(np.exp(1j * (response_angle(z, b.go) - b.angle)))
    ok: np.ndarray = np.abs(diff) < tol
    return ok


def share_correct(task: str, net: LeakyRNN, rng: np.random.Generator, n: int) -> float:
    """The share correct at full strength on n new trials, taken in chunks of 512."""
    hits = []
    for start in range(0, n, CHUNK):
        m = min(CHUNK, n - start)
        strength = np.full(m, 1.6) if task == "mouse" else None
        b = make_batch(task, rng, m, strength=strength)
        with torch.no_grad():
            z, _ = net(b.u, noise_for(net, b, rng))
        hits.append(correct(task, z, b))
    return float(np.concatenate(hits).mean())


def on_mains() -> bool:
    """Whether the Mac draws from mains power, from pmset."""
    out = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, check=False)
    return "AC Power" in out.stdout


def charge_ok(text: str | None = None) -> bool:
    """On mains, or on battery with a charge of at least BATTERY_FLOOR percent, from pmset."""
    if text is None:
        text = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True,
                              check=False).stdout  # fmt: skip
    if "AC Power" in text:
        return True
    m = re.search(r"(\d+)%", text)
    return m is not None and int(m.group(1)) >= BATTERY_FLOOR


def train(
    task: str,
    seed: int,
    *,
    ckpt: Path,
    units: int = N_UNITS,
    max_steps: int = MAX_STEPS,
    check_every: int = CHECK_EVERY,
    test_trials: int = TEST_TRIALS,
    block_s: float = BLOCK_S,
    power: Callable[[], bool] = on_mains,
    sigma_rec: float = SIGMA_REC,
) -> dict[str, Any]:
    """One block of one network's training, resumed from its checkpoint if there is one. The
    status is trained when the bar is met at two checks in a row, cap at the step cap, block when
    the block's time is reached and battery when the Mac leaves mains power."""
    torch.set_num_threads(THREADS)
    torch.manual_seed(seed)
    net = LeakyRNN(seed, units)
    net.sigma_rec = sigma_rec
    opt = torch.optim.Adam(net.parameters(), lr=LR, betas=(0.9, 0.999))
    rng = np.random.default_rng(TRIAL_SEEDS[task] + seed)
    check_rng = np.random.default_rng([TRIAL_SEEDS[task] + seed, 1])
    state: dict[str, Any] = {"step": 0, "passes": 0, "history": [], "seconds": 0.0, "blocks": 0}
    if ckpt.exists():
        saved = torch.load(ckpt, weights_only=False)
        net.load_state_dict(saved["net"])
        opt.load_state_dict(saved["opt"])
        rng.bit_generator.state = saved["rng"]
        check_rng.bit_generator.state = saved["check_rng"]
        torch.set_rng_state(saved["torch_rng"])
        state = saved["state"]
    state["blocks"] += 1
    t0 = time.time()
    status = "cap" if state["step"] >= max_steps else ""
    if not status and not power():
        status = "battery"
    while not status:
        b = make_batch(task, rng, BATCH)
        loss = loss_of(net, b, rng)
        opt.zero_grad()
        loss.backward()  # type: ignore[no-untyped-call]
        opt.step()
        state["step"] += 1
        if state["step"] % check_every:
            continue
        share = share_correct(task, net, check_rng, test_trials)
        state["passes"] = state["passes"] + 1 if share >= TRAINED_SHARE else 0
        elapsed = state["seconds"] + time.time() - t0
        state["history"].append({"step": state["step"], "share": share,
                                 "train_loss": round(float(loss.detach()), 6),
                                 "seconds": round(elapsed, 1)})  # fmt: skip
        print(task, seed, state["step"], f"{share:.4f}", f"{elapsed:.0f} s", flush=True)
        if state["passes"] >= PASSES_TO_STOP:
            status = "trained"
        elif state["step"] >= max_steps:
            status = "cap"
        elif time.time() - t0 >= block_s:
            status = "block"
        elif not power():
            status = "battery"
        saved_state = {**state, "seconds": elapsed}
        ckpt.parent.mkdir(parents=True, exist_ok=True)
        torch.save({"net": net.state_dict(), "opt": opt.state_dict(),
                    "rng": rng.bit_generator.state, "check_rng": check_rng.bit_generator.state,
                    "torch_rng": torch.get_rng_state(), "state": saved_state},
                   ckpt)  # fmt: skip
    if status in ("block", "battery") or not state["history"]:
        return {"status": status, "step": state["step"], "net": net}
    state["seconds"] = state["history"][-1]["seconds"]
    final = share_correct(
        task, net, np.random.default_rng([TRIAL_SEEDS[task] + seed, 2]), test_trials
    )
    return {"task": task, "seed": seed, "status": status, "steps": state["step"],
            "hours": round(state["seconds"] / 3600, 3), "blocks": state["blocks"],
            "sigma_rec": sigma_rec,
            "trained": status == "trained", "share_correct_final_test": final,
            "history": state["history"], "net": net}  # fmt: skip


def run_timing() -> int:
    out: dict[str, Any] = {"steps": 500, "threads": THREADS, "batch": BATCH, "units": N_UNITS}
    for task in ("mouse", "monkey"):
        torch.set_num_threads(THREADS)
        rng = np.random.default_rng([TRIAL_SEEDS[task], 9])
        net = LeakyRNN(99)
        opt = torch.optim.Adam(net.parameters(), lr=LR)
        t0 = time.time()
        losses = []
        for step in range(500):
            b = make_batch(task, rng, BATCH)
            loss = loss_of(net, b, rng)
            opt.zero_grad()
            loss.backward()  # type: ignore[no-untyped-call]
            opt.step()
            if step % 100 == 99:
                losses.append(round(float(loss), 5))
                print(task, step + 1, losses[-1], f"{time.time() - t0:.1f} s", flush=True)
        sec = (time.time() - t0) / 500
        share = share_correct(task, net, np.random.default_rng([TRIAL_SEEDS[task], 8]), 512)
        out[task] = {"seconds_a_step": round(sec, 4), "loss_every_100": losses,
                     "share_correct_after_500": share}  # fmt: skip
    RECORDS.mkdir(parents=True, exist_ok=True)
    (RECORDS / "timing.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out), flush=True)
    return 0


def run_train(task: str, seed: str, *, battery: bool = False, block_s: float = BLOCK_S) -> int:
    ckpt = WEIGHTS / f"checkpoint_{task}_seed{seed}.pt"
    sigma = sigma_for(task)
    if battery:
        rec = train(task, int(seed), ckpt=ckpt, block_s=BATTERY_BLOCK_S, power=charge_ok,
                    sigma_rec=sigma)  # fmt: skip
    else:
        rec = train(task, int(seed), ckpt=ckpt, block_s=block_s, sigma_rec=sigma)
    net = rec.pop("net")
    if rec["status"] in ("trained", "cap"):
        WEIGHTS.mkdir(parents=True, exist_ok=True)
        torch.save(net.state_dict(), WEIGHTS / f"{task}_seed{seed}.pt")
        RECORDS.mkdir(parents=True, exist_ok=True)
        (RECORDS / f"train_{task}_seed{seed}.json").write_text(
            json.dumps(rec, indent=1) + "\n", encoding="utf-8"
        )
    print("status", rec["status"], rec.get("steps", rec.get("step")), flush=True)
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["timing"]:
        raise SystemExit(run_timing())
    if len(sys.argv) == 4 and sys.argv[1] == "train" and sys.argv[2] in TRIAL_SEEDS:
        raise SystemExit(run_train(sys.argv[2], sys.argv[3]))
    if sys.argv[1:2] == ["train"] and sys.argv[4:] == ["battery"] and sys.argv[2] in TRIAL_SEEDS:
        raise SystemExit(run_train(sys.argv[2], sys.argv[3], battery=True))
    if len(sys.argv) == 6 and sys.argv[1] == "train" and sys.argv[4] == "block":
        raise SystemExit(run_train(sys.argv[2], sys.argv[3], block_s=float(sys.argv[5])))
    raise SystemExit(str(__doc__))
