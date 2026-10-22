"""The ball, the trial, the cue and the push (Stage 1 brief, sections 2.1 and 2.3, D-84).

The ball's position z moves under dz = [-U'(z, t) + c(t) + p(t)] dt + sigma dW, integrated
by Euler-Maruyama at ``dt_s`` from sample onset to the go cue, with reflecting walls at
+-z_bound. A trial starts at z0 drawn from N(0, z0_sd^2). The cue is +c0 on right trials and
-c0 on left trials during the sample period and zero in the delay, except in the
cue-driven rival, where it stays on. Silencing is the push p(t) = -g r(t) z on a stated
fraction of trials, equal by side, with r(t) the protocol's profile: one at full strength,
then falling linearly to zero over the ramp.

Everything is recorded as ground truth: the trajectory, the push, the side the ball ends
on at the go cue, which is the simulated lick, and each silenced trial's outcome class.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from intention.bio.toy.config import Protocol, ToyConfig
from intention.bio.toy.landscapes import Landscape, make

Array = npt.NDArray[np.float64]
#: Outcome classes. Undisturbed trials are correct or incorrect. Silenced trials take the
#: four classes of decision 4, checked in this order (D-84).
SILENCED_CLASSES = ("rewind", "pause", "recover", "switch")


@dataclass(frozen=True)
class Light:
    """A silencing protocol on the trial's clock, in seconds from sample onset."""

    onset_s: float
    full_end_s: float
    off_s: float

    def profile(self, t: Array) -> Array:
        """r(t): one at full strength, then linear to zero over the ramp, zero elsewhere."""
        r = np.zeros_like(t)
        r[(t >= self.onset_s) & (t < self.full_end_s)] = 1.0
        ramp = (t >= self.full_end_s) & (t < self.off_s)
        if self.off_s > self.full_end_s:
            r[ramp] = (self.off_s - t[ramp]) / (self.off_s - self.full_end_s)
        return r


def light_of(protocol: Protocol, config: ToyConfig) -> Light:
    onset = config.trial.sample_s + protocol.onset_after_delay_start_s
    return Light(onset, onset + protocol.full_s, onset + protocol.full_s + protocol.ramp_s)


@dataclass(frozen=True)
class Session:
    """One simulated session. Arrays run over trials, and over the ``steps + 1`` times
    from sample onset to the go cue where they have a time axis."""

    landscape: str
    sigma: float
    protocol: str
    g: float
    seed: int
    t: Array
    z: npt.NDArray[np.float32]
    push: npt.NDArray[np.float32]
    side: npt.NDArray[np.int8]  # +1 right, -1 left: the cue's sign
    silenced: npt.NDArray[np.bool_]
    light: Light
    z0: Array
    lick: npt.NDArray[np.int8]  # the side z ends on at the go cue
    side_at_onset: npt.NDArray[np.int8]  # silenced trials only, 0 elsewhere
    outcome: npt.NDArray[np.str_]


def _side(z: Array) -> npt.NDArray[np.int8]:
    """+1 for z >= 0, -1 below. A ball exactly at zero counts as right."""
    return np.where(z >= 0, 1, -1).astype(np.int8)


def push_gain(config: ToyConfig) -> float:
    """The push strength g by the rule in D-84: the smallest multiple of g_step that takes
    the noise-free ball from the right bottom of the default two wells to |z| < target
    within the window at full strength, by the same Euler steps as the simulator."""
    land = make("two_wells", config)
    start = float(land.truth().stable[-1])
    steps = round(config.push.window_s / config.dt_s)
    for k in range(1, 100_001):
        g = round(k * config.push.g_step, 10)
        z = start
        for _ in range(steps):
            z += (float(land.drift(np.array(z))) - g * z) * config.dt_s
            if abs(z) < config.push.target_abs_z:
                return g
    raise RuntimeError("no push strength reaches the target")


def simulate(
    config: ToyConfig,
    landscape: str,
    trials: int,
    sigma: float,
    *,
    seed: int,
    protocol: str = "half_delay",
    g: float | None = None,
) -> Session:
    """Simulate one session of ``trials`` trials, half of them right trials, with the
    silenced fraction of each side silenced under ``protocol``."""
    if trials % 2:
        raise ValueError("trials must be even, so that the sides are equal")
    rng = np.random.default_rng(seed)
    land: Landscape = make(landscape, config)
    gain = push_gain(config) if g is None else g
    light = light_of(config.protocols[protocol], config)
    dt, bound, steps = config.dt_s, config.z_bound, config.steps
    t = (np.arange(steps + 1) * dt).astype(np.float64)

    half = trials // 2
    side = np.repeat(np.array([1, -1], dtype=np.int8), half)
    per_side = round(config.trial.silenced_fraction * half)
    silenced = np.zeros(trials, dtype=bool)
    for s in (1, -1):
        rows = np.flatnonzero(side == s)
        silenced[rng.choice(rows, size=per_side, replace=False)] = True

    r = light.profile(t)
    z0 = rng.normal(0.0, config.trial.z0_sd, trials)
    z = np.empty((trials, steps + 1), dtype=np.float32)
    push = np.zeros((trials, steps + 1), dtype=np.float32)
    now = z0.copy()
    z[:, 0] = now
    c0 = config.trial.cue_c0 * side
    kicks = rng.standard_normal((steps, trials)) * sigma * np.sqrt(dt)
    for k in range(steps):
        cue = c0 if (t[k] < config.trial.sample_s or land.keeps_cue) else 0.0
        p = np.where(silenced, -gain * r[k] * now, 0.0)
        push[:, k] = p
        now = now + (land.drift(now, t[k], side) + cue + p) * dt + kicks[k]
        now = np.where(now > bound, 2 * bound - now, now)
        now = np.where(now < -bound, -2 * bound - now, now)
        z[:, k + 1] = now
    push[:, steps] = np.where(silenced, -gain * r[steps] * now, 0.0)

    end = z[:, -1].astype(float)
    lick = _side(end)
    onset_step = int(np.searchsorted(t, light.onset_s))
    side_at_onset = np.where(silenced, _side(z[:, onset_step].astype(float)), 0).astype(np.int8)
    outcome = np.where(lick == side, "correct", "incorrect").astype("<U9")
    within = config.outcome
    silenced_class = np.where(
        np.abs(end - z0) < within.rewind_within,
        "rewind",
        np.where(
            np.abs(end) < within.pause_within,
            "pause",
            np.where(lick == side_at_onset, "recover", "switch"),
        ),
    )
    outcome = np.where(silenced, silenced_class, outcome)
    return Session(
        landscape=landscape,
        sigma=sigma,
        protocol=protocol,
        g=gain,
        seed=seed,
        t=t,
        z=z,
        push=push,
        side=side,
        silenced=silenced,
        light=light,
        z0=z0,
        lick=lick,
        side_at_onset=side_at_onset,
        outcome=outcome,
    )
