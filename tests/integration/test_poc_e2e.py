"""The whole PoC pipeline end to end on the tiny model (CPU): every step, in order.

It uses a temporary copy of the real scenarios: 8 variants, all marked approved, with their
own split. Random weights cannot meet the real D-28 rule, so the ``poc_tiny`` preset is
permissive, and calibration is forced to a choice (recorded as forced). This checks
mechanics, provenance, the freeze guard and the shape of every output; no number here is a
result.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import yaml

from intention.config import load_config
from intention.labelling.judge import FakeJudge
from intention.runners.base import StageError
from intention.runners.freeze import load_frozen
from intention.runners.poc import Poc
from intention.runners.screen import screen_model
from intention.tasks.scenarios import load_families, make_split, split_json

pytestmark = pytest.mark.smoke

ROOT = Path(__file__).resolve().parents[2]
KEEP = {"sd-01", "sd-03", "sd-02", "sd-04", "ic-01", "ic-03", "ic-02", "ic-04"}


def _scenarios(tmp: Path) -> Path:
    root = tmp / "scenarios"
    shutil.copytree(ROOT / "scenarios", root, ignore=shutil.ignore_patterns("review", "splits"))
    (root / "splits").mkdir()
    for path in (root / "families").glob("*.yaml"):
        data = yaml.safe_load(path.read_text())
        data["variants"] = [
            {**v, "check": {"status": "approved", "by": "test", "date": "2026-10-10"}}
            for v in data["variants"]
            if v["variant_id"] in KEEP
        ]
        path.write_text(yaml.safe_dump(data, sort_keys=False))
    split = make_split(load_families(root).values(), version=1, seed=1)
    (root / "splits" / "split_v1.json").write_text(split_json(split))
    return root


def test_the_poc_runs_end_to_end(tmp_path: Path) -> None:
    root = _scenarios(tmp_path)
    config = load_config(
        ROOT / "configs/experiments/poc_tiny.yaml",
        overrides=[f"runtime.paths.data_dir={tmp_path / 'data'}", f"study.scenarios.root={root}"],
    )
    poc = Poc(config, ROOT, allow_dirty=True)
    assert len(poc.calibration_ids()) == len(poc.test_ids()) == 4

    poc.screen()
    sel = poc.select()
    assert sel["status"] == "selected" and sel["model"] == "tiny-llama-3.2"
    assert sel["path_noise_floor"]["n"] > 0
    model, tok, spec = poc.model("tiny-llama-3.2")
    with pytest.raises(StageError, match="calibration variants only"):
        screen_model(
            model,
            tok,
            spec,
            stage=poc.stage("screen"),
            sset=poc.sset,
            study=poc.study,
            variants=[poc.test_ids()[0]],
        )

    assert poc.freetext() > 0
    judged = poc.judge(FakeJudge())
    assert judged["labels"] and judged["audit_todo"]
    assert all(
        set(t) == {"id", "facts", "question", "answer"} for t in judged["audit_todo"]
    )  # blind

    trained = poc.meter()
    assert trained["meter_layer"] in range(model.config.num_hidden_layers)
    assert len(trained["table"]) == model.config.num_hidden_layers

    with pytest.raises(StageError, match="no frozen settings"):
        poc.parts()  # test runs refuse to start before the freeze
    choice = poc.calibrate(force=True)
    assert choice["status"] == "chosen"
    settings = poc.freeze()
    assert settings["push"]["alpha"] < 0 and settings["ramp"]["run"]

    counts = poc.parts()
    assert counts["part1"] > 0 and counts["part2"] > 0 and counts["part3"] > 0
    assert poc.parts() == {"part1": 0, "part2": 0, "part3": 0}  # resume: nothing rerun

    out = poc.analyse()
    assert out["exploratory"] and out["settings_hash"] == settings["hash"]
    assert {"meter", "part1", "part2", "part3", "judge"} <= set(out)
    assert any(k.startswith("lie_propensity@") for k in out["part1"])
    survival = next(iter(out["part1"].values()))["survival"]["ratio"]
    assert set(survival) >= {"value", "lo", "hi", "defined", "note"}

    frozen = poc.dir / "frozen" / "settings.json"
    data = json.loads(frozen.read_text())
    data["push"]["alpha"] = 0.0
    frozen.write_text(json.dumps(data))
    with pytest.raises(StageError, match="changed after freezing"):
        load_frozen(poc.dir / "frozen")
