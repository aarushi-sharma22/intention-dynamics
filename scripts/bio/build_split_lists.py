"""D-313's step 2b as D-320, D-321, D-324 and D-325 set it: the lists, built by rule with no draw,
and hashed.

No draw is run and every group goes whole to one list (D-320). The groups and their exposure come
from `split_inventory.py`'s build, which reads committed records only. The 000363 reserve's trials
come from the lock build's labels and the v3 list's halves
(`reports/bio/map2024/lock_build.json.gz`, `prereg/bio_phase1_v3_map_heldout.tsv`), which hold no
outcome and no spike. No data file is opened.

The lists, TSVs under prereg/ with one row a session, or a trial in the 000363 reserve:

- `bio_split_prediction.tsv`, unseen-animal prediction: Kim 2017's 11 counted flies, admitted
  whole under D-319's share rule (D-320), with the counts seen disclosed on every row.
- `bio_split_prediction_reserve.tsv`: Guo 2017's 17 clean mice that support a candidate, held
  whole (D-320).
- The unseen-trials reserve (D-321), in three files: `bio_split_trials_reserve.tsv`, Guo
  anm00322807's seven sessions never opened and Daie 2021's st24 and st42 with their counted
  outcomes disclosed, and `bio_split_trials_reserve_map_early.tsv` and
  `bio_split_trials_reserve_map_late.tsv`, 000363's score-half silenced trials outside D-264's
  scoring by the session's light protocol, one row a trial with its light site. Each 000363 row
  carries the reserve's label, outcomes never tallied, labels and counts used in bookkeeping
  (D-325). With the label on every row one file would pass the 1,024 KB limit, so the trials are
  split by protocol. SC043's 107 are marked for D-259, and the one trial D-264's filter left out
  stays unnamed. The reserve's record is `prereg/bio_split_trials_reserve.md`.
- `bio_split_measure.tsv`, the measure set: Li 2016 whole (D-320), the unread parts of the other
  partly read animals outside M5's and K's subsets and the reserves (step 2a's point 3), and every
  group that supports no candidate whole (D-319), Kim 2019's 18 counted flies among them.
- `bio_split_outside.tsv`, outside the split: M5's and K's declared subsets, untouched, the parts
  already read, the animals read in full, and Gao 2018, whose animals are not listed and whose
  data sit behind an account, its assignment waiting for Aarushi's word (D-324).

Each file's SHA-256, its counts, the checks and the commit built at are written to
`reports/bio/prediction_split/lists.md`, in backticks, which the secret scan reads as text, as the
report carries them. An empty note is written as none, so no line ends in whitespace that the
hooks would strip.

    uv run python scripts/bio/build_split_lists.py
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import split_inventory as si

from intention.bio.data.format import git_commit

ROOT = Path(__file__).resolve().parents[2]
PREREG = ROOT / "prereg"
OUT = ROOT / "reports" / "bio" / "prediction_split"
COLUMNS = ("list", "dataset", "animal", "session", "part", "trial_id", "site", "exposure", "note")
LISTS = ("prediction", "prediction reserve", "unseen-trials reserve", "measure", "outside")
#: each file: its list, and for the reserve's three files the part of it, by dataset and protocol
FILES = (
    ("prediction", "", "bio_split_prediction.tsv"),
    ("prediction reserve", "", "bio_split_prediction_reserve.tsv"),
    ("unseen-trials reserve", "sessions", "bio_split_trials_reserve.tsv"),
    ("unseen-trials reserve", "early", "bio_split_trials_reserve_map_early.tsv"),
    ("unseen-trials reserve", "late", "bio_split_trials_reserve_map_late.tsv"),
    ("measure", "", "bio_split_measure.tsv"),
    ("outside", "", "bio_split_outside.tsv"),
)
WHOLE = "whole session"
#: the unseen-trials reserve's label (D-325, replacing D-321's "stored, never analysed")
LABEL = "outcomes never tallied, labels and counts used in bookkeeping"
#: the one score-half silenced trial of D-264's sessions that its filter left out: the lock build
#: holds 15 at right ALM in this session and D-264's record counts 14, and no record names it
UNNAMED = ("sub-456772_ses-20191119T115109", "alm_right")
KIM2017_SEEN = (
    "counted: trials per session, trials by kind and by light setting, ROIs per trial and frames "
    "per session, with the light's frame window and the frame interval, seen before admission "
    "(D-320). No signal used by any earlier result, checked before hashing"
)
DAIE_SEEN = "outcome counts in the scout's table, disclosed (D-321)"
#: D-259's registered control predicts a wrong share on these trials, weighted by their counts
SC043_NOTE = ". Marked for D-259, for no other protocol until D-259 is scored or withdrawn (D-325)"
GAO_NOTE = (
    "outside the split: its animals are not listed and the data sit behind an account. Its "
    "assignment waits for Aarushi's word (D-324)"
)

Row = dict[str, str]


def row(  # noqa: PLR0917  # a list row's fields, positional as every caller passes them
    lst: str, d: si.Dataset, a: str, s: str, part: str, exp: str, note: str = ""
) -> Row:
    return {
        "list": lst,
        "dataset": d.key,
        "animal": a,
        "session": s,
        "part": part,
        "trial_id": "",
        "site": "",
        "exposure": exp,
        "note": note,
    }


def map_reserve(d: si.Dataset) -> list[Row]:
    """000363's score-half silenced trials outside D-264's scoring, one row a trial."""
    with gzip.open(ROOT / "reports/bio/map2024/lock_build.json.gz") as f:
        files = {x["session"]: x for x in json.load(f)["files"]}
    halves: dict[str, dict[int, str]] = defaultdict(dict)
    with (PREREG / "bio_phase1_v3_map_heldout.tsv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            halves[r["session_id"]][int(r["trial_id"])] = r["half"]

    def names(path: str, key: str = "sessions") -> set[str]:
        with gzip.open(ROOT / path) as g:
            rec = json.load(g)
        return {s["session"] if isinstance(s, dict) else s for s in rec[key]}

    early = names("reports/bio/map2024/process.json.gz")
    late = names("reports/bio/map2024/process_late.json.gz")
    scored = names("reports/bio/d259/runs/score.json.gz", "per_session")
    with gzip.open(ROOT / "reports/bio/d259/runs/gate.json.gz") as g:
        control = {x["session"] for x in json.load(g)["sessions"] if x.get("group") == "SC043"}
    mouse = {s.sid: a.aid for a in d.animals.values() for s in a.sessions}
    out = []
    for sid in sorted(files):
        if sid in scored:
            if sid == UNNAMED[0]:
                r = row(
                    "unseen-trials reserve",
                    d,
                    mouse[sid],
                    sid,
                    "one score-half silenced trial at right ALM left out by D-264's filter",
                    "partly read",
                    f"{LABEL}. Its outcome was decoded in memory by D-264's scoring path, never "
                    "tallied or written. Its id is not known, and it stays unnamed (D-325)",
                )
                r["trial_id"], r["site"], r["protocol"] = "unnamed", UNNAMED[1], "late"
                out.append(r)
            continue
        if sid not in early and sid not in late:
            continue
        fl = files[sid]
        for t, site in zip(fl["trial_id"], fl["site"], strict=True):
            if site == "none" or halves[sid][int(t)] != "score":
                continue
            r = row(
                "unseen-trials reserve",
                d,
                mouse[sid],
                sid,
                "score-half silenced trial",
                "partly read",
                LABEL + (SC043_NOTE if sid in control else ""),
            )
            r["trial_id"], r["site"] = str(int(t)), site
            r["protocol"] = "early" if sid in early else "late"
            out.append(r)
    return out


def place(d: si.Dataset) -> list[Row]:  # noqa: PLR0912  # one branch per ruling, in order
    rows: list[Row] = []
    inagaki = si.lock("bio_phase1_heldout.tsv", "inagaki2019") if d.key == "inagaki2019" else {}
    for c in d.counted_only:  # Gao 2018: groups whose animals no listing names
        rows.append(
            row(
                "outside",
                d,
                "not named in any listing",
                f"{c['sessions']} sessions",
                f"{c['part']}, {c['animals']} animals, whole and undivided",
                "not labelled, no animal named",
                GAO_NOTE,
            )
        )
    for a in sorted(d.animals.values(), key=lambda x: x.aid):
        ses: list[si.Session | None] = [*sorted(a.sessions, key=lambda s: s.sid)] or [None]
        for s in ses:
            sid = s.sid if s else ""
            exp = s.exposure if s else a.exposure
            if d.key == "li2016":
                rows.append(row("measure", d, a.aid, sid, WHOLE, exp, "Li stays whole (D-320)"))
            elif d.key == "kim2017" and a.on_ruling:
                rows.append(row("prediction", d, a.aid, sid, WHOLE, exp, KIM2017_SEEN))
            elif d.key == "guo2017" and a.eligible and si.supports(a):
                rows.append(
                    row(
                        "prediction reserve",
                        d,
                        a.aid,
                        sid,
                        WHOLE,
                        exp,
                        "held whole, clean, supports a candidate (D-320)",
                    )
                )
            elif a.declared and s is not None and (s.declared or d.key != "map2024"):
                rows.extend(declared(d, a, s))
            elif s is not None and all(v == "read" for v in s.read.values()):
                rows.append(row("outside", d, a.aid, sid, "read", exp, s.note))
            elif d.key == "daie2021":
                rows.append(row("unseen-trials reserve", d, a.aid, sid, WHOLE, exp, DAIE_SEEN))
            elif d.key == "guo2017" and a.exposure == "partly read":
                rows.append(
                    row(
                        "unseen-trials reserve",
                        d,
                        a.aid,
                        sid,
                        WHOLE,
                        exp,
                        "never opened beyond the electrode metadata (D-321)",
                    )
                )
            elif d.key == "map2024":
                rows.append(
                    row("outside", d, a.aid, sid, "fit half, read", exp, s.note if s else "")
                )
            elif d.key == "inagaki2019":
                part = (
                    "the score half's silenced trials outside D-131's 503, as "
                    "`prereg/bio_phase1_heldout.tsv` lists them"
                )
                if inagaki.get(sid, Counter())["score"]:
                    rows.append(row("measure", d, a.aid, sid, part, exp, s.note if s else ""))
                    rows.append(row("outside", d, a.aid, sid, "the parts read", exp, ""))
                else:
                    rows.append(row("outside", d, a.aid, sid, "read, no score half", exp, ""))
            elif d.key == "finkelstein2021":
                rows.append(
                    row(
                        "measure",
                        d,
                        a.aid,
                        sid,
                        "the score half (D-188)",
                        exp,
                        "unusable without a licence (T-F01)",
                    )
                )
                rows.append(row("outside", d, a.aid, sid, "the parts read", exp, ""))
            elif s is not None and exp == "partly read":
                rows.append(row("measure", d, a.aid, sid, "the parts not read", exp, s.note))
                rows.append(row("outside", d, a.aid, sid, "the parts read", exp, s.note))
            else:
                why = (
                    "counted, supports no candidate, whole (D-319)"
                    if exp == "counted"
                    else "supports no candidate, whole (D-319)"
                    if a.eligible
                    else "never opened"
                )
                rows.append(row("measure", d, a.aid, sid, WHOLE if s else "whole animal", exp, why))
    if d.key == "map2024":
        rows.extend(map_reserve(d))
    return rows


def declared(d: si.Dataset, a: si.Animal, s: si.Session) -> list[Row]:
    """A session in M5's or K's subset. In 000363 M5 holds the score half's undisturbed trials
    only, so the session's other parts are placed beside it."""
    if d.key != "map2024":
        return [row("outside", d, a.aid, s.sid, WHOLE, s.exposure, f"{a.declared}'s declared")]
    out = [
        row(
            "outside",
            d,
            a.aid,
            s.sid,
            "the score half's undisturbed trials",
            s.exposure,
            "M5's declared subset, untouched",
        )
    ]
    if s.exposure == "counted":
        out.append(
            row(
                "measure",
                d,
                a.aid,
                s.sid,
                "the fit half, never opened",
                s.exposure,
                "no processing record, trial labels only in the lock build",
            )
        )
    else:
        out.append(row("outside", d, a.aid, s.sid, "the fit half, read", s.exposure, s.note))
        if "D-264" in s.note:
            out.append(
                row(
                    "outside",
                    d,
                    a.aid,
                    s.sid,
                    "the score half's silenced trials D-264 read",
                    s.exposure,
                    "",
                )
            )
    return out


