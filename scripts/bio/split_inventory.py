"""Step 2a of D-313 as D-317 changed it, with D-319's labels: animals, sessions, exposure, needs,
rule counts and the candidates for unseen trials.

Every dataset the repo holds or has scouted is listed by animal and session, with its read status
for each kind of data, its session types from labels, M5's and K's declared subsets, and which
animals hold what each of the three candidate predictions needs. Each session and animal carries
one of D-319's exposure labels: clean when nothing was computed, counted when only session-level
counts of trials and units were taken, and partly read when any signal or outcome was analysed. An
animal takes the highest label of its sessions. Clean animals are eligible for unseen animals.
Counted animals join only on Aarushi's later ruling, so the proposed rule is counted twice, without
them and with them. The proposed split rule is counted and not run: for each dataset the animals,
sessions and trials each set would receive, as the range over every draw the rule allows. Step 2b
runs the rule only after Aarushi's "split".

The candidates for unseen trials, whole sessions or whole conditions in partly read animals, are
listed session by session in `unseen_trials.md`. For DANDI 000363 they come from the lock build's
trial labels and halves alone, since the lock build read no outcome and no spike.

No recorded signal is opened. The sources are the data cards' sessions tables, the held-out lists in
`prereg/`, the scouts' session tables and inventories, the session names in the processing and
scoring records, the lock build's labels for 000363, Guo 2017's electrode areas from
`guo_areas.py`, and the DANDI asset listings fetched as metadata on 8 December 2026 and kept under
`reports/bio/prediction_split/listings/`. The read status of each part comes from the ledger rows
the inventory of 1 December names (`docs/bio/unread_inventory.md`), as the constants below state.

    uv run python scripts/bio/split_inventory.py   # reports/bio/prediction_split/
"""

from __future__ import annotations

import csv
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reports" / "bio" / "prediction_split"
CARDS = ROOT / "reports" / "data_cards"
FLOOR = 5  # the fewest animals either set may hold when a dataset is divided
SEED = 20261208  # proposed, named in a decision only on Aarushi's word, before step 2b

KINDS = ("behaviour", "neural")


@dataclass
class Session:
    sid: str
    stype: str
    trials: int | None
    read: dict[str, str]
    note: str = ""
    declared: str = ""
    area: str = ""
    exposure: str = ""


@dataclass
class Animal:
    aid: str
    sessions: list[Session] = field(default_factory=list)
    declared: str = ""
    support: dict[str, str] = field(default_factory=dict)
    exposure: str = ""
    in_full: bool = False
    eligible: bool = False
    on_ruling: bool = False
    why: str = ""


@dataclass
class Dataset:
    key: str
    name: str
    species: str
    store: str
    licence: str
    held: str
    animals: dict[str, Animal] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    usable: bool = True
    counted_only: list[dict[str, Any]] = field(default_factory=list)

    def add(self, aid: str, s: Session) -> None:
        self.animals.setdefault(aid, Animal(aid)).sessions.append(s)


def card(name: str, marker: str = "| session |") -> list[dict[str, str]]:
    lines = (CARDS / f"{name}.md").read_text(encoding="utf-8").split("\n")
    i = next(k for k, line in enumerate(lines) if line.startswith(marker))
    head = [c.strip() for c in lines[i].strip().strip("|").split("|")]
    rows = []
    for line in lines[i + 2 :]:
        if not line.startswith("|"):
            break
        rows.append(
            dict(zip(head, [c.strip() for c in line.strip().strip("|").split("|")], strict=False))
        )
    return rows


def md_table(path: Path, first: str) -> list[dict[str, str]]:
    lines = path.read_text(encoding="utf-8").split("\n")
    i = next(k for k, line in enumerate(lines) if line.startswith(f"| {first} |"))
    head = [c.strip() for c in lines[i].strip().strip("|").split("|")]
    rows = []
    for line in lines[i + 2 :]:
        if not line.startswith("|"):
            break
        rows.append(
            dict(zip(head, [c.strip() for c in line.strip().strip("|").split("|")], strict=False))
        )
    return rows


def lock(tsv: str, dataset: str) -> dict[str, Counter[str]]:
    halves: dict[str, Counter[str]] = defaultdict(Counter)
    with (ROOT / "prereg" / tsv).open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["dataset"] == dataset:
                halves[r["session_id"]][r["half"]] += 1
    return halves


def num(x: str) -> int:
    return int(x.replace(",", "")) if x and re.fullmatch(r"[\d,]+", x) else 0


# ---- the mouse, ALM's plan -------------------------------------------------------------------


def inagaki() -> Dataset:
    ds = Dataset(
        "inagaki2019",
        "Inagaki 2019",
        "mouse",
        "ALM plan",
        "CC BY 4.0",
        "54 sessions, SiliconProbeData only",
    )
    held = lock("bio_phase1_heldout.tsv", "inagaki2019")
    for r in card("inagaki2019"):
        cond = r["conditions (trials)"]
        sil = (
            "undisturbed only"
            if cond == "none"
            else "bilateral silencing"
            if "alm_both" in cond
            else "left ALM silencing"
        )
        delays = r["delay lengths (s)"].split(", ")
        dl = f"fixed delay {delays[0]} s" if len(delays) == 1 else "random delay"
        in_lock = r["session"] in held
        neural = "read" if in_lock or dl == "random delay" else "unknown from the listings"
        ds.add(
            r["mouse"],
            Session(
                r["session"],
                f"{sil}, {dl}",
                num(r["trials"]),
                {"behaviour": "partly read", "neural": neural},
                "fit and positions D-105, D-115 to D-131, score half once "
                "D-131, undisturbed outcomes D-200, random delay D-197 and "
                "D-198",
            ),
        )
    ds.notes.append("WholeCellData was not fetched, and no held listing names its mice.")
    return ds


def li() -> Dataset:
    ds = Dataset(
        "li2016",
        "Li 2016",
        "mouse",
        "ALM plan",
        "CRCNS terms (alm-3), CC BY 4.0 (DANDI)",
        "91 sessions as CRCNS structure files",
    )
    sil = {r["session"]: r for r in md_table(CARDS / "li2016_silencing_counts.md", "session")}
    for r in card("li2016"):
        s = sil[r["session"]]

        def ok(col: str, s: dict[str, str] = s) -> bool:
            return num(s[col].split(" / ")[1]) > 0

        if r["session rule"] != "none":
            t = "callosotomy, out of every analysis set (D-68)"
        elif ok("left") or ok("right") or ok("both"):
            one, two = ok("left") or ok("right"), ok("both")
            t = (
                "one-sided and bilateral silencing"
                if one and two
                else "one-sided silencing"
                if one
                else "bilateral silencing"
            )
        elif num(s["negative"]) > 0:
            t = "silencing on excluded codes only (E6, D-62)"
        else:
            t = "undisturbed only"
        ds.add(
            r["mouse"],
            Session(
                r["session"],
                t,
                num(r["trials"]),
                {"behaviour": "partly read", "neural": "partly read"},
                "outcome counts per session by side (D-83), units recording "
                "each trial (D-72, D-73), laser traces (D-85), no activity or "
                "position read",
            ),
        )
    return ds


