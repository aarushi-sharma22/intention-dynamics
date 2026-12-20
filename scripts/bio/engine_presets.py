"""Run every preset of the engine, mouse v1, and write what the 3D page is built from.

Each preset's engine numbers, or its refusal and the missing row, beside its measured number
(``engine.presets``), and for each preset that runs, sample paths of each of its trials from the
engine itself. Beside them, the engine's exports for the page: the store's drift and potential on
a grid, its wells and ridge, the gate's schedule, the input channel's push and pull, the direct
rows and lights, every row of `docs/bio/engine_parameters.md` with its grade, every row of
`docs/bio/engine_predictions.md`, and the measured production curve (D-213).

Writes reports/engine/presets.md and reports/engine/mouse_v1_data.json.

A named exception to the rule that no script keeps a default list of datasets (D-390 item 4). Its
list, ``DATASETS``, names data cards for their citation, DOI and licence. It reads only text and
records already in the repository: `docs/bio/engine_parameters.md`,
`docs/bio/engine_predictions.md`, the data cards under `reports/data_cards/`, and the production
record `reports/bio/engine/runs/production_readout.json.gz`. It opens no recording, no processed
session and no raw file, and decodes no outcome.

    uv run python scripts/bio/engine_presets.py
"""

from __future__ import annotations

import gzip
import json
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from typing import Any

import numpy as np

from intention.bio.data.format import git_commit
from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import PRESETS, Parameters, Refusal, run_preset, run_trial
from intention.bio.engine.trial import _store, sigmas

OUT = REPO_ROOT / "reports" / "engine"
PRODUCTION = REPO_ROOT / "reports" / "bio" / "engine" / "runs" / "production_readout.json.gz"
CARDS = REPO_ROOT / "reports" / "data_cards"
#: Each dataset's data card, its lab, and its cue as the card describes it, for the page's
#: animal panel. The late set is 000363's.
DATASETS = {
    "chen2021": ("chen2021", "Li lab", "pole",
                 "a pole in the sample epoch, its location instructing the lick"),
    "inagaki2019": ("inagaki2019", "Svoboda lab", "sound",
                    "a sound in the sample epoch, inferred from the file names, which the files "
                    "do not state"),
    "finkelstein2021": ("finkelstein2021", "Svoboda lab", "vs1",
                        "light on left vS1 in the sample epoch instructing a right lick, and no "
                        "light a left lick"),
    "map2024": ("map2024", "Svoboda lab", "tone", "a tone, high or low, in the sample epoch"),
    "map2024_late": ("map2024", "Svoboda lab", "tone", "a tone, high or low, in the sample epoch"),
}  # fmt: skip
SAMPLE_RUNS = 16
PAGE_EVERY = 2
SEED = 20261030


def table_rows(path: str, columns: int) -> list[list[str]]:
    """Every row of every markdown table in ``path`` with ``columns`` cells, header and rule
    rows left out."""
    out = []
    for line in (REPO_ROOT / path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or set(line.replace("|", "").strip()) <= {"-"}:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if len(cells) == columns and cells[0] not in ("part", "#", "key", "grade"):
            out.append(cells)
    return out


def exports(p: Parameters) -> dict[str, Any]:
    lo, hi = p.get("store.range")
    drift = _store(p.get("store.record"), p.get("store.commit"), lo, hi, p.get("store.ridge"))
    z = np.linspace(lo, hi, 801)
    f = drift(z)
    u = -np.concatenate([[0.0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(z))])
    with gzip.open(PRODUCTION, "rt", encoding="utf-8") as fh:
        prod = json.load(fh)["result"]
    store = {
        "z": np.round(z, 4).tolist(),
        "drift": np.round(f, 4).tolist(),
        "potential": np.round(u - u.min(), 4).tolist(),
        "left": p.get("store.left"),
        "ridge": p.get("store.ridge"),
        "right": p.get("store.right"),
        "range": [lo, hi],
    }
    load = [
        {"key": r.key, "value": r.value, "grade": r.grade, "row": r.row} for r in p.rows.values()
    ]
    heads = ("part", "parameter", "value", "dataset", "record", "grade")
    params = [
        dict(zip(heads, c, strict=True)) for c in table_rows("docs/bio/engine_parameters.md", 6)
    ]
    pheads = ("row", "predicted", "from", "target", "result", "verdict", "note")
    preds = [
        dict(zip(pheads, c, strict=True)) for c in table_rows("docs/bio/engine_predictions.md", 7)
    ]
    keep = ("times_s", "sample_s", "left", "right", "half", "ninety", "final_gap")
    production = {ds: {k: r["production"][k] for k in keep} for ds, r in prod.items()}
    noise = {
        k.split(".", 1)[1]: list(sigmas(k.split(".", 1)[1], r.value["record"]))
        for k, r in p.rows.items()
        if k.startswith("noise.") and isinstance(r.value, dict) and "record" in r.value
    }
    d253 = [
        dict(zip(("row", "before", "after", "before_read", "after_read"), c, strict=True))
        for c in d253_rows()
    ]
    return {"store": store, "load_list": load, "parameters": params, "predictions": preds,
            "predictions_d253": d253, "production": production, "sigmas": noise,
            "datasets": datasets(), "meta": meta()}  # fmt: skip


def d253_rows() -> list[list[str]]:
    """The rows of the prediction table's D-253 section, before and after with each read, empty
    cells kept."""
    text = (REPO_ROOT / "docs/bio/engine_predictions.md").read_text(encoding="utf-8")
    section = text.split("## The engine at the behavioural sigma")[1].split("\n## ")[0]
    out = []
    for line in section.splitlines():
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) == 5 and cells[0] != "#" and set("".join(cells)) - {"-"}:
            out.append(cells)
    return out


