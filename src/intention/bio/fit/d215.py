"""D-215's real-data side: one Finkelstein session as the engine's ``distractor.Bundle``
(`docs/bio/2026-10-30_d215_finkelstein_prediction_spec.md`).

The instrument is the Finkelstein fit's, built from the plain trials ``reading.finkelstein_rows``
keeps, its sigma the read sigma of their drift trials, the model's sigma (D-184). Of each part
only what its step reads is decoded:

- plain: the plain lick-left drift trials' delay emissions for the light-off gate, each correct
  one weighted by the side's correct trials over its correct drift trials as D-213 weighted them,
  and the right licks among every plain lick-left trial with a response, which the lock does not
  hold (D-188, D-194). Under FK3 a trial with an early lick reads early_lick, so correct and
  incorrect are the trials with a response and no early lick.
- fit: the lock's fit half's distractor trials, their delay emissions and their decoded position
  in D-206's bin, 100 ms after the pulse ends, less the mean of the plain drift trials of the
  same instructed side in the same bin. Positions only.
- score: the lock's score half's lick-left distractor trials' delay emissions, decoded from their
  spikes for the starts. No outcome field is read, and the lock returns none (D-215, ruling 1).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from intention.bio.data.format import Session
from intention.bio.engine import distractor as dx
from intention.bio.fit import finkelstein as fz
from intention.bio.fit import reading
from intention.bio.toy.v2 import finkelstein as fk
from intention.bio.toy.v2 import finkelstein_path as fp

DATASET = fz.DATASET
PARTS = ("plain", "fit", "score")
_EMPTY = np.zeros((0, 0, 0), dtype=np.float32)


def bundle(
    session: Session,
    halves: dict[int, str],
    latency: float,
    *,
    parts: Sequence[str] = PARTS,
) -> dx.Bundle | str:
    """The session's bundle with ``parts`` decoded, or the step that failed."""
    t = session.trials
    sid = session.sidecar.session_id
    rows, _ = reading.finkelstein_rows(session)
    if rows.size < 20:
        return "too few trials"
    inst = reading.instrument(session, rows, dataset=DATASET, span_s=fz.SPAN_S)
    if isinstance(inst, str):
        return inst
    lags = reading.noise(inst)
    if lags["sigma"] is None:
        return "noise"
    cols = fz.delay_columns(inst)
    grid = inst.grid if inst.grid[0] < inst.grid[-1] else inst.grid[::-1].copy()
    mini, _ = fz.mini_share(session)
    outcome = t["outcome"][inst.rows]
    left = inst.side == -1
    drift_left = inst.others[left[inst.others]]
    b = dx.Bundle(
        name=sid,
        grid=grid,
        sigma=float(lags["sigma"]),
        mini=mini,
        latency=latency,
        plain=_EMPTY,
        plain_weight=np.zeros(0),
        plain_right=int((left & (outcome == "incorrect")).sum()),
        plain_total=int(left.sum()),
        fit=_EMPTY,
        fit_codes=np.zeros(0, dtype=np.int8),
        fit_side=np.zeros(0, dtype=np.int8),
        fit_displacement=np.zeros(0),
        score=_EMPTY,
        score_codes=np.zeros(0, dtype=np.int8),
    )
    if "plain" in parts:
        correct = outcome == "correct"
        kept = int(correct[drift_left].sum())
        share = (correct & left).sum() / kept if kept else 1.0
        b.plain_weight = np.where(correct[drift_left], share, 1.0)
        _, b.plain = fp.ascending(
            inst.grid, inst.loglik[np.ix_(drift_left, cols)].astype(np.float32)
        )
    if "fit" in parts:
        fit_rows, codes, _ = fz.half_rows(session, halves, "fit")
        if fit_rows.size:
            side = np.where(t["lick_side_instructed"][fit_rows] == "right", 1, -1).astype(np.int8)
            z, loglik = inst.decode(session, fit_rows)
            _, b.fit = fp.ascending(inst.grid, loglik[:, cols].astype(np.float32))
            moved = np.full(fit_rows.size, np.nan)
            for onset in fk.ONSETS:
                at = fz.SAMPLE_S + dx.bin_after(onset)
                col = int(np.flatnonzero(np.isclose(inst.starts, at))[0])
                for s in (1, -1):
                    ref = inst.ml[inst.others[inst.side[inst.others] == s], col].mean()
                    mine = np.array([dx.onset_of(int(c)) == onset for c in codes]) & (side == s)
                    moved[mine] = z[mine, col] - ref
            b.fit_codes, b.fit_side, b.fit_displacement = codes, side, moved
    if "score" in parts:
        score_rows, codes, _ = fz.half_rows(session, halves, "score")
        keep = t["lick_side_instructed"][score_rows] == "left"
        score_rows, codes = score_rows[keep], codes[keep]
        if score_rows.size:
            _, loglik = inst.decode(session, score_rows)
            _, b.score = fp.ascending(inst.grid, loglik[:, cols].astype(np.float32))
        b.score_codes = codes
    return b
