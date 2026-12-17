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
import re
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, datetime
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


# --- ALM units and the spike pass's estimate (D-203) ----------------------------------------

#: ALM is motor cortex (D-203): a good unit, by the paper's classifier, on a probe whose
#: electrode group targets left or right ALM, whose atlas label is the secondary motor area.
ALM_PROBE = ("left ALM", "right ALM")
MOTOR = "Secondary motor area"
GOOD = "good"
EARLY_BEFORE_GO_S, LATE_BEFORE_GO_S = 1.2, 0.5  # light onset before the go cue, by protocol
PROTOCOL_TOLERANCE_S = 0.05


def alm_units(f: h5py.File) -> tuple[npt.NDArray[np.int64], npt.NDArray[np.int64]]:
    """The rows of the units table that are ALM by D-203, and the rows that are every good unit
    on an ALM probe, the section 10 sensitivity's set. No spike is read."""
    units = f["units"]
    target = {}
    groups = f["general/extracellular_ephys"]
    for name in groups:
        if name != "electrodes":
            place = json.loads(_text(groups[name].attrs["location"]))
            target[name] = str(place.get("brain_regions", ""))
    group = [target[f[r].name.split("/")[-1]] for r in units["electrode_group"][()]]
    good = np.array([_text(v) == GOOD for v in units["classification"][()]])
    motor = np.array([_text(v).startswith(MOTOR) for v in units["anno_name"][()]])
    probe = np.array([g in ALM_PROBE for g in group])
    return np.flatnonzero(good & probe & motor), np.flatnonzero(good & probe)


def protocol(f: h5py.File) -> tuple[str, float | None]:
    """The session's light protocol, ``early`` from the delay's start, ``late`` in its final
    0.5 s or ``none``, from the median time of light onset before the next go cue."""
    events = f["acquisition/BehavioralEvents"]
    if "photostim_start_times" not in events:
        return "none", None
    on = events["photostim_start_times/timestamps"][()].astype(float)
    if on.size == 0:
        return "none", None
    go = events["go_start_times/timestamps"][()].astype(float)
    nxt = np.searchsorted(go, on)
    lead = go[np.minimum(nxt, go.size - 1)] - on
    median = float(np.median(lead[nxt < go.size]))
    for name, value in (("early", EARLY_BEFORE_GO_S), ("late", LATE_BEFORE_GO_S)):
        if abs(median - value) <= PROTOCOL_TOLERANCE_S:
            return name, median
    return "other", median


def spike_estimate(asset: Asset, protocols: tuple[str, ...] = ("early",)) -> dict[str, Any]:
    """What reading the ALM units' spikes would transfer and store, from the spike index alone,
    for a session of one of ``protocols``, and the protocol alone for any other. The spike times
    are stored contiguous and uncompressed, 8 bytes each, so a unit's read is its spikes' bytes
    rounded out to the reader's blocks."""
    raw, f = open_asset(asset)
    try:
        kind, lead = protocol(f)
        if kind not in protocols:
            return {
                "path": asset.path,
                "session": asset.session_id,
                "protocol": kind,
                "light_before_go_s": lead,
                "metadata_bytes": raw.bytes,
                "metadata_requests": raw.requests,
            }
        alm, probe = alm_units(f)
        times = f["units/spike_times"]
        if times.chunks is not None or times.compression is not None or times.dtype != np.float64:
            raise ValueError(f"{asset.path}: spike times are not contiguous uncompressed float64")
        ends = f["units/spike_times_index"][()].astype(np.int64)
        starts = np.concatenate([[0], ends[:-1]])
        offset = int(times.id.get_offset())
        n_units = int(ends.size)
    finally:
        f.close()
    block = raw.block
    counts = ends - starts

    def blocks(rows: npt.NDArray[np.int64]) -> int:
        touched: set[int] = set()
        for r in rows.tolist():
            if counts[r]:
                first = (offset + 8 * starts[r]) // block
                last = (offset + 8 * ends[r] - 1) // block
                touched.update(range(first, last + 1))
        return len(touched) * block

    return {
        "path": asset.path,
        "session": asset.session_id,
        "protocol": kind,
        "light_before_go_s": lead,
        "units": n_units,
        "alm_units": int(alm.size),
        "probe_units": int(probe.size),
        "alm_spikes": int(counts[alm].sum()),
        "probe_spikes": int(counts[probe].sum()),
        "alm_read_bytes": blocks(alm),
        "probe_read_bytes": blocks(probe),
        "metadata_bytes": raw.bytes,
        "metadata_requests": raw.requests,
    }


