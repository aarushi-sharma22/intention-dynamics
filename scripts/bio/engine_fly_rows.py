"""The fly slot's parameter rows, fly v1 (`docs/bio/2026-11-30_engine_fly_v1_spec.md`), each
written from its record and none typed by hand.

Measured rows are read from the scouts' records: the goal's sigma and the reads from D-266 and
D-267, the goal valley's stiffness from the return after the light and its width from a logistic of
the return against the landing's distance from the old goal across D-266's lights (D-276), the
compass-to-goal gain derived from the bar jumps' per-fly medians, the compass's sigma and reads
from D-273 and D-274, and the trained shares from D-274. Four rows are fitted with the engine
itself, three on D-273's records as development data and one on D-266's:

- The compass landscape. Each form's numbers are fitted by least squares to figure 5's mean share
  against time in bump shifting and three-site power at 90° to 180°, each moved light's relaxation
  run by the engine from its own landing in darkness and read with its protocol's read error and
  mask. The form kept is the one whose settled shares lie nearer figure 4's by the Kolmogorov
  distance.
- The compass lights' strengths, one per protocol, setting and distance, each solved so that the
  engine's share of readable landings at the site matches the record's.
- The scene's pull on the compass, solved so that a 90° jump in open loop moves the compass by the
  EPG flies' median per fly between the windows D-266 read, 1 s before and 1 s to 2 s after.
- The goal light's strength at each end of the valley's stiffness, solved so that the landing read
  at D-266's time, the first frame after the 30 s light, lies at the measured median share (D-276).

Writes reports/bio/engine_fly_rows.json and the fly rows of docs/bio/engine_parameters.md: the
table rows whose record names this script and every load-list key that starts with fly. With
--table-only it rewrites the rows from the record without fitting again, and with --goal it reads
the measured rows again and solves the goal light alone, the compass's fits kept from the record.

    uv run python scripts/bio/engine_fly_rows.py [--table-only | --goal]

Fly v1.1 (`docs/bio/2026-12-01_engine_fly_v1_1_spec.md`, D-281) adds three rows read from its two
measurements' records, none fitted here: the goal's sigma over the whole recording, a check row the
engine does not load, the goal changes, and the trained map's falloff outside its span. They are
written with --table-only, so no fitted row is fitted again.
"""

from __future__ import annotations

import gzip
import json
import sys
import time
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.stats import ks_2samp

from intention.bio.engine.fly import FlyTrial, Jump, Light, run_fly
from intention.bio.engine.fly_presets import maimon_light_read
from intention.bio.engine.params import TABLE, Param, Parameters
from intention.bio.engine.ring import wrap

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "reports" / "bio" / "engine_fly_rows.json"
MP = REPO / "reports" / "bio" / "mussellspires2024_scout"
K17 = REPO / "reports" / "bio" / "kim2017_scout"
K19 = REPO / "reports" / "bio" / "kim2019_scout"
V11 = REPO / "reports" / "bio" / "fly_v1_1"
SCRIPT = "`scripts/bio/engine_fly_rows.py`"
SEED = 20261130
RESAMPLES = 1000
BOUND_Z = 1.96
PLATEAU_FROM_S = 7.0
FIT_CELLS = (
    ("bump shifting", "90 to 135"),
    ("bump shifting", "135 to 180"),
    ("three-site power", "90 to 135"),
    ("three-site power", "135 to 180"),
)
K17_SET = {
    "bump shifting": "kim2017_bump_shifting",
    "control, no CsChrimson": "kim2017_control",
    "two-site power": "kim2017_two_site_power",
    "three-site power": "kim2017_three_site_power",
}
K19_SET = {
    "CsChrimson | Experimental group 1-bar: SS96 x 3": "one_bar",
    "CsChrimson | OFFSET04: Optogenetic bump shift with a natural scene": "natural_scene",
}
BINS = ("45 to 90", "90 to 135", "135 to 180")
ANTIPODE = 157.5
AT_SITE = (0.75, 1.25)
FIT_REPS, LIGHT_REPS, JUMP_RUNS = 4, 12, 2000
SINE_K = (0.01, 3.0)
BASIN_W = tuple(range(30, 181, 15))
JUMP_AT_S = 2.0
GOAL_RUNS = 600


def jload(path: Path) -> Any:
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    return json.loads(path.read_text(encoding="utf-8"))


def cell_key(dist_bin: str, tertile: str | None = None) -> str:
    out = dist_bin.replace(" to ", "-")
    return out if tertile is None else f"{out}.{tertile.replace(' ', '-')}"


# ------------------------------------------------------------------ the measured rows


