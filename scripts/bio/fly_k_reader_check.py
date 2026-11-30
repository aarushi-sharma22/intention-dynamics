"""The reader check of the registered measurement of K (`prereg/bio_fly_k_measurement.md`):
whether a Python reader of MATLAB class objects reads a behaviour file exactly, on bump shifting's
session 20160330b, read in D-273's step 4, before any behaviour-session file is opened.

The behaviour files are MATLAB class objects, `sExperimentData`, which scipy returns as opaque. The
reader under test is `mat-io` 1.0.2 (BSD-3-Clause), installed from its wheel with the SHA-256 the
protocol names, and run in an environment with no network access, the macOS sandbox denying it. It
passes only if every channel of the behaviour file matches the session's compact file's
`behavior_original`, read by scipy, sample for sample over all 40 trials, each trial found in the
behaviour file by its first sample's time.

    sandbox-exec -p '(version 1)(allow default)(deny network*)' ENV/bin/python -I \
        scripts/bio/fly_k_reader_check.py BEHAVIOUR_MAT COMPACT_ZIP OUT_JSON

Writes the record named, `reports/bio/fly_k_measurement/reader_check.json` as committed.
"""

from __future__ import annotations

import hashlib
import io
import json
import socket
import sys
import zipfile
from importlib import metadata
from pathlib import Path

import numpy as np
import scipy.io as sio
from matio import load_from_mat  # type: ignore[import-not-found]  # the pinned reader's own env

MEMBER = "04. powerbox bump shifting/bump_v1_ss96x3_20160330b_142409_compact.mat"
CHANNELS = ("time", "pattern_ind", "Xpos", "Ypos", "LWB", "RWB", "L_R", "Freq", "Puff")


def network_blocked() -> bool:
    try:
        socket.create_connection(("pypi.org", 443), timeout=5).close()
    except OSError:
        return True
    return False


def main(argv: list[str]) -> int:
    beh_path, zip_path, out = Path(argv[1]), Path(argv[2]), Path(argv[3])
    blocked = network_blocked()
    obj = load_from_mat(str(beh_path))["exp_data"]
    props = obj.properties
    names = [str(np.asarray(n).ravel()[0]) for n in np.asarray(props["channel_names"]).ravel()]
    data = np.asarray(props["data"], dtype=float)
    if data.shape[0] != len(names):
        data = data.T
    row = {n: data[i] for i, n in enumerate(names)}
    r = sio.loadmat(
        io.BytesIO(zipfile.ZipFile(zip_path).read(MEMBER)),
        squeeze_me=True,
        struct_as_record=False,
    )["result"]
    trials = np.atleast_1d(r.trials)
    per_channel = {c: {"samples": 0, "equal": 0, "max_abs_diff": 0.0} for c in CHANNELS}
    found = 0
    for t in trials:
        b = t.behavior_original
        tt = np.asarray(b.time, dtype=float)
        hits = np.flatnonzero(row["time"] == tt[0])
        if hits.size != 1:
            continue
        s = int(hits[0])
        seg = slice(s, s + tt.size)
        if row["time"][seg].size != tt.size:
            continue
        found += 1
        for c in CHANNELS:
            a = np.asarray(getattr(b, c), dtype=float)
            v = row[c][seg]
            d = np.abs(a - v)
            per_channel[c]["samples"] += int(a.size)
            per_channel[c]["equal"] += int(np.sum(a == v))
            per_channel[c]["max_abs_diff"] = max(per_channel[c]["max_abs_diff"], float(d.max()))
    passes = (
        found == trials.size
        and all(c in row for c in CHANNELS)
        and all(v["equal"] == v["samples"] > 0 for v in per_channel.values())
    )
    record = {
        "session": "20160330b",
        "behaviour_file": beh_path.name,
        "compact_file": f"{zip_path.name}: {MEMBER}",
        "reader": {
            "package": "mat-io",
            "version": metadata.version("mat-io"),
            "licence": "BSD-3-Clause",
            "wheel": "mat_io-1.0.2-cp311-cp311-macosx_11_0_arm64.whl",
            "with": {p: metadata.version(p) for p in ("scipy", "numpy", "pandas", "h5py")},
            "python": sys.version.split()[0],
        },
        "network_blocked_at_read": blocked,
        "class": f"{obj.classname} ({obj.type_system})",
        "channels_in_behaviour_file": names,
        "trials": int(trials.size),
        "trials_found_by_time": found,
        "per_channel": per_channel,
        "passes": bool(passes and blocked),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=1))
    # the file's hash goes in the protocol beside its pragma, a JSON record carrying none
    print("behaviour file SHA-256", hashlib.sha256(beh_path.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