def datasets() -> dict[str, dict[str, str]]:
    """Each dataset's citation, DOI and licence as its data card states them, its lab and cue."""
    out = {}
    for key, (card, lab, cue, cue_text) in DATASETS.items():
        text = (CARDS / f"{card}.md").read_text(encoding="utf-8")
        title = text.splitlines()[0].removeprefix("# Data card: ")
        citation = re.search(r"^- Citation: (.*)$", text, re.M)
        doi = re.search(r"^- DOI: (.*?)\. Licence: (.*?)\.?$", text, re.M)
        out[key] = {"title": title, "citation": citation.group(1) if citation else "",
                    "doi": doi.group(1) if doi else "", "licence": doi.group(2) if doi else "",
                    "lab": lab, "cue": cue, "cue_text": cue_text}  # fmt: skip
    return out


def meta() -> dict[str, str]:
    """The engine's tag, the repository and the build's date, for the page's header and foot."""

    def git(*args: str) -> str:
        got = subprocess.run(
            ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=False
        )
        return got.stdout.strip()

    remote = git("remote", "get-url", "origin")
    remote = re.sub(r"^git@github\.com:", "https://github.com/", remote).removesuffix(".git")
    return {"tag": git("describe", "--tags", "--abbrev=0", "--match", "engine-mouse-v1*"),
            "repository": remote, "built": datetime.now(tz=UTC).date().isoformat()}  # fmt: skip


def samples(preset: Any, p: Parameters) -> list[dict[str, Any]]:
    out = []
    for k, spec in enumerate(preset.specs):
        try:
            o = run_trial(spec, SAMPLE_RUNS, seed=SEED + k, params=p, keep_paths=True)
        except Refusal:
            return []
        assert o.paths is not None
        # every second kept step, 20 ms apart, and the last, the read, so the page stays small
        keep = np.unique(np.r_[np.arange(0, o.times.size, PAGE_EVERY), o.times.size - 1])
        out.append({
            "dataset": spec.dataset, "side": spec.side,
            "inputs": [vars(i) for i in spec.inputs],
            "direct": None if spec.direct is None else vars(spec.direct),
            "delay": spec.delay_s, "times": np.round(o.times[keep], 3).tolist(),
            "paths": np.round(o.paths[:, keep], 3).tolist(), "lick": o.lick.tolist(),
            "used": o.used,
        })  # fmt: skip
    return out


def main() -> int:
    commit = git_commit(REPO_ROOT)
    if commit.endswith("-dirty") or commit == "unknown":
        print(f"the tree is not clean ({commit})")
        return 1
    started = time.time()
    p = Parameters.load()
    results = []
    for k, preset in enumerate(PRESETS):
        r = run_preset(preset, p, seed=SEED + 100 * k)
        r["samples"] = samples(preset, p)
        results.append(r)
        print(preset.name, r.get("refused") or json.dumps(r["engine"])[:160], flush=True)
    data = {"commit": commit[:7], "seconds": round(time.time() - started, 1), "presets": results,
            **exports(p)}  # fmt: skip
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "mouse_v1_data.json").write_text(json.dumps(data, separators=(",", ":")) + "\n", "utf-8")
    write_note(data)
    return 0


def _fmt(engine: dict[str, Any]) -> str:
    parts = []
    for k, v in engine.items():
        if isinstance(v, dict) and "value" in v:
            parts.append(f"{k} {100 * v['value']:.1f}% ({100 * v['interval'][0]:.1f} to "
                         f"{100 * v['interval'][1]:.1f})")  # fmt: skip
        elif isinstance(v, float):
            parts.append(f"{k} {v:+.3f}")
    return ", ".join(parts)


def write_note(data: dict[str, Any]) -> None:
    lines = [
        "# The engine's presets, mouse v1",
        "",
        f"Built by `scripts/bio/engine_presets.py` at {data['commit'][:7]} in "
        f"{data['seconds']:.0f} s, each preset run by `intention.bio.engine` on its rows of "
        "`docs/bio/engine_parameters.md`, 2,000 runs a trial, each run at its instructed side's "
        "stable point at the delay's start. A refused preset names the row it lacks.",
        "",
        "| preset | channel | engine | measured | source | prediction row |",
        "|---|---|---|---|---|---|",
    ]
    for r in data["presets"]:
        if "refused" in r:
            engine = f"refused: {r['refused']}"
        elif r["name"] == "inagaki_delays":
            e = r["engine"]
            first, last = 100 * e["shares"][0], 100 * e["shares"][-1]
            engine = (f"slope {e['slope points per second']:+.2f} points per second over the "
                      f"thirteen delays, from {first:.1f}% at {e['delays'][0]} s to {last:.1f}% "
                      f"at {e['delays'][-1]} s")  # fmt: skip
        else:
            engine = _fmt(r["engine"])
        row = r["prediction_row"] if r["prediction_row"] is not None else "none"
        lines.append(f"| {r['title']} | {r['channel']} | {engine} | {r['measured']} | "
                     f"{r['source']} | {row} |")  # fmt: skip
    lines.append("")
    (OUT / "presets.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    sys.exit(main())
