"""The held-out lock of the preregistration, section 5 (D-127).

The list file names every silenced trial of Inagaki 2019 and Li 2016, every trial whose
``perturbed`` field is true, with no exclusion rule applied, and the half of the seeded split
each trial belongs to. ``read_session`` in ``intention.bio.data.format`` checks the list
file's SHA-256 against the hash recorded in the preregistration on every read and returns
every listed trial's outcome fields as ``locked``. ``listed_outcomes`` is the one function
that returns real outcomes, those of a scoring protocol's declared trials in the score half
only, selected before any outcome field is decoded (D-326), and only
``intention.bio.score.heldout`` imports it, which a test checks by reading every module.

The v2 lock does the same for Chen 2021 (D-157, #157). Its list file names every silenced trial
of every Chen session, split by session, instructed side and site with v1's seeded rule and
rounding rule, and its hash is recorded in D-157 of docs/decisions.md.

The Finkelstein lock does the same for Finkelstein 2021 (D-188, `prereg/bio_phase1_finkelstein.md`
section 5). Its list file names every distractor trial of every ALM session, split by instructed
side and trial type with the same rules, every trial of S5 in the fit half by rule (D-172), and
its hash is recorded in D-188 of docs/decisions.md.

The v3 lock does the same for the Mesoscale Activity Map, DANDI 000363 (D-203). Its list file names
every trial of every session, silenced and undisturbed, split by session, instructed side and site
with the same rules, the undisturbed trials as their own site, every trial of the scouted session
in the fit half by rule, so that every score-half outcome is locked (D-200). It is built from the
streamed trials tables, and its hash is recorded in D-204 of docs/decisions.md.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Iterable, Iterator
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from intention.bio.data.registry import PROCESSED_ROOT as _PROCESSED_ROOT
from intention.bio.data.registry import REPO_ROOT

if TYPE_CHECKING:
    from intention.bio.data.format import Session

LIST_FILE = REPO_ROOT / "prereg" / "bio_phase1_heldout.tsv"
PREREG_FILE = REPO_ROOT / "prereg" / "bio_phase1.md"
PROCESSED_ROOT = _PROCESSED_ROOT
DATASETS = ("inagaki2019", "li2016")
COLUMNS = ("dataset", "session_id", "trial_id", "half")
OUTCOME_FIELDS = ("outcome", "lick_side_actual")
LOCKED = "locked"
_RECORDED = re.compile(r"^- SHA-256: `([0-9a-f]{64})`", re.MULTILINE)
#: The v2 lock: Chen's list, split by instructed side and site (D-157).
V2_LIST_FILE = REPO_ROOT / "prereg" / "bio_phase1_v2_heldout.tsv"
V2_DATASETS = ("chen2021",)
V2_CONDITION = "perturbation_site"
V2_RECORD_FILE = REPO_ROOT / "docs" / "decisions.md"
_V2_RECORDED = re.compile(r"^\| D-157 \|[^\n]*?SHA-256 is `([0-9a-f]{64})`", re.MULTILINE)
#: The Finkelstein lock: the distractor trials of the ALM sessions, split by instructed side and
#: trial type, S5's all in the fit half (D-172, D-188).
FINKELSTEIN_LIST_FILE = REPO_ROOT / "prereg" / "bio_phase1_finkelstein_heldout.tsv"
FINKELSTEIN_DATASETS = ("finkelstein2021",)
FINKELSTEIN_CONDITION = "perturbation_label_raw"
FINKELSTEIN_FIT_ONLY = ("sub-353936_ses-20170617",)  # S5, whose outcomes the scout read
FINKELSTEIN_RECORD_FILE = REPO_ROOT / "docs" / "decisions.md"
_FINKELSTEIN_RECORDED = re.compile(r"^\| D-188 \|[^\n]*?SHA-256 is `([0-9a-f]{64})`", re.MULTILINE)
_AREA = re.compile(r"Recorded area: ([^.]*)\.")
#: The v3 lock: every trial of every MAP session, split by instructed side and site (D-203).
MAP_LIST_FILE = REPO_ROOT / "prereg" / "bio_phase1_v3_map_heldout.tsv"
MAP_DATASETS = ("map2024",)
MAP_CONDITION = "perturbation_site"
MAP_RECORD_FILE = REPO_ROOT / "docs" / "decisions.md"
_MAP_RECORDED = re.compile(r"^\| D-204 \|[^\n]*?SHA-256 is `([0-9a-f]{64})`", re.MULTILINE)
#: Datasets blinded at load, whose processed files hold no listed trial's outcome (CH2, FK2), so
#: the score half's outcomes are read from the raw files.
BLINDED_AT_LOAD = ("chen2021", "finkelstein2021", "map2024")


class LockError(Exception):
    """The list file is missing or does not match the hash in the preregistration."""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def recorded_sha256() -> str | None:
    """The list file's hash as section 5 of the preregistration records it, or None."""
    found = _RECORDED.search(PREREG_FILE.read_text(encoding="utf-8"))
    return found.group(1) if found else None


