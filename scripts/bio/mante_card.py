"""Mante 2013: the deal by `prereg/mante2013_halves.json` as amended by
`prereg/mante2013_halves_amendment.json` (D-516), and the counts for the data card.

    uv run python scripts/bio/mante_card.py deal ZIP
    uv run python scripts/bio/mante_card.py structure ZIP

Every unit file is read whole by the MATLAB reader, and of every trial only its number, context and
two coherences are kept for the deal. A block's files are grouped by the trials they hold, the
longest group's trials are dealt, a shorter group found in it at one place takes the halves of the
trials it matches, and a group found nowhere in it is left out. After the deal, the read half's
choices and outcomes from the longest group's first file, and the units' types, are kept for the
card. Nothing of a held-out trial beyond the four fields of the deal is used, kept or written, and
no response is kept. The record is `reports/bio/mante2013/card.json`. The read half is in
`reports/bio/mante2013/read_half.json`: for each block its longest group's files and read trial
numbers, and for each group its files and where its trials start in the longest group's, none if
left out.

Choices against coherence are counted on the read half only. Coherences vary a little from day to
day (the paper's Fig. 1b), so each session's signed coherences are ranked within the session, and
the ranks are pooled across sessions, as the authors' `pfc_TDR_analysis.m` does with its levels.
"""

from __future__ import annotations

import io
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import scipy.io as sio

REPO = Path(__file__).resolve().parents[2]
HALVES = REPO / "prereg" / "mante2013_halves.json"
AMENDMENT = REPO / "prereg" / "mante2013_halves_amendment.json"
OUT = REPO / "reports" / "bio" / "mante2013"
SEED = 20270101
MONKEYS = ("ar", "fe")
NAME = re.compile(r"/(ar|fe)(\d{6})_(\d+)_([a-z])(\d+)_(.+)\.mat$")
DEAL_FIELDS = ("stim_trial", "context", "stim_dir", "stim_col")


def deal(n: int, m: int, s: int, c: int) -> npt.NDArray[np.bool_]:
    """The read mask of a cell's n trials, in their order of trial number."""
    order = np.random.default_rng([SEED, m, s, c]).permutation(n)
    read = np.zeros(n, dtype=bool)
    read[order[0::2]] = True
    return ~read if (n % 2 == 1 and c % 2 == 1) else read


def sessions(names: list[str]) -> dict[str, list[tuple[int, str]]]:
    """Each monkey's sessions in order of date and block, with their files."""
    found: dict[tuple[str, int, int], list[str]] = {}
    for n in names:
        hit = NAME.search(n)
        assert hit, n
        monkey, date, block = hit.group(1), int(hit.group(2)), int(hit.group(3))
        found.setdefault((monkey, date, block), []).append(n)
    out: dict[str, list[tuple[int, str]]] = {}
    for monkey in MONKEYS:
        keys = sorted(k for k in found if k[0] == monkey)
        out[monkey] = [(s, n) for s, k in enumerate(keys) for n in sorted(found[k])]
    return out


def session_key(name: str) -> str:
    hit = NAME.search(name)
    assert hit
    return f"{hit.group(1)}{hit.group(2)}_{hit.group(3)}"


def load(z: zipfile.ZipFile, name: str) -> Any:
    return sio.loadmat(io.BytesIO(z.read(name)), squeeze_me=True, struct_as_record=False)["unit"]


def fields(tv: Any, keys: tuple[str, ...]) -> dict[str, npt.NDArray[np.float64]]:
    return {k: np.atleast_1d(np.asarray(getattr(tv, k), dtype=float)) for k in keys}


def deal_session(trials: dict[int, tuple[float, float, float]], m: int, s: int) -> set[int]:
    """The read half's trial numbers of one session."""
    cells: dict[tuple[float, float, float], list[int]] = {}
    for t, key in trials.items():
        cells.setdefault(key, []).append(t)
    read: set[int] = set()
    for c, key in enumerate(sorted(cells)):
        tr = sorted(cells[key])
        read |= {t for t, r in zip(tr, deal(len(tr), m, s, c), strict=True) if r}
    return read


