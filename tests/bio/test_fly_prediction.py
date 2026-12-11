"""The fly prediction's code, scripts/bio/fly_prediction.py and fly_prediction_run.py, on twins and
on the engine: the fit gives back a planted k, the prediction's mean is the engine's own return,
the test's p is exact in both its versions (D-363), the quantity's sign is right, and no lit trial
is read before the freeze or computed on at the fit stage (D-326)."""

from __future__ import annotations

import hashlib
import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import numpy as np
import pytest

from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine.fly import FlyTrial, Light, run_fly
from intention.bio.engine.ring import wrap

SCRIPTS = REPO_ROOT / "scripts" / "bio"


def load(name: str) -> ModuleType:
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def fp() -> ModuleType:
    return load("fly_prediction")


@pytest.fixture(scope="module")
def tw() -> ModuleType:
    return load("fly_prediction_twins")


@pytest.fixture(scope="module")
def run() -> ModuleType:
    return load("fly_prediction_run")


def test_engine_var_is_stationary_far_from_the_start(fp: ModuleType) -> None:
    k, s, r, tau = 0.16, 12.0, 40.0, 2.0
    far = fp.engine_var(k, s, r, tau, np.array([500.0]))
    assert far == pytest.approx(s**2 * (1 - math.exp(-k * tau)) / k + 2 * r, rel=1e-9)
    assert fp.engine_var(0.0, s, r, tau, np.array([3.0])) == pytest.approx(s**2 * tau + 2 * r)


def test_fit_gives_back_a_planted_k(fp: ModuleType, tw: ModuleType) -> None:
    f = {"sigma": 12.0, "R": 40.0, "unreadable": 0.5}
    held, free = [], []
    for i in range(12):
        rng = np.random.default_rng([7, i])
        held.append(fp.fit_fly([tw.dark_twin(f, 0.1559, 0.0, None, rng) for _ in range(2)], tw.DT))
        free.append(fp.fit_fly([tw.dark_twin(f, 0.0, 0.0, None, rng) for _ in range(2)], tw.DT))
    assert 0.08 < float(np.median([x["k"] for x in held])) < 0.3
    assert float(np.median([x["k"] for x in free])) < 0.05
    assert float(np.median([x["sigma"] for x in held])) == pytest.approx(12.0, rel=0.2)


def test_gain_fit_gives_back_a_planted_gain_in_m5_v2s_form(fp: ModuleType, tw: ModuleType) -> None:
    """The leak the twins plant, g times the heading averaged over 0.5 s and taken 0.5 s before, is
    read back as g and removed by the correction. The instantaneous form reads it low."""
    rng = np.random.default_rng(3)
    h = np.cumsum(rng.normal(0, 5, 2000))
    leak = 0.7 * tw.lag_smooth(h[None])[0]
    b = np.cumsum(rng.normal(0, 3, 2000)) + leak
    assert fp.gain_fit([np.asarray(wrap(b))], [h])["g"] == pytest.approx(0.7, abs=0.05)
    rc = fp.corrected(np.asarray(wrap(b)), h, 0.7, float(h[0]))
    assert np.std(np.asarray(wrap(rc - (b - leak) - 0.7 * h[0]))) < 1e-9
    x = h[4:] - h[:-4]
    y = np.asarray(wrap(b[4:] - b[:-4]))
    assert float(np.sum(x * y) / np.sum(x * x)) < 0.6


