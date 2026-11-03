"""The engine's scenarios, each one experiment the engine was built from or predicted, with the
measured number and its source, the channel it exercises (D-217) and its row in
`docs/bio/engine_predictions.md` where it has one.

A preset whose trial needs a parameter without a row is refused, and its result says which row is
missing beside the measured number it would be set against.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np

from intention.bio.engine.params import Parameters, Refusal
from intention.bio.engine.trial import Direct, Input, TrialSpec, run_trial

RUNS = 2000


@dataclass(frozen=True)
class Preset:
    name: str
    title: str
    channel: str  # direct, input or none
    measured: str
    source: str
    prediction_row: int | None
    compute: Callable[[Parameters, int], dict[str, Any]]
    specs: tuple[TrialSpec, ...]  # what the page runs, each side's trial


def _share(x: float, n: int) -> dict[str, Any]:
    half = 1.96 * np.sqrt(max(x * (1 - x), 1e-12) / n)
    return {"value": x, "interval": [max(x - half, 0.0), min(x + half, 1.0)], "runs": n}


def _both_sides(dataset: str, direct: Direct | None, p: Parameters, seed: int) -> dict[str, Any]:
    """The wrong-side share, both instructed sides pooled, with the light and without it."""
    out: dict[str, Any] = {}
    for name, d in (("light on", direct), ("light off", None)):
        flips = [
            run_trial(TrialSpec(dataset, side, direct=d), RUNS, seed=seed, params=p).flip_share
            for side in ("left", "right")
        ]
        out[name] = _share(float(np.mean(flips)), 2 * RUNS)
    return out


def _by_side(dataset: str, direct: Direct, p: Parameters, seed: int) -> dict[str, Any]:
    """The wrong-lick share per instructed side with the light, and pooled without it."""
    out: dict[str, Any] = {}
    for side in ("right", "left"):
        lit = run_trial(TrialSpec(dataset, side, direct=direct), RUNS, seed=seed, params=p)
        out[f"{side} instructed"] = _share(lit.flip_share, RUNS)
    out["light off"] = _both_sides(dataset, None, p, seed)["light off"]
    return out


def _distractor(onset: float, p: Parameters, seed: int) -> dict[str, Any]:
    """The right-lick share on lick-left trials with a Full distractor at ``onset``, beside the
    plain lick-left trials'."""
    spec = TrialSpec("finkelstein2021", "left", inputs=(Input(onset),))
    plain = TrialSpec("finkelstein2021", "left")
    return {
        "distractor": _share(run_trial(spec, RUNS, seed=seed, params=p).right_share, RUNS),
        "no distractor": _share(run_trial(plain, RUNS, seed=seed, params=p).right_share, RUNS),
    }


def _delays(p: Parameters, seed: int) -> dict[str, Any]:
    """The undisturbed wrong-side share at each of Inagaki's thirteen delays from Chen's noise,
    as row 1 predicted it from Chen's lifetime, and its least-squares slope per second."""
    delays = p.get("timing.inagaki2019.random_delays")
    shares = []
    for d in delays:
        flips = [
            run_trial(TrialSpec("inagaki2019", s, delay_s=d, noise="chen2021"), RUNS, seed=seed,
                      params=p).flip_share
            for s in ("left", "right")
        ]  # fmt: skip
        shares.append(float(np.mean(flips)))
    slope = float(np.polyfit(delays, shares, 1)[0])
    return {"delays": delays, "shares": shares, "slope points per second": 100 * slope}


def _displacement(site: str, p: Parameters, seed: int) -> dict[str, Any]:
    """The mean shift of the ball 100 ms after 000363's light goes off, against the same runs
    without the light, per instructed side."""
    out: dict[str, Any] = {}
    off = p.get("light.map2024")
    at = off["onset"] + off["full"] + off["ramp"] + 0.1
    for side in ("right", "left"):
        lit = run_trial(TrialSpec("map2024", side, direct=Direct(site, 5.5)), RUNS, seed=seed,
                        params=p, keep_paths=True)  # fmt: skip
        dark = run_trial(TrialSpec("map2024", side), RUNS, seed=seed, params=p, keep_paths=True)
        assert lit.paths is not None and dark.paths is not None
        col = int(np.argmin(np.abs(lit.times - at)))
        out[f"{side} instructed"] = float((lit.paths[:, col] - dark.paths[:, col]).mean())
    return out