def ranks(values: npt.NDArray[np.float64]) -> npt.NDArray[np.int64]:
    """Signed coherence levels ranked within a session, minus for one side and plus for the other,
    0 for a coherence of 0."""
    out = np.zeros(values.size, dtype=np.int64)
    for sign in (-1, 1):
        levels = sorted({abs(v) for v in values if np.sign(v) == sign})
        for i, lv in enumerate(levels, 1):
            out[(np.sign(values) == sign) & (np.abs(values) == lv)] = sign * i
    return out


def sorted_fields(u: Any, keys: tuple[str, ...]) -> dict[str, npt.NDArray[np.float64]]:
    """A file's task variables in the order of its trial numbers, which must be single."""
    got = fields(u.task_variable, keys)
    if np.unique(got["stim_trial"]).size != got["stim_trial"].size:
        raise SystemExit("stop: a file does not keep its trial numbers singly")
    order = np.argsort(got["stim_trial"])
    return {k: v[order] for k, v in got.items()}


def groups_of(f: dict[str, dict[str, Any]], files: list[str]) -> list[list[str]]:
    """Files holding the same trials, in order of their names, each joining the first it matches."""
    groups: list[list[str]] = []
    for n in sorted(files):
        for g in groups:
            if together(f[g[0]], f[n]):
                g.append(n)
                break
        else:
            groups.append([n])
    return groups


def offsets(big: dict[str, Any], small: dict[str, Any]) -> list[int]:
    """Where a group's run of context, unsigned motion and colour coherence in trial order sits in a
    longer group's run."""

    def run(d: dict[str, Any]) -> npt.NDArray[np.float64]:
        return np.column_stack([d["context"], np.abs(d["stim_dir"]), d["stim_col"]])

    a, b = run(big), run(small)
    return [
        o for o in range(a.shape[0] - b.shape[0] + 1) if np.array_equal(a[o : o + b.shape[0]], b)
    ]


def deal_block(
    f: dict[str, dict[str, Any]], files: list[str], *, m: int, s: int
) -> tuple[dict[str, set[int]], list[str], list[str], set[int]]:
    """Each kept file's read trial numbers in its own numbering, the files left out, the longest
    group, and the longest group's read trial numbers."""
    groups = groups_of(f, files)
    longest = max(groups, key=lambda g: f[g[0]]["stim_trial"].size)  # first by name on a tie
    ref = f[longest[0]]
    rows = zip(ref["stim_trial"], ref["context"], ref["stim_dir"], ref["stim_col"], strict=True)
    trials = {int(t): (float(c), float(d), float(col)) for t, c, d, col in rows}
    read = deal_session(trials, m, s)
    out: dict[str, set[int]] = {}
    left: list[str] = []
    for g in groups:
        if g is longest:
            mine = set(read)
        else:
            hits = offsets(ref, f[g[0]])
            if len(hits) > 1:
                raise SystemExit(f"stop: a group of {session_key(g[0])} sits at several places")
            if not hits:
                left.extend(g)
                continue
            small = f[g[0]]["stim_trial"].astype(int)
            matched = ref["stim_trial"][hits[0] : hits[0] + small.size].astype(int)
            mine = {int(a) for a, b in zip(small, matched, strict=True) if int(b) in read}
        for n in g:
            out[n] = mine
    return out, left, longest, read


def placed(f: dict[str, dict[str, Any]], longest: list[str], g: list[str], left: list[str]) -> Any:
    """Where a group's trials start in the longest group's trials in trial order, or None when it
    is left out. Its k-th trial in its own order then takes the half of the longest's trial at that
    place plus k."""
    if g[0] in left:
        return None
    return 0 if g == longest else offsets(f[longest[0]], f[g[0]])[0]


