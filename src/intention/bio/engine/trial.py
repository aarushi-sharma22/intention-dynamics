"""The engine's one entry point, mouse v1: a trial specification in, the paths, the licks, flip
or recover and, when asked, spikes out (`docs/bio/engine_parameters.md`, D-212, D-217, D-218).

The equation is dz = f(z) dt + direct(t, z) dt + input(t, z) dt + sigma dW, Euler at the load
list's step, the ball reflecting at the store's range. f is Chen's fitted store, static through
the delay (the depth row, grade B, D-226), and the store of trained animals, its valleys' building
through training unmeasured in mice (the across-trial depth row, grade E, D-231). Where the
dataset has a production row (D-256), each run starts at the sample's onset from the measured
distribution there, the read error removed, and the cue pulls it toward its instructed side's
stable point through the sample and the delay, dz = k0 exp(-t / tau) (well - z) dt with t from
the cue's onset, so the engine supplies its own production. Where it has none, each run starts at
its instructed side's stable point at the delay's start, held there through the sample, as D-183
set the Finkelstein twins on Chen's store. The two channels stay apart (D-217):

- A direct perturbation acts without the gate, under its site's light profile r(t): a pull
  toward the middle of the coordinate, dz = -g r(t) z dt, its rate g fitted on the fit half's bins
  under the light from stable-point starts, as the cross-lab spec fitted Inagaki's (D-169, D-253,
  D-261). The reset-point form of D-258, dz = -g r(t) (z - reset) dt, runs only as D-259's
  secondary, its rows given beside the load list, and the constant force of the earlier rows is
  retired and refused.
- An input perturbation passes the gate: over its pulse, dz = G(t) s (p - k (z - ridge)) dt, with
  G the gate's gain falling linearly through the delay with mean 1, read at the pulse's middle,
  s 1 on a Full pulse and the Mini share on a Mini one, p the signed push and k the pull toward
  the ridge (D-218), which is a pull at rate k toward the reset point ridge + p / k (D-258).

sigma is each session's read sigma times the behavioural factor, which Inagaki's error curve sets
(D-247, D-253). The side is read at the go cue plus the dataset's read latency, right of the
store's ridge being a right lick, and the comparator's measured lapses send a share of licks to the
other side whatever the plan holds, where the dataset has a lapse row (D-214, D-253). A run flips
when it licks the other side from its instruction and recovers when it
was perturbed and licks its own. Every number comes from ``Parameters``, and a specification that
needs a key without a row is refused.
"""

from __future__ import annotations

import gzip
import json
from dataclasses import dataclass, field
from functools import cache
from typing import Any, overload

import numpy as np
import numpy.typing as npt

from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine.distractor import Drift
from intention.bio.engine.fly import FlyOutcome, FlyTrial, run_fly
from intention.bio.engine.params import Parameters, Refusal
from intention.bio.fit import chen_scoring as cs
from intention.bio.toy.config import load_config
from intention.bio.toy.simulate import Light
from intention.bio.toy.v2 import session as ss

Array = npt.NDArray[np.float64]
#: The species slots. The fly's is built (fly v1, ``engine.fly``) and takes a ``FlyTrial``. The
#: monkey's exists and is empty, and the engine refuses it.
SPECIES: dict[str, bool] = {"mouse": True, "fly": True, "monkey": False}
PATH_STEP_S = 0.01  # the kept paths' resolution


@dataclass(frozen=True)
class Input:
    """An input perturbation, a second instruction through the cue's channel, its onset from the
    delay's start."""

    onset_s: float
    side: str = "right"
    pulse: str = "Full"


@dataclass(frozen=True)
class Direct:
    """A direct perturbation, the light at a site and power, its timing the dataset's light row."""

    site: str
    power_mw: float


@dataclass(frozen=True)
class TrialSpec:
    """One kind of trial. ``noise`` is a dataset whose sessions' read sigmas the runs take in
    turn, a sigma set by hand, or None for the trial's own dataset (D-184)."""

    dataset: str
    side: str
    inputs: tuple[Input, ...] = ()
    direct: Direct | None = None
    delay_s: float | None = None
    depth: str = "static"
    training: str = "trained"
    noise: str | float | None = None
    species: str = "mouse"


