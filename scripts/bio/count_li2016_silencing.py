"""Count silenced trials in every CRCNS alm-3 session of Li 2016, before the loader (D-62).

Reads each ``data_structure_*.mat`` listed in data/manifest.json, after checking it against
its SHA-256. Site and epoch come from each file's own description of ``PhotostimulationType``
(T-L13). A trial counts as analysable silenced when it is performing (``GoodTrials`` 1) and
its code is positive. Negative codes are excluded by rule E6, and the CCX codes, from mice
with a cut corpus callosum, are counted apart. Writes
reports/data_cards/li2016_silencing_counts.md and prints its summary.

    uv run python scripts/bio/count_li2016_silencing.py
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import loadmat

from intention.bio.data.registry import (
    MANIFEST_PATH,
    RAW_ROOT,
    REPO_ROOT,
    load_manifest,
    require_verified,
)
from intention.bio.reports.datacard import markdown_table

FOLDER = "li2016/crcns/alm-3/data/data_structure_files/"
OUT = REPO_ROOT / "reports" / "data_cards" / "li2016_silencing_counts.md"
LINE = re.compile(r'^"(-?\d+)"--\s*(.*?);?$')
SITES = ("left", "right", "both", "ccx left", "ccx right", "ccx both")
EPOCHS = ("sample", "early delay", "middle delay")
THRESHOLDS = (10, 20, 40)


def parse_codes(descr: Any) -> dict[int, dict[str, str]]:
    """Code -> site group and epoch, from the lines of a ``PhotostimulationType`` description.

    Site is ``both`` for "Bilateral", ``right`` for "Right ALM" and ``left`` for "Left ALM",
    prefixed with ``ccx`` for the callosotomy codes. Code 0 and the "NaN and others" line
    are skipped.
    """
    codes: dict[int, dict[str, str]] = {}
    for raw in np.atleast_1d(descr):
        match = LINE.match(str(raw).strip())
        if match is None or int(match.group(1)) == 0:
            continue
        text = match.group(2)
        site = (
            "both" if "Bilateral" in text else "right" if "Right ALM" in text
            else "left" if "Left ALM" in text else "unmapped"
        )  # fmt: skip
        epoch = next((e for e in EPOCHS if e in text.lower()), "unmapped")
        codes[int(match.group(1))] = {
            "site": ("ccx " if text.startswith("CCX") else "") + site,
            "epoch": epoch,
        }
    return codes


def count_session(path: Path) -> dict[str, Any]:
    """The counts for one session file."""
    obj = loadmat(path, squeeze_me=True, struct_as_record=False, variable_names=["obj"])["obj"]
    props = obj.trialPropertiesHash
    values = dict(zip(props.keyNames, props.value, strict=True))
    codes = parse_codes(dict(zip(props.keyNames, props.descr, strict=True))["PhotostimulationType"])
    code = np.asarray(values["PhotostimulationType"], dtype=float)
    performing = np.asarray(values["GoodTrials"], dtype=float) == 1
    known = np.array([np.isfinite(c) and (c == 0 or int(c) in codes) for c in code])
    row: dict[str, Any] = {
        "session": path.stem.removeprefix("data_structure_"),
        "trials": int(code.size),
        "performing": int(performing.sum()),
        "positive": int((code > 0).sum()),
        "negative": int((code < 0).sum()),
        "other": int((~known).sum()),
        "all": Counter(),
        "analysable": Counter(),
        "epochs": Counter(),
    }
    for c, ok in zip(code, performing, strict=True):
        if not np.isfinite(c) or c <= 0 or int(c) not in codes:
            continue
        info = codes[int(c)]
        row["all"][info["site"]] += 1
        row["epochs"][info["epoch"]] += 1
        if ok:
            row["analysable"][info["site"]] += 1
    return row


def both_sides(row: dict[str, Any], n: int) -> bool:
    one = max(row["analysable"]["left"], row["analysable"]["right"])
    return bool(one >= n and row["analysable"]["both"] >= n)


def report(rows: list[dict[str, Any]]) -> str:
    per_session = [
        [
            r["session"], r["trials"], r["performing"], r["positive"], r["negative"], r["other"],
            *[f"{r['all'][s]} / {r['analysable'][s]}" for s in SITES],
            *[r["epochs"][e] for e in EPOCHS],
        ]
        for r in rows
    ]  # fmt: skip
    summary = [
        [
            f"at least {n}",
            *[sum(r["analysable"][s] >= n for r in rows) for s in SITES],
            sum(both_sides(r, n) for r in rows),
            sum(
                r["analysable"]["left"] >= n
                and r["analysable"]["right"] >= n
                and r["analysable"]["both"] >= n
                for r in rows
            ),
        ]
        for n in THRESHOLDS
    ]
    return "\n".join(
        [
            "# Li 2016: silenced trials per CRCNS session",
            "",
            f"Built by `scripts/bio/count_li2016_silencing.py` from the {len(rows)} session files "
            f"under `data/raw/{FOLDER}`, each checked against `data/manifest.json`. Site and epoch "
            "come from each file's description of `PhotostimulationType` (T-L13). Positive codes "
            "are the silenced trials the authors mark for analysis. Negative codes are excluded "
            'by rule E6 (D-62). "Other" counts codes outside the description, which it says to '
            "discard. A silenced trial is analysable when its code is positive and the mouse is "
            "performing (`GoodTrials` 1, rule E5). CCX codes come from mice with a cut corpus "
            "callosum and are shown apart.",
            "",
            "## Sessions by analysable silenced trials",
            "",
            '"One-sided and bilateral" counts sessions where left or right silencing and bilateral '
            "silencing both reach the threshold.",
            "",
            markdown_table(
                ["threshold", *SITES, "one-sided and bilateral", "left, right and bilateral"],
                summary,
            ),
            "",
            "## Per session",
            "",
            "Site columns give all positive-coded trials / the analysable ones. Epoch columns "
            "count positive-coded trials.",
            "",
            markdown_table(
                [
                    "session",
                    "trials",
                    "performing",
                    "positive",
                    "negative",
                    "other",
                    *SITES,
                    *EPOCHS,
                ],
                per_session,
            ),
            "",
        ]
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--raw-root", type=Path, default=RAW_ROOT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    files = sorted(
        p
        for p in load_manifest(args.manifest).dataset_files("li2016")
        if p.startswith(FOLDER) and p.endswith(".mat")
    )
    if not files:
        print(f"no session files under {FOLDER} in the manifest")
        return 1
    require_verified(files, manifest_path=args.manifest, raw_root=args.raw_root)
    rows = [count_session(args.raw_root / p) for p in files]
    text = report(rows)
    args.out.write_text(text, encoding="utf-8")
    summary = text.split("## Per session")[0]
    print(summary.split("## Sessions by analysable silenced trials")[1].strip())
    print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
