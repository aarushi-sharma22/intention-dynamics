"""M5's readers, scripts/bio/m5_readers.py, on twins: synthetic sessions laid out as the authors'
files are, with a planted offset that the reader must give back at every volume it keeps and with
no volume outside its stretches."""

from __future__ import annotations

import importlib.util
import sys
from types import ModuleType, SimpleNamespace
from typing import Any

import numpy as np
import pytest

from intention.bio.data.registry import REPO_ROOT

FDT, FPV, BEH_HZ = 0.018, 7, 200.0
TRIAL_S, JUMP_AT_S = 10.0, 5.0


@pytest.fixture(scope="module")
def rd() -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / "m5_readers.py"
    spec = importlib.util.spec_from_file_location("m5_readers", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["m5_readers"] = module
    spec.loader.exec_module(module)
    return module


def wrap(a: np.ndarray) -> np.ndarray:
    return np.asarray((np.asarray(a) + 180.0) % 360.0 - 180.0)


def bump(ang: np.ndarray, at_deg: np.ndarray, base: float = 1.0) -> np.ndarray:
    """16 ROIs by frames, a bump at the ring angle given per frame."""
    d = ang[:, None] - np.deg2rad(at_deg)[None, :]
    return np.asarray(base + 4.0 * np.exp(3.0 * (np.cos(d) - 1.0)))


# Kim 2017: a visual-shifting compact file.


def k17_session(rd: ModuleType, seed: int = 1) -> tuple[Any, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    n_tr = rd.K17_TRIALS
    total = n_tr * TRIAL_S
    nf = int(total / FDT)
    nf -= nf % FPV
    ft = np.arange(nf) * FDT
    bt = np.arange(int(total * BEH_HZ)) / BEH_HZ
    # the bar: slow, so that a volume's span barely moves it
    bar = 40.0 * np.sin(2 * np.pi * bt / 23.0) + np.cumsum(rng.normal(0, 0.05, bt.size))
    dark = set(range(4, n_tr, 5))  # 16 dark trials, one after every 4 jumps
    jump_t = [k * TRIAL_S + JUMP_AT_S for k in range(n_tr) if k not in dark]
    # the planted offset: a slow walk, and a step of 100 degrees at every jump, so that a volume
    # read after a jump could not pass for one before it
    off_f = np.cumsum(rng.normal(0, 0.3, nf))
    for tj in jump_t:
        off_f[ft >= tj] += 100.0
    bar_f = np.interp(ft, bt, bar)
    phase = -(off_f + bar_f)  # the bump's angle less the bar's is the offset, phase flipped
    f = bump(rd.k17.ANG, phase)
    trials = []
    for k in range(n_tr):
        t0, t1 = k * TRIAL_S, (k + 1) * TRIAL_S
        ix = np.flatnonzero((ft >= t0) & (ft < t1)) + 1
        sb = (bt >= t0) & (bt < t1)
        is_dark = k in dark
        after = np.flatnonzero(ft[ix - 1] >= t0 + JUMP_AT_S)
        jind = np.array([]) if is_dark else np.array([after[0] + 1])
        trials.append(
            SimpleNamespace(
                trial_type="dark" if is_dark else "jump",
                time=bt[sb],
                Bar_pos_estimate=bar[sb] / 360.0 * rd.K17_POSITIONS,
                TP=SimpleNamespace(t=ft[ix - 1], index=ix, jump_ind_in_this_trial=jind),
            )
        )
    r = SimpleNamespace(
        FFF=SimpleNamespace(F=f),
        meta_data=SimpleNamespace(TP_info=SimpleNamespace(n_frames=nf, n_volumes=nf // FPV)),
        event_idx=SimpleNamespace(TP_frame_time=ft),
        shift_jump_trials=np.array(trials, dtype=object),
    )
    return r, {"ft": ft, "off_f": off_f, "jump_t": jump_t, "bar": bar, "bt": bt}


def test_k17_gives_back_the_planted_offset_before_each_jump(rd: ModuleType) -> None:
    r, truth = k17_session(rd)
    out = rd.k17_shifting(r, "twin")
    assert len(out["stretches"]) == rd.K17_JUMPS
    ft, nf = truth["ft"], truth["ft"].size
    close = (np.arange(nf // FPV) + 1) * FPV - 1  # the frame that closes each volume, from 0
    first = np.arange(nf // FPV) * FPV
    for x, tj in zip(out["stretches"], truth["jump_t"], strict=True):
        tjf = ft[np.flatnonzero(ft >= tj)[0]]  # the jump's first frame, as the authors take it
        keep = (ft[close] < tj) & (ft[first] >= tjf - rd.K17_STRETCH_S)
        want = truth["off_f"][close[keep]]
        assert x.size == keep.sum()
        assert 38 <= x.size <= 40  # whole volumes of 0.126 s inside 5 s
        assert np.all(np.isfinite(x))
        assert np.max(np.abs(wrap(x - want))) < 1.0


def test_k17_stops_on_a_missing_field_or_a_short_count(rd: ModuleType) -> None:
    r, _ = k17_session(rd)
    del r.shift_jump_trials[0].Bar_pos_estimate
    with pytest.raises(rd.FormatError):
        rd.k17_shifting(r, "twin")
    r, _ = k17_session(rd)
    r.shift_jump_trials[0].TP.jump_ind_in_this_trial = np.array([])
    with pytest.raises(rd.FormatError):
        rd.k17_shifting(r, "twin")
    r, _ = k17_session(rd)
    r.shift_jump_trials = r.shift_jump_trials[:-1]
    with pytest.raises(rd.FormatError):
        rd.k17_shifting(r, "twin")


def test_k17_environments_reads_the_last_5_s_of_each_trial(rd: ModuleType) -> None:
    r, truth = k17_session(rd, seed=2)
    # the same session laid out as a visual-environment file, the bar from x alone
    bars = []
    for t in r.shift_jump_trials[:10]:
        px = t.Bar_pos_estimate
        bars.append(
            SimpleNamespace(
                time=t.time, Xpos=px + 1.0, TP=SimpleNamespace(t=t.TP.t, index=t.TP.index)
            )
        )
    r.bar_trials = np.array(bars, dtype=object)
    out = rd.k17_environments(r, "twin", "bar_trials")
    ft = truth["ft"]
    close = (np.arange(ft.size // FPV) + 1) * FPV - 1
    for x, t in zip(out["stretches"], bars, strict=True):
        assert 38 <= x.size <= 40
        last = t.TP.t[-1]
        keep = (ft[close] <= last) & (ft[close - FPV + 1] >= last - 5.0)
        keep &= ft[close - FPV + 1] >= t.TP.t[0]
        assert np.max(np.abs(wrap(x - truth["off_f"][close[keep]]))) < 1.0


# Kim 2019: an OFFSET10 for_R file as the scout's `load` returns it.

DESC = ["dark", "forest", "dark", "forest", "dark", "open space", "dark", "open space", "dark",
        "forest", "dark", "forest", "dark", "open space", "dark", "open space", "dark", "one_bar",
        "dark"]  # fmt: skip


def k19_session(
    rd: ModuleType, seed: int = 3, desc: list[str] | None = None
) -> tuple[dict[str, Any], dict[str, Any]]:
    rng = np.random.default_rng(seed)
    desc = DESC if desc is None else desc
    lengths = [3.1] + [12.0 if d != "dark" else 2.0 for d in desc[1:18]]
    edges = np.concatenate([[0.5], 0.5 + np.cumsum(lengths)])
    total = edges[-1] + 1.0
    fdt, planes = 0.017, rd.k19.PLANES
    nf = int(total / fdt)
    ft = np.arange(nf) * fdt
    depths = np.arange(planes) * 5.0
    z = depths[np.arange(nf) % planes]
    bt = np.arange(int(total * 1000)) / 1000.0
    scene = 60.0 * np.sin(2 * np.pi * bt / 31.0) + np.cumsum(rng.normal(0, 0.02, bt.size))
    off_f = np.cumsum(rng.normal(0, 0.3, nf))
    for k, d in enumerate(desc[:18]):
        if d in {"one_bar", "dark"}:
            off_f[(ft >= edges[k]) & (ft <= edges[k + 1])] += 120.0
    ph = off_f + np.interp(ft, bt, scene)  # the phase, in the authors' sign, less the scene
    img = bump(rd.k19.ANG, -ph, base=0.5)
    beh = np.zeros((9, bt.size))
    beh[0] = bt
    beh[2] = scene / 180.0 * 44.0
    beh[5] = 1.0
    s = {
        "img": img,
        "z": z,
        "t": ft,
        "beh": beh,
        "ts": edges[:18],
        "te": edges[1:19],
        "desc": list(desc),
    }
    return s, {"ft": ft, "off_f": off_f}


def test_k19_gives_back_the_planted_offset_in_each_showing(rd: ModuleType) -> None:
    s, truth = k19_session(rd)
    out = rd.k19_offset10(s)
    assert out["showings"] == [2, 4, 6, 8, 10, 12, 14, 16]
    assert len(out["stretches"]) == rd.K19_SHOWINGS
    vol = rd.k19.volumes(s)
    for x, k in zip(out["stretches"], out["showings"], strict=True):
        half = (rd.k19.PLANES - 1) / 2 * 0.017
        m = (vol["t"] - half >= s["ts"][k - 1] + rd.K19_FROM_S) & (
            vol["t"] + half <= s["te"][k - 1]
        )
        assert x.size == m.sum()
        want = np.interp(vol["t"][m], truth["ft"], truth["off_f"])
        good = np.isfinite(x)
        assert good.mean() > 0.9
        assert np.max(np.abs(wrap(x[good] - want[good]))) < 2.0


def test_k19_stops_when_the_showings_differ(rd: ModuleType) -> None:
    desc = list(DESC)
    desc[15] = "dark"
    s, _ = k19_session(rd, desc=desc)
    with pytest.raises(rd.FormatError):
        rd.k19_offset10(s)
    s, _ = k19_session(rd)
    s["ts"], s["te"] = s["ts"][:17], s["te"][:17]
    with pytest.raises(rd.FormatError):
        rd.k19_offset10(s)


def test_held_offset_and_rayleigh(rd: ModuleType) -> None:
    rng = np.random.default_rng(4)
    held = [wrap(30.0 + rng.normal(0, 10, 40)) for _ in range(64)]
    lost = [wrap(rng.uniform(-180, 180) + rng.normal(0, 10, 40)) for _ in range(64)]
    a, b = rd.held_offset(held), rd.held_offset(lost)
    assert a["stretches_used"] == 64
    assert abs(a["own_offset"] - 30.0) < 3.0
    assert a["rayleigh_p"] < 1e-10
    assert b["rayleigh_p"] > 0.01
    few = [np.full(40, np.nan) for _ in range(3)]
    assert rd.held_offset(few)["stretches_used"] == 0
