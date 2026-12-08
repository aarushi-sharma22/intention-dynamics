"""D-319's twin checks, reading no data, provisional because the contest protocol is not written.

Each check simulates whole datasets at the number of animals D-319 names, 1,000 with the effect
planted and 1,000 null, and applies one test whose null is built from the animals' labels. A check
reaches the bars when the planted datasets reject at 80% or more and the null ones at 5% or less
(the standing bars), the null's false-alarm interval judged under D-298's limits.

The mouse. Every twin runs Chen's fitted store (``fk.store_at(1.0)``, D-183) with the toy's own
ball (``fk.ball``), held at its instructed side's stable point and run from the delay's start. A
mouse's noise sigma is drawn from Chen's 57 per-session sigmas at the shared store, the session
flagged for its noise ratio left out (`reports/bio/chen_fit/exploratory_lifetime.md`, D-119), so
the between-mouse spread planted is Chen's between-session spread. Its reads are the ball's 50 ms
bin means plus Gaussian read error whose variance is Chen's median of R times units recording,
67.3 (`reports/bio/runs/nuisance_table.json.gz`, D-134), over the mouse's own units, derived on
the assumption that a linear read's variance falls as one over the units. Each Li mouse keeps its
own intact sessions' counts from the data cards: undisturbed performing trials, analysable
one-sided and bilateral silenced trials, its delay, and the median of its sessions' median units
recording an analysable trial (`reports/data_cards/li2016.md`, `li2016_silencing_counts.md`). The
light's timing is the card's measured median for codes 4 and 6 (rule C6). Every one-sided code is
run at code 4's early-delay timing, an approximation for the sessions with codes 1 to 3.

The light's push is D-141's form, a constant force toward the silenced side on one-sided trials and
a pull toward zero on bilateral ones. D-141 set its strengths on the two-well toy, and on Chen's
store they leave 91.1% correct one-sided against T-L28's 70.3%, so here both strengths are solved
again on the store by D-141's bisection, pooled over the 57 sigmas, to T-L28's 70.3% one-sided and
51.4% bilateral (`reports/toy/runs/toy_v2_push.json.gz`). The planted push is therefore derived
from T-L28 through the store.

The fly. A fly's compass is a flat ring, the bump diffusing at the fly's sigma in degrees per root
second and read with its read variance R per volume, the pairs drawn from D-273's 13 two-site
power and three-site power flies with their own sigma (`reports/bio/kim2017_scout/
step4_flies.json`). Each counted fly keeps its sessions' layout from the scout's inventory: 61
trials a session, 60 lit, a 90 s dark trial, the light's frames, and the volume's period from the
trial's length over its volumes.

The checks:

1. P2, push response from undisturbed behaviour. Per animal, sigma is read from undisturbed reads by
   the multi-lag line, lags 1 to 8, and the push response it predicts is looked up from the twins'
   own population at that sigma. The measured response is how often the state moved: in the mouse
   the share of silenced trials read on the side other than the instructed one at the go cue, in
   the fly the share of lights after which the read bump moved more than 30 degrees from its
   landing within 5 s. The test is the rank correlation of predicted against measured across
   animals, one-sided, its null over every permutation of the animals' labels up to 7 animals and
   5,000 drawn beyond. The null twins draw the push trials at a sigma drawn apart from the
   animal's own. In the mouse the share of the push given back by the go cue is tested the same
   way and reported beside it.
2. Restoration. Per mouse, the share of the displacement at light off that the plan has given back
   by the go cue, on one-sided trials displaced away from their instructed side less on bilateral
   trials, tested above zero by every sign flip across mice. The null twins draw both kinds from
   the one-sided trials.
3. M6. Per mouse, the push at light off as a share of the two sides' gap, the undisturbed read at
   that bin less the silenced read over twice the undisturbed read, on all silenced trials, and the
   wrong-lick share on silenced trials less undisturbed, each tested above zero by sign flips. The
   null twins have no push. M5's ratio has its own registered twins and is not run here.
4. The lifetime relation, mouse form. Per mouse, the share of undisturbed trials that switch within
   the delay, predicted from the sigma read and the store, against the share read on the other
   side at the go cue. Rank correlation as in 1. Li at its sizes, and Guo 2017 at 7 and 10 mice
   with 223 trials a session of which 44 lit (the scout's S2), its files per mouse in the store's
   areas (`guo_areas.json`), 21.3 ALM or 10.8 thalamic units a session (S3, derived by the scout)
   and a 1.2 s delay.

    caffeinate -i uv run python scripts/bio/twin_checks_d319.py   # twin_checks.json
"""