def run_deal(zip_path: str) -> int:
    rule = json.loads(HALVES.read_text(encoding="utf-8"))
    amendment = json.loads(AMENDMENT.read_text(encoding="utf-8"))
    assert rule["seed"] == SEED and amendment["amends"] == str(HALVES.relative_to(REPO))
    z = zipfile.ZipFile(zip_path)
    names = sorted(i.filename for i in z.infolist()
                   if i.filename.startswith("PFC data/PFC data")
                   and i.filename.endswith(".mat"))  # fmt: skip
    plan = sessions(names)
    card: dict[str, Any] = {
        "rule": str(HALVES.relative_to(REPO)),
        "amendment": str(AMENDMENT.relative_to(REPO)),
        "monkeys": {},
    }
    read_out: dict[str, Any] = {}
    for m, monkey in enumerate(MONKEYS):
        by_s: dict[int, list[str]] = {}
        for s, n in plan[monkey]:
            by_s.setdefault(s, []).append(n)
        rows: list[dict[str, Any]] = []
        choice_rows: list[dict[str, Any]] = []
        for s, files in sorted(by_s.items()):
            f: dict[str, dict[str, Any]] = {}
            types: dict[str, str] = {}
            first_u: dict[str, Any] = {}
            for n in files:
                u = load(z, n)
                types[n] = str(u.unitInfo.type)
                f[n] = sorted_fields(u, DEAL_FIELDS)
                first_u[n] = u
            kept, left, longest, read = deal_block(f, files, m=m, s=s)
            read_out[session_key(files[0])] = {
                "read": sorted(read),
                "longest": [Path(n).name for n in longest],
                "groups": [
                    {"files": [Path(n).name for n in g], "offset": placed(f, longest, g, left)}
                    for g in groups_of(f, files)
                ],
            }
            # the read half's choices and outcomes, from the longest group's first file
            ref = f[longest[0]]
            tv = sorted_fields(first_u[longest[0]],
                               (*DEAL_FIELDS, "targ_dir", "targ_col", "correct"))  # fmt: skip
            first_u.clear()
            at = np.isin(ref["stim_trial"].astype(int), sorted(read))
            choice_rows.append({"context": ref["context"][at],
                                "dir_rank": ranks(ref["stim_dir"])[at],
                                "col_rank": ranks(ref["stim_col"])[at],
                                "targ_dir": tv["targ_dir"][at], "targ_col": tv["targ_col"][at],
                                "correct": tv["correct"][at]})  # fmt: skip
            groups = groups_of(f, files)
            group_rows = []
            for g in groups:
                status = ("longest" if g == longest else
                          "left out" if g[0] in left else "inside the longest")  # fmt: skip
                group_rows.append({"units": len(g), "status": status,
                                   "trials": int(f[g[0]]["stim_trial"].size),
                                   "read": len(kept.get(g[0], set()))})  # fmt: skip
            key = set(zip(ref["context"], ref["stim_dir"], ref["stim_col"], strict=True))
            rows.append({"session": session_key(files[0]), "units": len(files),
                         "units_kept": len(kept), "units_left_out": len(left),
                         "unit_types": dict(Counter(types[n] for n in kept)),
                         "trials": int(ref["stim_trial"].size), "read": len(read),
                         "held_out": int(ref["stim_trial"].size) - len(read), "cells": len(key),
                         "motion_coherences": sorted({float(x) for x in ref["stim_dir"]}),
                         "colour_coherences": sorted({float(x) for x in ref["stim_col"]}),
                         "read_correct": int(np.sum(tv["correct"][at] == 1)),
                         "groups": group_rows})  # fmt: skip
        card["monkeys"][monkey] = {
            "sessions": rows,
            "units_kept": sum(r["units_kept"] for r in rows),
            "units_left_out": sum(r["units_left_out"] for r in rows),
            "trials": sum(r["trials"] for r in rows),
            "read": sum(r["read"] for r in rows),
            "held_out": sum(r["held_out"] for r in rows),
            "choices_read_half": choices(choice_rows),
        }
        print(monkey, len(rows), "sessions", card["monkeys"][monkey]["trials"], "trials",
              card["monkeys"][monkey]["read"], "read", flush=True)  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "card.json").write_text(json.dumps(card, indent=1) + "\n", encoding="utf-8")
    (OUT / "read_half.json").write_text(json.dumps(read_out) + "\n", encoding="utf-8")
    return 0