def chen() -> Dataset:
    ds = Dataset("chen2021", "Chen 2021", "mouse", "ALM plan", "CC BY 4.0", "135 sessions")
    for r in card("chen2021"):
        ds.add(
            r["mouse"],
            Session(
                r["session"],
                f"silencing at three sites, {r['task'].lower()}",
                num(r["trials"]),
                {"behaviour": "read", "neural": "read"},
                "fit D-157 to D-164, score D-165, D-200, D-225",
            ),
        )
    return ds


def finkelstein() -> Dataset:
    ds = Dataset(
        "finkelstein2021",
        "Finkelstein 2021",
        "mouse",
        "ALM plan",
        "none stated (T-F01)",
        "98 sessions, DANDI 000060 draft",
    )
    ds.usable = False
    for r in card("finkelstein2021"):
        kind = (
            "full and mini distractors"
            if "Full" in r["conditions (trials)"]
            else "mini distractors"
        )
        t = f"{r['area']}, {kind}, {r['data collection']}"
        ds.add(
            r["mouse"],
            Session(
                r["session"],
                t,
                num(r["trials"]),
                {"behaviour": "partly read", "neural": "partly read"},
                "fit half and plain trials D-188 to D-194, D-215, D-227",
            ),
        )
    ds.notes.append("No licence, so it stays out of any measurement or prediction (T-F01).")
    return ds


def map2024() -> Dataset:
    ds = Dataset(
        "map2024",
        "DANDI 000363",
        "mouse",
        "ALM plan",
        "CC0 1.0",
        "streamed, 168 of 174 sessions processed",
    )
    held = lock("bio_phase1_v3_map_heldout.tsv", "map2024")

    def names(path: str, key: str = "sessions") -> set[str]:
        # session names only, no other field of the record is used
        with gzip.open(ROOT / path) as f:
            d = json.load(f)
        return {s["session"] if isinstance(s, dict) else s for s in d[key]}

    early = names("reports/bio/map2024/process.json.gz")
    late = names("reports/bio/map2024/process_late.json.gz")
    scored = names("reports/bio/d259/runs/score.json.gz", "per_session")
    for sid, h in sorted(held.items()):
        mouse = re.match(r"sub-(\d+)_", sid).group(1)  # type: ignore[union-attr]
        if sid in early:
            t, note = "early light", "fit half read D-205 to D-211"
        elif sid in late:
            t = "late light, on 0.5 s before the go cue and running to it"
            note = "fit half read D-259" + (
                ", score-half silenced trials read D-264" if sid in scored else ""
            )
        else:
            t, note = "no processing record", "trials table labels only, in the lock build"
        read = "partly read" if sid in early or sid in late else "unread"
        ds.add(
            mouse,
            Session(
                sid,
                t,
                h["fit"] + h["score"],
                {"behaviour": read, "neural": read},
                note,
                "M5, the score half's undisturbed trials" if h["score"] else "",
            ),
        )
    for a in ds.animals.values():
        a.declared = "M5"
    return ds


def daie() -> Dataset:
    ds = Dataset(
        "daie2021", "Daie 2021", "mouse", "ALM plan", "CC BY 4.0", "one 6.25 GB file, 84 sessions"
    )
    for r in md_table(ROOT / "reports/bio/daie2021_scout/sessions_table.md", "session"):
        runs = r["groups run, of listed"]
        if runs.startswith("0 of"):
            t = "no photostimulation run"
        else:
            onset = float(
                re.findall(
                    r"[-+]?\d+\.\d+", r["push onsets after the delay's start and durations (s)"]
                )[0]
            )
            t = (
                "targeted photostimulation in the delay"
                if onset >= 0
                else "targeted photostimulation before the delay"
            )
        cols = [c for c in r if c.startswith("control trials") or c.startswith("stimulated trial")]
        trials = sum(int(x) for c in cols for x in re.findall(r"\d+", r[c]))
        neural = "unread" if r["session"] in ("15", "57") else "read"
        ds.add(
            r["mouse"],
            Session(
                r["session"],
                t,
                trials,
                {"behaviour": "read", "neural": neural},
                "positions D-265"
                if neural == "read"
                else "left out by D-265's spec, outcome counts in the scout's table",
            ),
        )
    return ds


def guo() -> Dataset:
    ds = Dataset(
        "guo2017",
        "Guo 2017",
        "mouse",
        "ALM plan, or the thalamus that holds it with ALM",
        "CC BY 4.0",
        "1 of 173 files",
    )
    lst = json.loads((OUT / "listings" / "dandi_000009.json").read_text(encoding="utf-8"))
    areas = {
        f["path"]: "/".join(f["areas"])
        for f in json.loads((OUT / "guo_areas.json").read_text(encoding="utf-8"))["files"]
    }
    for a in lst["assets"]:
        kind = re.search(r"_([a-z+]+)\.nwb$", a["path"]).group(1)  # type: ignore[union-attr]
        g = a["genotype"]
        if kind == "ecephys":
            t = f"extracellular, no light, {g}"
        elif kind == "ecephys+ogen":
            light = "thalamic silencing" if g.startswith("VGAT") else "ALM silencing"
            t = f"extracellular with light, {light} by genotype, {g}"
        else:
            t = f"whole-cell with light, {g}"
        sid = a["path"].split("/")[-1]
        read, note = {"behaviour": "unread", "neural": "unread"}, ""
        if a["path"].startswith("sub-anm00322807/") and "20170627T094303" in a["path"]:
            read, note = {"behaviour": "read", "neural": "read"}, "read in full by the scout, S2"
        elif a["path"] in areas:
            note = "electrode metadata only, by range requests (S5, then D-319), no signal"
        ds.add(
            a["subject"],
            Session(
                sid,
                t,
                223 if note.startswith("read in full") else None,
                read,
                note,
                area=areas.get(a["path"], ""),
            ),
        )
    ds.notes.append(
        "The area each extracellular file recorded is its electrode group's brain_region, read "
        "by range requests under D-319 (`guo_areas.json`). Every such file has a trials table, "
        "whose length was not read, so no trial count is known. The whole-cell files were not "
        "opened."
    )
    return ds