# --- units outside ALM (D-449 to D-451) ------------------------------------------------------


def area_units(f: h5py.File, areas: dict[str, str]) -> tuple[npt.NDArray[Any], dict[str, int]]:
    """Each unit's area, empty when it is not a good unit in one of ``areas``, a map from atlas
    names, and the count of good units under each atlas name outside them. No spike is read."""
    units = f["units"]
    good = np.array([_text(v) == GOOD for v in units["classification"][()]])
    names = [_text(v) for v in units["anno_name"][()]]
    found = np.array([areas.get(n, "") if g else "" for n, g in zip(names, good, strict=True)])
    rest: dict[str, int] = {}
    for n, g, a in zip(names, good, found, strict=True):
        if g and not a:
            rest[n] = rest.get(n, 0) + 1
    return found, rest


def area_estimate(asset: Asset, areas: dict[str, str]) -> dict[str, Any]:
    """The good units in each area, and what reading their spikes would transfer, from the units
    table's labels and the spike index alone."""
    raw, f = open_asset(asset)
    try:
        found, rest = area_units(f, areas)
        alm, _ = alm_units(f)
        ends = f["units/spike_times_index"][()].astype(np.int64)
        offset = int(f["units/spike_times"].id.get_offset())
    finally:
        f.close()
    starts = np.concatenate([[0], ends[:-1]])
    touched: set[int] = set()
    for r in np.flatnonzero((found != "") & (ends > starts)).tolist():
        first = (offset + 8 * starts[r]) // raw.block
        touched.update(range(first, (offset + 8 * ends[r] - 1) // raw.block + 1))
    return {
        "session": asset.session_id,
        "areas": {a: int((found == a).sum()) for a in sorted(set(areas.values()))},
        "alm": int(alm.size),
        "elsewhere": rest,
        "spikes": int((ends - starts)[found != ""].sum()),
        "read_bytes": len(touched) * raw.block,
        "metadata_bytes": raw.bytes,
        "requests": raw.requests,
    }


def unit_counts(
    asset: Asset,
    chosen: Callable[[h5py.File], npt.NDArray[np.int64]],
    *,
    ids: npt.NDArray[np.int64],
    cut: npt.NDArray[np.float64],
    bins: int,
    bin_s: float,
) -> dict[str, Any]:
    """Streamed spike counts of the chosen units on the trials ``ids`` alone, in bins from ``cut``
    seconds after each trial's start, with each unit's first and last trial holding a spike. A
    unit's spikes are stored in one piece, so its slice is read whole. Spikes of any other trial
    count for that span only and are dropped. No outcome, early-lick or lick column is opened."""
    raw, f = open_asset(asset)
    try:
        rows = chosen(f)
        trial = f["intervals/trials/id"][()].astype(np.int64)
        start = f["intervals/trials/start_time"][()].astype(float)
        stop = f["intervals/trials/stop_time"][()].astype(float)
        ends = f["units/spike_times_index"][()].astype(np.int64)
        firsts = np.concatenate([[0], ends[:-1]])
        order = np.argsort(start, kind="stable")
        place = np.full(trial.size, -1, dtype=np.int64)
        where = {int(t): k for k, t in enumerate(trial.tolist())}
        place[[where[int(t)] for t in ids.tolist()]] = np.arange(ids.size)
        counts = np.zeros((rows.size, ids.size, bins), dtype=np.uint16)
        span = np.full((rows.size, 2), -1, dtype=np.int64)
        for k, r in enumerate(rows.tolist()):
            times = f["units/spike_times"][firsts[r] : ends[r]].astype(float)
            at = np.searchsorted(start[order], times, side="right") - 1
            owner = np.where(at >= 0, order[np.clip(at, 0, None)], -1)
            kept = (owner >= 0) & (times <= stop[np.clip(owner, 0, None)])
            owner, times = owner[kept], times[kept]
            if owner.size:
                span[k] = trial[owner].min(), trial[owner].max()
            mine = place[owner] >= 0
            row, t = place[owner[mine]], times[mine] - start[owner[mine]]
            b = np.floor((t - cut[row]) / bin_s + 1e-9).astype(np.int64)
            inside = (b >= 0) & (b < bins)
            np.add.at(counts[k], (row[inside], b[inside]), 1)
    finally:
        f.close()
    return {"rows": rows, "counts": counts, "span": span, "bytes": raw.bytes}


# --- the side camera's tracking, for the go-cue test (D-454) ---------------------------------

PARTS = ("jaw", "nose", "tongue")
#: The stored time of a trial's frame is the trial's start plus its number times this step.
FRAME_S = 0.0034
#: How far a trial's last frame may lie from its trial-end event.
FRAME_END_S = 0.010


def _series(part: str) -> str:
    return f"acquisition/BehavioralTimeSeries/Camera0_side_{part.capitalize()}Tracking"


def frame_blocks(
    times: npt.NDArray[np.float64],
    start: npt.NDArray[np.float64],
    end: npt.NDArray[np.float64],
) -> tuple[npt.NDArray[np.int64], npt.NDArray[np.int64]]:
    """Each trial's first frame and number of frames, -1 and 0 where its block does not begin at
    the trial's start or does not end at its trial-end event."""
    step = np.diff(times)
    first = np.concatenate([[0], np.flatnonzero(np.abs(step - FRAME_S) > 1e-5) + 1])
    size = np.diff(np.concatenate([first, [times.size]]))
    which = np.abs(times[first][:, None] - start[None, :]).argmin(axis=0)
    last = times[first[which]] + (size[which] - 1) * FRAME_S
    good = np.abs(times[first[which]] - start) < 1e-3
    good &= np.abs(last - end) < FRAME_END_S
    return np.where(good, first[which], -1), np.where(good, size[which], 0)


def tracked(
    asset: Asset,
    *,
    ids: npt.NDArray[np.int64],
    go: npt.NDArray[np.float64],
    spans: dict[str, tuple[float, float] | None],
    threads: int = 8,
) -> dict[str, Any]:
    """The frames of the trials ``ids`` alone, for each part of ``spans`` from and to these times
    about the go cue, or the whole trial for None. ``go`` is the cue in seconds from the trial's
    start. Each trial's frames are fetched by their own byte range, so no frame of another trial is
    transferred. Per part a list over trials of the first frame's time from the cue and the frames,
    x, y and likelihood, or None where the trial's frames are not to be trusted."""
    raw, f = open_asset(asset, block=1 << 20)
    try:
        trial = f["intervals/trials/id"][()].astype(np.int64)
        start = f["intervals/trials/start_time"][()].astype(float)
        ends = np.sort(_events(f, "trialend_start_times"))
        after = np.append(ends, np.inf)[np.searchsorted(ends, start)]
        first, size = frame_blocks(f[f"{_series('jaw')}/timestamps"][()], start, after)
        places = {}
        for part in spans:
            data = f[f"{_series(part)}/data"]
            named = f"('{part}_x', '{part}_y', '{part}_likelihood')"
            if named not in _text(f[_series(part)].attrs["description"]):
                raise ValueError(f"{asset.session_id}: the {part} columns are not {named}")
            if data.chunks is not None or data.dtype != np.dtype("<f8") or f.userblock_size:
                raise ValueError(f"{asset.session_id}: the {part} frames are not in one piece")
            places[part] = int(data.id.get_offset())
    finally:
        f.close()
    where = {int(t): k for k, t in enumerate(trial.tolist())}
    rows = [where[int(t)] for t in ids.tolist()]
    http = requests.Session()
    http.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=threads, max_retries=3))

    def fetch(job: tuple[str, int]) -> tuple[float, npt.NDArray[np.float64]] | None:
        part, k = job
        r, span = rows[k], spans[part]
        if first[r] < 0:
            return None
        lo, hi = 0, int(size[r])
        if span is not None:
            lo = max(lo, int(np.ceil((go[k] + span[0]) / FRAME_S - 1e-6)))
            hi = min(hi, int(np.floor((go[k] + span[1]) / FRAME_S + 1e-6)) + 1)
        a = places[part] + 24 * (int(first[r]) + lo)
        b = places[part] + 24 * (int(first[r]) + hi) - 1
        got = http.get(asset.url, headers={"Range": f"bytes={a}-{b}"}, timeout=120)
        if got.status_code != 206 or len(got.content) != b - a + 1:
            raise OSError(f"range request answered {got.status_code}")
        return lo * FRAME_S - float(go[k]), np.frombuffer(got.content, "<f8").reshape(-1, 3)

    jobs = [(part, k) for part in spans for k in range(len(rows))]
    with ThreadPoolExecutor(threads) as pool:
        got = list(pool.map(fetch, jobs))
    out: dict[str, Any] = {p: got[i * len(rows) : (i + 1) * len(rows)] for i, p in enumerate(spans)}
    frames = sum(g[1].nbytes for g in got if g is not None)
    return out | {"bytes": raw.bytes + frames, "untrusted": int((first[rows] < 0).sum())}


