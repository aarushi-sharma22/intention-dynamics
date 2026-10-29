"""The Finkelstein fit and its held-out scoring (`prereg/bio_phase1_finkelstein.md`, D-188).

The stages that read no outcome run before the tag, and scoring waits for Aarushi's "score". No
score-half trial is binned before scoring.

Per session (``prepare``):

- The instrument is the nuisance table's (``reading.instrument``), built from the plain trials
  ``reading.finkelstein_rows`` keeps, each cut 2.85 s back from its go cue. Sigma and R come from
  the multi-lag line through lags 1 to 8 on the plain drift trials' bins in the last 600 ms
  (D-123, D-125), and the read sigma is the model's sigma (D-184). A session without a sigma has
  no fit.
- The fit half's distractor trials are the lock's fit half at the early and late delay onsets,
  Full and Mini, left by the steps in ``STEPS``, in order. They are decoded with the instrument
  and never help build it.
- The fitting trials are those distractor trials and the plain drift trials, every one's delay
  bins, the first conditioned on (D-181, D-188). Plain trials are fit data and are not scored.

Pooled (``fit``): the spline's range from the fit half's most likely positions, the 5th to the
95th percentile (D-181), and the four forms through the grid filter, neither from the line, gate
and depth from neither's fit, and both from the better of the two, depth and both bound to
deepening (D-179, D-186, ``toy.v2.finkelstein_path``).

Scoring (``score_session`` and ``pooled_score``), called only after "score": the score half's
distractor trials, left by the same steps, decoded with each session's instrument and scored under
each form's fit, the margins over neither less the difference in parameters with a 95% percentile
interval over 1,000 resamples of sessions, and the gate's two parts. The secondary's prediction
starts each score-half lick-left distractor trial from the filter's posterior at its pulse's
onset, as D-169 taught the cross-lab prediction, and runs the gate form's fitted engine to the go
cue plus the session's median first-lick latency.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import numpy.typing as npt
from scipy.interpolate import splev

from intention.bio.data import finkelstein2021
from intention.bio.data.format import Session
from intention.bio.fit import analysis_set, reading
from intention.bio.fit.session import SETTINGS, _rates, _rescale, log_likelihoods, tuning_curves
from intention.bio.toy.cells import BASE_BIN_S
from intention.bio.toy.routes import filtered, projection, tuned
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import finkelstein_path as fp

Array = npt.NDArray[np.float64]
DATASET = "finkelstein2021"
SAMPLE_S, DELAY_S = reading.FINKELSTEIN_SAMPLE_S, reading.FINKELSTEIN_DELAY_S
SPAN_S = SAMPLE_S + DELAY_S  # the cut, from the sample's start to the go cue
BIN_S = SETTINGS.bin_s
#: A distractor trial's onset in its type's name, before the go cue, as the forms' class names it.
ONSET_OF = {"1.6": "early", "0.8": "late"}
#: The steps that leave the fit or score half's distractor trials, in order.
STEPS = (
    ("onset", "a distractor before the delay, presample or in the sample"),
    ("delay", "a delay other than 2 s, an early lick having restarted it"),
    ("decision 5", "fewer than 40 units recording"),
    ("side or go cue", "an unknown instructed side or go cue"),
)
RESAMPLES = 1000
LEVEL = 0.95
#: The secondary's engine (D-188): starts drawn per scored trial from the filter's posterior, and
#: the Euler step at which the gate form's fitted engine runs, as #183's sigma check ran.
DRAWS = 200
ENGINE_DT_S = 0.001
#: Where the secondary reads the side (D-191): zero in the rescaled coordinate, midway between
#: where the training trials end on left and right, since the fitted drift holds one stable point
#: and no hill between plan wells (``plan_boundary`` finds none on the fit half).
SIDE_AT = 0.0


def class_of(label: str) -> int:
    """A trial's class for the forms: 1 to 4 for the early and late delay distractors, Full and
    Mini, in ``finkelstein_path.CLASSES``' order, 0 for a plain trial and -1 for any other type."""
    if label == "":
        return 0
    found = finkelstein2021.DISTRACTOR_TOKEN.search(label)
    if found is None or found.group(1) not in ONSET_OF:
        return -1
    pair = (ONSET_OF[found.group(1)], found.group(2))
    if re.search(r"\(|X", label[found.end() :]):  # a power the forms do not name
        return -1
    return fp.CLASSES.index(pair) + 1