def _refused(spec: TrialSpec) -> Callable[[Parameters, int], dict[str, Any]]:
    def compute(p: Parameters, seed: int) -> dict[str, Any]:
        run_trial(spec, 10, seed=seed, params=p)
        raise AssertionError("expected a refusal")

    return compute


def _sides(dataset: str, direct: Direct | None = None) -> tuple[TrialSpec, ...]:
    return tuple(TrialSpec(dataset, s, direct=direct) for s in ("left", "right"))


LATE = "map2024_late"
CHEN_BOTH = TrialSpec("chen2021", "right", direct=Direct("both", 13.7))
CHEN_LEFT = TrialSpec("chen2021", "right", direct=Direct("left", 4.4))
INAGAKI_02 = TrialSpec("inagaki2019", "right", direct=Direct("both", 0.2))
PRESAMPLE = TrialSpec("finkelstein2021", "left", inputs=(Input(-1.8),))

PRESETS: tuple[Preset, ...] = (
    Preset(
        "chen_two_sided", "Chen 2021, both ALM at 13.7 mW from the delay's start", "direct",
        "flip share 37.0% right-instructed and 37.2% left-instructed against 27.3% and 28.3% "
        "undisturbed, endpoints along the coding direction on the fit half",
        "reports/bio/chen_fit/v3_development.md",
        None,
        lambda p, s: _both_sides("chen2021", Direct("both", 13.7), p, s),
        _sides("chen2021", Direct("both", 13.7)),
    ),
    Preset(
        "chen_one_sided", "Chen 2021, left ALM at 4.4 mW from the delay's start", "direct",
        "flip share 31.4% right-instructed and 31.0% left-instructed against 27.3% and 28.3% "
        "undisturbed, on the fit half",
        "reports/bio/chen_fit/v3_development.md",
        None,
        lambda p, s: _both_sides("chen2021", Direct("left", 4.4), p, s),
        _sides("chen2021", Direct("left", 4.4)),
    ),
    Preset(
        "inagaki_0.3", "Inagaki 2019, both ALM at 0.3 mW in the early delay", "direct",
        "wrong-side share 20.62% (16.38 to 24.66) at 0.3 mW and 13.82% unperturbed",
        "Inagaki 2019 Supplementary Table 2 (T-I30)", 2,
        lambda p, s: _both_sides("inagaki2019", Direct("both", 0.3), p, s),
        _sides("inagaki2019", Direct("both", 0.3)),
    ),
    Preset(
        "inagaki_0.2", "Inagaki 2019, both ALM at 0.2 mW in the early delay", "direct",
        "share of the gap 100 ms after light off, +0.35 left-instructed and -0.23 "
        "right-instructed, on the fit half",
        "reports/bio/intermediate_conditions.md",
        None,
        lambda p, s: _both_sides("inagaki2019", Direct("both", 0.2), p, s),
        _sides("inagaki2019", Direct("both", 0.2)),
    ),
    Preset(
        "finkelstein_presample", "Finkelstein 2021, a Full distractor before the sample", "input",
        "97% right licks on S5's lick-left trials (56 of 58), one session",
        "docs/bio/scouting_finkelstein2021.md", None, _refused(PRESAMPLE), (PRESAMPLE,),
    ),
    Preset(
        "finkelstein_early", "Finkelstein 2021, a Full distractor 1.6 s before the go cue", "input",
        "64% right licks on S5's lick-left trials (35 of 55) against 37% with none (19 of 51), "
        "one session, and the paper's \"strong early-delay distractors often resulted in a right "
        "lick\"",
        "docs/bio/scouting_finkelstein2021.md, the preprint", 5,
        lambda p, s: _distractor(0.4, p, s),
        (TrialSpec("finkelstein2021", "left", inputs=(Input(0.4),)),),
    ),
    Preset(
        "finkelstein_late", "Finkelstein 2021, a Full distractor 0.8 s before the go cue", "input",
        "40% right licks on S5's lick-left trials (25 of 63) against 37% with none, one session, "
        "and the paper's \"late-delay distractors did not affect behavior\"",
        "docs/bio/scouting_finkelstein2021.md, the preprint", 5,
        lambda p, s: _distractor(1.2, p, s),
        (TrialSpec("finkelstein2021", "left", inputs=(Input(1.2),)),),
    ),
    Preset(
        "inagaki_delays",
        "Inagaki 2019, the thirteen random delays, undisturbed, a calibration and not a "
        "prediction, since the behavioural sigma is set from this curve (D-253)",
        "none",
        "error rate rising 1.83 points per second within session (0.88 to 2.75) and 2.72 pooled "
        "(1.69 to 3.61)",
        "reports/bio/exploratory_delay_errors.md", 1, _delays,
        (TrialSpec("inagaki2019", "right", delay_s=5.0, noise="chen2021"),),
    ),
    Preset(
        "map2024_no_opsin", "000363, SC043's late light with no opsin", "direct",
        "its own pull 0.000 (0.000 to 0.361), spanning zero as D-203 registered, and its "
        "predicted 18.4% (12.8 to 26.4) on its light trials holding its undisturbed 17.7%, the "
        "control of D-259",
        "reports/bio/d259/prediction.md, D-203, D-259", None,
        lambda p, s: _both_sides(LATE, Direct("no_opsin", 5.5), p, s),
        _sides(LATE, Direct("no_opsin", 5.5)),
    ),
    Preset(
        "map2024_left", "000363, left ALM at 5.5 mW in the early delay", "direct",
        "displacement 100 ms after light off, -0.078 right-instructed and -0.031 left-instructed",
        "reports/bio/map2024/light_off_displacement.md, D-206", None,
        lambda p, s: _displacement("left", p, s), _sides("map2024", Direct("left", 5.5)),
    ),
    Preset(
        "map2024_right", "000363, right ALM at 5.5 mW in the early delay", "direct",
        "displacement 100 ms after light off, -0.376 right-instructed and -0.257 left-instructed",
        "reports/bio/map2024/light_off_displacement.md, D-206", None,
        lambda p, s: _displacement("right", p, s), _sides("map2024", Direct("right", 5.5)),
    ),
    Preset(
        "map2024_both", "000363, both ALM at 5.5 mW in the early delay", "direct",
        "displacement 100 ms after light off, -0.711 right-instructed and -0.054 left-instructed",
        "reports/bio/map2024/light_off_displacement.md, D-206", None,
        lambda p, s: _displacement("both", p, s), _sides("map2024", Direct("both", 5.5)),
    ),
    Preset(
        "map2024_late_left", "000363, left ALM at 5.5 mW in the delay's last 0.5 s", "direct",
        "wrong-lick share on the score half, 26.5% right-instructed and 22.3% left-instructed, "
        "against 16.5% and 19.4% registered, a miss and a hit",
        "reports/bio/d259/score.md, D-259, D-264", 6,
        lambda p, s: _by_side(LATE, Direct("left", 5.5), p, s), _sides(LATE, Direct("left", 5.5)),
    ),
    Preset(
        "map2024_late_right", "000363, right ALM at 5.5 mW in the delay's last 0.5 s", "direct",
        "wrong-lick share on the score half, 21.2% right-instructed and 23.8% left-instructed, "
        "against 16.5% and 19.8% registered, two misses",
        "reports/bio/d259/score.md, D-259, D-264", 6,
        lambda p, s: _by_side(LATE, Direct("right", 5.5), p, s), _sides(LATE, Direct("right", 5.5)),
    ),
    Preset(
        "map2024_late_both", "000363, both ALM at 5.5 mW in the delay's last 0.5 s", "direct",
        "wrong-lick share on the score half, 29.6% right-instructed and 25.7% left-instructed, "
        "against 16.5% and 20.0% registered, two misses",
        "reports/bio/d259/score.md, D-259, D-264", 6,
        lambda p, s: _by_side(LATE, Direct("both", 5.5), p, s), _sides(LATE, Direct("both", 5.5)),
    ),
)  # fmt: skip


def run_preset(preset: Preset, params: Parameters | None = None, seed: int = 0) -> dict[str, Any]:
    """The preset's engine numbers, or the refusal and the missing row, beside its measured
    number."""
    p = Parameters.load() if params is None else params
    out: dict[str, Any] = {
        "name": preset.name, "title": preset.title, "channel": preset.channel,
        "measured": preset.measured, "source": preset.source,
        "prediction_row": preset.prediction_row,
    }  # fmt: skip
    try:
        out["engine"] = preset.compute(p, seed)
    except Refusal as e:
        out["refused"] = str(e)
    return out