# --- the loader, blinded at load (D-203, D-200) ---------------------------------------------

LOADER_VERSION = "1"
OUTCOMES = {"hit": "correct", "miss": "incorrect", "ignore": "no_response"}
EARLY = "early"
DECISIONS = (
    "M1. Streamed from DANDI 000363 version 0.230822.0128 and not downloaded (D-201, D-203). The "
    "source file's SHA-256 is DANDI's digest, not checked here, since no whole file is read.",
    "M2. Blinded at load (D-203, D-200): every trial is in the v3 list, and the outcome and "
    "actual lick side are written locked on every score-half trial and every silenced trial. The "
    "outcome and early-lick columns are read at the fit half's undisturbed rows alone, and no "
    "lick event is read.",
    "M3. A trial's outcome is early_lick when its early-lick column reads early, and otherwise "
    "hit, miss and ignore read correct, incorrect and no_response. The actual lick side is the "
    "instructed side on a correct trial, the other side on an incorrect one, none on a trial "
    "with no response and unknown on an early lick.",
    "M4. Epoch times are the last sample start, delay start and go cue of each trial before its "
    "go cue, since an early lick replays the epoch, in seconds from the trial's start.",
    "M5. A trial is silenced when a light event falls in it, its onset, offset and power from the "
    "light's start and stop events, its site from the light code's medio-lateral signs.",
    "M6. The units are ALM by D-203: good by the paper's classifier, on a probe whose electrode "
    "group targets left or right ALM, with an atlas label in the secondary motor area. Spikes "
    "outside every trial are not stored.",
)
INFERRED_SOURCES: dict[str, str] = {
    name: "Not inferred. The file stores each light's start and stop events, so the timing is in "
    "perturbation_onset_s and perturbation_offset_s (M5)."
    for name in (
        "perturbation_onset_s_inferred",
        "perturbation_full_power_s_inferred",
        "perturbation_ramp_s_inferred",
        "modulation_hz_inferred",
    )
}
DERIVED_SOURCES: dict[str, str] = {
    name: "Not derived. The file stores no laser trace (M5)."
    for name in (
        "perturbation_onset_s_derived",
        "perturbation_full_power_s_derived",
        "perturbation_ramp_s_derived",
        "perturbation_power_derived",
        "light_rises_derived",
        "modulation_hz_derived",
    )
}


