"""The simulation layer's networks and their training (docs/bio/2027-01-01_simulation_layer_spec.md,
D-515 item 3, D-516 item b).

    uv run python scripts/bio/sim_networks.py timing
    uv run python scripts/bio/sim_networks.py train TASK SEED

TASK is mouse or monkey. A leaky network of 256 softplus units in the form of Driscoll, Shenoy and
Sussillo 2024, h(t+1) = (1 - g) h(t) + g softplus(W_rec h(t) + W_in u(t) + b + noise), g = 0.2,
with a step of 25 ms, trained by Adam on their masked squared error. `timing` runs 500 training
steps of each task and writes the projected time of the full run. `train` trains one network by the
spec's stopping rule and writes its weights under data/sim/ and its record under reports/bio/sim/.
"""

from __future__ import annotations

import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn

REPO = Path(__file__).resolve().parents[2]
WEIGHTS = REPO / "data" / "sim"
RECORDS = REPO / "reports" / "bio" / "sim"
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
CHECK_TRIALS = 512
PATIENCE = 10
MAX_STEPS = 200_000
TEST_TRIALS = 2048
TRAINED_SHARE = 0.90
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
    def __init__(self, seed: int) -> None:
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        self.w_rec = nn.Parameter(DIAG * torch.eye(N_UNITS))
        self.w_in = nn.Parameter(torch.randn(N_UNITS, 3, generator=g) / math.sqrt(3))
        self.b = nn.Parameter(torch.zeros(N_UNITS))
        self.w_out = nn.Parameter(torch.randn(3, N_UNITS, generator=g) / math.sqrt(N_UNITS))
        self.b_out = nn.Parameter(torch.zeros(3))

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
        h = torch.zeros(n, N_UNITS)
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


def loss_of(net: LeakyRNN, b: Batch, rng: np.random.Generator) -> torch.Tensor:
    noise = torch.from_numpy((SIGMA_REC * rng.standard_normal((*b.u.shape[:2], N_UNITS))).astype(
        np.float32))  # fmt: skip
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
    strength = np.full(n, 1.6) if task == "mouse" else None
    b = make_batch(task, rng, n, strength=strength)
    noise = torch.from_numpy((SIGMA_REC * rng.standard_normal((*b.u.shape[:2], N_UNITS))).astype(
        np.float32))  # fmt: skip
    with torch.no_grad():
        z, _ = net(b.u, noise)
    return float(correct(task, z, b).mean())


def train(task: str, seed: int, *, max_steps: int = MAX_STEPS) -> dict[str, Any]:
    torch.manual_seed(seed)
    torch.set_num_threads(THREADS)
    rng = np.random.default_rng(TRIAL_SEEDS[task] + seed)
    check_rng = np.random.default_rng([TRIAL_SEEDS[task] + seed, 1])
    net = LeakyRNN(seed)
    opt = torch.optim.Adam(net.parameters(), lr=LR, betas=(0.9, 0.999))
    best, since, history = math.inf, 0, []
    t0 = time.time()
    step = 0
    best_state = {k: v.detach().clone() for k, v in net.state_dict().items()}
    while step < max_steps:
        b = make_batch(task, rng, BATCH)
        loss = loss_of(net, b, rng)
        opt.zero_grad()
        loss.backward()  # type: ignore[no-untyped-call]
        opt.step()
        step += 1
        if step % CHECK_EVERY == 0:
            with torch.no_grad():
                cb = make_batch(task, check_rng, CHECK_TRIALS)
                check = float(loss_of(net, cb, check_rng))
            history.append({"step": step, "loss": check, "seconds": round(time.time() - t0, 1)})
            if check < best:
                best, since = check, 0
                best_state = {k: v.detach().clone() for k, v in net.state_dict().items()}
            else:
                since += 1
            print(task, seed, step, f"{check:.5f}", f"{time.time() - t0:.0f} s", flush=True)
            if since >= PATIENCE:
                break
    net.load_state_dict(best_state)
    share = share_correct(
        task, net, np.random.default_rng([TRIAL_SEEDS[task] + seed, 2]), TEST_TRIALS
    )
    return {"task": task, "seed": seed, "steps": step, "best_check_loss": best,
            "seconds": round(time.time() - t0, 1), "share_correct_full_strength": share,
            "trained": share >= TRAINED_SHARE, "history": history, "net": net}  # fmt: skip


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


def run_train(task: str, seed: str) -> int:
    rec = train(task, int(seed))
    net = rec.pop("net")
    WEIGHTS.mkdir(parents=True, exist_ok=True)
    torch.save(net.state_dict(), WEIGHTS / f"{task}_seed{seed}.pt")
    RECORDS.mkdir(parents=True, exist_ok=True)
    (RECORDS / f"train_{task}_seed{seed}.json").write_text(json.dumps(rec, indent=1) + "\n",
                                                          encoding="utf-8")  # fmt: skip
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["timing"]:
        raise SystemExit(run_timing())
    if len(sys.argv) == 4 and sys.argv[1] == "train" and sys.argv[2] in TRIAL_SEEDS:
        raise SystemExit(run_train(sys.argv[2], sys.argv[3]))
    raise SystemExit(str(__doc__))