def test_prediction_mean_is_the_engines_return(fp: ModuleType) -> None:
    on, off = 1.8, 3.6
    spec = FlyTrial(
        "kim2017_two_site_power",
        9.0,
        scene=False,
        lights=(Light("compass", 90.0, on, off, "90-135.8-and-above"),),
    )
    o = run_fly(spec, 3000, seed=11)
    t = o.times
    land = (t >= off + fp.WAIT_S) & (t < off + fp.WAIT_S + fp.LAND_S)
    late = (t >= off + fp.READ_FROM_S) & (t < off + fp.READ_TO_S)
    c = o.anchor[:, land].mean(axis=1)
    d0 = np.asarray(wrap(o.compass[:, land].mean(axis=1) - c))
    p = np.asarray(wrap(o.compass[:, late].mean(axis=1) - c))
    ok = (np.abs(d0) >= fp.PUSH_MIN) & (np.abs(d0) <= fp.PUSH_MAX)
    measured = float(np.mean(((d0 - p) * np.sign(d0))[ok] / np.abs(d0[ok])))
    t_gap = (fp.READ_FROM_S + fp.READ_TO_S) / 2 - (fp.WAIT_S + fp.LAND_S / 2)
    assert measured == pytest.approx(1 - math.exp(-fp.ROW_K * t_gap), abs=0.03)


def test_sign_flip_p_is_exact(fp: ModuleType) -> None:
    assert fp.sign_flip_p([1.0, 1.0, 1.0]) == pytest.approx(1 / 8)
    assert fp.sign_flip_p([2.0, 1.0, 1.0, 1.0]) == pytest.approx(1 / 16)


def test_run_uses_the_chosen_wait(fp: ModuleType, tw: ModuleType, run: ModuleType) -> None:
    """The run on the 11 flies reads at the wait D-362 chose, the one the w2 twin arms were run at,
    and a light on frames 201 to 300 leaves room for its later read in a 71-volume trial."""
    assert run.WINDOW == {"wait_s": 2.142, "read_from": 2.85, "read_to": 3.55}
    assert run.ADMISSION == {"fall_share": 0.7}
    assert fp.FALL_SHARE == 0.7 and tw.FALL_SHARE == fp.FALL_SHARE
    assert tw.ARMS["w2_null"]["wait"] == fp.CHOSEN_WAIT_S
    assert tuple(tw.ARMS["w2_null"]["read"]) == fp.CHOSEN_READ_S
    t = (np.arange(71) + 0.5) * 0.126
    read = np.where(t < 3.6, 0.0, 60.0)
    q = fp.trial_quantity(read, t, 3.6, 5.4, **run.WINDOW)
    assert q["n_p"] > 0 and q["admitted"]
    assert q["T"] == pytest.approx(0.808)
    # the run's call form turns away a trial whose pre-push place stayed full (D-369)
    rng = np.random.default_rng(5)
    _, img = tw.wedge_read(np.zeros((1, 71)), None, np.zeros((1, 71)), 0.02, 0.0, rng=rng)
    q = fp.trial_quantity(read, t, 3.6, 5.4, **run.WINDOW, img=img[0], **run.ADMISSION)
    assert not q["admitted"] and q["fall"] > 0.8


def test_both_versions_of_the_test(fp: ModuleType) -> None:
    flies = [
        {"scored": True, "engine": -5.0, "free": -5.1, "stands": -6.0},
        {"scored": True, "engine": -4.0, "free": -4.2, "stands": -3.9},
        {"scored": True, "engine": -3.0, "free": -3.3, "stands": -2.9},
        {"scored": True, "engine": -6.0, "free": -6.4, "stands": -5.8},
        {"scored": True, "engine": -2.0, "free": -2.5, "stands": -1.9},
        {"scored": False, "engine": 0.0, "free": -9.0, "stands": 0.0},
    ]
    t = fp.test(flies)
    assert t["flies"] == 5
    assert t["p"] == pytest.approx(1 / 32)
    assert t["test"]
    assert t["mean_D_row"] == pytest.approx(np.mean([-0.9, 0.3, 0.4, 0.6, 0.6]))
    assert t["p_row"] == pytest.approx(fp.sign_flip_p([-0.9, 0.3, 0.4, 0.6, 0.6]))
    assert not t["test_row"]
    assert t["condition"] is True  # summed scores -20 against -20.5


