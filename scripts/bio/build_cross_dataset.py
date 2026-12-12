"""Build reports/data_cards/cross_dataset.md: Inagaki 2019 and Li 2016 side by side.

Every number on the page comes from the processed sessions under data/processed/ or from
data/registry.yaml, computed here. The prose holds no numbers of its own. The page names
the decisions and trap entries behind each difference.

    uv run python scripts/bio/build_cross_dataset.py inagaki2019 li2016

The run names the datasets the page sets side by side, both, and refuses any other (D-389 item
1).
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import named_datasets as nd

from intention.bio.data import inagaki2019, li2016
from intention.bio.data.format import Session, read_session
from intention.bio.data.registry import PROCESSED_ROOT, REGISTRY_PATH, REPO_ROOT, load_registry
from intention.bio.reports.datacard import REGULAR, markdown_table, spanning

OUT = REPO_ROOT / "reports" / "data_cards" / "cross_dataset.md"
MODULES: dict[str, ModuleType] = {"inagaki2019": inagaki2019, "li2016": li2016}
#: The registry source each dataset's processed sessions come from, when not its main entry.
PROCESSED_FROM = {"li2016": "CRCNS alm-3"}


def _counts(counter: Counter[str], order: list[str] | None = None) -> str:
    keys = order or sorted(counter)
    return ", ".join(f"{k} {counter[k]:,}" for k in keys if counter[k]) or "none"


def summarise(name: str, sessions: list[Session]) -> dict[str, str]:
    """One column of the side-by-side table, as display text."""
    module = MODULES[name]
    units: Counter[str] = Counter()
    sides: Counter[str] = Counter()
    performing: Counter[str] = Counter()
    outcomes: Counter[str] = Counter()
    sites: Counter[str] = Counter()
    excluded: Counter[str] = Counter()
    opsins: Counter[str] = Counter()
    mice_by_opsin: dict[str, set[str]] = {}
    delays: set[float] = set()
    trials = silenced = inferred = derived = label_power = trace_power = spikes = 0
    span_median = []
    for s in sessions:
        t = s.trials
        trials += len(t)
        spikes += s.spike_time_s.size
        units.update(s.units["cell_type"].tolist())
        sides.update(s.units["hemisphere"].tolist())
        performing.update(t["performing"].tolist())
        outcomes.update(t["outcome"].tolist())
        hit = t["perturbed"]
        silenced += int(hit.sum())
        sites.update(t["perturbation_site"][hit].tolist())
        inferred += int(np.isfinite(t["perturbation_onset_s_inferred"][hit]).sum())
        derived += int(np.isfinite(t["perturbation_onset_s_derived"][hit]).sum())
        label_power += int(np.isfinite(t["perturbation_power"][hit]).sum())
        trace_power += int(np.isfinite(t["perturbation_power_derived"][hit]).sum())
        for rule, mask in module.analysis_exclusions(s).items():
            excluded[rule] += int(mask.sum())
        opsin = s.sidecar.opsin_status.split(" per ")[0]
        opsins[opsin] += 1
        mice_by_opsin.setdefault(opsin, set()).add(s.sidecar.subject_id)
        keep = np.isin(t["outcome"], REGULAR) & np.isfinite(t["delay_length_s"])
        delays |= {round(float(d), 2) for d in t["delay_length_s"][keep]}
        span_median.append(float(np.median(spanning(s))))
    entry: Any = load_registry(REGISTRY_PATH).datasets[name]
    if name in PROCESSED_FROM:
        entry = next(x for x in entry.additional_sources if x.name == PROCESSED_FROM[name])
    shown = sorted(delays)
    delay_text = (
        ", ".join(f"{d:g}" for d in shown) + " s"
        if len(shown) <= 8
        else f"{len(shown)} distinct values from {shown[0]:g} to {shown[-1]:g} s"
    )
    whole_counts = Counter(
        rule for s in sessions for rule, hit in module.session_exclusions(s).items() if hit
    )
    whole_text = (
        "<br>".join(
            f"{rule}, {whole_counts[rule]:,} sessions: {what}"
            for rule, (_, what) in module.SESSION_EXCLUSIONS.items()
        )
        or "none"
    )
    rules = "<br>".join(
        f"{rule}, {excluded[rule]:,} trials: {what}"
        for rule, (_, what) in module.ANALYSIS_EXCLUSIONS.items()
    )
    return {
        "source": f"{entry.citation} Licence {entry.licence}.",
        "sessions": f"{len(sessions):,}",
        "mice": f"{len({s.sidecar.subject_id for s in sessions}):,}",
        "units by cell type": _counts(units, ["pyramidal", "FS", "unclassified", "unknown"]),
        "units by hemisphere": _counts(sides, ["left", "right", "unknown"]),
        "spikes stored": f"{spikes:,}",
        "trials": f"{trials:,}",
        "performing flag": _counts(performing, ["yes", "no", "not_stored"]),
        "outcomes": _counts(
            outcomes, ["correct", "incorrect", "no_response", "early_lick", "unknown"]
        ),
        "delay lengths, correct and incorrect trials": delay_text,
        "silenced trials": f"{silenced:,}",
        "silenced trials by site": _counts(sites),
        "silencing window inferred from a label": f"{inferred:,} trials",
        "silencing window measured from a laser trace": f"{derived:,} trials",
        "power from the label": f"{label_power:,} trials",
        "power measured from the laser trace": f"{trace_power:,} trials",
        "sessions by opsin": _counts(opsins),
        "mice by opsin": ", ".join(f"{k} {len(v)}" for k, v in sorted(mice_by_opsin.items())),
        "analysis exclusions": rules,
        "sessions excluded whole": whole_text,
        "units recording a trial (units_recording), median over sessions of the median": (
            f"{float(np.median(span_median)):g}"
        ),
    }


TIME_BASES = {
    "inagaki2019": "Spike times and task timings are stored on each trial's own clock "
    "(loader decision D9, T-I12).",
    "li2016": "Spike times are stored from the session start and the loader subtracts each "
    "trial's start. Task timings are stored from the trial start (loader decisions C3, C8).",
}

INTRO = """\
# Cross-dataset page: Inagaki 2019 and Li 2016