def recorded_v2_sha256() -> str | None:
    """The v2 list file's hash as D-157 records it, or None."""
    found = _V2_RECORDED.search(V2_RECORD_FILE.read_text(encoding="utf-8"))
    return found.group(1) if found else None


def recorded_finkelstein_sha256() -> str | None:
    """The Finkelstein list file's hash as D-188 records it, or None."""
    found = _FINKELSTEIN_RECORDED.search(FINKELSTEIN_RECORD_FILE.read_text(encoding="utf-8"))
    return found.group(1) if found else None


def recorded_map_sha256() -> str | None:
    """The v3 MAP list file's hash as D-204 records it, or None."""
    found = _MAP_RECORDED.search(MAP_RECORD_FILE.read_text(encoding="utf-8"))
    return found.group(1) if found else None


def _checked_rows(dataset: str = "") -> list[tuple[str, str, int, str]]:
    """The rows of the list file that covers ``dataset``, v2's for Chen, Finkelstein's for
    Finkelstein, v3's for the MAP and v1's otherwise, after checking its hash against the hash
    recorded for it."""
    if dataset in MAP_DATASETS:
        list_file, record, recorded = MAP_LIST_FILE, MAP_RECORD_FILE, recorded_map_sha256()
    elif dataset in V2_DATASETS:
        list_file, record, recorded = V2_LIST_FILE, V2_RECORD_FILE, recorded_v2_sha256()
    elif dataset in FINKELSTEIN_DATASETS:
        list_file, record = FINKELSTEIN_LIST_FILE, FINKELSTEIN_RECORD_FILE
        recorded = recorded_finkelstein_sha256()
    else:
        list_file, record, recorded = LIST_FILE, PREREG_FILE, recorded_sha256()
    if not list_file.is_file():
        raise LockError(f"{list_file} is missing, so no session is returned")
    if sha256(list_file) != recorded:
        raise LockError(f"{list_file.name} does not match the hash in {record.name}")
    lines = list_file.read_text(encoding="utf-8").splitlines()
    if tuple(lines[0].split("\t")) != COLUMNS:
        raise LockError(f"{list_file.name}: the header must be {COLUMNS}")
    rows = []
    for line in lines[1:]:
        dataset, session_id, trial_id, half = line.split("\t")
        rows.append((dataset, session_id, int(trial_id), half))
    return rows


def listed(dataset: str, session_id: str) -> dict[int, str]:
    """Each listed trial of one session -> its half, ``fit`` or ``score``."""
    rows = _checked_rows(dataset)
    return {t: h for d, s, t, h in rows if d == dataset and s == session_id}


def mask(session: Session) -> Session:
    """The session with every listed trial's outcome fields replaced by ``locked``. The v3 MAP
    list names every trial, so there the score half's trials and every silenced trial are
    locked, and the fit half's undisturbed trials keep their outcomes (D-200, D-204)."""
    halves = listed(session.sidecar.dataset, session.sidecar.session_id)
    if not halves:
        return session
    trials = session.trials
    if session.sidecar.dataset in MAP_DATASETS:
        score = np.fromiter((t for t, h in halves.items() if h == "score"), dtype=np.int64)
        rows = np.isin(trials["trial_id"], score) | np.asarray(trials["perturbed"], dtype=bool)
    else:
        rows = np.isin(trials["trial_id"], np.fromiter(halves, dtype=np.int64))
    dtype = [
        (name, f"<U{max(trials.dtype[name].itemsize // 4, len(LOCKED))}")
        if name in OUTCOME_FIELDS
        else (name, trials.dtype[name])
        for name in trials.dtype.names or ()
    ]
    out = np.empty(trials.shape, dtype=dtype)
    for name in trials.dtype.names or ():
        out[name] = trials[name]
    for name in OUTCOME_FIELDS:
        out[name][rows] = LOCKED
    return replace(session, trials=out)


