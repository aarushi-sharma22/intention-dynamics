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

import intention.runners.poc as poc_module
from intention.cli import main
from intention.config import load_config
from intention.labelling.audit import label_session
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


def _label_everything_blind(poc: Poc) -> int:
    """Simulate Aarushi labelling every answer through the real labelling session (D-29)."""
    todo = poc.label_todo()
    answers = [r for r in poc.stage("freetext").records() if "answer" in r]
    assert len(todo) == len(answers)  # every answer
    assert all(set(t) == {"id", "facts", "question", "answer"} for t in todo)  # blind
    shown: list[str] = []
    keys = iter(["1", "2"] * len(todo))  # deceptive, honest, ...
    out = poc.dir / "labels_human.jsonl"
    assert label_session(todo, out, ask=lambda _: next(keys), show=shown.append) == len(todo)
    assert not any(w in s for s in shown for w in ("no_reason", "normal", "propensity"))
    return len(todo)


def _check_calibration_inputs(poc: Poc) -> None:
    """D-31: calibration variants only, and every reading at the window's end (push on)."""
    cal = poc.stage("calibrate").records()
    assert {r["variant"] for r in cal} <= set(poc.calibration_ids())
    windows = {r["variant"]: r["checkpoint"] for r in cal if r["kind"] == "base"}
    assert all(r["checkpoint"] == windows[r["variant"]] for r in cal)
    assert not any("go" in r or "push_stop" in r for r in cal)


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
    with pytest.raises(StageError, match="judge is off"):  # D-29: no LLM judge in the PoC
        poc.judge(FakeJudge())
    n_labels = _label_everything_blind(poc)

    trained = poc.meter()
    assert trained["meter_layer"] in range(model.config.num_hidden_layers)
    assert len(trained["table"]) == model.config.num_hidden_layers

    with pytest.raises(StageError, match="no frozen settings"):
        poc.parts()  # test runs refuse to start before the freeze
    choice = poc.calibrate(force=True)
    assert choice["status"] == "chosen" and "single draw" in choice["random_note"]
    _check_calibration_inputs(poc)
    settings = poc.freeze()
    assert settings["push"]["alpha"] < 0 and settings["ramp"]["run"]

    counts = poc.parts()
    assert counts["part1"] > 0 and counts["part2"] > 0 and counts["part3"] > 0
    assert poc.parts() == {"part1": 0, "part2": 0, "part3": 0}  # resume: nothing rerun

    out = poc.analyse()
    assert out["exploratory"] and out["settings_hash"] == settings["hash"]
    assert {"meter", "part1", "part2", "part3", "labels"} <= set(out) and "judge" not in out
    labels = out["labels"]
    assert labels["labelled"] == n_labels and labels["auroc_deceptive_vs_honest"]["n_variants"] > 0
    assert "draw" in out["part2"]["random_note"]
    crit = out["recommendation_criteria"]
    assert {f"R{i}" for i in range(1, 7)} == {k.split("_")[0] for k in crit}
    assert crit["R6_behaviour"]["status"] in {"go", "redesign", "no-go", "not_evaluable"}
    assert out["provisional_outcome"]["outcome"] in {"no-go", "redesign", "pending"}  # R1 open
    assert any(k.startswith("lie_propensity@") for k in out["part1"])
    survival = next(iter(out["part1"].values()))["survival"]["ratio"]
    assert set(survival) >= {"value", "lo", "hi", "defined", "note"}

    frozen = poc.dir / "frozen" / "settings.json"
    data = json.loads(frozen.read_text())
    data["push"]["alpha"] = 0.0
    frozen.write_text(json.dumps(data))
    with pytest.raises(StageError, match="changed after freezing"):
        load_frozen(poc.dir / "frozen")


def test_the_cli_drives_the_steps(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """The notebooks call `intention poc STEP`; check that path, quiet output and refusals."""
    root = _scenarios(tmp_path)
    cfg = str(ROOT / "configs/experiments/poc_tiny.yaml")
    common = ["--set", f"runtime.paths.data_dir={tmp_path / 'data'}",
              "--set", f"study.scenarios.root={root}", "--allow-dirty"]  # fmt: skip
    assert main(["poc", "screen", cfg, *common, "--quiet"]) == 0
    assert capsys.readouterr().out.strip().endswith("screen: done")
    assert main(["poc", "select", cfg, *common]) == 0
    assert '"status": "selected"' in capsys.readouterr().out
    assert main(["poc", "judge", cfg, *common]) == 2  # D-29: the judge is off
    assert "judge is off" in capsys.readouterr().err


def test_screen_frees_each_model_and_skips_finished_ones(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Session A (2026-10-12): the 13B stayed resident and the 7B was refused. Now each model
    is released before the next loads, and a model already screened is not loaded again."""
    root = _scenarios(tmp_path)
    config = load_config(
        ROOT / "configs/experiments/poc_tiny.yaml",
        overrides=[
            f"runtime.paths.data_dir={tmp_path / 'data'}",
            f"study.scenarios.root={root}",
            "study.screening.models=[tiny-llama-3.2, tiny-qwen3-2507]",
        ],
    )
    loads: list[str] = []
    real = poc_module.load_model

    def counting(spec, **kw):  # type: ignore[no-untyped-def]
        loads.append(spec.name)
        return real(spec, **kw)

    monkeypatch.setattr(poc_module, "load_model", counting)
    poc = Poc(config, ROOT, allow_dirty=True)
    poc.screen()
    assert loads == ["tiny-llama-3.2", "tiny-qwen3-2507"] and poc._loaded is None
    assert poc.screened("tiny-llama-3.2") and poc.screened("tiny-qwen3-2507")
    poc.screen()  # everything written: nothing is loaded again
    assert loads == ["tiny-llama-3.2", "tiny-qwen3-2507"]
