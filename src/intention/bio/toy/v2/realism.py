"""The realistic toy's two_wells, flat-bottomed and steep-walled, and the three things its shape
must give together (#145, the ruling on the fold, D-146).

The flat wells are the reshaped two_wells of the v2 brief. For z of either sign, with a = |z|:
between the ridge at zero and the inner edge z_in the potential is h (1 - (a / z_in)^2)^2, a
barrier of height h whose drift pushes outward, from z_in to the outer edge z_out it is flat, and
beyond z_out a wall of stiffness k_wall pulls back, U = k_wall (a - z_out)^2 / 2, before the
reflecting walls at -1.5 and +1.5. The drift is minus U's derivative, signed by the side of zero.

A shape is read three ways, on the ball itself under Inagaki's trial, over the standard-task
twins with their Chen sigmas, as T-T20 and T-T21 asked:

- rising selectivity: the summed squared difference between the toy's undisturbed selectivity
  over the delay and Inagaki's, each the mean curve divided by its own mean over the last 600 ms
  (``recovery.inagaki_selectivity``);
- kept memory: the share of undisturbed trials whose ball ends on its cue's side, against
  Inagaki's stated control, 87.0 ± 8.4% (T-I30);
- a real multi-lag sigma: the multi-lag line through lags 1 to 8 on the ball's undisturbed bins in
  the last 600 ms gives a sigma, the median over twins of that sigma over the twin's own.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import numpy as np
import numpy.typing as npt

from intention.bio.fit.session import SETTINGS
from intention.bio.toy import score
from intention.bio.toy.config import ToyConfig
from intention.bio.toy.landscapes import Landscape, Truth
from intention.bio.toy.routes import projection
from intention.bio.toy.v2 import recovery
from intention.bio.toy.v2 import session as ss
from intention.bio.toy.v2.twins import Twin

Array = npt.NDArray[np.float64]


class FlatWells(Landscape):
    """two_wells with flat bottoms between z_in and z_out and steep walls."""

    def potential(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        p, a = self.params, np.abs(np.asarray(z, dtype=float))
        u = np.minimum(a / p["z_in"], 1.0)
        barrier = p["h"] * (1 - u**2) ** 2
        wall = p["k_wall"] * np.maximum(a - p["z_out"], 0.0) ** 2 / 2
        out: Array = barrier + wall
        return out

    def drift(self, z: Array, t: float = 0.0, side: npt.ArrayLike | None = None) -> Array:
        p = self.params
        z = np.asarray(z, dtype=float)
        a = np.abs(z)
        u = np.minimum(a / p["z_in"], 1.0)
        push = 4 * p["h"] * u * (1 - u**2) / p["z_in"]
        wall = -p["k_wall"] * np.maximum(a - p["z_out"], 0.0)
        out: Array = np.sign(z) * (push + wall)
        return out

    def truth(self, t: float = 0.0) -> Truth:
        p = self.params
        return Truth(ridges=(0.0,), neutral=((-p["z_out"], -p["z_in"]), (p["z_in"], p["z_out"])))


def flat_wells(z_in: float, z_out: float, h: float, k_wall: float, timing: ss.Timing) -> FlatWells:
    return FlatWells(
        name="two_wells",
        params={"z_in": z_in, "z_out": z_out, "h": h, "k_wall": k_wall},
        bound=ss.BOUND,
        sample_s=timing.sample_s,
        delay_s=timing.delay_s,
    )


def evaluate(twins: Sequence[Twin], landscape: Landscape, config: ToyConfig) -> dict[str, Any]:
    """A shape's selectivity curve against Inagaki's, its undisturbed percent correct and the
    median ratio of the ball's multi-lag sigma to the twins' own, under Inagaki's trial."""
    curves, ratios = [], []
    hits = total = 0
    st = SETTINGS
    for twin in twins:
        side, site = ss.layout(twin, ss.seed_of(twin.session, "layout"), {})
        z = ss.ball(landscape, ss.INAGAKI, side, site, twin.sigma, push=None,
                    seed=ss.seed_of(twin.session, "ball"), config=config)  # fmt: skip
        hits += int(np.sum(np.where(z[:, -1] >= 0, 1, -1) == side))
        total += side.size
        binned = score.binned_truth(z, st.bin_s, ss.DT_S)
        curves.append(binned[side == 1].mean(axis=0) - binned[side == -1].mean(axis=0))
        starts = np.arange(binned.shape[1], dtype=float) * st.bin_s
        go = ss.INAGAKI.go
        window = (starts >= go - st.window_s - 1e-9) & (starts + st.bin_s <= go + 1e-9)
        usable = projection.fitting_bins(binned.shape, np.arange(side.size), window, starts, None)
        lags = projection.multi_lag_noise(binned, usable, bin_s=st.bin_s)
        ratios.append(np.nan if lags["sigma"] is None else lags["sigma"] / twin.sigma)
    starts = np.arange(curves[0].size, dtype=float) * st.bin_s
    mine, _ = recovery._normalised(np.array(curves), starts, ss.INAGAKI)
    target, _ = recovery.inagaki_selectivity()
    ratio = np.array(ratios)
    return {
        "sse": float(np.sum((mine - target) ** 2)),
        "correct": 100.0 * hits / total,
        "sigma_ratio": float(np.nanmedian(ratio)) if np.isfinite(ratio).any() else None,
        "no_sigma": int(np.sum(~np.isfinite(ratio))),
        "curve": mine.tolist(),
    }