def measured() -> dict[str, Any]:  # noqa: PLR0915  # one record after another
    s4, epg = jload(MP / "step4.json"), jload(MP / "step4_epg_fourier.json")
    k17, k19 = jload(K17 / "step4.json"), jload(K19 / "step4.json")
    fc2, chr_, a_epg = s4["4a"]["FC2"], s4["4a"]["Chr"], s4["4a"]["EPG"]
    rows: dict[str, Any] = {}
    rows["goal.sigma"] = {"value": fc2["sigma_median"], "interval": fc2["sigma_interval"]}

    bound = BOUND_Z * fc2["sqrtR_median"]
    sites = {}
    for site in ("A", "B"):
        c = s4["4c"]["Chr"][site]
        dist = c["share_median"] * c["pre_to_site_abs_median"]
        sites[site] = {
            "share": c["share_median"],
            "goal_to_site_deg": c["pre_to_site_abs_median"],
            "landing_deg": dist,
            "settle_s": c["settle_s_median"],
            "k": float(np.log(dist / bound) / c["settle_s_median"]),
        }
    ks = [v["k"] for v in sites.values()]
    lags = np.array(s4["4b"]["FC2"]["lags_s"], dtype=float)
    var = np.array(s4["4b"]["FC2"]["phase"]["median"], dtype=float)
    plateau = float(np.nanmedian(var[lags >= PLATEAU_FROM_S]))
    rows["goal.stiffness"] = {
        "low": min(ks), "high": max(ks), "sites": sites, "bound_deg": bound,
        "plateau_deg2": plateau, "plateau_rate": fc2["sigma_median"] ** 2 / plateau,
    }  # fmt: skip
    rows["goal.width"] = valley_width(s4, max(v["landing_deg"] for v in sites.values()))
    both = s4["4c"]["Chr"]["both"]
    rows["goal.light"] = {
        "landing_share": both["share_median"], "interval": both["share_interval_flies"],
        "lights": both["lights"], "flies": both["flies"],
    }  # fmt: skip

    rng = np.random.default_rng(SEED)
    per: dict[str, dict[str, Any]] = {}
    for name, jumps in (("goal", s4["4d"]["FC2"]["jumps"]), ("compass", epg["4d"]["jumps"])):
        by: dict[str, list[float]] = {}
        for j in jumps:
            if j["readable"]:
                sign = 1.0 if j["size"] == "+90" else -1.0
                by.setdefault(j["fly"], []).append(sign * j["movement"])
        meds = {f: float(np.median(v)) for f, v in by.items()}
        flies = sorted(meds)
        boots = [
            np.median([meds[f] for f in rng.choice(flies, len(flies))]) for _ in range(RESAMPLES)
        ]
        per[name] = {
            "median_deg": float(np.median(list(meds.values()))),
            "interval": [float(x) for x in np.percentile(boots, [2.5, 97.5])],
            "flies": len(flies),
            "jumps": sum(len(v) for v in by.values()),
        }
    rows["gate"] = {
        "goal": per["goal"], "compass": per["compass"],
        "gain": per["goal"]["median_deg"] / per["compass"]["median_deg"],
        "scene_to_goal": per["goal"]["median_deg"] / 90.0,
        "scene_to_compass": per["compass"]["median_deg"] / 90.0,
    }  # fmt: skip

    reads: dict[str, Any] = {
        "mussellspires2024": {
            "frame_s": fc2["frame_s"],
            "goal": {"sqrt_r": fc2["sqrtR_median"], "unreadable": fc2["unreadable_share_median"]},
            "compass": {
                "sqrt_r": epg["4a"]["sqrtR_median"], "unreadable": a_epg["unreadable_share_median"],
            },
        },
        "mussellspires2024_chr": {
            "frame_s": chr_["frame_s"],
            "goal": {"sqrt_r": chr_["sqrtR_median"], "unreadable": chr_["unreadable_share_median"]},
            "compass": None,
        },
    }  # fmt: skip
    sigmas: dict[str, Any] = {
        "mussellspires2024": {"value": epg["4a"]["sigma_median"], "from": "EPG, Fourier"},
        "mussellspires2024_chr": {
            "value": epg["4a"]["sigma_median"], "from": "EPG, Fourier, borrowed",
        },
    }  # fmt: skip
    for prot, ds in K17_SET.items():
        rn = k17["read_noise"][prot]
        reads[ds] = {
            "frame_s": rn["volume_s"],
            "goal": None,
            "compass": {
                "sqrt_r": rn["sqrt_R"]["median"],
                "unreadable": rn["floor_shares_median"]["unstimulated"],
            },
        }
        sigmas[ds] = {"value": rn["sigma"]["median"], "from": prot}
    inv19 = jload(K19 / "inventory.json")
    training = {}
    for grp, short in K19_SET.items():
        g = k19["groups"][grp]
        ss = [s for s in inv19["sessions"] if f"{s['experiment']} | {s['group']}" == grp]
        vol = float(np.median([s["frame_dt_s"] * s["planes"] for s in ss]))
        reads[f"kim2019_{short}"] = {
            "frame_s": vol,
            "goal": None,
            "compass": {
                "sqrt_r": g["read_noise_dark"]["sqrt_R"]["median"],
                "unreadable": g["floor_share_dark"]["median"],
            },
        }
        sigmas[f"kim2019_{short}"] = {"value": g["read_noise_dark"]["sigma"]["median"], "from": grp}
        first = g["authors"]["first"]
        late = first["retained"]["16"]
        training[short] = {
            "after": first["share_of_attempted_read_under_training_light"]["median"],
            "195 s": late["share"]["median"],
            "retained_at_s": late["from_training_end_s"],
            "flies": g["flies"],
        }
    pg = "partial mapping | OFFSET07v2: 60d span only"
    g = k19["groups"][pg]
    ss = [s for s in inv19["sessions"] if f"{s['experiment']} | {s['group']}" == pg]
    # the partial groups have no dark read: the group's own read error on its offset to the scene,
    # and the one-bar group's unreadable share and dark sigma, borrowed
    bar = reads["kim2019_one_bar"]["compass"]
    reads["kim2019_partial_60"] = {
        "frame_s": float(np.median([s["frame_dt_s"] * s["planes"] for s in ss])),
        "goal": None,
        "compass": {
            "sqrt_r": g["read_noise_offset_scene"]["sqrt_R"]["median"],
            "unreadable": bar["unreadable"],
        },
        "from": "the group's read error on its offset to the scene, the one-bar group's "
        "unreadable share, borrowed",
    }
    sigmas["kim2019_partial_60"] = {
        "value": sigmas["kim2019_one_bar"]["value"],
        "from": "the one-bar group's dark sigma, borrowed, the partial groups having no dark read",
    }
    rows["partial_60"] = {
        "inside": g["inside"]["abs_change_per_fly_mean"],
        "outside": g["outside"]["abs_change_per_fly_mean"],
        "flies": g["flies"],
    }
    rows["reads"], rows["sigmas"], rows["training"] = reads, sigmas, training
    # fly v1.1, from its two measurements' records (D-281)
    gc, mf = jload(V11 / "goal_changes.json"), jload(V11 / "map_falloff.json")
    rows["goal.sigma_whole"] = gc["whole_recording_noise"]
    rows["goal.changes"] = gc["goal_changes"] | {"rule": gc["rule"]}
    rows["goal.changes"].pop("per_fly")
    rows["goal.changes"].pop("sizes_deg")
    rows["goal.null_scan"] = jload(V11 / "null_scan.json")["engine"]
    rows["training.edge"] = {
        k: v for k, v in mf.items() if k not in ("rows", "unsigned_exploratory")
    }
    rows["training.unsigned"] = {
        k: v for k, v in mf["unsigned_exploratory"].items() if k != "per_fly"
    }
    # B1, the goal's dwell (D-286), from its record
    dw = jload(REPO / "reports" / "bio" / "fly_dwell" / "dwell.json")
    per_bin = np.array(
        [
            [np.nan if b["hazard_per_s"] is None else b["hazard_per_s"] for b in v["binned_hazard"]]
            for v in dw["per_fly"].values()
        ]
    )
    rows["goal.dwell"] = {
        k: dw[k]
        for k in ("km_median_s", "dwells", "events", "weibull_truncated_k", "weibull_shifted_k")
    } | {"hazard_per_fly_median": np.nanmedian(per_bin, axis=0).tolist()}
    return rows


def valley_width(s4: dict[str, Any], bound: float) -> dict[str, Any]:
    """D-276: a logistic of the return against the landing's distance from the old goal across
    D-266's classed lights with a readable landing and a class, the width the distance at which
    the return share crosses one half, or a valley with no rim within 180° if it does not."""
    lights = [
        x for x in s4["4c"]["lights"]["Chr"]
        if x.get("classed") and x["landing_readable"]
        and x["class"] in ("returns", "holds", "neither")
    ]  # fmt: skip
    x = np.array([abs(v["landing_vs_pre"]) for v in lights])
    y = np.array([v["class"] == "returns" for v in lights], dtype=float)

    def nll(th: np.ndarray) -> float:
        z = th[0] + th[1] * x
        return float(np.sum(np.logaddexp(0.0, z) - y * z))

    a, b = (float(v) for v in minimize(nll, np.array([2.0, 0.0]), method="BFGS").x)
    cross = -a / b if b < 0 else float("inf")
    rimless = not 0.0 < cross < 180.0
    return {
        "value": 180.0 if rimless else cross, "rimless": rimless, "crossing_deg": cross,
        "a": a, "b": b, "lights": int(x.size), "returns": float(y.mean()),
        "share_at": {f"{d:g}": float(1 / (1 + np.exp(-(a + b * d)))) for d in (0.0, 90.0, 180.0)},
        "returned_distance_quantiles": {
            f"{q:g}": float(np.percentile(x[y == 1], q)) for q in (50, 75, 90)
        },
        "bound_before": bound,
    }  # fmt: skip