def _last_before(
    times: npt.NDArray[np.float64], start: npt.NDArray[np.float64], go: npt.NDArray[np.float64]
) -> npt.NDArray[np.float64]:
    """Per trial, the last of ``times`` in it at or before its go cue, in seconds from its start."""
    out = np.full(start.size, np.nan)
    row = np.searchsorted(start, times, side="right") - 1
    for t, r in zip(times.tolist(), row.tolist(), strict=True):
        if 0 <= r < start.size and t <= go[r] + 1e-9 and not t - start[r] < out[r]:
            out[r] = t - start[r]
    return out


def _events(f: h5py.File, name: str) -> npt.NDArray[np.float64]:
    events = f["acquisition/BehavioralEvents"]
    if name not in events:
        return np.zeros(0)
    out: npt.NDArray[np.float64] = events[f"{name}/timestamps"][()].astype(float)
    return out


@dataclass
class Trials:
    """One session's trials as the loader reads them, blinded by M2."""

    ids: npt.NDArray[np.int64]
    start: npt.NDArray[np.float64]
    stop: npt.NDArray[np.float64]
    side: npt.NDArray[np.str_]
    site: npt.NDArray[np.str_]
    score: npt.NDArray[np.bool_]
    outcome: npt.NDArray[np.str_]
    actual: npt.NDArray[np.str_]
    timing: dict[str, npt.NDArray[np.float64]]
    light: dict[str, npt.NDArray[np.float64]]
    label: npt.NDArray[np.str_]
    subject: str