from __future__ import annotations

import gzip
import itertools
import json
import math
import re
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split_inventory as si

from intention.bio.data.format import git_commit
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import session as ss

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "bio" / "prediction_split"
Arr = npt.NDArray[np.float64]

SALT = "twin checks D-319"
DRAWS = 1000
ALPHA = 0.05
POWER_BAR, FA_BAR = 0.80, 0.05
PERMS = 5000
BIN_S = 0.05
BANK_DELAY = 1.7
GRID = np.geomspace(0.3, 4.5, 31)
BANK_N = 4000
LAGS = np.arange(1, 9)
R_UNITS = 67.3  # Chen's median R times units recording, D-134, checked against the record below
FLY_X_DEG, FLY_W_S = 30.0, 5.0
SIZES = {
    "p2_fly": (5, 6, 11),
    "p2_li": (6,),
    "restoration_li": (6, 10),
    "m6_li": (6, 12),
    "lifetime_li": (6, 12),
    "lifetime_guo": (7, 10),
}


def rng(*parts: object) -> np.random.Generator:
    return np.random.default_rng(ss.seed_of(SALT, *parts))


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    z, p = 1.959964, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, c - h), min(1.0, c + h))


# ---- records ------------------------------------------------------------------------------------


def chen_sigmas() -> Arr:
    """Chen's per-session sigmas at the shared store, the flagged session out (D-119)."""
    rows = []
    for line in (ROOT / "reports/bio/chen_fit/exploratory_lifetime.md").read_text().split("\n"):
        if line.startswith("| BAYLOR"):
            c = [x.strip() for x in line.strip("|").split("|")]
            rows.append((c[0], float(c[1]), float(c[2].replace(",", ""))))
    keep = np.array([s for _, s, ratio in rows if ratio <= 200])
    return keep


def chen_read() -> float:
    with gzip.open(ROOT / "reports/bio/runs/nuisance_table.json.gz") as f:
        rows = json.load(f)["sessions"]
    ok = [r for r in rows if r["dataset"] == "chen2021" and not r["failure"]]
    return float(np.median([r["R"] * r["units_recording"] for r in ok]))


def li_timing() -> dict[str, tuple[float, float, float]]:
    """Codes 4 and 6's medians from the card's table of timing measured by rule C6."""
    text = (ROOT / "reports/data_cards/li2016.md").read_text().split("\n")
    out = {}
    for line in text:
        m = re.match(
            r"\| (4|6) \| \d+ \| ([-\d.]+) \(.*?\) \| ([\d.]+) \(.*?\) \| ([\d.]+) \(", line
        )
        if m:
            out["one" if m.group(1) == "4" else "both"] = tuple(
                float(m.group(k)) for k in (2, 3, 4)
            )
    return out  # type: ignore[return-value]


def li_mice() -> list[dict[str, Any]]:
    """Each intact Li mouse's counts, summed over its sessions from the data cards."""
    sil = {r["session"]: r for r in si.md_table(si.CARDS / "li2016_silencing_counts.md", "session")}
    acc: dict[str, dict[str, Any]] = defaultdict(lambda: defaultdict(float))
    units: dict[str, list[float]] = defaultdict(list)
    delays: dict[str, list[float]] = defaultdict(list)
    for r in si.card("li2016"):
        if r["session rule"] != "none":
            continue
        s, m = sil[r["session"]], r["mouse"]

        def an(col: str, s: dict[str, str] = s) -> int:
            return si.num(s[col].split(" / ")[1])

        acc[m]["undisturbed"] += (
            si.num(s["performing"]) - si.num(s["positive"]) - si.num(s["negative"])
        )
        acc[m]["one"] += an("left") + an("right")
        acc[m]["both"] += an("both")
        u = r["units recording an analysable trial (min / 25% / median / 75% / max)"].split(" / ")
        if len(u) == 5:
            units[m].append(float(u[2]))
        delays[m] += [float(x) for x in r["delay lengths (s)"].split(", ")]
    out = []
    for m in sorted(acc):
        d = delays[m]
        out.append(
            {
                "mouse": m,
                "undisturbed": int(acc[m]["undisturbed"]),
                "one": int(acc[m]["one"]),
                "both": int(acc[m]["both"]),
                "units": float(np.median(units[m])),
                "delay": max(set(d), key=d.count),
            }
        )
    return out