def write_tsv(path: Path, rows: list[Row]) -> str:
    def key(r: Row) -> tuple[str, str, str, str, int, str]:
        t = r["trial_id"]
        return (
            r["dataset"],
            r["animal"],
            r["session"],
            r["part"],
            int(t) if t.isdigit() else -1,
            t,
        )

    lines = ["\t".join(COLUMNS)]
    lines += [
        "\t".join(r[c] if (r[c] or c != "note") else "none" for c in COLUMNS)
        for r in sorted(rows, key=key)
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checks(dsets: list[si.Dataset], rows: list[Row]) -> dict[str, Any]:
    by = Counter((r["dataset"], r["animal"], r["session"], r["part"], r["trial_id"]) for r in rows)
    dup = [k for k, v in by.items() if v > 1]
    placed = {(r["dataset"], r["session"]) for r in rows}
    missing = [
        (d.key, s.sid) for d in dsets for a in d.animals.values() for s in a.sessions
        if (d.key, s.sid) not in placed
    ]  # fmt: skip
    pred = {r["animal"] for r in rows if r["list"] == "prediction"}
    res = {r["animal"] for r in rows if r["list"] == "prediction reserve"}
    map_res = sum(
        1 for r in rows if r["list"] == "unseen-trials reserve" and r["dataset"] == "map2024"
    )
    out = {
        "duplicate_rows": len(dup),
        "sessions_unplaced": len(missing),
        "kim2017_prediction_flies": len(pred),
        "guo2017_reserve_mice": len(res),
        "map2024_reserve_trials": map_res,
    }
    bad = (
        dup
        or missing
        or len(pred) != 11  # D-320's 11 flies
        or len(res) != 17  # D-320's 17 mice
        or map_res != 6742  # D-321's 6,742 trials
    )
    if bad:
        raise SystemExit(f"the lists fail their checks: {out}, {dup[:3]}, {missing[:3]}")
    return out


def part_of(r: Row) -> str:
    """The reserve file a reserve row goes to: 000363's trials by protocol, the rest by session."""
    if r["list"] != "unseen-trials reserve":
        return ""
    return r.get("protocol") or "sessions"


def main() -> int:
    dsets = si.build()
    rows = [r for d in dsets for r in place(d)]
    ok = checks(dsets, rows)
    record: dict[str, Any] = {
        "decisions": ["D-313", "D-317", "D-319", "D-320", "D-321", "D-324", "D-325"],
        "draw": "none, every group whole to one list (D-320). The seed 20261208 is kept",
        "commit": git_commit(ROOT),
        "checks": ok,
        "lists": {},
    }
    table: dict[str, Counter[str]] = defaultdict(Counter)
    for lst, part, name in FILES:
        mine = [r for r in rows if r["list"] == lst and part_of(r) == part]
        sha = write_tsv(PREREG / name, mine)
        animals = {(r["dataset"], r["animal"]) for r in mine}
        record["lists"][name] = {
            "list": lst,
            "file": f"prereg/{name}",
            "sha256": sha,
            "rows": len(mine),
            "animals": len(animals),
            "sessions": len({(r["dataset"], r["session"]) for r in mine}),
            "trials_listed": sum(1 for r in mine if r["trial_id"]),
            "by_dataset": dict(Counter(r["dataset"] for r in mine)),
        }
    for lst in LISTS:
        for d, _ in {(r["dataset"], r["animal"]) for r in rows if r["list"] == lst}:
            table[d][lst] += 1
    placed = sum(v["rows"] for v in record["lists"].values())
    if placed != len(rows):
        raise SystemExit(f"{len(rows) - placed} rows went to no file")
    md = [
        "# Step 2b's lists, built by rule with no draw (D-320, D-321, D-324, D-325)",
        "",
        f"Written by `scripts/bio/build_split_lists.py` at `{record['commit']}` from committed "
        "records only, under " + ", ".join(record["decisions"]) + ". Draw: " + record["draw"] + ".",
        "",
        "Checks: " + ", ".join(f"{k} {v}" for k, v in ok.items()) + ".",
        "",
        "Animals by dataset and list. An animal can sit in more than one list when its parts "
        "differ, as the rows of each list show.",
        "",
        "| dataset | " + " | ".join(LISTS) + " |",
        "|---|" + "---|" * len(LISTS),
    ]
    md += [
        f"| {d} | " + " | ".join(str(table[d][lst] or "") for lst in LISTS) + " |"
        for d in sorted(table)
    ]
    md += [
        "",
        "| list | file | rows | animals | sessions | trials named | SHA-256 |",
        "|---|---|---|---|---|---|---|",
    ]
    md += [
        f"| {v['list']} | `{v['file']}` | {v['rows']} | {v['animals']} | {v['sessions']} | "
        f"{v['trials_listed']} | `{v['sha256']}` |"
        for v in record["lists"].values()
    ]
    (OUT / "lists.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    for name, v in record["lists"].items():
        print(name, v["rows"], v["animals"], (PREREG / name).stat().st_size, v["sha256"])
    print(ok)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