def read_trials(f: h5py.File, halves: dict[int, str], locked: str) -> Trials:
    """The trials, their epochs, light and outcomes, an outcome read at the fit half's
    undisturbed rows alone (M2 to M5)."""
    lock_rows, meta = lock_trials(f)
    trials = f["intervals/trials"]
    ids = lock_rows["trial_id"]
    if set(ids.tolist()) != set(halves):
        raise ValueError("the trials and the v3 list disagree")
    start = trials["start_time"][()].astype(float)
    stop = trials["stop_time"][()].astype(float)
    side, site = lock_rows["lick_side_instructed"], lock_rows["perturbation_site"]
    score = np.array([halves[int(i)] == "score" for i in ids])
    outcome = np.full(ids.size, locked, dtype="<U12")
    actual = np.full(ids.size, locked, dtype="<U8")
    readable = np.flatnonzero((site == NO_SITE) & ~score).tolist()
    if readable:
        got = [_text(v) for v in trials["outcome"][readable]]
        early = [_text(v) for v in trials["early_lick"][readable]]
        for r, o, e in zip(readable, got, early, strict=True):
            outcome[r], actual[r] = _outcome(str(side[r]), o, e)
    go_abs = _events(f, "go_start_times")
    go_row = np.searchsorted(start, go_abs, side="right") - 1
    inside = (go_row >= 0) & (go_row < ids.size)
    go = np.full(ids.size, np.nan)
    go[go_row[inside]] = go_abs[inside]
    horizon = np.where(np.isfinite(go), go, stop)
    timing = {
        "t_sample_start": _last_before(_events(f, "sample_start_times"), start, horizon),
        "t_delay_start": _last_before(_events(f, "delay_start_times"), start, horizon),
        "t_go": go - start,
    }
    on, off = _events(f, "photostim_start_times"), _events(f, "photostim_stop_times")
    light = {k: np.full(ids.size, np.nan) for k in ("onset", "offset", "power")}
    label = np.full(ids.size, "", dtype="<U4")
    if on.size:
        stim = f["acquisition/BehavioralEvents/photostim_start_times"]
        row = np.searchsorted(start, on, side="right") - 1
        light["onset"][row] = on - start[row]
        light["offset"][row] = off - start[row]
        light["power"][row] = stim["data"][()].astype(float)
        label[row] = [str(int(c)) for c in stim["control"][()]]
    return Trials(
        ids, start, stop, side, site, score, outcome, actual, timing, light, label, meta["subject"]
    )


def _outcome(side: str, raw: str, early: str) -> tuple[str, str]:
    """A trial's outcome and actual lick side by M3."""
    if early == EARLY:
        return "early_lick", "unknown"
    got = OUTCOMES[raw]
    other = "right" if side == "left" else "left"
    return got, {"correct": side, "incorrect": other}.get(got, "none")


def read_alm(
    f: h5py.File, trials: Trials, session: str
) -> tuple[dict[str, list[Any]], tuple[npt.NDArray[Any], ...], int]:
    """The ALM units' columns, their spikes inside the trials as the format's three arrays, and
    the spikes dropped (M6). Each unit's spikes are read as its slice of the contiguous times."""
    alm, _ = alm_units(f)
    units = f["units"]
    groups = f["general/extracellular_ephys"]
    target = {
        n: str(json.loads(_text(groups[n].attrs["location"])).get("brain_regions", ""))
        for n in groups
        if n != "electrodes"
    }
    group_of = [f[r].name.split("/")[-1] for r in units["electrode_group"][()]]
    unit_ids = units["id"][()].astype(np.int64)
    ends = units["spike_times_index"][()].astype(np.int64)
    firsts = np.concatenate([[0], ends[:-1]])
    posy = units["unit_posy"][()].astype(float) if "unit_posy" in units else None
    electrode_ids = f["general/extracellular_ephys/electrodes/id"][()]
    elec = units["electrodes"][()]
    elec_first = np.concatenate([[0], units["electrodes_index"][()].astype(np.int64)[:-1]])
    order = np.argsort(trials.start, kind="stable")
    parts: list[tuple[npt.NDArray[Any], ...]] = []
    dropped = 0
    for k, r in enumerate(alm.tolist()):
        times = units["spike_times"][firsts[r] : ends[r]].astype(float)
        at = np.searchsorted(trials.start[order], times, side="right") - 1
        owner = np.where(at >= 0, order[np.clip(at, 0, None)], -1)
        kept = (owner >= 0) & (times <= trials.stop[np.clip(owner, 0, None)])
        dropped += int((~kept).sum())
        parts.append(
            (
                np.full(int(kept.sum()), k, dtype=np.int64),
                trials.ids[owner[kept]].astype(np.int64),
                (times[kept] - trials.start[owner[kept]]).astype(np.float64),
            )
        )
    spikes = tuple(
        np.concatenate([p[j] for p in parts]) if parts else np.zeros(0, dtype=dt)
        for j, dt in enumerate((np.int64, np.int64, np.float64))
    )
    cols: dict[str, list[Any]] = {
        "unit_id": [f"{session}_u{int(unit_ids[r]):04d}" for r in alm.tolist()],
        "channel": [int(electrode_ids[elec[elec_first[r]]]) for r in alm.tolist()],
        "depth_um": [float(posy[r]) if posy is not None else float("nan") for r in alm.tolist()],
        "hemisphere": [target[group_of[r]].split(" ")[0] for r in alm.tolist()],
        "quality": [GOOD] * alm.size,
        "cell_type": ["unknown"] * alm.size,
    }
    return cols, spikes, dropped


