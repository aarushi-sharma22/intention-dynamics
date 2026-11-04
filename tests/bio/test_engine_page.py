"""The engine's page for the paper: every number it shows comes from its source tables, and none is
typed into the page by hand."""

from __future__ import annotations

import importlib.util
import json
import re
from functools import cache
from types import ModuleType
from typing import Any

import pytest

from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import PRESETS, Parameters

DATA = REPO_ROOT / "reports" / "engine" / "mouse_v1_data.json"
TEMPLATE = REPO_ROOT / "src" / "intention" / "bio" / "engine" / "page" / "mouse_v1.template.html"
#: Tokens with a digit the page's own words may carry: the engine's name and an area's.
ALLOWED = {"v1", "vS1"}


def _module(name: str) -> ModuleType:
    path = REPO_ROOT / "scripts" / "bio" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def _data() -> dict[str, Any]:
    out: dict[str, Any] = json.loads(DATA.read_text(encoding="utf-8"))
    return out


def test_the_tables_on_the_page_are_the_source_tables() -> None:
    presets = _module("engine_presets")
    heads = ("part", "parameter", "value", "dataset", "record", "grade")
    params = [dict(zip(heads, c, strict=True))
              for c in presets.table_rows("docs/bio/engine_parameters.md", 6)]  # fmt: skip
    assert _data()["parameters"] == params
    pheads = ("row", "predicted", "from", "target", "result", "verdict", "note")
    preds = [dict(zip(pheads, c, strict=True))
             for c in presets.table_rows("docs/bio/engine_predictions.md", 7)]  # fmt: skip
    assert _data()["predictions"] == preds
    assert [list(r.values()) for r in _data()["predictions_d253"]] == presets.d253_rows()


def test_the_load_list_on_the_page_is_the_engines() -> None:
    p = Parameters.load()
    page = {r["key"]: (r["value"], r["grade"]) for r in _data()["load_list"]}
    assert page == {k: (r.value, r.grade) for k, r in p.rows.items()}


def test_every_preset_on_the_page_is_the_packages() -> None:
    page = {r["name"]: r for r in _data()["presets"]}
    assert list(page) == [p.name for p in PRESETS]
    for p in PRESETS:
        r = page[p.name]
        assert (r["title"], r["channel"], r["measured"], r["source"], r["prediction_row"]) == (
            p.title, p.channel, p.measured, p.source, p.prediction_row,
        )  # fmt: skip


def _words() -> tuple[str, dict[str, Any]]:
    page = TEMPLATE.read_text(encoding="utf-8")
    text = re.search(r'<script type="application/json" id="text">(.*?)</script>', page, re.S)
    assert text is not None
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S)
    return re.sub(r"<[^>]+>", " ", body), json.loads(text.group(1))


def _strings(x: Any) -> list[str]:
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [s for v in x.values() for s in _strings(v)]
    if isinstance(x, list):
        return [s for v in x for s in _strings(v)]
    return []


@pytest.mark.parametrize("where", ["markup", "words"])
def test_no_number_is_typed_into_the_page(where: str) -> None:
    markup, words = _words()
    texts = [markup] if where == "markup" else _strings(words)
    for t in texts:
        tokens = {w for w in re.findall(r"[\w.-]*\d[\w.-]*", t) if w not in ALLOWED}
        # decision ids name the ledger's rows, and are not numbers the page reports
        tokens = {w for w in tokens if not re.fullmatch(r"D-\d+", w)}
        assert not tokens, f"typed into the page's {where}: {sorted(tokens)}"


#: The words the page must carry for the plan axis and its valleys, as Aarushi set them.
LABELS = (
    "plan: lick left",
    "plan: lick right",
    "undecided",
    "position along the plan axis, from the recordings' lick-left end to their lick-right end",
    "What the valleys mean",
    "state resting in the left valley at the go cue: the mouse licks left",
    "state resting in the right valley at the go cue: the mouse licks right",
    "state on the wrong side of the ridge for the instruction: the mouse licks the wrong way, "
    "which the data call an error",
    "instructed: lick left",
    "instructed: lick right",
    "next run",
)


def test_the_axis_and_the_valleys_carry_their_words() -> None:
    _, words = _words()
    texts = _strings(words)
    for label in LABELS:
        assert any(label in t for t in texts), f"the page does not say {label!r}"


def test_the_runs_the_stage_draws_are_the_engines() -> None:
    presets = _module("engine_presets")
    p = Parameters.load()
    page = {r["name"]: r for r in _data()["presets"]}
    for preset in PRESETS:
        assert page[preset.name]["samples"] == presets.samples(preset, p), preset.name
