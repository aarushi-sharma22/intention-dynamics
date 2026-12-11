"""The fly prediction on Kim 2017's 11 unseen flies (`prereg/bio_fly_prediction.md`, D-333, D-347,
D-351 and her first reading's rulings, D-356 to D-361): the read, the fit on the dark trials, the
freeze, the lit trials' quantities, the three models, the scores, the sign-flip test and the
condition.

The read is the bump's phase by D-273's population vector (`scout_kim2017_step4.pva`), readable
where its amplitude is at or above the floor, the floor taken on the dark trial alone. The heading
is the dark pattern's position, Xpos, in degrees by M5 v2's `bar_deg`, unwrapped, and the heading
the bump could follow is taken in M5 v2's form, averaged over 0.5 s and taken 0.5 s before
(`lagged`, D-342). The turning gain g is the least-squares slope of the bump's change on that lagged
heading's change over 4-volume steps in the dark trials, and every read used is the phase less g
times the lagged heading's change since the trial's start.

The fit, per fly on its dark trials: sigma and R by the multi-lag line on lags 1 to 8 volumes over
every pair of readable volumes, and k by least squares of the pooled variance at lags 1 to 80
against the engine's own form for a bump that starts at its place c at the trial's start (the
engine's anchor), sigma and R held. A lit trial is read only after the fit record's SHA-256 is in a
committed freeze file.

The quantity, per lit trial: c in the last 1 s before the light, L in a 0.5 s window that starts a
wait after the light's end, once the light's fluorescence has decayed (D-356), P in a later window,
d0 = L less c, and y = the change from L to P signed positive toward c, over T from the landing
window's centre to the later window's. A trial is admitted when |d0| is 30 to 150 degrees and each
window has a readable volume. The first design waited three decay times (WAIT_S, READ_FROM_S,
READ_TO_S). D-362 chose the shorter wait of two decay times on the twins (CHOSEN_WAIT_S,
CHOSEN_READ_S), which the run on the 11 flies uses.
"""

from __future__ import annotations

import hashlib
import itertools
import math
import subprocess
import sys
import zipfile
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
import m5_readers as rd
import scout_kim2017_step4 as s4

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "fly_prediction"
FREEZE = OUT / "freeze.txt"
ZIP = "04._powerbox_bump_shifting.zip"
ZIP_DIR = "04. powerbox bump shifting"

ROW_K, ROW_W = 0.1559, 150.0
LINE_LAGS = np.arange(1, 9)
K_LAGS = np.arange(1, 81)
K_MAX = 2.0
GAIN_STEP = 4
LAG_V = 4
DARK_MIN_S = 80.0
PRE_S, LAND_S = 1.0, 0.5
# The wait after the light's end before the landing is read: three decay times of the lit site's
# fluorescence, the median 1.02 s over D-273's 21 read power flies (`fly_prediction_decay.py`,
# reports/bio/fly_prediction/decay.json.gz, D-356), rounded up to 25 whole volumes of 0.126 s. The
# later read ends 5.35 s after the light, where the 9 s trial ends for a light on frames 101 to
# 200. A light on frames 201 to 300 leaves 3.55 s, so its trial has no later read and is left out.
WAIT_S = 3.15
READ_FROM_S, READ_TO_S = 4.35, 5.35
# The wait D-362 chose on the twins: two decay times, 17 whole volumes, 2.142 s, with the later read
# from 2.85 s to 3.55 s after the light's end, which a light on frames 201 to 300 leaves room for
# (its trial's last volume ends 8.946 s in), so every session is scored. Every null passed at this
# wait under D-298 and D-300 (twin_w2_*.json.gz). T is 0.808 s.
CHOSEN_WAIT_S = 2.142
CHOSEN_READ_S = (2.85, 3.55)
# D-369's admission rule at the share D-370 accepted: a lit trial is admitted only when the
# fluorescence at the pre-push place in the landing window has fallen below this share of its
# pre-light level (wedge_fall). Proposed from the share sweep (twin_*_share*_trial.json.gz) and
# chosen under D-369's rule by the 40 arms at 3c04b6d (the protocol's choice section).
FALL_SHARE = 0.7
PUSH_MIN, PUSH_MAX = 30.0, 150.0
MIN_TRIALS = 10
LOOP_R = 0.5
BAR_Y = 1.5
FLOOR_SEED = "fly_prediction_floor"

Arr = np.ndarray


def wrap(a: Any) -> Any:
    return (np.asarray(a, dtype=float) + 180.0) % 360.0 - 180.0


def cmean(a: Arr) -> float:
    return s4.cmean(a)