def gao() -> Dataset:
    ds = Dataset("gao2018", "Gao 2018", "mouse", "ALM plan", "CRCNS terms (alm-4)", "nothing")
    ds.counted_only = [
        {
            "part": "ALM recorded, DCN photoactivation in the sample or the delay, 500 ms",
            "animals": 9,
            "sessions": 34,
        },
        {"part": "ALM recorded, DCN photoinhibition", "animals": 4, "sessions": 20},
        {
            "part": "CN recorded, Zenodo 6647629 and 6653158, another store",
            "animals": 18,
            "sessions": 185,
        },
    ]
    ds.notes.append(
        "The mice are named only inside archives of 4.8 to 7.4 GB behind a CRCNS account."
    )
    return ds


# ---- other stores and species ---------------------------------------------------------------


def dandi_other(key: str, name: str, species: str, store: str, part: dict[str, str]) -> Dataset:
    lst = json.loads((OUT / "listings" / f"dandi_{key}.json").read_text(encoding="utf-8"))
    ds = Dataset(f"dandi{key}", name, species, store, "CC BY 4.0", "nothing")
    for a in lst["assets"]:
        sub = re.search(r"sub-([^/_]+)", a["path"]).group(1)  # type: ignore[union-attr]
        ses = a["path"].split("/")[-1]
        m = re.search(r"ses-(.+?)_ecephys", ses)
        t = (
            re.sub(r"_d\d+$", "", m.group(1))
            if m and key == "001097"
            else "not named in the listing"
        )
        read = part.get(a["path"], "")
        r = (
            {"behaviour": "partly read", "neural": "partly read"}
            if read
            else {k: "unread" for k in KINDS}
        )
        ds.add(sub, Session(ses, t, None, r, read))
    return ds


def pfc3() -> Dataset:
    ds = Dataset(
        "pfc3",
        "CRCNS pfc-3",
        "macaque",
        "prefrontal delay activity, no push",
        "CRCNS terms",
        "SummaryDatabase.xlsx only, not read",
    )
    # The four monkeys are named in the macaque note (its S4), their sessions in no listing.
    for monkey in ("ADR", "BEN", "ELV", "SCR"):
        ds.add(
            monkey,
            Session(
                "not listed by session",
                "before and after training, one electrode at a time",
                None,
                {k: "unread" for k in KINDS},
            ),
        )
    return ds


# ---- the fly ----------------------------------------------------------------------------------

K17_READ = {
    "bump shifting",
    "control, no CsChrimson",
    "two-site power",
    "three-site power",
    "visual environments",
}
K19_UNREAD = {
    "4 objects with varying elevation over time",
    "OFFSET08v3: Inverse mapping",
    "OFFSET10 with not-reliable scenes (dense forest and bush)",
    "OFFSET10: Janelia natural scenes",
}
K19_M5 = {
    "OFFSET10 with not-reliable scenes (dense forest and bush)",
    "OFFSET10: Janelia natural scenes",
}


def kim2017() -> Dataset:
    ds = Dataset("kim2017", "Kim 2017", "fly", "compass, EPG bump", "CC BY-NC 4.0", "every session")
    for r in md_table(ROOT / "reports/bio/kim2017_scout/sessions_table.md", "protocol"):
        p = r["protocol"]
        read = "read" if p in K17_READ else "unread"
        dec = "M5" if p == "visual shifting" else "K" if p == "behaviour" else ""
        ds.add(
            r["fly, inferred"],
            Session(
                r["session"],
                p,
                num(r["records"]),
                {"behaviour": read, "neural": read},
                "D-273 step 4" if read == "read" else "",
                dec,
            ),
        )
    for a in ds.animals.values():
        a.declared = "+".join(sorted({s.declared for s in a.sessions if s.declared}))
    ds.notes.append(
        "A fly is inferred from the session name, date and letter, as the scout's table does."
    )
    return ds


def kim2019() -> Dataset:
    ds = Dataset(
        "kim2019", "Kim 2019", "fly", "compass offset to the scene", "CC BY-NC 4.0", "every session"
    )
    inv = json.loads(
        (ROOT / "reports/bio/kim2019_scout/inventory.json").read_text(encoding="utf-8")
    )
    for s in inv["sessions"]:
        fly = re.search(r"_(\d{8}[a-z])\d?_", s["file"]).group(1)  # type: ignore[union-attr]
        g = s["group"]
        read = "unread" if g in K19_UNREAD else "read"
        dec = "M5" if g in K19_M5 else ""
        ds.add(
            fly,
            Session(
                fly,
                g,
                s["trials"],
                {"behaviour": read, "neural": read},
                "" if read == "unread" else "D-274 steps 3 and 4",
                dec,
            ),
        )
    for a in ds.animals.values():
        a.declared = "M5" if any(s.declared for s in a.sessions) else ""
    return ds


def mussells() -> Dataset:
    ds = Dataset(
        "mussellspires2024",
        "Mussells Pires 2024",
        "fly",
        "goal, FC2 bump, and compass",
        "CC BY 4.0",
        "every recording",
    )
    for r in md_table(ROOT / "reports/bio/mussellspires2024_scout/recordings_table.md", "line"):
        light = num(r["lights at A"]) + num(r["lights at B"])
        t = f"{r['line']}, lit at A and B" if light else f"{r['line']}, bar jumps, no light"
        ds.add(
            f"{r['line']} fly {r['fly']}",
            Session(
                r["recording"],
                t,
                None,
                {"behaviour": "read", "neural": "read"},
                "D-266, D-267, D-275",
            ),
        )
    return ds


def no_data() -> list[Dataset]:
    rows = [
        (
            "dan2024",
            "Dan 2024",
            "fly",
            "compass",
            "stopped at its licence gate (D-272), nothing fetched",
        ),
        ("westeinde2024", "Westeinde 2024", "fly", "goal and PFL3", "no public deposit"),
        ("nair2023", "Nair 2023", "mouse", "hypothalamic line attractor", "data on request only"),
        (
            "oshea2022",
            "O'Shea, Duncker et al. 2022",
            "macaque",
            "premotor plan",
            "no deposit found",
        ),
    ]
    out = []
    for k, n, sp, st, why in rows:
        d = Dataset(k, n, sp, st, "", "nothing")
        d.usable = False
        d.notes.append(why)
        out.append(d)
    return out


# ---- what each candidate needs, from session types -------------------------------------------
#
# P1, lifetime from depth and noise: pushes with the held state recorded (depth), quiet stretches
# with it recorded (noise), and stretches where it changes on its own, timed (lifetime), each from
# separate stretches of one animal. P2, push response from undisturbed behaviour: undisturbed
# stretches with the state recorded, and pushes with it recorded, with a window after the push to
# see how often the state moved and how much of the push is given back. P3, the same relation in
# both animals: P1's or P2's relation held in at least one fly and one mouse.