Built by `scripts/bio/build_cross_dataset.py` from the processed sessions in
`data/processed/inagaki2019/` and `data/processed/li2016/` and from `data/registry.yaml`.
Every number below is computed from those files. Each dataset's data card gives the
detail: `reports/data_cards/inagaki2019.md` and `reports/data_cards/li2016.md`.

## Side by side
"""

METHODS = """\
## How each dataset silenced ALM, and where its files say so

The two datasets use different silencing methods (D-56).

Inagaki's session files name the stimulus in each trial-type label, such as
`Bstim_ALM_half_delay_03mW_dur1000_8spots`. They do not name the opsin, which comes from
the authors' SI tables, one genotype per mouse (D-49, T-I28). No laser trace is stored, so
the silencing window is inferred from the label by rule D-38 where the label allows it
(T-I04), and the power is read from the label's power token where the archive defines it
(D-42).

Li's CRCNS files give each trial a silencing code whose meaning, site, epoch, spots,
duration and ramp, is written out in the file (T-L13). The genotype comes from each
session's metadata (loader decision C9). The laser power is recorded on every trial, so
the silencing window and the peak power are measured from the trace by rule C6 (T-L14,
T-L20). In most Li sessions the light is modulated, and the Li card's section on the
light waveform counts the sessions of each kind.
"""

DIFFERENCES = """\
## What differs, and what it means for Phase 1b

- Silencing timing. Inagaki's window is inferred from the label and the paper (D-38),
  while Li's is measured (rule C6). Decision 6, which moment counts as light off, reads
  both, and Li's measured windows show how far a stated duration and the light differ.
- Silencing power. Inagaki's power comes from labels and is NaN where a token is
  undefined (D-42). Li's is the measured peak, which depends on the number of spots.
  By the amended rule "Silencing as a model input" (D-47, D-70), the input's strength is
  the measured peak where a laser trace exists, so for Li, and the power label where it
  does not, so for Inagaki. Inagaki's labels and Li's measured peaks are not comparable in
  milliwatts, because the two datasets silence ALM with different methods and opsins.
  For that reason the model's push units are relative to each system's own separation
  between options, and no milliwatt value is carried from one dataset to the other.
- Sites. Li holds left, right and bilateral silencing in the same sessions, which is its
  Phase 1 role (D-62). The table gives each dataset's silenced trials by site.
- Performing. Li's authors flag non-performing trials and E5 reads the flag (D-55,
  T-L21). Inagaki's files hold no such flag, and E1 excludes trials whose labels are empty.
- Cell types. Li's files classify units as pyramidal, FS or unclassified (T-L19).
  Inagaki's files state no cell type. The authors' Li coding direction uses pyramidal
  units only, which the reproduction step matches. Which types enter our own fits is
  decision 10 of the prereg shell, not yet fixed (D-69).
- Callosotomy. Some Li sessions come from mice with a cut corpus callosum, recorded in the
  metadata and in the CCX codes 10 to 12 (T-L24). They are out of Phase 1 scope, because
  Li's Phase 1 role is one-sided against two-sided silencing in an intact brain, and
  session rule S1 excludes them (D-68). No Inagaki session has one.
- Silencing without measured light. Li trials whose code says silenced but whose trace
  shows no light belong to neither the silenced nor the undisturbed set, and rule E7
  excludes them (D-67). Li trials whose trace ends before the light does have no measured
  light-off, which the model reads the store's position at, and rule E8 excludes them
  from the silenced set (D-80). Inagaki stores no trace, so neither question arises there.
"""


def build(processed: Path) -> str:
    columns = {}
    for name in MODULES:
        files = sorted((processed / name).glob("*.npz"))
        if not files:
            raise SystemExit(f"{processed / name} holds no processed sessions")
        columns[name] = summarise(name, [read_session(p) for p in files])
    rows = [[k, *(columns[n][k] for n in MODULES)] for k in columns["inagaki2019"]]
    rows.append(["time base", *(TIME_BASES[n] for n in MODULES)])
    table = markdown_table(["", "Inagaki 2019", "Li 2016"], rows)
    return "\n".join([INTRO, table, "", METHODS, DIFFERENCES])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("datasets", nargs="*", help="the datasets the page compares")
    ap.add_argument("--processed", type=Path, default=PROCESSED_ROOT)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    nd.check_all(args.datasets, tuple(MODULES), "the cross-dataset page")
    args.out.write_text(build(args.processed), encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
