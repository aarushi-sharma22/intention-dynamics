"""The fly prediction's twin check, nulls and leak twin (`prereg/bio_fly_prediction.md`, D-333,
D-351, D-356, D-359): twin datasets of 11 flies at the 11 unseen flies' seen layout, read through
the protocol's own code (`fly_prediction.py`).

A twin fly takes the sigma, R and unreadable share of one of D-273's 13 read power flies with their
own sigma (`reports/bio/kim2017_scout/step4_flies.json`), drawn without replacement. Each session
has a dark trial of 708 volumes and 60 lit trials of 71, 0.126 s a volume, the light from 1.8 s to
3.6 s or from 3.6 s to 5.4 s as the session's light frames were seen. The bump moves by the engine's
equation, exactly over each volume: a basin at the place c with rate k, c the bump's place at the
trial's start and again at the light's onset (the engine's anchor), sigma noise, and during a
light that pushes, a pull toward the lit site at PULL per s. Half the lit trials have their site 30
to 150 degrees from the bump at the light's onset, with a random sign, and the other half below 30
degrees, so trials near the 30 degree boundary, with read error at the landing, are inside every
arm (D-359).

The read is the population vector of the bump and the lit site, the angle of exp(i bump) + a(t)
exp(i site) + noise, the noise's two parts Gaussian with the square root of R in radians, so the
read error is R where a is 0. a is A_LIT during the light and A_LIT exp(-t/TAU) after its end, t
from the end, TAU the decay record's median (D-356). A volume is unreadable at random at the fly's
share.

The arms:
- full and half: k drawn per fly as the row's 0.1559 per s, or half of it, times exp(s z), z
  standard normal, s the log spread 0, 0.25 or 0.5 (D-359), the same k in the dark and after the
  push,
- null: k of 0, pushes that move the bump, free drift (D-298, D-300),
- failed: k of 0, no pull, the light's fluorescence only, at A_LIT 2 and 1 (D-356), and at the
  chosen wait again with the true decay time 1.5 and 2 times the protocol's TAU, the read's
  correction and windows unchanged (D-368),
- leak: the null with the read bump following the heading, the held path plus g times the heading
  averaged over 0.5 s and taken 0.5 s before, M5 v2's form, at g of 0.51 and 1.0 and, after the
  rehearsal, its dark gain (D-359). The heading paths are M5 v2's bank of Kim 2017's read
  visual-environment flies, their volumes taken as 0.126 s. The steering form adds, from the
  light's end, turning of K sin(c less the bump) with K 1 radian a second, `fly.comparator`,
- sensitivity: k of 0.75 and 1.5 times the row's at log spread 0.25, for the size of return the
  test would miss (D-364),
- each arm again at the shorter wait, prefixed w2 (D-362),
- the decay mismatch at the longer wait, failed_a2_tau150 and failed_a2_tau200 (D-369),
- the admission rule (D-369), prefixed fall and w2_fall: every null, the failed push at 1, 1.5 and
  2 times decay included, and the power at full strength, with a trial admitted only when the
  fluorescence at the pre-push place in the landing window has fallen below FALL_SHARE of its
  pre-light level (`fp.wedge_fall`). These arms read the ring at the wedge level: each volume's
  16 wedges are exp(KAPPA (cos(angle less bump) less 1)) for the bump, a(t) times the same curve
  at the site for the light, and Gaussian wedge noise whose size is set per fly so that the dark
  phase's read error is the fly's R, and the phase is the authors' population vector of those
  wedges (`scout_kim2017_step4.pva`). KAPPA is the median over D-273's read power flies
  (`fly_prediction_bump_profile.py`, bump_profile.json.gz). The other arms keep the vector read
  above, so the rule's arms are compared with each other and with their no-rule twins under the
  wedge read, named in the record.

Each dataset records both versions of the one test (D-363) and the comparison beside (D-364).

Writes reports/bio/fly_prediction/twin_{arm}.json.gz.

    python -I scripts/bio/fly_prediction_twins.py ARM [DATASETS] [KIM2017_DIR] [GAIN]
"""

