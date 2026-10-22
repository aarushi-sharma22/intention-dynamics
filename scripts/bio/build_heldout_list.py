"""Write the held-out list of the preregistration, section 5, and print its SHA-256.

Every trial whose ``perturbed`` field is true, in every processed session of Inagaki 2019
and Li 2016, with no exclusion rule applied, and the half of the seeded split it belongs to.
No outcome field is read. The hash printed goes into section 5 of prereg/bio_phase1.md.

    uv run python scripts/bio/build_heldout_list.py
"""

from __future__ import annotations

import sys
from collections import Counter

from intention.bio.data import lock


def main() -> int:
    digest = lock.write_list()
    lines = lock.LIST_FILE.read_text(encoding="utf-8").splitlines()[1:]
    by_dataset = Counter(line.split("\t")[0] for line in lines)
    sessions = Counter(
        line.split("\t")[0] for line in {"\t".join(x.split("\t")[:2]) for x in lines}
    )
    halves = Counter(line.split("\t")[3] for line in lines)
    print(f"{lock.LIST_FILE}: {len(lines)} trials")
    for name in lock.DATASETS:
        print(f"  {name}: {by_dataset[name]} trials in {sessions[name]} sessions")
    print(f"  fit {halves['fit']}, score {halves['score']}")
    print(f"SHA-256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
