"""Gao et al. 2018, the ALM recordings in DANDI 000007 (D-436 item 3, D-437 item 5).

The trials table holds two outcome columns, ``response`` and ``lick_early``. ``response`` names the
outcome and the instructed side in one word, such as HitR, so reading the side decodes the outcome.
No function here opens either column (D-326). The split of the lit trials therefore uses the light
code alone, with the seeded rule and the rounding rule of Chen 2021 (D-157), where Chen's used the
instructed side as well.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt

from intention.bio.data import lock
from intention.bio.data.registry import RAW_ROOT, REPO_ROOT

DATASET = "gao2018"
LIST_FILE = REPO_ROOT / "prereg" / "bio_gao2018_heldout.tsv"
LIST_SHA256 = (
    "5a0266f50cb8ba5751ad265882cce0c634355d6c411f15d277848f42c0aa5c83"  # pragma: allowlist secret
)
OUTCOME_COLUMNS = ("response", "lick_early")
TIMES = ("start_time", "pole_in_time", "pole_out_time", "cue_time", "stop_time")
#: The light codes: the nucleus, the epoch and the kind, from the deposit's description.
CODES = {
    0: "none",
    1: "fastigial_on_sample",
    2: "fastigial_on_delay",
    3: "dentate_on_sample",
    4: "dentate_on_delay",
    5: "nuclei_off_delay_500ms",
    6: "nuclei_off_delay_1300ms",
}
NOT_READ = "not read"
TRIAL_DTYPE = np.dtype(
    [("trial_id", "i8"), ("lick_side_instructed", "U8"), ("perturbation_site", "U24")]
    + [(name, "f8") for name in TIMES]
)


def files(root: Path = RAW_ROOT) -> list[Path]:
    """The deposit's 54 files in name order."""
    return sorted((root / DATASET).glob("*/*.nwb"))


def trials(path: Path) -> npt.NDArray[Any]:
    """A file's trials: id, light code by name and the five times. The side is marked not read."""
    with h5py.File(path, "r") as f:
        table = f["intervals/trials"]
        ids = table["id"][()].astype(np.int64)
        out = np.zeros(ids.size, dtype=TRIAL_DTYPE)
        out["trial_id"], out["lick_side_instructed"] = ids, NOT_READ
        codes = [int(v) for v in table["photo_stim_id"].asstr()[()]]
        out["perturbation_site"] = [CODES[c] for c in codes]
        for name in TIMES:
            out[name] = table[name][()]
    return out


def rows_of(paths: list[Path]) -> Iterator[tuple[str, str, int, str]]:
    """The held-out list's rows: every lit trial of every file, split within session by code."""
    for path in paths:
        table = trials(path)
        lit = table[table["perturbation_site"] != CODES[0]]
        for trial, half in lock.split(DATASET, path.stem, lit, "perturbation_site").items():
            yield DATASET, path.stem, trial, half


def halves(list_file: Path = LIST_FILE) -> dict[tuple[str, int], str]:
    """The half of every lit trial, by session and trial, once the list matches its hash."""
    if not list_file.is_file() or lock.sha256(list_file) != LIST_SHA256:
        raise lock.LockError(f"{list_file.name} is missing or does not match its recorded hash")
    rows = [r.split("\t") for r in list_file.read_text(encoding="utf-8").splitlines()[1:]]
    return {(session, int(trial)): half for _, session, trial, half in rows}