from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_prediction as fp
import scout_kim2017_step4 as s4

REPO = fp.REPO
OUT = fp.OUT
SEED = 20261210
DT = 0.126
DARK_VOL, LIT_VOL, LIT_PER_SESSION = 708, 71, 60
LIGHTS = {"early": (1.8, 3.6), "late": (3.6, 5.4)}
LAYOUT = {
    "20160613a": ("early", "early"),
    "20160613b": ("early", "early"),
    "20160614a": ("early", "late"),
    "20160614b": ("early", "late"),
    "20160614c": ("early", "early"),
    "20160614d": ("early", "late"),
    "20160614e": ("early", "late"),
    "20160614f": ("late",),
    "20160615a": ("early",),
    "20160615b": ("early", "late"),
    "20160615d": ("early",),
}
PULL = 2.0
TAU = 1.02
K_STEER = 1.0
LAG_V = fp.LAG_V
W2 = {"wait": 2.142, "read": (2.85, 3.55)}
BASE: dict[str, dict[str, Any]] = {
    **{f"full_s{round(s * 100):02d}": {"k": fp.ROW_K, "spread": s} for s in (0.0, 0.25, 0.5)},
    **{f"half_s{round(s * 100):02d}": {"k": fp.ROW_K / 2, "spread": s} for s in (0.0, 0.25, 0.5)},
    "null": {"k": 0.0},
    "failed_a2": {"k": 0.0, "push": False, "a": 2.0},
    "failed_a1": {"k": 0.0, "push": False, "a": 1.0},
    "leak_g051": {"k": 0.0, "g": 0.51},
    "leak_g100": {"k": 0.0, "g": 1.0},
    "leak_g051_steer": {"k": 0.0, "g": 0.51, "steer": True},
    "leak_g100_steer": {"k": 0.0, "g": 1.0, "steer": True},
    "leak_greh": {"k": 0.0, "g": None},
    "leak_greh_steer": {"k": 0.0, "g": None, "steer": True},
}
SENSITIVITY = {
    f"k{round(m * 100):03d}_s25": {"k": fp.ROW_K * m, "spread": 0.25} for m in (0.75, 1.5)
}
# The arms in the order that seeds them, the first three of the shorter wait kept where they were
# first run. The shorter wait (D-362) is two decay times, 17 volumes, with the later read fitted to
# a light on frames 201 to 300, so that no session is left out.
ARMS: dict[str, dict[str, Any]] = {
    **BASE,
    "w2_null": BASE["null"] | W2,
    "w2_failed_a2": BASE["failed_a2"] | W2,
    "w2_full_s50": BASE["full_s50"] | W2,
    **SENSITIVITY,
    **{
        f"w2_{a}": v | W2
        for a, v in (BASE | SENSITIVITY).items()
        if a not in ("null", "failed_a2", "full_s50")
    },
    # The decay mismatch (D-368): the failed push at the chosen wait with the true decay time 1.5
    # and 2 times the TAU the protocol assumes, appended so that every earlier arm keeps its seed.
    "w2_failed_a2_tau150": BASE["failed_a2"] | W2 | {"tau": round(1.5 * TAU, 3)},
    "w2_failed_a2_tau200": BASE["failed_a2"] | W2 | {"tau": round(2.0 * TAU, 3)},
}
# D-369. The decay mismatch at the longer wait, then the wedge read without the rule and with it,
# at both waits, every block appended so that every earlier arm keeps its seed. KAPPA is the bump's
# von Mises concentration, the median over D-273's read power flies (bump_profile.json.gz, half
# width 52 degrees). FALL_SHARE is the rule's share, 0.7, proposed from the sweep of 200-dataset
# trial runs at 0.3 to 0.8 (twin_*_share*_trial.json.gz, the protocol says how). A share=0.40
# token on the command line overrides it for such a sweep.
KAPPA = 1.779
FALL_SHARE = fp.FALL_SHARE
ANG = np.asarray(s4.ANG_DEG, dtype=float)
MISMATCH = {
    "failed_a2_tau150": BASE["failed_a2"] | {"tau": round(1.5 * TAU, 3)},
    "failed_a2_tau200": BASE["failed_a2"] | {"tau": round(2.0 * TAU, 3)},
}
RULED = {
    **{a: BASE[a] for a in ("null", "failed_a2", "failed_a1")},
    **MISMATCH,
    **{a: BASE[a] for a in BASE if a.startswith("leak")},
    **{a: BASE[a] for a in ("full_s00", "full_s25", "full_s50")},
}
WEDGE_ONLY = ("null", "failed_a2", "failed_a2_tau150", "failed_a2_tau200", "full_s00")
ARMS.update(MISMATCH)
ARMS.update({f"wedge_{a}": RULED[a] | {"wedges": True} for a in WEDGE_ONLY})
ARMS.update({f"w2_wedge_{a}": RULED[a] | W2 | {"wedges": True} for a in WEDGE_ONLY})
ARMS.update({f"fall_{a}": v | {"wedges": True, "share": FALL_SHARE} for a, v in RULED.items()})
ARMS.update(
    {f"w2_fall_{a}": v | W2 | {"wedges": True, "share": FALL_SHARE} for a, v in RULED.items()}
)
# The sensitivity under the chosen design (D-364, D-370), run after the choice and appended last so
# that no earlier arm's seed moves: half strength at the three spreads, 0.75 and 1.5 times the
# row's k, under the rule at the chosen wait.
ARMS.update(
    {
        f"w2_fall_{a}": v | W2 | {"wedges": True, "share": FALL_SHARE}
        for a, v in {
            **{k: BASE[k] for k in ("half_s00", "half_s25", "half_s50")},
            **SENSITIVITY,
        }.items()
    }
)