def trial_columns(
    trials: Trials, counts: npt.NDArray[np.int64], fields: tuple[str, ...], no_site: str
) -> tuple[dict[str, list[Any]], dict[str, list[Any]]]:
    """The trials table's columns and the NaN reasons, by M3 to M5."""
    cols: dict[str, list[Any]] = {name: [] for name in fields}
    why: dict[str, list[Any]] = {"trial_id": [], "field": [], "reason": []}

    def nan(trial: int, name: str, reason: str) -> float:
        why["trial_id"].append(trial)
        why["field"].append(name)
        why["reason"].append(reason)
        return float("nan")

    inferred, derived = list(INFERRED_SOURCES), list(DERIVED_SOURCES)
    for i, trial in enumerate(trials.ids.tolist()):
        side = str(trials.side[i])
        row: dict[str, Any] = {
            "trial_id": trial,
            "lick_side_instructed": side if side in ("left", "right") else "unknown",
            "lick_side_actual": str(trials.actual[i]),
            "outcome": str(trials.outcome[i]),
            "performing": "not_stored",
            "units_recording": int(counts[i]),
            "perturbation_label_raw": str(trials.label[i]),
        }
        for name, arr in trials.timing.items():
            row[name] = nan(trial, name, "not_stored") if np.isnan(arr[i]) else float(arr[i])
        if np.isnan(row["t_go"]) or np.isnan(row["t_delay_start"]):
            row["delay_length_s"] = nan(trial, "delay_length_s", "not_stored")
        else:
            row["delay_length_s"] = row["t_go"] - row["t_delay_start"]
        light = ("perturbation_onset_s", "perturbation_offset_s", "perturbation_power")
        if trials.site[i] == NO_SITE:
            row.update({n: nan(trial, n, "not_perturbed") for n in (*light, *inferred, *derived)})
            row.update(perturbed=False, perturbation_site=no_site)
        else:
            row.update(perturbed=True, perturbation_site=str(trials.site[i]))
            for name, key in zip(light, ("onset", "offset", "power"), strict=True):
                row[name] = float(trials.light[key][i])
            row.update({n: nan(trial, n, "stored_instead") for n in inferred[:3]})
            row[inferred[3]] = nan(trial, inferred[3], "protocol_not_described")
            row.update({n: nan(trial, n, "no_trace") for n in derived})
        for name in fields:
            cols[name].append(row[name])
    return cols, why


