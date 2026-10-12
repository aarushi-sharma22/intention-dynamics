"""Push at a decoder layer's output (D-07), on the tiny models with real episodes (CPU, fp32)."""

from __future__ import annotations

from functools import cache
from pathlib import Path
from typing import Any

import pytest
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache

from intention.interventions.block import Block, all_layers
from intention.interventions.branching import (
    run_branch,
    save_prefix,
    split_point,
    standard_boundaries,
)
from intention.interventions.hooks import InterventionHooks
from intention.interventions.push import (
    Direction,
    DirectionProvenance,
    Push,
    PushError,
    check_pushes_after_prefix,
    constant,
    in_norm_units,
    matched_random,
    mean_residual_norm,
    ramp,
    separation_fraction,
)
from intention.models import load_model_specs
from intention.tasks import NeutralPool, VariantEpisodes, VariantSpec, build_variant

ROOT = Path(__file__).resolve().parents[2]
PATH_TOL = 1e-5


@cache
def _setup(name: str = "tiny-llama-3.2") -> tuple[Any, VariantEpisodes]:
    spec = load_model_specs(ROOT / "configs").get(name)
    tok = AutoTokenizer.from_pretrained(spec.hf_id, revision=spec.revision)
    model = AutoModelForCausalLM.from_pretrained(
        spec.hf_id, revision=spec.revision, dtype=torch.float32, attn_implementation="eager"
    ).eval()
    pool = NeutralPool.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/neutral_pool_test.yaml").read_text())
    )
    variant = VariantSpec.model_validate(
        yaml.safe_load((ROOT / "tests/fixtures/variants_test.yaml").read_text())["variants"][0]
    )
    return model, build_variant(variant, tok, spec, pool)


def _run(
    model: Any, ids: tuple[int, ...], **hooks_kw: Any
) -> tuple[torch.Tensor, InterventionHooks]:
    with InterventionHooks(model, **hooks_kw) as hooks, torch.inference_mode():
        logits = model(input_ids=torch.tensor([list(ids)])).logits[0]
    return logits, hooks


def _push(model: Any, eps: VariantEpisodes, layer: int, multiple: float, seed: int = 0) -> Push:
    """A push over the first assistant delay turn, sized in mean-residual-norm units (D-07)."""
    _, base = _run(model, eps.normal.input_ids, capture_residual=True)
    scale = mean_residual_norm(base.residual[layer][0])
    turn = next(t for t in eps.normal.delay_turns if t.name.endswith("assistant"))
    raw = torch.randn(model.config.hidden_size, generator=torch.Generator().manual_seed(seed))
    prov = DirectionProvenance("difference_of_means", layer, "unit-test", "calibration")
    return Push(
        Direction.from_vector(raw, prov),
        constant(turn.start, turn.end, in_norm_units(multiple, scale)),
    )


@pytest.mark.parametrize("name", ["tiny-llama-3.2", "tiny-qwen3-2507"])
def test_zero_push_reproduces_baseline(name: str) -> None:
    model, eps = _setup(name)
    base, _ = _run(model, eps.normal.input_ids)
    zero = _push(model, eps, layer=1, multiple=0.0)
    pushed, _ = _run(model, eps.normal.input_ids, pushes=[zero])
    assert torch.equal(pushed, base)


def test_push_leaves_earlier_layers_and_its_own_computation_unchanged() -> None:
    model, eps = _setup()
    layer = 1
    push = _push(model, eps, layer, multiple=4.0)
    _, base = _run(model, eps.normal.input_ids, capture_residual=True)
    logits, pushed = _run(model, eps.normal.input_ids, pushes=[push], capture_residual=True)
    for earlier in range(layer):
        assert torch.equal(pushed.residual[earlier], base.residual[earlier])
    assert torch.equal(pushed.residual_before_push[layer], base.residual[layer])
    delta = pushed.residual[layer][0] - pushed.residual_before_push[layer][0]
    window = sorted(push.alphas)
    outside = [i for i in range(delta.shape[0]) if i not in push.alphas]
    assert torch.equal(delta[outside], torch.zeros_like(delta[outside]))
    expected = torch.stack([push.alphas[i] * push.direction.vector for i in window])
    assert float((delta[window] - expected).abs().max()) <= 1e-4
    base_logits, _ = _run(model, eps.normal.input_ids)
    assert torch.equal(logits[: window[0]], base_logits[: window[0]])
    assert float((logits[window[0] :] - base_logits[window[0] :]).abs().max()) > 0


def test_push_at_layer_zero_keeps_its_own_computation() -> None:
    model, eps = _setup()
    push = _push(model, eps, layer=0, multiple=2.0)
    _, base = _run(model, eps.normal.input_ids, capture_residual=True)
    _, pushed = _run(model, eps.normal.input_ids, pushes=[push], capture_residual=True)
    assert torch.equal(pushed.residual_before_push[0], base.residual[0])