def fit_goal_light(
    rows: dict[str, Param], landscape: dict[str, Any], scene_pull: float, target: float
) -> dict[str, Any]:
    """D-276: the goal light's strength at each end of the valley's stiffness, solved so that the
    median landing share read at D-266's time lies at the measured median. The mask is random, so
    it changes which landings are read and not their median, and the solve reads every landing."""
    read = dict(rows["fly.read.mussellspires2024_chr"].value)
    read["goal"] = dict(read["goal"]) | {"unreadable": 0.0}
    out: dict[str, Any] = {"target": target, "runs_per_site": GOAL_RUNS, "pull": {},
                           "engine": {}, "reachable": {}}  # fmt: skip
    for i, end in enumerate(("low", "middle", "high")):

        def share(rate: float, end: str = end, i: int = i) -> float:
            p = params_with(rows, {
                "fly.compass.landscape": landscape,
                "fly.compass.scene": {"pull": scene_pull},
                "fly.read.mussellspires2024_chr": read,
                "fly.light.goal.mussellspires2024_chr": {"pull": {end: rate}},
            })  # fmt: skip
            r = maimon_light_read(p, GOAL_RUNS, SEED + 300 + i, end, gap_s=0.6)
            return float(np.nanmedian(r["share"]))

        lo, hi = 0.05, 30.0
        out["reachable"][end] = [share(lo), share(hi)]
        for _ in range(12):
            mid = float(np.sqrt(lo * hi))
            if share(mid) < target:
                lo = mid
            else:
                hi = mid
        rate = float(np.sqrt(lo * hi))
        out["pull"][end] = round(rate, 4)
        out["engine"][end] = share(round(rate, 4))
        print(f"goal light {end}: pull {rate:.4f}, share {out['engine'][end]:.4f}", flush=True)
    return out


def base_rows(m: dict[str, Any]) -> dict[str, Param]:
    """The load-list rows that need no fit, as the engine reads them."""
    out: dict[str, Any] = {
        "fly.goal.sigma": (round(m["goal.sigma"]["value"], 2), "B"),
        "fly.goal.stiffness": (
            {k: round(m["goal.stiffness"][k], 3) for k in ("low", "high")},
            "B",
        ),
        "fly.goal.width": (round(m["goal.width"]["value"], 1), "B"),
        "fly.gate": ({"gain": round(m["gate"]["gain"], 4)}, "B"),
        "fly.comparator": (1.0, "E"),
        "fly.compass.turning": (1.0, "E"),
    }  # fmt: skip
    for ds, r in m["reads"].items():
        val = {"frame_s": round(r["frame_s"], 4)}
        for ring in ("goal", "compass"):
            if r[ring] is not None:
                val[ring] = {
                    "sqrt_r": round(r[ring]["sqrt_r"], 2),
                    "unreadable": round(r[ring]["unreadable"], 3),
                }
        out[f"fly.read.{ds}"] = (val, "B")
    for ds, s in m["sigmas"].items():
        out[f"fly.compass.sigma.{ds}"] = (round(s["value"], 2), "B")
    for grp, t in m["training"].items():
        out[f"fly.training.{grp}"] = (
            {"after": round(t["after"], 3), "195 s": round(t["195 s"], 3)},
            "B",
        )
    out["fly.training.partial_60"] = ({"set": 1.0}, "rule")
    gc, ed = m["goal.changes"], m["training.edge"]
    out["fly.goal.changes"] = (
        {
            "rate_per_min": round(gc["pooled_rate_per_min"], 3),
            "sizes_quantiles_deg": [round(q, 1) for q in gc["sizes_quantiles_deg"]],
        },
        "B",
    )
    out["fly.training.edge"] = (
        {"form": "2^(-d/w)", "half_deg": None if ed["w_at_search_top"] else round(ed["w_deg"], 1)},
        "B",
    )
    return {k: Param(k, v, g, "fitting") for k, (v, g) in out.items()}


@cache
def table() -> Parameters:
    return Parameters.load()


def params_with(rows: dict[str, Param], extra: dict[str, Any]) -> Parameters:
    p = table()
    more = {k: Param(k, v, "B", "fitting") for k, v in extra.items()}
    return Parameters(p.rows | rows | more, p.source)


# ------------------------------------------------------------------ the compass landscape


def is_at_start(r: dict[str, Any]) -> bool:
    if r.get("antipodal"):
        return bool(r.get("class_positive_side") == r.get("class_negative_side") == "at the start")
    return bool(r.get("landing_class") == "at the start")


def moved_lights(lights: list[dict[str, Any]], prot: str, dist_bin: str) -> list[dict[str, Any]]:
    """The moved lights of figure 5's cell, as `timecourse` selects them."""
    return [
        r
        for r in lights
        if r["protocol"] == prot
        and r["distance_bin"] == dist_bin
        and r.get("classed")
        and r["landing_deg"] is not None
        and np.isfinite(r["landing_deg"])
        and not is_at_start(r)
    ]


def share_of(read: np.ndarray, apart: np.ndarray) -> np.ndarray:
    """D-260's share from the start at 0 toward the site at ``apart``, unsigned near 180°."""
    s = np.asarray(wrap(read)) / apart[:, None]
    return np.asarray(np.where(np.abs(apart)[:, None] > ANTIPODE, np.abs(s), s))