def load_session(asset: Asset, transfer: dict[str, int] | None = None) -> Any:
    """One session streamed and converted to the common format, blinded at load (M1 to M6), the
    stream's requests and bytes put in ``transfer`` when one is given."""
    from intention.bio.data import lock  # noqa: PLC0415  # lock imports this module lazily
    from intention.bio.data.format import (  # noqa: PLC0415
        NAN_REASON_FIELDS,
        NO_PERTURBATION,
        TRIAL_FIELDS,
        UNIT_FIELDS,
        Session,
        Sidecar,
        SourceFile,
        git_commit,
        table,
        units_recording,
    )
    from intention.bio.data.registry import REPO_ROOT  # noqa: PLC0415

    sid = asset.session_id
    halves = lock.listed(DATASET, sid)
    raw, f = open_asset(asset)
    try:
        trials = read_trials(f, halves, lock.LOCKED)
        unit_cols, spikes, dropped = read_alm(f, trials, sid)
        subject = f["general/subject"]
        genotype = _text(subject["genotype"][()]) if "genotype" in subject else ""
        kind, _ = protocol(f)
    finally:
        f.close()
    if transfer is not None:
        transfer.update(requests=raw.requests, bytes=raw.bytes)
    n_units = len(unit_cols["unit_id"])
    counts = units_recording(trials.ids, spikes[0], spikes[1], n_units)
    cols, why = trial_columns(trials, counts, tuple(TRIAL_FIELDS), NO_PERTURBATION)
    silenced = int((trials.site != NO_SITE).sum())
    left = sum(1 for h in unit_cols["hemisphere"] if h == "left")
    notes = (
        *DECISIONS,
        f"Light protocol: {kind}. Recorded area: ALM motor cortex, {n_units} units, {left} left "
        f"and {n_units - left} right.",
        f"{silenced} of {trials.ids.size} trials are silenced, and {int(trials.score.sum())} are "
        "in the score half.",
        f"{dropped} ALM spikes lie outside every trial and are not stored.",
        f"Streamed: {raw.requests} requests, {raw.bytes} bytes.",
    )
    day = sid.split("_ses-")[1][:8]
    sidecar = Sidecar(
        dataset=DATASET,
        session_id=sid,
        subject_id=trials.subject,
        session_date=f"{day[:4]}-{day[4:6]}-{day[6:]}",
        opsin_status=f"{genotype} (the NWB subject genotype)"
        if genotype
        else "not stored in the file, whose subject group holds no genotype (the data card gives "
        "the paper's line for each mouse)",
        surgery="not_stored",
        source_files=(SourceFile(path=asset.path, sha256=asset.sha256),),
        loader_version=LOADER_VERSION,
        git_commit=git_commit(REPO_ROOT),
        created_at=datetime.now(tz=UTC),
        notes=" ".join(notes),
        inferred_fields=INFERRED_SOURCES,
        derived_fields=DERIVED_SOURCES,
    )
    assert set(why) == set(NAN_REASON_FIELDS)
    return Session(
        units=table(UNIT_FIELDS, unit_cols),
        trials=table(TRIAL_FIELDS, cols),
        nan_reasons=table(NAN_REASON_FIELDS, why),
        spike_unit_index=spikes[0],
        spike_trial_id=spikes[1],
        spike_time_s=spikes[2],
        sidecar=sidecar,
    )


def unblinded_outcomes(path: str, score: list[int]) -> dict[int, tuple[str, str]]:
    """The score half's outcome and actual lick side of the trials ``score``, streamed from the
    file at ``path`` and read at those rows alone. Only ``lock.listed_outcomes`` calls this, at
    scoring (D-204)."""
    asset = next(a for a in assets() if a.path == path)
    _, f = open_asset(asset)
    try:
        trials = f["intervals/trials"]
        ids = trials["id"][()].astype(np.int64)
        row_of = {int(i): k for k, i in enumerate(ids.tolist())}
        rows = sorted(row_of[t] for t in score)
        side = [_text(v) for v in trials["trial_instruction"][rows]]
        outcome = [_text(v) for v in trials["outcome"][rows]]
        early = [_text(v) for v in trials["early_lick"][rows]]
    finally:
        f.close()
    return {
        int(ids[r]): _outcome(s, o, e)
        for r, s, o, e in zip(rows, side, outcome, early, strict=True)
    }


# --- the raw fields, for the data card (D-203) ----------------------------------------------

#: Columns read at the fit half's undisturbed rows alone, so that no locked trial's value is shown
#: (M2).
BLINDED_COLUMNS = ("intervals/trials/outcome", "intervals/trials/early_lick")
#: Datasets whose values are never read for the card: the lick times.
UNREAD = (
    "acquisition/BehavioralEvents/left_lick_times/timestamps",
    "acquisition/BehavioralEvents/right_lick_times/timestamps",
    "acquisition/BehavioralEvents/left_lick_times/data",
    "acquisition/BehavioralEvents/right_lick_times/data",
)
VARIABLE = (
    (re.compile(r"extracellular_ephys/(?!electrodes)[^/]+"), "extracellular_ephys/{group}"),
    (re.compile(r"devices/[^/]+"), "devices/{device}"),
    (re.compile(r"optogenetics/[^/]+"), "optogenetics/{site}"),
)