# ---- the fit -------------------------------------------------------------------------------------


def lag_pairs(reads: Sequence[Arr], lag: int) -> tuple[Arr, Arr]:
    """Every pair of readable volumes ``lag`` apart in each stretch: their wrapped change and the
    first volume's index from the stretch's start."""
    dz, t0 = [], []
    for r in reads:
        if r.size <= lag:
            continue
        d = wrap(r[lag:] - r[:-lag])
        m = np.isfinite(d)
        dz.append(d[m])
        t0.append(np.flatnonzero(m).astype(float))
    if not dz:
        return np.array([]), np.array([])
    return np.concatenate(dz), np.concatenate(t0)


def line_fit(reads: Sequence[Arr], dt: float) -> dict[str, float]:
    """sigma (degrees a root second) and R (square degrees) by the multi-lag line on lags 1 to 8."""
    var = []
    for k in LINE_LAGS:
        d, _ = lag_pairs(reads, int(k))
        var.append(float(np.mean(d**2)) if d.size > 1 else float("nan"))
    v = np.asarray(var)
    if not np.all(np.isfinite(v)):
        return {"sigma": float("nan"), "R": float("nan"), "variances": var}
    slope, icpt = np.polyfit(LINE_LAGS, v, 1)
    return {
        "sigma": float(math.sqrt(slope / dt)) if slope > 0 else float("nan"),
        "R": float(max(icpt / 2, 0.0)),
        "variances": var,
    }


def engine_var(k: float, sigma: float, r: float, tau: float, t0: Arr) -> float:
    """The engine's mean squared change over ``tau`` s for a bump that started at its place at time
    0, over pairs starting at times ``t0`` s, with read error R at each end."""
    s2 = sigma**2
    if k < 1e-9:
        return float(s2 * tau + 2 * r)
    a = (1 - math.exp(-k * tau)) ** 2 * s2 * (1 - np.exp(-2 * k * t0)) / (2 * k)
    b = s2 * (1 - math.exp(-2 * k * tau)) / (2 * k)
    return float(np.mean(a) + b + 2 * r)


def k_fit(reads: Sequence[Arr], dt: float, sigma: float, r: float) -> dict[str, Any]:
    """k by least squares of the pooled mean square at lags 1 to 80 against the engine's form."""
    obs, starts, taus = [], [], []
    for lag in K_LAGS:
        d, t0 = lag_pairs(reads, int(lag))
        if d.size < 2:
            continue
        obs.append(float(np.mean(d**2)))
        starts.append(t0 * dt)
        taus.append(float(lag) * dt)
    if len(obs) < 10 or not (math.isfinite(sigma) and math.isfinite(r)):
        return {"k": float("nan"), "lags": len(obs)}
    o = np.asarray(obs)

    def loss(k: float) -> float:
        m = np.array(
            [engine_var(k, sigma, r, tau, t0) for tau, t0 in zip(taus, starts, strict=True)]
        )
        return float(np.sum((o - m) ** 2))

    res = minimize_scalar(loss, bounds=(0.0, K_MAX), method="bounded", options={"xatol": 1e-4})
    k = float(res.x)
    if loss(0.0) <= res.fun:
        k = 0.0
    return {"k": k, "lags": len(obs), "observed": obs}


def lagged(head: Arr) -> Arr:
    """M5 v2's form of the heading the bump follows: averaged over 0.5 s (LAG_V volumes) and taken
    0.5 s before, the first value held before the stretch's start (D-342, D-347)."""
    h = np.asarray(head, dtype=float)
    pad = np.concatenate([np.repeat(h[:1], 2 * LAG_V), h])
    c = np.concatenate([[0.0], np.cumsum(pad)])
    avg = (c[LAG_V:] - c[:-LAG_V]) / LAG_V
    return np.asarray(avg[LAG_V : LAG_V + h.size])


def gain_fit(bumps: Sequence[Arr], heads: Sequence[Arr]) -> dict[str, float]:
    """The least-squares slope of the bump's change on the lagged heading's change over 4-volume
    steps."""
    db, dh = [], []
    for b, h in zip(bumps, heads, strict=True):
        if b.size <= GAIN_STEP:
            continue
        hl = lagged(h)
        x = hl[GAIN_STEP:] - hl[:-GAIN_STEP]
        y = wrap(b[GAIN_STEP:] - b[:-GAIN_STEP])
        m = np.isfinite(x) & np.isfinite(y)
        db.append(y[m])
        dh.append(x[m])
    if not db:
        return {"g": float("nan"), "pairs": 0}
    y, x = np.concatenate(db), np.concatenate(dh)
    if x.size < 3 or float(np.var(x)) == 0.0:
        return {"g": 0.0, "pairs": int(x.size)}
    return {"g": float(np.sum(x * y) / np.sum(x * x)), "pairs": int(x.size)}