# A push with the state recorded and a window after it, before the response.
PUSH_WINDOW: dict[str, tuple[str, ...]] = {
    "li2016": ("one-sided", "bilateral silencing"),
    "inagaki2019": ("bilateral silencing", "left ALM silencing"),
    "map2024": ("early light",),
    "daie2021": ("targeted photostimulation",),
    "kim2017": ("two sites at once", "dose-response", "bump shifting", "power"),
    "mussellspires2024": ("CsChrimson, lit at A and B",),
}
# A push with the state recorded, its light running to the response.
PUSH_NO_WINDOW: dict[str, tuple[str, ...]] = {
    "map2024": ("late light",),
    "guo2017": ("extracellular with light",),
}
# Stretches with the state recorded and no push.
UNDISTURBED: dict[str, tuple[str, ...]] = {
    "li2016": ("silencing", "undisturbed"),
    "inagaki2019": ("silencing", "undisturbed"),
    "map2024": ("light",),
    "daie2021": ("photostimulation",),
    "guo2017": ("extracellular",),
    "kim2017": (
        "two sites at once",
        "dose-response",
        "bump shifting",
        "control",
        "power",
        "visual",
        "behaviour",
    ),
    "kim2019": ("",),
    "mussellspires2024": ("",),
}


# The areas that record the held state where a session's area is known, Guo 2017's store: ALM's
# plan, or the thalamus that holds it with ALM. A session in another area, SNr, records no store.
STORE_AREAS = ("ALM", "Thalamus")


def has(ds: str, a: Animal, table: dict[str, tuple[str, ...]]) -> bool:
    keys = table.get(ds, ())
    return any(
        any(k in s.stype for k in keys)
        for s in a.sessions
        if "callosotomy" not in s.stype and (not s.area or s.area in STORE_AREAS)
    )


def needs(d: Dataset, a: Animal) -> dict[str, str]:
    if not d.store.startswith(("ALM", "compass", "goal")) or not d.usable:
        return {"P1": "no", "P2": "no"}
    push_w, push_n = has(d.key, a, PUSH_WINDOW), has(d.key, a, PUSH_NO_WINDOW)
    quiet = has(d.key, a, UNDISTURBED)
    p2 = "yes" if push_w and quiet else "moves only" if (push_n and quiet) else "no"
    if d.key == "mussellspires2024":
        p1 = "yes" if p2 == "yes" and a.aid.startswith("FC2") else "no"
    elif d.species == "mouse" and p2 != "no":
        p1 = "share only"
    else:
        p1 = "no"
    return {"P1": p1, "P2": p2}


# ---- exposure, D-319's three labels ------------------------------------------------------------

LEVELS = ("clean", "counted", "partly read")
# What was computed on sessions whose signal and outcomes were never analysed, where it was more
# than nothing. Each is a session-level count, so the session is counted. The timing items named
# fall outside D-319's three definitions and are shown to Aarushi with the label.
COUNTED = {
    "kim2017": "the scout's sessions table and inventory: trials per session, trials by kind and "
    "by light setting, ROIs per trial and frames per session, with two timing items outside "
    "D-319's definitions, the light's frame window and the frame interval",
    "kim2019": "the scout's inventory: frames, planes, ROIs, trials and the trials' descriptions "
    "in order, and behaviour samples, with three timing items outside D-319's definitions, the "
    "duration, the frame interval and the behaviour clock's rate",
    "map2024": "the lock build: trials per session by instructed side and light site, from the "
    "trials table's labels and the light events, no outcome and no spike",
}


def session_exposure(d: Dataset, s: Session) -> str:
    if any(v != "unread" for v in s.read.values()):
        return "partly read"
    return "counted" if d.key in COUNTED else "clean"


def exposure(a: Animal) -> str:
    return max((s.exposure for s in a.sessions), key=LEVELS.index)


# ---- the proposed rule, counted ----------------------------------------------------------------


def listed(ses: list[Session]) -> list[Session]:
    return [s for s in ses if not s.sid.startswith("not listed")]


def stratum(a: Animal) -> str:
    return " + ".join(sorted({s.stype for s in a.sessions}))


def supports(a: Animal) -> bool:
    return a.support["P1"] != "no" or a.support["P2"] != "no"


def in_pool(a: Animal, admitted: bool) -> bool:
    """Eligible, or counted and waiting on Aarushi's ruling when that ruling is assumed (D-319)."""
    return a.eligible or (admitted and a.on_ruling)


def propose(d: Dataset, admitted: bool = False) -> dict[str, Any]:
    elig = [a for a in d.animals.values() if in_pool(a, admitted)]
    strata: dict[str, list[Animal]] = defaultdict(list)
    for a in elig:
        strata[stratum(a)].append(a)
    live = {k: v for k, v in strata.items() if any(supports(a) for a in v)}
    dead = {k: v for k, v in strata.items() if k not in live}
    n_live = sum(len(v) for v in live.values())
    plan: dict[str, Any] = {
        "admitted": admitted,
        "eligible": len(elig),
        "strata": {},
        "divided": False,
    }
    for k, v in dead.items():
        plan["strata"][k] = {
            "animals": len(v),
            "to": "measure set, its animals support no candidate",
        }
    if not live:
        return plan
    if n_live < 2 * FLOOR:
        for k, v in live.items():
            plan["strata"][k] = {
                "animals": len(v),
                "to": f"undivided, fewer than {2 * FLOOR} eligible animals",
            }
        return plan
    plan["divided"] = True
    for k, v in live.items():
        plan["strata"][k] = {"animals": len(v), "to": "half to each set", "odd": len(v) % 2 == 1}
    return plan