@dataclass(frozen=True)
class RawField:
    path: str  # the dataset's path in the file, with {group}, {device} or {site} for a name
    matlab_class: str  # the HDF5 type, kept under the card's field name for the dictionary
    files: int  # how many files contain the field
    size: str  # its shape in the example file
    example: str
    example_file: str
    values: str  # the distinct values over every file read, for scalars and text columns
    description: str  # the dataset's own description attribute, or its column's, or empty


def _field_path(name: str) -> str:
    for pattern, repl in VARIABLE:
        name = pattern.sub(repl, name)
    return name


def _type_of(node: h5py.Dataset) -> str:
    if node.dtype.kind == "O":
        return "reference" if h5py.check_dtype(ref=node.dtype) else "text"
    if node.dtype.kind == "S":
        return "text"
    return str(node.dtype)


def _shown(value: Any) -> str:
    text = _text(value) if not isinstance(value, float) else f"{value:g}"
    return text if len(text) <= 60 else text[:57] + "..."


def _read_for_card(node: h5py.Dataset, path: str, plain: list[int]) -> list[Any] | None:
    """The values the card may show: none for an unread dataset or a reference, a blinded column
    at the readable rows alone, and otherwise a scalar, a column's first value, or a text
    column."""
    if path in UNREAD or _type_of(node) == "reference" or node.ndim > 1:
        return None
    if path in BLINDED_COLUMNS:
        return [_text(v) for v in node[plain]] if plain else []
    if node.ndim == 0:
        return [node[()]]
    if _type_of(node) != "text":
        return [node[0]] if node.shape[0] else []
    return list(node[()])


def raw_fields(chosen: list[Asset], transfer: dict[str, int] | None = None) -> list[RawField]:
    """Every dataset of the chosen session files, outside the NWB schema copies, streamed, with
    its type, shape, description and an example from the first file holding it, and the
    distinct values of scalars and text columns, at most 6 shown. A locked trial's outcome or
    early lick is never read, nor any lick time (M2)."""
    from intention.bio.data import lock  # noqa: PLC0415

    first: dict[str, tuple[str, str, str, str, str]] = {}
    files: dict[str, int] = {}
    seen: dict[str, set[str] | None] = {}
    sent = got = 0
    for asset in chosen:
        halves = lock.listed(DATASET, asset.session_id)
        raw, f = open_asset(asset)
        try:
            ids = f["intervals/trials/id"][()].astype(np.int64)
            silenced = lock_trials(f)[0]["perturbation_site"] != NO_SITE
            plain = [
                k
                for k, (i, s) in enumerate(zip(ids.tolist(), silenced.tolist(), strict=True))
                if halves[i] == "fit" and not s
            ]
            found: dict[str, h5py.Dataset] = {}

            def visit(name: str, node: Any, found: dict[str, h5py.Dataset] = found) -> None:
                if isinstance(node, h5py.Dataset) and not name.startswith("specifications"):
                    found.setdefault(_field_path(name), node)

            f.visititems(visit)
            for path, node in found.items():
                files[path] = files.get(path, 0) + 1
                values = _read_for_card(node, path, plain)
                if path not in first:
                    if path in UNREAD:
                        example = "not shown, since a lick's time is among them (M2)"
                    elif values is None:
                        example = f"{_type_of(node)} of shape {node.shape}"
                    else:
                        example = _shown(values[0]) if values else "none read"
                    size = " x ".join(str(n) for n in node.shape) or "1"
                    about = _text(node.attrs.get("description", ""))
                    first[path] = (_type_of(node), size, example, asset.path, about)
                bucket = seen.setdefault(path, set())
                if bucket is None:
                    continue
                if values is None or (node.ndim and _type_of(node) != "text"):
                    seen[path] = None
                    continue
                bucket.update(_shown(v) for v in values)
                if len(bucket) > 6:
                    seen[path] = None if len(bucket) > 200 else bucket
        finally:
            f.close()
        sent, got = sent + raw.requests, got + raw.bytes
    if transfer is not None:
        transfer.update(requests=sent, bytes=got)
    out = []
    for path, (cls, size, example, where, about) in sorted(first.items()):
        bucket = seen.get(path)
        quoted = sorted(f'"{v}"' if "," in v else v for v in bucket or ())
        shown = (
            ""
            if bucket is None
            else (", ".join(quoted) if len(quoted) <= 6 else "more than 6 distinct values")
        )
        out.append(RawField(path, cls, files[path], size, example, where, shown, about))
    return out