def test_quantity_is_signed_toward_c(fp: ModuleType) -> None:
    t = (np.arange(71) + 0.5) * 0.126
    on, off = 1.8, 3.6
    for side in (1.0, -1.0):
        read = np.where(t < on, 0.0, side * 60.0)
        read = np.where(t >= off + fp.READ_FROM_S, side * 40.0, read)
        q = fp.trial_quantity(read, t, on, off)
        assert q["d0"] == pytest.approx(side * 60.0)
        assert q["y"] == pytest.approx(20.0)
        assert q["admitted"]


class Refuses:
    """A trial whose signal may not be touched."""

    def __init__(self, duration: float, enabled: int) -> None:
        self.duration = np.array([duration])
        self.TP_info = SimpleNamespace(enablePowerBox=np.array([enabled]))

    def __getattr__(self, name: str) -> Any:
        if name.startswith("__"):
            raise AttributeError(name)
        raise AssertionError(f"read {name} of a trial the stage may not read")


def test_fit_stage_computes_on_the_dark_trial_only(fp: ModuleType, run: ModuleType) -> None:
    recs = [Refuses(9.0, 1) for _ in range(60)]
    recs.insert(0, Refuses(90.0, 0))
    dark = [i for i, t in enumerate(recs) if fp.is_dark(t)]
    assert dark == [0]
    sess = fp.Session("s", recs, 0)
    rng = np.random.default_rng(0)
    seen = []

    def volumes(t: Any) -> dict[str, Any]:
        seen.append(t)
        img = np.abs(rng.normal(1, 0.3, (708, 16)))
        img[:, 3] += 2
        return {
            "img": img,
            "t": (np.arange(708) + 0.5) * 0.126,
            "head": np.zeros(708),
            "lr": rng.normal(0, 1, 708),
            "bar": np.zeros(708, dtype=bool),
            "flying_d273": np.ones(708, dtype=bool),
            "flying_authors": np.ones(708, dtype=bool),
        }

    run.dark_of(sess, volumes)
    assert seen == [recs[0]]


def test_lit_trials_refused_before_the_freeze(fp: ModuleType, tmp_path: Path) -> None:
    rec = tmp_path / "fit.json.gz"
    rec.write_bytes(b"fit")
    sess = fp.Session("s", np.array(["dark", "lit1", "lit2"], dtype=object), 0)

    def none() -> str:
        raise PermissionError("no committed freeze file")

    with pytest.raises(PermissionError):
        fp.lit_trials(sess, rec, frozen=none)
    with pytest.raises(PermissionError):
        fp.lit_trials(sess, rec, frozen=lambda: "0" * 64)
    good = hashlib.sha256(b"fit").hexdigest()
    assert [t for _, t in fp.lit_trials(sess, rec, frozen=lambda: good)] == ["lit1", "lit2"]


def test_failed_push_reads_back_at_c_after_the_wait(fp: ModuleType, tw: ModuleType) -> None:
    f = {"sigma": 0.0, "R": 1.0, "unreadable": 0.0}
    rng = np.random.default_rng(5)
    trials, t, on, off = tw.lit_twin(f, 0.0, "early", tw.ARMS["failed_a2"], 0.0, bank=None, rng=rng)
    qs = [fp.trial_quantity(tr["read"], t, on, off) for tr in trials]
    during = [float(np.nanmean(np.abs(tr["read"][(t >= on) & (t < off)]))) for tr in trials[:30]]
    assert np.median(during) > 30.0
    assert max(abs(q["d0"]) for q in qs) < 10.0