def base_name(arm: str) -> str:
    for p in ("w2_", "wedge_", "fall_"):
        arm = arm.removeprefix(p)
    return arm


NULLS = tuple(a for a in ARMS if base_name(a).startswith(("null", "failed", "leak")))
A_LIT = 2.0


def source_flies() -> list[dict[str, float]]:
    d = json.loads((REPO / "reports/bio/kim2017_scout/step4_flies.json").read_text())
    return [
        {
            "fly": v["fly"],
            "sigma": v["sigma_used"],
            "R": v["R_used"],
            "unreadable": v["floor_shares"]["unstimulated"],
        }
        for k, v in sorted(d.items())
        if "power" in k and v["sigma_from"] == "own"
    ]


def lag_smooth(h: np.ndarray) -> np.ndarray:
    """The heading averaged over 0.5 s and taken 0.5 s before, per row, the first value held."""
    n = h.shape[-1]
    pad = np.concatenate([np.repeat(h[..., :1], 2 * LAG_V, axis=-1), h], axis=-1)
    c = np.cumsum(pad, axis=-1)
    c = np.concatenate([np.zeros((*c.shape[:-1], 1)), c], axis=-1)
    avg = (c[..., LAG_V:] - c[..., :-LAG_V]) / LAG_V
    return np.asarray(avg[..., LAG_V : LAG_V + n])


def ou_step(
    z: np.ndarray, centre: np.ndarray, rate: np.ndarray, sigma: float, rng: np.random.Generator
) -> np.ndarray:
    """One volume of dz = -rate (z less centre) dt + sigma dW, exactly."""
    r = np.maximum(rate, 1e-12)
    keep = np.exp(-r * DT)
    sd = sigma * np.sqrt(np.where(rate > 1e-12, (1 - keep**2) / (2 * r), DT))
    return np.asarray(centre + (z - centre) * keep + sd * rng.standard_normal(z.shape))