@dataclass
class Outcome:
    spec: TrialSpec
    lick: npt.NDArray[np.int8]  # +1 right, -1 left, per run
    flip: npt.NDArray[np.bool_]
    recover: npt.NDArray[np.bool_]
    sigma: Array  # each run's sigma
    times: Array  # the kept paths' times from the delay's start
    paths: npt.NDArray[np.float32] | None
    used: dict[str, str] = field(default_factory=dict)  # key -> grade
    spikes: npt.NDArray[np.int32] | None = None  # (cells, runs, 10 ms bins) from the sample's start

    @property
    def right_share(self) -> float:
        return float(np.mean(self.lick == 1))

    @property
    def flip_share(self) -> float:
        return float(np.mean(self.flip))


def _gz(path: str) -> Any:
    with gzip.open(REPO_ROOT / path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


@cache
def _store(record: str, commit: str, lo: float, hi: float, ridge: float) -> Drift:
    fit = _gz(record)
    if not str(fit["commit"]).startswith(commit):
        raise Refusal(f"the store's record is from {fit['commit'][:7]}, not {commit}")
    store = cs.models_from(fit["pooled"])["store"]
    return Drift.tabulate(lambda z: store.drift(z, 0), lo, hi, ridge)


@cache
def sigmas(dataset: str, record: str) -> tuple[float, ...]:
    """Each session's read sigma from the dataset's noise record, in the record's order."""
    rows = _gz(record)["sessions"]
    if dataset == "inagaki2019":
        rows = [r for r in rows if r.get("dataset") == dataset]
    if dataset in ("map2024", "map2024_late"):
        rows = [r for r in rows if r.get("subject") != "SC013"]  # D-205's model-based set
    out = tuple(float(r["sigma"]) for r in rows if not r.get("failure") and r.get("sigma"))
    if not out:
        raise Refusal(f"no session sigma in {record}")
    return out


def _light(row: dict[str, float]) -> Light:
    on = row["onset"]
    return Light(on, on + row["full"], on + row["full"] + row["ramp"])


@dataclass(frozen=True)
class _Setup:
    """A trial's numbers, each from its row."""

    delay: float
    latency: float
    sample: float
    dt: float
    drift: Drift
    sigma: Array
    start: Array  # each run's position at t0
    t0: float  # the runs' first time from the delay's start, the sample's onset under production
    production: tuple[float, float, float] | None  # k0, tau and the instructed well (D-256)
    g_pull: float
    f_force: float
    light: Light | None
    pulses: tuple[tuple[float, float, float, float, float], ...]  # on, off, gain, push, pull


def _checked(spec: TrialSpec, p: Parameters, get: Any) -> tuple[dict[str, float], float]:
    """The species slot, the side, the depth within the delay and across training, and the delay,
    each refused without a row."""
    if spec.species == "fly":
        raise Refusal("the fly slot takes a FlyTrial, not a TrialSpec")
    if not SPECIES.get(spec.species, False):
        raise Refusal(f"the {spec.species} slot is empty")
    if spec.side not in ("left", "right"):
        raise Refusal(f"no instructed side {spec.side!r}")
    if spec.depth != get("depth.schedule"):
        raise Refusal(f"no row for a {spec.depth} depth, only {p.get('depth.schedule')}")
    if spec.training != get("depth.across_trials"):
        raise Refusal(
            f"no row for depth across training at {spec.training!r}: every dataset is from trained "
            "animals, and the row needs recordings of the same animals through learning (D-231)"
        )
    timing = get(f"timing.{spec.dataset}")
    delay = timing["delay"] if spec.delay_s is None else float(spec.delay_s)
    allowed = {timing["delay"]}
    if p.has(f"timing.{spec.dataset}.random_delays"):
        allowed |= set(get(f"timing.{spec.dataset}.random_delays"))
    if not any(abs(delay - d) < 1e-9 for d in allowed):
        raise Refusal(f"no row for a {delay} s delay on {spec.dataset}")
    return timing, delay


def _pulses(
    spec: TrialSpec, delay: float, get: Any
) -> tuple[tuple[float, float, float, float, float], ...]:
    """Each input's pulse, its gain at the pulse's middle times its share, and its push and pull."""
    if not spec.inputs:
        return ()
    ratio = float(get("gate.ratio"))
    g_start = 2.0 / (1.0 + ratio)
    width = float(get("input.pulse"))
    out = []
    for inp in spec.inputs:
        if inp.onset_s < 0 or inp.onset_s + width > delay:
            raise Refusal(
                "no row for the gate's gain outside the delay: mouse v1 holds the ball at its "
                "stable point through the sample (D-183), and the gain schedule runs over the "
                "delay alone"
            )
        form = get(f"input.{spec.dataset}.{inp.side}")
        share = 1.0 if inp.pulse == "Full" else float(get("input.mini"))
        gain = g_start + (ratio - 1.0) * g_start * (inp.onset_s + width / 2) / delay
        out.append((inp.onset_s, inp.onset_s + width, gain * share, form["push"], form["pull"]))
    return tuple(out)


def _setup(spec: TrialSpec, n: int, p: Parameters, get: Any, seed: int = 0) -> _Setup:
    timing, delay = _checked(spec, p, get)
    lo, hi = get("store.range")
    ridge = float(get("store.ridge"))
    if isinstance(spec.noise, float):
        run_sigma = np.full(n, spec.noise)
    else:
        key = spec.noise or spec.dataset
        pool = np.asarray(sigmas(key, get(f"noise.{key}")["record"]))
        # the behavioural sigma, each session's read sigma times one factor (D-253)
        run_sigma = pool[np.arange(n) % pool.size] * float(get("noise.factor"))
    g_pull, f_force, light = 0.0, 0.0, None
    if spec.direct is not None:
        d = spec.direct
        row = get(f"direct.{spec.dataset}.{d.site}.{d.power_mw:g}")
        light = _light(get(f"light.{spec.dataset}"))
        if row["form"] == "pull to zero":
            g_pull = float(row["g"])
        elif row["form"] == "pull to reset":
            # D-259's secondary, dz = -g r(t) (z - reset) dt, run as a pull toward zero and the
            # constant force g reset under the same profile
            g_pull = float(row["g"])
            f_force = g_pull * float(row["reset"])
        else:
            raise Refusal(f"{spec.dataset} {d.site}: the form {row['form']!r} is retired (D-258)")
    well = float(get("store.right" if spec.side == "right" else "store.left"))
    start, t0, production = np.full(n, well), 0.0, None
    if p.has(f"production.{spec.dataset}"):
        row = get(f"production.{spec.dataset}")
        mean, sd = row["start"][spec.side]
        # the starts from a stream of their own, so the noise's stream is unchanged
        start = mean + sd * np.random.default_rng([seed, 2]).standard_normal(n)
        t0 = -float(timing["sample"])
        production = (float(row["k0"]), float(row["tau"]), well)
    return _Setup(
        delay=delay,
        latency=float(get(f"read.latency.{spec.dataset}")),
        sample=float(timing["sample"]),
        dt=float(get("engine.dt")),
        drift=_store(get("store.record"), get("store.commit"), lo, hi, ridge),
        sigma=run_sigma,
        start=np.clip(start, lo, hi),
        t0=t0,
        production=production,
        g_pull=g_pull,
        f_force=f_force,
        light=light,
        pulses=_pulses(spec, delay, get),
    )


def _integrate(
    st: _Setup, n: int, rng: np.random.Generator, *, every: int, full: bool
) -> tuple[Array, list[npt.NDArray[np.float32]], npt.NDArray[np.float32] | None]:
    """Euler from the start to the read, the kept paths every ``every`` steps and, with
    ``full``, the path at every step."""
    d = st.drift
    steps = round((st.delay + st.latency - st.t0) / st.dt)
    z = st.start.astype(float)
    kept = [z.astype(np.float32)]
    whole = np.empty((n, steps + 1), dtype=np.float32) if full else None
    if whole is not None:
        whole[:, 0] = z
    span = d.hi - d.lo
    scale = st.sigma * np.sqrt(st.dt)
    for j in range(steps):
        t = st.t0 + j * st.dt
        v = d(z)
        if st.production is not None:
            k0, tau, well = st.production
            v = v + k0 * np.exp(-(t - st.t0) / tau) * (well - z)
        r = float(st.light.profile(np.array([t]))[0]) if st.light is not None else 0.0
        if r:
            v = v + st.f_force * r + z * np.expm1(-st.g_pull * r * st.dt) / st.dt
        for on, off, a, push, pull in st.pulses:
            if on <= t < off:
                v = v + a * (push - pull * (z - d.boundary))
        z = z + v * st.dt + rng.standard_normal(n) * scale
        z = d.lo + span - np.abs(np.mod(z - d.lo, 2 * span) - span)
        if (j + 1) % every == 0:
            kept.append(z.astype(np.float32))
        if whole is not None:
            whole[:, j + 1] = z
    return z, kept, whole


def lapsed(
    lick: npt.NDArray[np.int8], spec: TrialSpec, p: Parameters, get: Any, seed: int
) -> npt.NDArray[np.int8]:
    """The licks with the comparator's measured lapses (D-214, D-253): a run whose plan sits left
    licks right at the rate of right licks far to the left, and one whose plan sits right licks
    left at the rate of left licks far to the right, drawn from a stream of their own so the
    paths are unchanged. A dataset without a lapse row keeps every lick on its plan's side."""
    key = f"lapse.{spec.dataset}"
    if not p.has(key):
        return lick
    rate = get(key)
    u = np.random.default_rng([seed, 1]).random(lick.size)
    out = np.where(
        lick == 1,
        np.where(u < rate["left_far_right"], -1, 1),
        np.where(u < rate["right_far_left"], 1, -1),
    )
    return out.astype(np.int8)


@overload
def run_trial(
    spec: TrialSpec,
    n: int = ...,
    *,
    seed: int = ...,
    params: Parameters | None = ...,
    keep_paths: bool = ...,
    spike_units: int = ...,
) -> Outcome: ...


@overload
def run_trial(
    spec: FlyTrial,
    n: int = ...,
    *,
    seed: int = ...,
    params: Parameters | None = ...,
    keep_paths: bool = ...,
    spike_units: int = ...,
) -> FlyOutcome: ...


def run_trial(
    spec: TrialSpec | FlyTrial,
    n: int = 1000,
    *,
    seed: int = 0,
    params: Parameters | None = None,
    keep_paths: bool = False,
    spike_units: int = 0,
) -> Outcome | FlyOutcome:
    """``n`` runs of the trial ``spec``. Refuses a species slot that is empty or any parameter
    without a row. A ``FlyTrial`` runs in the fly's slot, which keeps its paths at the dataset's
    frames and has no cells."""
    if isinstance(spec, FlyTrial):
        if spike_units:
            raise Refusal("the fly slot has no cells")
        return run_fly(spec, n, seed=seed, params=params)
    p = Parameters.load() if params is None else params
    used: dict[str, str] = {}

    def get(key: str) -> Any:
        row = p.param(key)
        used[key] = row.grade
        return row.value

    st = _setup(spec, n, p, get, seed)
    if isinstance(spec.noise, float):
        used["noise, by hand"] = "none"
    every = round(PATH_STEP_S / st.dt)
    z, kept, whole = _integrate(
        st, n, np.random.default_rng(seed), every=every, full=spike_units > 0
    )
    lick = lapsed(np.where(z >= st.drift.boundary, 1, -1).astype(np.int8), spec, p, get, seed)
    flip = lick != (1 if spec.side == "right" else -1)
    perturbed = spec.direct is not None or bool(spec.inputs)
    out = Outcome(
        spec=spec,
        lick=lick,
        flip=flip,
        recover=(~flip) if perturbed else np.zeros(n, dtype=bool),
        sigma=st.sigma,
        times=st.t0 + np.arange(len(kept), dtype=np.float64) * PATH_STEP_S,
        paths=np.stack(kept, axis=1) if keep_paths else None,
        used=used,
    )
    if whole is not None:
        out.spikes = _spikes(
            whole, spec, sample=st.sample, start=st.start, light=st.light, units=spike_units,
            seed=seed, get=get, held=st.production is None,
        )  # fmt: skip
    return out


def _spikes(
    path: npt.NDArray[np.float32],
    spec: TrialSpec,
    *,
    sample: float,
    start: Array,
    light: Light | None,
    units: int,
    seed: int,
    get: Any,
    held: bool = True,
) -> npt.NDArray[np.int32]:
    """The toy's cells on the path, in 10 ms bins from the sample's start, the light silencing its
    site's cells (``session.counts``). With ``held`` the path starts at the delay and the sample is
    held at the start, and without it the path already starts at the sample's onset."""
    cfg = load_config(REPO_ROOT / get("cells.config"))
    dt = float(get("engine.dt"))
    hold = round(sample / dt) if held else 0
    traj = np.concatenate(
        [np.repeat(start[:, None], hold, axis=1).astype(np.float32), path], axis=1
    )
    per = round(0.01 / dt)
    traj = traj[:, : (traj.shape[1] - 1) // per * per + 1]
    cells = ss.draw(cfg, units, seed)
    left = ss.hemispheres(units, 0.5)
    code = 0
    shifted = Light(0.0, 0.0, 0.0)
    if spec.direct is not None and spec.direct.site in ss.SITE_CODES and light is not None:
        code = ss.SITE_CODES[spec.direct.site]
        shifted = Light(light.onset_s + sample, light.full_end_s + sample, light.off_s + sample)
    site = np.full(path.shape[0], code, dtype=np.int8)
    return ss.counts(cells, traj, left, site, shifted)
