"""The engine's fly slot, fly v1 (`docs/bio/2026-11-30_engine_fly_v1_spec.md`, approved by
Aarushi at her second reading on 30 November 2026): two rings in degrees, each moving by the mouse's
equation, dz = f(z) dt + inputs dt + sigma dW, Euler at the load list's step.

- The goal ring, the FC2 bump z_g: a valley at the goal g, f_g = -k_g d for |d| below w_g and 0
  beyond, d the bump less g wrapped. A width of 180° is a valley with no rim within 180° (D-276).
- The compass ring, the EPG bump z_c: its landscape's form and numbers from its row, a pull toward
  the place c, either -k_c sin(d) scaled so that its slope at the place is -k_c, or a basin, -k_c d
  for |d| below w_c and 0 beyond. c is the compass's place at the trial's start and at each compass
  light's onset, the pre-push place, and moves with the turning.
- The scene pulls the compass at its row's rate toward the scene's angle plus the offset o. o is the
  trial's offset, shifted inside the trained span by the training row's share of the attempted
  shift, set and not learned.
- The heading channel: the turning feeds the compass at the turning gain and moves c with it.
- The gate: the goal and its valley's centre move by the derived compass-to-goal gain times the
  compass's movement that the turning did not make.
- The comparator: the turning is K sin(z_g less z_c) in radians per second. In closed loop it turns
  the heading and the scene with it, and in open loop the heading follows the trial's course and the
  turning is reported only.
- A light pulls its ring's bump toward the site at its row's rate. On the goal the row holds a rate
  for each end of the valley's stiffness, each solved by the engine on the landing read at D-266's
  time (D-276), and on the compass its dataset's row for the light's cell.

The readability mask marks each frame unreadable at random at the dataset's share, and a read is
the path plus a Gaussian reading error of the dataset's square root of R, wrapped, both drawn from a
stream of their own so that the paths are unchanged. A ring the dataset did not record has no
readable frame. Every number comes from ``Parameters``, and a trial that needs a key without a row
is refused.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.engine.params import Parameters, Refusal
from intention.bio.engine.ring import wrap

Array = npt.NDArray[np.float64]
RAD = 180.0 / np.pi
LOOPS = ("open", "closed")
RINGS = ("goal", "compass")
STIFFNESS = ("low", "middle", "high")
PATHS = ("goal", "valley", "compass", "anchor", "heading", "turning")


@dataclass(frozen=True)
class Jump:
    """A bar jump: the scene turns by ``size_deg`` at ``at_s`` and stays there."""

    at_s: float
    size_deg: float


@dataclass(frozen=True)
class Light:
    """A light on one ring, ``goal`` or ``compass``, pulling its bump toward ``site_deg`` from
    ``on_s`` to ``off_s``. A compass light's strength is its dataset's row for ``cell``, the
    setting and distance it was measured at."""

    ring: str
    site_deg: float
    on_s: float
    off_s: float
    cell: str = ""


@dataclass(frozen=True)
class Training:
    """A trained mapping: the offset shifted by the group's measured share of ``attempted_deg``
    for scene angles inside ``span_deg``, from its first to its second angle going up, or on the
    whole ring when None, at ``when``, ``after`` the training or ``195 s`` after it."""

    group: str
    attempted_deg: float
    span_deg: tuple[float, float] | None = None
    when: str = "after"


@dataclass(frozen=True)
class FlyTrial:
    """One kind of fly trial. ``course`` holds the heading's (time, angle) points in open loop,
    linear between them, and the heading starts at 0 when it is empty. ``scene`` False is
    darkness. ``stiffness`` picks the goal valley's stiffness from its interval."""

    dataset: str
    duration_s: float
    goal_deg: float = 0.0
    loop: str = "open"
    course: tuple[tuple[float, float], ...] = ()
    scene: bool = True
    jumps: tuple[Jump, ...] = ()
    lights: tuple[Light, ...] = ()
    training: Training | None = None
    offset_deg: float = 0.0
    stiffness: str = "middle"
    noise: bool = True
    species: str = "fly"


@dataclass
class FlyOutcome:
    """The paths at the dataset's frames, runs by frames: the goal, its valley's centre, the
    compass, its place c, the heading and the turning in degrees per second, with each ring's
    readable mask and reads."""

    spec: FlyTrial
    times: Array
    goal: Array
    valley: Array
    compass: Array
    anchor: Array
    heading: Array
    turning: Array
    readable: dict[str, npt.NDArray[np.bool_]]
    read: dict[str, Array]
    used: dict[str, str] = field(default_factory=dict)


def goal_drift(k: float, w: float, d: Array) -> Array:
    """The goal valley's pull at distance ``d`` from its centre."""
    return np.where(np.abs(d) < w, -k * d, 0.0)