def half_rows(
    session: Session, halves: dict[int, str], half: str
) -> tuple[npt.NDArray[np.int64], npt.NDArray[np.int8], dict[str, int]]:
    """The listed distractor trials of ``half`` the fit or the score reads, rows of the trials
    table, their classes, and the count each step of ``STEPS`` removes. ``halves`` is the lock's
    halves for the session, and a trial of the other half is never among the rows."""
    t = session.trials
    ids = t["trial_id"].astype(np.int64)
    listed = np.array([int(i) in halves for i in ids], dtype=bool)
    if np.any(listed != t["perturbed"].astype(bool)):
        raise ValueError(f"{session.sidecar.session_id}: the lock and the perturbed field disagree")
    mine = np.array([halves.get(int(i)) == half for i in ids], dtype=bool)
    codes = np.array([class_of(str(x)) for x in t["perturbation_label_raw"]], dtype=np.int8)
    masks = {
        "onset": codes <= 0,
        "delay": ~(np.abs(t["delay_length_s"] - DELAY_S) <= reading.DELAY_TOLERANCE_S),
        "decision 5": t["units_recording"] < reading.MIN_UNITS,
        "side or go cue": (t["lick_side_instructed"] == "unknown") | ~np.isfinite(t["t_go"]),
    }
    out = ~mine
    removed = {}
    for name, _ in STEPS:
        hit = masks[name] & ~out
        removed[name] = int(hit.sum())
        out |= hit
    rows = np.flatnonzero(~out).astype(np.int64)
    return rows, codes[rows], removed


def mini_share(session: Session) -> tuple[float, str]:
    """The share of a Full pulse's push a Mini one takes in the session, by measured power: the
    Mini distractors' power over the session's Full distractors' or, when it has none, over its
    instruction pulse's, which the paper sets a weak distractor against (T-F03, D-189). A session
    without a Mini trial keeps the toy's share, unused."""
    t = session.trials
    codes = np.array([class_of(str(x)) for x in t["perturbation_label_raw"]])
    power = np.asarray(t["perturbation_power"], dtype=float)
    mini = power[np.isin(codes, (2, 4)) & np.isfinite(power)]
    if not mini.size:
        return fk.MINI, "no Mini trial"
    full = power[np.isin(codes, (1, 3)) & np.isfinite(power)]
    if full.size:
        return float(np.median(mini) / np.median(full)), "Full distractors"
    stimulus = finkelstein2021.instruction_power(session.sidecar.source_files[0].path)
    if stimulus is None:
        raise ValueError(f"{session.sidecar.session_id}: no Full pulse to set Mini against")
    return float(np.median(mini) / stimulus), "instruction"