def corrected(phase: Arr, head: Arr, g: float, h0: float) -> Arr:
    """The read less g times the lagged heading's change since h0, the heading at the start."""
    return np.asarray(wrap(phase - g * (lagged(head) - h0)))


def fit_fly(dark: Sequence[dict[str, Arr]], dt: float) -> dict[str, Any]:
    """One fly's numbers from its dark trials, each a dict of ``phase`` (nan where unreadable) and
    ``head`` (the unwrapped heading in degrees), every volume from the trial's start."""
    gain = gain_fit([d["phase"] for d in dark], [d["head"] for d in dark])
    g = gain["g"] if math.isfinite(gain["g"]) else 0.0
    reads = [corrected(d["phase"], d["head"], g, float(d["head"][0])) for d in dark]
    line = line_fit(reads, dt)
    kk = k_fit(reads, dt, line["sigma"], line["R"])
    allr = np.concatenate([d["phase"] for d in dark])
    return {
        "g": g,
        "gain_pairs": gain["pairs"],
        "sigma": line["sigma"],
        "R": line["R"],
        "k": kk["k"],
        "line_variances": line["variances"],
        "k_lags": kk["lags"],
        "unreadable": float(np.mean(~np.isfinite(allr))),
        "volumes": int(allr.size),
        "dt": dt,
    }


# ---- the lit trials ------------------------------------------------------------------------------


def window_mean(read: Arr, t: Arr, lo: float, hi: float) -> tuple[float, int]:
    m = (t >= lo) & (t < hi) & np.isfinite(read)
    return (cmean(read[m]), int(m.sum())) if m.any() else (float("nan"), 0)


def wedge_fall(img: Arr, t: Arr, c: float, *, on_s: float, off_s: float, wait_s: float) -> float:
    """D-369's admission rule's number: the fluorescence at the pre-push place c, the wedge whose
    centre is nearest c, each volume's value less that volume's minimum over the 16 wedges as the
    authors' phase takes them, averaged over the landing window and divided by the same average
    over the second before the light. 1 means the fluorescence at c has not fallen, 0 that it has
    gone. nan when either window has no volume or the pre-light level is not positive."""
    i = int(np.argmin(np.abs(np.asarray(wrap(np.asarray(s4.ANG_DEG, dtype=float) - c)))))
    x = np.asarray(img, dtype=float)
    f = x[:, i] - x.min(axis=1)
    pre = (t >= on_s - PRE_S) & (t < on_s) & np.isfinite(f)
    land = (t >= off_s + wait_s) & (t < off_s + wait_s + LAND_S) & np.isfinite(f)
    if not pre.any() or not land.any() or not f[pre].mean() > 0:
        return float("nan")
    return float(f[land].mean() / f[pre].mean())


def trial_quantity(
    read: Arr,
    t: Arr,
    on_s: float,
    off_s: float,
    *,
    wait_s: float = WAIT_S,
    read_from: float = READ_FROM_S,
    read_to: float = READ_TO_S,
    img: Arr | None = None,
    fall_share: float | None = None,
) -> dict[str, Any]:
    """c, the landing, the push, the later read and y on one lit trial's corrected read, its
    volumes' times ``t`` in the trial's clock. With ``img`` (volumes by 16 wedges) and
    ``fall_share`` given, D-369's admission rule applies as well: the trial is admitted only when
    the fluorescence at c in the landing window has fallen below that share of its pre-light
    level (``wedge_fall``)."""
    c, n_c = window_mean(read, t, on_s - PRE_S, on_s)
    land, n_l = window_mean(read, t, off_s + wait_s, off_s + wait_s + LAND_S)
    p, n_p = window_mean(read, t, off_s + read_from, off_s + read_to)
    d0 = float(wrap(land - c)) if n_c and n_l else float("nan")
    y = float(-np.sign(d0) * wrap(p - land)) if n_p and math.isfinite(d0) else float("nan")
    ok = bool(math.isfinite(y) and PUSH_MIN <= abs(d0) <= PUSH_MAX)
    fall = float("nan")
    if img is not None and fall_share is not None and n_c:
        fall = wedge_fall(img, t, c, on_s=on_s, off_s=off_s, wait_s=wait_s)
        ok = bool(ok and math.isfinite(fall) and fall < fall_share)
    t_gap = (read_from + read_to) / 2 - (wait_s + LAND_S / 2)
    return {
        "c": c,
        "land": land,
        "p": p,
        "d0": d0,
        "y": y,
        "n_c": n_c,
        "n_l": n_l,
        "n_p": n_p,
        "T": t_gap,
        "fall": fall,
        "admitted": ok,
    }


