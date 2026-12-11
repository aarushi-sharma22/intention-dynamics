"""The fly prediction's run on the 11 unseen flies, in two stages, each only on Aarushi's "score"
(`prereg/bio_fly_prediction.md`).

fit: each listed session's file is loaded whole, which reads its lit trials' frames into memory
with the dark trial's (D-326's disclosure). The dark trial is chosen by its duration and its light
flag, both counted at admission, and only its volumes are computed on: the floor, the phase, the
heading, the two instrument checks and the flying shares. Per fly, `fly_prediction.fit_fly`. The
record is reports/bio/fly_prediction/fit.json.gz, and its SHA-256 is written to freeze.txt for the
commit that freezes it.

score: refused unless freeze.txt is committed and matches the fit record. Each lit trial is read
with the frozen floor and gain, a trial with the bar shown after the light's onset is left out and
counted, and the quantity at the wait D-362 chose (`fly_prediction.CHOSEN_WAIT_S`, `CHOSEN_READ_S`),
a trial admitted under D-369's rule at the share D-370 accepted (`fly_prediction.FALL_SHARE`: the
fluorescence at the pre-push place in the landing window below 0.7 of its pre-light level),
the scores and both versions of the test (D-363) follow, with no flight screen as the landscape
row was fitted and, beside, the flying trials only by D-273's screen (D-359).

    python -I scripts/bio/fly_prediction_run.py fit|score KIM2017_DIR
"""

from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import sys
import time
import warnings
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_prediction as fp

REPO = fp.REPO
LIST = REPO / "prereg" / "bio_split_prediction.tsv"
INVENTORY = REPO / "reports" / "bio" / "kim2017_scout" / "inventory.json"
FIT = fp.OUT / "fit.json.gz"
SCORE = fp.OUT / "score.json.gz"
WINDOW = {
    "wait_s": fp.CHOSEN_WAIT_S,
    "read_from": fp.CHOSEN_READ_S[0],
    "read_to": fp.CHOSEN_READ_S[1],
}
# D-369's admission rule at D-370's share, chosen by the 40 arms (the protocol's choice section).
ADMISSION: dict[str, Any] = {"fall_share": fp.FALL_SHARE}


def listed() -> dict[str, list[str]]:
    """The prediction list's Kim 2017 sessions by fly."""
    out: dict[str, list[str]] = defaultdict(list)
    for line in LIST.read_text().splitlines()[1:]:
        c = line.split("\t")
        if c[1] == "kim2017":
            out[c[2]].append(c[3])
    return {k: sorted(v) for k, v in sorted(out.items())}


def member(z: zipfile.ZipFile, session: str) -> str:
    inv = {s["session"]: s for s in json.loads(INVENTORY.read_text())["sessions"]}
    f = inv[session]["file"]
    return next(
        n for n in z.namelist() if n.split("/")[-1] == f and not n.split("/")[-1].startswith("._")
    )


def write(path: Path, res: dict[str, Any]) -> None:
    fp.OUT.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )


def dark_of(sess: fp.Session, volumes: Any = fp.volumes_of) -> dict[str, Any]:
    """The fit stage's whole reading of one session: its dark trial and nothing else."""
    v = volumes(sess.records[sess.dark_index])
    floor = fp.dark_floor(v["img"], sess.name)
    phase, _ = fp.phase_of(v["img"], floor)
    return {
        "phase": phase,
        "head": v["head"],
        "dt": float(np.median(np.diff(v["t"]))),
        "floor": floor,
        "checks": fp.checks(v),
        "flying_d273": float(np.mean(v["flying_d273"])),
        "flying_authors": float(np.mean(v["flying_authors"])),
    }


def fit_stage(root: Path) -> dict[str, Any]:
    z = zipfile.ZipFile(root / fp.ZIP)
    flies: dict[str, Any] = {}
    for fly, sessions in listed().items():
        darks, per = [], {}
        for s in sessions:
            m = member(z, s)
            sess = fp.open_session(z, m, s)
            d = dark_of(sess)
            darks.append(d)
            per[s] = {k: d[k] for k in ("dt", "floor", "checks", "flying_d273", "flying_authors")}
            per[s] |= {
                "dark_index": sess.dark_index,
                "trials": len(sess.records),
                "sha256": hashlib.sha256(z.read(m)).hexdigest(),
            }
        dt = float(np.median([d["dt"] for d in darks]))
        flies[fly] = {"sessions": per} | fp.fit_fly(darks, dt)
        print(fly, {k: flies[fly][k] for k in ("g", "sigma", "R", "k")}, flush=True)
    ok = all(
        p["checks"]["no_bar"] and p["checks"]["closed_loop"]
        for f in flies.values()
        for p in f["sessions"].values()
    )
    return {
        "flies": flies,
        "checks_pass": ok,
        "disclosure": "each session file was loaded whole, its lit trials' frames in memory "
        "with the dark trial's, and only the dark trial's volumes were computed on",
    }


def score_stage(root: Path) -> dict[str, Any]:
    fit = json.loads(gzip.decompress(FIT.read_bytes()))
    if not fit["checks_pass"]:
        raise SystemExit("an instrument check failed at the fit stage, so nothing is scored")
    z = zipfile.ZipFile(root / fp.ZIP)
    per_fly, per_fly_flying, trials_out = [], [], {}
    for fly, sessions in listed().items():
        f = fit["flies"][fly]
        qs, qf, rows = [], [], []
        for s in sessions:
            sess = fp.open_session(z, member(z, s), s)
            floor = f["sessions"][s]["floor"]
            for i, t in fp.lit_trials(sess, FIT):
                v = fp.volumes_of(t)
                on, off = fp.light_window(t, v)
                bar_after = bool(v["bar"][v["t"] >= on].any())
                phase, _ = fp.phase_of(v["img"], floor)
                rc = fp.corrected(phase, v["head"], f["g"], float(v["head"][0]))
                q = fp.trial_quantity(rc, v["t"], on, off, **WINDOW, img=v["img"], **ADMISSION)
                span = (v["t"] >= on - fp.PRE_S) & (v["t"] < off + fp.CHOSEN_READ_S[1])
                flying = bool(v["flying_d273"][span].all())
                rows.append(
                    {
                        "session": s,
                        "trial": i + 1,
                        "powers": fp.powers(t),
                        "bar_after": bar_after,
                        "flying": flying,
                    }
                    | q
                )
                if not bar_after:
                    qs.append(q)
                    if flying:
                        qf.append(q)
        per_fly.append({"fly": fly} | fp.fly_scores(f, qs))
        per_fly_flying.append({"fly": fly} | fp.fly_scores(f, qf))
        trials_out[fly] = rows
    return {
        "screen": "none, as the landscape row was fitted",
        "per_fly": per_fly,
        "test": fp.test(per_fly),
        "beside_flying_only_d273": {"per_fly": per_fly_flying, "test": fp.test(per_fly_flying)},
        "trials": trials_out,
    }


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    stage, root = argv[1], Path(argv[2])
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
    t0 = time.time()
    if stage == "fit":
        res = fit_stage(root)
        res |= {"commit": commit, "tree_clean": not dirty, "seconds": round(time.time() - t0, 1)}
        write(FIT, res)
        fp.FREEZE.write_text(hashlib.sha256(FIT.read_bytes()).hexdigest() + "  fit.json.gz\n")
    elif stage == "score":
        res = score_stage(root)
        res |= {"commit": commit, "tree_clean": not dirty, "seconds": round(time.time() - t0, 1)}
        write(SCORE, res)
    else:
        raise SystemExit("fit or score")
    print("done in", res["seconds"], "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