def listed_outcomes(
    dataset: str, session_id: str, declared: Iterable[int]
) -> dict[int, tuple[str, str]]:
    """The one function that returns real outcomes: for each trial of ``declared``, a scoring
    protocol's declared list for one session, its ``outcome`` and ``lick_side_actual``. The
    rows are selected by that list before any outcome field is decoded, and only those rows
    are decoded (D-326). Every declared trial must be in the session's score half, so no
    fit-half trial's outcome is returned. For a dataset blinded at load the outcomes come from
    its verified raw file, read at the declared rows alone. For the others the processed file
    loads its trials table as one array, and the outcome fields are read at the declared rows
    alone."""
    from intention.bio.data.format import _read_unmasked  # noqa: PLC0415

    halves = listed(dataset, session_id)
    rows = sorted({int(t) for t in declared})
    outside = [t for t in rows if halves.get(t) != "score"]
    if outside:
        raise LockError(
            f"{dataset}/{session_id}: {len(outside)} declared trials are not in the score half,"
            f" the first {outside[0]}"
        )
    if not rows:
        return {}
    session = _read_unmasked(PROCESSED_ROOT / dataset / f"{session_id}.npz")
    if dataset in MAP_DATASETS:
        from intention.bio.data import map2024  # noqa: PLC0415

        return map2024.unblinded_outcomes(session.sidecar.source_files[0].path, rows)
    if dataset in BLINDED_AT_LOAD:
        # both loaders import format, which imports this module
        from intention.bio.data import chen2021, finkelstein2021  # noqa: PLC0415

        source = session.sidecar.source_files[0].path
        if dataset in FINKELSTEIN_DATASETS:
            return finkelstein2021._unblinded_outcomes(source, rows)
        return chen2021._unblinded_outcomes(source, rows)
    trials = session.trials
    index = {int(t): k for k, t in enumerate(trials["trial_id"].tolist())}
    at = [index[t] for t in rows]
    outcome = trials["outcome"][at]
    actual = trials["lick_side_actual"][at]
    return {t: (str(o), str(a)) for t, o, a in zip(rows, outcome, actual, strict=True)}


def split(
    dataset: str, session_id: str, trials: np.ndarray, condition: str = "perturbation_label_raw"
) -> dict[int, str]:
    """The seeded split of one session's listed trials, ``trials`` being their rows of the
    trials table. Groups by instructed side and the ``condition`` column, the silencing
    condition in v1 and the site in v2, each permuted by one generator per session, the first
    half of each, rounded down, to ``fit``."""
    digest = hashlib.sha256(f"{dataset}/{session_id}".encode()).digest()
    rng = np.random.default_rng(int.from_bytes(digest[:8], "big"))
    groups: dict[tuple[str, str], list[int]] = {}
    for row in trials:
        key = (str(row["lick_side_instructed"]), str(row[condition]))
        groups.setdefault(key, []).append(int(row["trial_id"]))
    out = {}
    for key in sorted(groups):
        order = rng.permutation(np.array(sorted(groups[key]), dtype=np.int64))
        cut = order.size // 2
        out.update({int(t): "fit" for t in order[:cut]})
        out.update({int(t): "score" for t in order[cut:]})
    return out


def rows_of(
    sessions: Iterable[Session], condition: str = "perturbation_label_raw"
) -> Iterator[tuple[str, str, int, str]]:
    """The list file's rows for these sessions: every trial whose ``perturbed`` is true."""
    for session in sessions:
        dataset, session_id = session.sidecar.dataset, session.sidecar.session_id
        silenced = session.trials[np.asarray(session.trials["perturbed"], dtype=bool)]
        for trial, half in split(dataset, session_id, silenced, condition).items():
            yield dataset, session_id, trial, half