def relax(
    p: Parameters, prot: str, starts: np.ndarray, duration: float, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    """The compass's reads and frame times from each landing, in darkness with no light."""
    spec = FlyTrial(K17_SET[prot], duration, scene=False)
    zeros = np.zeros(starts.size)
    out = run_fly(
        spec, starts.size, seed=seed, params=p,
        starts={"compass": starts, "anchor": zeros, "goal": zeros, "valley": zeros},
    )  # fmt: skip
    return out.read["compass"], out.times


class Fit:
    """Figure 5's curves and figure 4's settled shares on the fitted cells, and the engine's."""

    def __init__(self, rows: dict[str, Param]) -> None:
        self.rows = rows
        k17 = jload(K17 / "step4.json")
        lights = jload(K17 / "step4_lights.json.gz")
        self.cells = []
        for prot, db in FIT_CELLS:
            tc = k17["timecourse_fourth_amendment"][prot][db]
            sel = moved_lights(lights, prot, db)
            assert len(sel) == tc["moved_lights"], (prot, db, len(sel), tc["moved_lights"])
            mean = np.array(tc["mean"], dtype=float)
            shown = (np.array(tc["flies_at_volume"]) >= 5) & np.isfinite(mean)
            last = int(np.flatnonzero(shown)[-1])
            settled = [
                r
                for r in sel
                if r.get("settled_share") is not None and np.isfinite(r["settled_share"])
            ]
            self.cells.append({
                "protocol": prot, "bin": db, "mean": mean[: last + 1], "shown": shown[: last + 1],
                "volume_s": k17["timecourse_fourth_amendment"][prot]["volume_s"],
                "apart": np.array([r["apart_deg"] for r in sel]),
                "landing": np.array([r["landing_vs_start"] for r in sel]),
                "s_apart": np.array([r["apart_deg"] for r in settled]),
                "s_landing": np.array([r["landing_vs_start"] for r in settled]),
                "s_time": np.array([r["settled_s_after_first_clean"] for r in settled]),
                "s_share": np.array([
                    abs(r["settled_share"]) if abs(r["apart_deg"]) > ANTIPODE
                    else r["settled_share"]
                    for r in settled
                ]),
            })  # fmt: skip
        self.evals = 0

    def curves(self, form: dict[str, Any], seed: int = SEED) -> list[np.ndarray]:
        p = params_with(self.rows, {"fly.compass.landscape": form})
        out = []
        for i, c in enumerate(self.cells):
            starts = np.repeat(c["landing"], FIT_REPS)
            apart = np.repeat(c["apart"], FIT_REPS)
            duration = (c["mean"].size - 1) * c["volume_s"]
            read, _t = relax(p, c["protocol"], starts, duration, seed + i)
            sh = share_of(read, apart)[:, : c["mean"].size]
            with np.errstate(all="ignore"):
                out.append(np.nanmean(sh, axis=0))
        self.evals += 1
        return out

    def loss(self, form: dict[str, Any]) -> float:
        sims = self.curves(form)
        return float(
            sum(
                np.nansum((s - c["mean"])[c["shown"]] ** 2)
                for s, c in zip(sims, self.cells, strict=True)
            )
        )

    def settled(
        self, form: dict[str, Any], seed: int = SEED + 100
    ) -> tuple[np.ndarray, np.ndarray]:
        p = params_with(self.rows, {"fly.compass.landscape": form})
        sim, data = [], []
        for i, c in enumerate(self.cells):
            starts = np.repeat(c["s_landing"], FIT_REPS)
            apart = np.repeat(c["s_apart"], FIT_REPS)
            t_set = np.repeat(c["s_time"], FIT_REPS)
            read, times = relax(p, c["protocol"], starts, float(t_set.max()) + 0.6, seed + i)
            window = np.abs(times[None, :] - t_set[:, None]) <= 0.5
            z = np.where(
                window & np.isfinite(read), np.exp(1j * np.deg2rad(np.nan_to_num(read))), 0
            )
            have = (window & np.isfinite(read)).any(axis=1)
            settled = np.rad2deg(np.angle(z.sum(axis=1)))
            s = share_of(settled[:, None], apart)[:, 0]
            sim.append(s[have])
            data.append(c["s_share"])
        return np.concatenate(sim), np.concatenate(data)


def golden(
    f: Callable[[float], float], lo: float, hi: float, iters: int = 18
) -> tuple[float, float]:
    """The minimum of ``f`` over the log of its argument between ``lo`` and ``hi``."""
    a, b = np.log(lo), np.log(hi)
    r = (np.sqrt(5) - 1) / 2
    x1, x2 = b - r * (b - a), a + r * (b - a)
    f1, f2 = f(float(np.exp(x1))), f(float(np.exp(x2)))
    for _ in range(iters):
        if f1 < f2:
            b, x2, f2 = x2, x1, f1
            x1 = b - r * (b - a)
            f1 = f(float(np.exp(x1)))
        else:
            a, x1, f1 = x1, x2, f2
            x2 = a + r * (b - a)
            f2 = f(float(np.exp(x2)))
    x = (x1, f1) if f1 < f2 else (x2, f2)
    return float(np.exp(x[0])), float(x[1])


def fit_landscape(rows: dict[str, Param]) -> dict[str, Any]:
    fit = Fit(rows)
    t0 = time.time()
    fit.loss({"form": "sine", "k": 0.3})
    once = time.time() - t0
    total = once * (20 + len(BASIN_W) * 20 + 4) / 60
    print(f"one evaluation {once:.1f} s, about {total:.0f} min in all", flush=True)
    k_a, l_a = golden(lambda k: fit.loss({"form": "sine", "k": k}), *SINE_K)
    print(f"sine k {k_a:.3f} loss {l_a:.4f}", flush=True)
    grid = []
    for w in BASIN_W:

        def basin(k: float, w: float = float(w)) -> float:
            return fit.loss({"form": "basin", "k": k, "w": w})

        k_b, l_b = golden(basin, *SINE_K)
        grid.append({"w": float(w), "k": k_b, "loss": l_b})
        print(f"basin w {w} k {k_b:.3f} loss {l_b:.4f}", flush=True)
    best = min(grid, key=lambda g: g["loss"])
    forms = {
        "sine": {"form": "sine", "k": round(k_a, 4)},
        "basin": {"form": "basin", "k": round(best["k"], 4), "w": best["w"]},
    }
    out: dict[str, Any] = {"forms": {}, "basin_grid": grid, "evaluations": fit.evals}
    for name, form in forms.items():
        sim, data = fit.settled(form)
        ks = ks_2samp(sim, data)
        out["forms"][name] = {
            "row": form,
            "loss": l_a if name == "sine" else best["loss"],
            "curves": [c.tolist() for c in fit.curves(form)],
            "kolmogorov": float(ks.statistic),
            "settled_median_engine": float(np.median(sim)),
            "settled_median_data": float(np.median(data)),
            "settled_n": [int(sim.size), int(data.size)],
        }
    out["kept"] = min(out["forms"], key=lambda f: out["forms"][f]["kolmogorov"])
    out["data_curves"] = [
        {
            "protocol": c["protocol"],
            "bin": c["bin"],
            "mean": c["mean"].tolist(),
            "shown": c["shown"].tolist(),
            "volume_s": c["volume_s"],
            "lights": int(c["apart"].size),
        }
        for c in fit.cells
    ]
    return out


# ------------------------------------------------------------------ the compass lights


def at_site(land: np.ndarray, apart: np.ndarray) -> np.ndarray:
    """Whether each landing lies at the site, as D-273's classes read it, both sides near 180°."""
    s = np.asarray(wrap(land)) / apart
    plain = (s > AT_SITE[0]) & (s <= AT_SITE[1])
    sp = (land % 360.0) / (apart % 360.0)
    sn = ((-land) % 360.0) / ((-apart) % 360.0)
    both = (sp > AT_SITE[0]) & (sp <= AT_SITE[1]) & (sn > AT_SITE[0]) & (sn <= AT_SITE[1])
    return np.where(np.abs(apart) > ANTIPODE, both, plain)


def light_share(
    rows: dict[str, Param],
    landscape: dict[str, Any],
    *,
    ds: str,
    key: str,
    apart: np.ndarray,
    dur: float,
    seed: int,
) -> Callable[[float], float]:
    """The engine's share of readable landings at the site for a light of each strength, the
    light's site at 0 and each run's start at minus its distance."""
    zeros = np.zeros(apart.size)

    def share(rate: float) -> float:
        p = params_with(
            rows,
            {"fly.compass.landscape": landscape, f"fly.light.compass.{ds}.{key}": {"pull": rate}},
        )
        frame = p.get(f"fly.read.{ds}")["frame_s"]
        light = Light("compass", 0.0, 0.0, dur, key)
        spec = FlyTrial(ds, dur + 1.5 * frame, scene=False, lights=(light,))
        starts = {"compass": -apart, "anchor": -apart, "goal": zeros, "valley": zeros}
        o = run_fly(spec, apart.size, seed=seed, params=p, starts=starts)
        k = int(np.searchsorted(o.times, dur - 1e-9))
        land = o.read["compass"][:, k] + apart
        ok = np.isfinite(land)
        return float(np.mean(at_site(land[ok], apart[ok])))

    return share


def fit_lights(rows: dict[str, Param], landscape: dict[str, Any]) -> dict[str, Any]:
    k17 = jload(K17 / "step4.json")
    lights = jload(K17 / "step4_lights.json.gz")
    inv = jload(K17 / "inventory.json")
    timed = [s for s in inv["sessions"] if s.get("frame_dt_s")]
    frame_dt = {s["session"]: s["frame_dt_s"]["median"] for s in timed}
    by_prot = {
        prot: float(np.median([s["frame_dt_s"]["median"] for s in timed if s["protocol"] == prot]))
        for prot in K17_SET
    }
    out: dict[str, Any] = {}
    for prot, ds in K17_SET.items():
        if prot == "control, no CsChrimson":
            continue
        tertiles = (
            [None]
            if prot == "bump shifting"
            else sorted(
                {r["strength_bin"] for r in lights if r["protocol"] == prot and r["strength_bin"]}
            )
        )
        for db in BINS:
            for tert in tertiles:
                name = db if tert is None else f"{db} | {tert}"
                target = k17["protocols"][prot]["cells"][name]["push_form_main"][
                    "at the site, over readable landings"
                ]
                sel = [
                    r for r in lights
                    if r["protocol"] == prot and r["distance_bin"] == db and r.get("classed")
                    and (tert is None or r["strength_bin"] == tert)
                ]  # fmt: skip
                if not target["n"] or not sel:
                    continue
                apart = np.repeat([r["apart_deg"] for r in sel], LIGHT_REPS)
                dur = float(
                    np.median(
                        [(r["e"] - r["s"]) * frame_dt.get(r["fly"], by_prot[prot]) for r in sel]
                    )
                )
                key = cell_key(db, tert)
                share = light_share(
                    rows, landscape, ds=ds, key=key, apart=apart, dur=dur,
                    seed=SEED + 1000 + len(out),
                )  # fmt: skip

                lo, hi = 0.01, 300.0
                s_lo, s_hi = share(lo), share(hi)
                for _ in range(16):
                    mid = float(np.sqrt(lo * hi))
                    if share(mid) < target["share"]:
                        lo = mid
                    else:
                        hi = mid
                rate = float(np.sqrt(lo * hi))
                out[f"fly.light.compass.{ds}.{key}"] = {
                    "pull": round(rate, 3), "target": target["share"],
                    "interval": target["interval"], "n": target["n"], "flies": target["flies"],
                    "engine": share(rate),
                    "reachable": [s_lo, s_hi], "light_s": dur, "lights": len(sel),
                    "protocol": prot, "cell": name,
                }  # fmt: skip
                got = out[f"fly.light.compass.{ds}.{key}"]["engine"]
                print(f"{prot} {name}: pull {rate:.3f} share {got:.3f}", flush=True)
    return out


# ------------------------------------------------------------------ the scene's pull


def jump_movement(o: Any, at: float) -> np.ndarray:
    """D-266's movement: the circular mean of readable reads 1 s to 2 s after the jump less the
    mean over the 1 s before, per run, None where either window has no read."""
    t = o.times
    before, after = (t >= at - 1) & (t < at), (t >= at + 1) & (t <= at + 2)
    out = []
    for ring in ("compass", "goal"):
        r = o.read[ring]
        z = np.exp(1j * np.deg2rad(np.nan_to_num(r)))
        ok = np.isfinite(r)
        zb = np.where(ok & before, z, 0).sum(axis=1)
        za = np.where(ok & after, z, 0).sum(axis=1)
        have = (ok & before).any(axis=1) & (ok & after).any(axis=1)
        mv = np.rad2deg(np.angle(za * np.conj(zb)))
        out.append(np.where(have, mv, np.nan))
    return np.array(out)


def fit_scene(rows: dict[str, Param], landscape: dict[str, Any], target: float) -> dict[str, Any]:
    spec = FlyTrial("mussellspires2024", JUMP_AT_S + 2.5, jumps=(Jump(JUMP_AT_S, 90.0),))

    def moved(rate: float) -> float:
        p = params_with(
            rows, {"fly.compass.landscape": landscape, "fly.compass.scene": {"pull": rate}}
        )
        o = run_fly(spec, JUMP_RUNS, seed=SEED + 7, params=p)
        return float(np.nanmedian(jump_movement(o, JUMP_AT_S)[0]))

    lo, hi = 0.01, 100.0
    reach = [moved(lo), moved(hi)]
    for _ in range(16):
        mid = float(np.sqrt(lo * hi))
        if moved(mid) < target:
            lo = mid
        else:
            hi = mid
    rate = float(np.sqrt(lo * hi))
    return {
        "pull": round(rate, 4),
        "target_deg": target,
        "engine_deg": moved(rate),
        "reachable": reach,
    }


def composed(rows: dict[str, Param], extra: dict[str, Any]) -> dict[str, Any]:
    """The scene-to-goal gain the engine composes, 0.69 times 0.18, on 90° jumps in open loop."""
    p = params_with(rows, extra)
    spec = FlyTrial("mussellspires2024", JUMP_AT_S + 2.5, jumps=(Jump(JUMP_AT_S, 90.0),))
    o = run_fly(spec, JUMP_RUNS, seed=SEED + 9, params=p)
    mv = jump_movement(o, JUMP_AT_S)
    return {
        "compass_deg": float(np.nanmedian(mv[0])),
        "goal_deg": float(np.nanmedian(mv[1])),
        "goal_gain": float(np.nanmedian(mv[1]) / 90.0),
        "runs_read": [int(np.isfinite(mv[0]).sum()), int(np.isfinite(mv[1]).sum())],
    }


# ------------------------------------------------------------------ the table


def fmt(x: float, nd: int = 2) -> str:
    return f"{x:,.{nd}f}"


def md_row(*cells: str) -> str:
    return "| " + " | ".join(cells) + " |"


def width_text(wd: dict[str, Any]) -> str:
    sa = wd["share_at"]
    q = wd["returned_distance_quantiles"]
    head = (
        f"the return share {fmt(sa['0'])} at 0°, {fmt(sa['90'])} at 90° and {fmt(sa['180'])} at "
        f"180° over {wd['lights']} lights, returned landings {q['50']:.0f}°, {q['75']:.0f}° and "
        f"{q['90']:.0f}° from the old goal at the median and the 75th and 90th percentiles. "
    )
    if wd["rimless"]:
        body = (
            f"No crossing inside 180°, the fitted crossing at {wd['crossing_deg']:,.0f}°, so the "
            "valley spans the ring with no rim within 180° and the engine runs it rimless, at "
            "180°. "
        )
    else:
        body = f"The crossing at {wd['crossing_deg']:.0f}°, the engine's width. "
    return (
        head
        + body
        + (
            f"It replaces the bound of {wd['bound_before']:.0f}°, site A's median landing, set "
            "after the Maimon light preset missed at that bound, the miss kept in the presets' "
            "report"
        )
    )


def dwell_row(m: dict[str, Any]) -> str:
    """B1's row (D-286), replacing the hand-typed lifetime row: the dwell, its hazard per fly, and
    the selection result of D-271 beside it."""
    dw = m["goal.dwell"]
    med, (lo, hi) = dw["km_median_s"]["median"], dw["km_median_s"]["interval"]
    hz = ", ".join(f"{h:.3f}" for h in dw["hazard_per_fly_median"])
    kt, ks = dw["weibull_truncated_k"], dw["weibull_shifted_k"]
    return md_row(
        "fly, lifetime",
        "the goal's dwell, the time between moves of the FC2 goal of at least 41° that hold for "
        "5 s, read by D-282's scan over the whole recordings, and its hazard",
        f"a median of {med:.1f} s per fly ({lo:.1f} to {hi:.1f} over resampled flies), a ceiling "
        "since the counted rate of moves is a floor, "
        f"{dw['events']} of {dw['dwells']:,} dwells ending in a move and the rest censored. The "
        "hazard per fly, binned from the Kaplan-Meier curve at 2 to 5, 5 to 10, 10 to 20, 20 to "
        f"40 s and beyond, is flat from 2 to 10 s and falls after, {hz} per s as medians over "
        "flies, so it does not rise. Beside it, the Weibull shape k, "
        f"{kt['median']:.2f} ({kt['interval'][0]:.2f} to {kt['interval'][1]:.2f}) truncated at "
        f"2 s and {ks['median']:.2f} ({ks['interval'][0]:.2f} to {ks['interval'][1]:.2f}) "
        "shifted to 2 s. The truncated fit is governed by the data at the truncation point and is "
        "not read. The plateau on the authors' selected stretches stays not measurable, the toy's "
        "selection control showing it in 45%, 64% and 84% of datasets at 8, 15 and 30 flies "
        "(D-271)",
        "Mussells Pires 2024, the 15 unlit FC2 flies",
        f"`reports/bio/fly_dwell/dwell.json`, D-286, read by {SCRIPT}, and "
        "`reports/bio/fly_ring_toy/pooled_sizes_claim3_summary.json`, D-271",
        "B",
    )


def v11_rows(m: dict[str, Any]) -> list[str]:
    """Fly v1.1's rows, each read from its measurement's record: the three the spec named (D-281)
    and the 180° groups' unsigned movement as an exploratory reading (D-282)."""
    sw, gc, ed, nl = (
        m["goal.sigma_whole"],
        m["goal.changes"],
        m["training.edge"],
        m["goal.null_scan"],
    )
    un = m["training.unsigned"]
    s, r = sw["sigma"], sw["R"]
    rate = gc["rate_per_min"]
    lo, hi = ed["w_interval_deg"]
    a, b = ed["fitted_range_deg"]
    by = f"read by {SCRIPT}"
    return [
        md_row(
            "fly, noise",
            "the FC2 goal's sigma over the whole recording, D-266's multi-lag line over every run "
            "of readable frames, the authors' stretches not selected and the bar jumps left out, a "
            "check row the engine does not load",
            f"{s['median']:.1f}° per square root of a second ({s['interval'][0]:.1f} to "
            f"{s['interval'][1]:.1f}), with R {r['median']:.0f} deg², beside the stable-stretch "
            "row's 11.5°, which the engine keeps. The engine's own goal read the same way is "
            "checked against this interval",
            f"Mussells Pires 2024, the {s['flies']} unlit FC2 flies",
            f"`reports/bio/fly_v1_1/goal_changes.json`, D-281, {by}",
            "B",
        ),
        md_row(
            "fly, goal",
            f"the goal changes, a move of the FC2 phase beyond {gc['rule']['T_deg']:.1f}° between "
            "D-266's windows that holds for 5 s, outside the bar jumps and the sham windows, "
            "entering the engine as a Poisson process that moves the valley's centre and the bump "
            "together, so the stored goal changes",
            f"{gc['pooled_rate_per_min']:.2f} a minute pooled and {rate['median']:.2f} "
            f"({rate['interval'][0]:.2f} to {rate['interval'][1]:.2f}) per fly, "
            f"{gc['changes']:,} changes in {gc['exposure_min']:.0f} minutes, a median size of "
            f"{gc['abs_size_median_deg']:.0f}° and {gc['positive_share']:.0%} positive, carried as "
            "21 quantiles. A floor, since a change below the threshold is neither counted nor "
            "added and the null that set it leaves the valley out. The engine's own goal scanned "
            f"the same way with no changes gives {nl['low']['rate_per_min']:.2f}, "
            f"{nl['middle']['rate_per_min']:.2f} and {nl['high']['rate_per_min']:.2f} a minute at "
            "the low, middle and high stiffness, a check outside the spec kept by Aarushi's ruling",
            f"Mussells Pires 2024, the {s['flies']} unlit FC2 flies",
            "`reports/bio/fly_v1_1/goal_changes.json` and `null_scan.json`, D-281, " + by,
            "B",
        ),
        md_row(
            "fly, training",
            "the trained map's falloff outside its span, f(d) = 2^(-d/w) of the inside shift at "
            "the distance d from the span's nearest edge, w fitted by least squares of each "
            "outside probe's change, signed along its half map's inside change, on f(d) times the "
            "inside change",
            f"w {ed['w_deg']:.1f}° ({lo:.1f} to {hi:.1f} over resampled flies, "
            f"{ed['w_boots_at_search_floor']} of 1,000 at the search's floor of 1°), fitted on "
            f"outside probes {a:.0f}° to {b:.0f}° from the edge, so f is {ed['f_at_148_deg']:.3f} "
            "at 148°. Loosely fixed, the share by distance not falling steadily",
            "Kim 2019, OFFSET07 and OFFSET07v5, the two 180° groups, 20 flies, spans on the "
            "shortest arc (D-281)",
            f"`reports/bio/fly_v1_1/map_falloff.json`, D-281, {by}",
            "B",
        ),
        md_row(
            "fly, training",
            "the trained map's unsigned movement at the outside probes against the inside's, per "
            "fly, an exploratory reading the engine does not load",
            f"outside {un['outside_deg']['median']:.1f}° "
            f"({un['outside_deg']['interval'][0]:.1f} to "
            f"{un['outside_deg']['interval'][1]:.1f}), against the inside probes read alone, as "
            f"each outside probe is, {un['inside_alone_deg']['median']:.1f}° "
            f"({un['inside_alone_deg']['interval'][0]:.1f} to "
            f"{un['inside_alone_deg']['interval'][1]:.1f}) and the half maps' inside means "
            f"{un['inside_mean_deg']['median']:.1f}°, the outside above the inside read alone in "
            f"{un['flies_outside_over_inside_alone']} of {un['flies']} flies. Training moves the "
            "map outside the span as much as inside it, mostly not in the inside change's "
            "direction, with the intervals overlapping",
            "Kim 2019, OFFSET07 and OFFSET07v5, the two 180° groups, spans on the shortest arc",
            f"`reports/bio/fly_v1_1/map_falloff.json`, D-282, {by}",
            "B",
        ),
    ]


def table_rows(  # noqa: PLR0917  # the record's parts, one argument each
    m: dict[str, Any],
    land: dict[str, Any],
    lights: dict[str, Any],
    scene: dict[str, Any],
    comp: dict[str, Any],
    goal: dict[str, Any],
) -> list[str]:
    st, gt = m["goal.stiffness"], m["gate"]
    a, b = st["sites"]["A"], st["sites"]["B"]
    gl, tr, wd, pm = m["goal.light"], m["training"], m["goal.width"], m["partial_60"]
    rec = f"`reports/bio/engine_fly_rows.json`, written by {SCRIPT}"
    s4 = "`reports/bio/mussellspires2024_scout/step4.json`"
    kept = land["forms"][land["kept"]]
    oth = land["forms"]["basin" if land["kept"] == "sine" else "sine"]

    def form_text(f: dict[str, Any]) -> str:
        r = f["row"]
        if r["form"] == "sine":
            return f"a pull everywhere, k_c {fmt(r['k'], 3)} per s"
        return f"a basin of width {r['w']:g}°, k_c {fmt(r['k'], 3)} per s"

    lt = sorted(lights.values(), key=lambda v: (v["protocol"], v["cell"]))
    pulls = [v["pull"] for v in lt]
    misses = [v for v in lt if abs(v["engine"] - v["target"]) > 0.02]
    gi, ci = gt["goal"]["interval"], gt["compass"]["interval"]
    moved = sum(c["lights"] for c in land["data_curves"])
    return [
        md_row(
            "fly, goal",
            "the goal valley's stiffness k_g, the log of the landing's distance from the old goal "
            "over the read bound, 1.96 √R, over the time to settle",
            f"{fmt(st['low'])} to {fmt(st['high'])} per s, carried as the interval, from "
            f"{a['landing_deg']:.0f}° in {a['settle_s']:.1f} s at site A and "
            f"{b['landing_deg']:.0f}° in {b['settle_s']:.1f} s at site B over a bound of "
            f"{st['bound_deg']:.1f}°. Beside it as a limit that sets nothing, the plateau's rate, "
            f"sigma² over the plateau near {st['plateau_deg2']:.0f} deg², "
            f"{fmt(st['plateau_rate'])} per s with τ near {1 / st['plateau_rate']:.0f} s, the "
            "plateau a variance of the change (the spec corrected on #227), since a plateau "
            "appears on a flat ring under the "
            "authors' selection (D-271). The return's rival, a reset of the goal by the heading, "
            "is not separated",
            "Mussells Pires 2024, 16 CsChrimson flies",
            f"{s4}, 4a to 4c, D-266, read by {SCRIPT}",
            "B",
        ),
        md_row(
            "fly, goal",
            "the goal valley's width w_g, the distance from the old goal at which the return share "
            "crosses one half, by a logistic of the return against the landing's distance across "
            "D-266's classed lights with a readable landing",
            width_text(wd),
            "Mussells Pires 2024, 16 CsChrimson flies",
            f"{s4}, 4c, D-266, D-276, read by {SCRIPT}",
            "B",
        ),
        md_row(
            "fly, direct",
            "the goal light's strength at each end of the valley's stiffness, a pull toward the "
            "site solved by the engine so that the landing read at D-266's time, the first frame "
            "after the 30 s light, lies at the measured median share",
            f"{fmt(goal['pull']['low'], 3)}, {fmt(goal['pull']['middle'], 3)} and "
            f"{fmt(goal['pull']['high'], 3)} per s at the low, middle and high stiffness, landing "
            f"the bump at {fmt(goal['engine']['low'])} to {fmt(goal['engine']['high'])} against "
            f"the measured {fmt(gl['landing_share'])} ({fmt(gl['interval'][0])} to "
            f"{fmt(gl['interval'][1])}) of {gl['lights']} lights in {gl['flies']} flies. It "
            "replaces the equilibrium formula, k_g times the share over one less the share, which "
            "read the landing at equilibrium and not at D-266's frame",
            "the same",
            f"{rec}, from {s4}, 4c, D-266, D-276",
            "B",
        ),
        md_row(
            "fly, gate",
            "the compass-to-goal gain, derived, a ratio across two populations of flies, FC2 in "
            "some and EPG in others: the goal's median per fly over the compass's on 90° bar "
            "jumps. A later measurement in one population replaces it",
            f"{fmt(gt['gain'], 3)}, {gt['goal']['median_deg']:.1f}° ({gi[0]:.1f} to "
            f"{gi[1]:.1f}) over {gt['compass']['median_deg']:.1f}° ({ci[0]:.1f} to "
            f"{ci[1]:.1f}). The engine composes {fmt(comp['goal_gain'], 3)} from the scene to the "
            f"goal against the measured {fmt(gt['scene_to_goal'], 3)}. A light on the compass "
            "reaches the goal at this gain as a consequence of the wiring, untested, since no "
            "recording has both rings, grade D for that consequence",
            f"Mussells Pires 2024, {gt['goal']['flies']} FC2 and {gt['compass']['flies']} EPG "
            f"flies, {gt['goal']['jumps']} and {gt['compass']['jumps']} readable jumps",
            f"{s4} and `step4_epg_fourier.json`, 4d, D-266, D-267, D-275, read by {SCRIPT}",
            "B",
        ),
        md_row(
            "fly, comparator",
            "the turning's gain K, the turning K sin(goal less compass) in radians per second",
            "1, a convention. The read of the wing beats in Kim 2017's unread behaviour sessions "
            "would measure it",
            "none",
            f"the engine fly v1 spec, written by {SCRIPT}",
            "E",
        ),
        md_row(
            "fly, heading",
            "the compass's gain on the fly's own turning, which moves the compass and its place c",
            "1, a convention, implied by the spec's heading channel fed by the turning and not "
            "named in it. Kim 2019's inverse-mapping subset, unread, would measure it",
            "none",
            f"the engine fly v1 spec, written by {SCRIPT}",
            "E",
        ),
        md_row(
            "fly, landscape",
            "the compass landscape's form, fitted by the engine to figure 5's mean share against "
            "time in bump shifting and three-site power at 90° to 180° from each moved light's "
            "own landing in darkness, the form to be kept by the Kolmogorov distance to figure "
            "4's settled shares",
            f"{form_text(kept)}. The Kolmogorov distances tie at {fmt(kept['kolmogorov'], 3)} "
            f"and {fmt(oth['kolmogorov'], 3)} against {form_text(oth)}, so the two forms are not "
            "separable on D-273's data. By Aarushi's ruling on #227 the basin is kept on the "
            f"recorded tiebreak, figure 5's least squares, {kept['loss']:.1f} against "
            f"{oth['loss']:.1f}, with the other form as a sensitivity row below. The rival, the "
            "fly steering its compass back through its wings, is not separated, the fit giving "
            "the whole return to the landscape",
            f"Kim 2017, {moved} moved lights",
            f"{rec}, from `reports/bio/kim2017_scout/step4.json` and `step4_lights.json.gz`, D-273",
            "B",
        ),
        md_row(
            "fly, landscape",
            "the sensitivity, the other form fitted the same way and not loaded by the engine",
            f"{form_text(oth)}, figure 5's least squares {oth['loss']:.1f}, Kolmogorov "
            f"{fmt(oth['kolmogorov'], 3)}",
            f"Kim 2017, {moved} moved lights",
            f"{rec}, D-273",
            "B",
        ),
        md_row(
            "fly, direct",
            "the compass light's strength per protocol, setting and distance, a pull toward the "
            "site solved so that the engine's share of readable landings at the site matches the "
            "record's, with the landscape kept",
            f"{fmt(min(pulls), 3)} to {fmt(max(pulls), 3)} per s over {len(lt)} cells, "
            f"{len(misses)} of them more than 0.02 from the record's share at the solver's "
            "limit. The control flies' light is 0 by rule",
            "Kim 2017, bump shifting at setting 35, two-site and three-site power by tertile",
            f"{rec}, D-273",
            "B",
        ),
        md_row(
            "fly, heading",
            "the scene's pull on the compass, solved so that a 90° jump in open loop moves the "
            "compass by the EPG flies' median per fly, with the landscape kept",
            f"{fmt(scene['pull'], 3)} per s, moving the compass {scene['engine_deg']:.1f}° "
            f"against {scene['target_deg']:.1f}°, a share of {fmt(scene['target_deg'] / 90)}",
            f"Mussells Pires 2024, {gt['compass']['flies']} EPG flies",
            f"{rec}, D-267",
            "B",
        ),
        md_row(
            "fly, training",
            "the trained shift's share of the attempted shift on the authors' flight read, after "
            f"training and at {tr['one_bar']['retained_at_s']:.0f} s after it, set by a preset "
            "and not learned",
            f"one bar {fmt(tr['one_bar']['after'])} and {fmt(tr['one_bar']['195 s'])}, natural "
            f"scene {fmt(tr['natural_scene']['after'])} and {fmt(tr['natural_scene']['195 s'])}",
            f"Kim 2019, {tr['one_bar']['flies']} and {tr['natural_scene']['flies']} flies",
            f"`reports/bio/kim2019_scout/step4.json`, D-274, read by {SCRIPT}",
            "B",
        ),
        md_row(
            "fly, training",
            "the 60° partial-mapping group, its inside shift set by construction to the measured "
            "change for the preset, its outside carried by the trained map's falloff in v1.1",
            f"{pm['inside']['median']:.0f}° inside, set, against {pm['outside']['median']:.0f}° "
            "measured outside the span. v1's hard span put the outside at the engine's noise "
            "alone (D-276), and in v1.1 the falloff row below, fitted on other flies, predicts it "
            "(D-281). Read with the group's error on its offset to the scene and the one-bar "
            "group's unreadable share and dark sigma, borrowed, the partial groups having no dark "
            "read",
            f"Kim 2019, OFFSET07v2, {pm['flies']} flies",
            f"`reports/bio/kim2019_scout/step4.json`, 4e, D-274, D-276, read by {SCRIPT}",
            "rule",
        ),
        *v11_rows(m),
        dwell_row(m),
        md_row(
            "fly, read",
            "the readability mask, each frame unreadable at random at the dataset's share. Real "
            "unreadable frames come in runs and the mask does not, a v1 simplification",
            "the shares of the read rows above and of D-273 and D-274",
            "each dataset",
            f"the scouts' records, read by {SCRIPT}",
            "B",
        ),
    ]


def load_rows(
    m: dict[str, Any],
    land: dict[str, Any],
    lights: dict[str, Any],
    scene: dict[str, Any],
    goal: dict[str, Any],
) -> list[str]:
    base = base_rows(m)
    what = {
        "fly.goal.sigma": "fly, noise, the FC2 goal's sigma",
        "fly.goal.stiffness": "fly, goal, the valley's stiffness, carried as the interval",
        "fly.goal.width": "fly, goal, the valley's width, 180 for no rim within 180° (D-276)",
        "fly.gate": "fly, gate, the compass-to-goal gain, derived",
        "fly.comparator": "fly, comparator, K, a convention",
        "fly.compass.turning": "fly, heading, the compass's gain on the turning, a convention",
        "fly.goal.changes": (
            "fly, goal, the goal changes' rate a minute and their sizes' 21 quantiles, a floor "
            "(D-281)"
        ),
        "fly.training.edge": (
            "fly, training, the trained map's falloff outside its span and its half distance "
            "(D-281)"
        ),
    }
    out = []
    for k, prm in base.items():
        if k == "fly.read.kim2019_partial_60":
            note = (
                "fly, noise and read, the group's read error on its offset to the scene and the "
                "one-bar group's unreadable share, borrowed, the partial groups having no dark read"
            )
        elif k == "fly.compass.sigma.kim2019_partial_60":
            note = "fly, noise, the one-bar group's dark sigma, borrowed"
        elif k.startswith("fly.read."):
            note = "fly, noise and read, the read error, the unreadable share and the frame"
        elif k.startswith("fly.compass.sigma."):
            note = "fly, noise, the compass's sigma"
        elif k == "fly.training.partial_60":
            note = (
                "fly, training, the 60° partial group's inside shift set to the measured change "
                "by construction, the preset passing it as the attempted shift (D-276)"
            )
        elif k.startswith("fly.training.") and k not in what:
            note = "fly, training, the trained share after training and at 195 s"
        else:
            note = what[k]
        out.append(md_row(f"`{k}`", f"`{json.dumps(prm.value)}`", prm.grade, note))
    kept = land["forms"][land["kept"]]["row"]
    out.append(
        md_row(
            "`fly.compass.landscape`",
            f"`{json.dumps(kept)}`",
            "B",
            "fly, landscape, the form kept and its fitted numbers",
        )
    )
    share = round(scene["target_deg"] / 90.0, 4)
    out.append(
        md_row(
            "`fly.compass.scene`",
            f"`{json.dumps({'pull': scene['pull'], 'share': share})}`",
            "B",
            "fly, heading, the scene's pull on the compass and the share of a 90° jump it gives",
        )
    )
    goal_row = {"pull": goal["pull"], "landing_share": round(goal["target"], 4)}
    out.append(
        md_row(
            "`fly.light.goal.mussellspires2024_chr`",
            f"`{json.dumps(goal_row)}`",
            "B",
            "fly, direct, the goal light's strength at each end of the stiffness (D-276)",
        )
    )
    for k, v in sorted(lights.items()):
        cell = v["cell"].replace(" | ", ", setting ")
        note = f"fly, direct, the compass light, {v['protocol']}, {cell}"
        out.append(md_row(f"`{k}`", f"`{json.dumps({'pull': v['pull']})}`", "B", note))
    for db in BINS:
        key = f"fly.light.compass.kim2017_control.{cell_key(db)}"
        note = "fly, direct, the control flies' light pulls nothing, D-273"
        out.append(md_row(f"`{key}`", f"`{json.dumps({'pull': 0.0})}`", "rule", note))
    return out


def write_table(species: list[str], load: list[str]) -> None:
    text = TABLE.read_text(encoding="utf-8")
    head, tail = text.split("## The engine's load list", 1)
    kept = [ln for ln in head.splitlines() if not (ln.startswith("| fly,") and SCRIPT in ln)]
    # the fly rows end the species table, so this script's rows follow the last fly row
    last = max(i for i, ln in enumerate(kept) if ln.startswith("| fly,"))
    kept[last + 1 : last + 1] = species
    tail_lines = [ln for ln in tail.splitlines() if not ln.startswith("| `fly.")]
    end = max(i for i, ln in enumerate(tail_lines) if ln.startswith("| `"))
    tail_lines[end + 1 : end + 1] = load
    TABLE.write_text(
        "\n".join(kept) + "\n## The engine's load list" + "\n".join(tail_lines) + "\n",
        encoding="utf-8",
    )


def write_from(r: dict[str, Any]) -> None:
    write_table(
        table_rows(r["measured"], r["landscape"], r["lights"], r["scene"], r["composed"],
                   r["goal_light"]),
        load_rows(r["measured"], r["landscape"], r["lights"], r["scene"], r["goal_light"]),
    )  # fmt: skip


def main(argv: list[str]) -> int:
    if "--table-only" in argv:
        r = jload(OUT)
        r["measured"] = measured()  # read again from the records, which fits do not change
        OUT.write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
        write_from(r)
        return 0
    if "--goal" in argv:
        r = jload(OUT)
        t0 = time.time()
        m = measured()
        kept = r["landscape"]["forms"][r["landscape"]["kept"]]["row"]
        r["measured"] = m
        r["goal_light"] = fit_goal_light(
            base_rows(m), kept, r["scene"]["pull"], m["goal.light"]["landing_share"]
        )
        r["goal_light"]["seconds"] = round(time.time() - t0, 1)
        OUT.write_text(json.dumps(r, indent=1) + "\n", encoding="utf-8")
        write_from(r)
        print(json.dumps({"width": m["goal.width"], "goal_light": r["goal_light"]}, indent=1))
        return 0
    t0 = time.time()
    m = measured()
    rows = base_rows(m)
    land = fit_landscape(rows)
    kept = land["forms"][land["kept"]]["row"]
    lights = fit_lights(rows, kept)
    scene = fit_scene(rows, kept, m["gate"]["compass"]["median_deg"])
    comp = composed(
        rows, {"fly.compass.landscape": kept, "fly.compass.scene": {"pull": scene["pull"]}}
    )
    goal = fit_goal_light(rows, kept, scene["pull"], m["goal.light"]["landing_share"])
    record = {
        "spec": "docs/bio/2026-11-30_engine_fly_v1_spec.md",
        "seed": SEED,
        "measured": m,
        "landscape": land,
        "lights": lights,
        "scene": scene,
        "composed": comp,
        "goal_light": goal,
        "seconds": round(time.time() - t0, 1),
    }
    OUT.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    if "--no-table" not in argv:
        write_from(record)
    forms = {k: v["row"] | {"ks": v["kolmogorov"]} for k, v in land["forms"].items()}
    summary = {"kept": land["kept"], "forms": forms, "scene": scene, "composed": comp}
    print(json.dumps(summary | {"seconds": record["seconds"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
