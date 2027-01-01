"""Write a held-out list and print its SHA-256.

Without ``--v2``, the list of the preregistration, section 5: every trial whose ``perturbed``
field is true, in every processed session of Inagaki 2019 and Li 2016, with no exclusion rule
applied, and the half of the seeded split it belongs to. The hash printed goes into section 5
of prereg/bio_phase1.md.

With ``--v2``, the v2 list: every silenced trial of every processed Chen 2021 session, split by
instructed side and site (#157). The hash printed goes into D-157 of docs/decisions.md.

With ``--finkelstein``, the Finkelstein list: every distractor trial of every processed ALM
session of Finkelstein 2021, split by instructed side and trial type, S5's all in the fit half
(D-172). The hash printed goes into D-188 of docs/decisions.md.

With ``--map``, the v3 list of the Mesoscale Activity Map, DANDI 000363 (D-203): every trial of
every session, silenced and undisturbed, split by instructed side and site, the scouted session
all in the fit half, built from the trials tables streamed three files at a time
(``intention.bio.data.map2024``). The per-file record, with each file's requests and bytes, goes
to reports/bio/map2024/lock_build.json.gz. With ``--probe N`` it streams N files spread over the
dandiset and prints their transfer, writing nothing. The hash printed goes into D-204.

No outcome field is read.

    uv run python scripts/bio/build_heldout_list.py --v1 | --v2 | --finkelstein | --map [--probe N]

A run names its list, and so its datasets, and none is chosen by default (D-389 item 1).
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from intention.bio.data import lock, map2024
from intention.bio.data.registry import REPO_ROOT

MAP_RECORD = REPO_ROOT / "reports" / "bio" / "map2024" / "lock_build.json.gz"


def stream_map(probe: int, jobs: int) -> int | None:
    """Stream the MAP's trials tables. With ``probe``, print the transfer of that many files and
    return 0. Otherwise write the per-file record and return None."""
    assets = map2024.assets()
    chosen = assets[:: max(1, len(assets) // probe)][:probe] if probe else assets
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        records = list(pool.map(map2024.lock_one, chosen))
    sent = sum(r["requests"] for r in records)
    got = sum(r["bytes"] for r in records)
    print(f"{len(records)} of {len(assets)} files: {sent} requests, {got:,} B")
    if probe:
        each = got / len(records)
        print(f"  {each:,.0f} B a file, about {each * len(assets):,.0f} B for all {len(assets)}")
        return 0
    MAP_RECORD.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(MAP_RECORD, "wt", encoding="utf-8") as fh:
        json.dump({"version": map2024.VERSION, "files": records}, fh)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write a held-out list and print its SHA-256.")
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--v1", action="store_true", help="the v1 list, Inagaki 2019 and Li 2016")
    which.add_argument("--v2", action="store_true", help="write the v2 list, Chen 2021")
    which.add_argument("--finkelstein", action="store_true", help="the Finkelstein 2021 list")
    which.add_argument("--map", action="store_true", help="the v3 list, DANDI 000363, streamed")
    parser.add_argument("--probe", type=int, default=0, help="with --map, files to probe only")
    parser.add_argument("--jobs", type=int, default=3, help="with --map, files streamed at once")
    args = parser.parse_args(argv)
    datasets: tuple[str, ...]
    if args.map:
        if stream_map(args.probe, args.jobs) is not None:
            return 0
        with gzip.open(MAP_RECORD, "rt", encoding="utf-8") as fh:
            records = json.load(fh)["files"]
        digest = lock.write_map_list(map2024.sessions_of(records))
        path, datasets = lock.MAP_LIST_FILE, lock.MAP_DATASETS
    elif args.finkelstein:
        digest = lock.write_finkelstein_list()
        path, datasets = lock.FINKELSTEIN_LIST_FILE, lock.FINKELSTEIN_DATASETS
    elif args.v2:
        digest, path, datasets = lock.write_v2_list(), lock.V2_LIST_FILE, lock.V2_DATASETS
    else:
        digest, path, datasets = lock.write_list(), lock.LIST_FILE, lock.DATASETS
    lines = path.read_text(encoding="utf-8").splitlines()[1:]
    by_dataset = Counter(line.split("\t")[0] for line in lines)
    sessions = Counter(
        line.split("\t")[0] for line in {"\t".join(x.split("\t")[:2]) for x in lines}
    )
    halves = Counter(line.split("\t")[3] for line in lines)
    print(f"{path}: {len(lines)} trials")
    for name in datasets:
        print(f"  {name}: {by_dataset[name]} trials in {sessions[name]} sessions")
    print(f"  fit {halves['fit']}, score {halves['score']}")
    print(f"SHA-256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
