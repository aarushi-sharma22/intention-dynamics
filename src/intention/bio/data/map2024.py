"""Chen et al. 2024, the Mesoscale Activity Map, DANDI 000363, read by streaming (D-201, D-203).

Every file is opened remotely through ``stream.RangeFile`` and nothing of it is written to disk.
The version read is 0.230822.0128, the one the Cell paper cites, which holds no raw voltage.

The held-out lock is built first (D-203), from the trials tables and the light events alone.
``lock_trials`` reads each trial's id, start and instruction, the trials table's light power
column, the light events' times and site codes, and the optogenetics table that names each code's
sites. It never opens the outcome, early-lick or lick columns and reads no spike. A trial is
silenced when a light event falls in it, and its site is the code's: left, right or both ALM,
read from the signs of the code's medio-lateral locations, negative read as left (the scout's
reading, S2 of the scouting note).
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any

import h5py
import numpy as np
import numpy.typing as npt
import requests

from intention.bio.data.registry import RAW_ROOT
from intention.bio.data.stream import RangeFile

DATASET = "map2024"
DANDISET = "000363"
VERSION = "0.230822.0128"
API = "https://api.dandiarchive.org/api"
ASSETS_FILE = RAW_ROOT / DATASET / f"assets_{VERSION}.json"
#: The scouted session, SC026 of 7 August 2019, whose outcomes and ALM spikes the scout read, so
#: every trial of it goes to the fit half by rule (D-203).
FIT_ONLY = ("sub-455219_ses-20190807T134913",)
NO_SITE = "none"
LOCK_TRIAL_DTYPE = [
    ("trial_id", np.int64),
    ("lick_side_instructed", "<U7"),
    ("perturbation_site", "<U9"),
]


@dataclass(frozen=True)
class Asset:
    """One file of the dandiset version: its path, size, S3 address and DANDI's SHA-256."""

    path: str
    size: int
    url: str
    sha256: str

    @property
    def session_id(self) -> str:
        return session_id(self.path)


def session_id(path: str) -> str:
    """A file's session, its name up to the data kinds: ``sub-455219_ses-20190807T134913``."""
    return PurePosixPath(path).name.split("_behavior")[0].split("_ecephys")[0]


def _listing() -> list[dict[str, Any]]:
    """The version's asset listing with each asset's metadata, from DANDI's API."""
    out: list[dict[str, Any]] = []
    url: str | None = (
        f"{API}/dandisets/{DANDISET}/versions/{VERSION}/assets/?page_size=200&metadata=1"
    )
    http = requests.Session()
    while url:
        got = http.get(url, timeout=120)
        got.raise_for_status()
        page = got.json()
        out += page["results"]
        url = page["next"]
    return out


def assets(cache: Path = ASSETS_FILE) -> list[Asset]:
    """Every NWB file of the version, by path, from the cached listing or DANDI's API."""
    if cache.is_file():
        listing = json.loads(cache.read_text(encoding="utf-8"))
    else:
        listing = _listing()
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(listing, indent=1), encoding="utf-8")
    out = []
    for a in listing:
        meta = a["metadata"]
        s3 = [u for u in meta["contentUrl"] if "s3.amazonaws.com" in u]
        if not a["path"].endswith(".nwb") or not s3:
            continue
        out.append(Asset(a["path"], int(a["size"]), s3[0], meta["digest"]["dandi:sha2-256"]))
    return sorted(out, key=lambda x: x.path)


def _text(v: Any) -> str:
    return v.decode() if isinstance(v, bytes) else str(v)


def site_codes(f: h5py.File) -> dict[int, str]:
    """Each light code of the file -> its site, from the optogenetics table: ``alm_left``,
    ``alm_right`` or ``alm_both`` by the signs of the code's medio-lateral locations."""
    out = {}
    group = f.get("general/optogenetics")
    for key in group if group is not None else ():
        code = int(key.rsplit("_", 1)[-1])
        places = json.loads(_text(group[key]["location"][()]))
        if any(p.get("brain_area") != "ALM" for p in places):
            raise ValueError(f"light code {code} names a site outside ALM: {places}")
        signs = {float(p["ml_location"]) < 0 for p in places}
        out[code] = (
            "alm_both" if len(signs) == 2 else "alm_left" if signs == {True} else "alm_right"
        )
    return out


def lock_trials(f: h5py.File) -> tuple[npt.NDArray[Any], dict[str, Any]]:
    """The file's trials for the lock, each with its id, instructed side and site, ``none`` when
    no light falls in it, and what was read. No outcome, early-lick or lick column is opened."""
    trials = f["intervals/trials"]
    ids = trials["id"][()].astype(np.int64)
    start = trials["start_time"][()].astype(float)
    side = np.array([_text(v) for v in trials["trial_instruction"][()]])
    power_col = np.array([_text(v) for v in trials["photostim_power"][()]])
    site = np.full(ids.size, NO_SITE, dtype="<U9")
    events = f["acquisition/BehavioralEvents"]
    n_light = 0
    if "photostim_start_times" in events:
        light = events["photostim_start_times"]
        times = light["timestamps"][()].astype(float)
        codes = light["control"][()].astype(int)
        names = site_codes(f)
        at = np.searchsorted(start, times, side="right") - 1
        if np.unique(at).size != at.size or (at < 0).any():
            raise ValueError("a trial holds two light events, or one falls before the first trial")
        site[at] = [names[int(c)] for c in codes]
        n_light = int(times.size)
    agree = bool(np.array_equal(site != NO_SITE, power_col != "N/A"))
    if not agree:
        raise ValueError("the light events and the trials table's power column disagree")
    out = np.zeros(ids.size, dtype=LOCK_TRIAL_DTYPE)
    out["trial_id"], out["lick_side_instructed"], out["perturbation_site"] = ids, side, site
    meta = {
        "subject": _text(f["general/subject/description"][()]),
        "identifier": _text(f["identifier"][()]),
        "trials": int(ids.size),
        "light": n_light,
        "sites": {s: int((site == s).sum()) for s in sorted(set(site.tolist()))},
        "sides": {s: int((side == s).sum()) for s in sorted(set(side.tolist()))},
    }
    return out, meta


def open_asset(asset: Asset, block: int = 64 * 1024) -> tuple[RangeFile, h5py.File]:
    """A streamed file and h5py's view of it, read-only."""
    raw = RangeFile(asset.url, asset.size, block=block)
    return raw, h5py.File(raw, "r")


def lock_one(asset: Asset) -> dict[str, Any]:
    """One file streamed for the lock: its trials as plain lists, what was read and the
    transfer."""
    raw, f = open_asset(asset)
    try:
        trials, meta = lock_trials(f)
    finally:
        f.close()
    return {
        "path": asset.path,
        "session": asset.session_id,
        "trial_id": trials["trial_id"].tolist(),
        "side": trials["lick_side_instructed"].tolist(),
        "site": trials["perturbation_site"].tolist(),
        **meta,
        "requests": raw.requests,
        "bytes": raw.bytes,
    }


def as_trials(record: dict[str, Any]) -> npt.NDArray[Any]:
    """``lock_one``'s lists back as the structured array ``lock.split`` reads."""
    out = np.zeros(len(record["trial_id"]), dtype=LOCK_TRIAL_DTYPE)
    out["trial_id"] = record["trial_id"]
    out["lick_side_instructed"] = record["side"]
    out["perturbation_site"] = record["site"]
    return out


def sessions_of(records: list[dict[str, Any]]) -> Iterator[tuple[str, npt.NDArray[Any]]]:
    for r in sorted(records, key=lambda r: r["session"]):
        yield r["session"], as_trials(r)
