"""The engine's fly page: every number it shows comes from its source tables and the engine, and
none is typed into the page by hand, as the mouse page's own tests hold it."""

from __future__ import annotations

import importlib.util
import json
import re
from functools import cache
from types import ModuleType
from typing import Any

import numpy as np
import pytest

from intention.bio.data.registry import REPO_ROOT
from intention.bio.engine import Parameters
from intention.bio.engine.fly_presets import FLY_PRESETS, sample

DATA = REPO_ROOT / "reports" / "engine" / "fly_v1_data.json"
TEMPLATE = REPO_ROOT / "src" / "intention" / "bio" / "engine" / "page" / "fly_v1.template.html"
#: Tokens with a digit the page's own words may carry: the engine's name and a cell type's, as the
#: mouse page allows an area's.
ALLOWED = {"v1", "FC2"}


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


def test_the_tables_on_the_fly_page_are_the_source_tables() -> None:
    script = _module("engine_fly_presets")
    heads = ("part", "parameter", "value", "dataset", "record", "grade")
    params = [dict(zip(heads, c, strict=True))
              for c in script.table_rows("docs/bio/engine_parameters.md", 6)
              if c[0].startswith("fly")]  # fmt: skip
    assert params and _data()["parameters"] == params
    pheads = ("row", "predicted", "from", "target", "result", "verdict", "note")
    preds = [dict(zip(pheads, c, strict=True))
             for c in script.table_rows("docs/bio/engine_predictions.md", 7)
             if c[0].startswith("fly")]  # fmt: skip
    assert preds and _data()["predictions"] == preds


def test_the_load_list_on_the_fly_page_is_the_engines() -> None:
    p = Parameters.load()
    page = {r["key"]: (r["value"], r["grade"]) for r in _data()["load_list"]}
    assert page == {k: (r.value, r.grade) for k, r in p.rows.items() if k.startswith("fly.")}


def test_every_fly_preset_on_the_page_is_the_packages() -> None:
    page = [r["name"] for r in _data()["presets"]]
    assert page == [p.name for p in FLY_PRESETS] + ["maimon_light_before_d276"]
    for p, r in zip(FLY_PRESETS, _data()["presets"], strict=False):
        assert (r["title"], r["channel"], r["source"]) == (p.title, p.channel, p.source)


#: The paths the page draws, in degrees on the ring or degrees per second, compared on the circle
#: within twice their rounding, since another platform's arithmetic can carry a value across the
#: wrap at 180° or across a rounding's edge. Everything else is compared exactly.
PATHS = ("goal", "valley", "compass", "anchor", "heading", "scene_angle", "turning")


def test_the_runs_the_fly_page_draws_are_the_engines() -> None:
    script = _module("engine_fly_presets")
    p = Parameters.load()
    for k, (preset, r) in enumerate(zip(FLY_PRESETS, _data()["presets"], strict=False)):
        got, want = r["sample"], sample(preset.name, p, script.SEED + 500 + k)
        assert {k2: v for k2, v in got.items() if k2 not in PATHS} == {
            k2: v for k2, v in want.items() if k2 not in PATHS
        }, preset.name
        for key in PATHS:
            if want[key] is None:
                assert got[key] is None, (preset.name, key)
                continue
            a, b = np.asarray(got[key], dtype=float), np.asarray(want[key], dtype=float)
            assert a.shape == b.shape, (preset.name, key)
            gap = np.abs((a - b + 180.0) % 360.0 - 180.0)
            assert float(gap.max()) <= 0.2, (preset.name, key, float(gap.max()))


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
def test_no_number_is_typed_into_the_fly_page(where: str) -> None:
    markup, words = _words()
    texts = [markup] if where == "markup" else _strings(words)
    for t in texts:
        tokens = {w for w in re.findall(r"[\w.-]*\d[\w.-]*", t) if w not in ALLOWED}
        tokens = {w for w in tokens if not re.fullmatch(r"D-\d+", w)}
        assert not tokens, f"typed into the fly page's {where}: {sorted(tokens)}"


def test_the_fly_page_carries_its_words_and_the_writing_rule() -> None:
    _, words = _words()
    texts = _strings(words)
    for label in ("compass, EPG", "goal, FC2", "The two kept misses"):
        assert any(label in t for t in texts), label
    for t in texts:
        assert ";" not in t and chr(0x2014) not in t and chr(0x2013) not in t, t


def test_both_pages_link_each_other() -> None:
    fly = TEMPLATE.read_text(encoding="utf-8")
    mouse = (TEMPLATE.parent / "mouse_v1.template.html").read_text(encoding="utf-8")
    for page in (fly, mouse):
        assert 'href="mouse_v1.html"' in page and 'href="fly_v1.html"' in page