def read_of(
    bump: np.ndarray,
    site: np.ndarray | None,
    a: np.ndarray,
    r: float,
    u: float,
    *,
    rng: np.random.Generator,
) -> np.ndarray:
    sd = math.radians(math.sqrt(r))
    v = np.exp(1j * np.deg2rad(bump))
    if site is not None:
        v = v + a * np.exp(1j * np.deg2rad(site))
    v = v + sd * (rng.standard_normal(v.shape) + 1j * rng.standard_normal(v.shape))
    out = np.rad2deg(np.angle(v))
    out[rng.random(out.shape) < u] = np.nan
    return np.asarray(out)


def wedge_read(
    bump: np.ndarray,
    site: np.ndarray | None,
    a: np.ndarray,
    s: float,
    u: float,
    *,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    """The ring at the wedge level (D-369): the bump's von Mises curve of height 1, the light's of
    height a(t) at the site, Gaussian wedge noise of size s, and the authors' population vector
    of the 16 wedges as the phase. Returns the phase, unreadable at random at share u, and the
    wedge image, trials by volumes by 16."""
    img = np.exp(KAPPA * (np.cos(np.deg2rad(ANG - bump[..., None])) - 1))
    if site is not None:
        img = img + a[..., None] * np.exp(KAPPA * (np.cos(np.deg2rad(ANG - site[..., None])) - 1))
    img = img + s * rng.standard_normal(img.shape)
    flat = img.reshape(-1, 16)
    phase = s4.pva(flat)[0].reshape(img.shape[:-1])
    phase[rng.random(phase.shape) < u] = np.nan
    return np.asarray(phase), img


_NOISE: dict[float, float] = {}


def wedge_noise(r: float) -> float:
    """The wedge noise s at which a still bump's phase has read error R, by bisection on 4,000
    volumes with a fixed seed, so that the wedge read matches the fly's R as the vector read did."""
    key = round(float(r), 4)
    if key not in _NOISE:
        target = math.sqrt(max(r, 1e-6))
        rng = np.random.default_rng([SEED, 7, int(key * 10000)])
        noise = rng.standard_normal((4000, 16))
        base = np.exp(KAPPA * (np.cos(np.deg2rad(ANG)) - 1))

        def sd_at(s: float) -> float:
            ph = s4.pva(base[None, :] + s * noise)[0]
            return float(np.sqrt(np.mean(np.asarray(fp.wrap(ph)) ** 2)))

        lo, hi = 1e-4, 5.0
        for _ in range(40):
            mid = math.sqrt(lo * hi)
            lo, hi = (lo, mid) if sd_at(mid) > target else (mid, hi)
        _NOISE[key] = math.sqrt(lo * hi)
    return _NOISE[key]


def heads(
    bank: list[tuple[np.ndarray, np.ndarray]] | None, rows: int, n: int, rng: np.random.Generator
) -> np.ndarray:
    if bank is None:
        return np.zeros((rows, n))
    import m5_leak_twin as lt  # noqa: PLC0415  # only the leak arms need the bank

    return np.array([lt.window(bank, n, rng)[0] for _ in range(rows)], dtype=float)


def dark_twin(
    f: dict[str, float],
    k: float,
    g: float,
    bank: Any,
    rng: np.random.Generator,
    *,
    wedges: bool = False,
) -> dict[str, np.ndarray]:
    h = heads(bank, 1, DARK_VOL, rng)[0]
    z = np.zeros(1)
    path = np.empty(DARK_VOL)
    for j in range(DARK_VOL):
        z = ou_step(z, np.zeros(1), np.full(1, k), f["sigma"], rng)
        path[j] = z[0]
    bump = path + g * lag_smooth(h[None])[0]
    if wedges:
        phase, _ = wedge_read(
            bump, None, np.zeros(1), wedge_noise(f["R"]), f["unreadable"], rng=rng
        )
        return {"phase": phase, "head": h}
    return {"phase": read_of(bump, None, np.zeros(1), f["R"], f["unreadable"], rng=rng), "head": h}


def lit_twin(
    f: dict[str, float],
    k: float,
    kind: str,
    arm: dict[str, Any],
    g: float,
    *,
    bank: Any,
    rng: np.random.Generator,
) -> tuple[list[dict[str, Any]], np.ndarray, float, float]:
    n = LIT_PER_SESSION
    on, off = LIGHTS[kind]
    t = (np.arange(LIT_VOL) + 0.5) * DT
    far = np.arange(n) < n // 2
    dist = np.where(far, rng.uniform(fp.PUSH_MIN, fp.PUSH_MAX, n), rng.uniform(0, fp.PUSH_MIN, n))
    sign = rng.choice((-1.0, 1.0), n)
    h = heads(bank, n, LIT_VOL, rng)
    steer = bool(arm.get("steer"))
    a_lit = float(arm.get("a", A_LIT))
    tau = float(arm.get("tau", TAU))
    push = bool(arm.get("push", True))
    z, c = np.zeros(n), np.zeros(n)
    hs = h.copy()
    path = np.empty((n, LIT_VOL))
    site = np.zeros(n)
    rate = np.full(n, k)
    for j in range(LIT_VOL):
        if t[j] >= on and (j == 0 or t[j - 1] < on):
            c = z.copy()
            site = z + sign * dist
        lit = on <= t[j] < off
        if lit and push:
            tot = rate + PULL
            centre = (rate * c + PULL * site) / tot
            z = ou_step(z, centre, tot, f["sigma"], rng)
        else:
            z = ou_step(z, c, rate, f["sigma"], rng)
        path[:, j] = z
        if steer and g and t[j] >= off and j + 1 < LIT_VOL:
            seen = z + g * lag_smooth(hs[:, : j + 1])[:, -1]
            turn = K_STEER * math.degrees(1.0) * np.sin(np.deg2rad(c - seen)) * DT
            hs[:, j + 1 :] += turn[:, None]
    bump = path + g * lag_smooth(hs)
    a = np.where(t < on, 0.0, np.where(t < off, a_lit, a_lit * np.exp(-(t - off) / tau)))
    if arm.get("wedges"):
        a2 = np.broadcast_to(a[None, :], bump.shape)
        read, img = wedge_read(
            bump,
            np.broadcast_to(site[:, None], bump.shape),
            a2,
            wedge_noise(f["R"]),
            f["unreadable"],
            rng=rng,
        )
        return [{"read": read[i], "head": hs[i], "img": img[i]} for i in range(n)], t, on, off
    read = read_of(bump, site[:, None], a[None, :], f["R"], f["unreadable"], rng=rng)
    return [{"read": read[i], "head": hs[i]} for i in range(n)], t, on, off


def dataset(
    arm: dict[str, Any],
    g_leak: float,
    bank: Any,
    rng: np.random.Generator,
    src: list[dict[str, float]],
) -> dict[str, Any]:
    pick = rng.choice(len(src), len(LAYOUT), replace=False)
    flies = []
    for i, (_name, sessions) in enumerate(LAYOUT.items()):
        f = src[pick[i]]
        k = arm["k"] * math.exp(arm.get("spread", 0.0) * rng.standard_normal())
        wedges = bool(arm.get("wedges"))
        dark = [dark_twin(f, k, g_leak, bank, rng, wedges=wedges) for _ in sessions]
        fit = fp.fit_fly(dark, DT)
        qs = []
        for kind in sessions:
            trials, t, on, off = lit_twin(f, k, kind, arm, g_leak, bank=bank, rng=rng)
            for tr in trials:
                rc = fp.corrected(tr["read"], tr["head"], fit["g"], float(tr["head"][0]))
                win: dict[str, Any] = {}
                if "wait" in arm:
                    win = {
                        "wait_s": arm["wait"],
                        "read_from": arm["read"][0],
                        "read_to": arm["read"][1],
                    }
                if arm.get("share") is not None:
                    win |= {"img": tr["img"], "fall_share": arm["share"]}
                qs.append(fp.trial_quantity(rc, t, on, off, **win))
        sc = fp.fly_scores(fit, qs)
        # trials the rule alone turned away: in the push band with a later read, fall at or above
        # the share
        turned = sum(
            1
            for q in qs
            if math.isfinite(q["y"])
            and fp.PUSH_MIN <= abs(q["d0"]) <= fp.PUSH_MAX
            and not q["admitted"]
        )
        flies.append(
            {
                "k_true": k,
                "k": fit["k"],
                "g": fit["g"],
                "sigma": fit["sigma"],
                "R": fit["R"],
                "turned_away_by_rule": turned,
            }
            | sc
        )
    return {"flies": flies, "test": fp.test(flies)}


def summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    import m5_leak_twin as lt  # noqa: PLC0415  # its interval and verdict

    n = len(results)
    out: dict[str, Any] = {"datasets": n}
    for key in ("test", "test_row", "condition", "test_and_condition"):
        k = sum(1 for r in results if r["test"].get(key))
        out[key] = {"share": k / n, "interval": lt.wilson(k, n)}
        out[key]["verdict_as_null"] = lt.verdict(out[key]["interval"])
    fl = [f for r in results for f in r["flies"]]
    out["flies_scored_median"] = float(np.median([r["test"].get("flies", 0) for r in results]))
    out["admitted_median"] = float(np.median([f.get("admitted", 0) for f in fl]))
    out["turned_away_by_rule_median"] = float(np.median([f["turned_away_by_rule"] for f in fl]))
    out["k_fit_median_q05_q95"] = np.nanpercentile([f["k"] for f in fl], [50, 5, 95]).tolist()
    out["g_fit_median_q05_q95"] = np.nanpercentile([f["g"] for f in fl], [50, 5, 95]).tolist()
    meas = [f["return_measured"] for f in fl if "return_measured" in f]
    out["return_measured_median"] = float(np.median(meas)) if meas else None
    return out


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    # an optional share=0.40 token overrides the rule's share, for the sweep that proposes it
    share_arg = [a for a in argv if a.startswith("share=")]
    argv = [a for a in argv if not a.startswith("share=")]
    name = argv[1]
    arm = dict(ARMS[name])
    if share_arg:
        if arm.get("share") is None:
            raise SystemExit(f"{name} has no admission rule to set a share on")
        arm["share"] = float(share_arg[0].split("=", 1)[1])
    n_data = int(argv[2]) if len(argv) > 2 else 1000
    bank = None
    g_leak = 0.0
    if "g" in arm:
        import m5_leak_twin as lt  # noqa: PLC0415  # the bank reads the read VE flies' files

        pool = lt.bank_k17(Path(argv[3]))
        bank = [s for segs in pool.values() for s in segs]
        g_leak = float(arm["g"]) if arm["g"] is not None else float(argv[4])
    git = ["git", "-C", str(REPO)]
    commit = subprocess.run(
        [*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    dirty = subprocess.run(
        [*git, "status", "--porcelain", "--", ".", ":(exclude)reports"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    src = source_flies()
    rng = np.random.default_rng([SEED, list(ARMS).index(name)])
    t0 = time.time()
    results = []
    for i in range(n_data):
        results.append(dataset(arm, g_leak, bank, rng, src))
        if (i + 1) % 50 == 0:
            print(name, i + 1, round(time.time() - t0, 1), flush=True)
    res = {
        "arm": name,
        "settings": arm
        | {
            "g_used": g_leak,
            "a_lit": arm.get("a", A_LIT),
            "tau_s": arm.get("tau", TAU),
            "tau_protocol_s": TAU,
            "pull_per_s": PULL,
            "wait_s": arm.get("wait", fp.WAIT_S),
            "read_s": list(arm.get("read", (fp.READ_FROM_S, fp.READ_TO_S))),
        },
        "null": name in NULLS,
        "summary": summary(results),
        "tests": [r["test"] for r in results],
        "commit": commit,
        "tree_clean": not dirty,
        "seconds": round(time.time() - t0, 1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    tail = "" if n_data >= 1000 else "_trial"
    if share_arg:
        tail = f"_share{round(arm['share'] * 100):03d}{tail}"
    (OUT / f"twin_{name}{tail}.json.gz").write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )
    print(name, json.dumps(res["summary"], default=float), "done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
