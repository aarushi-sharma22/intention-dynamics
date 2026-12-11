"""The run stage of the dark holding prediction (D-371, D-372): the fit on short lags, frozen and
hashed, then the test, on the 11 unseen flies' dark trials, and the dress rehearsal of the same
path on the positive-control flies' files.

    python scripts/bio/fly_dark_holding_run.py rehearse KIM2017_DIR
    python scripts/bio/fly_dark_holding_run.py fit ROOT --on-her-word score
    python scripts/bio/fly_dark_holding_run.py score ROOT --on-her-word score

The fit and score stages on ROOT open the 11 flies and run only with the token, which is given
only after her "score". The score stage refuses to run unless the freeze file holds the fit
record's SHA-256 and is committed. The rehearsal runs both stages, and the refusal, on the 10
visual-environment flies' files under reports/bio/fly_dark_holding/rehearsal/, touching nothing of
the 11. Each session file is loaded whole, so its lit trials' frames are in memory with the dark
trial's, and only the dark trial's volumes are computed on (D-326, D-331).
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
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fly_dark_holding as dh
import fly_dark_holding_controls as ctrl
import fly_prediction as fp
import fly_prediction_run as run

REPO = fp.REPO
TOKEN = ("--on-her-word", "score")
VE = "visual environments"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path: Path, res: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(
        gzip.compress((json.dumps(res, indent=1, default=float) + "\n").encode(), 9, mtime=0)
    )


def git_state() -> dict[str, Any]:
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
    return {"commit": commit, "tree_clean": not dirty}


def frozen_hash(freeze: Path) -> str:
    """The fit record's SHA-256 from the committed freeze file, refused when not committed."""
    rel = freeze.relative_to(REPO)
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
        raise PermissionError("no committed freeze file, so the test is not run")
    return freeze.read_text().split()[0]


def flies_of_the_11(root: Path) -> dict[str, dict[str, Any]]:
    """The 11 flies' dark trials by the fly prediction protocol's readers, and nothing else."""
    z = zipfile.ZipFile(root / fp.ZIP)
    out = {}
    for fly, sessions in run.listed().items():
        darks, per = [], {}
        for s in sessions:
            m = run.member(z, s)
            sess = fp.open_session(z, m, s)
            d = run.dark_of(sess)
            v = fp.volumes_of(sess.records[sess.dark_index])
            d = d | {"flying": np.asarray(v["flying_d273"], dtype=bool)}
            d["phase"], _, d["floor"] = dh.phase_of(v["img"], s)  # this protocol's read
            darks.append(d)
            per[s] = {
                k: d[k] for k in ("dt", "floor", "checks", "flying_d273", "flying_authors")
            } | {
                "dark_index": sess.dark_index,
                "trials": len(sess.records),
                "sha256": hashlib.sha256(z.read(m)).hexdigest(),
            }
        out[fly] = {
            "darks": darks,
            "dt": float(np.median([d["dt"] for d in darks])),
            "sessions": per,
        }
    return out


def flies_of_the_control(root: Path) -> dict[str, dict[str, Any]]:
    inv = json.loads((REPO / "reports/bio/kim2017_scout/inventory.json").read_text())
    z = zipfile.ZipFile(root / "01._visual_environments.zip")
    out = {}
    for s in sorted(x["session"] for x in inv["sessions"] if x["protocol"] == VE):
        r = ctrl.ve_fly(z, s)
        out[s] = {
            "darks": r["darks"],
            "dt": float(r["dt"]),
            "sessions": {s: {"loop_r": r["loop_r"]}},
        }
    return out


def trials_of(f: dict[str, Any]) -> list[dict[str, Any]]:
    """What the test module sees of a fly: each dark trial's phase, heading, flying volumes and
    volume time, and nothing else."""
    return [{k: d[k] for k in ("phase", "head", "flying", "dt")} for d in f["darks"]]