@dataclass(frozen=True)
class Model:
    """A model's numbers for one fly: k (0 for free drift), sigma and R."""

    name: str
    k: float
    sigma: float
    r: float


def predict(m: Model, q: dict[str, Any]) -> tuple[float, float]:
    """The model's mean and variance for y on an admitted trial."""
    t_gap, k = q["T"], m.k
    keep = math.exp(-k * t_gap)
    proc = m.sigma**2 * t_gap if k < 1e-9 else m.sigma**2 * (1 - keep**2) / (2 * k)
    mu = abs(q["d0"]) * (1 - keep)
    v = proc + keep**2 * m.r / q["n_l"] + m.r / q["n_p"] + (1 - keep) ** 2 * m.r / q["n_c"]
    return mu, v


def log_density(y: float, mu: float, v: float) -> float:
    return -0.5 * math.log(2 * math.pi * v) - (y - mu) ** 2 / (2 * v)


def models_for(fit: dict[str, Any]) -> list[Model]:
    """The engine with the fly's own numbers, free drift with no holding, and the engine as it
    stands: the row's k with the fly's own sigma and R (D-359)."""
    return [
        Model("engine", fit["k"], fit["sigma"], fit["R"]),
        Model("free", 0.0, fit["sigma"], fit["R"]),
        Model("stands", ROW_K, fit["sigma"], fit["R"]),
    ]


def fly_scores(fit: dict[str, Any], trials: Sequence[dict[str, Any]]) -> dict[str, Any]:
    adm = [q for q in trials if q["admitted"]]
    out: dict[str, Any] = {"admitted": len(adm), "lit": len(trials)}
    if not adm or not all(math.isfinite(fit[k]) for k in ("k", "sigma", "R")) or fit["sigma"] <= 0:
        return out | {"scored": False}
    for m in models_for(fit):
        out[m.name] = float(np.mean([log_density(q["y"], *predict(m, q)) for q in adm]))
    keep = math.exp(-fit["k"] * adm[0]["T"])
    out |= {
        "scored": len(adm) >= MIN_TRIALS,
        "return_measured": float(np.mean([q["y"] / abs(q["d0"]) for q in adm])),
        "return_predicted": float(1 - keep),
        "return_rows": float(1 - math.exp(-ROW_K * adm[0]["T"])),
    }
    return out


def sign_flip_p(d: Sequence[float]) -> float:
    """One-sided p of the mean of d over every sign flip."""
    x = np.asarray(d, dtype=float)
    obs = float(x.mean())
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=x.size)))
    flips = (signs * x).mean(axis=1)
    return float(np.mean(flips >= obs - 1e-12))