def choices(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Share of choices to the preferred target against motion rank, and to green against colour
    rank, in each context, pooled over sessions."""
    cat = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    out: dict[str, Any] = {}
    for ctx, cname in ((1.0, "motion context"), (-1.0, "colour context")):
        at = cat["context"] == ctx
        for rank, choice, label in (
            ("dir_rank", "targ_dir", "to pref against motion rank"),
            ("col_rank", "targ_col", "to green against colour rank"),
        ):
            table = {}
            for lv in sorted(set(cat[rank][at].tolist())):
                sel = at & (cat[rank] == lv)
                table[str(lv)] = [float(np.mean(cat[choice][sel] == 1)), int(sel.sum())]
            out[f"{cname}, {label}"] = table
    return out


def together(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Two files hold the same trials: the same trial numbers, contexts and colour coherences, and
    the same motion coherences up to one sign, which the files give towards each unit's preferred
    target."""
    if not np.array_equal(a["stim_trial"], b["stim_trial"]):
        return False
    if not (
        np.array_equal(a["context"], b["context"]) and np.allclose(a["stim_col"], b["stim_col"])
    ):
        return False
    return bool(
        np.allclose(a["stim_dir"], b["stim_dir"]) or np.allclose(a["stim_dir"], -b["stim_dir"])
    )


def inside(big: dict[str, Any], small: dict[str, Any]) -> str:
    """Whether a group's trials sit in a longer group's run, at one place, at several or nowhere."""
    hits = offsets(big, small)
    return "at one place" if len(hits) == 1 else "at several" if hits else "nowhere"


def run_structure(zip_path: str) -> int:
    """After the deal's stop: which files of a block hold the same trials, from the deal's four
    fields and each unit's type alone."""
    z = zipfile.ZipFile(zip_path)
    names = sorted(i.filename for i in z.infolist()
                   if i.filename.startswith("PFC data/PFC data")
                   and i.filename.endswith(".mat"))  # fmt: skip
    plan = sessions(names)
    rec: dict[str, Any] = {
        "note": "deal fields and unit types only, no choice, outcome or response"
    }
    for monkey in MONKEYS:
        by_s: dict[int, list[str]] = {}
        for s, n in plan[monkey]:
            by_s.setdefault(s, []).append(n)
        groups_out: list[dict[str, Any]] = []
        types: Counter[str] = Counter()
        for _, files in sorted(by_s.items()):
            f = {}
            for n in files:
                u = load(z, n)
                types[str(u.unitInfo.type)] += 1
                got = fields(u.task_variable, DEAL_FIELDS)
                order = np.argsort(got["stim_trial"])
                f[n] = {k: v[order] for k, v in got.items()}
            groups: list[list[str]] = []
            for n in files:
                for g in groups:
                    if together(f[g[0]], f[n]):
                        g.append(n)
                        break
                else:
                    groups.append([n])
            longest = max(groups, key=lambda g: f[g[0]]["stim_trial"].size)
            for g in groups:
                one = f[g[0]]
                groups_out.append({"block": session_key(g[0]), "units": len(g),
                                   "inside_longest": inside(f[longest[0]], one)
                                   if g is not longest else "longest",
                                   "trials": int(one["stim_trial"].size),
                                   "motion_coherences": len(set(np.abs(one["stim_dir"]).tolist())),
                                   "colour_coherences": len(set(np.abs(one["stim_col"]).tolist())),
                                   "cells": len({(a, abs(b), c) for a, b, c in zip(
                                       one["context"], one["stim_dir"], one["stim_col"],
                                       strict=True)})})  # fmt: skip
        sizes = np.array([g["units"] for g in groups_out])
        trials = np.array([g["trials"] for g in groups_out])
        rec[monkey] = {"blocks": len(by_s), "dates": len({b["block"][:8] for b in groups_out}),
                       "units": int(sizes.sum()), "unit_types": dict(types),
                       "groups_recorded_together": len(groups_out),
                       "units_per_group": dict(sorted(Counter(sizes.tolist()).items())),
                       "groups_with_at_least_5_units": int((sizes >= 5).sum()),
                       "shorter_groups_inside_longest": dict(Counter(
                           g["inside_longest"] for g in groups_out
                           if g["inside_longest"] != "longest")),
                       "trials_in_groups": int(trials.sum()),
                       "trials_per_group_median": float(np.median(trials)),
                       "trials_per_group_range": [int(trials.min()), int(trials.max())],
                       "groups": groups_out}  # fmt: skip
        print(monkey, {k: v for k, v in rec[monkey].items() if k != "groups"}, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "structure.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    steps = {"deal": run_deal, "structure": run_structure}
    if len(sys.argv) != 3 or sys.argv[1] not in steps:
        raise SystemExit(str(__doc__))
    raise SystemExit(steps[sys.argv[1]](sys.argv[2]))