def test_decay_mismatch_arms_leave_more_light(fp: ModuleType, tw: ModuleType) -> None:
    """The decay mismatch arms (D-368) plant the light's fluorescence with a decay time 1.5 and 2
    times the protocol's, at the chosen wait, and come after every earlier arm so no seed moves."""
    arms = list(tw.ARMS)
    assert arms[34:36] == ["w2_failed_a2_tau150", "w2_failed_a2_tau200"]
    assert arms[36:38] == ["failed_a2_tau150", "failed_a2_tau200"]
    assert all(a.startswith(("wedge_", "w2_wedge_", "fall_", "w2_fall_")) for a in arms[38:])
    assert arms[76:] == [
        "w2_fall_half_s00",
        "w2_fall_half_s25",
        "w2_fall_half_s50",
        "w2_fall_k075_s25",
        "w2_fall_k150_s25",
    ]
    assert tw.ARMS["w2_failed_a2_tau150"]["tau"] == pytest.approx(1.5 * tw.TAU, abs=1e-3)
    assert tw.ARMS["w2_failed_a2_tau200"]["tau"] == pytest.approx(2.0 * tw.TAU, abs=1e-3)
    assert tw.ARMS["w2_failed_a2_tau200"]["wait"] == fp.CHOSEN_WAIT_S
    assert "tau" not in tw.ARMS["w2_failed_a2"]
    f = {"sigma": 0.0, "R": 1e-6, "unreadable": 0.0}
    left = []
    for name in ("w2_failed_a2", "w2_failed_a2_tau200"):
        rng = np.random.default_rng(7)
        trials, t, _on, off = tw.lit_twin(f, 0.0, "early", tw.ARMS[name], 0.0, bank=None, rng=rng)
        j = int(np.argmin(np.abs(t - (off + fp.CHOSEN_WAIT_S))))
        left.append(np.median([abs(tr["read"][j]) for tr in trials[:30]]))
    assert left[1] > 2 * left[0]


def test_wedge_read_gives_back_the_bump_at_the_flys_r(fp: ModuleType, tw: ModuleType) -> None:
    """The wedge-level read (D-369) recovers a planted bump through the authors' population
    vector, and its noise, set per fly from R, gives a dark read error near the square root of R."""
    rng = np.random.default_rng(3)
    bump = np.full((4, 500), 40.0)
    phase, img = tw.wedge_read(bump, None, np.zeros((4, 500)), 1e-4, 0.0, rng=rng)
    assert img.shape == (4, 500, 16)
    assert np.nanmax(np.abs(np.asarray(fp.wrap(phase - 40.0)))) < 1.0
    for r in (9.0, 64.0):
        phase, _ = tw.wedge_read(bump, None, np.zeros((4, 500)), tw.wedge_noise(r), 0.0, rng=rng)
        sd = float(np.sqrt(np.mean(np.asarray(fp.wrap(phase - 40.0)) ** 2)))
        assert sd == pytest.approx(math.sqrt(r), rel=0.15)


def test_admission_rule_turns_away_a_push_that_did_not_move_the_bump(
    fp: ModuleType, tw: ModuleType
) -> None:
    """D-369's rule: the fluorescence at the pre-push place falls when the push moved the bump and
    stays when it did not, so a failed push is turned away and a real one admitted."""
    t = (np.arange(71) + 0.5) * 0.126
    on, off = 1.8, 3.6
    rng = np.random.default_rng(11)
    moved = np.where(t >= on, 90.0, 0.0)
    stayed = np.zeros(71)
    for bump, expect_low in ((moved, True), (stayed, False)):
        _, img = tw.wedge_read(bump[None, :], None, np.zeros((1, 71)), 0.02, 0.0, rng=rng)
        fall = fp.wedge_fall(img[0], t, 0.0, on_s=on, off_s=off, wait_s=fp.CHOSEN_WAIT_S)
        assert (fall < 0.3) is expect_low
    read = np.where(t >= on, 90.0, 0.0)
    _, img = tw.wedge_read(stayed[None, :], None, np.zeros((1, 71)), 0.02, 0.0, rng=rng)
    q = fp.trial_quantity(read, t, on, off, wait_s=2.142, read_from=2.85, read_to=3.55)
    assert q["admitted"]
    q = fp.trial_quantity(
        read, t, on, off, wait_s=2.142, read_from=2.85, read_to=3.55, img=img[0], fall_share=0.5
    )
    assert not q["admitted"] and q["fall"] > 0.8
    assert tw.ARMS["w2_fall_null"]["share"] == tw.FALL_SHARE
    assert tw.ARMS["w2_wedge_null"].get("share") is None
    assert "w2_fall_failed_a2_tau200" in tw.NULLS and "w2_fall_full_s00" not in tw.NULLS