def test(per_fly: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Both versions of the one test (D-363), each against free drift by sign flips: the engine
    with each fly's own k (`test`) and with the landscape row's k (`test_row`). The comparison of
    the two engines, reported beside and not a condition (D-364), is `condition`."""
    sc = [f for f in per_fly if f.get("scored")]
    if not sc:
        return {"flies": 0}
    d = [f["engine"] - f["free"] for f in sc]
    d_row = [f["stands"] - f["free"] for f in sc]
    p, p_row = sign_flip_p(d), sign_flip_p(d_row)
    cond = float(sum(f["engine"] for f in sc)) > float(sum(f["stands"] for f in sc))
    return {
        "flies": len(sc),
        "mean_D": float(np.mean(d)),
        "p": p,
        "test": p <= 0.05,
        "mean_D_row": float(np.mean(d_row)),
        "p_row": p_row,
        "test_row": p_row <= 0.05,
        "condition": cond,
        "test_and_condition": bool(p <= 0.05 and cond),
    }


# ---- the files -----------------------------------------------------------------------------------


@dataclass
class Session:
    """One listed session's trial records, loaded whole (the file holds every trial's frames)."""

    name: str
    records: Any
    dark_index: int = -1
    notes: list[str] = field(default_factory=list)


def is_dark(t: Any) -> bool:
    """A trial with no light and a long duration, fields counted at admission."""
    tp = t.TP_info
    return (
        float(np.asarray(t.duration).ravel()[0]) >= DARK_MIN_S
        and int(np.asarray(getattr(tp, "enablePowerBox", 0)).ravel()[0]) != 1
    )


def open_session(z: zipfile.ZipFile, member: str, name: str) -> Session:
    recs = np.atleast_1d(s4.load(z, member).trials)
    dark = [i for i, t in enumerate(recs) if is_dark(t)]
    if len(dark) != 1:
        raise ValueError(f"{name}: {len(dark)} dark trials, one expected")
    return Session(name, recs, dark[0])


def volumes_of(t: Any) -> dict[str, Arr]:
    """One trial's volumes: the image channel's 16 ROIs, each volume's mean time, Xpos and Ypos
    at the volume's closing frame, and the wing channels' volume means."""
    tp = t.TP_info
    pb = np.atleast_1d(tp.powerBox)[0]
    odd, even = bool(pb.oddLines), bool(pb.evenLines)
    if odd == even:
        raise ValueError("light on both or neither set of lines")
    roi_a = np.atleast_1d(t.ROIs)[0].ROI_A
    img_s = s4.ser(roi_a, "time_series_even" if odd else "time_series_odd")
    fpv = int(tp.n_frames_per_volume)
    img, vf, _ = s4.volumes(img_s, fpv)
    nv = img.shape[0]
    b = t.behavior_downsampled_to_TP
    close = (np.arange(nv) + 1) * fpv - 1

    def ch(name: str) -> Arr:
        return np.asarray(getattr(b, name), dtype=float).ravel()

    tf = ch("time")
    head = np.rad2deg(np.unwrap(np.deg2rad(rd.bar_deg(ch("Xpos")[close] - 1))))
    return {
        "img": img,
        "t": s4.frame_means(tf, nv, fpv),
        "t_frame": tf,
        "head": head,
        "lr": s4.frame_means(ch("L_R"), nv, fpv),
        "bar": ch("Ypos")[close] > BAR_Y,
        "flying_d273": ~(
            (s4.frame_means(ch("LWB"), nv, fpv) < 2) & (s4.frame_means(ch("Freq"), nv, fpv) < 1)
        ),
        "flying_authors": s4.frame_means(ch("LWB"), nv, fpv) > 2,
        "vf": vf,
        "fpv": np.array([fpv]),
    }


def phase_of(img: Arr, floor: float) -> tuple[Arr, Arr]:
    ph, amp = s4.pva(s4.dff(img))
    return np.where((amp >= floor) & np.isfinite(ph), ph, np.nan), amp


def dark_floor(img: Arr, key: str) -> float:
    return s4.floor_of(s4.dff(img), np.random.default_rng(s4.seed(FLOOR_SEED, key)))


def checks(v: dict[str, Arr]) -> dict[str, Any]:
    """The two instrument checks on a dark trial: no bar shown, and Xpos moving with L_R."""
    dh = np.diff(v["head"])
    lr = v["lr"][1:]
    r = float(np.corrcoef(dh, lr)[0, 1]) if np.std(dh) > 0 and np.std(lr) > 0 else float("nan")
    return {
        "bar_volumes": int(v["bar"].sum()),
        "no_bar": bool(not v["bar"].any()),
        "loop_r": r,
        "closed_loop": bool(math.isfinite(r) and abs(r) >= LOOP_R),
    }


def frozen_hash() -> str:
    """The fit record's SHA-256 from the committed freeze file, refused when it is not committed."""
    rel = FREEZE.relative_to(REPO)
    git = ["git", "-C", str(REPO)]
    tracked = (
        subprocess.run(
            [*git, "ls-files", "--error-unmatch", str(rel)], capture_output=True, check=False
        ).returncode
        == 0
    )
    clean = (
        subprocess.run([*git, "diff", "--quiet", "HEAD", "--", str(rel)], check=False).returncode
        == 0
    )
    if not (tracked and clean):
        raise PermissionError("no committed freeze file, so no lit trial is read")
    return FREEZE.read_text().split()[0]


def lit_trials(
    sess: Session, fit_record: Path, *, frozen: Callable[[], str] = frozen_hash
) -> list[tuple[int, Any]]:
    """The lit trials, given only when the fit record's SHA-256 matches the committed freeze."""
    want = frozen()
    got = hashlib.sha256(fit_record.read_bytes()).hexdigest()
    if got != want:
        raise PermissionError("the fit record does not match the freeze")
    return [(i, t) for i, t in enumerate(sess.records) if i != sess.dark_index]


def light_window(t: Any, v: dict[str, Arr]) -> tuple[float, float]:
    tp = t.TP_info
    s, e = int(tp.powerBoxStartFrame), int(tp.powerBoxEndFrame)
    tf = v["t_frame"]
    return float(tf[s - 1]), float(tf[e - 1])


def powers(t: Any) -> list[float]:
    return [float(np.asarray(p.powers).ravel()[0]) for p in np.atleast_1d(t.TP_info.powerBox)]