def ranges(d: Dataset, plan: dict[str, Any]) -> dict[str, dict[str, tuple[int, int] | None]]:
    """The animals, sessions and trials each set receives, over every draw the rule allows."""
    sets: dict[str, dict[str, list[tuple[int, int]]]] = {
        "prediction": defaultdict(list),
        "measure": defaultdict(list),
    }
    for k, info in plan["strata"].items():
        members = [
            a for a in d.animals.values() if in_pool(a, plan["admitted"]) and stratum(a) == k
        ]
        ses = sorted(len(listed(a.sessions)) for a in members)
        tri = [sum(s.trials or 0 for s in a.sessions) for a in members]
        known = all(s.trials is not None for a in members for s in a.sessions)
        tri.sort()
        n = len(members)
        if info["to"] == "half to each set":
            ks = sorted({n // 2, n - n // 2})
            for name in ("prediction", "measure"):
                sets[name]["animals"].append((ks[0], ks[-1]))
                sets[name]["sessions"].append(
                    (sum(ses[: ks[0]]), sum(ses[-ks[-1] :]) if ks[-1] else 0)
                )
                sets[name]["trials"].append(
                    (sum(tri[: ks[0]]), sum(tri[-ks[-1] :]) if ks[-1] else 0) if known else (-1, -1)
                )
        else:
            name = "measure" if info["to"].startswith("measure") else "undivided"
            if name == "undivided":
                continue
            sets[name]["animals"].append((n, n))
            sets[name]["sessions"].append((sum(ses), sum(ses)))
            sets[name]["trials"].append((sum(tri), sum(tri)) if known else (-1, -1))
    out: dict[str, dict[str, tuple[int, int] | None]] = {}
    for name, cols in sets.items():
        out[name] = {}
        for c, rs in cols.items():
            out[name][c] = (
                None
                if any(r == (-1, -1) for r in rs)
                else (sum(r[0] for r in rs), sum(r[1] for r in rs))
            )
    return out


# ---- the run ------------------------------------------------------------------------------------


def build() -> list[Dataset]:
    dsets = [
        inagaki(),
        li(),
        chen(),
        finkelstein(),
        map2024(),
        daie(),
        guo(),
        gao(),
        dandi_other(
            "001037",
            "Vinograd 2024, DANDI 001037",
            "mouse",
            "hypothalamic line attractor, another store",
            {},
        ),
        dandi_other(
            "001097",
            "Liu 2024, DANDI 001097",
            "mouse",
            "hypothalamic line attractor, another store",
            {},
        ),
        dandi_other(
            "001131",
            "Mountoufaris 2024, DANDI 001131",
            "mouse",
            "hypothalamic line attractor, another store",
            {},
        ),
        dandi_other(
            "000121",
            "Even-Chen 2019, DANDI 000121",
            "macaque",
            "premotor reach plan, no push",
            {
                "sub-JenkinsC/sub-JenkinsC_ses-20151015T151424_behavior+ecephys.nwb": (
                    "read in part by range requests, the macaque note's S2"
                )
            },
        ),
        pfc3(),
        kim2017(),
        kim2019(),
        mussells(),
        *no_data(),
    ]
    for d in dsets:
        for a in d.animals.values():
            for s in a.sessions:
                s.exposure = session_exposure(d, s)
            a.exposure = exposure(a)
            a.in_full = all(v == "read" for s in a.sessions for v in s.read.values())
            a.support = needs(d, a)
            if a.exposure == "partly read":
                a.why = "partly read" + (", read in full" if a.in_full else "")
            elif a.declared:
                a.why = f"in {a.declared}'s declared subset"
            elif not d.usable:
                a.why = "not usable, " + (d.notes[0] if d.notes else "")
            elif a.exposure == "counted":
                a.on_ruling, a.why = True, "counted, joins only on Aarushi's later ruling (D-319)"
            else:
                a.eligible, a.why = True, "eligible"
    return dsets


def fmt_range(r: tuple[int, int] | None) -> str:
    if r is None:
        return "not in any listing"
    return f"{r[0]:,}" if r[0] == r[1] else f"{r[0]:,} to {r[1]:,}"


def admission(a: Animal) -> str:
    if a.eligible:
        return "yes"
    if a.on_ruling:
        return "only on Aarushi's later ruling, counted"
    return "never, " + a.why


def rule_table(plan: dict[str, Any], rows: list[dict[str, str]]) -> list[str]:
    out = []
    if plan["strata"]:
        who = "eligible and counted animals" if plan["admitted"] else "eligible animals"
        out += [f"| stratum, the animal's session types | {who} | goes to |", "|---|---|---|"]
        out += [f"| {k} | {i['animals']} | {i['to']} |" for k, i in plan["strata"].items()]
        out.append("")
    out += ["| set | animals | sessions | trials | P1 | P2 |", "|---|---|---|---|---|---|"]
    out += [
        f"| {r['set']} | {r['animals']} | {r['sessions']} | {r['trials']} | {r['P1']} | {r['P2']} |"
        for r in rows
    ]
    out.append("")
    return out


def write(dsets: list[Dataset]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rec: dict[str, Any] = {
        "step": "D-313 step 2a as D-317 changed it, with D-319's exposure labels",
        "labels": {
            "clean": "nothing computed",
            "counted": "only session-level counts of trials and units",
            "partly read": "any signal or outcome analysed",
        },
        "counted_by": COUNTED,
        "floor": FLOOR,
        "proposed_seed": SEED,
        "datasets": [],
    }
    animals_md, sessions_md, rule_md = [], [], []
    for d in dsets:
        plan = propose(d)
        rng = ranges(d, plan) if plan["strata"] else {}
        ruling = any(a.on_ruling for a in d.animals.values())
        plan_r = propose(d, admitted=True) if ruling else None
        rng_r = ranges(d, plan_r) if plan_r and plan_r["strata"] else {}
        ent: dict[str, Any] = {
            "key": d.key,
            "name": d.name,
            "species": d.species,
            "store": d.store,
            "licence": d.licence,
            "held": d.held,
            "notes": d.notes,
            "counted_only": d.counted_only,
            "plan": plan,
            "ranges": rng,
            "plan_if_counted_admitted": plan_r,
            "ranges_if_counted_admitted": rng_r,
            "animals": [],
        }
        for a in sorted(d.animals.values(), key=lambda x: x.aid):
            ent["animals"].append(
                {
                    "animal": a.aid,
                    "exposure": a.exposure,
                    "read_in_full": a.in_full,
                    "declared": a.declared,
                    "eligible": a.eligible,
                    "on_ruling": a.on_ruling,
                    "why": a.why,
                    "support": a.support,
                    "stratum": stratum(a),
                    "sessions": [
                        {
                            "session": s.sid,
                            "type": s.stype,
                            "trials": s.trials,
                            "read": s.read,
                            "exposure": s.exposure,
                            "area": s.area,
                            "note": s.note,
                            "declared": s.declared,
                        }
                        for s in a.sessions
                    ],
                }
            )
        rec["datasets"].append(ent)

        animals_md.append(
            f"## {d.name}\n\n{d.species}, {d.store}. Licence: {d.licence or 'none'}. "
            f"Held: {d.held}.\n"
        )
        for n in d.notes:
            animals_md.append(f"{n}\n")
        if d.counted_only:
            animals_md.append("| part | animals | sessions |\n|---|---|---|")
            for c in d.counted_only:
                animals_md.append(
                    f"| {c['part']} | {c['animals']} | {c['sessions'] or 'not stated'} |"
                )
            animals_md.append("")
        if d.animals:
            animals_md.append(
                "| animal | sessions | trials | session types | behaviour | neural | exposure "
                "| declared | P1 | P2 | may enter as an unseen animal |\n"
                "|---|---|---|---|---|---|---|---|---|---|---|"
            )
            for a in sorted(d.animals.values(), key=lambda x: x.aid):
                ts = Counter(s.stype for s in a.sessions)
                tr = (
                    f"{sum(s.trials for s in a.sessions if s.trials):,}"
                    if all(s.trials is not None for s in a.sessions)
                    else "not in any listing"
                )
                kinds = {k: Counter(s.read[k] for s in a.sessions) for k in KINDS}
                kd = {
                    k: ", ".join(
                        f"{v} {n}" if len(kinds[k]) > 1 else v for v, n in kinds[k].items()
                    )
                    for k in KINDS
                }
                typ = "<br>".join(f"{t} ({n})" for t, n in sorted(ts.items()))
                animals_md.append(
                    f"| {a.aid} | {len(a.sessions)} | {tr} | {typ} | {kd['behaviour']} | "
                    f"{kd['neural']} | {a.exposure} | {a.declared or 'no'} | {a.support['P1']} | "
                    f"{a.support['P2']} | {admission(a)} |"
                )
            animals_md.append("")
            sessions_md.append(
                f"## {d.name}\n\n| animal | session | type | area | trials | behaviour | neural "
                "| exposure | declared | note |\n|---|---|---|---|---|---|---|---|---|---|"
            )
            for a in sorted(d.animals.values(), key=lambda x: x.aid):
                for s in a.sessions:
                    sessions_md.append(
                        f"| {a.aid} | {s.sid} | {s.stype} | {s.area} | "
                        f"{'' if s.trials is None else f'{s.trials:,}'} | {s.read['behaviour']} | "
                        f"{s.read['neural']} | {s.exposure} | {s.declared or 'no'} | {s.note} |"
                    )
            sessions_md.append("")

        rows = rule_rows(d, plan, rng)
        ent["rule_rows"] = rows
        if rows:
            rule_md.append(f"## {d.name}\n")
            rule_md += rule_table(plan, rows)
        if plan_r is not None:
            rows_r = rule_rows(d, plan_r, rng_r)
            ent["rule_rows_if_counted_admitted"] = rows_r
            rule_md.append(f"### {d.name}, if Aarushi's later ruling admits its counted animals\n")
            rule_md += rule_table(plan_r, rows_r)
    head = (
        "Written by `scripts/bio/split_inventory.py` from documents, file listings, the lock "
        "build's labels for 000363 and Guo 2017's electrode areas, for D-313 step 2a as D-317 "
        "changed it, with D-319's exposure labels. Clean means nothing computed. Counted means "
        "only session-level counts of trials and units. Partly read means any signal or outcome "
        "analysed. No recorded signal was opened.\n"
    )
    (OUT / "inventory.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    (OUT / "animals.md").write_text(
        "# Animals by dataset\n\n" + head + "\n" + "\n".join(animals_md), encoding="utf-8"
    )
    (OUT / "sessions.md").write_text(
        "# Sessions by dataset\n\n" + head + "\n" + "\n".join(sessions_md), encoding="utf-8"
    )
    (OUT / "rule_counts.md").write_text(
        "# The proposed rule, counted and not run\n\n" + head + "\n"
        "Ranges run over every draw the rule allows.\n\n" + "\n".join(rule_md),
        encoding="utf-8",
    )


# Counts the documents give for parts that a session's labels cannot split, each with its source.
PART_TRIALS = {
    "inagaki2019": "1,741, the score half's silenced trials beyond D-131's 503, derived from 2,244 "
    "less 503, "
    "their outcomes' status unknown from the listings",
    "finkelstein2021": "10,738, the score half (D-188), unusable without a licence",
    "map2024": "6,742, the score half's silenced trials outside D-264's 2,707, derived from 9,449 "
    "less 2,707",
}
PART_SESSIONS = {
    "inagaki2019": "49, the phase 1 list's sessions",
    "map2024": "173, the sessions with a score half",
}
DECLARED_TRIALS = {
    "map2024": "38,035, the score half's undisturbed trials (M5)",
    "kim2017": "840 in M5's visual shifting and 10 continuous trials of 600 s in K's behaviour",
    "kim2019": "360, 18 a fly in M5's two OFFSET10 subsets",
}


def count(xs: list[Animal], p: str) -> int:
    return sum(1 for a in xs if a.support[p] != "no")


def rule_rows(d: Dataset, plan: dict[str, Any], rng: dict[str, Any]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    if plan["eligible"]:
        for name in ("prediction", "measure"):
            r = rng.get(name, {})
            sup = support_counts(d, plan, name)
            rows.append(
                {
                    "set": f"{name} set, "
                    + ("eligible and counted animals" if plan["admitted"] else "eligible animals"),
                    "animals": fmt_range(r.get("animals")) if r else "0",
                    "sessions": fmt_range(r.get("sessions")) if r else "0",
                    "trials": fmt_range(r.get("trials")) if r else "0",
                    "P1": sup["P1"] if r else "0",
                    "P2": sup["P2"] if r else "0",
                }
            )
        und = [
            a
            for a in d.animals.values()
            if in_pool(a, plan["admitted"])
            and plan["strata"][stratum(a)]["to"].startswith("undivided")
        ]
        if und:
            rows.append(summary_row("undivided, left to Aarushi", und, d))
    part = [a for a in d.animals.values() if a.exposure == "partly read" and not a.in_full]
    if part:
        open_s = [s for a in part for s in a.sessions if any(v != "read" for v in s.read.values())]
        r = summary_row("measure set, the unread parts of partly read animals", part, d, open_s)
        r["trials"] = PART_TRIALS.get(d.key, r["trials"])
        r["sessions"] = PART_SESSIONS.get(d.key, r["sessions"])
        if not d.usable:
            r["set"] += ", unusable"
        rows.append(r)
    dec = [a for a in d.animals.values() if a.declared]
    if dec:
        r = summary_row(
            "declared to M5 or K, outside the split",
            dec,
            d,
            [s for a in dec for s in a.sessions if s.declared],
        )
        r["trials"] = DECLARED_TRIALS.get(d.key, r["trials"])
        rows.append(r)
    rd = [a for a in d.animals.values() if a.exposure == "partly read" and a.in_full]
    if rd:
        rows.append(summary_row("partly read and read in full, outside the split", rd, d))
    wait = [a for a in d.animals.values() if a.on_ruling and not plan["admitted"]]
    if wait:
        rows.append(summary_row("counted, waiting on Aarushi's later ruling", wait, d))
    if d.counted_only:
        for c in d.counted_only:
            rows.append(
                {
                    "set": f"undivided, no animal named in any listing: {c['part']}",
                    "animals": str(c["animals"]),
                    "sessions": str(c["sessions"] or "not stated"),
                    "trials": "not stated",
                    "P1": "",
                    "P2": "",
                }
            )
    return rows


def summary_row(
    name: str, xs: list[Animal], d: Dataset, ses: list[Session] | None = None
) -> dict[str, str]:
    ses = listed([s for a in xs for s in a.sessions] if ses is None else ses)
    known = all(s.trials is not None for s in ses)
    return {
        "set": name,
        "animals": str(len(xs)),
        "sessions": str(len(ses)),
        "trials": f"{sum(s.trials or 0 for s in ses):,}" if known else "not in any listing",
        "P1": str(count(xs, "P1")),
        "P2": str(count(xs, "P2")),
    }


def support_counts(d: Dataset, plan: dict[str, Any], name: str) -> dict[str, str]:
    """Animals in a set that hold each candidate's needs, as a range over the draws."""
    out = {}
    for p in ("P1", "P2"):
        lo = hi = 0
        for k, info in plan["strata"].items():
            members = [
                a for a in d.animals.values() if in_pool(a, plan["admitted"]) and stratum(a) == k
            ]
            yes = sum(1 for a in members if a.support[p] != "no")
            n = len(members)
            if info["to"] == "half to each set":
                ks = (n // 2, n - n // 2)
                lo += max(0, yes - (n - ks[0])) if yes else 0
                hi += min(yes, ks[1])
            elif info["to"].startswith("measure") and name == "measure":
                lo += yes
                hi += yes
        forms = {
            a.support[p]
            for a in d.animals.values()
            if in_pool(a, plan["admitted"]) and a.support[p] != "no"
        }
        tag = f", {' or '.join(sorted(forms))}" if forms else ""
        out[p] = (f"{lo}" if lo == hi else f"{lo} to {hi}") + tag
    return out


# ---- unseen trials, D-319 ----------------------------------------------------------------------

SITES = ("alm_left", "alm_right", "alm_both")
OPENED = {
    "early light": "fit half read D-205 to D-211",
    "late light": "fit half read D-259",
    "none": "no, trial labels and light events only, in the lock build",
}


def map_unseen() -> tuple[list[dict[str, Any]], list[str]]:
    """000363's silenced trials by session, half and site, from the lock build's labels and the
    v3 list's halves alone. The lock build read the trials table's ids, sides and light sites and
    the light events, and no outcome or spike (D-203)."""
    with gzip.open(ROOT / "reports/bio/map2024/lock_build.json.gz") as f:
        files = json.load(f)["files"]
    halves: dict[str, dict[int, str]] = defaultdict(dict)
    with (ROOT / "prereg" / "bio_phase1_v3_map_heldout.tsv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            halves[r["session_id"]][int(r["trial_id"])] = r["half"]

    def names(path: str, key: str = "sessions") -> set[str]:
        # session names only, no other field of the record is used
        with gzip.open(ROOT / path) as g:
            d = json.load(g)
        return {s["session"] if isinstance(s, dict) else s for s in d[key]}

    early = names("reports/bio/map2024/process.json.gz")
    late = names("reports/bio/map2024/process_late.json.gz")
    scored = names("reports/bio/d259/runs/score.json.gz", "per_session")
    rows = []
    for fl in sorted(files, key=lambda x: x["session"]):
        sid = fl["session"]
        c: Counter[tuple[str, str]] = Counter()
        for t, site in zip(fl["trial_id"], fl["site"], strict=True):
            c[halves[sid][int(t)], site] += 1
        proto = "early light" if sid in early else "late light" if sid in late else "none"
        rows.append(
            {
                "session": sid,
                "mouse": re.match(r"sub-(\d+)_", sid).group(1),  # type: ignore[union-attr]
                "protocol": proto,
                "opened": OPENED[proto],
                "spikes_streamed": proto != "none",
                "scored_d264": sid in scored,
                "score_silenced": {s: c["score", s] for s in SITES},
                "fit_silenced": sum(c["fit", s] for s in SITES),
                "undisturbed": {h: c[h, "none"] for h in ("fit", "score")},
            }
        )
    md = [
        "## DANDI 000363",
        "",
        "Every mouse here is one of M5's 28 and partly read, and M5's declared subset, the score "
        "half's undisturbed trials, stays untouched. The candidates are the score half's silenced "
        "trials. The counts come from the lock build's trial labels and the v3 list's halves "
        "(`reports/bio/map2024/lock_build.json.gz`, `prereg/bio_phase1_v3_map_heldout.tsv`), "
        "which hold no outcome and no spike.",
        "",
        "They sit in sessions already opened. Each of the 168 processed sessions was streamed for "
        "its trials table, its light events and its ALM units' spikes on every trial of both "
        "halves (`intention.bio.data.map2024.read_alm`), and the spikes were stored. The score "
        "half's outcomes and actual lick sides were written locked, and the outcome and early-lick "
        "columns were read at the fit half's undisturbed rows alone (loader decision M2). No "
        "position was decoded and no outcome tallied on the silenced trials below, but they "
        "entered counts and labels elsewhere. The toy v3 twins' silenced counts took both "
        "halves, D-259's SC043 control is weighted by its 107 score-half light trials, and "
        "D-264's scoring path decoded the outcome of every score-half row of its 46 sessions in "
        "memory and tallied its 2,707 alone, so one trial below had its outcome decoded. "
        "`docs/bio/2026-12-08_d320_split_lists.md` lists every quantity that included them "
        "(D-321).",
        "",
    ]
    tot: Counter[str] = Counter()
    for r in rows:
        n = sum(r["score_silenced"].values())
        key = (
            "early light" if r["protocol"] == "early light"
            else "late light, scored by D-264" if r["scored_d264"]
            else "late light, not scored" if r["protocol"] == "late light"
            else "no processing record"
        )  # fmt: skip
        tot[key + " sessions"] += 1
        tot[key + " trials"] += n
    md += ["| sessions | count | score-half silenced trials |", "|---|---|---|"]
    for key in (
        "early light",
        "late light, not scored",
        "late light, scored by D-264",
        "no processing record",
    ):
        md.append(f"| {key} | {tot[key + ' sessions']} | {tot[key + ' trials']:,} |")
    md += [
        "",
        "The 46 sessions D-264 scored hold 2,708 score-half silenced trials by the lock, and D-264 "
        "read 2,707 of them, so one is unread there. Which one is not shown here, since only the "
        "score record's session names are read. The 6 sessions with no processing record hold no "
        "silenced trial, so they offer no push. Their score halves are M5's, and their fit halves "
        "hold undisturbed trials only.",
        "",
        "| session | mouse | light | opened | spikes streamed | scored by D-264 | score-half "
        "silenced, left / right / both | fit-half silenced | undisturbed, fit / score |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        ss = r["score_silenced"]
        md.append(
            f"| {r['session']} | {r['mouse']} | {r['protocol']} | {r['opened']} | "
            f"{'yes' if r['spikes_streamed'] else 'no'} | {'yes' if r['scored_d264'] else 'no'} | "
            f"{ss['alm_left']} / {ss['alm_right']} / {ss['alm_both']} | {r['fit_silenced']} | "
            f"{r['undisturbed']['fit']} / {r['undisturbed']['score']} |"
        )
    md.append("")
    return rows, md


def li_unseen(dsets: list[Dataset]) -> tuple[list[dict[str, Any]], list[str]]:
    """Li's phase 1 list, by session: the score half's silenced trials, never scored."""
    li = next(d for d in dsets if d.key == "li2016")
    halves = lock("bio_phase1_heldout.tsv", "li2016")
    sil = {r["session"]: r for r in md_table(CARDS / "li2016_silencing_counts.md", "session")}
    rows: list[dict[str, Any]] = []
    for a in sorted(li.animals.values(), key=lambda x: x.aid):
        for s in a.sessions:
            if "callosotomy" in s.stype or not halves.get(s.sid):
                continue
            sc = sil[s.sid]
            rows.append(
                {
                    "session": s.sid,
                    "mouse": a.aid,
                    "type": s.stype,
                    "score": halves[s.sid]["score"],
                    "fit": halves[s.sid]["fit"],
                    "analysable_by_site": {k: sc[k] for k in ("left", "right", "both")},
                }
            )
    md = [
        "## Li 2016",
        "",
        "No session or condition of Li's was left unopened. All 91 sessions were converted (D-83), "
        "and the data card took per session the outcome counts by instructed side over all trials, "
        "silenced trials included, the trial counts by silencing code, the authors' performing "
        "flag by code and by site, the units recording each trial, and the laser trace's timing "
        "and power on every silenced trial. The nearest candidate is the phase 1 list's score "
        "half: its silenced trials were never scored, no position was decoded on them, and their "
        "outcomes are known only inside each session's totals. It is listed here for the intact "
        "mice, outside the callosotomy sessions that D-68 excludes. The site columns are the "
        "card's silenced trials over both halves, all / analysable, since the list holds no site.",
        "",
        "| session | mouse | silencing | score half, silenced trials | fit half | left | right | "
        "both |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        bs = r["analysable_by_site"]
        md.append(
            f"| {r['session']} | {r['mouse']} | {r['type']} | {r['score']} | {r['fit']} | "
            f"{bs['left']} | {bs['right']} | {bs['both']} |"
        )
    md += [
        "",
        f"Total: {sum(r['score'] for r in rows):,} score-half silenced trials in {len(rows)} "
        f"sessions of {len({r['mouse'] for r in rows})} intact mice.",
        "",
    ]
    return rows, md


def generic_unseen(dsets: list[Dataset]) -> tuple[list[dict[str, Any]], list[str]]:
    """Whole sessions whose signal was never opened, in partly read animals, outside the declared
    subsets. 000363 and Li are listed apart."""
    rows: list[dict[str, Any]] = []
    for d in dsets:
        if d.key in ("map2024", "li2016"):
            continue
        for a in sorted(d.animals.values(), key=lambda x: x.aid):
            if a.exposure != "partly read" or a.in_full:
                continue
            for s in a.sessions:
                if s.read.get("neural") == "unread" and not s.declared:
                    rows.append(
                        {
                            "dataset": d.name,
                            "usable": d.usable,
                            "animal": a.aid,
                            "session": s.sid,
                            "type": s.stype,
                            "area": s.area,
                            "behaviour": s.read["behaviour"],
                            "exposure": s.exposure,
                            "support": a.support,
                            "note": s.note,
                        }
                    )
    md = [
        "## Whole sessions never opened, in the other datasets",
        "",
        "Sessions whose recorded signal was never opened, in animals partly read elsewhere, "
        "outside M5's and K's declared subsets. The behaviour column shows whether the session's "
        "outcomes were read or counted, and the exposure column gives the session's own label.",
        "",
        "| dataset | animal | session | type | area | behaviour | exposure | animal holds P1 / P2 "
        "| note |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        md.append(
            f"| {r['dataset']}{'' if r['usable'] else ', unusable'} | {r['animal']} | "
            f"{r['session']} | {r['type']} | {r['area']} | {r['behaviour']} | {r['exposure']} | "
            f"{r['support']['P1']} / {r['support']['P2']} | {r['note']} |"
        )
    md += [
        "",
        "Inagaki 2019 offers no candidate: every session was converted, and the score half's "
        "positions were decoded with the fit, since the lock protects outcomes and not positions "
        "(`docs/bio/unread_inventory.md`). Chen 2021 and Mussells Pires 2024 were read in full. "
        "Finkelstein 2021 has no licence.",
        "",
    ]
    return rows, md


def write_unseen(dsets: list[Dataset]) -> None:
    m_rows, m_md = map_unseen()
    l_rows, l_md = li_unseen(dsets)
    g_rows, g_md = generic_unseen(dsets)
    rec = {"decisions": ["D-319"], "map2024": m_rows, "li2016": l_rows, "other": g_rows}
    (OUT / "unseen_trials.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8")
    head = [
        "# Candidates for unseen trials, D-319",
        "",
        "Written by `scripts/bio/split_inventory.py`. Unseen trials are whole sessions or whole "
        "conditions never opened, in partly read animals, kept apart from unseen animals and "
        "never pooled with them (D-319). This lists the candidates and opens nothing. M5's and "
        "K's declared subsets stay untouched.",
        "",
    ]
    (OUT / "unseen_trials.md").write_text("\n".join(head + m_md + l_md + g_md), encoding="utf-8")


def main() -> int:
    dsets = build()
    write(dsets)
    write_unseen(dsets)
    for d in dsets:
        st = Counter(a.exposure for a in d.animals.values())
        el = sum(a.eligible for a in d.animals.values())
        print(
            f"{d.name}: {len(d.animals)} animals, "
            f"{sum(len(a.sessions) for a in d.animals.values())} "
            f"sessions, {dict(st)}, eligible {el}"
        )
    print("written", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
