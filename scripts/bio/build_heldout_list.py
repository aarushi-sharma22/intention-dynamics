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

No outcome field is read.

    uv run python scripts/bio/build_heldout_list.py [--v2 | --finkelstein]
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter

from intention.bio.data import lock


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write a held-out list and print its SHA-256.")
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--v2", action="store_true", help="write the v2 list, Chen 2021")
    which.add_argument("--finkelstein", action="store_true", help="the Finkelstein 2021 list")
    args = parser.parse_args(argv)
    datasets: tuple[str, ...]
    if args.finkelstein:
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