def guo_mice() -> list[dict[str, Any]]:
    """Guo's mice with light whose files record a store area, files per mouse and units."""
    rec = json.loads((OUT / "guo_areas.json").read_text())
    per: dict[str, list[str]] = defaultdict(list)
    for f in rec["files"]:
        if "ogen" in f["path"] and f["areas"] and f["areas"][0] in si.STORE_AREAS:
            per[f["subject"]].append(f["areas"][0])
    out = []
    for m, areas in sorted(per.items()):
        if m == "anm00322807":  # partly read, outside unseen animals
            continue
        units = float(np.mean([21.3 if a == "ALM" else 10.8 for a in areas]))
        out.append({"mouse": m, "sessions": len(areas), "units": units})
    return out


def fly_pairs() -> Arr:
    d = json.loads((ROOT / "reports/bio/kim2017_scout/step4_flies.json").read_text())
    pairs = [
        (v["sigma_used"], v["R_used"])
        for v in d.values()
        if v["protocol"] in ("two-site power", "three-site power") and v["sigma_from"] == "own"
    ]
    return np.array(pairs)


def fly_layout() -> list[dict[str, Any]]:
    """The 11 counted flies' sessions, from the scout's inventory (counts already taken)."""
    inv = json.loads((ROOT / "reports/bio/kim2017_scout/inventory.json").read_text())
    flies: dict[str, dict[str, Any]] = {}
    for s in inv["sessions"]:
        if s["protocol"] not in ("two sites at once", "dose-response"):
            continue
        vol = s["trial_duration_s"]["median"] / s["volumes_per_trial"]["median"]
        fpv = float(np.median(s["frames_per_volume"]))
        f = flies.setdefault(
            s["fly_inferred"], {"fly": s["fly_inferred"], "sessions": 0, "lights": 0}
        )
        f["sessions"] += 1
        f["lights"] += int(s["light_enabled_trials"])
        f["volume_s"] = vol
        f["pre"] = round(s["light_start_frame"]["median"] / fpv)
        f["off"] = round(s["light_end_frame"]["median"] / fpv)
        f["trial_vol"] = int(s["volumes_per_trial"]["median"])
        f["long_vol"] = int(s["volumes_per_trial"]["max"])
    return [flies[k] for k in sorted(flies)]


# ---- the mouse's bank ---------------------------------------------------------------------------


LAND = fk.store_at(1.0)
CFG = fk.config()


def binned(z: npt.NDArray[np.float32]) -> npt.NDArray[np.float32]:
    per = round(BIN_S / ss.DT_S)
    body = z[:, 1:]
    n = body.shape[1] // per
    out: npt.NDArray[np.float32] = body[:, : n * per].reshape(len(z), n, per).mean(axis=2)
    return out