def fit_stage(flies: dict[str, dict[str, Any]], out: Path) -> dict[str, Any]:
    res: dict[str, Any] = {"flies": {}}
    shown = ("g", "sigma", "R", "sigma_engine", "R_engine", "unreadable", "flying")
    for name, f in flies.items():
        fit = dh.fit_short(trials_of(f), f["dt"])
        res["flies"][name] = {"sessions": f["sessions"]} | fit
        print(name, {k: round(fit[k], 3) for k in shown}, flush=True)
    res |= git_state() | {
        "k_held": dh.K_HELD,
        "design": dh.design(),
        "disclosure": "each session file loaded whole, only the dark trial's volumes computed on",
    }
    write(out / "fit.json.gz", res)
    (out / "freeze.txt").write_text(sha(out / "fit.json.gz") + "\n")
    print("fit written, freeze", (out / "freeze.txt").read_text().strip())
    return res


def score_stage(flies: dict[str, dict[str, Any]], out: Path) -> dict[str, Any]:
    frozen = frozen_hash(out / "freeze.txt")
    if sha(out / "fit.json.gz") != frozen:
        raise PermissionError("the fit record does not match the committed freeze")
    with gzip.open(out / "fit.json.gz") as fh:
        fit = json.load(fh)
    per = {}
    for name, f in flies.items():
        darks = trials_of(f)
        sc = dh.score_fly(darks, f["dt"], fit=fit["flies"][name])
        reads = [
            fp.corrected(dh.masked(d), d["head"], sc["fit"]["g"], float(d["head"][0]))
            for d in darks
        ]
        line = fp.line_fit(reads, f["dt"])  # D-365's own rule for the exploratory k
        own = fp.k_fit(reads, f["dt"], line["sigma"], line["R"])
        sc["own_k_exploratory"] = own["k"]
        per[name] = sc
        print(
            name,
            "D",
            None if "D" not in sc else round(sc["D"], 4),
            "blocks",
            sc["blocks"],
            "scored",
            sc["scored"],
            flush=True,
        )
    t = dh.test(per)
    res = {
        "test": t,
        "per_fly": per,
        "frozen_fit_sha256": frozen,
        "k_held": dh.K_HELD,
        "design": dh.design(),
    } | git_state()
    write(out / "score.json.gz", res)
    print(json.dumps(t, default=float))
    return res


def rehearse(root: Path) -> int:
    """Both stages end to end on the positive-control flies' files, the refusal first."""
    out = dh.OUT / "rehearsal"
    out.mkdir(parents=True, exist_ok=True)
    flies = flies_of_the_control(root)
    log: dict[str, Any] = {"files": len(flies)}
    for p in (out / "freeze.txt", out / "fit.json.gz", out / "score.json.gz"):
        p.unlink(missing_ok=True)
    try:
        score_stage(flies, out)
        log["refusal_without_freeze"] = "NOT refused"
    except (PermissionError, FileNotFoundError) as e:
        log["refusal_without_freeze"] = f"refused: {e}"
    fit_stage(flies, out)
    try:
        score_stage(flies, out)
        log["refusal_with_uncommitted_freeze"] = "NOT refused"
    except PermissionError as e:
        log["refusal_with_uncommitted_freeze"] = f"refused: {e}"
    log["note"] = "the score stage ran only after the freeze was committed, see score.json.gz"
    (out / "rehearsal_log.json").write_text(json.dumps(log, indent=1) + "\n")
    print(json.dumps(log, indent=1))
    return 0


def main(argv: list[str]) -> int:
    warnings.filterwarnings("ignore")
    stage, root = argv[1], Path(argv[2])
    t0 = time.time()
    if stage == "rehearse":
        return rehearse(root)
    if tuple(argv[3:5]) != TOKEN:
        raise PermissionError("the 11 flies are opened only on her word: pass --on-her-word score")
    flies = flies_of_the_11(root)
    if stage == "fit":
        fit_stage(flies, dh.OUT)
    elif stage == "score":
        score_stage(flies, dh.OUT)
    else:
        raise SystemExit(f"unknown stage {stage}")
    print("done in", round(time.time() - t0, 1), "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