def in_alm(session: Session) -> bool:
    """Whether the session's units lie in ALM, as its sidecar's notes name the area (FK10)."""
    found = _AREA.search(session.sidecar.notes)
    return bool(found and found.group(1).startswith("ALM"))


def finkelstein_rows_of(sessions: Iterable[Session]) -> Iterator[tuple[str, str, int, str]]:
    """The Finkelstein list file's rows: every trial whose ``perturbed`` is true in every ALM
    session, split by instructed side and trial type, every trial of S5 in the fit half (D-172)."""
    for session in sessions:
        if not in_alm(session):
            continue
        for dataset, session_id, trial, half in rows_of([session], FINKELSTEIN_CONDITION):
            yield dataset, session_id, trial, "fit" if session_id in FINKELSTEIN_FIT_ONLY else half


def _sessions(datasets: Iterable[str], processed_root: Path) -> Iterator[Session]:
    from intention.bio.data.format import _read_unmasked  # noqa: PLC0415

    for dataset in datasets:
        for npz in sorted((processed_root / dataset).glob("*.npz")):
            yield _read_unmasked(npz)


def _write_rows(rows: Iterable[tuple[str, str, int, str]], target: Path) -> str:
    ordered = sorted(rows, key=lambda r: (r[0], r[1], r[2]))
    text = "\t".join(COLUMNS) + "\n" + "".join(f"{d}\t{s}\t{t}\t{h}\n" for d, s, t, h in ordered)
    target.write_text(text, encoding="utf-8")
    return sha256(target)


def _write(datasets: Iterable[str], condition: str, processed_root: Path, target: Path) -> str:
    return _write_rows(rows_of(_sessions(datasets, processed_root), condition), target)


def write_list(processed_root: Path = PROCESSED_ROOT, out: Path | None = None) -> str:
    """Write the list file from every processed session of both datasets and return its
    SHA-256. It reads no outcome field."""
    return _write(DATASETS, "perturbation_label_raw", processed_root, out or LIST_FILE)


def write_v2_list(processed_root: Path = PROCESSED_ROOT, out: Path | None = None) -> str:
    """Write the v2 list file from every processed Chen session, split by instructed side and
    site, and return its SHA-256. It reads no outcome field, and Chen's processed files hold
    none for a silenced trial (CH2)."""
    return _write(V2_DATASETS, V2_CONDITION, processed_root, out or V2_LIST_FILE)


def write_finkelstein_list(processed_root: Path = PROCESSED_ROOT, out: Path | None = None) -> str:
    """Write the Finkelstein list file from every processed ALM session and return its SHA-256.
    It reads no outcome field, and Finkelstein's processed files hold none for a listed trial
    (FK2)."""
    sessions = _sessions(FINKELSTEIN_DATASETS, processed_root)
    return _write_rows(finkelstein_rows_of(sessions), out or FINKELSTEIN_LIST_FILE)


def map_rows_of(
    sessions: Iterable[tuple[str, np.ndarray]],
) -> Iterator[tuple[str, str, int, str]]:
    """The v3 MAP list file's rows: every trial of every session, split by instructed side and
    site, the undisturbed trials as the site ``none``, every trial of the scouted session in the
    fit half (D-203). ``sessions`` gives each session's id and its trials as
    ``map2024.lock_trials`` reads them, with no outcome field."""
    from intention.bio.data import map2024  # noqa: PLC0415

    for session_id, trials in sessions:
        for trial, half in split(map2024.DATASET, session_id, trials, MAP_CONDITION).items():
            fit_only = session_id in map2024.FIT_ONLY
            yield map2024.DATASET, session_id, trial, "fit" if fit_only else half


def write_map_list(sessions: Iterable[tuple[str, np.ndarray]], out: Path | None = None) -> str:
    """Write the v3 MAP list file from the streamed trials tables and return its SHA-256."""
    return _write_rows(map_rows_of(sessions), out or MAP_LIST_FILE)
