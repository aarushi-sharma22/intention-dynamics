"""Chen 2021's k refit on the read half with the forward model's chain on 1,601 positions, a
described check under the ruling numbered D-522, item 3.

    uv run python scripts/bio/forward_chen_fine.py

The parts are D-443's, `forward_bars.part_of` on every Chen 2021 session, as
`forward_fit_data.fit_mouse` reads them: the read half's undisturbed trials along the session's
axis, with the trials that train the axis left out of the curve. No held-out, reserve or score-half
trial is opened, since the loaders lock them. The table is D-443's, `Table.build` at the layout's
bins with 8 steps of s above the usual top, and the fit is D-443's, 1,000 resamples over animals on
seed 0. The same fit on the chain's 201 positions runs first and has to give D-443's k as its
record holds it, or the script stops there. Then the table is built again on 1,601 positions, in
three workers, and the model's curve is drawn on the same chain. A refit k inside D-443's interval,
1.47 to 6.10 per second, is recorded as a confirmation of the grid. Outside it the check stops for
a correction before anything else runs. The record is `reports/bio/forward/chen_fine.json`.
"""

from __future__ import annotations

import json
import math
import sys
import time
from functools import partial
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dynamics_fit as d399
import forward_bars as mouse

from intention.bio import forward_fit as ff

NAME = "chen2021"
FINE = 1601
MORE_S = 8  # forward_lines.MORE_S["mouse"], the table D-443's fit used
SEED = 0  # forward_fit_data.SEED
D443 = (1.47, 6.10)
OUT = mouse.OUT / "chen_fine.json"


def summary(f: ff.Fit) -> dict[str, Any]:
    return {"k": f.k, "k_ci": list(f.k_ci), "s": f.s, "s_ci": list(f.s_ci), "v0": f.v0,
            "misfit": f.misfit, "half_return_s_derived": math.log(2) / f.k if f.k > 0 else None,
            "curve": f.curve.tolist(), "model": f.model.tolist()}  # fmt: skip


def main() -> int:
    t0 = time.time()
    held = mouse.read_layout()[NAME]
    with Pool(mouse.WORKERS) as pool:
        jobs = [(NAME, sid) for sid in d399.sessions(NAME)]
        got = [g for g in pool.map(mouse.part_of, jobs, chunksize=1) if g is not None]
    parts = [g[1] for g in got]
    assert len(parts) == len(held["sessions"])
    rec: dict[str, Any] = {"dataset": NAME, "sessions": len(parts),
                           "animals": len({p.animal for p in parts}), "bins": held["bins"],
                           "bin_s": held["bin_s"], "d443_interval": list(D443),
                           "seconds_parts": round(time.time() - t0, 1)}  # fmt: skip
    on_record = json.loads((mouse.OUT / "fit_data.json").read_text(encoding="utf-8"))[NAME]
    t1 = time.time()
    coarse = ff.fit(ff.Table.build(held["bins"], more=MORE_S), parts, held["bin_s"],
                    mouse.RESAMPLES, SEED)  # fmt: skip
    rec["chain_201"] = summary(coarse)
    rec["seconds_201"] = round(time.time() - t1, 1)
    rec["reproduces_d443"] = bool(math.isclose(coarse.k, on_record["k"], rel_tol=1e-9))
    if not rec["reproduces_d443"]:
        rec["stopped"] = "the fit on 201 positions does not give the k on record"
        OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
        return 1
    t2 = time.time()
    root_k, log_s, v = ff.Table.axes(more=MORE_S)
    row = partial(ff.table_row, log_s=log_s, v=v, bins=held["bins"], chain=FINE)
    with Pool(mouse.WORKERS) as pool:
        grid = np.stack(pool.map(row, [float(r) for r in root_k], chunksize=1))
    fine = ff.fit(ff.Table(held["bins"], root_k, log_s, v, grid, FINE), parts, held["bin_s"],
                  mouse.RESAMPLES, SEED)  # fmt: skip
    rec["chain_1601"] = summary(fine)
    rec["seconds_1601"] = round(time.time() - t2, 1)
    rec["within_d443"] = bool(D443[0] <= fine.k <= D443[1])
    rec["reading"] = ("a confirmation of the grid" if rec["within_d443"]
                      else "outside D-443's interval, stopped for a correction")  # fmt: skip
    OUT.write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        raise SystemExit(main())
    raise SystemExit(str(__doc__))
