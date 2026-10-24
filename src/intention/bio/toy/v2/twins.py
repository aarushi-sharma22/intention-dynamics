"""One toy twin per Chen session, built from the committed reports alone (#145, D-134).

A twin takes from its Chen session's row of the nuisance table (``reports/bio/nuisance_table.md``
and its run record) the median units recording a trial, the undisturbed trials R was read on, the
training trials, R, sigma and the light's onset, time at full power and ramp. From the audit's
record (``reports/bio/runs/chen_audit.json.gz``) it takes the task, the split of the session's
units between the hemispheres, and the silenced trials by site, left, right and both. The audit
counts silenced trials before the exclusion rules, so each site's count is scaled by the share of
the session's undisturbed trials those rules and the other steps of the nuisance table left in.
No processed file of Chen's is read.

Sigma is each twin's own Chen sigma (#145). A session whose multi-lag line has no positive slope
has no sigma, so it has no twin, as it would have no fit under D-123. Its name is kept with the
reason.
"""

from __future__ import annotations

import gzip
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from intention.bio.data.registry import REPO_ROOT

NUISANCE = REPO_ROOT / "reports" / "bio" / "runs" / "nuisance_table.json.gz"
AUDIT = REPO_ROOT / "reports" / "bio" / "runs" / "chen_audit.json.gz"
SITES = ("left", "right", "both")
AUDIT_SITES = {"left": "alm_left", "right": "alm_right", "both": "alm_both"}
STANDARD = "Standard task"
#: Chen's trial, the sample epoch and the 1.7 s delay, as the nuisance table cut it
#: (``intention.bio.fit.reading``), restated since the toy imports no real-data module.
CHEN_SAMPLE_S, CHEN_DELAY_S = 1.3, 1.7


@dataclass(frozen=True)
class Twin:
    """What a toy twin takes from its Chen session."""

    session: str
    task: str
    units: int  # the median units recording a trial, every toy cell recording every trial
    left_share: float  # the share of the session's units in the left hemisphere
    undisturbed: int
    silenced: dict[str, int]  # by site, after the exclusion rules' scaling
    R: float
    sigma: float
    onset_s: float  # from the delay's start
    full_s: float
    ramp_s: float
    training: int  # Chen's training trials, for comparison with the twin's own
    k_net: float  # Chen's undisturbed pull after blur, for comparison
    sample_s: float = CHEN_SAMPLE_S
    delay_s: float = CHEN_DELAY_S

    @property
    def standard(self) -> bool:
        return self.task == STANDARD


def _read(path: Path) -> dict[str, Any]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        out: dict[str, Any] = json.load(fh)
    return out


def load(nuisance: Path = NUISANCE, audit: Path = AUDIT) -> tuple[list[Twin], dict[str, str]]:
    """Every Chen session's twin, in the nuisance table's order, and the sessions without one
    with the reason."""
    rows = [r for r in _read(nuisance)["sessions"] if r["dataset"] == "chen2021"]
    by_session = {r["session"]: r for r in _read(audit)["sessions"]}
    twins: list[Twin] = []
    missing: dict[str, str] = {}
    for r in rows:
        sid = r["session"]
        if r.get("failure") and r["failure"] != "noise":
            missing[sid] = r["failure"]
            continue
        if r.get("sigma") is None:
            missing[sid] = "no sigma, the multi-lag slope is not positive (D-123)"
            continue
        a = by_session[sid]
        units = a["units"]
        removed = sum(v for k, v in r["removed"].items() if k != "silenced")
        kept = r["trials"] / (r["trials"] + removed)
        twins.append(
            Twin(
                session=sid,
                task=a["task"],
                units=round(r["units_recording"]),
                left_share=units["left"] / (units["left"] + units["right"]),
                undisturbed=int(r["trials"]),
                silenced={s: round(a["by_site"][AUDIT_SITES[s]]["trials"] * kept) for s in SITES},
                R=float(r["R"]),
                sigma=float(r["sigma"]),
                onset_s=float(r["onset"]),
                full_s=float(r["full"]),
                ramp_s=float(r["ramp"]),
                training=int(r["training"]),
                k_net=float(r["k_net"]),
            )
        )
    return twins, missing