def plan_instrument(
    session: Session,
    rows: npt.NDArray[np.int64],
    *,
    dataset: str = DATASET,
    span_s: float = SPAN_S,
) -> reading.Instrument | str:
    """D-195's coordinate, the plan's: ``reading.instrument`` on the plain trials ``rows`` with
    the training set half of the plain correct and incorrect trials labelled by the lick made,
    drawn equal by lick side with the session's seed as before, and the coding direction, the
    tuning curves and the rescaling fitted to that label, so that the training trials' last 100
    ms sit at +1 on a right lick and -1 on a left. The other half are the drift trials. The
    instrument's ``side`` is the lick made. ``dataset`` and ``span_s`` give another dataset's
    seed and cut, as D-195's exploratory check on Chen takes them. A string names the step that
    failed."""
    st = SETTINGS
    t = session.trials
    sid = session.sidecar.session_id
    actual = t["lick_side_actual"][rows]
    lick = np.where(actual == "right", 1, -1).astype(np.int8)
    known = np.isin(actual, ("left", "right"))
    cut = t["t_go"][rows] - span_s
    n_base = round(span_s / BASE_BIN_S)
    counts = analysis_set.base_counts(session, rows, cut, n_base, BASE_BIN_S)
    present = analysis_set.recording(session, rows)
    per = round(st.bin_s / BASE_BIN_S)
    starts: Array = np.arange(n_base // per, dtype=float) * st.bin_s
    window = (starts >= span_s - st.window_s - 1e-9) & (starts + st.bin_s <= span_s + 1e-9)
    end = (starts >= span_s - st.end_s - 1e-9) & (starts + st.bin_s <= span_s + 1e-9)
    seed = reading.seed_of(dataset, sid, "training")
    train = projection.split(lick, known, st.train_fraction, seed)
    others = np.setdiff1d(np.flatnonzero(known), train)
    rates, binned = _rates(counts, present, st)
    projected = projection._project(rates, lick, train, window, end)
    if isinstance(projected, str):
        return f"Route A's {projected}"
    _, z, _ = projected
    cols = np.flatnonzero(starts + st.bin_s <= span_s + 1e-9)
    curves = tuning_curves(binned, z, train, cols, present, bin_s=st.bin_s)
    loglik = log_likelihoods(curves, binned, present, st.bin_s)
    ml, scale = _rescale(tuned.ml_decode(curves, loglik), end, lick, train)
    return reading.Instrument(
        sid, rows, lick, train, others, curves, scale, ml, loglik, starts, window, end, span_s, seed
    )


def delay_columns(inst: reading.Instrument) -> npt.NDArray[np.int64]:
    """The delay's 50 ms bins, from the delay's start to the go cue."""
    starts = inst.starts
    return np.flatnonzero((starts >= SAMPLE_S - 1e-9) & (starts + BIN_S <= SPAN_S + 1e-9))


@dataclass
class Prepared:
    """One session's part of the fit: its instrument, its filter trials and its record."""

    session_id: str
    inst: reading.Instrument | None = None
    trials: fp.Session | None = None
    record: dict[str, Any] = field(default_factory=dict)

    @property
    def failure(self) -> str:
        return str(self.record.get("failure", ""))


def prepare(session: Session, halves: dict[int, str]) -> Prepared:
    """One session's instrument, sigma and R, and its fit half for the grid filter, the fit
    half's distractor trials decoded with the instrument. ``halves`` is the lock's halves."""
    sid = session.sidecar.session_id
    t = session.trials
    rows, removed_plain = reading.finkelstein_rows(session)
    fit_rows, fit_codes, removed_fit = half_rows(session, halves, "fit")
    share, reference = mini_share(session)
    record: dict[str, Any] = {
        "session": sid,
        "units": len(session.units),
        "removed": {"plain": removed_plain, "fit half": removed_fit},
        "listed": {
            "fit": sum(h == "fit" for h in halves.values()),
            "score": sum(h == "score" for h in halves.values()),
        },
        "mini_share": share,
        "mini_reference": reference,
        "trial_ids": {
            "plain": t["trial_id"][rows].astype(int).tolist(),
            "fit": t["trial_id"][fit_rows].astype(int).tolist(),
        },
    }
    if rows.size < 20:
        return Prepared(sid, record=record | {"failure": "too few trials"})
    inst = reading.instrument(session, rows, dataset=DATASET, span_s=SPAN_S)
    if isinstance(inst, str):
        return Prepared(sid, record=record | {"failure": inst})
    lags = reading.noise(inst)
    record |= {
        "plain": int(rows.size),
        "training": int(inst.train.size),
        "drift_trials": int(inst.others.size),
        "seed": inst.seed,
        "sigma": lags["sigma"],
        "R": lags["intercept"] / 2,
        "slope": lags["slope"],
        "intercept": lags["intercept"],
        "ratio": lags["intercept"] / lags["slope"] if lags["slope"] > 0 else None,
        "scale": list(inst.scale),
        "units_recording": float(np.median(t["units_recording"][rows])),
    }
    if lags["sigma"] is None:
        return Prepared(sid, record=record | {"failure": "noise"})
    if fit_rows.size == 0:
        return Prepared(sid, record=record | {"failure": "no fit-half trial"})
    cols = delay_columns(inst)
    _, loglik_fit = inst.decode(session, fit_rows)
    grid, plain = fp.ascending(inst.grid, inst.loglik[np.ix_(inst.others, cols)].astype(np.float32))
    _, distractor = fp.ascending(inst.grid, loglik_fit[:, cols].astype(np.float32))
    emissions = np.concatenate([plain, distractor])
    codes = np.concatenate([np.zeros(inst.others.size, dtype=np.int8), fit_codes])
    empty = (np.zeros((0, cols.size, grid.size), dtype=np.float32), np.zeros(0, dtype=np.int8))
    trials = fp.Session(sid, grid, float(lags["sigma"]), (emissions, codes), empty, {}, share)
    record |= {
        "failure": "",
        "fit_half": int(fit_rows.size),
        "fit_half_by_class": {
            f"{o} {p}": int(np.sum(fit_codes == k)) for k, (o, p) in enumerate(fp.CLASSES, start=1)
        },
    }
    return Prepared(sid, inst, trials, record)


def _start(form: str, fits: dict[str, dict[str, Any]]) -> fp.Params:
    """A form's start from the fits so far: gate and depth from neither's, both from the better
    fitting of depth and gate (D-179)."""
    base = fits["neither"]
    if form == "both":
        base = max((fits["depth"], fits["gate"]), key=lambda f: f["log_likelihood"])
    return fp.Params(
        np.asarray(base["beta"], dtype=float),
        float(np.log(base["ratio"])),
        (float(base["gain"][0]), float(base["gain"][1])),
    )


def fit(prepared: list[Prepared]) -> dict[str, Any]:
    """The four forms through the filter on the pooled fit halves of the sessions that have one,
    in order: neither, gate, depth, both."""
    sessions = [p.trials for p in prepared if p.trials is not None]
    lo, hi = fp.span(sessions)
    fits: dict[str, dict[str, Any]] = {}
    for form in ("neither", "gate", "depth", "both"):
        x0 = fp.start(lo, hi) if form == "neither" else _start(form, fits)
        _, info = fp.fit(form, sessions, x0, lo=lo, hi=hi)
        fits[form] = info
    return {
        "failure": "",
        "sessions": len(sessions),
        "range": [lo, hi],
        "v2_range": list(fp.span(sessions, 1.0)),
        "fits": fits,
    }


def touched_score_half(record: dict[str, Any], halves: dict[str, dict[int, str]]) -> list[str]:
    """Every trial a fit record says it read that the lock puts in the score half, or a fit-half
    trial it read that the lock does not hold, as "session/trial". Empty when the fit kept away
    from the score half."""
    out = []
    for s in record["sessions"]:
        mine = halves.get(s["session"], {})
        for trial in s["trial_ids"]["plain"]:
            if trial in mine:
                out.append(f"{s['session']}/{trial}")
        for trial in s["trial_ids"]["fit"]:
            if mine.get(trial) != "fit":
                out.append(f"{s['session']}/{trial}")
    return out


# --- scoring, after "score" ---------------------------------------------------------------------


def _form_x(info: dict[str, Any], form: str) -> Array:
    return fp.pack(
        form,
        fp.Params(
            np.asarray(info["beta"], dtype=float),
            float(np.log(info["ratio"])),
            (float(info["gain"][0]), float(info["gain"][1])),
        ),
    )


def score_session(
    session: Session, halves: dict[int, str], prepared: Prepared, pooled: dict[str, Any]
) -> dict[str, Any]:
    """One session's score half under each form: its distractor trials left by ``STEPS``,
    decoded with the session's instrument and scored on their delay bins. Reads no outcome."""
    assert prepared.inst is not None and prepared.trials is not None
    rows, codes, removed = half_rows(session, halves, "score")
    cols = delay_columns(prepared.inst)
    _, loglik = prepared.inst.decode(session, rows)
    grid, emissions = fp.ascending(prepared.inst.grid, loglik[:, cols].astype(np.float32))
    s = fp.Session(
        prepared.session_id,
        grid,
        prepared.trials.sigma,
        prepared.trials.fit,
        (emissions, codes),
        {},
        prepared.trials.mini,
    )
    lo, hi = pooled["range"]
    scores = {
        form: fp.log_likelihood(form, _form_x(pooled["fits"][form], form), s, "score", lo=lo, hi=hi)
        for form in fp.FORMS
    }
    return {
        "session": prepared.session_id,
        "scored": int(rows.size),
        "removed": removed,
        "trial_ids": session.trials["trial_id"][rows].astype(int).tolist(),
        "classes": codes.tolist(),
        **scores,
    }


def gate_passes(margins: dict[str, Any], gate: dict[str, Any]) -> dict[str, bool]:
    """Section 7's rule: the gate's penalised margin over neither clear of zero, and its fitted
    gain at the delay's end below its gain at the start. Both together."""
    clear = bool(margins["gate"]["interval"][0] > 0)
    falling = bool(gate["gain"][1] < gate["gain"][0])
    return {"margin clear of zero": clear, "gain falls": falling, "passes": clear and falling}


def pooled_score(scored: list[dict[str, Any]], pooled: dict[str, Any], seed: int) -> dict[str, Any]:
    """The primary: each form's pooled margin over neither with its interval over resamples of
    sessions, and the gate's rule."""
    rows = [{form: s[form] for form in fp.FORMS} for s in scored]
    margins = fp.margins(rows, seed)
    return {
        "margins": margins,
        "rule": gate_passes(margins, pooled["fits"]["gate"]),
        "scored": int(sum(s["scored"] for s in scored)),
    }


# --- the secondary's prediction, after "score" ---------------------------------------------------


def _drift(info: dict[str, Any], lo: float, hi: float) -> Any:
    tck = filtered.spline_tck(np.asarray(info["beta"], dtype=float), lo, hi)

    def f(z: Array) -> Array:
        out: Array = np.asarray(splev(np.clip(z, lo, hi), tck), dtype=float)
        return out

    return f


def posterior_at(emissions: npt.NDArray[np.floating[Any]], chain: list[Array], upto: int) -> Array:
    """Each trial's filtered posterior on the grid after its bins before ``upto``, the first bin
    taken as it is and each later one through ``chain``'s step into it."""
    e = np.asarray(emissions[:, :upto], dtype=float)
    weight = np.exp(e - e.max(axis=2, keepdims=True))
    alpha = weight[:, 0] / weight[:, 0].sum(axis=1, keepdims=True)
    for t in range(1, upto):
        joint = (alpha @ chain[t - 1]) * weight[:, t]
        alpha = joint / np.maximum(joint.sum(axis=1, keepdims=True), 1e-300)
    out: Array = alpha
    return out


def plan_boundary(info: dict[str, Any], lo: float, hi: float) -> float | None:
    """The fitted drift's unstable point between the plan wells (D-189): its stable points
    nearest -1 and +1, where the rescaled coordinate puts the training trials' ends, and the
    unstable point between them, the one nearest zero when there are more. None when the fit
    holds no such pair."""
    model = filtered.spline_model(np.asarray(info["beta"], dtype=float), lo, hi)
    points = filtered.fixed_points(model, lo, hi)
    stable, unstable = points["both stable"], points["both unstable"]
    if len(stable) < 2:
        return None
    left = min(stable, key=lambda z: abs(z + 1.0))
    right = min(stable, key=lambda z: abs(z - 1.0))
    between = [u for u in unstable if left < u < right]
    return min(between, key=abs) if left < right and between else None


def predicted_right(
    session: fp.Session,
    codes: npt.NDArray[np.int8],
    emissions: npt.NDArray[np.floating[Any]],
    gate: dict[str, Any],
    *,
    lo: float,
    hi: float,
    latency: float,
    boundary: float,
    seed: int,
) -> dict[str, list[float]]:
    """The gate form's predicted chance of a right lick for each of a session's score-half
    lick-left distractor trials, by onset: ``DRAWS`` starts drawn from the trial's filtered
    posterior at its pulse's onset, run by Euler at 1 ms under the fitted drift, the fitted gain's
    push over the pulse and the session's sigma to the go cue plus ``latency``, held at the
    grid's ends, where the filter puts the mass beyond them, the side read at ``boundary``, the
    fitted drift's unstable point between the plan wells (``plan_boundary``). Reads no outcome."""
    p = fp.unpack("gate", _form_x(gate, "gate"))
    f = _drift(gate, lo, hi)
    grid = session.grid
    noise = np.full(grid.shape, session.sigma)
    base = tuned.transition(grid, f(grid), noise, BIN_S)
    rng = np.random.default_rng(seed)
    out: dict[str, list[float]] = {"early": [], "late": []}
    for k, (onset, pulse) in enumerate(fp.CLASSES, start=1):
        mine = np.flatnonzero(codes == k)
        if not mine.size:
            continue
        at = fk.ONSETS[onset]
        upto = round(at / BIN_S)
        chain = [base] * (emissions.shape[1] - 1)
        post = posterior_at(emissions[mine], chain, upto)
        middle = at + fk.PULSE_S / 2
        gain = p.gain[0] + (p.gain[1] - p.gain[0]) * middle / DELAY_S
        push = gain * (session.mini if pulse == "Mini" else 1.0)
        steps = round((DELAY_S - at + latency) / ENGINE_DT_S)
        pulse_steps = round(fk.PULSE_S / ENGINE_DT_S)
        for row in post:
            z = rng.choice(grid, size=DRAWS, p=row / row.sum())
            kicks = rng.standard_normal((steps, DRAWS)) * session.sigma * np.sqrt(ENGINE_DT_S)
            for j in range(steps):
                z = z + (f(z) + (push if j < pulse_steps else 0.0)) * ENGINE_DT_S + kicks[j]
                z = np.clip(z, grid[0], grid[-1])
            out[onset].append(float(np.mean(z >= boundary)))
    return out