def compass_drift(form: dict[str, Any], d: Array) -> Array:
    """The compass landscape's pull at distance ``d`` from its place, in its row's form."""
    k = float(form["k"])
    if form["form"] == "sine":
        return np.asarray(-k * RAD * np.sin(np.deg2rad(d)))
    if form["form"] == "basin":
        return np.where(np.abs(d) < float(form["w"]), -k * d, 0.0)
    raise Refusal(f"no rule for a compass landscape of form {form['form']!r}")


def offset_at(scene: Array, base: float, shift: float, span: tuple[float, float] | None) -> Array:
    """The mapping's offset at the scene's angle, shifted inside the trained span."""
    if span is None:
        return np.full(np.shape(scene), base + shift)
    lo, hi = span
    inside = (np.asarray(scene) - lo) % 360.0 <= (hi - lo) % 360.0
    return np.where(inside, base + shift, base)


def _checked(spec: FlyTrial) -> None:
    if spec.loop not in LOOPS:
        raise Refusal(f"no {spec.loop!r} loop, only {LOOPS}")
    if spec.stiffness not in STIFFNESS:
        raise Refusal(f"no goal stiffness {spec.stiffness!r}, only {STIFFNESS}")
    if spec.course and spec.loop == "closed":
        raise Refusal("a course is given in open loop only, closed loop turns by the comparator")
    if spec.duration_s <= 0:
        raise Refusal("a trial lasts some time")
    for li in spec.lights:
        if li.ring not in RINGS:
            raise Refusal(f"no ring {li.ring!r}, only {RINGS}")
        if not 0 <= li.on_s < li.off_s:
            raise Refusal(f"a light from {li.on_s} s to {li.off_s} s")


@dataclass(frozen=True)
class _Model:
    dt: float
    frame: float
    sigma_goal: float
    sigma_compass: float
    k_goal: float
    w_goal: float
    landscape: dict[str, Any]
    scene_pull: float
    gate: float
    comparator: float
    turning_gain: float
    lights: tuple[tuple[str, float, int, int, float], ...]  # ring, site, on step, off step, rate
    shift: float
    reads: dict[str, dict[str, float] | None]


def _model(spec: FlyTrial, get: Any) -> _Model:
    dt = float(get("engine.dt"))
    reads = get(f"fly.read.{spec.dataset}")
    stiff = get("fly.goal.stiffness")
    k_goal = {
        "low": stiff["low"],
        "high": stiff["high"],
        "middle": (stiff["low"] + stiff["high"]) / 2,
    }[spec.stiffness]
    lights = []
    for li in spec.lights:
        if li.ring == "goal":
            rate = float(get(f"fly.light.goal.{spec.dataset}")["pull"][spec.stiffness])
        else:
            rate = float(get(f"fly.light.compass.{spec.dataset}.{li.cell}")["pull"])
        lights.append((li.ring, li.site_deg, round(li.on_s / dt), round(li.off_s / dt), rate))
    shift = 0.0
    if spec.training is not None:
        row = get(f"fly.training.{spec.training.group}")
        if spec.training.when not in row:
            raise Refusal(f"no row for the trained share {spec.training.when!r} after training")
        shift = float(row[spec.training.when]) * spec.training.attempted_deg
    sigma_goal = float(get("fly.goal.sigma"))
    sigma_compass = float(get(f"fly.compass.sigma.{spec.dataset}"))
    return _Model(
        dt=dt,
        frame=float(reads["frame_s"]),
        sigma_goal=sigma_goal if spec.noise else 0.0,
        sigma_compass=sigma_compass if spec.noise else 0.0,
        k_goal=float(k_goal),
        w_goal=float(get("fly.goal.width")),
        landscape=get("fly.compass.landscape"),
        scene_pull=float(get("fly.compass.scene")["pull"]) if spec.scene else 0.0,
        gate=float(get("fly.gate")["gain"]),
        comparator=float(get("fly.comparator")),
        turning_gain=float(get("fly.compass.turning")),
        lights=tuple(lights),
        shift=shift,
        reads={ring: reads.get(ring) for ring in RINGS},
    )


def _course(spec: FlyTrial) -> tuple[Array, Array]:
    if not spec.course:
        return np.array([0.0]), np.array([0.0])
    ts = np.array([c[0] for c in spec.course], dtype=float)
    hs = np.rad2deg(np.unwrap(np.deg2rad([c[1] for c in spec.course])))
    return ts, hs