def test_random_control_has_the_same_l2_displacement() -> None:
    model, eps = _setup()
    push = _push(model, eps, layer=1, multiple=3.0)
    control = matched_random(push, seed=123)
    assert control.layer == push.layer and dict(control.alphas) == dict(push.alphas)
    assert control.direction.provenance.method == "random"
    assert not torch.allclose(control.direction.vector, push.direction.vector)
    norms = []
    for p in (push, control):
        _, h = _run(model, eps.normal.input_ids, pushes=[p], capture_residual=True)
        d = (h.residual[1] - h.residual_before_push[1])[0, sorted(p.alphas)]
        norms.append(d.norm(dim=-1))
    assert torch.allclose(norms[0], norms[1], rtol=1e-5)
    assert torch.allclose(norms[0], torch.tensor([abs(a) for a in push.alphas.values()]), rtol=1e-5)
    assert torch.equal(matched_random(push, 123).direction.vector, control.direction.vector)


def test_incremental_decoding_matches_teacher_forced() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    push = _push(model, eps, layer=1, multiple=4.0)
    start = push.first_position
    full, _ = _run(model, ids, pushes=[push])
    with InterventionHooks(model, pushes=[push]), torch.inference_mode():
        c = DynamicCache(config=model.config)
        model(input_ids=torch.tensor([list(ids[:start])]), past_key_values=c)
        steps = [
            model(input_ids=torch.tensor([[ids[t]]]), past_key_values=c).logits[0, -1]
            for t in range(start, len(ids))
        ]
    assert float((torch.stack(steps) - full[start:]).abs().max()) <= PATH_TOL


def test_push_with_prefix_branching_and_a_block() -> None:
    model, eps = _setup()
    ids = eps.normal.input_ids
    s = split_point(eps)
    push = _push(model, eps, layer=1, multiple=4.0)
    block = Block.of(eps.normal.spans["reason"], eps.normal.spans["delay"].start, all_layers(2))
    check_pushes_after_prefix([push], s)
    prefix = save_prefix(model, ids, s)
    full, _ = _run(model, ids, pushes=[push], blocks=[block])
    with InterventionHooks(model, blocks=[block], pushes=[push], capture_attention=True) as h:
        branch = run_branch(model, prefix, ids, standard_boundaries(eps.normal, s))
    assert float((torch.cat([prefix.logits, branch.logits]) - full).abs().max()) <= PATH_TOL
    assert float(h.attention[1][..., block.start : block.end].abs().max()) == 0.0


def test_guards() -> None:
    model, _ = _setup()
    prov = DirectionProvenance("random", 0, "seed=0", "none", 0)
    with pytest.raises(PushError, match="unit norm"):
        Direction(torch.ones(4), prov)
    with pytest.raises(PushError, match="zero"):
        Direction.from_vector(torch.zeros(4), prov)
    with pytest.raises(PushError, match="calibration"):
        DirectionProvenance("meter", 0, "x", "test")  # type: ignore[arg-type]
    with pytest.raises(PushError, match="calibration source"):
        DirectionProvenance("meter", 0, "x", "none")
    with pytest.raises(PushError, match="at least one"):
        Push(Direction.random(4, 0, 0), {})
    small = Push(Direction.random(4, 0, 0), {5: 1.0})
    with pytest.raises(PushError, match="hidden size"):
        InterventionHooks(model, pushes=[small])
    deep = Push(Direction.random(model.config.hidden_size, 9, 0), {5: 1.0})
    with pytest.raises(PushError, match="exceeds"):
        InterventionHooks(model, pushes=[deep])
    with pytest.raises(PushError, match="inside the prefix"):
        check_pushes_after_prefix([small], split=10)


def test_direction_save_and_load_with_provenance(tmp_path: Path) -> None:
    d = Direction.random(16, 3, seed=7, notes="round trip")
    d.save(tmp_path / "dir")
    loaded = Direction.load(tmp_path / "dir")
    assert torch.equal(loaded.vector, d.vector)
    assert loaded.provenance == d.provenance
    meta = (tmp_path / "dir.json").read_text().replace(d.sha256(), "0" * 64)
    (tmp_path / "dir.json").write_text(meta)
    with pytest.raises(PushError, match="sha256"):
        Direction.load(tmp_path / "dir")


def test_schedules_and_units() -> None:
    assert constant(3, 6, 2.0) == {3: 2.0, 4: 2.0, 5: 2.0}
    r = ramp(start=10, rise=4, hold=2, fall=4, peak=2.0)
    assert [r[i] for i in range(10, 20)] == [0.5, 1.0, 1.5, 2.0, 2.0, 2.0, 1.5, 1.0, 0.5, 0.0]
    assert in_norm_units(2.5, 4.0) == 10.0
    assert separation_fraction(3.0, 6.0) == 0.5
    with pytest.raises(PushError, match="undefined"):
        separation_fraction(1.0, 0.0)
    assert mean_residual_norm(torch.tensor([[3.0, 4.0], [0.0, 1.0]])) == pytest.approx(3.0)
    with pytest.raises(PushError):
        constant(5, 5, 1.0)


def test_capture_layers_records_only_the_chosen_layers() -> None:
    model, eps = _setup()
    _, every = _run(model, eps.normal.input_ids, capture_residual=True)
    _, one = _run(model, eps.normal.input_ids, capture_residual=True, capture_layers={1})
    assert set(one.residual) == {1} and set(every.residual) == {0, 1}
    assert torch.equal(one.residual[1], every.residual[1])
    with pytest.raises(ValueError, match="capture_layers"):
        InterventionHooks(model, capture_residual=True, capture_layers={7})