def run(  # noqa: PLR0917  # the walk's settings, positional as every caller passes them
    sig: float,
    site: int,
    push: ss.Push | None,
    timing: tuple[float, float, float],
    n: int,
    seed: int,
) -> tuple[npt.NDArray[np.int8], npt.NDArray[np.float32]]:
    side = np.tile(np.array([-1, 1], dtype=np.int8), n // 2)
    sites = np.full(n, site, dtype=np.int8)
    if site == 12:  # one-sided, half each hemisphere
        sites = np.tile(np.array([1, 1, 2, 2], dtype=np.int8), n // 4)
    tm = ss.Timing(0.0, BANK_DELAY, *timing)
    z = fk.ball(LAND, tm, side, sites, sig, push=push, seed=seed, config=CFG)
    return side, binned(z)


def correct(
    sigmas: Arr, push: ss.Push, site: int, timing: tuple[float, float, float], go_bin: int
) -> float:
    hits = n = 0
    for i, s in enumerate(sigmas):
        side, b = run(float(s), site, push, timing, 400, ss.seed_of(SALT, "solve", i))
        end = fk.sides(LAND, b[:, go_bin])
        hits += int((end == side).sum())
        n += side.size
    return hits / n


def solve_push(sigmas: Arr, timing: dict[str, tuple[float, float, float]]) -> dict[str, Any]:
    """D-141's bisection on Chen's store, pooled over the sigmas, to T-L28's targets. The go cue
    is read at 1.3 s, Li's delay on most of its sessions."""
    go = round(1.3 / BIN_S) - 1
    out: dict[str, Any] = {}

    def bisect(make: Any, site: int, tm: tuple[float, float, float], target: float) -> float:
        lo, hi = 0.0, 40.0
        for _ in range(22):
            mid = (lo + hi) / 2
            if correct(sigmas, make(mid), site, tm, go) > target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    def one(f: float) -> ss.Push:
        return ss.Push(force={"left": -f, "right": f, "both": 0.0})

    def both(g: float) -> ss.Push:
        return ss.Push(collapse={"left": 0.0, "right": 0.0, "both": g})

    f = bisect(one, 12, timing["one"], 0.703)
    g = bisect(both, 3, timing["both"], 0.514)
    out["force"], out["collapse"] = f, g
    out["reached_one"] = correct(sigmas, one(f), 12, timing["one"], go)
    out["reached_both"] = correct(sigmas, both(g), 3, timing["both"], go)
    out["undisturbed"] = correct(sigmas, ss.Push(), 0, timing["one"], go)
    out["push"] = ss.Push(
        collapse={"left": 0.0, "right": 0.0, "both": g}, force={"left": -f, "right": f, "both": 0.0}
    )
    return out


def bank(push: ss.Push, timing: dict[str, tuple[float, float, float]]) -> dict[str, Any]:
    """For each sigma of the grid, undisturbed, one-sided and bilateral trials' bin means."""
    b: dict[str, Any] = {"side": None, "undisturbed": [], "one": [], "both": [], "push_dir": None}
    for i, s in enumerate(GRID):
        side, u = run(float(s), 0, None, timing["one"], BANK_N, ss.seed_of(SALT, "bank u", i))
        _, o = run(float(s), 12, push, timing["one"], BANK_N, ss.seed_of(SALT, "bank o", i))
        _, w = run(float(s), 3, push, timing["both"], BANK_N, ss.seed_of(SALT, "bank b", i))
        b["side"] = side
        b["undisturbed"].append(u)
        b["one"].append(o)
        b["both"].append(w)
    for k in ("undisturbed", "one", "both"):
        b[k] = np.stack(b[k])
    # one-sided: sites 1,1,2,2 repeating, left light pushes toward the left lick
    b["push_dir"] = np.tile(np.array([-1, -1, 1, 1], dtype=np.int8), BANK_N // 4)
    return b


def off_bin(timing: tuple[float, float, float]) -> int:
    return int(sum(timing) / BIN_S)


# ---- per-animal readings ------------------------------------------------------------------------


def sigma_read(reads: Arr, last: int) -> float:
    """The multi-lag line on the delay's bins up to ``last``: the slope of the lagged squared
    difference against the lag in seconds, its root the sigma read."""
    x = reads[:, : last + 1]
    v = np.array([np.mean((x[:, lag:] - x[:, :-lag]) ** 2) for lag in LAGS])
    slope = np.polyfit(LAGS * BIN_S, v, 1)[0]
    return float(math.sqrt(slope)) if slope > 0 else float("nan")


def population(
    b: dict[str, Any], timing: dict[str, tuple[float, float, float]], go: int
) -> dict[str, Arr]:
    """The twins' own population quantities at each sigma of the grid, the ball read without
    error: moved and given-back shares on silenced trials, switches on undisturbed ones."""
    side = b["side"].astype(float)
    disp = b["push_dir"] != b["side"]
    ofb_o, ofb_b = off_bin(timing["one"]), off_bin(timing["both"])
    out: dict[str, list[float]] = defaultdict(list)
    for j in range(GRID.size):
        u, o, w = b["undisturbed"][j], b["one"][j], b["both"][j]
        out["switch"].append(float((fk.sides(LAND, u[:, go]) != b["side"]).mean()))
        out["moved_one"].append(float((fk.sides(LAND, o[disp, go]) != b["side"][disp]).mean()))
        out["moved_both"].append(float((fk.sides(LAND, w[:, go]) != b["side"]).mean()))
        ref = float(np.mean(u[:, go] * side))
        yo_off, yo_go = np.mean(o[disp, ofb_o] * side[disp]), np.mean(o[disp, go] * side[disp])
        yb_off, yb_go = np.mean(w[:, ofb_b] * side), np.mean(w[:, go] * side)
        out["given_one"].append(float((yo_go - yo_off) / (ref - yo_off)))
        out["given_both"].append(float((yb_go - yb_off) / (ref - yb_off)))
    return {k: np.array(v) for k, v in out.items()}


def lookup(table: Arr, sig: float) -> float:
    if not math.isfinite(sig):
        return float("nan")
    return float(np.interp(math.log(sig), np.log(GRID), table))


def nearest(sig: float) -> int:
    return int(np.argmin(np.abs(np.log(GRID) - math.log(sig))))


def draw(  # noqa: PLR0917  # the bank, its cell and the draw, as every caller passes them
    b: dict[str, Any],
    kind: str,
    j: int,
    n: int,
    g: np.random.Generator,
    mask: npt.NDArray[np.bool_] | None = None,
) -> tuple[Arr, npt.NDArray[np.int8], Any]:
    pool = np.flatnonzero(mask) if mask is not None else np.arange(BANK_N)
    idx = g.choice(pool, size=n, replace=True)
    return b[kind][j][idx].astype(float), b["side"][idx], idx


def mouse_once(  # noqa: PLR0917  # the bank, the mouse and its settings, as the loop passes them
    b: dict[str, Any],
    pop: dict[str, Arr],
    m: dict[str, Any],
    sig: float,
    sig_push: float,
    timing: dict[str, tuple[float, float, float]],
    g: np.random.Generator,
    push_kind: str,
) -> dict[str, float]:
    """One mouse's readings from its own counts. ``sig_push`` sets the silenced trials' sigma,
    the mouse's own in planted twins and one drawn apart in P2's and the lifetime's nulls.
    ``push_kind`` is "planted", "none" (M6's null) or "one for both" (restoration's null)."""
    sd = math.sqrt(R_UNITS / max(m["units"], 1.0))
    go = round(m["delay"] / BIN_S) - 1
    j, jp = nearest(sig), nearest(sig_push)
    u, us, _ = draw(b, "undisturbed", j, m["undisturbed"], g)
    ur = u + g.normal(0.0, sd, u.shape)
    s_hat = sigma_read(ur, go)
    disp = b["push_dir"] != b["side"]
    one_kind = "undisturbed" if push_kind == "none" else "one"
    both_kind = (
        "undisturbed" if push_kind == "none" else "one" if push_kind == "one for both" else "both"
    )
    n_one = max(m["one"] // 2, 1)  # the displaced half: instructed away from the push
    o, os_, _ = draw(b, one_kind, jp, n_one, g, disp if one_kind == "one" else None)
    w_mask = disp if both_kind == "one" else None
    w, ws, _ = draw(b, both_kind, jp, m["both"], g, w_mask) if m["both"] else (None, None, None)
    orr = o + g.normal(0.0, sd, o.shape)
    ofb_o, ofb_b = off_bin(timing["one"]), off_bin(timing["both"])
    out: dict[str, float] = {"sigma": sig, "sigma_read": s_hat}
    yu = ur * us[:, None]
    ref_go, ref_off = float(yu[:, go].mean()), float(yu[:, ofb_o].mean())
    # P2: moved share, read at the go cue's last two bins
    reads = [orr]
    sides = [os_]
    if w is not None and ws is not None:
        wr = w + g.normal(0.0, sd, w.shape)
        reads.append(wr)
        sides.append(ws)
    allr, alls = np.concatenate(reads), np.concatenate(sides)
    end = allr[:, go - 1 : go + 1].mean(axis=1)
    out["moved"] = float((fk.sides(LAND, end) != alls).mean())
    n1, n2 = n_one, (m["both"] if w is not None else 0)
    out["moved_pred"] = (
        n1 * lookup(pop["moved_one"], s_hat) + n2 * lookup(pop["moved_both"], s_hat)
    ) / (n1 + n2)
    yo = orr * os_[:, None]
    out["given_one"] = float(
        (yo[:, go].mean() - yo[:, ofb_o].mean()) / (ref_go - yo[:, ofb_o].mean())
    )
    out["given_pred"] = lookup(pop["given_one"], s_hat)
    if w is not None and ws is not None:
        yw = wr * ws[:, None]
        out["given_both"] = float(
            (yw[:, go].mean() - yw[:, ofb_b].mean()) / (ref_go - yw[:, ofb_b].mean())
        )
    # M6: push at light off as a share of the gap, all silenced trials, and wrong licks
    ysil_off = float(
        np.mean(np.concatenate([yo[:, ofb_o]] + ([yw[:, ofb_b]] if w is not None else [])))
    )
    out["m6_share"] = (ref_off - ysil_off) / (2 * ref_off) if ref_off > 0 else float("nan")
    ball_end = np.concatenate([o[:, go]] + ([w[:, go]] if w is not None else []))
    out["m6_wrong"] = float((fk.sides(LAND, ball_end) != alls).mean()) - float(
        (fk.sides(LAND, u[:, go]) != us).mean()
    )
    # the lifetime relation: switches read at the go cue on undisturbed trials
    if sig_push != sig:  # null: the measured share comes from trials at another sigma
        u2, us2, _ = draw(b, "undisturbed", jp, m["undisturbed"], g)
        ur2 = u2 + g.normal(0.0, sd, u2.shape)
        out["switch"] = float((fk.sides(LAND, ur2[:, go - 1 : go + 1].mean(axis=1)) != us2).mean())
    else:
        out["switch"] = float((fk.sides(LAND, ur[:, go - 1 : go + 1].mean(axis=1)) != us).mean())
    out["switch_pred"] = lookup(pop["switch"], s_hat)
    return out


# ---- the fly -----------------------------------------------------------------------------------


def fly_once(
    f: dict[str, Any], sig: float, r_var: float, sig_push: float, g: np.random.Generator
) -> dict[str, float]:
    dt = f["volume_s"]
    sd = math.sqrt(r_var)
    # undisturbed: one long dark trial a session and the pre-light stretch of every lit trial
    reads = []
    for k, n in ((f["sessions"], f["long_vol"]), (f["lights"], f["pre"])):
        walk = np.cumsum(g.normal(0.0, sig * math.sqrt(dt), (k, n)), axis=1)
        reads.append(walk + g.normal(0.0, sd, (k, n)))
    v = []
    for lag in LAGS:
        acc = [((r[:, lag:] - r[:, :-lag]) ** 2).ravel() for r in reads if r.shape[1] > lag]
        v.append(float(np.mean(np.concatenate(acc))))
    slope, icpt = np.polyfit(LAGS * dt, v, 1)
    s_hat = math.sqrt(slope) if slope > 0 else float("nan")
    r_hat = max(icpt / 2, 0.0)
    w = round(FLY_W_S / dt)
    move = g.normal(0.0, sig_push * math.sqrt(w * dt), f["lights"])
    read = move + g.normal(0.0, sd, f["lights"]) - g.normal(0.0, sd, f["lights"])
    measured = float((np.abs(read) > FLY_X_DEG).mean())
    if math.isfinite(s_hat):
        spread = math.sqrt(s_hat**2 * w * dt + 2 * r_hat)
        pred = 2 * (1 - 0.5 * (1 + math.erf(FLY_X_DEG / spread / math.sqrt(2))))
    else:
        pred = float("nan")
    return {"sigma": sig, "sigma_read": s_hat, "moved": measured, "moved_pred": pred}


# ---- tests ---------------------------------------------------------------------------------------


def ranks(x: Arr) -> Arr:
    order = np.argsort(np.argsort(x, kind="stable"), kind="stable")
    return order.astype(float)


def perm_index(n: int, g: np.random.Generator) -> npt.NDArray[np.int64]:
    if n <= 7:
        return np.array(list(itertools.permutations(range(n))), dtype=np.int64)
    return np.stack([g.permutation(n) for _ in range(PERMS)])


def rank_p(x: Arr, y: Arr, idx: npt.NDArray[np.int64]) -> float:
    """One-sided p of the rank correlation of x and y over the permutations of y's labels."""
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < len(x):
        return 1.0
    rx, ry = ranks(x), ranks(y)
    rx = rx - rx.mean()
    obs = float(rx @ (ry - ry.mean()))
    null = (ry[idx] - ry.mean()) @ rx
    return float(np.mean(null >= obs - 1e-12))


SIGNS: dict[int, Arr] = {}


def flip_p(d: Arr) -> float:
    """One-sided p of the mean above zero over every sign flip across animals."""
    d = d[np.isfinite(d)]
    n = d.size
    if n == 0:
        return 1.0
    if n not in SIGNS:
        SIGNS[n] = np.array(list(itertools.product((-1.0, 1.0), repeat=n)))
    null = SIGNS[n] @ np.abs(d)
    return float(np.mean(null >= d.sum() - 1e-12))


def summarise(
    name: str, n: int, p_planted: list[float], p_null: list[float], extra: dict[str, Any]
) -> dict[str, Any]:
    kp = sum(p <= ALPHA for p in p_planted)
    kn = sum(p <= ALPHA for p in p_null)
    power, fa = kp / len(p_planted), kn / len(p_null)
    fa_ci = wilson(kn, len(p_null))
    null_state = (
        "fails D-298" if fa_ci[1] > 0.10 else "conservative" if fa_ci[1] < 0.05 else "valid"
    )
    return {
        "check": name,
        "animals": n,
        "draws": len(p_planted),
        "power": power,
        "power_interval": wilson(kp, len(p_planted)),
        "false_alarm": fa,
        "false_alarm_interval": fa_ci,
        "null": null_state,
        "reaches_bars": power >= POWER_BAR and fa <= FA_BAR and null_state != "fails D-298",
        **extra,
    }


def main() -> int:  # noqa: PLR0915
    t0 = time.time()
    sigmas = chen_sigmas()
    r_units = chen_read()
    timing = li_timing()
    mice = li_mice()
    guo = guo_mice()
    flies = fly_layout()
    pairs = fly_pairs()
    print(
        f"chen sigmas {sigmas.size}, R x units {r_units:.1f}, li {len(mice)}, guo {len(guo)}, "
        f"flies {len(flies)}, fly pairs {len(pairs)}",
        flush=True,
    )
    solved = solve_push(sigmas, timing)
    print(
        f"push solved: force {solved['force']:.3f} reached {solved['reached_one']:.3f}, "
        f"collapse {solved['collapse']:.3f} reached {solved['reached_both']:.3f}, "
        f"undisturbed {solved['undisturbed']:.3f}  {time.time() - t0:.0f}s",
        flush=True,
    )
    b = bank(solved["push"], timing)
    print(f"bank built {time.time() - t0:.0f}s", flush=True)
    pops = {d: population(b, timing, round(d / BIN_S) - 1) for d in (1.2, 1.3, 1.7)}
    results: list[dict[str, Any]] = []
    gq = rng("perms")
    idx_cache: dict[int, npt.NDArray[np.int64]] = {}

    def idx(n: int) -> npt.NDArray[np.int64]:
        if n not in idx_cache:
            idx_cache[n] = perm_index(n, gq)
        return idx_cache[n]

    def mouse_sets(
        name: str, pool: list[dict[str, Any]], n: int, null: str
    ) -> list[list[dict[str, float]]]:
        out = []
        for k in range(DRAWS):
            g = rng(name, n, null, k)
            chosen = [pool[i] for i in g.choice(len(pool), size=n, replace=False)]
            sig = g.choice(sigmas, size=n, replace=False)
            rows = []
            for m, s in zip(chosen, sig, strict=True):
                pop = pops[m["delay"]]
                if null == "apart":
                    sp = float(g.choice(sigmas))
                    rows.append(mouse_once(b, pop, m, float(s), sp, timing, g, "planted"))
                else:
                    rows.append(mouse_once(b, pop, m, float(s), float(s), timing, g, null))
            out.append(rows)
        return out

    # 1. P2 in the mouse, Li at 6
    for n in SIZES["p2_li"]:
        pl, nu = mouse_sets("p2", mice, n, "planted"), mouse_sets("p2", mice, n, "apart")
        for stat, pred in (("moved", "moved_pred"), ("given_one", "given_pred")):
            pp = [
                rank_p(np.array([r[pred] for r in d]), np.array([r[stat] for r in d]), idx(n))
                for d in pl
            ]
            pn = [
                rank_p(np.array([r[pred] for r in d]), np.array([r[stat] for r in d]), idx(n))
                for d in nu
            ]
            results.append(summarise(f"P2, Li, {stat}", n, pp, pn, {}))
            print(
                results[-1]["check"],
                n,
                results[-1]["power"],
                results[-1]["false_alarm"],
                flush=True,
            )
    # 1. P2 in the fly, Kim 2017 at 5, 6 and 11
    for n in SIZES["p2_fly"]:
        pp, pn = [], []
        for k in range(DRAWS):
            for null, store in (("planted", pp), ("apart", pn)):
                g = rng("p2 fly", n, null, k)
                chosen = [flies[i] for i in g.choice(len(flies), size=n, replace=False)]
                pick = pairs[g.choice(len(pairs), size=n, replace=True)]
                rows = []
                for f, (s, r_var) in zip(chosen, pick, strict=True):
                    sp = float(s) if null == "planted" else float(pairs[g.integers(len(pairs))][0])
                    rows.append(fly_once(f, float(s), float(r_var), sp, g))
                store.append(
                    rank_p(
                        np.array([r["moved_pred"] for r in rows]),
                        np.array([r["moved"] for r in rows]),
                        idx(n),
                    )
                )
        results.append(summarise("P2, Kim 2017, moved", n, pp, pn, {}))
        print(results[-1]["check"], n, results[-1]["power"], results[-1]["false_alarm"], flush=True)
    # 2. restoration, Li mice holding both kinds
    both = [m for m in mice if m["both"] > 0]
    for n in SIZES["restoration_li"]:
        pl = mouse_sets("restoration", both, n, "planted")
        nu = mouse_sets("restoration", both, n, "one for both")
        pp = [flip_p(np.array([r["given_one"] - r["given_both"] for r in d])) for d in pl]
        pn = [flip_p(np.array([r["given_one"] - r["given_both"] for r in d])) for d in nu]
        results.append(summarise("restoration, Li", n, pp, pn, {"mice_available": len(both)}))
        print(results[-1]["check"], n, results[-1]["power"], results[-1]["false_alarm"], flush=True)
    # 3. M6, Li
    for n in SIZES["m6_li"]:
        pl, nu = mouse_sets("m6", mice, n, "planted"), mouse_sets("m6", mice, n, "none")
        for stat in ("m6_share", "m6_wrong"):
            pp = [flip_p(np.array([r[stat] for r in d])) for d in pl]
            pn = [flip_p(np.array([r[stat] for r in d])) for d in nu]
            results.append(summarise(f"M6, Li, {stat}", n, pp, pn, {}))
            print(
                results[-1]["check"],
                n,
                results[-1]["power"],
                results[-1]["false_alarm"],
                flush=True,
            )
    # 4. the lifetime relation, Li and Guo
    guo_pool = [
        {
            "mouse": m["mouse"],
            "undisturbed": 179 * m["sessions"],
            "one": 44 * m["sessions"],
            "both": 0,
            "units": m["units"],
            "delay": 1.2,
        }
        for m in guo
    ]
    for label, pool, sizes in (
        ("Li", mice, SIZES["lifetime_li"]),
        ("Guo 2017", guo_pool, SIZES["lifetime_guo"]),
    ):
        for n in sizes:
            pl = mouse_sets(f"lifetime {label}", pool, n, "planted")
            nu = mouse_sets(f"lifetime {label}", pool, n, "apart")
            pp = [
                rank_p(
                    np.array([r["switch_pred"] for r in d]),
                    np.array([r["switch"] for r in d]),
                    idx(n),
                )
                for d in pl
            ]
            pn = [
                rank_p(
                    np.array([r["switch_pred"] for r in d]),
                    np.array([r["switch"] for r in d]),
                    idx(n),
                )
                for d in nu
            ]
            sig_r = [
                np.corrcoef([r["sigma"] for r in d], [r["sigma_read"] for r in d])[0, 1]
                for d in pl[:200]
            ]
            results.append(
                summarise(
                    f"lifetime, {label}",
                    n,
                    pp,
                    pn,
                    {"sigma_read_corr_median": float(np.nanmedian(sig_r))},
                )
            )
            print(
                results[-1]["check"],
                n,
                results[-1]["power"],
                results[-1]["false_alarm"],
                flush=True,
            )
    rec = {
        "decisions": ["D-319"],
        "commit": git_commit(ROOT),
        "provisional": "the contest protocol is not written",
        "draws": DRAWS,
        "seconds": round(time.time() - t0, 1),
        "planted": {
            "mouse_sigma": {
                "source": "reports/bio/chen_fit/exploratory_lifetime.md, D-119 flag out",
                "sessions": int(sigmas.size),
                "median": float(np.median(sigmas)),
                "sd_log": float(np.std(np.log(sigmas))),
            },
            "read": {
                "source": "reports/bio/runs/nuisance_table.json.gz, D-134",
                "R_times_units": r_units,
                "used": R_UNITS,
            },
            "push": {
                "source": "reports/toy/runs/toy_v2_push.json.gz form (D-141), solved again on "
                "Chen's store to T-L28",
                "force": solved["force"],
                "collapse": solved["collapse"],
                "reached_one_sided": solved["reached_one"],
                "reached_bilateral": solved["reached_both"],
                "undisturbed_correct": solved["undisturbed"],
            },
            "light": {
                "source": "reports/data_cards/li2016.md, rule C6 medians",
                **{k: list(v) for k, v in timing.items()},
            },
            "fly_sigma": {
                "source": "reports/bio/kim2017_scout/step4_flies.json, D-273",
                "flies": len(pairs),
                "median": float(np.median(pairs[:, 0])),
                "sd_log": float(np.std(np.log(pairs[:, 0]))),
                "R_median": float(np.median(pairs[:, 1])),
            },
        },
        "population": {str(d): {k: v.tolist() for k, v in p.items()} for d, p in pops.items()},
        "grid": GRID.tolist(),
        "li_mice": mice,
        "guo_mice": guo,
        "flies": flies,
        "results": results,
    }
    (OUT / "twin_checks.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    print("written", OUT / "twin_checks.json", f"{time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