def run_fly(  # noqa: PLR0912, PLR0915  # one Euler loop, its state named as the spec names it
    spec: FlyTrial,
    n: int = 1000,
    *,
    seed: int = 0,
    params: Parameters | None = None,
    starts: dict[str, Array] | None = None,
) -> FlyOutcome:
    """``n`` runs of the fly trial ``spec``. ``starts`` may set each run's goal, valley, compass,
    place c and heading at the start, as the parameter rows' fits do. Refuses any parameter
    without a row."""
    _checked(spec)
    p = Parameters.load() if params is None else params
    used: dict[str, str] = {}

    def get(key: str) -> Any:
        row = p.param(key)
        used[key] = row.grade
        return row.value

    m = _model(spec, get)
    span = spec.training.span_deg if spec.training is not None else None

    def offset(scene: Array) -> Array:
        return offset_at(scene, spec.offset_deg, m.shift, span)

    steps = round(spec.duration_s / m.dt)
    times = np.arange(0.0, spec.duration_s + m.dt / 2, m.frame)
    at = np.round(times / m.dt).astype(int)
    ct, ch = _course(spec)
    jumps: dict[int, float] = {}
    for j in spec.jumps:
        jumps[round(j.at_s / m.dt)] = jumps.get(round(j.at_s / m.dt), 0.0) + j.size_deg
    onsets = {on for ring, _s, on, _o, _r in m.lights if ring == "compass"}

    h = np.full(n, float(np.interp(0.0, ct, ch)))
    jumped = 0.0
    z_c = np.asarray(wrap(h + offset(wrap(h))))
    z_g = np.full(n, float(wrap(spec.goal_deg)))
    state = {"goal": z_g, "valley": z_g.copy(), "compass": z_c, "anchor": z_c.copy(), "heading": h}
    for key, value in (starts or {}).items():
        state[key] = np.broadcast_to(np.asarray(value, dtype=float), (n,)).copy()
    z_g, g, z_c, c, h = (state[k] for k in ("goal", "valley", "compass", "anchor", "heading"))

    rec = {k: np.empty((n, times.size)) for k in PATHS}
    rng = np.random.default_rng(seed)
    root = np.sqrt(m.dt)
    f = 0
    for k in range(steps + 1):
        turning = m.comparator * RAD * np.sin(np.deg2rad(z_g - z_c))
        while f < times.size and at[f] == k:
            for key, val in zip(PATHS, (z_g, g, z_c, c, wrap(h), turning), strict=True):
                rec[key][:, f] = val
            f += 1
        if k == steps:
            break
        jumped += jumps.get(k, 0.0)
        if k in onsets:
            c = z_c.copy()
        if spec.loop == "open":
            dh = float(np.interp((k + 1) * m.dt, ct, ch) - np.interp(k * m.dt, ct, ch))
        else:
            dh = turning * m.dt
        drift = compass_drift(m.landscape, wrap(z_c - c))
        if spec.scene:
            scene = wrap(h + jumped)
            drift = drift + m.scene_pull * wrap(scene + offset(scene) - z_c)
        pull_g = goal_drift(m.k_goal, m.w_goal, wrap(z_g - g))
        for ring, site, on, off, rate in m.lights:
            if on <= k < off:
                if ring == "compass":
                    drift = drift + rate * wrap(site - z_c)
                else:
                    pull_g = pull_g + rate * wrap(site - z_g)
        dz_c = drift * m.dt + m.turning_gain * dh
        if m.sigma_compass:
            dz_c = dz_c + m.sigma_compass * root * rng.standard_normal(n)
        gate = m.gate * (dz_c - m.turning_gain * dh)
        dz_g = pull_g * m.dt + gate
        if m.sigma_goal:
            dz_g = dz_g + m.sigma_goal * root * rng.standard_normal(n)
        z_c = np.asarray(wrap(z_c + dz_c))
        z_g = np.asarray(wrap(z_g + dz_g))
        g = np.asarray(wrap(g + gate))
        c = np.asarray(wrap(c + m.turning_gain * dh))
        h = h + dh

    readable: dict[str, npt.NDArray[np.bool_]] = {}
    read: dict[str, Array] = {}
    rng2 = np.random.default_rng([seed, 1])
    for ring in RINGS:
        row = m.reads[ring]
        shape = (n, times.size)
        if row is None:
            readable[ring] = np.zeros(shape, dtype=bool)
            read[ring] = np.full(shape, np.nan)
            continue
        readable[ring] = rng2.random(shape) >= float(row["unreadable"])
        noisy = wrap(rec[ring] + float(row["sqrt_r"]) * rng2.standard_normal(shape))
        read[ring] = np.where(readable[ring], noisy, np.nan)
    return FlyOutcome(
        spec=spec,
        times=times,
        goal=rec["goal"],
        valley=rec["valley"],
        compass=rec["compass"],
        anchor=rec["anchor"],
        heading=rec["heading"],
        turning=rec["turning"],
        readable=readable,
        read=read,
        used=used,
    )
