"""The v3 MAP lock (D-203): the split of every trial by side and site, the scouted session all in
the fit half, and the light sites read from the optogenetics table, on synthetic data."""

from __future__ import annotations

import json

import h5py
import numpy as np

from intention.bio.data import lock, map2024


def _trials(n: int) -> np.ndarray:
    out = np.zeros(n, dtype=map2024.LOCK_TRIAL_DTYPE)
    out["trial_id"] = np.arange(n)
    out["lick_side_instructed"] = np.where(np.arange(n) % 2 == 0, "left", "right")
    sites = np.array(["none", "none", "alm_left", "alm_right", "alm_both", "none"])
    out["perturbation_site"] = sites[np.arange(n) % sites.size]
    return out


def test_every_trial_is_listed_and_split_within_side_and_site() -> None:
    rows = list(lock.map_rows_of([("sub-1_ses-20190101T000000", _trials(120))]))
    assert len(rows) == 120
    halves: dict[tuple[str, str], list[str]] = {}
    trials = _trials(120)
    for (_, _, trial, half), row in zip(sorted(rows, key=lambda r: r[2]), trials, strict=True):
        assert trial == int(row["trial_id"])
        key = (str(row["lick_side_instructed"]), str(row["perturbation_site"]))
        halves.setdefault(key, []).append(half)
    for got in halves.values():
        assert got.count("fit") == len(got) // 2


def test_the_scouted_session_is_all_fit() -> None:
    rows = list(lock.map_rows_of([(map2024.FIT_ONLY[0], _trials(40))]))
    assert {r[3] for r in rows} == {"fit"}


def test_the_split_is_seeded_by_session() -> None:
    a = list(lock.map_rows_of([("sub-1_ses-20190101T000000", _trials(60))]))
    b = list(lock.map_rows_of([("sub-1_ses-20190101T000000", _trials(60))]))
    c = list(lock.map_rows_of([("sub-2_ses-20190101T000000", _trials(60))]))
    assert a == b
    by_trial = {r[2]: r[3] for r in a}
    assert by_trial != {r[2]: r[3] for r in c}


def test_site_codes_read_the_signs_of_the_locations() -> None:
    with h5py.File("sites.h5", "w", driver="core", backing_store=False) as f:
        for code, mls in ((4, [-1500.0]), (5, [1500.0]), (6, [-1500.0, 1500.0])):
            places = [{"brain_area": "ALM", "ml_location": ml} for ml in mls]
            f[f"general/optogenetics/OBIS470_{code}/location"] = json.dumps(places)
        assert map2024.site_codes(f) == {4: "alm_left", 5: "alm_right", 6: "alm_both"}


def test_session_id_drops_the_data_kinds() -> None:
    path = "sub-455219/sub-455219_ses-20190807T134913_behavior+ecephys+ogen.nwb"
    assert map2024.session_id(path) == map2024.FIT_ONLY[0]
